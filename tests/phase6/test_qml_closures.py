from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "phase6"))
from qml_functional import assignment_binding
from qml_recovery import normalized_code


def instruction(offset, opcode, arguments=None, **metadata):
    return {"offset": offset, "end": offset + 1, "opcode": opcode,
            "arguments": arguments or {}, **metadata}


def function(*instructions):
    return {"name": "", "formals": [], "return_type": None, "unwind_sites": [],
            "instructions": list(instructions)}


class TestFunctionalQml(unittest.TestCase):
    def test_guarded_write_matches_registers_and_return_register(self):
        subject = function(
            instruction(0, "CreateCallContext"),
            instruction(1, "LoadQmlContextPropertyLookup", lookup={"name": "root"}),
            instruction(2, "GetLookup", lookup={"name": "router"}),
            instruction(3, "JumpFalse", target=12),
            instruction(4, "LoadQmlContextPropertyLookup", lookup={"name": "root"}),
            instruction(5, "GetLookup", lookup={"name": "router"}),
            instruction(6, "StoreReg", {"reg": 7}),
            instruction(7, "LoadRuntimeString", reference="ios"),
            instruction(8, "StoreReg", {"reg": 8}),
            instruction(9, "SetLookup", {"base": 7}, lookup={"name": "guidePlatform"}),
            instruction(10, "MoveReg", {"srcReg": 8, "destReg": 6}),
            instruction(12, "PopContext"),
            instruction(13, "LoadReg", {"reg": 6}),
            instruction(14, "Ret"),
        )
        self.assertEqual(assignment_binding(subject, []), 'if ((root).router) { root.router.guidePlatform = "ios" }')
        subject["instructions"][9]["arguments"]["base"] = 8
        self.assertIsNone(assignment_binding(subject, []))

    def test_closure_compares_body_independently_of_index(self):
        parent = function(instruction(0, "LoadClosure", {"value": 0}), instruction(1, "Ret"))
        child = function(instruction(0, "LoadTrue"), instruction(1, "Ret"))
        different = function(instruction(0, "LoadFalse"), instruction(1, "Ret"))
        original = normalized_code(parent, [], [child, different])
        parent["instructions"][0]["arguments"]["value"] = 1
        self.assertEqual(original, normalized_code(parent, [], [different, child]))
        self.assertNotEqual(original, normalized_code(parent, [], [child, different]))


if __name__ == "__main__":
    unittest.main()
