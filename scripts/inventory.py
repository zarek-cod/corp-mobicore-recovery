"""Hash the extracted payload and correlate it with the prior installed copy."""

import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path


def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', type=Path)
    args = parser.parse_args()
    root = args.project / 'laboratory'
    extracted = root / 'extracted'
    installed = root / 'installed-reference'
    evidence = root / 'static-analysis'
    rows = []
    totals = Counter()
    categories = Counter()
    for path in sorted(extracted.rglob('*')):
        if not path.is_file():
            continue
        relative = path.relative_to(extracted)
        section = relative.parts[0]
        totals[section] += 1
        size = path.stat().st_size
        digest_extracted = digest(path)
        row = {'path': relative.as_posix(), 'bytes': size, 'sha256': digest_extracted,
               'installed_sha256': '', 'comparison': 'outside_app'}
        if section == 'app':
            reference = installed.joinpath(*relative.parts[1:])
            if reference.is_file():
                row['installed_sha256'] = digest(reference)
                row['comparison'] = 'same' if digest_extracted == row['installed_sha256'] else 'different'
            else:
                row['comparison'] = 'missing_from_installed'
        categories[row['comparison']] += 1
        rows.append(row)
    extras = sorted(path.relative_to(installed).as_posix() for path in installed.rglob('*')
                    if path.is_file() and not (extracted / 'app' / path.relative_to(installed)).is_file())
    with (evidence / 'payload-sha256.csv').open('w', encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = {'files': len(rows), 'bytes': sum(row['bytes'] for row in rows),
               'groups': dict(totals), 'comparison': dict(categories), 'installed_only': extras}
    (evidence / 'payload-summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
