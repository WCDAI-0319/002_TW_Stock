"""Build the executable Select-only M50 adjacent-frontier counterfactual input."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research.optimize_job2_block_e_allocation import (
    add_strict_closed_loss_memory,
    allocate_daily_cohorts,
    attach_g_cap,
    tier_identity,
)
from CODE.research.optimize_job2_block_f_sizing import apply_position_cap


CORE_KEYS = ["signal_date", "code", "entry_date", "exit_date"]


def _normalise_dates(frame: pd.DataFrame) -> pd.DataFrame:
    output = frame.copy()
    for column in ("signal_date", "entry_date", "exit_date"):
        output[column] = pd.to_datetime(output[column], errors="raise").dt.normalize()
    output["code"] = output.code.astype(str).str.zfill(4)
    return output


def replace_m50_core(base: pd.DataFrame, relaxed: pd.DataFrame) -> pd.DataFrame:
    """Replace only M50 CORE with a generator-derived adjacent selector set."""
    base = _normalise_dates(base)
    relaxed = _normalise_dates(relaxed)
    frozen = base.loc[base.lane.eq("MONSTER50") & base.tier.eq("CORE")].copy()
    if frozen.empty:
        raise ValueError("base ledger contains no MONSTER50 CORE identities")
    for required in ("entry_price", "exit_price", "exit_reason", "holding_bd", "realized_return", "policy_id"):
        if required not in relaxed:
            raise ValueError(f"relaxed replay missing {required}")
    missing = frozen.merge(relaxed[CORE_KEYS], on=CORE_KEYS, how="left", indicator=True).query("_merge != 'both'")
    if not missing.empty:
        raise ValueError("relaxed generator replay does not preserve every frozen M50 CORE identity")
    original_columns = list(base.columns)
    replacement = pd.DataFrame(index=relaxed.index)
    for column in original_columns:
        replacement[column] = pd.NA
    replacement["lane"] = "MONSTER50"
    replacement["tier"] = "CORE"
    replacement["selector_id"] = "B_RELAX_W0.5_S3.50"
    for column in ("signal_date", "code", "entry_date", "entry_price", "exit_date", "exit_price", "exit_reason", "realized_return", "policy_id"):
        replacement[column] = relaxed[column]
    replacement["holding_sessions"] = pd.to_numeric(relaxed.holding_bd, errors="raise")
    replacement["source_job"] = "JOB3_T1_M50_GENERATOR_RECONSTRUCTION"
    replacement["provenance_pointer"] = "DATA/derived/job3_third_revision/t1_m50_relax_probe.json"
    replacement["decision_date"] = replacement.signal_date
    retained = base.loc[~(base.lane.eq("MONSTER50") & base.tier.eq("CORE"))].copy()
    result = pd.concat([retained, replacement], ignore_index=True)
    replacement_keys = result.loc[
        result.lane.eq("MONSTER50") & result.tier.eq("CORE"), CORE_KEYS
    ]
    if replacement_keys.duplicated().any():
        raise ValueError("replacement created duplicate MONSTER50 CORE identities")
    return result


def build(base: pd.DataFrame, relaxed: pd.DataFrame, g_ledger: pd.DataFrame) -> pd.DataFrame:
    """Reconstruct only necessary downstream deterministic fields after selection changes."""
    result = replace_m50_core(base, relaxed)
    result = result.drop(columns=[column for column in ("current_cap", "g_state") if column in result], errors="ignore")
    result = attach_g_cap(result, g_ledger)
    result["tier_identity"] = tier_identity(result)
    result["m_score"] = 1.0
    result = allocate_daily_cohorts(result)
    result = apply_position_cap(result, max_position_share=1.0)
    result = add_strict_closed_loss_memory(result)
    result["allocation_candidate_id"] = "EQUAL_SCORE_BASELINE"
    result["sizing_candidate_id"] = "UNCAPPED_EQUAL_M_BASELINE"
    return result.sort_values(["signal_date", "code", "entry_date", "exit_date"]).reset_index(drop=True)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Create Job3 T1 M50 relaxed selector input before liquidity/NAV.")
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--relaxed-replay", type=Path, required=True)
    parser.add_argument("--g-ledger", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base = pd.read_csv(args.base, low_memory=False)
    relaxed = pd.read_csv(args.relaxed_replay, low_memory=False)
    g_ledger = pd.read_csv(args.g_ledger, parse_dates=["decision_date"])
    result = build(base, relaxed, g_ledger)
    if result[["signal_date", "entry_date", "exit_date"]].stack().max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 output detected")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False, compression="gzip")
    manifest = {
        "basis": "JOB3_T1_SELECT_ONLY_M50_ADJACENT_DECISION_TIME_FRONTIER_COUNTERFACTUAL",
        "status": "COUNTERFACTUAL_INPUT_NOT_MODEL_PROMOTION",
        "selector": "B_RELAX_W0.5_S3.50",
        "preserved_frozen_downstream": ["G_LIGHT_SWITCH_015", "EQUAL_SCORE_BASELINE", "UNCAPPED_EQUAL_M_BASELINE"],
        "uses_2026_outcomes": False,
        "base_sha256": _sha256(args.base),
        "relaxed_replay_sha256": _sha256(args.relaxed_replay),
        "g_ledger_sha256": _sha256(args.g_ledger),
        "output_rows": len(result),
    }
    args.output.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
