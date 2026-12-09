"""Report shadow-copy device names visible to the current Windows process."""

from __future__ import annotations

import argparse
import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import re


class UnicodeString(ctypes.Structure):
    _fields_ = [
        ("length", wintypes.USHORT),
        ("maximum_length", wintypes.USHORT),
        ("buffer", ctypes.c_void_p),
    ]


class ObjectAttributes(ctypes.Structure):
    _fields_ = [
        ("length", wintypes.ULONG),
        ("root_directory", wintypes.HANDLE),
        ("name", ctypes.POINTER(UnicodeString)),
        ("attributes", wintypes.ULONG),
        ("security_descriptor", ctypes.c_void_p),
        ("security_quality_of_service", ctypes.c_void_p),
    ]


class DirectoryEntry(ctypes.Structure):
    _fields_ = [("name", UnicodeString), ("type_name", UnicodeString)]


DIRECTORY_QUERY = 1
OBJ_CASE_INSENSITIVE = 0x40
STATUS_NO_MORE_ENTRIES = 0x8000001A
SHADOW_NAME = re.compile(r"HarddiskVolumeShadowCopy[0-9]+", re.IGNORECASE)


def open_directory(ntdll: ctypes.WinDLL, path: str, handle: wintypes.HANDLE) -> int:
    ntdll.NtOpenDirectoryObject.argtypes = [
        ctypes.POINTER(wintypes.HANDLE), wintypes.ULONG, ctypes.POINTER(ObjectAttributes),
    ]
    ntdll.NtOpenDirectoryObject.restype = wintypes.LONG
    storage = ctypes.create_unicode_buffer(path)
    name = UnicodeString(len(path) * 2, ctypes.sizeof(storage), ctypes.addressof(storage))
    attributes = ObjectAttributes(
        ctypes.sizeof(ObjectAttributes), None, ctypes.pointer(name), OBJ_CASE_INSENSITIVE, None, None,
    )
    return ntdll.NtOpenDirectoryObject(ctypes.byref(handle), DIRECTORY_QUERY, ctypes.byref(attributes))


def query_directory(path: str) -> dict:
    ntdll = ctypes.WinDLL("ntdll")
    ntdll.NtQueryDirectoryObject.argtypes = [
        wintypes.HANDLE, ctypes.c_void_p, wintypes.ULONG, ctypes.c_ubyte, ctypes.c_ubyte,
        ctypes.POINTER(wintypes.ULONG), ctypes.POINTER(wintypes.ULONG),
    ]
    ntdll.NtQueryDirectoryObject.restype = wintypes.LONG
    ntdll.NtClose.argtypes = [wintypes.HANDLE]
    ntdll.NtClose.restype = wintypes.LONG
    handle = wintypes.HANDLE()
    status = open_directory(ntdll, path, handle)
    if status < 0:
        return {"namespace": path, "status": f"0x{status & 0xffffffff:08x}"}
    buffer = ctypes.create_string_buffer(65536)
    context = wintypes.ULONG()
    returned = wintypes.ULONG()
    visible = []
    entry_count = 0
    try:
        while True:
            status = ntdll.NtQueryDirectoryObject(
                handle, buffer, ctypes.sizeof(buffer), 1, 0, ctypes.byref(context), ctypes.byref(returned),
            )
            if status < 0:
                break
            entry_count += 1
            entry = DirectoryEntry.from_buffer(buffer)
            if entry.name.buffer and entry.name.length:
                name = ctypes.wstring_at(entry.name.buffer, entry.name.length // 2)
                if SHADOW_NAME.fullmatch(name):
                    visible.append(name)
    finally:
        ntdll.NtClose(handle)
    finished = status & 0xffffffff == STATUS_NO_MORE_ENTRIES
    return {"namespace": path, "status": "complete" if finished else f"0x{status & 0xffffffff:08x}",
            "entry_count": entry_count, "shadow_copy_names": sorted(visible)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    directories = [query_directory(path) for path in (r"\Device", r"\GLOBAL??")]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump({"directories": directories}, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"queries": len(directories), "completed": sum(d["status"] == "complete" for d in directories),
                      "visible_shadow_copies": len({name for directory in directories
                                                    for name in directory.get("shadow_copy_names", [])})}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
