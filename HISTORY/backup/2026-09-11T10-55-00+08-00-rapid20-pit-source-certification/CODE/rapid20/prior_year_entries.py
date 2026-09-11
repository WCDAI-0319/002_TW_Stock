"""Prior-calendar-year thresholds for the research-only Rapid20 proxy replay."""

from __future__ import annotations

import hashlib
import json

import pandas as pd


RULE_ID = "R20-R2-D32STYLE-PRIOR-YEAR-PROXY-V1"
FEATURE_COLUMNS = ("ret60", "ret10", "vol20", "vol5_20", "rs20")
PROTOCOL = {
    "strong_ret60_quantile": 0.75,
    "strong_vol5_20_quantile": 0.75,
    "weak_vol5_20_quantile": 0.40,
    "weak_rs20_quantile": 0.60,
}


def generate_prior_year_d32_entries(
    training_rows: pd.DataFrame,
    current_rows: pd.DataFrame,
    *,
    training_end: str,
    max_entries_per_day: int = 5,
) -> tuple[pd.DataFrame, dict[str, float]]:
    """Apply fixed D32-style tiers using only one completed prior calendar year."""
    if max_entries_per_day < 1:
        raise ValueError("max_entries_per_day must be positive")
    _validate_rows(training_rows, "training rows")
    _validate_rows(current_rows, "current rows")
    train = _prepared(training_rows)
    current = _prepared(current_rows)
    training_end_at = pd.Timestamp(training_end)
    if train["date"].gt(training_end_at).any() or not train["date"].lt(current["date"].min()).all():
        raise ValueError("training rows must be strictly before current rows and no later than training_end")
    train = train.loc[train["ca_quarantine_clean"]].copy()
    current = current.loc[current["ca_quarantine_clean"]].copy()
    if train.empty:
        raise ValueError("prior-year training has no clean feature rows")
    thresholds = {
        "strong_ret60_threshold": float(train["ret60"].quantile(PROTOCOL["strong_ret60_quantile"])),
        "strong_vol5_20_threshold": float(train["vol5_20"].quantile(PROTOCOL["strong_vol5_20_quantile"])),
        "weak_vol5_20_threshold": float(train["vol5_20"].quantile(PROTOCOL["weak_vol5_20_quantile"])),
        "weak_rs20_threshold": float(train["rs20"].quantile(PROTOCOL["weak_rs20_quantile"])),
    }
    strong = current["ret60"].ge(thresholds["strong_ret60_threshold"]) & current["vol5_20"].ge(thresholds["strong_vol5_20_threshold"])
    weak = current["vol5_20"].le(thresholds["weak_vol5_20_threshold"]) & current["rs20"].ge(thresholds["weak_rs20_threshold"])
    entries = current.loc[strong | weak, ["date", "code", "ret60", "vol5_20", "rs20"]].copy()
    entries["entry_tier"] = "WEAK_IGNITION"
    entries.loc[strong.loc[entries.index], "entry_tier"] = "STRONG_IGNITION"
    entries["_tier_rank"] = entries["entry_tier"].map({"STRONG_IGNITION": 0, "WEAK_IGNITION": 1})
    entries["_selection_score"] = entries["rs20"] - entries["vol5_20"]
    strong_entries = entries["entry_tier"].eq("STRONG_IGNITION")
    entries.loc[strong_entries, "_selection_score"] = (
        entries.loc[strong_entries, "ret60"] + entries.loc[strong_entries, "vol5_20"]
    )
    entries = (
        entries.sort_values(["date", "_tier_rank", "_selection_score", "code"], ascending=[True, True, False, True])
        .groupby("date", sort=False, as_index=False)
        .head(max_entries_per_day)
        .copy()
    )
    entries["rule_id"] = RULE_ID
    entries["rule_sha256"] = _protocol_hash()
    entries["threshold_training_end"] = training_end_at.date().isoformat()
    entries["decision_time_only"] = True
    entries["source_pit_status"] = "PIT_PROXY_RESEARCH_ONLY"
    entries["date"] = entries["date"].dt.date.astype(str)
    entries = entries.sort_values(["date", "code", "entry_tier"]).drop_duplicates(["date", "code"], keep="first")
    entries = entries.drop(columns=["ret60", "vol5_20", "rs20", "_tier_rank", "_selection_score"]).reset_index(drop=True)
    return entries, thresholds


def _prepared(rows: pd.DataFrame) -> pd.DataFrame:
    result = rows.copy()
    result["date"] = pd.to_datetime(result["date"], errors="raise")
    result["code"] = result["code"].astype(str).str.zfill(4)
    return result


def _validate_rows(rows: pd.DataFrame, label: str) -> None:
    required = {"date", "code", *FEATURE_COLUMNS, "ca_quarantine_clean", "decision_time_only"}
    if missing := sorted(required - set(rows.columns)):
        raise ValueError(f"{label} missing columns: {missing}")
    forbidden = sorted(column for column in rows.columns if column.lower().startswith(("label_", "mfe", "mae", "pnl", "nav", "first30")))
    if forbidden:
        raise ValueError(f"{label} contains future-derived columns: {forbidden}")
    dates = pd.to_datetime(rows["date"], errors="raise")
    if dates.dt.year.gt(2025).any():
        raise ValueError("2026 and later rows are sealed from prior-year entries")
    if not rows["decision_time_only"].fillna(False).astype(bool).all():
        raise ValueError(f"{label} lacks decision-time attestation")
    for feature in FEATURE_COLUMNS:
        pd.to_numeric(rows[feature], errors="raise")


def _protocol_hash() -> str:
    payload = json.dumps(PROTOCOL, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()
