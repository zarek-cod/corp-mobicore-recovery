import importlib.util
from pathlib import Path
import unittest


TOOL = Path(__file__).resolve().parents[2] / 'tools' / 'phase4' / 'qt_native_contracts.py'
SPEC = importlib.util.spec_from_file_location('qt_native_contracts', TOOL)
CONTRACTS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CONTRACTS)


class NativeContractTests(unittest.TestCase):
    def setUp(self):
        self.builtins = CONTRACTS.read_builtins('''
            F(Bool, 1, bool)
            F(Int, 2, int)
            F(Void, 43, void)
            F(QColor, 0x1003, QColor)
        ''')

    def test_hex_type_and_unresolved_named_type(self):
        self.assertEqual(CONTRACTS.type_name(4099, [], self.builtins), 'QColor')
        self.assertEqual(CONTRACTS.type_name(0x80000001, ['X', 'Named*'], self.builtins), 'Named*')
        self.assertIsNone(CONTRACTS.type_name(0x80000002, ['X'], self.builtins))

    def test_metadata_interpretation_keeps_raw_flags_and_signal_indices(self):
        meta = {'class': 'mobicore::Item', 'metacall_rva': 100,
                'methods': [{'name': 'changed', 'args': ['width'], 'flags': 6, 'type_ids': [43, 2]}],
                'properties': [{'name': 'color', 'flags': 3, 'type_id': 4099, 'notify_index': 0},
                               {'name': 'active', 'flags': 1, 'type_id': 1, 'notify_index': 0x70000001}]}
        resolved = CONTRACTS.interpret(meta, ['Item', 'activeChanged'], self.builtins)
        self.assertEqual(resolved['methods'][0]['kind'], 'signal')
        self.assertEqual(resolved['properties'][0]['notify'], 'changed')
        self.assertEqual(resolved['properties'][1]['notify'], 'activeChanged')
        self.assertEqual(resolved['properties'][0]['flags'], 3)
        self.assertIn('"void(int)"', CONTRACTS.emit_header([resolved]))


if __name__ == '__main__':
    unittest.main()
