"""Build the bounded Job3 Rescue ret20 capital-priority candidates.

The input carrier remains frozen: the builder changes only a same-decision-date,
PIT-safe priority score.  ``RET20_PRIORITY_ONLY_V1`` starts from equal M;
``RET20_PRIORITY_X_ALLOCATION_034_V1`` additionally multiplies the already
defined Allocation-034 tier weight.  Neither path changes identities, entries,
exits, G, liquidity, execution, or the uncapped sizing convention.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


PURE_CANDIDATE = "RET20_PRIORITY_ONLY_V1"
INTERACTION_CANDIDATE = "RET20_PRIORITY_X_ALLOCATION_034_V1"
IDENTITY_COLUMNS = ("signal_date", "code", "entry_date", "exit_date", "selector_id", "policy_id")


def build_ret20_priority_rows(
    rows: pd.DataFrame,
    *,
    candidate_id: str,
    tier_weights: dict[str, float] | None = None,
    tilt_strength: float = 1.0,
) -> pd.DataFrame:
    """Normalize only decision-time ret20 priority inside each signal cohort."""
    if candidate_id not in {PURE_CANDIDATE, INTERACTION_CANDIDATE}:
        raise ValueError(f"unsupported ret20 priority candidate: {candidate_id}")
    if tilt_strength not in {0.5, 1.0, 1.5}:
        raise ValueError("ret20 tilt strength must be one of 0.5, 1.0, 1.5")
    required = {"signal_date", "current_cap", "ret20_percentile"}
    missing = required.difference(rows.columns)
    if missing:
        raise ValueError(f"input missing required columns: {sorted(missing)}")
    output = rows.copy()
    percentile = pd.to_numeric(output.ret20_percentile, errors="raise")
    if (~percentile.between(0.0, 1.0)).any():
        raise ValueError("ret20 percentile must be in [0, 1]")
    if pd.to_datetime(output.signal_date, errors="raise").dt.year.gt(2025).any():
        raise ValueError("sealed 2026 input detected")

    # Centered bounded tilt: strength=1 gives 0.5 + percentile.  The two
    # permitted neighbours retain cross-sectional mean one without adding
    # a threshold, year identity, or realized-return label.
    output["conviction_multiplier"] = 1.0 + tilt_strength * (percentile - 0.5)
    score = output.conviction_multiplier
    if candidate_id == INTERACTION_CANDIDATE:
        if tier_weights is None:
            raise ValueError("Allocation-034 interaction requires tier weights")
        if "tier_identity" not in output:
            raise ValueError("Allocation-034 interaction requires tier_identity")
        unknown = set(output.tier_identity.unique()).difference(tier_weights)
        if unknown:
            raise ValueError(f"tier weight map missing: {sorted(unknown)}")
        tier_score = output.tier_identity.map(tier_weights).astype(float)
        if (tier_score <= 0).any():
            raise ValueError("Allocation-034 tier weights must be positive")
        score = score * tier_score

    output["m_score"] = score.astype(float)
    denominator = output.groupby("signal_date")["m_score"].transform("sum")
    output["allocation_fraction"] = pd.to_numeric(output.current_cap, errors="raise") * output.m_score / denominator
    output["sized_allocation_fraction"] = output.allocation_fraction
    output["allocation_candidate_id"] = candidate_id
    output["sizing_candidate_id"] = "UNCAPPED_EQUAL_M_BASELINE"
    return output


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _feature_join(base: pd.DataFrame, features: pd.DataFrame) -> pd.DataFrame:
    keys = [column for column in IDENTITY_COLUMNS if column in base and column in features]
    if {"signal_date", "code"}.difference(keys):
        raise ValueError("base and ret20 feature ledgers require exact signal-date/code identity")
    feature_columns = keys + ["ret20", "ret20_percentile"]
    if set(feature_columns).difference(features.columns):
        raise ValueError("ret20 feature ledger lacks the required decision-time fields")
    panel = features[feature_columns].drop_duplicates(keys)
    if panel.duplicated(keys).any():
        raise ValueError("ret20 feature ledger has duplicate identity rows")
    joined = base.merge(panel, on=keys, how="left", validate="one_to_one")
    if joined.ret20_percentile.isna().any():
        raise ValueError("ret20 feature ledger does not cover every frozen identity")
    return joined


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-ledger", type=Path, required=True)
    parser.add_argument("--ret20-feature-ledger", type=Path, required=True)
    parser.add_argument("--candidate-id", choices=[PURE_CANDIDATE, INTERACTION_CANDIDATE], required=True)
    parser.add_argument("--tilt-strength", type=float, choices=[0.5, 1.0, 1.5], default=1.0)
    parser.add_argument("--allocation-034-manifest", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    base = pd.read_csv(args.base_ledger, compression="infer", low_memory=False)
    features = pd.read_csv(args.ret20_feature_ledger, compression="infer", low_memory=False)
    weights = None
    if args.candidate_id == INTERACTION_CANDIDATE:
        if args.allocation_034_manifest is None:
            raise ValueError("--allocation-034-manifest is required for the interaction")
        weights = json.loads(args.allocation_034_manifest.read_text(encoding="utf-8"))["tier_weights"]
    result = build_ret20_priority_rows(
        _feature_join(base, features), candidate_id=args.candidate_id, tier_weights=weights,
        tilt_strength=args.tilt_strength,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")
    args.output.with_suffix(".manifest.json").write_text(
        json.dumps(
            {
                "basis": "JOB3_RESCUE_DECISION_TIME_RET20_CROSS_SECTIONAL_CAPITAL_PRIORITY",
                "candidate_id": args.candidate_id,
                "tilt_strength": args.tilt_strength,
                "base_ledger_sha256": _sha256(args.base_ledger),
                "ret20_feature_ledger_sha256": _sha256(args.ret20_feature_ledger),
                "allocation_034_manifest": None if args.allocation_034_manifest is None else str(args.allocation_034_manifest),
                "uses_2026_outcomes": False,
                "pit_status": "PIT_PROXY_RESEARCH_ONLY",
                "rows": len(result),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
