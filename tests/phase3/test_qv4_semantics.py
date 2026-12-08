from pathlib import Path
import struct
import sys
import unittest

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "phase3"
sys.path.insert(0, str(TOOLS))

from qv4_semantics import control_flow, decode_constant, extract_catalog, straight_line_expression


def instruction(position, end, opcode, **arguments):
    return {"offset": position, "end": end, "opcode": opcode, "arguments": arguments}


class TestQv4Semantics(unittest.TestCase):
    def test_branch_offsets_are_relative_to_instruction_end(self):
        code = [
            instruction(0, 2, "JumpFalse", offset=2),
            instruction(2, 3, "LoadTrue"),
            instruction(3, 4, "Ret"),
            instruction(4, 5, "LoadFalse"),
            instruction(5, 6, "Ret"),
        ]
        flow = control_flow(code)
        self.assertEqual(flow["blocks"][0]["edges"], [
            {"to": 4, "condition": "falsy"}, {"to": 2, "condition": "truthy"},
        ])
        self.assertIsNone(straight_line_expression(code, [], flow))

    def test_branch_cannot_land_in_an_instruction(self):
        code = [
            instruction(0, 2, "Jump", offset=1),
            instruction(2, 4, "LoadInt", value=8),
            instruction(4, 5, "Ret"),
        ]
        with self.assertRaisesRegex(ValueError, "invalid target 3"):
            control_flow(code)

    def test_unwind_handler_is_recorded_separately(self):
        code = [
            instruction(0, 2, "SetUnwindHandler", offset=1),
            instruction(2, 3, "ThrowException"),
            instruction(3, 4, "Ret"),
        ]
        flow = control_flow(code)
        self.assertEqual(flow["unwind_sites"][0]["label"], 3)
        self.assertEqual(flow["blocks"][0]["edges"], [])

    def test_primitive_constants(self):
        raw_double = struct.unpack("<Q", struct.pack("<d", -0.2))[0] ^ 0x7ff5400000000000
        self.assertEqual(decode_constant(raw_double), {"type": "double", "value": -0.2})
        self.assertEqual(decode_constant(0x0003c000fffffffe), {"type": "integer", "value": -2})
        self.assertEqual(decode_constant(0x0003800000000001), {"type": "boolean", "value": True})
        self.assertEqual(decode_constant(0), {"type": "undefined"})

    def test_does_not_discard_a_property_access_to_render_a_constant(self):
        read = instruction(0, 2, "LoadQmlContextPropertyLookup", index=0)
        read["lookup"] = {"name": "Theme"}
        prop = instruction(2, 4, "GetLookup", index=1)
        prop["lookup"] = {"name": "accent"}
        code = [read, prop, instruction(4, 5, "Ret")]
        self.assertEqual(straight_line_expression(code, [], control_flow(code))["expression"], "Theme.accent")
        discarded = [read, prop, instruction(4, 5, "LoadTrue"), instruction(5, 6, "Ret")]
        self.assertIsNone(straight_line_expression(discarded, [], control_flow(discarded)))

    def test_catalog_uses_class_member_order_and_registers(self):
        class CatalogUnit:
            strings = ["keyB", "keyA"]

            def unpack(self, fmt, offset):
                return {("<II", 176): (1, 256), ("<I", 264): (2,)}[fmt, offset]

            def indices(self, count, offset):
                return {(1, 256): (264,), (2, 268): (1, 0)}[count, offset]

            def string(self, index):
                return self.strings[index]

        code = [
            {**instruction(0, 2, "LoadRuntimeString", stringId=0), "reference": "valueA"},
            instruction(2, 4, "StoreReg", reg=7),
            {**instruction(4, 6, "LoadRuntimeString", stringId=1), "reference": "valueB"},
            instruction(6, 8, "StoreReg", reg=8),
            instruction(8, 12, "DefineObjectLiteral", internalClassId=0, argc=2, args=7),
            {**instruction(12, 14, "StoreNameSloppy", name=0), "reference": "ES"},
            instruction(14, 15, "Ret"),
        ]
        result = extract_catalog(CatalogUnit(), code, [])
        self.assertEqual(result["maps"], {"ES": {"keyA": "valueA", "keyB": "valueB"}})


if __name__ == "__main__":
    unittest.main()
