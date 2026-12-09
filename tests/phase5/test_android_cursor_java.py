from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "phase5"))

from android_cursor_java import compare_methods, method_source, smali_records


class TestAndroidCursorJava(unittest.TestCase):
    def test_method_kinds_exclude_abstract_and_native_from_body_denominator(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "kinds.smali"
            path.write_text(
                ".method public abstract waitForConnection()V\n.end method\n"
                ".method public static native getHandle()J\n.end method\n"
                ".method public run()V\n    return-void\n.end method\n",
                encoding="utf-8",
            )
            records = smali_records(path)
        self.assertEqual({name: row["kind"] for name, row in records.items()}, {
            "waitForConnection()V": "abstract", "getHandle()J": "native", "run()V": "concrete",
        })

    def test_method_delimiters_ignore_braces_in_literals_and_comments(self):
        method = 'public int value() { /* } */ String literal = "{"; if (literal != null) { return 2; } return 1; }'
        text = f"class Demo {{\n{method}\npublic int other() {{return 3;}}\n}}"
        self.assertEqual(method_source(text, "public int value()"), method)

    def test_smali_comparison_distinguishes_call_order_from_same_counts(self):
        before = """.method public run()V
    .registers 1
    .line 1
    invoke-static {}, LDemo;->first()V
    invoke-static {}, LDemo;->second()V
    return-void
.end method
"""
        after = before.replace("->first()", "->temporary()").replace("->second()", "->first()").replace("->temporary()", "->second()")
        with TemporaryDirectory() as directory:
            source, candidate = (Path(directory) / name for name in ("source.smali", "candidate.smali"))
            source.write_text(before, encoding="utf-8")
            candidate.write_text(after, encoding="utf-8")
            compared = compare_methods(smali_records(source), smali_records(candidate))["run()V"]
        self.assertTrue(compared["invocation_counts_match"])
        self.assertFalse(compared["ordered_invocations_match"])
        self.assertFalse(compared["instruction_text_identical"])


if __name__ == "__main__":
    unittest.main()
