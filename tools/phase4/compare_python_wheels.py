"""Compare extracted site-packages files with explicitly supplied release wheels."""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile


def compare(site_packages, wheel):
    counts = {}
    discrepancies = {}
    with ZipFile(wheel) as archive:
        for item in archive.infolist():
            if item.is_dir():
                continue
            path = PurePosixPath(item.filename)
            if path.is_absolute() or ".." in path.parts or "\\" in item.filename or ":" in item.filename:
                raise ValueError(f"Invalid archive path in {wheel.name}")
            category = path.parts[0]
            tally = counts.setdefault(category, Counter())
            if category.endswith(".data"):
                if len(path.parts) < 3 or path.parts[1] not in ("platlib", "purelib"):
                    tally["outside_site_packages"] += 1
                    continue
                path = PurePosixPath(*path.parts[2:])
            installed = site_packages.joinpath(*path.parts)
            if not installed.is_file():
                status = "missing"
            elif (
                item.file_size == installed.stat().st_size
                and hashlib.sha256(installed.read_bytes()).digest() == hashlib.sha256(archive.read(item)).digest()
            ):
                status = "identical"
            else:
                status = "different"
            tally[status] += 1
            if status != "identical":
                discrepancies.setdefault(status, []).append(item.filename)

    return {
        "file": wheel.name,
        "sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
        "counts_by_archive_root": counts,
        "discrepancies": discrepancies,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site_packages", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("wheels", type=Path, nargs="+")
    args = parser.parse_args()
    if not args.site_packages.is_dir():
        raise SystemExit("Site-packages directory does not exist")
    results = [compare(args.site_packages, wheel) for wheel in args.wheels]
    args.output.write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    for result in results:
        totals = sum(result["counts_by_archive_root"].values(), Counter())
        print(f"{result['file']}: {dict(totals)}")


if __name__ == "__main__":
    main()
