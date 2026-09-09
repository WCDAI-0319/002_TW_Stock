"""Outcome-safe D32-style Strong/Weak entry reconstruction."""

from __future__ import annotations

import hashlib
import json

import pandas as pd


RULE_ID = "R20-R2-D32STYLE-V1"
FEATURES = ("ret60", "ret10", "vol20", "vol5_20", "rs20")
REQUIRED_COLUMNS = {"date", "code", *FEATURES, "decision_time_only"}
DEFAULT_PROTOCOL = {
    "min_history_rows": 252,
    "strong_ret60_quantile": 0.75,
    "strong_vol5_20_quantile": 0.75,
    "weak_vol5_20_quantile": 0.40,
    "weak_rs20_quantile": 0.60,
}


def generate_d32_style_entries(events: pd.DataFrame, protocol: dict[str, object]) -> pd.DataFrame:
    """Create Strong/Weak entries from prior-only technical event distributions."""
    _validate(events)
    config = _protocol(protocol)
    rows = events.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    records: list[dict[str, object]] = []
    for date, current in rows.groupby("date", sort=True):
        history = rows.loc[rows["date"].lt(date)]
        if len(history) < config["min_history_rows"]:
            continue
        thresholds = {key: float(history[feature].quantile(float(config[key]))) for key, feature in {
            "strong_ret60_quantile": "ret60", "strong_vol5_20_quantile": "vol5_20",
            "weak_vol5_20_quantile": "vol5_20", "weak_rs20_quantile": "rs20",
        }.items()}
        masks = {
            "STRONG_IGNITION": current["ret60"].ge(thresholds["strong_ret60_quantile"]) & current["vol5_20"].ge(thresholds["strong_vol5_20_quantile"]),
            "WEAK_IGNITION": current["vol5_20"].le(thresholds["weak_vol5_20_quantile"]) & current["rs20"].ge(thresholds["weak_rs20_quantile"]),
        }
        for tier, mask in masks.items():
            for _, row in current.loc[mask].iterrows():
                records.append({"date": row["date"], "code": str(row["code"]).zfill(4), "rule_id": RULE_ID, "entry_tier": tier, "rule_sha256": _hash(config), "decision_time_only": True, "outcome_safe_rebuild": True})
    if not records:
        return pd.DataFrame(columns=["date", "code", "rule_id", "entry_tier", "rule_sha256", "decision_time_only", "outcome_safe_rebuild"])
    result = pd.DataFrame(records)
    result["_rank"] = result["entry_tier"].map({"STRONG_IGNITION": 0, "WEAK_IGNITION": 1})
    return result.sort_values(["date", "code", "_rank"]).drop_duplicates(["date", "code"]).drop(columns=["_rank"]).reset_index(drop=True)


def _validate(events: pd.DataFrame) -> None:
    missing = sorted(REQUIRED_COLUMNS - set(events.columns))
    if missing:
        raise ValueError(f"missing D32-style event columns: {missing}")
    forbidden = sorted(column for column in events.columns if column.lower().startswith(("label_", "mfe", "mae", "pnl", "nav", "first30")))
    if forbidden:
        raise ValueError(f"future-derived columns are forbidden: {forbidden}")
    if not events["decision_time_only"].fillna(False).astype(bool).all():
        raise ValueError("events lack decision-time attestation")
    dates = pd.to_datetime(events["date"], errors="raise")
    if dates.dt.year.gt(2025).any():
        raise ValueError("2026 and later events are sealed from D32-style entries")
    for feature in FEATURES:
        pd.to_numeric(events[feature], errors="raise")


def _protocol(protocol: dict[str, object]) -> dict[str, float | int]:
    unknown = sorted(set(protocol) - set(DEFAULT_PROTOCOL))
    if unknown:
        raise ValueError(f"unsupported D32-style protocol keys: {unknown}")
    config: dict[str, float | int] = {**DEFAULT_PROTOCOL, **protocol}
    config["min_history_rows"] = int(config["min_history_rows"])
    if config["min_history_rows"] < 1:
        raise ValueError("min_history_rows must be positive")
    for key in set(config) - {"min_history_rows"}:
        config[key] = float(config[key])
        if not 0 <= config[key] <= 1:
            raise ValueError(f"{key} must be a quantile between zero and one")
    return config


def _hash(config: dict[str, float | int]) -> str:
    return hashlib.sha256(json.dumps(config, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
