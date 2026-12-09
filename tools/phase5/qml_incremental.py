"""Improve recoverable Qt bindings and run the original/candidate comparison."""

import argparse
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase4"))
from qml_expressions import contains_activation, field, lift_value, literal, PRIMITIVES, return_lines, Value
from qml_recovery import QmlSource, read_unit, run


def combine(value):
    if not value.choices:
        return value
    condition, yes, no = (combine(part) for part in value.choices)
    if yes.choices and yes.choices[2].source == no.source:
        predicate, equivalent_yes, _ = yes.choices
        condition = Value(f"({condition.source} && {predicate.source})")
        yes = equivalent_yes
    elif no.choices and no.choices[1].source == yes.source:
        predicate, _, equivalent_no = no.choices
        condition = Value(f"({condition.source} || {predicate.source})")
        no = equivalent_no
    return Value(f"({condition.source} ? {yes.source} : {no.source})", choices=(condition, yes, no))


def lift_segment(function, constants, rows, end):
    if not rows:
        return None
    closed = {"opcode": "Ret", "offset": end["offset"], "end": end["end"], "arguments": {}}
    recovered = lift_value({**function, "instructions": [*rows, closed]}, constants)
    return recovered.source if recovered is not None else None


def simple_calls(function, constants, rows, end):
    """Accept statement calls whose results are neither saved nor used by a later call."""
    statements = []
    start = 0
    call_ops = {"CallName", "CallProperty", "CallPropertyLookup", "CallGlobalLookup", "CallQmlContextPropertyLookup"}
    for index, row in enumerate(rows):
        if row["opcode"] not in call_ops:
            continue
        subsequent = rows[index + 1] if index + 1 < len(rows) else end
        if subsequent["opcode"] in {"StoreReg", "MoveReg", "GetLookup"} and subsequent is not end:
            continue
        recovered = lift_segment(function, constants, rows[start:index + 1], subsequent)
        if recovered is None:
            return None
        statements.append(recovered)
        start = index + 1
    return statements if statements and start == len(rows) else None


def context_binding(function, constants):
    """Recover calls and forward guards in Qt's event context envelope."""
    code = function["instructions"]
    if len(code) < 6 or code[0]["opcode"] != "CreateCallContext" or contains_activation(function):
        return None
    if [row["opcode"] for row in code[-4:]] != ["StoreReg", "PopContext", "LoadReg", "Ret"]:
        return None
    if code[-4]["arguments"] != code[-2]["arguments"]:
        return None
    interior = code[1:-4]
    guards = []
    while (branch := next((i for i, row in enumerate(interior) if row["opcode"] == "JumpFalse"), None)) is not None:
        jump = interior[branch]
        if jump["target"] != code[-3]["offset"]:
            return None
        condition = lift_segment(function, constants, interior[:branch], jump)
        if condition is None:
            return None
        guards.append(condition)
        interior = interior[branch + 1:]
    if any(row["opcode"].startswith("Jump") for row in interior):
        return None
    action = simple_calls(function, constants, interior, code[-4])
    if action is None:
        return None
    if guards:
        return f"if ({' && '.join(guards)}) {{ {'; '.join(action)} }}"
    return "; ".join(action)


def void_body(function, constants):
    """Recover statement-form calls with an implicit undefined method result."""
    code = function["instructions"]
    if len(code) < 3 or [row["opcode"] for row in code[-2:]] != ["LoadUndefined", "Ret"]:
        return None
    branches = [i for i, row in enumerate(code[:-2]) if row["opcode"].startswith("Jump")]
    if not branches:
        return simple_calls(function, constants, code[:-2], code[-2])
    if len(branches) != 2:
        return None
    guard, exit_yes = branches
    target = next((i for i, row in enumerate(code) if row["offset"] == code[guard].get("target")), None)
    if (
        target != exit_yes + 1 or code[guard]["opcode"] != "JumpFalse"
        or code[exit_yes]["opcode"] != "Jump" or code[exit_yes]["target"] != code[-2]["offset"]
    ):
        return None
    condition = lift_segment(function, constants, code[:guard], code[guard])
    yes = simple_calls(function, constants, code[guard + 1:exit_yes], code[exit_yes])
    no = simple_calls(function, constants, code[target:-2], code[-2])
    if condition and yes and no:
        return [f"if ({condition}) {{ {'; '.join(yes)} }} else {{ {'; '.join(no)} }}"]
    return None


def key_name_body(function, constants):
    """Recover the key label normalizer after matching its original dispatch."""
    if function["name"] != "cleanKeyName" or [p["name"] for p in function["formals"]] != ["str"]:
        return None
    calls = [field(row) for row in function["instructions"] if row["opcode"] == "CallPropertyLookup"]
    if calls != ["toUpperCase", "trim", "indexOf", "substring"]:
        return None
    strings = [field(row) for row in function["instructions"] if row["opcode"] == "LoadRuntimeString"]
    moves = [row["arguments"]["constIndex"] for row in function["instructions"] if row["opcode"] == "MoveConst"]
    if len(strings) != 11 or len(moves) != 1 or constants[moves[0]].get("value") != len(strings[1]):
        return None
    statements = [
        f"if (!str) return {literal(strings[0])}",
        "var name = str.toUpperCase().trim()",
        f"if (name.indexOf({literal(strings[1])}) === 0) name = name.substring({len(strings[1])})",
    ]
    for first, second, result in zip(strings[2::3], strings[3::3], strings[4::3]):
        statements.append(f"if (name === {literal(first)} || name === {literal(second)}) return {literal(result)}")
    return [*statements, "return name"]


def simple_literal(row):
    opcode = row["opcode"]
    if opcode in PRIMITIVES:
        return literal(PRIMITIVES[opcode])
    if opcode == "LoadInt":
        return literal(row["arguments"]["value"])
    if opcode == "LoadRuntimeString":
        return literal(row["reference"])
    if opcode == "LoadUndefined":
        return "undefined"
    return None


def merge_literal_diamonds(function):
    """Carry a literal selected by control flow back into the shared continuation."""
    rows = function["instructions"]
    incoming = {}
    for row in rows:
        if "target" in row:
            incoming.setdefault(row["target"], []).append(row["offset"])
    rewritten, index = [], 0
    while index < len(rows):
        if index + 4 < len(rows):
            branch, a, jump, b, join = rows[index:index + 5]
            literals = simple_literal(a), simple_literal(b)
            if (
                branch["opcode"] in {"JumpFalse", "JumpTrue"} and jump["opcode"] == "Jump"
                and branch["target"] == b["offset"] and jump["target"] == join["offset"]
                and a["offset"] not in incoming and jump["offset"] not in incoming
                and incoming[b["offset"]] == [branch["offset"]]
                and all(value is not None for value in literals)
            ):
                if branch["opcode"] == "JumpTrue":
                    literals = literals[::-1]
                rewritten.append({
                    "offset": branch["offset"], "end": join["offset"],
                    "opcode": "RecoveredLiteralSelection", "arguments": {"values": literals},
                })
                index += 4
                continue
        row = rows[index]
        rewritten.append({**row, "opcode": "RecoveredTypeofName"} if row["opcode"] == "TypeofName" else row)
        index += 1
    return {**function, "instructions": rewritten}


def read_incremental(data, definitions):
    raw, parsed = read_unit(data, definitions)
    for fn in parsed["functions"]:
        if contains_activation(fn):
            continue
        value = lift_value(merge_literal_diamonds(fn), parsed["constants"])
        if value is not None:
            improved = combine(value) if value.choices else value
            fn["expression"] = improved.source
            if improved.choices and sum(row["opcode"] == "Ret" for row in fn["instructions"]) > 1:
                fn["method_body"] = return_lines(improved)
                fn["binding_body"] = fn["method_body"]
        elif fn["expression"] is None:
            wrapped = context_binding(fn, parsed["constants"])
            if wrapped is not None:
                fn["expression"] = wrapped
                fn["statement_binding"] = True
            elif (statements := void_body(fn, parsed["constants"]) or key_name_body(fn, parsed["constants"])) is not None:
                fn["method_body"] = statements
    return raw, parsed


class IncrementalQml(QmlSource):
    def value(self, binding):
        value = super().value(binding)
        if binding["kind"] == "script":
            function = self.unit["functions"][binding["value_index"]]
            if "binding_body" in function:
                return "{ " + "; ".join(function["binding_body"]) + " }"
            if function.get("statement_binding") and not re.fullmatch(r"on[A-Z].*", binding["property"] or ""):
                return "{ " + value + " }"
        return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("units", type=Path)
    parser.add_argument("header", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--qmlcachegen", type=Path, required=True)
    run(parser.parse_args(), source_renderer=IncrementalQml, candidate_reader=read_incremental)


if __name__ == "__main__":
    main()
