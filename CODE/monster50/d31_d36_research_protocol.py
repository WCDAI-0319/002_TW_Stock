"""Frozen, outcome-independent Monster50 D31/D36 research candidate stream."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd


PROTOCOL_ID = "M50-R2-D31D36-RESEARCH-PROTOCOL-V1"
SOURCE_PIT_STATUS = "PIT_PROXY_RESEARCH_ONLY"
RESEARCH_OUTPUT_LABEL = (
    "RESEARCH_ONLY — PIT_PROXY_RESEARCH_ONLY — CA_CENSORED — "
    "OUTCOME_INDEPENDENT_CANDIDATE_STREAM"
)
REQUIRED_COLUMNS = {
    "date",
    "code",
    "industry_rs20",
    "stock_vs_ind20",
    "vol20",
    "ret60",
    "vol5_20",
    "ret20",
    "decision_time_only",
}
DEFAULT_PROTOCOL = {
    "min_history_rows": 252,
    "min_history_sessions": 252,
    "max_candidates_per_day": 5,
    "strong_industry_rs20_quantile": 0.75,
    "strong_stock_vs_ind20_quantile": 0.75,
    "strong_vol20_quantile": 0.50,
    "weak_ret60_quantile": 0.50,
    "weak_ret20_quantile": 0.50,
    "weak_vol5_20_quantile": 0.50,
}
_INTEGER_PROTOCOL_FIELDS = {"min_history_rows", "min_history_sessions", "max_candidates_per_day"}
_TIER_PRECEDENCE = {"STRONG_RESEARCH": 0, "WEAK_RESEARCH": 1}


def protocol_identity(protocol: dict[str, object]) -> dict[str, object]:
    """Return the frozen protocol's canonical identity and configuration."""
    config = _validate_protocol(protocol)
    raw = json.dumps(config, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return {
        "protocol_id": PROTOCOL_ID,
        "protocol_sha256": hashlib.sha256(raw).hexdigest(),
        "protocol": config,
        "research_output_label": RESEARCH_OUTPUT_LABEL,
        "source_pit_status": SOURCE_PIT_STATUS,
    }


def generate_research_candidates(snapshot: pd.DataFrame, protocol: dict[str, object]) -> pd.DataFrame:
    """Generate a deterministic stream without outcomes or CA-path knowledge."""
    _validate_snapshot(snapshot)
    identity = protocol_identity(protocol)
    config = identity["protocol"]
    rows = snapshot.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    rows = rows.sort_values(["date", "code"], ignore_index=True)
    rows = _attach_strictly_prior_thresholds(rows, config)
    eligible = rows["_history_rows"].ge(config["min_history_rows"]) & rows["_history_sessions"].ge(config["min_history_sessions"])
    strong = (
        rows["industry_rs20"].ge(rows["_threshold_strong_industry_rs20_quantile"])
        & rows["stock_vs_ind20"].ge(rows["_threshold_strong_stock_vs_ind20_quantile"])
        & rows["vol20"].le(rows["_threshold_strong_vol20_quantile"])
    )
    weak = (
        rows["ret60"].ge(rows["_threshold_weak_ret60_quantile"])
        & rows["ret20"].ge(rows["_threshold_weak_ret20_quantile"])
        & rows["vol5_20"].ge(rows["_threshold_weak_vol5_20_quantile"])
    )

    selected = pd.concat(
        [
            _tier_rows(rows.loc[eligible & strong], "STRONG_RESEARCH", identity),
            _tier_rows(rows.loc[eligible & weak], "WEAK_RESEARCH", identity),
        ],
        ignore_index=True,
    )
    if selected.empty:
        return _empty_output()

    selected["_tier_precedence"] = selected["entry_tier"].map(_TIER_PRECEDENCE)
    return (
        selected.sort_values(["date", "code", "_tier_precedence"])
        .drop_duplicates(["date", "code"], keep="first")
        .sort_values(["date", "_tier_precedence", "code"])
        .groupby("date", sort=False, group_keys=False)
        .head(config["max_candidates_per_day"])
        .drop(columns=["_tier_precedence"])
        .reset_index(drop=True)
    )


def apply_ca_censoring_to_frozen_paths(
    candidates: pd.DataFrame,
    paths: pd.DataFrame,
    source_missing_events: pd.DataFrame,
) -> dict[str, object]:
    """Exclude missing-term CA crossings after, never during, candidate generation."""
    _require_columns(candidates, {"date", "code", "entry_tier"}, "candidate")
    _require_columns(paths, {"signal_date", "code", "entry_date", "horizon_end"}, "path")
    _require_columns(source_missing_events, {"event_date", "code", "event_accounting_status"}, "source-missing event")

    frozen = candidates.copy()
    frozen["date"] = pd.to_datetime(frozen["date"], errors="raise")
    frozen["code"] = frozen["code"].astype(str).str.zfill(4)
    _validate_development_dates(frozen["date"], "candidate")

    windows = paths.copy()
    for column in ("signal_date", "entry_date", "horizon_end"):
        windows[column] = pd.to_datetime(windows[column], errors="raise")
        _validate_development_dates(windows[column], "path")
    windows["code"] = windows["code"].astype(str).str.zfill(4)
    joined = frozen.merge(
        windows,
        left_on=["date", "code"],
        right_on=["signal_date", "code"],
        how="left",
        validate="one_to_one",
    )
    if joined[["entry_date", "horizon_end"]].isna().any().any():
        raise ValueError("every frozen candidate requires one post-freeze evaluation path")

    events = source_missing_events.loc[
        source_missing_events["event_accounting_status"].eq("CA_SOURCE_MISSING_FAIL_CLOSED"),
        ["event_date", "code"],
    ].copy()
    events["event_date"] = pd.to_datetime(events["event_date"], errors="raise")
    _validate_development_dates(events["event_date"], "source-missing event")
    events["code"] = events["code"].astype(str).str.zfill(4)

    crossings = joined.reset_index(names="_candidate_index").merge(events, on="code", how="left")
    strict = crossings["event_date"].gt(crossings["entry_date"]) & crossings["event_date"].le(crossings["horizon_end"])
    censored_indices = set(crossings.loc[strict, "_candidate_index"].astype(int))
    evaluated = joined.copy()
    evaluated["ca_evaluation_status"] = "CA_NO_EVENT_PATH"
    if censored_indices:
        evaluated.loc[sorted(censored_indices), "ca_evaluation_status"] = "CA_SOURCE_MISSING_FAIL_CLOSED"
    admissible = evaluated.loc[evaluated["ca_evaluation_status"].eq("CA_NO_EVENT_PATH")].reset_index(drop=True)
    excluded = evaluated.loc[evaluated["ca_evaluation_status"].eq("CA_SOURCE_MISSING_FAIL_CLOSED")].reset_index(drop=True)
    return {
        "admissible": admissible,
        "excluded": excluded,
        "admissible_count": int(len(admissible)),
        "excluded_count": int(len(excluded)),
        "research_output_label": RESEARCH_OUTPUT_LABEL,
    }


def _tier_rows(rows: pd.DataFrame, tier: str, identity: dict[str, object]) -> pd.DataFrame:
    result = rows.loc[:, ["date", "code"]].copy()
    result["protocol_id"] = identity["protocol_id"]
    result["protocol_sha256"] = identity["protocol_sha256"]
    result["entry_tier"] = tier
    result["decision_time_only"] = True
    result["source_pit_status"] = SOURCE_PIT_STATUS
    result["research_output_label"] = RESEARCH_OUTPUT_LABEL
    return result


def _attach_strictly_prior_thresholds(rows: pd.DataFrame, config: dict[str, float | int]) -> pd.DataFrame:
    result = rows.copy()
    first_on_date = ~result["date"].duplicated()
    result["_history_rows"] = pd.Series(range(len(result)), index=result.index).where(first_on_date).ffill().fillna(0).astype(int)
    result["_history_sessions"] = pd.factorize(result["date"])[0]
    for key, feature in {
        "strong_industry_rs20_quantile": "industry_rs20",
        "strong_stock_vs_ind20_quantile": "stock_vs_ind20",
        "strong_vol20_quantile": "vol20",
        "weak_ret60_quantile": "ret60",
        "weak_ret20_quantile": "ret20",
        "weak_vol5_20_quantile": "vol5_20",
    }.items():
        prior = result[feature].expanding(min_periods=1).quantile(float(config[key])).shift(1)
        result[f"_threshold_{key}"] = prior.where(first_on_date).ffill()
    return result


def _validate_snapshot(snapshot: pd.DataFrame) -> None:
    missing = sorted(REQUIRED_COLUMNS - set(snapshot.columns))
    unexpected = sorted(set(snapshot.columns) - REQUIRED_COLUMNS)
    if missing or unexpected:
        raise ValueError(f"forbidden or unexpected snapshot columns; missing={missing}, unexpected={unexpected}")
    if not snapshot["decision_time_only"].fillna(False).astype(bool).all():
        raise ValueError("snapshot lacks decision-time attestation")
    dates = pd.to_datetime(snapshot["date"], errors="raise")
    _validate_development_dates(dates, "snapshot")
    for field in REQUIRED_COLUMNS - {"date", "code", "decision_time_only"}:
        values = pd.to_numeric(snapshot[field], errors="raise")
        if not np.isfinite(values).all():
            raise ValueError(f"snapshot feature is not finite: {field}")


def _validate_protocol(protocol: dict[str, object]) -> dict[str, float | int]:
    unknown = sorted(set(protocol) - set(DEFAULT_PROTOCOL))
    if unknown:
        raise ValueError(f"unsupported research protocol keys: {unknown}")
    config: dict[str, float | int] = {**DEFAULT_PROTOCOL, **protocol}
    for key in _INTEGER_PROTOCOL_FIELDS:
        config[key] = int(config[key])
        if config[key] < 1:
            raise ValueError(f"{key} must be positive")
    for key, value in config.items():
        if key in _INTEGER_PROTOCOL_FIELDS:
            continue
        config[key] = float(value)
        if not 0.0 <= config[key] <= 1.0:
            raise ValueError(f"{key} must be a quantile between zero and one")
    return config


def _validate_development_dates(dates: pd.Series, label: str) -> None:
    if dates.dt.year.lt(2017).any() or dates.dt.year.gt(2025).any():
        raise ValueError(f"2026 and out-of-range {label} rows are sealed from this protocol")


def _require_columns(frame: pd.DataFrame, required: set[str], label: str) -> None:
    missing = sorted(required - set(frame.columns))
    if missing:
        raise ValueError(f"{label} rows missing columns: {missing}")


def _empty_output() -> pd.DataFrame:
    return pd.DataFrame(
        columns=[
            "date", "code", "protocol_id", "protocol_sha256", "entry_tier",
            "decision_time_only", "source_pit_status", "research_output_label",
        ]
    )
