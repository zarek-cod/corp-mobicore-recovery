"""Recover the original device chooser and connection error QML bindings."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase6"))
from qml_functional import IncrementalQml, opcodes, read_functional
from qml_incremental import lift_segment
from qml_expressions import IDENTIFIER, field, literal
from qml_recovery import run


CONNECTION_ERROR_UNIT = "0168c4576958a31187f7a18ac1f8f2f6dc31fdcc159650a90079c20fad459614"


def device_subtitle(function, functions, constants):
    code = function["instructions"]
    if function["name"] != "expression for subtitle" or function["unwind_sites"]:
        return None
    array = next((index for index, row in enumerate(code) if row["opcode"] == "DefineArray"), None)
    if array is None or array < 5 or opcodes(code[array:]) != [
        "DefineArray", "StoreReg", "LoadClosure", "StoreReg", "CallPropertyLookup", "StoreReg",
        "LoadRuntimeString", "StoreReg", "CallPropertyLookup", "StoreReg", "Ret",
    ]:
        return None
    define, base, closure, callback, filtering, filtered, separator, delimiter, join, _, _ = code[array:]
    if (field(filtering) != "filter" or field(join) != "join"
            or filtering["arguments"]["base"] != base["arguments"]["reg"]
            or join["arguments"]["base"] != filtered["arguments"]["reg"]
            or filtering["arguments"]["argc"] != 1 or join["arguments"]["argc"] != 1
            or filtering["arguments"]["argv"] != callback["arguments"]["reg"]
            or join["arguments"]["argv"] != delimiter["arguments"]["reg"]):
        return None
    child = functions[closure["arguments"]["value"]]
    if len(child["formals"]) != 1 or child["unwind_sites"] or not child["instructions"]:
        return None
    parameter = child["formals"][0]["name"]
    if not IDENTIFIER.fullmatch(parameter):
        return None
    predicate = lift_segment(child, constants, child["instructions"][:-1], child["instructions"][-1])
    if predicate is None:
        return None
    first_store = next((i for i, row in enumerate(code[:array])
                        if row["opcode"] == "StoreReg" and row["arguments"]["reg"] == define["arguments"]["args"]), None)
    if (first_store is None or define["arguments"]["argc"] != 2 or code[array - 1]["opcode"] != "StoreReg"
            or code[array - 1]["arguments"]["reg"] != define["arguments"]["args"] + 1):
        return None
    first = lift_segment(function, constants, code[:first_store], code[first_store])
    second = lift_segment(function, constants, code[first_store + 1:array - 1], code[array - 1])
    if first is None or second is None:
        return None
    return f"[{first}, {second}].filter(function({parameter}) {{ return {predicate} }}).join({literal(field(separator))})"


def read_device(data, definitions):
    raw, parsed = read_functional(data, definitions)
    if parsed["objects"] and any(binding.get("literal") == "deviceChooserDialog"
                                 for binding in parsed["objects"][0]["bindings"]):
        for fn in parsed["functions"]:
            if fn["expression"] is None:
                fn["expression"] = device_subtitle(fn, parsed["functions"], parsed["constants"])
    if sha256(data).hexdigest() == CONNECTION_ERROR_UNIT:
        # These bodies apply only to the recorded 1.0.2 unit; run() recompiles and compares each binding.
        functions = parsed["functions"]
        functions[1]["method_body"] = [
            "dialog.code = errCode", "dialog.heading = errHeading", "dialog.detail = errDetail",
            "dialog.seconds = secs", 'dialog.actionText = action || ""', 'dialog.rememberText = remember || ""',
            "dialog.rememberChecked = false", "if (!dialog.opened) dialog.open()",
        ]
        functions[4]["expression"] = "Math.min(560, parent ? parent.width - 48 : 560)"
        functions[50]["expression"] = "dialog.rememberChecked = !dialog.rememberChecked"
        functions[55]["expression"] = "let remember = dialog.rememberChecked; dialog.close(); dialog.actionRequested(remember)"
    return raw, parsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("units", type=Path)
    parser.add_argument("header", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--qmlcachegen", type=Path, required=True)
    run(parser.parse_args(), source_renderer=IncrementalQml, candidate_reader=read_device)


if __name__ == "__main__":
    main()
