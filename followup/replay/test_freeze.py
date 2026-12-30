"""Synthetic fixtures only. No original records, network, or published tallies."""
from contextlib import chdir
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import freeze

HERE = Path(__file__).resolve().parent


class TestReceipt(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.enterContext(chdir(temp.name))
        self.code, self.notes = Path('secret-name.py'), Path('private-notes.md')
        self.code.write_bytes(b'pass')
        self.notes.write_bytes(b'synthetic only')
        self.pins = self.enterContext(patch.dict(freeze.PINS, {}, clear=True))

    def report(self, study):
        template = (HERE / (study + '.json')).read_bytes()
        with self.assertRaises(ValueError):
            freeze.check.load(template)
        d = json.loads(template)
        c = dict(tasks=4, expert_pairs=3, missed=2) if study == 'browser' else dict(
            questions=2, models=3, splits=1, same=1, reverse=1, tie_change=1)
        self.assertEqual(set(d['counts']), set(c))
        d['counts'] = c
        freeze.REPORT.write_text(json.dumps(d))

    def file(self, name, data):
        p = Path(name)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        return p

    def test_browser(self):
        self.report('browser')
        for name, data in [
            ('splits', b'task_id,benchmark,split\nx,bench_l1,test\ny,bench_l2,dev\n'),
            ('annotations', b'benchmark,model_name,task_id\nbench,m,x.resized.improved\n'
                            b'bench,m,x.resized.improved\nbench,m,y\n')]:
            self.file('data/' + name + '.csv', data)
            self.pins[name] = sha256(data).hexdigest()
        path = 'judgments/bench/m/functional/x.resized.improved.json'
        value = b'{"synthetic":true}'
        j = self.file(path, value)
        self.pins['functional'] = sha256(path.encode() + b'\0' + sha256(value).digest()).hexdigest()
        args = Path('.'), self.code, self.notes
        freeze.run(*args)
        freeze.run(*args, verify=True)
        before = freeze.RECEIPT.read_bytes()
        self.assertFalse(freeze.RECEIPT.stat().st_mode & 0o222)
        for s in (b'secret-name', b'private-notes', b'judgments/', b'counts', b'expert_pairs'):
            self.assertNotIn(s, before)
        with self.assertRaises(FileExistsError):
            freeze.run(*args)
        self.assertEqual(before, freeze.RECEIPT.read_bytes())
        for p in (j, self.code, self.notes, freeze.REPORT, Path('data/splits.csv')):
            original = p.read_bytes()
            p.write_bytes(original + b' ')
            with self.assertRaises(ValueError):
                freeze.run(*args, verify=True)
            p.write_bytes(original)

    def test_science(self):
        self.report('science')
        p = self.file('source.csv', b'synthetic\n')
        self.pins['trivia'] = sha256(p.read_bytes()).hexdigest()
        args = p, self.code, self.notes
        freeze.run(*args)
        freeze.run(*args, verify=True)
        p.write_bytes(b'other')
        with self.assertRaises(ValueError):
            freeze.run(*args, verify=True)

    def test_bad_reports(self):
        self.report('browser')
        raw = freeze.REPORT.read_text()
        for bad in (raw[:-1] + ',"study":"browser"}', raw.replace('"missed": 2', '"missed": 4'),
                    raw.replace('"missed": 2', '"missed": true'), raw.replace('b6d17e', 'wrong')):
            freeze.REPORT.write_text(bad)
            with self.assertRaises(ValueError):
                freeze.run(Path('.'), self.code, self.notes)
            self.assertFalse(freeze.RECEIPT.exists())


if __name__ == '__main__':
    unittest.main()
