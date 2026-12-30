"""Make or verify an offline receipt. No tally or comparison with published counts."""
import argparse
import csv
from datetime import datetime, timezone
from hashlib import sha256, file_digest
import io
import json
import os
from pathlib import Path
import check

PINS = {
    'annotations': '155be0e6530d190c14a056f0195aaafa081c2a45a36e8f72b922c9fdc6838367',
    'splits': '42bfeef886c1d7b216d31a6c8e9f7af58a6c4bd4d236df9f230e24c558c2499d',
    'functional': 'aba9496be36d066e4f24231bd22abd0a441e0d209205347dffa1ef9721830c0c',
    'trivia': '0b1dce9f0202eb2101e3645817732db2f5d640fe7c7e3920ca07fa2af269e703',
}
REPORT = Path('ozdem-replay-v1.json')
RECEIPT = Path('receipt.json')


def digest(path):
    if not path.is_file() or not path.stat().st_size:
        raise ValueError('A required file is missing or empty.')
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').digest()


def pin(name, value):
    if value != PINS[name]:
        raise ValueError('Source bytes differ from the release. Check the revision and line endings.')
    return value


def inputs(study, root):
    if study == 'science':
        return {'trivia': pin('trivia', digest(root).hex())}
    hashes = {}

    def rows(name):
        data = (root / 'data' / (name + '.csv')).read_bytes()
        hashes[name] = pin(name, sha256(data).hexdigest())
        return csv.DictReader(io.StringIO(data.decode('utf-8'), newline=''))

    # Recreate the file inventory only. No grades, goals or rewards are read as fields.
    split = {r['task_id']: r['benchmark'] for r in rows('splits') if r['split'] == 'test'}
    inventory = {}
    for r in rows('annotations'):
        task, model = r['task_id'], r['model_name']
        key = task.replace('.resized', '').replace('.improved', '')
        if key in split:
            inventory[split[key], task, model] = f"judgments/{r['benchmark']}/{model}/functional/{task}.json"
    combined = sha256()
    for _, name in sorted(inventory.items()):
        combined.update(name.encode() + b'\0' + digest(root / name))
    hashes['functional'] = pin('functional', combined.hexdigest())
    return hashes


def record(source, code, methods):
    with REPORT.open('rb') as stream:
        raw = stream.read(4096)
    d = check.load(raw)
    if len({p.resolve() for p in (code, methods, REPORT)}) != 3:
        raise ValueError('Supply separate implementation, methods and count files.')
    return dict(version=1, protocol=d['protocol'], study=d['study'], source=d['source'],
                sha256=dict(code=digest(code).hex(), methods=digest(methods).hex(),
                            report=sha256(raw).hexdigest(), inputs=inputs(d['study'], source),
                            checker=digest(Path(check.__file__)).hex(),
                            tool=digest(Path(__file__)).hex()))


def stamp(data, utc):
    return (json.dumps(dict(data, recorded_utc=utc), sort_keys=True, indent=2) + '\n').encode()


def run(source, code, methods, verify=False):
    data = record(source, code, methods)
    if verify:
        with RECEIPT.open('rb') as stream:
            original = stream.read(8193)
        if len(original) > 8192:
            raise ValueError('Receipt too large.')
        utc = json.loads(original, object_pairs_hook=check.unique)['recorded_utc']
        datetime.strptime(utc, '%Y-%m-%dT%H:%M:%SZ')
        if original != stamp(data, utc):
            raise ValueError('Mismatch. Check the frozen files and tool version.')
        return
    utc = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    with RECEIPT.open('xb') as out:
        out.write(stamp(data, utc))
        out.flush()
        os.fsync(out.fileno())
    RECEIPT.chmod(0o444)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path, help='AgentRewardBench root or TriviaQA V1 CSV')
    p.add_argument('code', type=Path, help='implementation file or saved source archive')
    p.add_argument('methods', type=Path, help='methods and disclosures')
    p.add_argument('--verify', action='store_true')
    args = p.parse_args()
    try:
        run(**vars(args))
    except FileExistsError:
        p.exit(1, 'A receipt already exists. Verify it or use a separate directory.\n')
    except (OSError, KeyError, ValueError, TypeError, RecursionError):
        p.exit(1, 'Check the count file, pinned inputs, code and methods. Verification needs the original receipt.\n')
    print('File hashes match.' if args.verify else 'Receipt created. Preserve this version before comparison.')
