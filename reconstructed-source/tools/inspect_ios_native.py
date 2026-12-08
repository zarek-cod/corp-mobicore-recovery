"""Inspect local PE imports and candidate x64 NativeAOT module directories."""

import argparse
import hashlib
import json
from pathlib import Path
import struct

import lief

RUNTIME_SECTIONS = {200: "StringTable", 201: "GCStaticRegion", 202: "ThreadStaticRegion",
                    204: "TypeManagerIndirection", 205: "EagerCctor", 206: "FrozenObjectRegion",
                    208: "ThreadStaticOffsetRegion", 212: "ImportAddressTables"}


def module_directories(image, data):
    base = image.optional_header.imagebase
    maximum = base + image.optional_header.sizeof_image
    offset = 0
    while True:
        start = data.find(b"RTR\x00", offset)
        if start < 0:
            break
        offset = start + 4
        if start + 16 > len(data):
            continue
        _, major, minor, flags, count, stride, entry_type = struct.unpack_from("<IHHIHBB", data, start)
        if not (1 <= major <= 24 and 1 <= count <= 128 and stride == 24 and entry_type == 1 and
                start + 16 + stride * count <= len(data)):
            continue
        rows = []
        for index in range(count):
            kind, section_flags, address, end = struct.unpack_from("<IIQQ", data, start + 16 + index * stride)
            if not (200 <= kind <= 399 and base <= address < maximum and
                    (not (section_flags & 1) or address <= end <= maximum)):
                break
            rows.append({"type": kind, "name": RUNTIME_SECTIONS.get(kind), "flags": section_flags,
                         "rva": hex(address - base), "end_rva": hex(end - base) if section_flags & 1 else None})
        if len(rows) == count and any(row["type"] == 206 for row in rows):
            yield {"file_offset": hex(start), "version": f"{major}.{minor}", "sections": rows, "flags": flags}


def inspect(path):
    data = path.read_bytes()
    image = lief.PE.parse(str(path))
    if image is None:
        raise ValueError(f"Cannot parse {path.name} as PE")
    libraries = []
    for group in (image.imports, image.delay_imports):
        for lib in group:
            libraries.append({"dll": lib.name, "symbols": [entry.name for entry in lib.entries if entry.name]})
    return {"file": path.name, "sha256": hashlib.sha256(data).hexdigest(),
            "machine": str(image.header.machine), "entry_rva": hex(image.optional_header.addressof_entrypoint),
            "cli_rva": image.data_directories[14].rva, "libraries": libraries,
            "native_aot_directories": list(module_directories(image, data))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("artifacts", type=Path, nargs="+")
    args = parser.parse_args()
    results = [inspect(path) for path in args.artifacts]
    args.output.write_text(json.dumps(results, indent=2), encoding="utf-8")
    for result in results:
        print(result["file"], "PE", result["machine"], "CLI RVA", result["cli_rva"],
              "NativeAOT directories", len(result["native_aot_directories"]))


if __name__ == "__main__":
    main()
