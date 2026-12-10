"""Inventory .mobicore exports without reporting profile or device identifiers."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


def summarize_export(data):
    export = json.loads(data)
    if not isinstance(export, dict) or type(export.get("formatVersion")) is not int:
        raise ValueError("Missing export format version")
    profile = export.get("profile")
    if not isinstance(profile, dict):
        raise ValueError("Missing profile object")
    components = profile.get("components")
    if not isinstance(components, list) or any(not isinstance(component, dict) for component in components):
        raise ValueError("Invalid component collection")
    return {
        "bytes": len(data),
        "sha256": sha256(data).hexdigest(),
        "format_version": export["formatVersion"],
        "profile_schema_version": profile["schemaVersion"] if type(profile.get("schemaVersion")) is int else None,
        "components": len(components),
        "has_hotkey_object": isinstance(profile.get("hotkeys"), dict),
        "has_sensitivity_object": isinstance(profile.get("sensitivity"), dict),
        "has_creation_screen_object": isinstance(profile.get("createdOn"), dict),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    files = sorted(path for path in args.directory.rglob("*.mobicore") if path.is_file() and not path.is_symlink())
    profiles = []
    rejected = Counter()
    for path in files:
        if path.stat().st_size > 2 * 1024 * 1024:
            rejected["file_too_large"] += 1
            continue
        try:
            profiles.append(summarize_export(path.read_bytes()))
        except (ValueError, UnicodeError):
            rejected["invalid_export"] += 1
    print(json.dumps({"profiles": profiles, "rejected": rejected}, indent=2))


if __name__ == "__main__":
    main()
