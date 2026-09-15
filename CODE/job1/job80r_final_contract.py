"""Deterministic JOB80R assembly helpers for frozen Job1 research evidence."""

from __future__ import annotations

import pandas as pd


RETAINED = {
    ("MONSTER50", "RADAR"): ("B_PARENT_REFERENCE", "M50_TERMINAL_40BD"),
    ("MONSTER50", "CORE"): ("B_SOFT_W0.5_S3.50", "M50_TERMINAL_40BD"),
    ("RAPID20", "RADAR"): ("D93_8_PARENT_UNCAPPED", "D46-MAX-T40-20BD"),
    ("RAPID20", "CORE"): ("REFINE_S_R0.450_V2.500_D36_ON", "D46-MAX-T40-20BD"),
    ("RAPID20", "HIGH_PRECISION"): ("W_V2.100_R0.750_D36_ON", "D46-MAX-T40-20BD"),
}


def build_retained_policy_ledger(source: pd.DataFrame) -> pd.DataFrame:
    """Select only the frozen JOB79 retained policy rows without aggregation."""
    required = {"lane", "tier", "policy_id", "signal_date", "code", "entry_date", "exit_date", "realized_return"}
    if missing := sorted(required - set(source.columns)):
        raise ValueError(f"source ledger missing columns: {missing}")
    result = source.copy()
    for field in ("signal_date", "entry_date", "exit_date"):
        result[field] = pd.to_datetime(result[field], errors="raise")
    if result[["signal_date", "entry_date", "exit_date"]].stack().dt.year.gt(2025).any():
        raise ValueError("2026 and later rows are sealed from JOB80R final assembly")
    contract = pd.DataFrame(
        [
            {"lane": lane, "tier": tier, "selector_id": selector, "policy_id": policy}
            for (lane, tier), (selector, policy) in RETAINED.items()
        ]
    )
    result = result.merge(contract, on=["lane", "tier", "policy_id"], how="inner", validate="many_to_one")
    if result.empty:
        raise ValueError("retained policy ledger is empty")
    result["code"] = result["code"].astype(str).str.zfill(4)
    result["holding_sessions"] = result["holding_bd"] if "holding_bd" in result else pd.NA
    result["MFE"] = result["mfe"] if "mfe" in result else pd.NA
    result["MAE"] = result["mae"] if "mae" in result else pd.NA
    result["peak_return"] = result["MFE"]
    result["giveback_from_peak"] = result["peak_to_exit_giveback"] if "peak_to_exit_giveback" in result else pd.NA
    result["source_job"] = "JOB79R"
    result["provenance_pointer"] = "DATA/derived/job1_profit_hold_exit/job79r_two_lane_20260915/independent_trade_ledger.csv.gz"
    fields = [
        "lane", "tier", "selector_id", "signal_date", "code", "entry_date", "entry_price", "policy_id",
        "exit_date", "exit_price", "exit_reason", "holding_sessions", "realized_return", "MFE", "MAE",
        "peak_return", "giveback_from_peak", "source_job", "provenance_pointer",
    ]
    return result.reindex(columns=fields).sort_values(["lane", "tier", "signal_date", "code"], ignore_index=True)


def build_unique_signal_registry(memberships: pd.DataFrame) -> pd.DataFrame:
    """Preserve tier membership while emitting one row per lane/date/code signal."""
    required = {"lane", "date", "code", "tier", "selector_id", "ca_admissible"}
    if missing := sorted(required - set(memberships.columns)):
        raise ValueError(f"membership rows missing columns: {missing}")
    rows = memberships.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later memberships are sealed from JOB80R registry")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    keys = ["lane", "date", "code"]
    tier_order = {"RADAR": 0, "CORE": 1, "HIGH_PRECISION": 2}
    ordered = rows.assign(_tier_order=rows["tier"].map(tier_order).fillna(9)).sort_values(keys + ["_tier_order", "selector_id"])
    base = ordered.assign(
        is_radar=ordered.tier.eq("RADAR"),
        is_core=ordered.tier.eq("CORE"),
        is_high_precision=ordered.tier.eq("HIGH_PRECISION"),
    ).groupby(keys, as_index=False)[["is_radar", "is_core", "is_high_precision"]].max()
    tier_values = ordered.drop_duplicates(keys + ["tier"]).groupby(keys, as_index=False).agg(tier_memberships=("tier", "|".join))
    selectors = ordered.drop_duplicates(keys + ["selector_id"]).groupby(keys, as_index=False).agg(selector_ids=("selector_id", "|".join))
    ca_values = ordered.assign(_ca=ordered["tier"].astype(str) + ":" + ordered["ca_admissible"].astype(bool).map({True: "true", False: "false"})).drop_duplicates(keys + ["_ca"]).groupby(keys, as_index=False).agg(ca_admissible_by_tier=("_ca", "|".join))
    return base.merge(tier_values, on=keys, validate="one_to_one").merge(selectors, on=keys, validate="one_to_one").merge(ca_values, on=keys, validate="one_to_one").rename(columns={"date": "signal_date"})
