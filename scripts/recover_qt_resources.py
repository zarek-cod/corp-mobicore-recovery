"""Extract Qt RCC records from x64 PE files by reading registration calls."""

import argparse
from compression import zstd
import hashlib
import json
from os.path import isreserved
from pathlib import Path
import re
import struct
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'dependencies/tools/python'))
import pefile
from capstone import Cs, CS_ARCH_X86, CS_MODE_64
from capstone.x86_const import X86_OP_IMM, X86_OP_MEM, X86_OP_REG, X86_REG_RIP


def registrations(pe):
    image_base = pe.OPTIONAL_HEADER.ImageBase
    iat = {
        function.address
        for dll in pe.DIRECTORY_ENTRY_IMPORT
        for function in dll.imports
        if function.name and b'qRegisterResourceData' in function.name
    }
    decoder = Cs(CS_ARCH_X86, CS_MODE_64)
    decoder.detail = True
    code = [(image_base + section.VirtualAddress, section.get_data()) for section in pe.sections
            if section.Characteristics & 0x20000000]
    thunks = set()
    for base, data in code:
        for match in re.finditer(rb'\xff\x25(?=.{4})', data, re.DOTALL):
            offset = match.start()
            if base + offset + 6 + struct.unpack_from('<i', data, offset + 2)[0] in iat:
                thunks.add(base + offset)
    for base, data in code:
        for match in re.finditer(rb'\xff[\x15\x25]|[\xe8\xe9]', data):
            offset = match.start()
            indirect = data[offset] == 0xff
            length = 6 if indirect else 5
            if offset + length > len(data):
                continue
            call = base + offset
            target = call + length + struct.unpack_from('<i', data, offset + length - 4)[0]
            if target not in (iat if indirect else thunks):
                continue
            for start in range(max(0, offset - 44), offset):
                instructions = list(decoder.disasm(data[start:offset], base + start))
                if not instructions or instructions[-1].address + instructions[-1].size != call:
                    continue
                args = {}
                for ins in instructions:
                    if len(ins.operands) != 2 or ins.operands[0].type != X86_OP_REG:
                        continue
                    dst, src = ins.operands
                    register = ins.reg_name(dst.reg)
                    if ins.mnemonic == 'lea' and src.type == X86_OP_MEM and src.mem.base == X86_REG_RIP:
                        args[register] = ins.address + ins.size + src.mem.disp
                    if ins.mnemonic == 'mov' and src.type == X86_OP_IMM:
                        args[register] = src.imm
                if args.get('ecx') in (1, 2, 3) and {'rdx', 'r8', 'r9'} <= args.keys():
                    yield call, args['ecx'], *(args[reg] - image_base for reg in ('rdx', 'r8', 'r9'))
                    break


def resource_records(pe, version, tree, names, blobs):
    entry_size = 14 if version == 1 else 22
    pending = [(0, ())]
    visited = set()
    while pending:
        index, parts = pending.pop()
        if index in visited or len(visited) >= 20000:
            raise ValueError('Invalid or oversized resource tree')
        visited.add(index)
        raw = pe.get_data(tree + entry_size * index, entry_size)
        name_offset, flags = struct.unpack_from('>IH', raw)
        if index:
            length = struct.unpack('>H', pe.get_data(names + name_offset, 2))[0]
            name = pe.get_data(names + name_offset + 6, length * 2).decode('utf-16-be')
            if name in ('', '.', '..') or any(c in name for c in '/\\:\x00') or isreserved(name):
                raise ValueError('Unsafe path in resource tree')
            parts = (*parts, name)
        if flags & 2:
            count, first = struct.unpack_from('>II', raw, 6)
            if count > 20000 or first + count > 20000:
                raise ValueError('Invalid resource child range')
            pending.extend((child, parts) for child in reversed(range(first, first + count)))
            continue
        territory, language, blob_offset = struct.unpack_from('>HHI', raw, 6)
        length = struct.unpack('>I', pe.get_data(blobs + blob_offset, 4))[0]
        if length > len(pe.__data__):
            raise ValueError('Invalid stored RCC length')
        payload = pe.get_data(blobs + blob_offset + 4, length)
        if len(payload) != length:
            raise ValueError('Incomplete RCC record')
        if flags & 4:
            payload = zstd.decompress(payload)
        elif flags & 1:
            expected = struct.unpack_from('>I', payload)[0]
            payload = zlib.decompress(payload[4:])
            if len(payload) != expected:
                raise ValueError('Invalid zlib RCC length')
        yield parts, territory, language, flags, blob_offset, payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('manifest', type=Path)
    args = parser.parse_args()
    pe = pefile.PE(str(args.binary))
    if pe.FILE_HEADER.Machine != 0x8664:
        parser.error('an x64 PE file is required')
    items = []
    groups = []
    seen = set()
    for call, version, tree, names, blobs in registrations(pe):
        if (tree, names, blobs) in seen:
            continue
        seen.add((tree, names, blobs))
        group = {'call': hex(call), 'version': version, 'tree_rva': hex(tree),
                 'names_rva': hex(names), 'data_rva': hex(blobs)}
        groups.append(group)
        try:
            records = list(resource_records(pe, version, tree, names, blobs))
        except (ValueError, struct.error, pefile.PEFormatError, zlib.error, zstd.ZstdError) as error:
            group['error'] = str(error)
            continue
        for parts, territory, language, flags, offset, payload in records:
            relative = Path(hex(tree), f'{territory}-{language}', *parts)
            target = args.output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists() and target.read_bytes() != payload:
                raise ValueError(f'Conflicting resource: {relative}')
            target.write_bytes(payload)
            items.append({'resource': ':/' + '/'.join(parts), 'file': relative.as_posix(),
                          'bytes': len(payload), 'flags': flags, 'record_rva': hex(blobs + offset),
                          'sha256': hashlib.sha256(payload).hexdigest()})
    args.manifest.write_text(json.dumps({'binary_sha256': hashlib.sha256(pe.__data__).hexdigest(),
                                         'groups': groups, 'resources': items}, indent=2), encoding='utf-8')
    print(f'{len(groups)} RCC groups, {len(items)} recovered resources')


if __name__ == '__main__':
    main()
