"""Copy Qt 6.8.3 compiled QML/JS units and inventory their structural metadata."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import struct


def read_table(unit, count, start):
    if count > len(unit) // 4 or start > len(unit) - 4 * count:
        raise ValueError('Invalid table range')
    return struct.unpack_from(f'<{count}I', unit, start)


def parse_unit(data, offset):
    version, qt_version, _, size = struct.unpack_from('<IIqI', data, offset + 8)
    if qt_version != 0x060803 or not 248 <= size <= len(data) - offset:
        raise ValueError('Outside the Qt 6.8.3 unit profile')
    unit = data[offset:offset + size]
    flags, strings_count, strings_start, functions_count, functions_start = struct.unpack_from('<5I', unit, 108)
    source_index, url_index, qml_offset = struct.unpack_from('<3I', unit, 236)
    strings = []
    for start in read_table(unit, strings_count, strings_start):
        count = struct.unpack_from('<i', unit, start)[0]
        end = start + 4 + count * 2
        if count < 0 or end + 2 > len(unit) or unit[end:end + 2] != b'\x00\x00':
            raise ValueError('Invalid UTF-16 string record')
        strings.append(unit[start + 4:end].decode('utf-16-le', errors='replace'))
    functions = []
    for start in read_table(unit, functions_count, functions_start):
        code_offset, code_size, name_index = struct.unpack_from('<3I', unit, start)
        if start + code_offset + code_size > len(unit):
            raise ValueError('Invalid function code range')
        name = strings[name_index]
        functions.append({'name': name if re.fullmatch(r'[\w$<>.-]{1,120}', name) else None,
                          'bytecode_bytes': code_size})
    qml_objects = struct.unpack_from('<I', unit, qml_offset + 8)[0] if qml_offset else None
    source = next((strings[i] for i in (url_index, source_index) if i < len(strings)
                   and re.fullmatch(r'[:/\w.-]{1,220}\.(?:qml|js)', strings[i])), None)
    stored_digest = unit[76:92]
    metadata = {'format_version': version, 'qt_version': '6.8.3', 'flags': flags, 'source': source,
                'strings': strings_count, 'functions': functions, 'qml_objects': qml_objects,
                'unit_checksum_matches': hashlib.md5(unit[92:], usedforsecurity=False).digest() == stored_digest}
    return unit, metadata


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    data = args.binary.read_bytes()
    units = []
    rejected = []
    args.output.mkdir(parents=True, exist_ok=True)
    for match in re.finditer(b'qv4cdata', data):
        offset = match.start()
        try:
            unit, metadata = parse_unit(data, offset)
        except (ValueError, IndexError, struct.error) as error:
            rejected.append({'offset': hex(offset), 'reason': str(error)})
            continue
        filename = f'{offset:08x}.qv4c'
        (args.output / filename).write_bytes(unit)
        units.append({'offset': hex(offset), 'file': filename, 'bytes': len(unit),
                      'sha256': hashlib.sha256(unit).hexdigest(), **metadata})
    args.manifest.write_text(json.dumps({'binary_sha256': hashlib.sha256(data).hexdigest(),
                                         'units': units, 'rejected': rejected}, indent=2), encoding='utf-8')
    print(f'{len(units)} compiled units, {len(rejected)} rejected markers')


if __name__ == '__main__':
    main()
