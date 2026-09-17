"""Minimal fail-closed audit for model-local Reference Data Index tables."""
from __future__ import annotations
import argparse, re, sys
from pathlib import Path

OWNERS = [
    "MODEL/JOB1_RESEARCH_FREEZE.yaml",
    "MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md",
    "MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md",
    "MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md",
]

def audit(repo: Path, profile: str) -> list[str]:
    issues=[]
    catalog=(repo/'DATA/DATA_CATALOG.md').read_text(encoding='utf-8')
    sources=(repo/'DATA/SOURCE_MANIFEST.md').read_text(encoding='utf-8')
    for rel in OWNERS:
        text=(repo/rel).read_text(encoding='utf-8')
        marker='Reference Data Index'
        if marker not in text:
            issues.append(f'MISSING_INDEX:{rel}'); continue
        section=text.split(marker,1)[1]
        paths=re.findall(r'`(DATA/[^`]+)`', section)
        if not paths:
            issues.append(f'EMPTY_INDEX:{rel}'); continue
        for path in paths:
            if path.startswith(('DATA/Download/','TEMPORARY/')) or not (repo/path).exists(): issues.append(f'BAD_PATH:{rel}:{path}')
        if profile=='freeze' and 'RESEARCH_ONLY' in section:
            issues.append(f'FREEZE_RESEARCH_ONLY:{rel}')
        for identifier in re.findall(r'id:\s*`([A-Z][A-Z0-9-]{3,})`', section):
            if identifier not in catalog and identifier not in sources: issues.append(f'UNREGISTERED_REFERENCE:{rel}:{identifier}')
    return issues

def main():
    p=argparse.ArgumentParser(); p.add_argument('--repo',default='.'); p.add_argument('--profile',choices=('candidate','freeze'),required=True); a=p.parse_args()
    issues=audit(Path(a.repo),a.profile); print('\n'.join(issues) or 'PASS'); return 0 if not issues else 2
if __name__=='__main__': sys.exit(main())
