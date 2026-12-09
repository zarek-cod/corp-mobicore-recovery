"""Read selected .NET 10 NativeFormat declaration records from a NativeAOT PE."""

import argparse
import hashlib
import json
from pathlib import Path
import runpy

import lief


PHASE2_INSPECTOR = (
    Path(__file__).resolve().parents[2] / "reconstructed-source" / "tools" / "inspect_ios_native.py"
)
HANDLE_OFFSET_MASK = 0x01FFFFFF
METADATA_SECTION = 313
MAX_RECORDS = 5000


class Cursor:
    def __init__(self, blob, offset):
        self.blob = blob
        self.offset = offset

    def bytes(self, size):
        start = self.offset
        self.offset += size
        if not 0 <= start <= self.offset <= len(self.blob):
            raise ValueError("Metadata record extends beyond its section")
        return self.blob[start:self.offset]

    def number(self):
        first = self.bytes(1)[0]
        for extra in range(4):
            if first & (1 << extra) == 0:
                word = bytes([first]) + self.bytes(extra)
                return int.from_bytes(word, "little") >> (extra + 1)
        if first & 16:
            raise ValueError("Unsupported NativeFormat integer")
        return int.from_bytes(self.bytes(4), "little")

    def skip_numbers(self, count):
        for _ in range(count):
            self.number()

    def handle(self):
        return self.number() & HANDLE_OFFSET_MASK

    def handles(self):
        count = self.number()
        if count > MAX_RECORDS:
            raise ValueError("Too many handles in a declaration record")
        return [self.handle() for _ in range(count)]


def read_name(blob, offset):
    if offset == 0:
        return ""
    record = Cursor(blob, offset)
    return record.bytes(record.number()).decode("utf-8")


def signature_name(blob, handle, depth=0):
    if not handle:
        return ""
    if depth >= 16:
        raise ValueError("NativeFormat signature nesting is too deep")
    # In this RTR 10.1 metadata the low byte holds the generic handle kind.
    kind, offset = handle & 0xFF, handle >> 8
    if not offset:
        return ""
    record = Cursor(blob, offset)

    def nested():
        return signature_name(blob, record.number(), depth + 1)

    if kind in (0x2F, 0x30, 0x3D):  # namespace definition/reference and type reference
        parent = nested()
        name = read_name(blob, record.handle())
        return ".".join(part for part in (parent, name) if part)
    if kind == 0x3A:  # type definition
        record.skip_numbers(2)
        namespace = signature_name(blob, (record.handle() << 8) | 0x2F, depth + 1)
        name = read_name(blob, record.handle())
        record.skip_numbers(2)
        enclosing = record.handle()
        if enclosing:
            namespace = signature_name(blob, (enclosing << 8) | 0x3A, depth + 1)
        return ".".join(part for part in (namespace, name) if part)
    if kind == 0x3E:  # type specification
        return nested()
    if kind == 0x37:  # single-dimensional array
        return nested() + "[]"
    if kind == 0x3C:  # generic instantiation
        base = nested().split("`", 1)[0]
        count = record.number()
        if count > 32:
            raise ValueError("Too many generic arguments")
        return f"{base}<{', '.join(nested() for _ in range(count))}>"
    if kind in (0x38, 0x39):  # assembly identity
        return ""
    return f"[NativeFormat handle 0x{kind:x} at 0x{offset:x}]"


def read_members(blob, offsets, prefix_words):
    names = []
    for at in offsets:
        member = Cursor(blob, at)
        member.skip_numbers(prefix_words)
        names.append(read_name(blob, member.handle()))
    return names


def read_properties(blob, offsets):
    properties = {}
    for offset in offsets:
        record = Cursor(blob, offset)
        record.number()  # flags
        name = read_name(blob, record.handle())
        signature = Cursor(blob, record.handle())
        signature.number()  # calling convention
        properties[name] = signature_name(blob, signature.number())
    return properties


def selected_types(blob, root):
    pending = [("namespace", root, "")]
    visited = set()
    while pending:
        kind, offset, prefix = pending.pop()
        if not offset or (kind, offset) in visited or len(visited) >= MAX_RECORDS:
            raise ValueError("Invalid NativeFormat declaration tree")
        visited.add((kind, offset))
        record = Cursor(blob, offset)

        if kind == "namespace":
            record.number()  # parent
            name = read_name(blob, record.handle())
            namespace = ".".join(part for part in (prefix, name) if part)
            types = record.handles()
            record.handles()  # type forwarders
            children = record.handles()
            pending.extend(("namespace", child, namespace) for child in reversed(children))
            pending.extend(("type", child, namespace) for child in reversed(types))
            continue

        record.skip_numbers(3)  # flags, base type and namespace
        short_name = read_name(blob, record.handle())
        qualified = ".".join(part for part in (prefix, short_name) if part)
        record.skip_numbers(3)  # size, packing and enclosing type
        nested = record.handles()
        methods = record.handles()
        fields = record.handles()
        properties = record.handles()
        pending.extend(("type", child, qualified) for child in reversed(nested))

        yield {
            "metadata_offset": hex(offset),
            "type": qualified,
            "methods": read_members(blob, methods, 2),
            "fields": read_members(blob, fields, 1),
            "properties": read_properties(blob, properties),
        }


def inspect(path, assembly):
    data = path.read_bytes()
    image = lief.PE.parse(str(path))
    if image is None or image.header.machine != lief.PE.Header.MACHINE_TYPES.AMD64:
        raise ValueError("Expected an AMD64 PE")
    module_directories = runpy.run_path(str(PHASE2_INSPECTOR))["module_directories"]
    directory, = (item for item in module_directories(image, data) if item["version"] == "10.1")
    section, = (item for item in directory["sections"] if item["type"] == METADATA_SECTION)
    begin, end = int(section["rva"], 16), int(section["end_rva"], 16)
    blob = bytes(image.get_content_from_virtual_address(begin, end - begin))
    if len(blob) != end - begin or blob[:4] != b"\xfd\xdf\xad\xde":
        raise ValueError("Invalid embedded NativeFormat metadata section")

    for at in Cursor(blob, 4).handles():
        scope = Cursor(blob, at)
        scope.number()  # flags
        name = read_name(blob, scope.handle())
        if name != assembly:
            continue
        scope.number()  # assembly hash algorithm
        version = ".".join(str(scope.number()) for _ in range(4))
        scope.bytes(scope.number())  # skip assembly identity key bytes
        scope.handle()  # culture
        types = list(selected_types(blob, scope.handle()))
        return {
            "file": path.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "embedded_metadata_rva": hex(begin),
            "embedded_metadata_bytes": len(blob),
            "assembly": name,
            "version": version,
            "types": types,
        }
    raise ValueError(f"Assembly {assembly!r} is absent from the NativeFormat metadata")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--assembly", default="MobiCoreIosBridge")
    args = parser.parse_args()
    result = inspect(args.image, args.assembly)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{result['assembly']} {result['version']}: {len(result['types'])} declared types")


if __name__ == "__main__":
    main()
