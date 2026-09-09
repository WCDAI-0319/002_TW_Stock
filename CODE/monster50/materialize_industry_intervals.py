"""Materialize the approved Job 1 industry package against protected market presence."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.monster50.industry_intervals import materialize_industry_intervals
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


REPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGE = REPO_ROOT / "DATA" / "derived" / "monster50_job1" / "industry_reconstruction_20260909"
RUN_ONE = REPO_ROOT.parent / "飆股" / "HISTORY" / "legacy_sources"
OUTPUT_DIR = REPO_ROOT / "DATA" / "derived" / "monster50_job1"


def main() -> dict[str, object]:
    presence = _load_presence()
    intervals, audit = materialize_industry_intervals(
        pd.read_csv(PACKAGE / "industry_anchor_2025_immutable_compact.csv", dtype=str),
        pd.read_csv(PACKAGE / "industry_code_name_map_2025.csv", dtype=str),
        pd.read_csv(PACKAGE / "industry_change_events_2017_2025_audited_compact.csv", dtype=str),
        pd.read_csv(PACKAGE / "listing_initial_industry_2017_2025_compact.csv", dtype=str),
        presence,
    )
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    interval_path = OUTPUT_DIR / "industry_intervals_2017_2025.csv"
    audit_path = OUTPUT_DIR / "industry_intervals_2017_2025_audit.json"
    intervals.to_csv(interval_path, index=False, encoding="utf-8")
    audit.update({
        "source_status": "USER_APPROVED_VERSIONED_PIT_RECONSTRUCTION_INPUT",
        "raw_presence_status": "PIT_PROXY_RESEARCH_ONLY",
        "presence_row_count": int(len(presence)),
        "interval_sha256": _sha256(interval_path),
        "interval_path": str(interval_path.relative_to(REPO_ROOT)).replace("\\", "/"),
    })
    audit_path.write_text(json.dumps(audit, ensure_ascii=True, indent=2), encoding="utf-8")
    return audit


def _load_presence() -> pd.DataFrame:
    archives = {
        range(2017, 2022): RUN_ONE / "01_Raw_Market_2017_2021.zip",
        range(2022, 2026): RUN_ONE / "02_Raw_Market_2022_2025.zip",
    }
    frames = []
    for years, archive in archives.items():
        for year in years:
            rows = load_nested_yearly_market_csv(archive, year)
            rows = rows[rows["code"].str.fullmatch(r"\d{4}") & ~rows["code"].str.startswith("00")]
            frames.append(rows[["date", "code"]])
    return pd.concat(frames, ignore_index=True)


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=True, indent=2))
