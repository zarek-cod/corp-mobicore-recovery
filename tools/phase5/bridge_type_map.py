"""Map NativeAOT declarations to original MethodTable and reflected method RVAs."""

import argparse
import json
from pathlib import Path
import runpy
import struct

import lief


ROOT = Path(__file__).resolve().parents[2]
DECLARATIONS = runpy.run_path(str(ROOT / "tools/phase4/bridge_type_metadata.py"))
PE_INSPECTOR = runpy.run_path(str(ROOT / "reconstructed-source/tools/inspect_ios_native.py"))
TYPE_MAP, INVOKE_MAP, COMMON_FIXUPS, DECLARATION_METADATA = 301, 306, 308, 313
HAS_ENTRY_POINT = 0x20


def signed_integer(reader):
    start = reader.offset
    value = reader.number()
    length = reader.offset - start
    bits = length * 7 if length < 5 else 32
    return value - (1 << bits) if value & (1 << (bits - 1)) else value


def hashtable_records(data):
    reader_type = DECLARATIONS["Cursor"]
    header = data[0]
    index_size = 1 << (header & 3)
    bucket_count = 1 << (header >> 2)
    if index_size > 4 or (bucket_count + 1) * index_size >= len(data):
        raise ValueError("Invalid NativeFormat hashtable header")
    index = reader_type(data, 1)
    bounds = [1 + int.from_bytes(index.bytes(index_size), "little") for _ in range(bucket_count + 1)]
    for start, end in zip(bounds, bounds[1:]):
        if not index.offset <= start <= end <= len(data):
            raise ValueError("Invalid NativeFormat bucket bounds")
        bucket = reader_type(data, start)
        while bucket.offset < end:
            bucket.bytes(1)  # low byte of the entry hash
            address = bucket.offset + signed_integer(bucket)
            if bucket.offset > end:
                raise ValueError("Relative pointer exceeds bucket")
            yield reader_type(data, address)


def method_declarations(data, offset):
    reader = DECLARATIONS["Cursor"](data, offset)
    reader.skip_numbers(7)
    reader.handles()  # nested types
    records = reader.handles()
    methods = {}
    for method in records:
        record = DECLARATIONS["Cursor"](data, method)
        record.skip_numbers(2)
        methods[method] = DECLARATIONS["read_name"](data, record.handle())
    return methods


def integer_literals(data, offset):
    reader_type = DECLARATIONS["Cursor"]
    reader = reader_type(data, offset)
    reader.skip_numbers(7)
    reader.handles()  # nested types
    reader.handles()  # methods
    values = {}
    for field_at in reader.handles():
        field = reader_type(data, field_at)
        if field.number() & 0x40 == 0:  # FieldAttributes.Literal
            continue
        name = DECLARATIONS["read_name"](data, field.handle())
        field.handle()  # signature
        handle = field.number()
        kind, at = handle & 0xFF, handle >> 8
        if kind == 0x11:  # NativeFormat ConstantInt32Value
            values[name] = signed_integer(reader_type(data, at))
        elif kind == 0x06:  # NativeFormat ConstantByteValue
            values[name] = reader_type(data, at).bytes(1)[0]
    return values


def inspect(path, assembly):
    declarations = DECLARATIONS["inspect"](path, assembly)
    types = {int(row["metadata_offset"], 16): row["type"] for row in declarations["types"]}
    image = lief.PE.parse(str(path))
    directory, = (row for row in PE_INSPECTOR["module_directories"](image, path.read_bytes())
                  if row["version"] == "10.1")
    sections = {entry["type"]: entry for entry in directory["sections"]}

    def read_section(section):
        begin = int(sections[section]["rva"], 16)
        end = int(sections[section]["end_rva"], 16)
        content = bytes(image.get_content_from_virtual_address(begin, end - begin))
        if len(content) != end - begin:
            raise ValueError("Truncated NativeAOT section")
        return begin, content

    _, type_map = read_section(TYPE_MAP)
    fixups_rva, fixups = read_section(COMMON_FIXUPS)
    _, invoke_map = read_section(INVOKE_MAP)
    _, metadata = read_section(DECLARATION_METADATA)

    def target_from_fixup(index):
        offset = index * 4
        if offset + 4 > len(fixups):
            raise ValueError("Common fixup index is out of bounds")
        target = fixups_rva + offset + struct.unpack_from("<i", fixups, offset)[0]
        if not 0 < target < image.optional_header.sizeof_image:
            raise ValueError("Common fixup points outside the PE image")
        return target

    count = 0
    mapped = {}
    for row in hashtable_records(type_map):
        count += 1
        fixup_index, handle = row.number(), row.number()
        record = handle & 0xFFFFFF
        # The tested RTR 10.1 image stores the type-definition tag in the high byte.
        if handle >> 24 != 0x3A or record not in types:
            continue
        target = target_from_fixup(fixup_index)
        if target % 8:
            raise ValueError("Type-map entry points outside the aligned PE image")
        mapped[fixup_index] = {"type": types[record], "metadata_offset": hex(record),
                               "fixup_index": fixup_index, "method_table_rva": hex(target),
                               "reflected_methods": [], "integer_literals": integer_literals(metadata, record)}

    methods = {index: method_declarations(metadata, int(row["metadata_offset"], 16))
               for index, row in mapped.items()}
    for row in hashtable_records(invoke_map):
        flags, method_offset, owner_index = row.number(), row.number(), row.number()
        if owner_index not in mapped or method_offset not in methods[owner_index] or not flags & HAS_ENTRY_POINT:
            continue
        target = target_from_fixup(row.number())
        section = image.section_from_rva(target)
        if section is None or not (int(section.characteristics) & 0x20000000):
            raise ValueError("InvokeMap entry does not reference an executable section")
        mapped[owner_index]["reflected_methods"].append({
            "name": methods[owner_index][method_offset],
            "metadata_offset": hex(method_offset),
            "entry_rva": hex(target),
        })
    return {"file": path.name, "sha256": declarations["sha256"], "assembly": assembly,
            "type_map_entries": count, "selected_types": sorted(mapped.values(), key=lambda row: row["type"])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--assembly", default="MobiCoreIosBridge")
    args = parser.parse_args()
    evidence = inspect(args.image, args.assembly)
    args.output.write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")
    print(f"{evidence['type_map_entries']} TypeMap entries; {len(evidence['selected_types'])} in {args.assembly}")


if __name__ == "__main__":
    main()
