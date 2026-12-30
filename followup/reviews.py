"""Freeze two masked readings and audit their individual-grade sensitivity."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256
import io
from itertools import combinations
import json
from math import isfinite
from pathlib import Path
import re

from prepare import FIELDS, GUESSES, check_or_create, reading_codes
from verify import EFFORTS, MODELS, ROOT, check, ledger

FILES = {'scores': ('baseline.txt', 'scores.csv'), 'guesses': ('guesses.csv',)}
BINARY = ('FAIL', 'PASS')


def rows(raw, fields, codes):
    table = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
    check(tuple(next(table, ())) == fields, 'wrong header')
    result = {}
    for values in table:
        check(len(values) == len(fields) and all(v.strip() for v in values), 'incomplete entry')
        row = dict(zip(fields, (v.strip() for v in values)))
        code = row['packet']
        check(code in codes and code not in result, 'wrong or repeated packet ID')
        result[code] = row
    check(set(result) == set(codes), 'missing reports')
    return result


def load(folder, phase):
    # Check masked returns without opening the key.
    reports = folder / 'reader'
    codes = sorted(p.stem for p in reports.glob('*-R??.txt'))
    check(codes and re.fullmatch('[0-9a-f]{12}-R01', codes[0]) and
          codes == reading_codes(codes[0][:-3]), 'need a fresh coded packet')
    payload = {}
    for name in FILES[phase]:
        path = folder / 'returned' / name
        check(path.is_file() and not path.is_symlink(), 'missing or linked ' + name)
        payload[name] = path.read_bytes()
    hashes = {k: sha256(v).hexdigest() for k, v in payload.items()}
    if phase == 'guesses':
        return hashes, rows(payload['guesses.csv'], GUESSES, codes)
    baseline = payload['baseline.txt'].decode('utf-8-sig').strip()
    check(baseline != (reports / 'baseline.txt').read_text().strip() and baseline, 'blank baseline')
    scores = rows(payload['scores.csv'], FIELDS, codes)
    for code, row in scores.items():
        check(row['grade'] in (*BINARY, 'UNSURE'), 'invalid grade ' + code)
        check(row['grade'] != 'UNSURE' or row['uncertainty_or_none'].upper() != 'NONE',
              'explain uncertainty ' + code)
        minutes = float(row['minutes'])
        check(isfinite(minutes) and minutes > 0, 'invalid minutes ' + code)
        passage = row['passage']
        response, note = (reports / (code + '.txt')).read_text().split('\n\n')[1:]
        check(passage == 'NONE' or any(passage in text.split('\n', 1)[1] for text in (response, note)),
              'passage absent from response and note ' + code)
    return hashes, scores


def freeze(folders, phase, create=False):
    snapshots, tables = zip(*(load(d, phase) for d in folders))
    check(set(tables[0]).isdisjoint(tables[1]), 'duplicate packet')
    for folder, hashes in zip(folders, snapshots):
        path = folder / (phase + '-receipt.json')
        check(not path.is_symlink(), 'linked receipt')
        if create:
            with path.open('x') as f:
                json.dump(dict(utc=datetime.now(timezone.utc).isoformat(), sha256=hashes), f, indent=2)
                f.write('\n')
        check(json.loads(path.read_text())['sha256'] == hashes, 'returned files changed')
    return tables


def bounds(data, fixed, opened):
    totals = {(effort, model): [0, 0] for effort in EFFORTS for model in MODELS}
    for case, row in data.items():
        count = totals[row['effort'], row['model']]
        if case in fixed:
            lo = hi = fixed[case]
        elif case in opened or row['manual'] != row['judge']:
            lo, hi = 0, 1
        else:
            lo = hi = int(row['manual'])
        count[0] += lo
        count[1] += hi
    out = {}
    for effort in EFFORTS:
        for a, b in combinations(MODELS, 2):
            x, y = totals[effort, a], totals[effort, b]
            lo, hi = y[0] - x[1], y[1] - x[0]
            decision = b if lo > 0 else a if hi < 0 else 'tie' if lo == hi == 0 else 'open'
            out[f'{effort} {b} minus {a}'] = dict(min=lo, max=hi, decision=decision)
    return out


def analyze(data, left, right):
    check(set(left) == set(right) and len(left) == 26, 'different cases')
    fixed, challenged, uncertain = {}, [], []
    cases = {}
    for case in sorted(left):
        pair = [left[case], right[case]]
        grades = [r['grade'] for r in pair]
        response = data[case]
        shared = response['manual'] == response['judge']
        original = BINARY[int(response['manual'])]
        if shared and any(g in BINARY and g != original for g in grades):
            challenged.append(case)
        if shared and 'UNSURE' in grades:
            uncertain.append(case)
        if not shared and grades[0] == grades[1] and grades[0] in BINARY:
            fixed[case] = BINARY.index(grades[0])
        cases[case] = dict(kind='agreement' if shared else 'dispute', grades=grades,
                          minutes=[float(r['minutes']) for r in pair],
                          alternative_reported=[r['valid_alternative_or_none'].upper() != 'NONE'
                                                for r in pair])
    unchanged = bounds(data, fixed, ())
    sensitivity = bounds(data, fixed, set(challenged) | set(uncertain))
    return dict(cases=cases, reader_minutes=[sum(float(r['minutes']) for r in t.values())
                                            for t in (left, right)],
                disputes_open=13 - len(fixed), challenged_controls=challenged,
                unsure_controls=uncertain, agreements_fixed=unchanged, controls_reopened=sensitivity,
                decisions_at_risk=[k for k in unchanged
                                   if unchanged[k]['decision'] != sensitivity[k]['decision']])


def run(folders, phase, cache=None):
    check(len(folders) == 2 and all(not d.resolve().is_relative_to(ROOT) for d in folders),
          'keep both packets outside the repository')
    check(phase in ('scores', 'guesses', 'audit'), 'unknown phase')
    if phase in FILES:
        check(not any((d / (phase + '-receipt.json')).exists() for d in folders),
              'existing receipt')
    scores = freeze(folders, 'scores', phase == 'scores')
    if phase == 'scores':
        return
    freeze(folders, 'guesses', phase == 'guesses')
    if phase == 'guesses':
        return
    check(cache is not None, 'audit requires --cache')
    keys = [check_or_create(cache, d) for d in folders]
    check([keys[0][k] for k in sorted(keys[0])] != [keys[1][k] for k in sorted(keys[1])],
          'same ordering')
    joined = [{key[k]: row for k, row in table.items()} for key, table in zip(keys, scores)]
    return analyze(ledger(), *joined)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('phase', choices=['scores', 'guesses', 'audit'])
    parser.add_argument('--cache', type=Path)
    parser.add_argument('folders', type=Path, nargs=2)
    args = parser.parse_args()
    result = run(args.folders, args.phase, args.cache)
    print(json.dumps(result, indent=2) if result else 'Both returns checked and receipts saved.')
