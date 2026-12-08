"""Export known Corp. MobiCore desktop preferences to a local JSON file.

The registry is opened read-only. The export is limited to observed,
non-identifying preference fields and requires a new output path.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import winreg


ROOT = r"Software\MobiCore\Desktop"
NUMBER_FIELDS = {
    "audio": ("volume", "keepOnPhone"),
    "display": ("showHud", "showDock", "labelOpacity", "labelSize", "cursorSizeDp"),
    "picture": ("sharpness", "vividness", "clarity"),
    "video": ("resolution", "fps", "bitrateMbps", "smoothness", "motionSmoothness", "pacedVsync", "autoBitrate"),
}
TEXT_FIELDS = {
    "": {"language": r"[A-Za-z]{2,3}(?:[-_][A-Za-z0-9]{2,8}){0,2}"},
    "display": {"presentMode": r"[A-Za-z0-9._-]{1,24}"},
    "video": {"codec": r"[A-Za-z0-9._-]{1,24}"},
}


def read_preferences() -> tuple[dict, list[str]]:
    exported = {}
    unsupported = []
    for group in sorted(NUMBER_FIELDS.keys() | TEXT_FIELDS.keys()):
        path = f"{ROOT}\\{group}" if group else ROOT
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path, access=winreg.KEY_READ)
        except FileNotFoundError:
            continue
        numbers = NUMBER_FIELDS.get(group, ())
        patterns = TEXT_FIELDS.get(group, {})
        with key:
            for field in sorted(set(numbers) | patterns.keys()):
                try:
                    value, value_type = winreg.QueryValueEx(key, field)
                except FileNotFoundError:
                    continue
                valid_number = field in numbers and value_type == winreg.REG_DWORD
                valid_text = field in patterns and value_type == winreg.REG_SZ and re.fullmatch(patterns[field], value)
                identifier = f"{group}/{field}" if group else field
                if valid_number or valid_text:
                    exported[identifier] = value
                else:
                    unsupported.append(identifier)
    return exported, unsupported


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    preferences, unsupported = read_preferences()
    result = {"schema": 1, "preferences": preferences, "unsupported_fields": unsupported}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"preferences": len(preferences), "unsupported_fields": len(unsupported)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
