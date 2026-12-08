"""Read-only inventory for Corp. MobiCore 1.0.2 source recovery.

Store the output outside Git. Records contain paths and matched anchor names;
the program never writes source bytes or matched text to the report.
"""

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
import subprocess
import zipfile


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
    "/api/v1/licenses/redeem",
    "copyHwidToClipboard",
    "licenseActivationFinished",
    "deviceHwidShort",
)
NAME_MATCH = re.compile(r"mobi[. _-]*core|(?:^|[_. -])mcore(?:[_. -]|$)", re.I)
TEXT_SUFFIXES = frozenset(
    ".cpp .c .h .hpp .qml .js .ts .cs .py .sln .vcxproj .csproj .qrc .pro .pri .iss .json .jsonl "
    ".cmake .zipinfo .md .txt .yml .yaml .xml .toml .ini .cfg .reg .target .targets .props .log .map".split()
)
BUILD_NAMES = frozenset((
    "cmakelists.txt", "cmakecache.txt", "compile_commands.json", "build.ninja", "cmakepresets.json",
    "project.assets.json", "packages.lock.json", "requirements.txt", "pyproject.toml", "qmldir",
))
ARTIFACT_SUFFIXES = frozenset(".pdb .obj .lib .a .dll .exe .pyc .pyd .jar .apk .ipa .exp .ilk .ipdb .iobj".split())
SKIP_NAMES = frozenset((".git", "node_modules", "__pycache__", ".venv", "venv", ".hg", ".svn", "intermediates"))


def matching_anchors(data: bytes) -> list[str]:
    lowered = data.lower()
    return [anchor for anchor in ANCHORS if any(anchor.lower().encode(codec) in lowered
                                               for codec in ("utf-8", "utf-16-le"))]


def read_recycle_index(data: bytes) -> tuple[str, int] | None:
    """Decode $I v1/v2 paths and sizes without reading the associated payload."""
    if len(data) < 24:
        return None
    version, size, _ = struct.unpack_from("<QQQ", data)
    if version == 1:
        encoded = data[24:]
    elif version == 2 and len(data) >= 28:
        count = struct.unpack_from("<I", data, 24)[0]
        if not 0 < count <= 32768 or 28 + count * 2 > len(data):
            return None
        encoded = data[28:28 + count * 2]
    else:
        return None
    if len(encoded) % 2:
        return None
    try:
        return encoded.decode("utf-16-le").rstrip("\x00"), size
    except UnicodeDecodeError:
        return None


def in_excluded(path: Path, excluded: tuple[Path, ...]) -> bool:
    # Walk paths originate under resolved roots and symlinks and junctions are pruned.
    return any(path == root or path.is_relative_to(root) for root in excluded)


def metadata(path: Path, info: os.stat_result, kind: str, **fields: object) -> dict:
    return {"kind": kind, "path": str(path), "size": info.st_size,
            "modified_ns": info.st_mtime_ns, **fields}


def zip_names(path: Path, budget: int) -> list[str]:
    """Examine entry names without extraction, rejecting oversized central directories."""
    with path.open("rb") as stream:
        stream.seek(max(path.stat().st_size - 65557, 0))
        tail = stream.read()
    end = tail.rfind(b"PK\x05\x06")
    if end < 0 or len(tail) - end < 22:
        raise zipfile.BadZipFile("No complete end-of-central-directory record")
    size = struct.unpack_from("<I", tail, end + 12)[0]
    if size > budget:
        raise ValueError("central-directory-budget")
    with zipfile.ZipFile(path) as package:
        return [member.filename for member in package.infolist() if NAME_MATCH.search(member.filename)]


def scan(root: Path, excluded: tuple[Path, ...], max_text_bytes: int) -> dict:
    counts: Counter = Counter()
    hits: list[dict] = []
    repos: set[str] = set()
    archives: list[dict] = []

    def on_walk_error(error: OSError) -> None:
        counts[f"walk_error_{type(error).__name__}"] += 1

    for folder_name, directories, files in os.walk(root, onerror=on_walk_error, followlinks=False):
        folder = Path(folder_name)
        counts["directories"] += 1
        if ".git" in directories or ".git" in files:
            repos.add(str(folder))
        retained = []
        for name in directories:
            path = folder / name
            if name.casefold() in SKIP_NAMES or in_excluded(path, excluded):
                counts["excluded_directories"] += 1
                continue
            try:
                if getattr(path.lstat(), "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                    counts["directory_reparse_points"] += 1
                    continue
            except OSError:
                counts["directory_stat_error"] += 1
                continue
            retained.append(name)
        directories[:] = retained

        for name in files:
            path = folder / name
            counts["files_enumerated"] += 1
            suffix = path.suffix.casefold()
            candidate_name = bool(NAME_MATCH.search(name) or (NAME_MATCH.search(folder.name) and name.casefold() in BUILD_NAMES))
            check_text = suffix in TEXT_SUFFIXES or name.casefold() in BUILD_NAMES
            if not (candidate_name or check_text or suffix in ARTIFACT_SUFFIXES | {".zip", ".7z", ".rar"} or name.startswith("$I")):
                continue
            try:
                info = path.lstat()
                attributes = getattr(info, "st_file_attributes", 0)
                if attributes & (stat.FILE_ATTRIBUTE_REPARSE_POINT | stat.FILE_ATTRIBUTE_OFFLINE):
                    counts["file_reparse_or_offline"] += 1
                    continue
                if candidate_name:
                    hits.append(metadata(path, info, "name"))
                if suffix in ARTIFACT_SUFFIXES:
                    counts[f"artifacts:{suffix}"] += 1
                if suffix == ".zip":
                    try:
                        entries = zip_names(path, 16 * 1024 * 1024)
                        counts["zip_tables_read"] += 1
                        if entries:
                            hits.append(metadata(path, info, "archive_entries", entries=entries))
                    except (OSError, ValueError, zipfile.BadZipFile) as error:
                        counts[f"zip_unread:{type(error).__name__}"] += 1
                elif suffix in {".7z", ".rar"}:
                    archives.append(metadata(path, info, "archive_to_inspect", target_named=candidate_name))
                    counts[f"archives_seen:{suffix}"] += 1
                if check_text:
                    if info.st_size > max_text_bytes:
                        counts["text_over_budget"] += 1
                    else:
                        data = path.read_bytes()
                        counts["text_inspected"] += 1
                        anchors = matching_anchors(data)
                        if anchors:
                            hits.append(metadata(path, info, "content", anchors=anchors,
                                                 sha256=hashlib.sha256(data).hexdigest()))
                if name.startswith("$I") and 24 <= info.st_size <= 65564:
                    record = read_recycle_index(path.read_bytes())
                    counts["recycle_indices_read"] += 1
                    if record and NAME_MATCH.search(record[0]):
                        hits.append(metadata(path, info, "recycle_entry", original_path=record[0], original_size=record[1]))
            except OSError as error:
                counts[f"file_error:{type(error).__name__}"] += 1
    return {"root": str(root), "counts": dict(counts), "matches": hits,
            "git_roots": sorted(repos), "compressed_archive_metadata": archives}


def git_scan(repo: Path) -> dict:
    def command(*args: str, timeout: int = 90) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=False, timeout=timeout)

    checks = {
        "refs": command("for-each-ref", "--format=%(refname)"),
        "commits_and_reflog": command("rev-list", "--all", "--reflog"),
        "stash": command("stash", "list", "--format=%H"),
        "worktrees": command("worktree", "list", "--porcelain"),
        "fsck": command("fsck", "--full", "--no-reflogs", "--unreachable", "--no-progress"),
        "paths": command("log", "--all", "--reflog", "--name-only", "--format="),
    }
    counters = {name: len(set(result.stdout.splitlines())) for name, result in checks.items()}
    counters["worktrees"] = sum(line.startswith(b"worktree ") for line in checks["worktrees"].stdout.splitlines())
    candidates = sorted({line for line in checks["paths"].stdout.decode("utf-8", "replace").splitlines()
                         if NAME_MATCH.search(line)})
    unreachable_blobs = [line.split()[-1] for line in checks["fsck"].stdout.splitlines()
                         if line.startswith(b"unreachable blob ")]
    matches = []
    scanned_blobs = 0
    if unreachable_blobs:
        batch = subprocess.run(["git", "-C", str(repo), "cat-file", "--batch-check"],
                               input=b"\n".join(unreachable_blobs) + b"\n", capture_output=True, check=False, timeout=90)
        for line in batch.stdout.splitlines():
            fields = line.split()
            if len(fields) != 3 or fields[1] != b"blob" or not fields[2].isdigit() or int(fields[2]) > 2 * 1024 * 1024:
                continue
            oid = fields[0].decode("ascii")
            blob = command("cat-file", "blob", oid, timeout=20)
            if blob.returncode != 0:
                continue
            scanned_blobs += 1
            anchors = matching_anchors(blob.stdout)
            if anchors:
                matches.append({"oid": oid, "anchors": anchors, "size": len(blob.stdout)})
    return {"root": str(repo), "counts": counters, "exit_codes": {name: result.returncode for name, result in checks.items()},
            "candidate_history_paths": candidates, "unreachable_blobs": len(unreachable_blobs),
            "unreachable_blobs_read": scanned_blobs, "unreachable_hits": matches}


def other_archive_entries(item: dict) -> dict:
    """Read archive member names without extraction or content inspection."""
    path = Path(item["path"])
    try:
        result = subprocess.run(
            ["tar", "-tf", str(path)], capture_output=True, check=False, timeout=25,
            stdin=subprocess.DEVNULL,
        )
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"path": str(path), "status": type(error).__name__}
    names = result.stdout.decode("utf-8", "replace").splitlines()
    return {
        "path": str(path),
        "status": "complete" if result.returncode == 0 else "partial" if names else "unread",
        "entries_count": len(names),
        "matches": [name for name in names if NAME_MATCH.search(name)],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, action="append", default=[])
    parser.add_argument("--exclude", type=Path, action="append", default=[])
    parser.add_argument("--git-root", type=Path, action="append", default=[])
    parser.add_argument("--git-discovered", action="store_true")
    parser.add_argument("--archives-from", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--max-text-bytes", type=int, default=6 * 1024 * 1024)
    args = parser.parse_args()
    if not (args.root or args.git_root or args.archives_from) or not 1 <= args.max_text_bytes <= 32 * 1024 * 1024:
        parser.error("provide a scan input and a text budget between 1 byte and 32 MiB")
    excluded = tuple(path.resolve() for path in args.exclude)
    reports = []
    missing = []
    for path in args.root:
        if path.is_dir():
            reports.append(scan(path.resolve(), excluded, args.max_text_bytes))
        else:
            missing.append(str(path))
    git_roots = {path.resolve() for path in args.git_root}
    if args.git_discovered:
        git_roots.update(Path(path) for report in reports for path in report["git_roots"])
    git_results = []
    for path in sorted(git_roots):
        try:
            git_results.append(git_scan(path))
        except (OSError, subprocess.TimeoutExpired) as error:
            git_results.append({"root": str(path), "error_type": type(error).__name__})
    archive_results = []
    if args.archives_from:
        archive_inventory = json.loads(args.archives_from.read_text(encoding="utf-8"))
        archive_results = [other_archive_entries(item) for report in archive_inventory["roots"]
                           for item in report["compressed_archive_metadata"]]
    result = {"text_budget_bytes": args.max_text_bytes, "excluded_roots": list(map(str, excluded)),
              "missing_roots": missing, "roots": reports, "git_results": git_results,
              "archive_results": archive_results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"roots": len(reports), "missing_roots": len(missing), "git_roots": len(git_results),
                      "records": sum(len(report["matches"]) for report in reports),
                      "archive_status_counts": dict(Counter(item["status"] for item in archive_results)),
                      "archives_with_matches": sum(bool(item.get("matches")) for item in archive_results)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
