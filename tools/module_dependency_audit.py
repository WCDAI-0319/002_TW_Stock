"""Compare a Module Version's declarations to DATA's effective consumer scopes."""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def _scopes(row: dict[str, str]) -> set[str]:
    return {value.strip() for value in row.get('consumer_scopes', '').split(';') if value.strip()}


def expected_dependencies(rows: list[dict[str, str]], module: str, lane: str) -> set[str]:
    lane_scope = f'{module}:{lane}'
    return {
        row['dependency_id']
        for row in rows
        if row.get('role') != 'EVALUATION_ONLY'
        and ({module, lane_scope} & _scopes(row))
    }


def audit_dependencies(
    manifest: Path,
    module: str,
    declared: dict[str, list[str]],
    known_lanes: dict[str, set[str]] | None = None,
) -> list[str]:
    issues: list[str] = []
    with manifest.open(encoding='utf-8-sig', newline='') as stream:
        rows = list(csv.DictReader(stream))
    if known_lanes is not None:
        if module not in known_lanes:
            return [f'UNKNOWN_MODULE_SCOPE:{module}']
        allowed_lanes = known_lanes[module]
        for lane in sorted(set(declared) - allowed_lanes):
            issues.append(f'UNKNOWN_LANE_SCOPE:{module}:{lane}')
        for row in rows:
            for scope in _scopes(row):
                if scope.startswith(f'{module}:'):
                    scope_lane = scope[len(module) + 1:]
                    if scope_lane not in allowed_lanes:
                        issues.append(f'UNKNOWN_MANIFEST_SCOPE:{module}:{scope_lane}:{row["dependency_id"]}')
    lanes_to_audit = set(declared)
    if known_lanes is not None and module in known_lanes:
        lanes_to_audit |= known_lanes[module]
    for lane in sorted(lanes_to_audit):
        if known_lanes is not None and lane not in known_lanes.get(module, set()):
            continue
        values = declared.get(lane, [])
        expected = expected_dependencies(rows, module, lane)
        actual = set(values)
        for dependency in sorted(expected - actual):
            issues.append(f'MISSING_EFFECTIVE:{module}:{lane}:{dependency}')
        for dependency in sorted(actual - expected):
            issues.append(f'EXTRA_OR_UNKNOWN:{module}:{lane}:{dependency}')
    return issues


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--repo', type=Path)
    parser.add_argument('--manifest', default='DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv')
    parser.add_argument('--module')
    parser.add_argument('--declared-json')
    parser.add_argument('--known-lanes-json')
    args = parser.parse_args()
    if args.repo:
        if any((args.module, args.declared_json, args.known_lanes_json)):
            parser.error('--repo cannot be combined with explicit Module declarations')
        try:
            from model_version_audit import TOPOLOGY, VERSION_ROW, _dependency_corrections
            root = args.repo.resolve()
            topology = TOPOLOGY.search((root / 'MODEL/ARCHITECTURE.md').read_text(encoding='utf-8'))
            if topology is None:
                raise ValueError('MISSING_ARCHITECTURE_TOPOLOGY')
            known = {k: set(v) for k, v in json.loads(topology.group(1)).items()}
            versions = VERSION_ROW.findall((root / 'MODEL/LATEST_MODEL.md').read_text(encoding='utf-8'))
            corrections, issues = _dependency_corrections(root)
            seen = set()
            for module, relative in versions:
                if module in seen:
                    issues.append('DUPLICATE_LATEST_MODULE:' + module)
                seen.add(module)
                snapshot = json.loads((root / relative).read_text(encoding='utf-8'))
                declared = {lane: corrections.get((module, lane), values)
                            for lane, values in snapshot['reference_dependencies'].items()}
                issues.extend(audit_dependencies(root / args.manifest, module, declared, known))
            issues.extend('MISSING_LATEST_MODULE:' + module for module in sorted(set(known) - seen))
        except (OSError, ValueError, KeyError, TypeError) as error:
            issues = ['DEPENDENCY_AUTHORITY_UNAVAILABLE:' + str(error)]
        print('\n'.join(issues) or 'PASS')
        return 0 if not issues else 2
    if not all((args.module, args.declared_json, args.known_lanes_json)):
        parser.error('provide --repo or --module, --declared-json and --known-lanes-json')
    known_lanes = {
        key: set(value)
        for key, value in json.loads(args.known_lanes_json).items()
    }
    issues = audit_dependencies(
        Path(args.manifest), args.module, json.loads(args.declared_json), known_lanes
    )
    print('\n'.join(issues) or 'PASS')
    return 0 if not issues else 2


if __name__ == '__main__':
    sys.exit(main())
