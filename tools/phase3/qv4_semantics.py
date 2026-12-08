"""Recover symbolic evidence from hash-checked Qt 6.8.3 QV4 units."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import sys

BASE_TOOLS = Path(__file__).resolve().parents[2] / "reconstructed-source" / "tools"
sys.path.insert(0, str(BASE_TOOLS))
from disassemble_qv4 import instructions, opcode_table
from inspect_qv4 import Qv4Unit


CONDITIONAL_EDGES = {
    "JumpTrue": ("truthy", "falsy"),
    "JumpFalse": ("falsy", "truthy"),
    "JumpNoException": ("no-exception", "exception-pending"),
    "JumpNotUndefined": ("defined", "undefined"),
    "LoadOptionalProperty": ("null-or-undefined", "has-base"),
    "GetOptionalLookup": ("null-or-undefined", "has-base"),
}
STRING_NAME_OPS = {
    "CallName", "CallProperty", "DeclareVar", "DeadTemporalZoneCheck",
    "DeleteName", "LoadName", "LoadProperty", "LoadOptionalProperty",
    "StoreNameSloppy", "StoreNameStrict", "StoreProperty", "TypeofName",
}
LOAD_LITERALS = {"LoadFalse": False, "LoadTrue": True, "LoadZero": 0, "LoadNull": None}
MEMBER_NAME = re.compile(r"[a-zA-Z_$][a-zA-Z_$0-9]*\Z")
STYLE_UNITS = {"Theme.qml", "Typography.qml", "Spacing.qml"}
QML_SINGLETON = 4


def decode_constant(raw):
    tag = raw >> 32
    if raw == 0:
        return {"type": "undefined"}
    simple_types = {0x10000: "empty", 0x30000: "null", 0x38000: "boolean", 0x3c000: "integer"}
    if tag in simple_types:
        kind = simple_types[tag]
        result = {"type": kind}
        if kind == "boolean":
            result["value"] = bool(raw & 0xffffffff)
        elif kind == "integer":
            result["value"] = struct.unpack("<i", struct.pack("<I", raw & 0xffffffff))[0]
        elif kind == "null":
            result["value"] = None
        return result
    if raw & 0x7ff5000000000000 >= 0x0005000000000000:
        value, = struct.unpack("<d", struct.pack("<Q", raw ^ 0x7ff5400000000000))
        return {"type": "double", "value": value if math.isfinite(value) else str(value)}
    return {"type": "unrecognized", "raw": f"{raw:016x}"}


def lookups_for(unit):
    count, offset = unit.unpack("<II", 152)
    return [
        {"name": unit.string(raw >> 4), "type": raw & 3, "for_call": bool(raw & 4)}
        for raw in unit.indices(count, offset)
    ]


def constants_for(unit):
    count, offset = unit.unpack("<II", 168)
    unit.check(offset, count * 8)
    return [decode_constant(unit.unpack("<Q", offset + 8 * index)[0]) for index in range(count)]


def formals_for(unit, record):
    _, count, offset = unit.unpack("<HHI", record + 12)
    unit.check(record + offset, count * 8)
    return [
        {"name": unit.string(name), "type_encoding": type_encoding}
        for name, type_encoding in (
            unit.unpack("<II", record + offset + index * 8) for index in range(count)
        )
    ]


def decode_function(unit, function, definitions, lookups):
    start = function["offset"]
    size = function["size"]
    result = []
    for offset, opcode, arguments in instructions(unit.data[start:start + size], definitions):
        record = {"offset": offset, "opcode": opcode, "arguments": arguments}
        if result:
            result[-1]["end"] = offset
        if "stringId" in arguments:
            record["reference"] = unit.string(arguments["stringId"])
        if opcode in STRING_NAME_OPS:
            index = arguments.get("name", arguments.get("varName"))
            if index is not None:
                record["reference"] = unit.string(index)
        if "lookupIndex" in arguments or ("Lookup" in opcode and "index" in arguments):
            index = arguments.get("lookupIndex", arguments.get("index"))
            record["lookup"] = lookups[index]
        result.append(record)
    if result:
        result[-1]["end"] = size
    return result


def control_flow(code):
    if not code:
        return {"blocks": [], "unwind_sites": []}
    offsets = {row["offset"] for row in code}
    leaders = {code[0]["offset"]}
    unwind = []
    for row in code:
        opcode, end = row["opcode"], row["end"]
        if opcode in CONDITIONAL_EDGES or opcode in {"Jump", "UnwindToLabel", "SetUnwindHandler"}:
            delta = row["arguments"]["offset"]
            if delta or opcode != "SetUnwindHandler":
                target = end + delta
                if target not in offsets:
                    raise ValueError(f"{opcode} at {row['offset']} has invalid target {target}")
                row["target"] = target
                leaders.add(target)
        if opcode in CONDITIONAL_EDGES or opcode in {
            "Jump", "Ret", "ThrowException", "UnwindToLabel", "UnwindDispatch",
        }:
            if end in offsets:
                leaders.add(end)
        if opcode in {"SetUnwindHandler", "UnwindDispatch", "UnwindToLabel", "ThrowException", "CheckException"}:
            unwind.append({"offset": row["offset"], "opcode": opcode, "label": row.get("target")})
    block_ends = [index for index, row in enumerate(code) if row["offset"] in leaders]
    block_ends.append(len(code))
    blocks = []
    for left, right in zip(block_ends, block_ends[1:]):
        row = code[right - 1]
        opcode, end = row["opcode"], row["end"]
        edges = []
        if opcode in CONDITIONAL_EDGES:
            jump, fall = CONDITIONAL_EDGES[opcode]
            edges.append({"to": row["target"], "condition": jump})
            if end in offsets:
                edges.append({"to": end, "condition": fall})
        elif opcode == "Jump":
            edges.append({"to": row["target"], "condition": "always"})
        elif opcode == "UnwindDispatch" and end in offsets:
            edges.append({"to": end, "condition": "no-pending-unwind"})
        elif opcode not in {"Ret", "ThrowException", "UnwindToLabel", "UnwindDispatch"} and end in offsets:
            edges.append({"to": end, "condition": "fallthrough"})
        blocks.append({"start": code[left]["offset"], "last_instruction": row["offset"], "edges": edges})
    return {"blocks": blocks, "unwind_sites": unwind}


def javascript(expression):
    operation = expression["operation"]
    if operation == "literal":
        return json.dumps(expression["value"], ensure_ascii=False)
    if operation == "undefined":
        return "undefined"
    if operation == "scope":
        return expression["name"] if MEMBER_NAME.fullmatch(expression["name"]) else None
    if operation == "property":
        base = javascript(expression["base"])
        if base is None:
            return None
        name = expression["name"]
        if MEMBER_NAME.fullmatch(name):
            if expression["base"]["operation"] == "literal":
                base = f"({base})"
            return f"{base}.{name}"
        return f"{base}[{json.dumps(name, ensure_ascii=False)}]"
    return None


def straight_line_expression(code, constants, flow):
    """Retain a single straight-line expression and its complete property access chain."""
    if len(flow["blocks"]) != 1 or flow["unwind_sites"]:
        return None
    accumulator, registers, evaluated_accesses = None, {}, []
    for row in code:
        opcode, args = row["opcode"], row["arguments"]
        if opcode == "Nop":
            continue
        if opcode == "LoadUndefined":
            accumulator = {"operation": "undefined"}
        elif opcode in LOAD_LITERALS:
            accumulator = {"operation": "literal", "value": LOAD_LITERALS[opcode]}
        elif opcode == "LoadInt":
            accumulator = {"operation": "literal", "value": args["value"]}
        elif opcode == "LoadRuntimeString":
            accumulator = {"operation": "literal", "value": row["reference"]}
        elif opcode == "LoadConst":
            value = constants[args["index"]]
            if value["type"] == "undefined":
                accumulator = {"operation": "undefined"}
            elif value["type"] in {"integer", "null", "boolean", "double"} and not isinstance(value["value"], str):
                accumulator = {"operation": "literal", "value": value["value"]}
            else:
                return None
        elif opcode in {"LoadName", "LoadQmlContextPropertyLookup", "LoadGlobalLookup"}:
            name = row["reference"] if opcode == "LoadName" else row["lookup"]["name"]
            accumulator = {"operation": "scope", "name": name}
            evaluated_accesses.append(accumulator)
        elif opcode in {"GetLookup", "LoadProperty"} and accumulator is not None:
            name = row["reference"] if opcode == "LoadProperty" else row["lookup"]["name"]
            accumulator = {"operation": "property", "base": accumulator, "name": name}
            evaluated_accesses.append(accumulator)
        elif opcode == "StoreReg":
            registers[args["reg"]] = accumulator
        elif opcode == "LoadReg":
            accumulator = registers.get(args["reg"])
        elif opcode == "MoveReg":
            registers[args["destReg"]] = registers.get(args["srcReg"])
        elif opcode == "Ret" and accumulator is not None:
            access_chain, node = [], accumulator
            while node["operation"] in {"scope", "property"}:
                access_chain.append(node)
                node = node.get("base", {"operation": "stop"})
            if [id(value) for value in evaluated_accesses] != [id(value) for value in reversed(access_chain)]:
                return None
            rendered = javascript(accumulator)
            return {"ast": accumulator, "expression": rendered} if rendered is not None else None
        else:
            return None
    return None


def class_members(unit, class_id):
    count, offset = unit.unpack("<II", 176)
    start = unit.indices(count, offset)[class_id]
    size, = unit.unpack("<I", start)
    members = unit.indices(size, start + 4)
    if any(member & (1 << 31) for member in members):
        raise ValueError("Cannot represent an accessor as a string-valued catalog entry")
    return [unit.string(member) for member in members]


def extract_catalog(unit, entry, functions):
    values, registers, sources = {}, {}, []
    accumulator = None
    for row in entry:
        opcode, args = row["opcode"], row["arguments"]
        if opcode == "LoadRuntimeString":
            accumulator = ("string", row["reference"])
        elif opcode == "StoreReg":
            registers[args["reg"]] = accumulator
        elif opcode == "LoadReg":
            accumulator = registers.get(args["reg"])
        elif opcode == "DefineObjectLiteral":
            keys = class_members(unit, args["internalClassId"])
            if len(keys) != args["argc"] or len(set(keys)) != len(keys):
                raise ValueError("Catalog object has computed or duplicate members")
            loaded = [registers[index] for index in range(args["args"], args["args"] + args["argc"])]
            if any(value is None or value[0] != "string" for value in loaded):
                raise ValueError("Catalog contains a non-string value")
            accumulator = ("object", dict(zip(keys, (value for _, value in loaded))))
        elif opcode == "LoadClosure":
            accumulator = ("closure", functions[args["value"]]["name"])
        elif opcode == "StoreNameSloppy":
            if accumulator is None:
                raise ValueError("Catalog assigns an unknown value")
            if accumulator[0] == "object":
                name = row["reference"]
                if name in values:
                    raise ValueError("Catalog assigns a map more than once")
                values[name] = accumulator[1]
                sources.append({"map": name, "publication_instruction": row["offset"], "entries": len(accumulator[1])})
        elif opcode == "Ret":
            break
        elif opcode != "DeclareVar":
            raise ValueError(f"Cannot statically extract catalog opcode {opcode}")
    return {"maps": values, "sources": sources}


def analyzed_bindings(objects, constants, functions):
    result = []
    for index, obj in enumerate(objects):
        for binding in obj["bindings"]:
            kind = binding["kind"]
            entry = {"object_index": index, "object_type": obj["type"], "object_id": obj["id"], **binding}
            if kind == "number":
                entry["literal"] = constants[binding["value_index"]]
            elif kind == "script":
                script = functions[binding["value_index"]]
                entry["function"] = script["name"]
                if "symbolic_result" in script:
                    entry["symbolic_result"] = script["symbolic_result"]
            result.append(entry)
    return result


def style_source(unit, structure, bindings):
    """Render a declaration-only singleton if all its properties are represented."""
    flags, = unit.unpack("<I", 108)
    if not flags & QML_SINGLETON or len(structure["objects"]) != 1:
        raise ValueError("The style unit is not a single-object QML singleton")
    obj = structure["objects"][0]
    if obj["id"] or obj["aliases"] or obj["signals"] or obj["methods"]:
        raise ValueError("The style unit contains unsupported declarations")
    lines = ["pragma Singleton"]
    for item in structure["imports"]:
        if item["kind"] != 1 or item["revision"] != 65535 or item["namespace"]:
            raise ValueError("The style unit requires an unsupported import form")
        lines.append(f"import {item['uri']}")
    lines.extend(("", f"{obj['type']} {{"))
    assignments = {binding["property"]: binding for binding in bindings}
    if len(assignments) != len(bindings) or len(bindings) != len(obj["properties"]):
        raise ValueError("Style declarations do not match a unique set of bindings")
    for prop in sorted(obj["properties"], key=lambda item: (item["line"], item["column"])):
        binding = assignments[prop["name"]]
        if binding["kind"] == "script" and "symbolic_result" in binding:
            value = binding["symbolic_result"]["expression"]
        elif binding["kind"] == "number" and isinstance(binding["literal"]["value"], (int, float)):
            value = json.dumps(binding["literal"]["value"])
        elif binding["kind"] in {"string", "boolean"}:
            value = json.dumps(binding["literal"], ensure_ascii=False)
        else:
            raise ValueError(f"Style property {prop['name']} lacks a recoverable value")
        if prop["list"] or prop["required"]:
            raise ValueError("Style properties use unsupported modifiers")
        readonly = "readonly " if prop["readonly"] else ""
        lines.append(f"    {readonly}property {prop['type']} {prop['name']}: {value}")
    return "\n".join([*lines, "}", ""])


def controller_accesses(functions):
    """Record adjacent appController member reads with the original instruction offsets."""
    records = []
    for function_index, function in enumerate(functions):
        for lhs, rhs in zip(function["instructions"], function["instructions"][1:]):
            if lhs["opcode"] not in {"LoadQmlContextPropertyLookup", "LoadGlobalLookup", "LoadName"}:
                continue
            if lhs.get("reference", lhs.get("lookup", {}).get("name")) != "appController":
                continue
            if rhs["opcode"] not in {"GetLookup", "LoadProperty"}:
                continue
            member = rhs.get("reference", rhs.get("lookup", {}).get("name"))
            records.append({
                "function_index": function_index, "function": function["name"], "line": function["line"],
                "controller_instruction": lhs["offset"], "member_instruction": rhs["offset"], "member": member,
            })
    return records


def style_fingerprint(structure, bindings):
    obj, = structure["objects"]
    return {
        "root_type": obj["type"],
        "imports": [{k: item[k] for k in ("kind", "uri", "namespace", "revision")} for item in structure["imports"]],
        "properties": [
            {k: item[k] for k in ("name", "type", "list", "required", "readonly")}
            for item in obj["properties"]
        ],
        "bindings": {
            item["property"]: {k: item[k] for k in ("kind", "literal", "symbolic_result") if k in item}
            for item in bindings
        },
    }


def verify_style(qmlcachegen, source, structure, original_bindings, definitions):
    compiled = source.with_suffix(".qmlc")
    subprocess.run([
        str(qmlcachegen.resolve()), "--only-bytecode", "--warnings-are-errors", "--validate-basic-blocks",
        "-o", str(compiled), str(source),
    ], check=True)
    candidate = Qv4Unit(compiled.read_bytes())
    lookups, constants = lookups_for(candidate), constants_for(candidate)
    candidate_structure = candidate.report()
    functions = []
    for function in candidate.functions:
        code = decode_function(candidate, function, definitions, lookups)
        result = straight_line_expression(code, constants, control_flow(code))
        analyzed = {"name": function["name"]}
        if result is not None:
            analyzed["symbolic_result"] = result
        functions.append(analyzed)
    candidate_bindings = analyzed_bindings(candidate_structure["objects"], constants, functions)
    if style_fingerprint(structure, original_bindings) != style_fingerprint(candidate_structure, candidate_bindings):
        raise ValueError(f"Recompiled declarations differ for {source.name}")
    return {"module": source.name, "verified_properties": len(candidate_bindings)}


def write_json(path, data, compact=False):
    path.write_text(
        json.dumps(data, ensure_ascii=False, allow_nan=False, indent=None if compact else 2) + "\n",
        encoding="utf-8",
    )


def recover(metadata, units, header, output, qmlcachegen=None):
    definitions = opcode_table(header.read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    ir_directory = output / "ir"
    ir_directory.mkdir(exist_ok=True)
    sources = json.loads(metadata.read_text(encoding="utf-8"))["units"]
    summary, references, totals, controller_refs, styles_verified = [], Counter(), Counter(), [], []
    for source in sources:
        artifact = source["unit"]
        if Path(artifact).name != artifact:
            raise ValueError(f"Unexpected unit filename {artifact}")
        data = (units / artifact).read_bytes()
        digest = sha256(data).hexdigest()
        if digest != source["sha256"]:
            raise ValueError(f"Source checksum differs for {artifact}")
        path = source["registry"]["path"]
        unit = Qv4Unit(data)
        structure = unit.report()
        lookups, constants = lookups_for(unit), constants_for(unit)
        functions, counts = [], Counter()
        function_records = unit.indices(*unit.unpack("<II", 120))
        for function, record in zip(unit.functions, function_records):
            code = decode_function(unit, function, definitions, lookups)
            flow = control_flow(code)
            result = straight_line_expression(code, constants, flow)
            analyzed = {**function, "formals": formals_for(unit, record), **flow, "instructions": code}
            if result is not None:
                analyzed["symbolic_result"] = result
                counts["symbolic_functions"] += 1
            functions.append(analyzed)
            counts.update({"instructions": len(code), "functions": 1, "basic_blocks": len(flow["blocks"])})
            counts.update({"functions_with_unwind_sites": bool(flow["unwind_sites"])})
            references.update(row["lookup"]["name"] for row in code if "lookup" in row)
        bindings = analyzed_bindings(structure["objects"], constants, functions)
        controller_refs.extend({"resource": path, **record} for record in controller_accesses(functions))
        counts.update({"bindings": len(bindings), "numeric_bindings": sum(b["kind"] == "number" for b in bindings)})
        counts.update({"symbolic_bindings": sum("symbolic_result" in b for b in bindings)})
        totals.update(counts)
        summary.append({"resource": path, "unit": artifact, "sha256": digest, **counts})
        write_json(
            ir_directory / f"{Path(artifact).stem}.json",
            {"resource": path, "unit": artifact, "sha256": digest, "lookups": lookups,
             "constants": constants, "functions": functions, "bindings": bindings},
            compact=True,
        )
        if path.endswith("/I18nCatalog.js"):
            entries = [record for record in functions if record["name"] == "%entry"]
            if len(entries) != 1:
                raise ValueError("Catalog must have exactly one entry point")
            catalog = extract_catalog(unit, entries[0]["instructions"], functions)
            write_json(output / "translation-catalog.json", {"resource": path, "sha256": digest, **catalog})
        basename = Path(path).name
        if basename in STYLE_UNITS:
            style_dir = output / "style"
            style_dir.mkdir(exist_ok=True)
            write_json(style_dir / f"{Path(basename).stem}-bindings.json", {
                "resource": path, "sha256": digest, "bindings": bindings,
            })
            candidate = style_dir / basename
            candidate.write_text(style_source(unit, structure, bindings), encoding="utf-8")
            if qmlcachegen is not None:
                styles_verified.append(verify_style(qmlcachegen, candidate, structure, bindings, definitions))
    write_json(output / "appcontroller-accesses.json", controller_refs)
    totals["controller_member_reads"] = len(controller_refs)
    return {
        "units": len(summary), "counts": totals, "resources": summary,
        "lookup_frequency": references.most_common(), "styles_verified": styles_verified,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("units", type=Path)
    parser.add_argument("qt_opcode_header", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--qmlcachegen", type=Path, help="Compile and compare style modules with Qt 6.8.3")
    args = parser.parse_args()
    summary = recover(args.metadata, args.units, args.qt_opcode_header, args.output, args.qmlcachegen)
    write_json(args.output / "summary.json", summary)
    print(json.dumps({"units": summary["units"], **summary["counts"], "styles_verified": summary["styles_verified"]}))


if __name__ == "__main__":
    main()
