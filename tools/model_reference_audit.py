"""Fail-closed audit for model-local Reference Data Index tables.

This validates reference linkage only; MODEL remains the lifecycle truth owner.
"""
from __future__ import annotations
import argparse, re, sys
from pathlib import Path

LEGACY_OWNERS = re.compile(r"<!--\s*LEGACY_REFERENCE_AUDIT_OWNERS\s*(.*?)-->", re.DOTALL)

ENTRY = re.compile(
    r"^\s*(?:#\s*)?-\s+id:\s*`([^`]+)`\s+path:\s*`(DATA/[^`]+)`"
    r"\s+role:\s*(.+?)\s+minimum_trust:\s*`?([^`\s]+)`?\s+catalog_source:\s*(.+?)\.?\s*$",
    re.MULTILINE,
)

def resolves(authority: str, identifier: str, path: str) -> bool:
    """Allow either the declared identifier or a canonical parent path in authority."""
    if identifier in authority:
        return True
    current = Path(path)
    while current.parts and str(current) != 'DATA':
        if current.as_posix().rstrip('/') + '/' in authority:
            return True
        current = current.parent
    return False

def owner_paths(repo: Path) -> tuple[list[str], list[str]]:
    """Use LATEST composition input; never hard-code future module discovery."""
    latest = (repo / 'MODEL/LATEST_MODEL.md').read_text(encoding='utf-8')
    legacy = LEGACY_OWNERS.search(latest)
    if legacy:
        paths = re.findall(r'`(MODEL/[^`]+)`', legacy.group(1))
        return paths, [] if paths else ['EMPTY_LEGACY_AUDIT_OWNERS']
    rows = re.findall(r'^\|\s*[^|]+\s*\|\s*`(MODEL/modules/[^`]+/MODULE_VERSION\.json)`\s*\|', latest, re.MULTILINE)
    if not rows:
        return [], ['MISSING_LATEST_REFERENCE_COMPOSITION']
    return rows, []

def audit(repo: Path, profile: str) -> list[str]:
    issues=[]
    catalog=(repo/'DATA/DATA_CATALOG.md').read_text(encoding='utf-8')
    sources=(repo/'DATA/SOURCE_MANIFEST.md').read_text(encoding='utf-8')
    trust=(repo/'DATA/PROJECT_DATA_TRUST_POLICY.md').read_text(encoding='utf-8')
    owners, discovery_issues = owner_paths(repo)
    issues.extend(discovery_issues)
    if 'Status: `ACTIVE`' not in trust:
        issues.append('UNAVAILABLE_TRUST_AUTHORITY')
    for rel in owners:
        text=(repo/rel).read_text(encoding='utf-8')
        marker='Reference Data Index'
        if marker not in text:
            issues.append(f'MISSING_INDEX:{rel}'); continue
        section=text.split(marker,1)[1]
        entries = ENTRY.findall(section)
        raw_ids = re.findall(r'id:\s*`([^`]+)`', section)
        if not entries:
            issues.append(f'EMPTY_OR_MALFORMED_INDEX:{rel}'); continue
        if len(entries) != len(raw_ids):
            issues.append(f'MALFORMED_INDEX_ENTRY:{rel}')
        seen=set()
        for identifier, path, _role, minimum_trust, catalog_source in entries:
            if identifier in seen:
                issues.append(f'DUPLICATE_INDEX_ID:{rel}:{identifier}')
            seen.add(identifier)
            if 'DATA_CATALOG' not in catalog_source or 'SOURCE_MANIFEST' not in catalog_source:
                issues.append(f'MISSING_AUTHORITY_DECLARATION:{rel}:{identifier}')
            if path.startswith(('DATA/Download/','TEMPORARY/')) or not (repo/path).exists():
                issues.append(f'BAD_PATH:{rel}:{path}')
            if not resolves(catalog, identifier, path):
                issues.append(f'UNRESOLVED_CATALOG:{rel}:{identifier}')
            if not resolves(sources, identifier, path):
                issues.append(f'UNRESOLVED_SOURCE:{rel}:{identifier}')
            if profile=='freeze' and re.search(r'(RESEARCH|PROXY|AMBER|BLOCKED|NON_PIT)', minimum_trust):
                issues.append(f'FREEZE_INELIGIBLE_TRUST:{rel}:{identifier}:{minimum_trust}')
    return issues

def main():
    p=argparse.ArgumentParser(); p.add_argument('--repo',default='.'); p.add_argument('--profile',choices=('candidate','freeze'),required=True); a=p.parse_args()
    issues=audit(Path(a.repo),a.profile); print('\n'.join(issues) or 'PASS'); return 0 if not issues else 2
if __name__=='__main__': sys.exit(main())
