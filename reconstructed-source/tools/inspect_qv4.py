"""Read Qt 6.8.3 cached unit metadata and correlate paths using the PE registry."""

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import struct

import pefile

BINDING_TYPES = ("invalid", "boolean", "number", "string", "null", "translation", "translation-id",
                 "script", "object", "attached", "group")
COMMON_TYPES = ("void", "var", "int", "bool", "real", "string", "url", "date", "regexp",
                "time", "date", "size", "point", "rect")


def location(value):
    return {"line": value & 0xfffff, "column": value >> 20}


def registry_paths(pe, data, unit_records, resource_records):
    targets = {}
    for unit in unit_records:
        raw = int(unit["offset"], 16)
        address = struct.pack("<Q", pe.OPTIONAL_HEADER.ImageBase + pe.get_rva_from_offset(raw))
        for match in re.finditer(re.escape(address), data):
            where = match.start()
            if where % 8 == 0 and where + 24 <= len(data):
                targets[pe.get_rva_from_offset(where)] = ("unit", unit["file"])
    for resource in resource_records:
        path = resource["resource"].removeprefix(":")
        if path.endswith((".qml", ".js")):
            searched = path.encode("utf-16-le") + b"\x00\x00"
            for match in re.finditer(re.escape(searched), data):
                targets[pe.get_rva_from_offset(match.start())] = ("path", path)

    events = []
    for section in pe.sections:
        if not section.Characteristics & 0x20000000:
            continue
        text = section.get_data()
        for match in re.finditer(rb"[\x48-\x4f]\x8d[\x05\x0d\x15\x1d\x25\x2d\x35\x3d](?=.{4})", text, re.DOTALL):
            pc = section.VirtualAddress + match.start()
            target = pc + 7 + struct.unpack_from("<i", text, match.start() + 3)[0]
            if target in targets:
                events.append((pc, targets[target]))

    candidates = defaultdict(list)
    for index, (pc, (kind, path)) in enumerate(events):
        if kind != "path":
            continue
        previous = events[index - 1] if index else None
        if previous and previous[1][0] == "unit" and 0 < pc - previous[0] <= 0x20:
            hits = [previous]
        else:
            hits = []
            for next_pc, item in events[index + 1:]:
                if item[0] == "path" or next_pc - pc > 0x280:
                    break
                hits.append((next_pc, item))
        if hits and len({value for _, (_, value) in hits}) == 1:
            target_pc, (_, filename) = hits[0]
            candidates[filename].append({"path": path, "path_reference_rva": hex(pc), "unit_reference_rva": hex(target_pc)})

    paths = Counter(e["path"] for values in candidates.values() for e in values)
    return {filename: values[0] for filename, values in candidates.items()
            if len(values) == 1 and paths[values[0]["path"]] == 1}


class Qv4Unit:
    def __init__(self, data):
        self.data = data
        if len(data) < 248 or data[:8] != b"qv4cdata" or self.unpack("<I", 12)[0] != 0x060803:
            raise ValueError("Expected Qt 6.8.3 QV4 data")
        if self.unpack("<I", 24)[0] != len(data):
            raise ValueError("Unit size differs from header")
        count, offset = self.unpack("<II", 112)
        self.strings = []
        for start in self.indices(count, offset):
            size, = self.unpack("<i", start)
            self.check(start + 4, size * 2 + 2)
            if size < 0 or data[start + 4 + size * 2:start + 6 + size * 2] != b"\x00\x00":
                raise ValueError("Invalid QV4 string")
            self.strings.append(data[start + 4:start + 4 + size * 2].decode("utf-16-le", errors="replace"))
        count, offset = self.unpack("<II", 120)
        self.functions = []
        for start in self.indices(count, offset):
            code, size, identifier, _, parameters = self.unpack("<IIIHH", start)
            self.check(start + code, size)
            self.functions.append({"name": self.strings[identifier], "parameters": parameters,
                                   "offset": start + code, "size": size, **location(self.unpack("<I", start + 40)[0])})

    def check(self, start, size):
        if start < 0 or size < 0 or start > len(self.data) - size:
            raise ValueError("Record lies outside the QV4 unit")

    def unpack(self, fmt, start):
        self.check(start, struct.calcsize(fmt))
        return struct.unpack_from(fmt, self.data, start)

    def indices(self, count, offset):
        if count > len(self.data) // 4:
            raise ValueError("Invalid table size")
        return self.unpack(f"<{count}I", offset)

    def string(self, index):
        return self.strings[index] if index != 0xffffffff else None

    def read_object(self, anchor):
        inherit, ident, flags, _ = self.unpack("<IIIi", anchor)
        function_count, property_count, function_offset, property_offset = self.unpack("<HHII", anchor + 16)
        alias_offset, alias_count, _, _, signal_offset, signal_count, binding_count, binding_offset = self.unpack("<IHHIIHHI", anchor + 28)
        properties = []
        for index in range(property_count):
            prop, bits, pos = self.unpack("<III", anchor + property_offset + 12 * index)
            type_index = bits & 0x0fffffff
            type_name = (COMMON_TYPES[type_index] if type_index < len(COMMON_TYPES) else str(type_index)) if bits & (1 << 29) else self.string(type_index)
            properties.append({"name": self.string(prop), "type": type_name, "list": bool(bits & (1 << 30)),
                               "required": bool(bits & (1 << 28)), "readonly": bool(bits & (1 << 31)), **location(pos)})
        signals = []
        for offset in self.indices(signal_count, anchor + signal_offset):
            name, count, pos = self.unpack("<III", anchor + offset)
            self.check(anchor + offset + 12, count * 8)
            signals.append({"name": self.string(name), "parameters": count, **location(pos)})
        bindings = []
        for index in range(binding_count):
            name, format_bits, value, string, pos, value_pos = self.unpack("<6I", anchor + binding_offset + 24 * index)
            kind = format_bits >> 16
            if kind >= len(BINDING_TYPES):
                raise ValueError("Unknown QV4 binding kind")
            entry = {"property": self.string(name), "kind": BINDING_TYPES[kind], "flags": format_bits & 0xffff,
                     "value_index": value, **location(pos), "value_position": location(value_pos)}
            if kind == 1:
                entry["literal"] = bool(value & 0xff)
            if kind == 3:
                entry["literal"] = self.string(string)
            bindings.append(entry)
        aliases = []
        for index in range(alias_count):
            name, = self.unpack("<I", anchor + alias_offset + 20 * index)
            aliases.append(self.string(name & 0x1fffffff))
        methods = list(self.indices(function_count, anchor + function_offset))
        if any(method >= len(self.functions) for method in methods):
            raise ValueError("Invalid QV4 function index")
        return {"type": self.string(inherit), "id": self.string(ident), "flags": flags & 0x7fff,
                "methods": methods, "properties": properties, "signals": signals, "bindings": bindings,
                "aliases": aliases, **location(self.unpack("<I", anchor + 60)[0])}

    def report(self):
        qml, = self.unpack("<I", 244)
        imports, objects = [], []
        if qml:
            count, import_offset, object_count, object_offset = self.unpack("<4I", qml)
            self.check(qml + import_offset, count * 20)
            for i in range(count):
                kind, uri, namespace, pos, revision, _ = self.unpack("<IIIIHH", qml + import_offset + i * 20)
                imports.append({"kind": kind, "uri": self.string(uri), "namespace": self.string(namespace),
                                "revision": revision, **location(pos)})
            for off in self.indices(object_count, qml + object_offset):
                objects.append(self.read_object(qml + off))
            for obj in objects:
                for binding in obj["bindings"]:
                    if binding["kind"] in ("object", "attached", "group") and binding["value_index"] >= len(objects):
                        raise ValueError("Object binding references an invalid object index")
        translation_count, start = self.unpack("<II", 184)
        self.check(start, translation_count * 16)
        translations = []
        for i in range(translation_count):
            value, comment, number, context = self.unpack("<IIiI", start + i * 16)
            translations.append({"text": self.string(value), "comment": self.string(comment),
                                 "context": self.string(context), "count": number})
        return {"strings": len(self.strings), "functions": self.functions, "objects": objects,
                "imports": imports, "translations": translations}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lab", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    manifest_dir = args.lab / "laboratory/static-analysis"
    units = json.loads((manifest_dir / "qv4-desktop.json").read_text(encoding="utf-8-sig"))["units"]
    resources = json.loads((manifest_dir / "rcc-desktop.json").read_text(encoding="utf-8-sig"))["resources"]
    exe = args.lab / "laboratory/extracted/app/MobiCoreDesktop.exe"
    data = exe.read_bytes()
    expected = json.loads((manifest_dir / "qv4-desktop.json").read_text(encoding="utf-8-sig"))["binary_sha256"]
    if hashlib.sha256(data).hexdigest() != expected:
        parser.error("The PE does not match the phase 1 manifest")
    pe = pefile.PE(data=data, fast_load=True)
    mapping = registry_paths(pe, data, units, resources)
    results, failures = [], []
    for record in units:
        filename = record["file"]
        path = args.lab / "recovered-source/compiled/desktop" / filename
        try:
            content = path.read_bytes()
            if hashlib.sha256(content).hexdigest() != record["sha256"]:
                raise ValueError("Unit SHA-256 does not match the phase 1 manifest")
            result = Qv4Unit(content).report()
        except (ValueError, IndexError, struct.error) as error:
            failures.append({"unit": filename, "reason": str(error)})
            continue
        results.append({"unit": filename, "sha256": record["sha256"], "registry": mapping.get(filename), **result})
    metrics = {"bytes": len(data), "mapped": len(mapping), "units": len(results),
               **{k: sum(len(unit[k]) for unit in results) for k in ("objects", "functions", "translations")},
               **{k: sum(len(obj[k]) for unit in results for obj in unit["objects"]) for k in ("properties", "signals", "bindings")}}
    args.output.write_text(json.dumps({"metrics": metrics, "units": results, "failures": failures},
                                      ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({**metrics, "partial_failures": failures}))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
