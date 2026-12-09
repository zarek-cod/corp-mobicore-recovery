"""Recover typed UI and media metaobject contracts from a Qt 6.8.3 x64 PE."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'phase3'))
from native_inventory import Binary, MOC_POINTERS, pefile


CLASSES = frozenset({
    'mobicore::CutFrameItem', 'mobicore::DeviceRouter', 'mobicore::ProfileWorkspace',
    'mobicore::SettingsViewModel', 'mobicore::VideoCanvasItem', 'mobicore::ios::IosDeviceMonitor',
})
BUILTIN = re.compile(r'^\s*F\(\w+,\s*(0[xX][0-9a-fA-F]+|\d+),\s*([^,)]+)\)', re.MULTILINE)
PROPERTY_FLAGS = {
    0x1: 'readable', 0x2: 'writable', 0x4: 'resettable', 0x8: 'enum_or_flag', 0x10: 'alias',
    0x100: 'std_cpp_set', 0x400: 'constant', 0x800: 'final', 0x1000: 'designable',
    0x4000: 'scriptable', 0x10000: 'stored', 0x100000: 'user', 0x1000000: 'required',
    0x2000000: 'bindable',
}
METHOD_KIND = ('method', 'signal', 'slot', 'constructor')
METHOD_ACCESS = ('private', 'protected', 'public', 'reserved')


def read_builtins(header):
    types = {int(type_id, 0): name.strip() for type_id, name in BUILTIN.findall(header)}
    if any(types.get(index) != value for index, value in [(1, 'bool'), (2, 'int'), (43, 'void')]):
        raise ValueError('Expected a Qt qmetatype.h with the Qt 6 static type IDs')
    return types


def type_name(raw, strings, builtins):
    if raw & 0x80000000:
        index = raw & 0x7fffffff
        return strings[index] if index < len(strings) and strings[index] else None
    return builtins.get(raw)


def notify_name(raw, methods, strings):
    if raw == 0xffffffff:
        return None
    if raw & 0x70000000 == 0x70000000:
        index = raw & 0x0fffffff
        return strings[index] if index < len(strings) else None
    if raw < len(methods) and methods[raw]['kind'] == 'signal':
        return methods[raw]['name']
    return None


def interpret(meta, strings, builtins):
    methods, properties = [], []
    for index, method in enumerate(meta['methods']):
        result, *parameters = (type_name(i, strings, builtins) for i in method['type_ids'])
        flags = method['flags']
        methods.append(dict(method, index=index, return_type=result, parameter_types=parameters,
                            kind=METHOD_KIND[(flags & 0x0c) >> 2], access=METHOD_ACCESS[flags & 3],
                            is_const=bool(flags & 0x100)))
    for index, prop in enumerate(meta['properties']):
        attributes = [name for bit, name in PROPERTY_FLAGS.items() if prop['flags'] & bit]
        properties.append(dict(prop, index=index, type=type_name(prop['type_id'], strings, builtins),
                               attributes=attributes, notify=notify_name(prop['notify_index'], methods, strings)))
    return dict(meta, methods=methods, properties=properties)


def contracts(binary, builtins):
    relocations = binary.relocations()
    metadata = []
    for meta in binary.moc(relocations):
        if meta['class'] not in CLASSES:
            continue
        _, strings, _, _, _, _, _ = MOC_POINTERS.unpack(binary.read(meta['rva'], MOC_POINTERS.size))
        metadata.append(interpret(meta, binary.moc_strings(strings - binary.base), builtins))
    recovered = {row['class'] for row in metadata}
    if recovered != CLASSES or len(metadata) != len(CLASSES):
        raise ValueError(f'Missing or duplicate UI classes: {sorted(CLASSES - recovered)}')
    return metadata


def cpp_literal(text):
    return json.dumps(text, ensure_ascii=True)


def emit_header(metadata):
    lines = ['#pragma once', '#include <array>', '#include <string_view>', '',
             '// Static contracts derived from Qt metadata in the original Desktop.',
             'namespace mobicore_recovery::contracts {',
             'struct Member { std::string_view name, type, detail; unsigned flags; };', '']
    for meta in metadata:
        name = meta['class'].rsplit('::', 1)[-1]
        lines += [f'namespace {name} {{',
                  f'inline constexpr unsigned metacall_rva = 0x{meta["metacall_rva"]:x};',
                  f'inline constexpr std::array<Member, {len(meta["methods"])}> methods{{{{']
        for method in meta['methods']:
            parameters = ', '.join(t or '?' for t in method['parameter_types'])
            signature = f'{method["return_type"] or "?"}({parameters})'
            lines.append(f'    {{{cpp_literal(method["name"])}, {cpp_literal(signature)}, '
                         f'{cpp_literal(method["kind"])}, 0x{method["flags"]:x}}},')
        lines += ['}};', f'inline constexpr std::array<Member, {len(meta["properties"])}> properties{{{{']
        for prop in meta['properties']:
            lines.append(f'    {{{cpp_literal(prop["name"])}, {cpp_literal(prop["type"] or "?")}, '
                         f'{cpp_literal(prop["notify"] or "")}, 0x{prop["flags"]:x}}},')
        lines += ['}};', '}', '']
    return '\n'.join(lines + ['}', ''])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('desktop', type=Path)
    parser.add_argument('qt_metatype_header', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        binary = Binary(args.desktop)
        header = args.qt_metatype_header.read_bytes()
        metadata = contracts(binary, read_builtins(header.decode('utf-8')))
        args.output.mkdir(parents=True, exist_ok=True)
        result = {'desktop_sha256': hashlib.sha256(binary.data).hexdigest(),
                  'qmetatype_h_sha256': hashlib.sha256(header).hexdigest(), 'classes': metadata}
        (args.output / 'qt-native-contracts.json').write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
        (args.output / 'qt-native-contracts.hpp').write_text(emit_header(metadata), encoding='utf-8', newline='\n')
    except (OSError, ValueError, pefile.PEFormatError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
