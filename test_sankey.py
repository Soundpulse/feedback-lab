import csv
import unittest
from pathlib import Path
from sankey import audit, phrase, GENERIC


class TestAudit(unittest.TestCase):
    def test_patterns(self):
        with Path(__file__).with_name('synthetic.csv').open(encoding='utf8') as f:
            r = audit(csv.DictReader(f), set(GENERIC))
        self.assertEqual((r['input_rows'], r['matched'], len(r['patterns'])), (12, 11, 8))
        self.assertEqual(sum(x['count'] for x in r['paths']), 11)
        self.assertEqual(r['patterns']['Blank']['area']['leaders'], ['(missing)'])
        d = r['patterns']['Stay + Dining']['department']
        self.assertEqual((d['n'], d['top_share'], d['entropy_bits']), (2, .5, 1))
        self.assertEqual(len(d['leaders']), 2)
        self.assertNotIn('Cafe A', str(r))

    def test_generic(self):
        self.assertEqual(phrase(' ＧＯＯＤ！ '), 'good')
        with self.assertRaises(ValueError):
            audit([{'comment': 'Good breakfast'}], {'good'})
