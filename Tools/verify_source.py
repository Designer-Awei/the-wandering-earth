"""Verify the published B5F01 files without starting Unreal or fetching content."""
import csv
import hashlib
import sys
from pathlib import Path, PurePosixPath


ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / 'SourceFiles.csv'


def verify(row):
    name = row['path']
    rel = PurePosixPath(name)
    if rel.is_absolute() or '..' in rel.parts or '\\' in name or ':' in name:
        return 'unsafe index entry'
    path = ROOT.joinpath(*rel.parts)
    if ROOT not in path.resolve().parents or not path.is_file():
        return 'missing'
    if path.stat().st_size != int(row['bytes']):
        with path.open('rb') as stream:
            if stream.read(80).startswith(b'version https://git-lfs.github.com/spec/v1'):
                return 'LFS pointer only (run git lfs pull)'
        return 'size mismatch'
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    if digest.hexdigest() != row['sha256']:
        return 'SHA-256 mismatch'
    return None


def main():
    checked = 0
    failures = 0
    names = set()
    with INDEX.open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            checked += 1
            try:
                problem = 'duplicate path' if row['path'] in names else verify(row)
            except (OSError, ValueError) as error:
                problem = str(error)
            names.add(row['path'])
            if problem:
                failures += 1
                if failures <= 25:
                    print(row['path'], problem, sep='  ')
    print(f'{checked} checked, {failures} errors')
    return 0 if checked and failures == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
