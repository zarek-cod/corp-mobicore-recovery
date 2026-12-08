"""Inventory the Sidecar PE and its packaged Python files without running them."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path

import lief


ARCHIVE_SIGNATURES = {
    "zip-local-header": b"PK\x03\x04",
    "gzip": b"\x1f\x8b\x08",
    "xz": b"\xfd7zXZ\x00",
    "bzip2": b"BZh",
    "7zip": b"7z\xbc\xaf\x27\x1c",
    "zstd": b"\x28\xb5\x2f\xfd",
    "pyinstaller-cookie": b"MEI\x0c\x0b\x0a\x0b\x0e",
}


def resource_records(node, parts=()):
    for child in node.childs:
        key = child.name if child.has_name else str(child.id)
        resource_path = (*parts, key)
        if child.is_data:
            content = bytes(child.content)
            yield {
                "path": "/".join(resource_path),
                "file_offset": hex(child.offset),
                "bytes": len(content),
                "png": content.startswith(b"\x89PNG\r\n\x1a\n"),
                "sha256": hashlib.sha256(content).hexdigest(),
            }
        else:
            yield from resource_records(child, resource_path)


def inspect(image_path, python_root):
    data = image_path.read_bytes()
    image = lief.PE.parse(str(image_path))
    if image is None:
        raise ValueError("Could not parse the PE image")

    packages = python_root / "sp"
    python_path = python_root / "python315._pth"
    python_counts = {
        area: dict(sorted(Counter(path.suffix.lower() or "(none)" for path in (python_root / area).rglob("*")
                                  if path.is_file()).items()))
        for area in ("Lib", "DLLs", "sp")
    }
    return {
        "file": image_path.name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
        "entry_rva": hex(image.optional_header.addressof_entrypoint),
        "subsystem": str(image.optional_header.subsystem),
        "overlay_bytes": len(image.overlay),
        "resources": list(resource_records(image.resources)) if image.has_resources else [],
        "delayed_imports": {
            lib.name: [entry.name for entry in lib.entries if entry.name] for lib in image.delay_imports
        },
        "archive_signature_first_offsets": {
            name: None if (offset := data.find(signature)) < 0 else hex(offset)
            for name, signature in ARCHIVE_SIGNATURES.items()
        },
        "python_path_file": python_path.read_text(encoding="utf-8").splitlines(),
        "python_files_by_area_and_extension": python_counts,
        "distributions": sorted(folder.name for folder in packages.glob("*.dist-info") if folder.is_dir()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("python_root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = inspect(args.image, args.python_root)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"{result['file']}: {len(result['resources'])} PE resources; "
          f"{len(result['distributions'])} Python distributions")


if __name__ == "__main__":
    main()
