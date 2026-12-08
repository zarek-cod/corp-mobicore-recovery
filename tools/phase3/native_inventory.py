"""Inventory static evidence in x64 PE binaries without loading them."""

import argparse
from bisect import bisect_right
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path, PureWindowsPath
import re
import struct
import uuid

import pefile


U32 = struct.Struct('<I')
U64 = struct.Struct('<Q')
RUNTIME_FUNCTION = struct.Struct('<III')
COL = struct.Struct('<6I')
MOC_HEADER = struct.Struct('<14I')
MOC_POINTERS = struct.Struct('<7Q')
INDIRECT_TRANSFER = re.compile(rb'\xff[\x15\x25](....)', re.DOTALL)
RELATIVE_TRANSFER = re.compile(rb'[\xe8\xe9](....)', re.DOTALL)
MEDIA_IMPORT = re.compile(
    r'^(d3d11|dxgi|mfplat|mf|avcodec-\d+|avutil-\d+|libusb-1\.0|winusb|'
    r'winmm|avrt|mmdevapi)\.dll$|D3D11|DXGI|MFCreate|MediaFoundation|'
    r'Q(Audio|Sound|Media|Video|SGTexture)|RegisterRawInputDevices|GetRawInput(Data|Buffer)|'
    r'GetRawInputDevice|SendInput|SetCursorPos|InjectTouchInput|InitializeTouchInjection|'
    r'SetWindowsHookEx|GetAsyncKeyState|CreateProcess|QLocal(Server|Socket)|'
    r'QQmlContext|qmlRegister|QSharedMemory|DisconnectNamedPipe|CreateNamedPipe', re.I)


def valid_span(offset, size, total):
    return 0 <= offset <= total and 0 <= size <= total - offset


class Binary:
    def __init__(self, path):
        self.path = path
        self.data = path.read_bytes()
        self.pe = pefile.PE(data=self.data, fast_load=True)
        if self.pe.FILE_HEADER.Machine != 0x8664:
            raise ValueError(f'{path.name} is not an x64 PE')
        self.pe.parse_data_directories(directories=[
            pefile.DIRECTORY_ENTRY[name] for name in (
                'IMAGE_DIRECTORY_ENTRY_IMPORT', 'IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT',
                'IMAGE_DIRECTORY_ENTRY_DEBUG', 'IMAGE_DIRECTORY_ENTRY_BASERELOC')])
        self.base = self.pe.OPTIONAL_HEADER.ImageBase
        self.sections = {s.Name.rstrip(b'\0').decode('ascii'): s for s in self.pe.sections}
        self.code = tuple(s for s in self.pe.sections if s.Characteristics & 0x20000000)

    def section_bytes(self, name):
        section = self.sections.get(name)
        return section.get_data() if section else b''

    def read(self, rva, size):
        section = self.pe.get_section_by_rva(rva)
        if section is None or not valid_span(rva - section.VirtualAddress, size, section.SizeOfRawData):
            return b''
        offset = rva - section.VirtualAddress + section.PointerToRawData
        return self.data[offset:offset + size]

    def executable(self, rva):
        return any(s.VirtualAddress <= rva < s.VirtualAddress + s.Misc_VirtualSize for s in self.code)

    def debug(self):
        records = []
        for item in getattr(self.pe, 'DIRECTORY_ENTRY_DEBUG', ()):
            record = {'type': item.struct.Type, 'bytes': item.struct.SizeOfData}
            start, size = item.struct.PointerToRawData, item.struct.SizeOfData
            if valid_span(start, size, len(self.data)):
                payload = self.data[start:start + size]
                if payload.startswith(b'RSDS') and len(payload) >= 24:
                    record['guid'] = str(uuid.UUID(bytes_le=payload[4:20]))
                    record['age'] = U32.unpack_from(payload, 20)[0]
                    record['pdb'] = PureWindowsPath(payload[24:].split(b'\0', 1)[0].decode('utf-8', 'replace')).name
            records.append(record)
        return records

    def imports(self):
        records = {}
        for kind, key in [('normal', 'DIRECTORY_ENTRY_IMPORT'), ('delay', 'DIRECTORY_ENTRY_DELAY_IMPORT')]:
            for library in getattr(self.pe, key, ()):
                dll = library.dll.decode('ascii', 'replace')
                for item in library.imports:
                    name = item.name.decode('ascii', 'replace') if item.name else f'#{item.ordinal}'
                    records[item.address - self.base] = {'dll': dll, 'name': name, 'kind': kind}
        return records

    def relocations(self):
        return {item.rva for block in getattr(self.pe, 'DIRECTORY_ENTRY_BASERELOC', ())
                for item in block.entries if item.type == 10}

    def runtime_functions(self):
        entry = self.pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
        data = self.read(entry.VirtualAddress, entry.Size)
        return sorted((start, end) for start, end, _ in RUNTIME_FUNCTION.iter_unpack(
            data[:len(data) // RUNTIME_FUNCTION.size * RUNTIME_FUNCTION.size])
            if start < end and self.executable(start) and self.executable(end - 1))

    def media_references(self, imports, runtime_functions):
        starts = [start for start, _ in runtime_functions]
        targets = {rva: item for rva, item in imports.items() if MEDIA_IMPORT.search(item['dll'] + ' ' + item['name'])
                   or MEDIA_IMPORT.search(item['dll'])}
        thunks, sites = {}, []
        for section in self.code:
            code = section.get_data()
            for match in INDIRECT_TRANSFER.finditer(code):
                rva = section.VirtualAddress + match.start()
                target = rva + 6 + struct.unpack('<i', match[1])[0]
                if target in targets:
                    sites.append((rva, target, 'rip_indirect'))
                    if code[match.start() + 1] == 0x25:
                        thunks[rva] = target
        for section in self.code:
            for match in RELATIVE_TRANSFER.finditer(section.get_data()):
                rva = section.VirtualAddress + match.start()
                target = rva + 5 + struct.unpack('<i', match[1])[0]
                if target in thunks:
                    sites.append((rva, thunks[target], 'relative_to_iat_thunk'))
        result = []
        for rva, target, encoding in sorted(sites):
            index = bisect_right(starts, rva) - 1
            function = starts[index] if index >= 0 and rva < runtime_functions[index][1] else None
            result.append(dict(targets[target], rva=rva, unwind_start=function, encoding=encoding))
        return result

    def rtti(self, relocations):
        section = self.sections.get('.rdata')
        if section is None:
            return []
        data = section.get_data()
        start = section.VirtualAddress
        descriptors = {}
        for offset in range(0, len(data) - COL.size + 1, 4):
            signature, class_offset, constructor_displacement, type_rva, hierarchy, self_rva = COL.unpack_from(data, offset)
            if signature != 1 or self_rva != start + offset or not self.read(hierarchy, 16):
                continue
            name = self.read(type_rva + 16, 260).split(b'\0', 1)[0]
            if re.fullmatch(rb'\.\?A[UV][!-~]+@@', name):
                descriptors[self_rva] = (name.decode('ascii'), class_offset, constructor_displacement)
        results = []
        for ref in sorted(relocations):
            pointer = self.read(ref, 8)
            if not pointer or not start <= ref < start + len(data):
                continue
            locator = U64.unpack(pointer)[0] - self.base
            if locator not in descriptors:
                continue
            entries = []
            for entry_rva in range(ref + 8, ref + 8 * 257, 8):
                if entry_rva not in relocations:
                    break
                entry = self.read(entry_rva, 8)
                if not entry:
                    break
                code = U64.unpack(entry)[0] - self.base
                if not self.executable(code):
                    break
                entries.append(code)
            if entries:
                name, offset, displacement = descriptors[locator]
                results.append({'type': name, 'locator_rva': locator, 'vftable_rva': ref + 8,
                                'class_offset': offset, 'constructor_displacement': displacement, 'entries': entries})
        return results

    def moc_strings(self, rva):
        first = self.read(rva, 8)
        if not first:
            return []
        table_size = U32.unpack_from(first)[0]
        if not 8 <= table_size <= 8192 or table_size % 8:
            return []
        table = self.read(rva, table_size)
        if not table:
            return []
        result = []
        for offset, size in struct.iter_unpack('<II', table):
            if not table_size <= offset <= 512 * 1024 or size > 8192:
                return []
            value = self.read(rva + offset, size + 1)
            if not value or value[-1] or b'\0' in value[:-1]:
                return []
            try:
                result.append(value[:-1].decode('utf-8'))
            except UnicodeDecodeError:
                return []
        return result

    def moc_layout(self, data_rva, strings):
        raw_header = self.read(data_rva, MOC_HEADER.size)
        if not raw_header or not strings or not re.fullmatch(r'[A-Za-z_][\w:<> ,]*', strings[0]):
            return None
        revision, name, ci, ci_offset, mc, mo, pc, po, ec, eo, cc, co, flags, signals = MOC_HEADER.unpack(raw_header)
        if revision != 12 or name or signals > mc:
            return None
        for count, offset in [(ci, ci_offset), (mc, mo), (pc, po), (ec, eo), (cc, co)]:
            if count > 1024 or (count and not 14 <= offset <= 65536):
                return None
        methods_raw = self.read(data_rva + mo * 4, mc * 24)
        props_raw = self.read(data_rva + po * 4, pc * 20)
        if len(methods_raw) != mc * 24 or len(props_raw) != pc * 20:
            return None
        methods, properties = [], []
        for label, argc, parameters, tag, method_flags, meta_offset in struct.iter_unpack('<6I', methods_raw):
            if max(label, tag) >= len(strings) or argc > 512 or not 14 <= parameters <= 65536:
                return None
            signature = self.read(data_rva + parameters * 4, (1 + 2 * argc) * 4)
            if not signature:
                return None
            words = struct.unpack(f'<{1 + 2 * argc}I', signature)
            if any(word >= len(strings) for word in words[1 + argc:]):
                return None
            methods.append({'name': strings[label], 'args': [strings[i] for i in words[1 + argc:]],
                            'type_ids': words[:1 + argc], 'flags': method_flags, 'metatype_offset': meta_offset})
        for label, prop_type, prop_flags, notify, revision in struct.iter_unpack('<5I', props_raw):
            if label >= len(strings):
                return None
            properties.append({'name': strings[label], 'type_id': prop_type,
                               'flags': prop_flags, 'notify_index': notify, 'revision': revision})
        return {'class': strings[0], 'flags': flags, 'signal_count': signals, 'methods': methods,
                'properties': properties, 'class_info_count': ci, 'enum_count': ec, 'constructor_count': cc}

    def moc(self, relocations):
        results = []
        for ref in sorted(relocations):
            object_rva = ref - 16
            if object_rva + 8 not in relocations or object_rva + 24 not in relocations:
                continue
            raw = self.read(object_rva, MOC_POINTERS.size)
            if not raw:
                continue
            superdata, strings, data, metacall, related, metatypes, extra = MOC_POINTERS.unpack(raw)
            if extra or not self.executable(metacall - self.base):
                continue
            data_rva = data - self.base
            if self.read(data_rva, 4) != b'\x0c\0\0\0':
                continue
            layout = self.moc_layout(data_rva, self.moc_strings(strings - self.base))
            if layout is not None:
                results.append(dict(layout, rva=object_rva, backing_rva=data_rva, metacall_rva=metacall - self.base))
        return results


def index_functions(path, base, anchors, rtti, runtime_functions, references):
    with path.open(encoding='utf-8-sig', newline='') as file:
        rows = csv.reader(file, delimiter='\t')
        provenance = next(rows, [])
        header = next(rows, [])
        if len(provenance) != 3 or provenance[0] != 'artifact' or header != ['kind', 'address', 'name', 'detail']:
            raise ValueError(f'Invalid Ghidra inventory {path.name}')
        vftables = {}
        for row in rtti:
            for address in row['entries']:
                vftables.setdefault(address, set()).add(row['type'])
        unwind = {start for start, _ in runtime_functions}
        calls = {}
        for row in references:
            calls.setdefault(row['unwind_start'], set()).add(row['name'])
        output = []
        for kind, address, name, detail in rows:
            if kind != 'function':
                continue
            rva = int(address, 16) - base
            types = sorted(vftables.get(rva, ()))
            generated = anchors.get(rva, [])
            if generated:
                category = 'qt_moc_metacall'
            elif types:
                category = 'rtti_vftable_member'
            elif not name.startswith(('FUN_', 'thunk_FUN_')):
                category = 'named_by_analyzer_or_import'
            else:
                category = 'unattributed'
            output.append({'rva': rva, 'name': name, 'classification': category,
                           'moc_classes': generated, 'rtti_types': types, 'unwind_start': rva in unwind,
                           'related_imports': sorted(calls.get(rva, ()))})
    return provenance[2].lower(), output


def inventory(binary, ghidra):
    digest = hashlib.sha256(binary.data).hexdigest()
    relocations = binary.relocations()
    imports = binary.imports()
    rtti = binary.rtti(relocations)
    moc = binary.moc(relocations)
    unwind = binary.runtime_functions()
    references = binary.media_references(imports, unwind)
    by_code = {}
    for item in moc:
        by_code.setdefault(item['metacall_rva'], []).append(item['class'])
    evidence = {'file': binary.path.name, 'sha256': digest, 'size': len(binary.data), 'image_base': binary.base,
                'pe_debug': binary.debug(), 'relocations_dir64': len(relocations), 'imports': list(imports.values()),
                'runtime_function_records': len(unwind), 'rtti': rtti, 'moc': moc, 'candidate_references': references}
    if ghidra:
        expected, rows = index_functions(ghidra, binary.base, by_code, rtti, unwind, references)
        if expected != digest:
            raise ValueError('Ghidra inventory hash does not match input')
        evidence['functions'] = rows
        evidence['function_categories'] = dict(Counter(row['classification'] for row in rows))
    return evidence


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--ghidra', type=Path)
    args = parser.parse_args()
    try:
        result = inventory(Binary(args.binary), args.ghidra)
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    except (OSError, ValueError, pefile.PEFormatError, struct.error) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
