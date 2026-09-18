"""Compare a Module Version's declarations to DATA's effective consumer scopes."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def expected_dependencies(manifest: Path, module: str, lane: str) -> set[str]:
    scope = f'{module}:{lane}'
    with manifest.open(encoding='utf-8-sig', newline='') as stream:
        rows = csv.DictReader(stream)
        return {
            row['dependency_id'] for row in rows
            if row.get('role') != 'EVALUATION_ONLY'
            and scope in {value.strip() for value in row.get('consumer_scopes', '').split(';')}
        }


def audit_dependencies(manifest: Path, module: str, declared: dict[str, list[str]]) -> list[str]:
    issues: list[str] = []
    for lane, values in declared.items():
        expected = expected_dependencies(manifest, module, lane)
        actual = set(values)
        for dependency in sorted(expected - actual):
            issues.append(f'MISSING_EFFECTIVE:{module}:{lane}:{dependency}')
        for dependency in sorted(actual - expected):
            issues.append(f'EXTRA_OR_UNKNOWN:{module}:{lane}:{dependency}')
    return issues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest', default='DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv')
    parser.add_argument('--module', required=True)
    parser.add_argument('--declared-json', required=True)
    args = parser.parse_args()
    issues = audit_dependencies(Path(args.manifest), args.module, json.loads(args.declared_json))
    print('\n'.join(issues) or 'PASS')
    return 0 if not issues else 2


if __name__ == '__main__':
    sys.exit(main())
