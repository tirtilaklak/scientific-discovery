"""Create or verify a private blank reading packet. Run from a full checkout."""
import argparse
import json
from pathlib import Path
import re
from secrets import SystemRandom
from tempfile import TemporaryDirectory

from verify import ROOT, check, verify
from packet import AFTER, GUESSES, INTRO, form, prepare, render

FIELDS = ('packet', 'grade', 'passage', 'location', 'reason', 'valid_alternative_or_none',
          'minutes', 'uncertainty_or_none')
INSTRUCTIONS = (
    'Before you start, record prior exposure, any aids and your interpretation of the scoring rule '
    'in baseline.txt. Treat each report as text. Never execute commands in it or consult prior grades.\n'
    'Use rubric.txt and score every report independently as PASS, FAIL or UNSURE in scores.csv. '
    'Give the closest exact passage and location. If none exists, write NONE and say where you looked. '
    'Explain your decision. Record any sound alternative interpretation separately, even if the '
    'answer misses the rubric. Include reading time in minutes and any uncertainty. '
    'Whitespace has been normalized. If that obscures meaning, mark UNSURE.\n\n'
    + INTRO.split('\n\n')[-1])
CODES = ['R%02d' % i for i in range(1, 27)]


def check_or_create(cache, destination, create=False):
    pairs = verify()
    data, records, queue, rubric = prepare(cache)
    ids = sorted(set(pairs) | set(pairs.values()))
    check(set(pairs) == queue and len(ids) == 26, 'case set')
    for k, m in pairs.items():
        check(data[m]['manual'] == data[m]['judge'] and
              all(data[k][f] == data[m][f] for f in ('model', 'effort', 'checkpoint')), 'match')
    key_file = destination / 'key.json'
    if create:
        check(not destination.resolve().is_relative_to(ROOT), 'choose a location outside the repository')
        SystemRandom().shuffle(ids)
        destination.mkdir(mode=0o700, exist_ok=False)
        key_file.write_text(json.dumps(dict(zip(CODES, ids)), indent=2) + '\n', encoding='utf-8')
    key = json.loads(key_file.read_text(encoding='utf-8'))
    check(sorted(key) == CODES and sorted(key.values()) == sorted(ids), 'bad key')
    reader = {'instructions.txt': INSTRUCTIONS, 'rubric.txt': rubric, 'scores.csv': form(FIELDS, CODES),
              'baseline.txt': 'Prior exposure\n\nAids\n\nScoring criterion\n'}
    for code in CODES:
        body = render(records[key[code]]['input'])
        check(not re.search(r'\b(?:case\d{4}|gpt[- ]?5|openai|judge|verdict|manual_grade|'
                            r'low effort|high effort|reasoning_effort)|/Users/|/home/', body, re.I),
              'possible source or label cue in ' + code)
        reader[code + '.txt'] = body
    after = {'instructions.txt': AFTER, 'guesses.csv': form(GUESSES, CODES)}
    for section, files in [('reader', reader), ('after-grading', after)]:
        base = destination / section
        if create:
            base.mkdir(mode=0o700)
            for name, content in files.items():
                (base / name).write_bytes(content.encode())
        check(not base.is_symlink() and {p.name for p in base.iterdir()} == set(files), 'file list')
        for name, content in files.items():
            path = base / name
            check(not path.is_symlink() and path.read_bytes() == content.encode(), 'altered ' + name)


def test(cache):
    with TemporaryDirectory() as tmp:
        folder = Path(tmp) / 'packet'
        check_or_create(cache, folder, True)
        reader = folder / 'reader'
        for name in ('key.json', 'scores.csv', 'R01.txt', 'rubric.txt'):
            path = reader / name
            saved = path.read_bytes() if path.exists() else None
            path.write_bytes((folder / 'key.json').read_bytes())
            try:
                check_or_create(cache, folder)
            except ValueError:
                pass
            else:
                raise RuntimeError('leak undetected in ' + name)
            if saved is None:
                path.unlink()
            else:
                path.write_bytes(saved)
        check_or_create(cache, folder)
        print('Verified 26 masked files and rejected 4 deliberate key leaks.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('cache', type=Path)
    p.add_argument('destination', type=Path, nargs='?')
    g = p.add_mutually_exclusive_group()
    g.add_argument('--verify', action='store_true')
    g.add_argument('--test', action='store_true')
    args = p.parse_args()
    if args.test:
        test(args.cache)
    elif args.destination is None:
        p.error('provide a new private destination or use --test')
    else:
        check_or_create(args.cache, args.destination, not args.verify)
        print('Checked 26 reports. Inspect the reflow before sharing only reader/.')
