"""Outcome-safe D31-style Strong/Weak candidate reconstruction."""

from __future__ import annotations

import hashlib
import json

import pandas as pd


RULE_ID = "M50-R2-D31STYLE-V1"
REQUIRED_COLUMNS = {
    "date", "code", "industry_rs20", "stock_vs_ind20", "vol20", "ret60", "vol5_20", "ret20", "decision_time_only"
}
DEFAULT_PROTOCOL = {
    "min_history_rows": 252,
    "strong_core_industry_rs20_quantile": 0.50,
    "strong_core_vol20_quantile": 0.50,
    "strong_broad_industry_rs20_quantile": 0.50,
    "strong_broad_vol5_20_quantile": 0.75,
    "weak_core_stock_vs_ind20_quantile": 0.50,
    "weak_core_ret60_quantile": 0.60,
    "weak_broad_industry_rs20_quantile": 0.25,
    "weak_broad_ret20_quantile": 0.50,
}


def generate_d31_style_candidates(snapshot: pd.DataFrame, protocol: dict[str, object]) -> pd.DataFrame:
    """Generate fixed-structure candidates using strictly prior decision-time rows.

    This is a Run Two rebuild that preserves D31's technical Strong/Weak shapes,
    not its outcome-selected D23 pools or historical numeric thresholds.
    """
    _validate_snapshot(snapshot)
    config = _validate_protocol(protocol)
    rows = snapshot.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    records: list[dict[str, object]] = []
    for date, current in rows.groupby("date", sort=True):
        history = rows.loc[rows["date"].lt(date)]
        if len(history) < config["min_history_rows"]:
            continue
        thresholds = _thresholds(history, config)
        records.extend(_select(current, thresholds, config))
    selected = pd.DataFrame(records)
    if selected.empty:
        return _empty_output()
    selected["_tier_rank"] = selected["entry_tier"].map({"STRONG_CORE": 0, "STRONG_BROAD": 1, "WEAK_CORE": 2, "WEAK_BROAD": 3})
    return (
        selected.sort_values(["date", "code", "_tier_rank"])
        .drop_duplicates(["date", "code"], keep="first")
        .drop(columns=["_tier_rank"])
        .reset_index(drop=True)
    )


def _thresholds(history: pd.DataFrame, config: dict[str, float | int]) -> dict[str, float]:
    return {
        key: float(history[feature].quantile(float(config[key])))
        for key, feature in {
            "strong_core_industry_rs20_quantile": "industry_rs20",
            "strong_core_vol20_quantile": "vol20",
            "strong_broad_industry_rs20_quantile": "industry_rs20",
            "strong_broad_vol5_20_quantile": "vol5_20",
            "weak_core_stock_vs_ind20_quantile": "stock_vs_ind20",
            "weak_core_ret60_quantile": "ret60",
            "weak_broad_industry_rs20_quantile": "industry_rs20",
            "weak_broad_ret20_quantile": "ret20",
        }.items()
    }


def _select(rows: pd.DataFrame, thresholds: dict[str, float], config: dict[str, float | int]) -> list[dict[str, object]]:
    conditions = {
        "STRONG_CORE": rows["industry_rs20"].le(thresholds["strong_core_industry_rs20_quantile"]) & rows["vol20"].le(thresholds["strong_core_vol20_quantile"]),
        "STRONG_BROAD": rows["industry_rs20"].le(thresholds["strong_broad_industry_rs20_quantile"]) & rows["vol5_20"].ge(thresholds["strong_broad_vol5_20_quantile"]),
        "WEAK_CORE": rows["stock_vs_ind20"].le(thresholds["weak_core_stock_vs_ind20_quantile"]) & rows["ret60"].le(thresholds["weak_core_ret60_quantile"]),
        "WEAK_BROAD": rows["industry_rs20"].ge(thresholds["weak_broad_industry_rs20_quantile"]) & rows["ret20"].le(thresholds["weak_broad_ret20_quantile"]),
    }
    rule_sha256 = _protocol_sha256(config)
    output: list[dict[str, object]] = []
    for tier, mask in conditions.items():
        for _, row in rows.loc[mask].iterrows():
            output.append(
                {
                    "date": row["date"],
                    "code": str(row["code"]).zfill(4),
                    "rule_id": RULE_ID,
                    "entry_tier": tier,
                    "rule_sha256": rule_sha256,
                    "decision_time_only": True,
                    "outcome_safe_rebuild": True,
                }
            )
    return output


def _validate_snapshot(rows: pd.DataFrame) -> None:
    missing = sorted(REQUIRED_COLUMNS - set(rows.columns))
    if missing:
        raise ValueError(f"missing D31-style snapshot columns: {missing}")
    forbidden = sorted(column for column in rows.columns if column.lower().startswith(("label_", "mfe", "mae", "pnl", "nav", "first50")))
    if forbidden:
        raise ValueError(f"future-derived columns are forbidden: {forbidden}")
    if not rows["decision_time_only"].fillna(False).astype(bool).all():
        raise ValueError("snapshot lacks decision-time attestation")
    dates = pd.to_datetime(rows["date"], errors="raise")
    if dates.dt.year.gt(2025).any():
        raise ValueError("2026 and later snapshots are sealed from D31-style candidates")
    for field in REQUIRED_COLUMNS - {"date", "code", "decision_time_only"}:
        pd.to_numeric(rows[field], errors="raise")


def _validate_protocol(protocol: dict[str, object]) -> dict[str, float | int]:
    unknown = sorted(set(protocol) - set(DEFAULT_PROTOCOL))
    if unknown:
        raise ValueError(f"unsupported D31-style protocol keys: {unknown}")
    config: dict[str, float | int] = {**DEFAULT_PROTOCOL, **protocol}
    config["min_history_rows"] = int(config["min_history_rows"])
    if config["min_history_rows"] < 1:
        raise ValueError("min_history_rows must be positive")
    for key, value in config.items():
        if key == "min_history_rows":
            continue
        value = float(value)
        if not 0.0 <= value <= 1.0:
            raise ValueError(f"{key} must be a quantile between zero and one")
        config[key] = value
    return config


def _protocol_sha256(config: dict[str, float | int]) -> str:
    payload = json.dumps(config, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _empty_output() -> pd.DataFrame:
    return pd.DataFrame(columns=["date", "code", "rule_id", "entry_tier", "rule_sha256", "decision_time_only", "outcome_safe_rebuild"])
