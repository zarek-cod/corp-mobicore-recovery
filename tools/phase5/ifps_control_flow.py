"""Inventory original IFPS bodies and validate simple installer callbacks."""

import argparse
import hashlib
import json
from pathlib import Path

from refinery.lib.inno.ifps import IFPSFile, Op, OperandType, VariableType


CALLBACKS = {
    'ACTIONINSTALLCLICK': ('SELECTACTION', 0),
    'ACTIONREPAIRCLICK': ('SELECTACTION', 1),
    'ACTIONUNINSTALLCLICK': ('SELECTACTION', 2),
    'LANGVICLICK': ('SETUILANGUAGE', 0),
    'LANGENCLICK': ('SETUILANGUAGE', 1),
    'LANGESCLICK': ('SETUILANGUAGE', 2),
    'LANGPTCLICK': ('SETUILANGUAGE', 3),
}
CALL_PATTERN = [Op.PushType, Op.Assign, Op.Call, Op.Pop, Op.Ret]


def simple_callback(function):
    if not function.body or [ins.opcode for ins in function.body] != CALL_PATTERN:
        return None
    push, assign, call, _, _ = function.body
    destination, value = assign.operands
    if (str(push.operands[0]) != 'Integer' or destination.type != OperandType.Variable
            or destination.variable.type != VariableType.Local or destination.variable.index != 1
            or not value.immediate or type(value.value.value) is not int):
        return None
    if (function.decl is None or len(function.decl.parameters) != 1
            or str(function.decl.parameters[0].type) != 'TObject'):
        return None
    return call.callee().name.upper(), value.value.value


def procedure_report(index, function):
    blocks = function.get_basic_blocks()
    return {
        'index': index,
        'name': function.name,
        'declaration': repr(function),
        'code_sha256': hashlib.sha256(b''.join(ins.encoded for ins in function.body)).hexdigest(),
        'instructions': len(function.body),
        'blocks': [
            {'start': start, 'targets': sorted(block.targets), 'instructions': len(block.body)}
            for start, block in sorted(blocks.items())
        ],
        'calls': [{'offset': ins.offset, 'name': ins.callee().name}
                  for ins in function.body if ins.opcode == Op.Call],
        'exception_frames': [{'offset': ins.offset, 'targets': list(ins.operands)}
                             for ins in function.body if ins.opcode == Op.PushEH],
    }


def inventory(data):
    script = IFPSFile.Parse(data, 'cp1252')
    bodies = [procedure_report(index, function) for index, function in enumerate(script.functions) if function.body]
    callbacks = {}
    for function in script.functions:
        name = function.name.upper()
        if name not in CALLBACKS:
            continue
        found = simple_callback(function)
        if found != CALLBACKS[name]:
            raise ValueError(f'Unexpected bytecode for {name}')
        callbacks[name] = {'callee': found[0], 'integer_argument': found[1]}
    if callbacks.keys() != CALLBACKS.keys():
        raise ValueError('The installer is missing one or more expected callbacks')
    return {'sha256': hashlib.sha256(data).hexdigest(), 'internal_bodies': len(bodies),
            'basic_blocks': sum(len(body['blocks']) for body in bodies),
            'callback_arguments_verified': callbacks, 'procedures': bodies}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bytecode', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        result = inventory(args.bytecode.read_bytes())
        args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    except (OSError, ValueError, EOFError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
