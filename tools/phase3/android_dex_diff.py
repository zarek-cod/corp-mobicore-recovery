"""Compare class ownership and selected provenance strings in two Android JARs."""

import argparse
from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import struct
from zipfile import ZipFile
from zlib import adler32


DEX_NAME = re.compile(r"classes(?:[2-9]|[1-9][0-9]+)?\.dex\Z")
DEX_MARKERS = (
    "MobiCoreCursor",
    "Overlay cursor",
)


class Dex:
    def __init__(self, data):
        self.data = data
        if len(data) < 112 or not re.fullmatch(rb"dex\n03[5-9]\x00", data[:8]):
            raise ValueError("Expected a standard DEX version 035–039")
        size, header_size, endian = self.unpack("<3I", 32)
        if size != len(data) or header_size != 112 or endian != 0x12345678:
            raise ValueError("Unexpected DEX size, byte order or header size")
        checksum, = self.unpack("<I", 8)
        if adler32(data[12:]) != checksum or sha1(data[32:]).digest() != data[12:32]:
            raise ValueError("DEX checksum or signature differs from its header")
        strings = self.table(56, "<I")
        self.strings = [self.read_string(offset) for offset, in strings]
        self.types = [self.strings[index] for index, in self.table(64, "<I")]
        self.methods = self.table(88, "<HHI")
        self.class_rows = self.table(96, "<8I")

    def unpack(self, fmt, offset):
        if offset < 0 or offset > len(self.data) - struct.calcsize(fmt):
            raise ValueError("DEX field lies outside the input")
        return struct.unpack_from(fmt, self.data, offset)

    def table(self, header_offset, fmt):
        count, offset = self.unpack("<II", header_offset)
        size = struct.calcsize(fmt)
        if count and (offset < 112 or offset + count * size > len(self.data)):
            raise ValueError("DEX table lies outside the input")
        return [self.unpack(fmt, offset + size * index) for index in range(count)]

    def read_uleb(self, offset):
        value = 0
        for shift in range(0, 35, 7):
            byte, = self.unpack("<B", offset)
            offset += 1
            value |= (byte & 0x7f) << shift
            if not (byte & 0x80) and value <= 0xffffffff:
                return value, offset
        raise ValueError("Invalid DEX ULEB128 value")

    def read_string(self, offset):
        size, start = self.read_uleb(offset)
        end = self.data.find(b"\0", start)
        if end == -1:
            raise ValueError("Unterminated DEX string")
        raw = self.data[start:end].replace(b"\xc0\x80", b"\x00")
        utf16 = raw.decode("utf-8", errors="surrogatepass").encode("utf-16le", errors="surrogatepass")
        if len(utf16) != size * 2:
            raise ValueError("DEX UTF-16 length differs from its string metadata")
        return utf16.decode("utf-16le", errors="replace")

    def encoded_members(self, offset, owner):
        if offset == 0:
            return {"fields": 0, "direct_methods": [], "virtual_methods": []}
        sizes = []
        for _ in range(4):
            value, offset = self.read_uleb(offset)
            sizes.append(value)
        static, instance, direct, virtual = sizes
        for _ in range(static + instance):
            _, offset = self.read_uleb(offset)
            _, offset = self.read_uleb(offset)
        members = {"fields": static + instance}
        for label, size in (("direct_methods", direct), ("virtual_methods", virtual)):
            methods, index = [], 0
            for _ in range(size):
                difference, offset = self.read_uleb(offset)
                access, offset = self.read_uleb(offset)
                code, offset = self.read_uleb(offset)
                index += difference
                declaring_type, proto, name = self.methods[index]
                if declaring_type != owner:
                    raise ValueError("DEX method owner differs from its class data")
                methods.append({
                    "name": self.strings[name], "prototype_index": proto,
                    "access": access, "has_bytecode": bool(code),
                })
            members[label] = methods
        return members

    def report(self):
        classes = []
        for owner, access, superclass, _, source, _, data, _ in self.class_rows:
            classes.append({
                "descriptor": self.types[owner],
                "superclass": self.types[superclass] if superclass != 0xffffffff else None,
                "source_file": self.strings[source] if source != 0xffffffff else None,
                "access": access,
                **self.encoded_members(data, owner),
            })
        return {
            "sha256": sha256(self.data).hexdigest(), "version": self.data[4:7].decode("ascii"),
            "types": len(self.types), "method_ids": len(self.methods),
            "defined_classes": classes,
            "markers": [value for value in self.strings if value.startswith(DEX_MARKERS)],
        }


def jar_report(path):
    records = []
    with ZipFile(path) as archive:
        names = archive.namelist()
        dex_files = [name for name in names if DEX_NAME.fullmatch(name)]
        if not dex_files or len(set(dex_files)) != len(dex_files):
            raise ValueError(f"Missing or duplicate DEX entries in {path.name}")
        for name in dex_files:
            records.append({"entry": name, **Dex(archive.read(name)).report()})
        manifest = (
            archive.read("META-INF/MANIFEST.MF").decode("utf-8", errors="replace")
            if "META-INF/MANIFEST.MF" in names else None
        )
    return {"file": path.name, "sha256": sha256(path.read_bytes()).hexdigest(), "manifest": manifest, "dex": records}


def signatures(report):
    result = {}
    for entry in report["dex"]:
        for record in entry["defined_classes"]:
            descriptor = record["descriptor"]
            if descriptor in result:
                raise ValueError(f"Class defined twice across DEX files: {descriptor}")
            result[descriptor] = {
                "superclass": record["superclass"], "fields": record["fields"],
                "direct_methods": len(record["direct_methods"]),
                "virtual_methods": len(record["virtual_methods"]),
            }
    return result


def compare(server, cursor):
    server_classes, cursor_classes = signatures(server), signatures(cursor)
    shared = sorted(server_classes.keys() & cursor_classes.keys())
    return {
        "server_classes": len(server_classes), "cursor_classes": len(cursor_classes),
        "server_only": sorted(server_classes.keys() - cursor_classes.keys()),
        "cursor_only": sorted(cursor_classes.keys() - server_classes.keys()),
        "shared_descriptors": shared,
        "shared_with_structure_differences": [
            {"descriptor": name, "server": server_classes[name], "cursor": cursor_classes[name]}
            for name in shared if server_classes[name] != cursor_classes[name]
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("server", type=Path)
    parser.add_argument("cursor", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--official", type=Path, help="Optional upstream binary reference")
    args = parser.parse_args()
    server, cursor = jar_report(args.server), jar_report(args.cursor)
    difference = compare(server, cursor)
    report = {"server": server, "cursor": cursor, "difference": difference}
    if args.official:
        direct_hash = sha256(args.official.read_bytes()).hexdigest()
        report["official"] = {"sha256": direct_hash, "matches_server": direct_hash == server["sha256"]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "server_classes": difference["server_classes"], "cursor_classes": difference["cursor_classes"],
        "shared_descriptors": len(difference["shared_descriptors"]),
        "cursor_only": len(difference["cursor_only"]),
        "server_only": len(difference["server_only"]),
        "shared_with_structure_differences": len(difference["shared_with_structure_differences"]),
        "official_server_matches": report.get("official", {}).get("matches_server"),
    }))


if __name__ == "__main__":
    main()
