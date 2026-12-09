"""Read changed MobiCore source and build artifacts from visible VSS snapshots."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import zipfile


TARGET_NAME = re.compile(r"mobi[. _-]*core|(?:^|[_. -])mcore(?:[_. -]|$)", re.IGNORECASE)
PRIVATE_NAME = re.compile(r"ayuda del profesor|credentials?|password|secrets?|(?:^|[_.-])private(?:[_.-]|$)", re.IGNORECASE)
SNAPSHOT_NAME = re.compile(r"HarddiskVolumeShadowCopy[0-9]+", re.IGNORECASE)
SOURCE_SUFFIXES = frozenset(
    ".c .cpp .cc .h .hpp .cs .java .kt .qml .js .ts .py .pyx .iss .qrc .pro .pri .cmake "
    ".sln .vcxproj .csproj .gradle .props .targets .json .jsonl .map .xml .ini .toml .log".split()
)
BUILD_NAMES = frozenset(("cmakelists.txt", "build.ninja", "qmldir", "requirements.txt"))
SYMBOL_SUFFIXES = frozenset(".pdb .obj .lib .a .ipdb .iobj .ilk .pyc .pyd".split())
ARCHIVE_SUFFIXES = frozenset((".zip", ".jar", ".apk", ".7z", ".rar"))
SKIP_FOLDERS = frozenset((".git", ".svn", ".hg", "node_modules", ".venv", "venv", "__pycache__", ".cache"))
REPARSE_OR_OFFLINE = stat.FILE_ATTRIBUTE_REPARSE_POINT | stat.FILE_ATTRIBUTE_OFFLINE
BYTE_LIMIT = 6 * 1024 * 1024
ANCHORS = (
    "Corp. MobiCore",
    "CorpMobiCore-Setup",
    "MobiCoreDesktop",
    "MobiCoreIosBridge",
    "MobiCoreIosSidecar",
    "MobiCoreUsbDriver",
    "MobiCoreBenchmark",
    "MobiCoreCursor",
    "mobicore-cursor",
    "licenseActivationFinished",
)
ANCHOR_PATTERNS = {
    anchor: tuple(anchor.lower().encode(codec) for codec in ("utf-8", "utf-16-le")) for anchor in ANCHORS
}


def archive_names(path: Path, byte_count: int) -> list[str]:
    with path.open("rb") as stream:
        stream.seek(max(0, byte_count - 65557))
        tail = stream.read()
    marker = tail.rfind(b"PK\x05\x06")
    if marker < 0 or marker + 22 > len(tail):
        raise zipfile.BadZipFile("Missing ZIP central directory")
    central_size = struct.unpack_from("<I", tail, marker + 12)[0]
    if central_size > 16 * 1024 * 1024:
        raise ValueError("ZIP central directory exceeds the byte limit")
    with zipfile.ZipFile(path) as archive:
        return [member.filename for member in archive.infolist()
                if TARGET_NAME.search(member.filename) and not PRIVATE_NAME.search(member.filename)]


def compare_active(historical: os.stat_result, current: Path) -> str:
    try:
        active = current.lstat()
    except FileNotFoundError:
        return "missing"
    except OSError:
        return "unreadable"
    if active.st_mtime_ns == historical.st_mtime_ns and active.st_size == historical.st_size:
        return "same_size_and_mtime"
    return "changed"


def inspect_file(path: Path, current: Path, name_in_scope: bool, suffix: str, counts: Counter) -> dict | None:
    info = path.lstat()
    if getattr(info, "st_file_attributes", 0) & REPARSE_OR_OFFLINE:
        counts["skipped_reparse_offline"] += 1
        return None
    comparison = compare_active(info, current)
    counts[comparison] += 1
    if comparison == "same_size_and_mtime" and not name_in_scope:
        return None
    anchors = []
    entries = []
    digest = None
    if name_in_scope:
        counts["project_names"] += 1
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if comparison != "same_size_and_mtime":
        if suffix in SOURCE_SUFFIXES | SYMBOL_SUFFIXES or path.name.casefold() in BUILD_NAMES:
            if info.st_size <= BYTE_LIMIT:
                with path.open("rb") as stream:
                    data = stream.read(BYTE_LIMIT + 1).lower()
                anchors = [label for label, patterns in ANCHOR_PATTERNS.items() if any(pattern in data for pattern in patterns)]
                counts["difference_content_checked"] += 1
                if anchors and digest is None:
                    with path.open("rb") as stream:
                        digest = hashlib.file_digest(stream, "sha256").hexdigest()
            else:
                counts["difference_content_over_limit"] += 1
        elif suffix in {".zip", ".jar", ".apk"}:
            try:
                entries = archive_names(path, info.st_size)
                counts["difference_archive_tables_read"] += 1
            except (OSError, ValueError, zipfile.BadZipFile):
                counts["difference_archive_unreadable_or_over_limit"] += 1
        elif suffix in {".7z", ".rar"}:
            counts["difference_rar_7z_seen"] += 1
    if not (name_in_scope or anchors or entries):
        return None
    return {"comparison": comparison, "size": info.st_size, "modified_ns": info.st_mtime_ns,
            "name_match": name_in_scope, "content_anchors": anchors, "archive_paths": entries, "sha256": digest}


def scan(shadow: Path, active: Path, relative: Path, exclusions: tuple[Path, ...]) -> dict:
    counts = Counter()
    matches = []
    root = shadow / relative
    if not root.is_dir():
        return {"root": str(relative), "status": "missing_or_inaccessible", "counts": {}, "matches": []}

    def walk_error(error: OSError) -> None:
        counts[f"walk_error_{type(error).__name__}"] += 1

    for folder_name, directories, files in os.walk(root, onerror=walk_error, followlinks=False):
        folder = Path(folder_name)
        retained = []
        for name in directories:
            path = folder / name
            part = path.relative_to(shadow)
            if name.casefold() in SKIP_FOLDERS or PRIVATE_NAME.search(name) or part in exclusions:
                continue
            try:
                if not getattr(path.lstat(), "st_file_attributes", 0) & REPARSE_OR_OFFLINE:
                    retained.append(name)
            except OSError:
                counts["directory_stat_errors"] += 1
        directories[:] = retained
        for name in files:
            counts["file_entries"] += 1
            if PRIVATE_NAME.search(name) or name.startswith(".env"):
                continue
            path = folder / name
            suffix = path.suffix.casefold()
            relevant_name = bool(TARGET_NAME.search(name))
            relevant_type = suffix in SOURCE_SUFFIXES | SYMBOL_SUFFIXES | ARCHIVE_SUFFIXES or name.casefold() in BUILD_NAMES
            if not (relevant_name or relevant_type):
                continue
            part = path.relative_to(shadow)
            try:
                record = inspect_file(path, active / part, relevant_name, suffix, counts)
                if record:
                    matches.append({"path": str(part), **record})
            except OSError:
                counts["file_read_errors"] += 1
    return {"root": str(relative), "status": "readable", "counts": dict(counts), "matches": matches}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--root", type=Path, action="append", required=True)
    parser.add_argument("--exclude", type=Path, action="append", default=[])
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    for path in (*args.root, *args.exclude):
        if path.anchor or ".." in path.parts or PRIVATE_NAME.search(str(path)):
            parser.error("roots and exclusions must be ordinary relative paths within the current profile")
    inventory = json.loads(args.inventory.read_text(encoding="utf-8"))
    names = sorted({name for directory in inventory["directories"] for name in directory.get("shadow_copy_names", [])
                    if SNAPSHOT_NAME.fullmatch(name)})
    active = Path(os.environ["USERPROFILE"])
    profile_path = Path(*active.parts[1:])
    snapshots = []
    for name in names:
        shadow = Path(r"\\?\GLOBALROOT\Device") / name / profile_path
        scans = [scan(shadow, active, root, tuple(args.exclude)) for root in args.root]
        snapshots.append({"name": name, "roots": scans})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump({"snapshots": snapshots}, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"snapshots": len(snapshots),
                      "roots_readable": sum(r["status"] == "readable" for a in snapshots for r in a["roots"]),
                      "matches": sum(len(r["matches"]) for a in snapshots for r in a["roots"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
