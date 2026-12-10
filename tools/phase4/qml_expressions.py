"""Lift a conservative subset of Qt 6.8.3 QV4 to editable JavaScript expressions."""

from dataclasses import dataclass
import json
import re


IDENTIFIER = re.compile(r"[A-Za-z_$][A-Za-z0-9_$]*\Z")
BINARY = {
    "Add": "+", "Sub": "-", "Mul": "*", "Div": "/", "Mod": "%",
    "CmpEq": "==", "CmpNe": "!=", "CmpGt": ">", "CmpGe": ">=",
    "CmpLt": "<", "CmpLe": "<=", "CmpStrictEqual": "===",
    "CmpStrictNotEqual": "!==", "CmpIn": "in", "CmpInstanceOf": "instanceof",
    "BitAnd": "&", "BitOr": "|", "BitXor": "^", "Shl": "<<", "Shr": ">>", "UShr": ">>>",
}
UNARY = {"UNot": "!", "UPlus": "+", "UMinus": "-", "UCompl": "~"}
PRIMITIVES = {"LoadZero": 0, "LoadTrue": True, "LoadFalse": False, "LoadNull": None}
SIGNIFICANT_MEMBERS = {
    "activateLicenseKey", "activeLicenseKey", "licenseActivating", "licenseKeyInput",
    "licenseStatusMessage", "licenseStatusError", "licenseIsLifetime", "licenseExpiresText",
}


class UnsupportedExpression(Exception):
    pass


@dataclass(frozen=True)
class Value:
    source: str
    effects: tuple = ()
    choices: tuple = ()


def literal(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False).replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")


def field(row):
    return row.get("reference", row.get("lookup", {}).get("name"))


def contains_activation(function):
    return any(field(row) in SIGNIFICANT_MEMBERS for row in function["instructions"])


def identifier(name):
    if not name or not IDENTIFIER.fullmatch(name):
        raise UnsupportedExpression
    return name


def member(base, name):
    if name and IDENTIFIER.fullmatch(name):
        return f"({base.source}).{name}"
    if name is None:
        raise UnsupportedExpression
    return f"({base.source})[{literal(name)}]"


def constant_value(constants, index):
    record = constants[index]
    if record["type"] == "undefined":
        return Value("undefined")
    if record["type"] in {"null", "integer", "boolean", "double"} and not isinstance(record["value"], str):
        return Value(literal(record["value"]))
    raise UnsupportedExpression


def lift_value(function, constants):
    instructions = function["instructions"]
    formals = function["formals"]
    if not instructions or function["unwind_sites"] or contains_activation(function):
        return None
    instruction_at = {row["offset"]: row for row in instructions}
    try:
        arguments = {6 + index: Value(identifier(formal["name"])) for index, formal in enumerate(formals)}
        budget = [256]
        return lift_path(instructions[0]["offset"], None, arguments, (), (), instruction_at, constants, budget)
    except (UnsupportedExpression, KeyError):
        return None


def return_lines(value):
    if not value.choices:
        return [f"return {value.source}"]
    condition, yes, no = value.choices
    yes_lines = return_lines(yes)
    if len(yes_lines) == 1:
        return [f"if ({condition.source}) {yes_lines[0]}", *return_lines(no)]
    return [
        f"if ({condition.source}) {{", *("    " + line for line in yes_lines), "}",
        *return_lines(no),
    ]


def lift_method_prologue(function, constants):
    """Preserve simple local call results that the original function reuses."""
    if not function["instructions"] or function["unwind_sites"] or contains_activation(function):
        return None
    instructions = function["instructions"]
    registers = {6 + index: Value(formal["name"]) for index, formal in enumerate(function["formals"])}
    preamble = []
    index = 0
    while index + 1 < len(instructions):
        call, store = instructions[index:index + 2]
        if call["opcode"] != "CallQmlContextPropertyLookup" or store["opcode"] != "StoreReg":
            break
        args = call["arguments"]
        register = store["arguments"]["reg"]
        try:
            name = identifier(field(call))
            parameters = [registers[i].source for i in range(args["argv"], args["argv"] + args["argc"])]
        except (UnsupportedExpression, KeyError):
            return None
        local = f"recoveredResult{register}"
        if local in {formal["name"] for formal in function["formals"]} or register in registers:
            return None
        preamble.append(f"var {local} = {name}({', '.join(parameters)})")
        registers[register] = Value(local)
        index += 2
    if not preamble or index >= len(instructions):
        return None
    try:
        first = instructions[index]["offset"]
        tail = {row["offset"]: row for row in instructions[index:]}
        result = lift_path(first, None, registers, (), (), tail, constants, [256])
    except (UnsupportedExpression, KeyError):
        return None
    return [*preamble, *return_lines(result)]


def lift_path(offset, accumulator, registers, trace, previous_conditions, instructions, constants, budget):
    while offset in instructions:
        budget[0] -= 1
        if budget[0] <= 0 or len(previous_conditions) > 8:
            raise UnsupportedExpression
        row = instructions[offset]
        opcode, args = row["opcode"], row["arguments"]
        if opcode == "Ret" and accumulator is not None:
            if accumulator.effects == trace:
                return accumulator
            if previous_conditions and accumulator is previous_conditions[-1] and not trace:
                return accumulator
            raise UnsupportedExpression
        if opcode == "Jump":
            if row["target"] <= offset:
                raise UnsupportedExpression
            offset = row["target"]
            continue
        if opcode == "RecoveredLiteralSelection" and accumulator is not None:
            yes, no = args["values"]
            accumulator = Value(f"({accumulator.source} ? {yes} : {no})", accumulator.effects)
            offset = row["end"]
            continue
        if opcode in {"JumpFalse", "JumpTrue"} and accumulator is not None:
            if row["target"] <= offset or accumulator.effects != trace:
                raise UnsupportedExpression
            targets = (row["end"], row["target"]) if opcode == "JumpFalse" else (row["target"], row["end"])
            branches = [
                lift_path(target, accumulator, registers.copy(), (), (*previous_conditions, accumulator),
                          instructions, constants, budget)
                for target in targets
            ]
            yes, no = branches
            if yes is accumulator and no is not accumulator:
                return Value(f"({accumulator.source} || {no.source})")
            if no is accumulator and yes is not accumulator:
                return Value(f"({accumulator.source} && {yes.source})")
            if yes is accumulator or no is accumulator:
                raise UnsupportedExpression
            return Value(f"({accumulator.source} ? {yes.source} : {no.source})", choices=(accumulator, yes, no))
        if opcode in PRIMITIVES:
            accumulator = Value(literal(PRIMITIVES[opcode]))
        elif opcode == "LoadUndefined":
            accumulator = Value("undefined")
        elif opcode == "DefineObjectLiteral" and args["argc"] == 0:
            accumulator = Value("({})")
        elif opcode == "LoadInt":
            accumulator = Value(str(args["value"]))
        elif opcode == "LoadRuntimeString":
            accumulator = Value(literal(row["reference"]))
        elif opcode == "LoadConst":
            accumulator = constant_value(constants, args["index"])
        elif opcode == "MoveConst":
            registers[args["destTemp"]] = constant_value(constants, args["constIndex"])
        elif opcode == "MoveReg":
            registers[args["destReg"]] = registers[args["srcReg"]]
        elif opcode == "LoadReg":
            accumulator = registers[args["reg"]]
        elif opcode == "StoreReg" and accumulator is not None:
            registers[args["reg"]] = accumulator
        elif opcode in {"LoadName", "LoadGlobalLookup", "LoadQmlContextPropertyLookup"}:
            accumulator = Value(identifier(field(row)), (offset,))
            trace += (offset,)
        elif opcode == "RecoveredTypeofName":
            accumulator = Value(f"(typeof {identifier(field(row))})", (offset,))
            trace += (offset,)
        elif opcode in {"GetLookup", "LoadProperty"} and accumulator is not None:
            accumulator = Value(member(accumulator, field(row)), (*accumulator.effects, offset))
            trace += (offset,)
        elif opcode == "LoadElement" and accumulator is not None:
            base = registers[args["base"]]
            accumulator = Value(f"({base.source})[{accumulator.source}]", (*base.effects, *accumulator.effects, offset))
            trace += (offset,)
        elif opcode in BINARY and accumulator is not None:
            lhs = registers[args["lhs"]]
            accumulator = Value(f"({lhs.source} {BINARY[opcode]} {accumulator.source})", (*lhs.effects, *accumulator.effects, offset))
            trace += (offset,)
        elif opcode in UNARY and accumulator is not None:
            accumulator = Value(f"({UNARY[opcode]}{accumulator.source})", (*accumulator.effects, offset))
            trace += (offset,)
        elif opcode in {"CallProperty", "CallPropertyLookup", "CallName", "CallGlobalLookup", "CallQmlContextPropertyLookup"}:
            parameters = [registers[i] for i in range(args["argv"], args["argv"] + args["argc"])]
            base = registers.get(args.get("base"))
            expr = member(base, field(row)) if base is not None else identifier(field(row))
            call_effects = tuple(effect for parameter in parameters for effect in parameter.effects)
            base_effects = base.effects if base is not None else ()
            accumulator = Value(f"{expr}({', '.join(p.source for p in parameters)})", (*base_effects, *call_effects, offset))
            trace += (offset,)
        elif opcode != "Nop":
            raise UnsupportedExpression
        offset = row["end"]
    raise UnsupportedExpression
