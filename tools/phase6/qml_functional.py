"""Recover guarded QV4 property writes and the deferred Loader handler."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase5"))
from qml_incremental import IncrementalQml, lift_segment, read_incremental
from qml_expressions import IDENTIFIER, contains_activation, field
from qml_recovery import run


def opcodes(rows):
    return [row["opcode"] for row in rows]


def assignment_binding(function, constants):
    code = function["instructions"]
    if function["unwind_sites"] or len(code) < 12 or code[0]["opcode"] != "CreateCallContext":
        return None
    move, pop, load, _ = code[-4:]
    if opcodes(code[-4:]) != ["MoveReg", "PopContext", "LoadReg", "Ret"]:
        return None
    if move["arguments"]["destReg"] != load["arguments"]["reg"]:
        return None

    conditions, start = [], 1
    for i, row in enumerate(code[1:-4], 1):
        if not row["opcode"].startswith("Jump"):
            continue
        if row["opcode"] != "JumpFalse" or row["target"] != pop["offset"]:
            return None
        segment = code[start:i]
        if any(op.endswith("Lookup") and op not in {"LoadQmlContextPropertyLookup", "GetLookup"}
               for op in opcodes(segment)):
            return None
        condition = lift_segment(function, constants, segment, row)
        if condition is None:
            return None
        conditions.append(condition)
        start = i + 1

    statements = []
    for i, write in enumerate(code[start:-4], start):
        if write["opcode"] != "SetLookup":
            continue
        read, lookup, register = code[start:start + 3]
        if i <= start + 3 or opcodes((read, lookup, register)) != [
            "LoadQmlContextPropertyLookup", "GetLookup", "StoreReg"
        ] or write["arguments"]["base"] != register["arguments"]["reg"]:
            return None
        names = [field(row) for row in (read, lookup, write)]
        if any(not name or not IDENTIFIER.fullmatch(name) for name in names):
            return None
        rhs = code[start + 3:i]
        end = write
        if i == len(code) - 5:
            if rhs[-1]["opcode"] != "StoreReg" or rhs[-1]["arguments"]["reg"] != move["arguments"]["srcReg"]:
                return None
            end, rhs = rhs[-1], rhs[:-1]
        if opcodes(rhs) not in (["LoadInt"], ["LoadRuntimeString"], ["LoadQmlContextPropertyLookup", "GetLookup"]):
            return None
        value = lift_segment(function, constants, rhs, end)
        if value is None:
            return None
        statements.append(f"{'.'.join(names)} = {value}")
        start = i + 1
    if not statements or start != len(code) - 4:
        return None
    body = "; ".join(statements)
    return f"if ({' && '.join(conditions)}) {{ {body} }}" if conditions else body


def deferred_loader(function, functions):
    if function["name"] != "expression for onStatusChanged":
        return None
    code = function["instructions"]
    status_check = ["LoadQmlContextPropertyLookup", "StoreReg", "LoadQmlContextPropertyLookup",
                    "GetLookup", "CmpStrictEqual", "JumpFalse"]
    if opcodes(code) != ["CreateCallContext", *status_check, "LoadQmlContextPropertyLookup", "StoreReg",
                        "LoadClosure", "StoreReg", "CallPropertyLookup", "StoreReg", "PopContext", "LoadReg", "Ret"]:
        return None
    child = functions[code[9]["arguments"]["value"]]
    inner = child["instructions"]
    if child["name"] or child["formals"] or opcodes(inner) != [
        *status_check, "LoadTrue", "StoreNameSloppy", "LoadUndefined", "Ret"
    ]:
        return None
    if any(fn["unwind_sites"] for fn in (function, child)):
        return None
    if [field(code[i]) for i in (1, 3, 4, 7, 11)] != ["status", "Loader", "Ready", "Qt", "callLater"]:
        return None
    if [field(inner[i]) for i in (0, 2, 3, 7)] != ["status", "Loader", "Ready", "loadedOnce"]:
        return None
    if code[6]["target"] != code[-3]["offset"] or inner[5]["target"] != inner[-2]["offset"]:
        return None
    call = code[11]["arguments"]
    if (call["argc"] != 1 or call["argv"] != code[10]["arguments"]["reg"]
            or call["base"] != code[8]["arguments"]["reg"]
            or code[12]["arguments"] != code[-2]["arguments"]
            or code[5]["arguments"]["lhs"] != code[2]["arguments"]["reg"]
            or inner[4]["arguments"]["lhs"] != inner[1]["arguments"]["reg"]):
        return None
    return "if (status === Loader.Ready) { Qt.callLater(function() { if (status === Loader.Ready) loadedOnce = true }) }"


def read_functional(data, definitions):
    raw, parsed = read_incremental(data, definitions)
    for function in parsed["functions"]:
        if function["expression"] is not None or contains_activation(function):
            continue
        source = (assignment_binding(function, parsed["constants"])
                  or deferred_loader(function, parsed["functions"]))
        if source is not None:
            function["expression"] = source
            function["statement_binding"] = True
    return raw, parsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("units", type=Path)
    parser.add_argument("header", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--qmlcachegen", type=Path, required=True)
    run(parser.parse_args(), source_renderer=IncrementalQml, candidate_reader=read_functional)


if __name__ == "__main__":
    main()
