"""Compare two offline Inno extractions and inventory installer evidence."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct


IFPS_MAGIC = b'IFPS'
SECTIONS = re.compile(r'^\[([A-Za-z]+)\]$')


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def entry(path):
    return {'bytes': path.stat().st_size, 'sha256': sha256(path)}


def tree(root, names):
    files = {}
    for canonical, relative in names.items():
        directory = root / relative
        if not directory.is_dir():
            raise ValueError(f'Extraction directory is absent: {directory}')
        for path in sorted(directory.rglob('*')):
            if path.is_symlink():
                raise ValueError(f'Unexpected symbolic link: {path}')
            if path.is_file():
                name = f'{canonical}/{path.relative_to(directory).as_posix()}'
                files[name] = entry(path)
    return files


def section_counts(text):
    counts = Counter()
    section = None
    for raw_line in text.splitlines():
        line = raw_line.strip()
        match = SECTIONS.fullmatch(line)
        if match:
            section = match[1]
            counts.setdefault(section, 0)
        elif section and line and not line.startswith(';'):
            counts[section] += 1
    return dict(counts)


def ifps(path):
    with path.open('rb') as stream:
        data = stream.read(28)
    if len(data) != 28 or data[:4] != IFPS_MAGIC:
        raise ValueError('Missing IFPS header')
    build, types, procedures, globals_, entry_point, imports_size = struct.unpack_from('<6I', data, 4)
    return dict(entry(path), magic='IFPS', build=build, types=types, procedures=procedures,
                globals=globals_, entry_point=entry_point, imports_size=imports_size)


def inventory(setup, reference, extraction):
    baseline = tree(reference, {'app': 'app', 'tmp': 'tmp'})
    extracted = tree(extraction, {'app': '{app}', 'tmp': '{tmp}'})
    generated = extraction / 'install_script.iss'
    compiled = extraction / 'embedded' / 'CompiledCode.bin'
    intersection = baseline.keys() & extracted.keys()
    mismatched = sorted(name for name in intersection if baseline[name] != extracted[name])
    return {
        'installer': dict(entry(setup), file=setup.name),
        'reference_files': len(baseline),
        'extracted_files': len(extracted),
        'identical': len(intersection) - len(mismatched),
        'changed': mismatched,
        'reference_only': sorted(baseline.keys() - extracted.keys()),
        'new_only': sorted(extracted.keys() - baseline.keys()),
        'generated_iss': dict(entry(generated), sections=section_counts(generated.read_text(encoding='utf-8-sig'))),
        'compiled_pascal_script': ifps(compiled),
        'files': extracted,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('installer', 'reference', 'extraction', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    try:
        result = inventory(args.installer, args.reference, args.extraction)
        args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
