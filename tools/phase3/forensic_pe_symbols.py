"""Inventory the PE/COFF symbol metadata in a read-only MobiCore extraction.

Requires pefile. The report records RSDS PDB basenames and identifying GUID/age
pairs without including original build paths.
"""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path, PureWindowsPath
import struct
import uuid

import pefile


def rsds(pe: pefile.PE, entry: object) -> dict:
    start = entry.PointerToRawData
    size = entry.SizeOfData
    if entry.Type != 2 or size < 24 or size > 32768 or start + size > len(pe.__data__):
        return {}
    record = pe.__data__[start:start + size]
    if not record.startswith(b"RSDS"):
        return {}
    path = record[24:].split(b"\x00", 1)[0].decode("utf-8", "replace")
    return {
        "format": "RSDS",
        "guid": str(uuid.UUID(bytes_le=record[4:20])),
        "age": struct.unpack_from("<I", record, 20)[0],
        "pdb": PureWindowsPath(path).name,
    }


def inspect(payload: Path) -> dict:
    debug_types: Counter = Counter()
    records: list[dict] = []
    errors: list[str] = []
    pdb_names: set[str] = set()
    paths = sorted(path for path in payload.rglob("*") if path.suffix.casefold() in {".exe", ".dll", ".pyd"} and path.is_file())
    for path in paths:
        relative = path.relative_to(payload).as_posix()
        try:
            with pefile.PE(str(path), fast_load=True) as pe:
                pe.parse_data_directories([pefile.DIRECTORY_ENTRY["IMAGE_DIRECTORY_ENTRY_DEBUG"]])
                debug = []
                for entry in getattr(pe, "DIRECTORY_ENTRY_DEBUG", []):
                    kind = entry.struct.Type
                    info = rsds(pe, entry.struct)
                    if info.get("pdb"):
                        pdb_names.add(info["pdb"].casefold())
                    debug_types[kind] += 1
                    debug.append({"type": kind, "size": entry.struct.SizeOfData, **info})
                records.append({
                    "file": relative,
                    "coff_symbols": pe.FILE_HEADER.NumberOfSymbols,
                    "debug": debug,
                })
        except (OSError, pefile.PEFormatError):
            errors.append(relative)
    return {"pe_count": len(paths), "errors": errors, "debug_types": dict(debug_types),
            "pdb_basename_count": len(pdb_names), "files": records}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not args.payload.is_dir():
        parser.error("payload must be a directory")
    result = inspect(args.payload)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"pe_count": result["pe_count"], "errors": len(result["errors"]),
                      "debug_types": result["debug_types"], "pdb_basename_count": result["pdb_basename_count"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
