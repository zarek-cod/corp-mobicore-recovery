from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "phase5"))

from qml_incremental import combine, context_binding, merge_literal_diamonds, void_body
from qml_expressions import lift_value, Value


def instruction(pos, opcode, *, name=None, target=None, **arguments):
    row = {"offset": pos, "end": pos + 1, "opcode": opcode, "arguments": arguments}
    if name is not None:
        row["reference"] = name
    if target is not None:
        row["target"] = target
    return row


def function(rows):
    return {"name": "test", "instructions": rows, "formals": [], "unwind_sites": []}


class TestQmlIncremental(unittest.TestCase):
    def test_decision_with_the_same_fallthrough_folds_to_and(self):
        fallback = Value("fallback")
        nested = Value("", choices=(Value("second"), Value("result"), fallback))
        combined = combine(Value("", choices=(Value("first"), nested, fallback)))
        self.assertEqual(combined.source, "((first && second) ? result : fallback)")

    def test_literal_diamond_reaches_the_single_call_site(self):
        rows = [
            instruction(0, "LoadName", name="compact"),
            instruction(1, "JumpFalse", target=4),
            instruction(2, "LoadInt", value=36),
            instruction(3, "Jump", target=5),
            instruction(4, "LoadInt", value=44),
            instruction(5, "StoreReg", reg=9),
            instruction(6, "CallName", name="size", argv=9, argc=1),
            instruction(7, "Ret"),
        ]
        result = lift_value(merge_literal_diamonds(function(rows)), [])
        self.assertEqual(result.source, "size((compact ? 36 : 44))")

    def test_diamond_does_not_remove_a_shared_branch_destination(self):
        rows = [
            instruction(0, "Jump", target=5),
            instruction(1, "LoadTrue"),
            instruction(2, "JumpFalse", target=5),
            instruction(3, "LoadInt", value=36),
            instruction(4, "Jump", target=6),
            instruction(5, "LoadInt", value=44),
            instruction(6, "Ret"),
        ]
        self.assertEqual(merge_literal_diamonds(function(rows))["instructions"], rows)

    def test_context_guard_preserves_the_single_event_call(self):
        rows = [
            instruction(0, "CreateCallContext"),
            instruction(1, "LoadName", name="enabled"),
            instruction(2, "JumpFalse", target=5),
            instruction(3, "CallName", name="clicked", argv=0, argc=0),
            instruction(4, "StoreReg", reg=6),
            instruction(5, "PopContext"),
            instruction(6, "LoadReg", reg=6),
            instruction(7, "Ret"),
        ]
        self.assertEqual(context_binding(function(rows), []), "if (enabled) { clicked() }")

    def test_implicit_void_result_stays_a_statement(self):
        rows = [
            instruction(0, "CallName", name="refresh", argv=0, argc=0),
            instruction(1, "LoadUndefined"),
            instruction(2, "Ret"),
        ]
        self.assertEqual(void_body(function(rows), []), ["refresh()"])


if __name__ == "__main__":
    unittest.main()
