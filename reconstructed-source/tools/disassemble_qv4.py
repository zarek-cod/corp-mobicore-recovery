"""Decode Moth bytecode with an operator-supplied Qt 6.8.3 SDK opcode header."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import struct

from inspect_qv4 import Qv4Unit


def opcode_table(header):
    definitions = {}
    pattern = r"^#define INSTR_(\w+)\(op\)\s+INSTRUCTION\(op,\s*(\w+),\s*(\d+)(.*)\)$"
    for key, name, count, rest in re.findall(pattern, header, re.MULTILINE):
        operands = tuple(item.strip() for item in rest.split(",")[1:])
        if key != name or int(count) != len(operands):
            raise ValueError(f"Unexpected operand definition for {key}")
        definitions[key] = operands
    sequence = re.search(r"#define FOR_EACH_MOTH_INSTR\(F\)(.*?)#define MOTH_NUM_INSTRUCTIONS", header, re.DOTALL)
    if not sequence:
        raise ValueError("Missing opcode enumeration")
    names = ["Nop", *re.findall(r"\bF\((\w+)\)", sequence[1])]
    if len(names) < 128 or len(set(names)) != len(names):
        raise ValueError("Unexpected Qt 6.8.3 opcode enumeration")
    return [(name, definitions[name]) for name in names]


def instructions(code, definitions):
    index = 0
    while index < len(code):
        begin = index
        op = code[index]
        index += 1
        if op == 1:
            if index == len(code):
                raise ValueError("Incomplete extended opcode")
            op = 256 + code[index]
            index += 1
        if op // 2 >= len(definitions):
            raise ValueError(f"Unknown opcode {op}")
        name, operands = definitions[op // 2]
        encoding = "i" if op & 1 else "b"
        values = struct.unpack_from(f"<{len(operands)}{encoding}", code, index)
        index += len(operands) * (4 if op & 1 else 1)
        yield begin, name, dict(zip(operands, values))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("units", type=Path)
    parser.add_argument("sdk_header", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--module", action="append", default=[], help="Resource basename to export")
    args = parser.parse_args()
    definitions = opcode_table(args.sdk_header.read_text(encoding="utf-8"))
    metadata = json.loads(args.metadata.read_text(encoding="utf-8"))["units"]
    totals, exports, failures = Counter(), {}, []
    for item in metadata:
        path = (item.get("registry") or {}).get("path", item["unit"])
        unit = Qv4Unit((args.units / item["unit"]).read_bytes())
        count, lookup_offset = unit.unpack("<II", 152)
        lookups = [unit.string(value >> 4) for value in unit.indices(count, lookup_offset)]
        selected = Path(path).name in args.module
        functions = []
        for func in unit.functions:
            start, count = func["offset"], func["size"]
            try:
                decoded = list(instructions(unit.data[start:start + count], definitions))
            except (ValueError, struct.error) as error:
                failures.append({"path": path, "function": func["name"], "reason": str(error)})
                continue
            totals["instructions"] += len(decoded)
            totals["functions"] += 1
            if selected:
                records = []
                for offset, name, args_map in decoded:
                    strategy = None
                    if "stringId" in args_map:
                        strategy = (unit.strings, args_map["stringId"])
                    elif "lookupIndex" in args_map or ("Lookup" in name and "index" in args_map):
                        strategy = (lookups, args_map.get("lookupIndex", args_map.get("index")))
                    elif "name" in args_map and name in {"LoadName", "LoadProperty", "StoreProperty", "CallName", "CallProperty"}:
                        strategy = (unit.strings, args_map["name"])
                    resolved = strategy[0][strategy[1]] if strategy and 0 <= strategy[1] < len(strategy[0]) else None
                    records.append({"offset": offset, "opcode": name, "arguments": args_map, "reference": resolved})
                functions.append({**func, "instructions": records})
        if selected:
            exports[path] = {"unit": item["unit"], "functions": functions,
                             "string_pool": unit.strings if path.endswith(".js") else None}
    result = {"metrics": dict(totals), "opcode_names": len(definitions), "requested_exports": exports,
              "errors": failures}
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({**totals, "modules_exported": len(exports), "errors": len(failures)}))
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
