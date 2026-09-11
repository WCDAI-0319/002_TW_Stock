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
    "min_history_sessions": 252,
    "max_candidates_per_day": 5,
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
    rows = rows.sort_values(["date", "code"], ignore_index=True)
    rows = _attach_strictly_prior_thresholds(rows, config)
    selected = _select(rows, config)
    if selected.empty:
        return _empty_output()
    selected["_tier_rank"] = selected["entry_tier"].map({"STRONG_CORE": 0, "STRONG_BROAD": 1, "WEAK_CORE": 2, "WEAK_BROAD": 3})
    return (
        selected.sort_values(["date", "code", "_tier_rank"])
        .drop_duplicates(["date", "code"], keep="first")
        .sort_values(["date", "_candidate_rank_ret20", "code"], ascending=[True, False, True])
        .groupby("date", sort=False, group_keys=False)
        .head(int(config["max_candidates_per_day"]))
        .drop(columns=["_tier_rank", "_candidate_rank_ret20"])
        .reset_index(drop=True)
    )


def _attach_strictly_prior_thresholds(rows: pd.DataFrame, config: dict[str, float | int]) -> pd.DataFrame:
    """Attach one threshold per date using only rows ending before that date."""
    result = rows.copy()
    first_on_date = ~result["date"].duplicated()
    prior_count = pd.Series(range(len(result)), index=result.index).where(first_on_date).ffill().fillna(0)
    result["_history_rows"] = prior_count.astype(int)
    result["_history_sessions"] = pd.factorize(result["date"])[0]
    for key, feature in {
        "strong_core_industry_rs20_quantile": "industry_rs20",
        "strong_core_vol20_quantile": "vol20",
        "strong_broad_industry_rs20_quantile": "industry_rs20",
        "strong_broad_vol5_20_quantile": "vol5_20",
        "weak_core_stock_vs_ind20_quantile": "stock_vs_ind20",
        "weak_core_ret60_quantile": "ret60",
        "weak_broad_industry_rs20_quantile": "industry_rs20",
        "weak_broad_ret20_quantile": "ret20",
    }.items():
        expanding = result[feature].expanding(min_periods=1).quantile(float(config[key])).shift(1)
        result[f"_threshold_{key}"] = expanding.where(first_on_date).ffill()
    return result


def _select(rows: pd.DataFrame, config: dict[str, float | int]) -> pd.DataFrame:
    conditions = {
        "STRONG_CORE": rows["industry_rs20"].le(rows["_threshold_strong_core_industry_rs20_quantile"]) & rows["vol20"].le(rows["_threshold_strong_core_vol20_quantile"]),
        "STRONG_BROAD": rows["industry_rs20"].le(rows["_threshold_strong_broad_industry_rs20_quantile"]) & rows["vol5_20"].ge(rows["_threshold_strong_broad_vol5_20_quantile"]),
        "WEAK_CORE": rows["stock_vs_ind20"].le(rows["_threshold_weak_core_stock_vs_ind20_quantile"]) & rows["ret60"].le(rows["_threshold_weak_core_ret60_quantile"]),
        "WEAK_BROAD": rows["industry_rs20"].ge(rows["_threshold_weak_broad_industry_rs20_quantile"]) & rows["ret20"].le(rows["_threshold_weak_broad_ret20_quantile"]),
    }
    rule_sha256 = _protocol_sha256(config)
    eligible = rows["_history_rows"].ge(int(config["min_history_rows"])) & rows["_history_sessions"].ge(int(config["min_history_sessions"]))
    fields = ["date", "code", "ret20"]
    output = []
    for tier, mask in conditions.items():
        selected = rows.loc[eligible & mask, fields].copy()
        selected["code"] = selected["code"].astype(str).str.zfill(4)
        selected["rule_id"] = RULE_ID
        selected["entry_tier"] = tier
        selected["rule_sha256"] = rule_sha256
        selected["decision_time_only"] = True
        selected["outcome_safe_rebuild"] = True
        selected = selected.rename(columns={"ret20": "_candidate_rank_ret20"})
        output.append(selected)
    return pd.concat(output, ignore_index=True)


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
    config["min_history_sessions"] = int(config["min_history_sessions"])
    config["max_candidates_per_day"] = int(config["max_candidates_per_day"])
    if config["min_history_rows"] < 1:
        raise ValueError("min_history_rows must be positive")
    if config["min_history_sessions"] < 1:
        raise ValueError("min_history_sessions must be positive")
    if config["max_candidates_per_day"] < 1:
        raise ValueError("max_candidates_per_day must be positive")
    for key, value in config.items():
        if key in {"min_history_rows", "min_history_sessions", "max_candidates_per_day"}:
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
