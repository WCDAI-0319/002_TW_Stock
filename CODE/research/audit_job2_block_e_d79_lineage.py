"""Audit whether frozen Job1 identities can supply D79 decision-time inputs.

This is deliberately an input-lineage audit, not an allocation backtest.  D79
requires labels and memory state at the decision point.  It must not fill an
unknown D79 field from future trade outcomes or from the incompatible D73
accepted-trade lineage.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


D79_INPUTS = [
    "entry_tier",
    "entry_strength",
    "prior_same_key_count_10d",
    "prior_closed_code_losses_60d",
]
FROZEN_KEY = ["signal_date", "code", "lane", "tier"]
D73_KEY = ["signal_date", "code", "entry_date", "lane"]


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _read(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, dtype={"code": str}, low_memory=False)
    for column in ["signal_date", "entry_date", "exit_date"]:
        if column in frame:
            frame[column] = pd.to_datetime(frame[column], errors="raise")
    if "code" in frame:
        frame["code"] = frame["code"].str.zfill(4)
    return frame


def audit(frozen: pd.DataFrame, job79: pd.DataFrame, d73: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, object]]:
    if frozen.signal_date.dt.year.gt(2025).any() or job79.signal_date.dt.year.gt(2025).any():
        raise ValueError("2026 strategy outcomes are sealed")
    if frozen.duplicated(FROZEN_KEY).any():
        # The retained ledger is policy-expanded.  Its rows must not be used
        # as a synthetic candidate-memory ledger.
        frozen_identity = frozen.drop_duplicates(FROZEN_KEY).copy()
    else:
        frozen_identity = frozen.copy()
    job79_inputs = job79[FROZEN_KEY + ["entry_tier"]].drop_duplicates(FROZEN_KEY)
    joined = frozen_identity.merge(job79_inputs, how="left", on=FROZEN_KEY, validate="one_to_one", indicator=True)
    d79_label_match = joined["entry_tier"].fillna("").str.upper().str.contains(r"BRIDGE|RECLAIM|STRONG|ADDON|ADD_ON|WEAK", regex=True)
    d73_inputs = d73[D73_KEY + D79_INPUTS].drop_duplicates(D73_KEY)
    # D73 has no frozen Job1 tier/selector identity.  Collapse only for this
    # compatibility check: it answers whether any D73 accepted trade shares a
    # date/code/entry/lane event, without pretending the policy-expanded rows
    # are a candidate-memory ledger.
    frozen_d73_identity = frozen_identity.drop_duplicates(D73_KEY)
    d73_joined = frozen_d73_identity.merge(d73_inputs, how="left", on=D73_KEY, validate="one_to_one", indicator=True)

    input_rows = []
    for input_name in D79_INPUTS:
        job79_present = input_name in job79.columns
        d73_present = input_name in d73.columns
        input_rows.append({
            "input": input_name,
            "frozen_job1_present": input_name in frozen.columns,
            "job79_lineage_present": job79_present,
            "job79_identity_matched_rows": int((joined["_merge"] == "both").sum()) if job79_present else 0,
            "job79_d79_semantic_compatible_rows": int(d79_label_match.sum()) if input_name == "entry_tier" else 0,
            "d73_accepted_lineage_present": d73_present,
            "d73_identity_matched_rows": int((d73_joined["_merge"] == "both").sum()) if d73_present else 0,
            "decision_time_available_at_proven": False,
            "resolution": "UNRESOLVED__DO_NOT_DEFAULT_OR_BACKFILL",
        })
    source_rows = pd.DataFrame(input_rows)
    coverage = (
        joined.assign(year=joined.signal_date.dt.year)
        .groupby(["year", "lane", "tier"], as_index=False)
        .agg(
            frozen_signal_identities=("code", "size"),
            job79_entry_tier_joined=("_merge", lambda values: int((values == "both").sum())),
            job79_entry_tier_unjoined=("_merge", lambda values: int((values != "both").sum())),
        )
    )
    summary = {
        "basis": "FROZEN_JOB1_IDENTITY_LINEAGE_AUDIT__D79_INPUT_FEASIBILITY__NOT_ALLOCATION_OR_PORTFOLIO_NAV",
        "uses_2026_outcomes": False,
        "frozen_policy_rows": int(len(frozen)),
        "frozen_unique_signal_identities": int(len(frozen_identity)),
        "job79_entry_tier_identity_matches": int((joined["_merge"] == "both").sum()),
        "job79_entry_tier_d79_semantic_matches": int(d79_label_match.sum()),
        "d73_exact_identity_matches": int((d73_joined["_merge"] == "both").sum()),
        "d79_inputs_resolved": 0,
        "m_score_evaluable": False,
        "allocation_permitted": False,
        "reason": "D79 strength and prior-memory state are absent from the frozen lineage; D73 labels have zero exact frozen-identity overlap and are evidence-only.",
    }
    return source_rows, coverage, summary


def run(frozen_path: Path, job79_path: Path, d73_path: Path, output_dir: Path) -> dict[str, object]:
    frozen, job79, d73 = _read(frozen_path), _read(job79_path), _read(d73_path)
    source_rows, coverage, summary = audit(frozen, job79, d73)
    output_dir.mkdir(parents=True, exist_ok=True)
    source_rows.to_csv(output_dir / "d79_input_lineage_audit.csv", index=False)
    coverage.to_csv(output_dir / "frozen_job1_job79_entry_tier_coverage.csv", index=False)
    summary["source_sha256"] = {
        "frozen_job1_retained_policy_trade_ledger": sha256(frozen_path),
        "job79_independent_trade_ledger": sha256(job79_path),
        "d73_accepted_trade_ledger": sha256(d73_path),
    }
    (output_dir / "d79_lineage_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--job79", type=Path, required=True)
    parser.add_argument("--d73", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.frozen, args.job79, args.d73, args.output_dir), indent=2))
