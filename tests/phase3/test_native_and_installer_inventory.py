import importlib.util
from pathlib import Path
import struct
import tempfile
import unittest


TOOLS = Path(__file__).resolve().parents[2] / 'tools' / 'phase3'


def load_tool(name):
    spec = importlib.util.spec_from_file_location(name, TOOLS / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


installer = load_tool('installer_inventory')
native = load_tool('native_inventory')


class NativeIndexTests(unittest.TestCase):
    def test_index_keeps_attribution_and_usage_independent(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'functions.tsv'
            path.write_text(
                'artifact\tApp.exe\tABCD\nkind\taddress\tname\tdetail\n'
                'function\t140001000\tFUN_140001000\t1\n'
                'function\t140002000\tFUN_140002000\t1\n'
                'function\t140003000\tFUN_140003000\t1\n'
                'import\t140010000\tDLL\tignored\n', encoding='utf-8')
            digest, rows = native.index_functions(
                path, 0x140000000, {0x1000: ['SomeObject']},
                [{'entries': [0x2000], 'type': '.?AVSomeClass@@'}],
                [(0x1000, 0x1010), (0x3000, 0x3040)],
                [{'unwind_start': 0x3000, 'name': 'D3D11CreateDevice'}])
        self.assertEqual(digest, 'abcd')
        self.assertEqual([r['classification'] for r in rows], [
            'qt_moc_metacall', 'rtti_vftable_member', 'unattributed'])
        self.assertEqual(rows[-1]['related_imports'], ['D3D11CreateDevice'])
        self.assertTrue(rows[-1]['unwind_start'])

    def test_metaobject_revision_12_and_bad_string_index(self):
        binary = native.Binary.__new__(native.Binary)

        def read(rva, size):
            offset = rva - 0x1000
            return words[offset:offset + size] if native.valid_span(offset, size, len(words)) else b''

        binary.read = read
        fields = [12, 0, 0, 0, 1, 14, 1, 23, 0, 0, 0, 0, 0, 1]
        methods = [1, 1, 20, 2, 6, 0]
        parameters = [43, 2, 3]
        props = [4, 2, 1, 0, 0]
        words = struct.pack('<28I', *(fields + methods + parameters + props))
        strings = ['Item', 'changed', '', 'count', 'value']
        layout = binary.moc_layout(0x1000, strings)
        self.assertEqual(layout['methods'][0]['args'], ['count'])
        self.assertEqual(layout['properties'][0]['name'], 'value')
        self.assertIsNone(binary.moc_layout(0x1000, strings[:-1]))


class InstallerInventoryTests(unittest.TestCase):
    def test_hash_comparison_reports_extra_and_modified(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            reference, extraction = root / 'reference', root / 'extraction'
            for folder in (reference / 'app', reference / 'tmp', extraction / '{app}',
                           extraction / '{tmp}', extraction / 'embedded'):
                folder.mkdir(parents=True)
            setup = root / 'setup.exe'
            setup.write_bytes(b'only compared as bytes')
            (reference / 'app' / 'changed').write_bytes(b'a')
            (extraction / '{app}' / 'changed').write_bytes(b'b')
            (reference / 'app' / 'same').write_bytes(b'')
            (extraction / '{app}' / 'same').write_bytes(b'')
            (extraction / '{tmp}' / 'new').write_bytes(b'c')
            (extraction / 'install_script.iss').write_text('; Generated\n[Files]\nSource=a\n', encoding='utf-8-sig')
            script = extraction / 'embedded' / 'CompiledCode.bin'
            script.write_bytes(b'IFPS' + struct.pack('<6I', 23, 64, 182, 79, 0, 0))
            result = installer.inventory(setup, reference, extraction)
            self.assertEqual(result['identical'], 1)
            self.assertEqual(result['changed'], ['app/changed'])
            self.assertEqual(result['new_only'], ['tmp/new'])
            self.assertEqual(result['generated_iss']['sections'], {'Files': 1})
            self.assertEqual(result['compiled_pascal_script']['procedures'], 182)
            script.write_bytes(b'IFPS\0')
            with self.assertRaisesRegex(ValueError, 'IFPS header'):
                installer.ifps(script)


if __name__ == '__main__':
    unittest.main()
