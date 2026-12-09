from pathlib import Path
import sys
import unittest

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "phase4"
sys.path.insert(0, str(TOOLS))

from qml_expressions import lift_method_prologue, lift_value
from qml_recovery import compare_qml, exact, normalized_code, QmlSource


def instruction(position, end, opcode, reference=None, target=None, **args):
    result = {"offset": position, "end": end, "opcode": opcode, "arguments": args}
    if reference is not None:
        result["reference"] = reference
    if target is not None:
        result["target"] = target
    return result


def function(instructions, formals=()):
    return {"instructions": instructions, "formals": [{"name": name} for name in formals], "unwind_sites": []}


def obj(type_name, bindings=()):
    return {
        "type": type_name, "id": "", "flags": 0, "default_property": None, "properties": [], "aliases": [],
        "signals": [], "enums": [], "inline_components": [], "required_inherited": [],
        "methods": [], "bindings": list(bindings),
    }


def unit(objects):
    return {"objects": objects, "functions": [], "flags": 35, "imports": [], "constants": []}


class TestQmlRecovery(unittest.TestCase):
    def test_arithmetic_retains_operand_order(self):
        code = [
            instruction(0, 1, "LoadInt", value=7),
            instruction(1, 2, "StoreReg", reg=8),
            instruction(2, 3, "LoadInt", value=3),
            instruction(3, 4, "Sub", lhs=8),
            instruction(4, 5, "Ret"),
        ]
        result = lift_value(function(code), [])
        self.assertEqual(result.source, "(7 - 3)")

    def test_conditional_reuses_the_tested_value_only_once(self):
        code = [
            instruction(0, 2, "LoadName", reference="visible", name=0),
            instruction(2, 4, "StoreReg", reg=8),
            instruction(4, 6, "JumpFalse", target=9, offset=3),
            instruction(6, 8, "LoadInt", value=1),
            instruction(8, 9, "Ret"),
            instruction(9, 11, "LoadReg", reg=8),
            instruction(11, 12, "Ret"),
        ]
        result = lift_value(function(code), [])
        self.assertEqual(result.source, "(visible && 1)")

    def test_dropped_property_read_blocks_recovery(self):
        code = [
            instruction(0, 2, "LoadName", reference="control", name=0),
            instruction(2, 4, "LoadProperty", reference="text", name=1),
            instruction(4, 5, "LoadFalse"),
            instruction(5, 6, "Ret"),
        ]
        self.assertIsNone(lift_value(function(code), []))

    def test_prologue_fixes_one_variable_binding(self):
        code = [
            instruction(0, 4, "CallQmlContextPropertyLookup", reference="normalize", index=0, argc=1, argv=6),
            instruction(4, 6, "StoreReg", reg=8),
            instruction(6, 8, "LoadReg", reg=8),
            instruction(8, 9, "Ret"),
        ]
        result = lift_method_prologue(function(code, ("language",)), [])
        self.assertEqual(result, ["var recoveredResult8 = normalize(language)", "return recoveredResult8"])

    def test_attached_properties_are_dotted_bindings(self):
        attachment = {"kind": "attached", "line": 5, "column": 5, "flags": 0, "property": "Layout", "value_index": 1}
        inner = {"kind": "boolean", "line": 5, "column": 12, "flags": 0, "property": "fillWidth", "literal": True}
        data = unit([obj("Item", [attachment]), obj("Layout", [inner])])
        result, gaps = QmlSource(data).render()
        self.assertIn("Layout.fillWidth: true", result)
        self.assertNotIn("Layout {", result)
        self.assertEqual(gaps, [])

    def test_normalizes_relative_jump_widths(self):
        small = function([instruction(0, 2, "Jump", target=2, offset=0), instruction(2, 3, "Ret")])
        wide = function([instruction(0, 5, "Jump", target=5, offset=0), instruction(5, 6, "Ret")])
        self.assertEqual(normalized_code(small, []), normalized_code(wide, []))

    def test_a_changed_literal_prevents_exact_classification(self):
        binding = {"kind": "string", "line": 1, "column": 1, "flags": 0, "property": "text", "literal": "original"}
        before = unit([obj("Item", [binding])])
        after = unit([obj("Item", [{**binding, "literal": "changed"}])])
        self.assertTrue(exact(compare_qml(before, before)))
        change = compare_qml(before, after)
        self.assertFalse(exact(change))
        self.assertEqual(change["bindings"]["changed"], [(("string", "text", 0),)])


if __name__ == "__main__":
    unittest.main()
