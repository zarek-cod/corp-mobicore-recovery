import importlib.util
from pathlib import Path
from types import SimpleNamespace
import unittest

from refinery.lib.inno.ifps import Instruction, Op, Operand, OperandType, VariableSpec, VariableType


PATH = Path(__file__).resolve().parents[2] / 'tools' / 'phase5' / 'ifps_control_flow.py'
SPEC = importlib.util.spec_from_file_location('ifps_control_flow', PATH)
FLOW = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(FLOW)


def callback(destination_index=1):
    operand = Operand(OperandType.Variable, variable=VariableSpec(destination_index, VariableType.Local))
    value = Operand(OperandType.Value, value=SimpleNamespace(value=2))
    call = SimpleNamespace(opcode=Op.Call, callee=lambda: SimpleNamespace(name='selectAction'))
    return SimpleNamespace(
        body=[Instruction(0, Op.PushType, operands=['Integer']), Instruction(5, Op.Assign, operands=[operand, value]),
              call, Instruction(25, Op.Pop), Instruction(26, Op.Ret)],
        decl=SimpleNamespace(parameters=[SimpleNamespace(type='TObject')]))


class SimpleCallbackTests(unittest.TestCase):
    def test_recovers_integer_argument_of_exact_stack_pattern(self):
        self.assertEqual(FLOW.simple_callback(callback()), ('SELECTACTION', 2))

    def test_rejects_assignment_to_a_different_local(self):
        self.assertIsNone(FLOW.simple_callback(callback(destination_index=2)))


if __name__ == '__main__':
    unittest.main()
