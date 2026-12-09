import importlib.util
from pathlib import Path
import unittest


MODULE = Path(__file__).resolve().parents[2] / 'tools' / 'phase4' / 'ifps_recovery.py'
SPEC = importlib.util.spec_from_file_location('ifps_recovery', MODULE)
IFPS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(IFPS)


class SetOrderingTests(unittest.TestCase):
    def test_only_typed_set_literals_outside_quotes_are_reversed(self):
        listing = ('.type(export) set(4) FONTSET\n'
                   'assign Var1, FONTSET(0b0001)\n'
                   'assign Var2, OTHER(0b0001)\n'
                   'assign Var3, String("say \\" FONTSET(0b0001)")\n')
        self.assertEqual(IFPS.normalize_set_order(listing), listing.replace('Var1, FONTSET(0b0001)',
                                                                          'Var1, FONTSET(0b1000)'))

    def test_invalid_width_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Wrong set literal width'):
            IFPS.normalize_set_order('.type set(4) FONTSET\nassign Var1, FONTSET(0b1)\n')


if __name__ == '__main__':
    unittest.main()
