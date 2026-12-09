"""Disassemble an Inno PascalScript copy and compare a round-trip assembly."""

import argparse
import hashlib
import json
from pathlib import Path
from itertools import zip_longest
import re

from refinery.lib.inno.ifps import IFPSFile


SET_TYPE = re.compile(r'^\.type(?:\([^\r\n)]*\))?\s+set\((\d+)\)\s+(\w+)\s*$', re.MULTILINE)
ASSEMBLY_TOKEN = re.compile(r'"(?:\\.|[^"\\])*"|\b(\w+)\(0b([01]+)\)')


def normalize_set_order(listing):
    """Adapt set literals from the IFPSTools.NET 2.0.5 renderer to its assembler."""
    widths = {name: int(width) for width, name in SET_TYPE.findall(listing)}

    def reverse(token):
        name, bits = token.groups()
        if name not in widths:
            return token[0]
        if len(bits) != widths[name]:
            raise ValueError(f'Wrong set literal width for {name}')
        return f'{name}(0b{bits[::-1]})'

    return ASSEMBLY_TOKEN.sub(reverse, listing)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def code(function):
    return b''.join(instruction.encoded for instruction in function.body or ())


def compare(original, reassembled, original_bytes, reassembled_bytes):
    bodies, names, missing = [], [], []
    for index, (before, after) in enumerate(zip_longest(original.functions, reassembled.functions)):
        if before is None or after is None:
            missing.append(index)
            continue
        if before.name != after.name:
            names.append({'index': index, 'original': before.name, 'reassembled': after.name})
        if before.body is None or after.body is None:
            if (before.body is None) != (after.body is None):
                missing.append(index)
        elif code(before) != code(after):
            bodies.append({'index': index, 'name': before.name})
    return {
        'sha256': sha(reassembled_bytes), 'bytes': len(reassembled_bytes),
        'identical_bytes': original_bytes == reassembled_bytes,
        'differing_file_bytes': sum(a != b for a, b in zip_longest(original_bytes, reassembled_bytes)),
        'changed_body_rows': bodies, 'changed_names': names, 'missing_rows': missing,
    }


def inventory(script, data):
    procedures = []
    for index, function in enumerate(script.functions):
        body = code(function)
        procedures.append({'index': index, 'name': function.name, 'declaration': repr(function),
                           'instructions': len(function.body or ()), 'is_external': function.body is None,
                           'bytecode_sha256': sha(body) if function.body is not None else None})
    return {
        'sha256': sha(data), 'bytes': len(data), 'ifps_build': script.version, 'types': script.count_types,
        'functions': len(procedures), 'globals': script.count_variables, 'entry': script.entry,
        'internal_bodies': sum(not row['is_external'] for row in procedures),
        'instructions': sum(row['instructions'] for row in procedures), 'procedures': procedures,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bytecode', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--reassembled', type=Path)
    parser.add_argument('--ifpstools-listing', type=Path)
    args = parser.parse_args()
    try:
        data = args.bytecode.read_bytes()
        script = IFPSFile.Parse(data, 'cp1252')
        result = inventory(script, data)
        if args.reassembled:
            rebuilt = args.reassembled.read_bytes()
            result['roundtrip'] = compare(script, IFPSFile.Parse(rebuilt, 'cp1252'), data, rebuilt)
        args.output.mkdir(parents=True, exist_ok=True)
        if args.ifpstools_listing:
            listing = args.ifpstools_listing.read_text(encoding='utf-8-sig')
            (args.output / 'roundtrip-normalized.txt').write_text(
                normalize_set_order(listing), encoding='utf-8', newline='\r\n')
        (args.output / 'compiled-disassembly.txt').write_text(script.disassembly(True), encoding='utf-8', newline='\n')
        (args.output / 'ifps-inventory.json').write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    except (OSError, ValueError, EOFError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
