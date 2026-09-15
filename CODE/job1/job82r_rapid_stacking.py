"""Deterministic, research-only primitives for JOB82R denominator and stacking work."""

from __future__ import annotations

import pandas as pd

from CODE.job1.job78r_tier_contract import resonance_links


def build_global_evaluable_universe(features: pd.DataFrame, labels: pd.DataFrame, d93: pd.DataFrame) -> pd.DataFrame:
    """Materialize feature-ready, CA-clean native labels before frozen D93 selection."""
    required_features = {"date", "code", "ca_quarantine_clean"}
    required_labels = {"date", "code", "native_label_eligible", "label_hit_30pct_10bd"}
    for name, frame, required in (("features", features, required_features), ("labels", labels, required_labels), ("d93", d93, {"date", "code"})):
        missing = sorted(required - set(frame.columns))
        if missing:
            raise ValueError(f"{name} missing columns: {missing}")
    def prepare(frame: pd.DataFrame) -> pd.DataFrame:
        result = frame.copy()
        result["date"] = pd.to_datetime(result["date"], errors="raise").dt.normalize()
        result["code"] = result["code"].astype(str).str.zfill(4)
        if result.date.dt.year.gt(2025).any():
            raise ValueError("2026 and later rows are sealed from JOB82R")
        return result
    feature_rows, label_rows, parent = prepare(features), prepare(labels), prepare(d93)
    if feature_rows.duplicated(["date", "code"]).any() or label_rows.duplicated(["date", "code"]).any() or parent.duplicated(["date", "code"]).any():
        raise ValueError("JOB82R denominator inputs require unique date/code keys")
    universe = feature_rows[["date", "code", "ca_quarantine_clean"]].merge(
        label_rows[["date", "code", "native_label_eligible", "label_hit_30pct_10bd"]],
        on=["date", "code"], how="inner", validate="one_to_one"
    )
    universe = universe.loc[universe.ca_quarantine_clean.fillna(False).astype(bool) & universe.native_label_eligible.fillna(False).astype(bool)].copy()
    keys = pd.MultiIndex.from_frame(parent[["date", "code"]])
    universe["d93_member"] = pd.MultiIndex.from_frame(universe[["date", "code"]]).isin(keys)
    if not keys.isin(pd.MultiIndex.from_frame(universe[["date", "code"]])).all():
        raise ValueError("frozen D93 member is not feature/CA/native-evaluable in global universe")
    universe["positive"] = universe.label_hit_30pct_10bd.fillna(False).astype(bool)
    return universe[["date", "code", "positive", "d93_member"]].sort_values(["date", "code"], ignore_index=True)


def causal_stack_links(m50: pd.DataFrame, rapid: pd.DataFrame, sessions: pd.DatetimeIndex, *, family: str, window_sessions: int) -> pd.DataFrame:
    """Create causal frozen-membership links; no family can act before both required events."""
    if family not in {"SAME_DAY_CONFIRMATION", "M50_ANCHORED_RAPID_RECENT", "RAPID_ANCHORED_M50_RECENT", "PAIR_COMPLETION"}:
        raise ValueError(f"unsupported causal stack family: {family}")
    if window_sessions not in {0, 1, 3}:
        raise ValueError("JOB82R permits only 0, 1, or 3 session windows")
    links = resonance_links(m50, rapid, sessions, window_sessions=window_sessions)
    if family == "SAME_DAY_CONFIRMATION":
        links = links.loc[links.session_distance.eq(0)].copy()
        links["stack_signal_date"] = links.left_date
        links["anchor_lane"] = "SAME_DAY"
    elif family == "M50_ANCHORED_RAPID_RECENT":
        links = links.loc[links.session_distance.le(0)].copy()
        links["stack_signal_date"] = links.left_date
        links["anchor_lane"] = "MONSTER50"
    elif family == "RAPID_ANCHORED_M50_RECENT":
        links = links.loc[links.session_distance.ge(0)].copy()
        links["stack_signal_date"] = links.right_date
        links["anchor_lane"] = "RAPID20"
    else:
        links = links.copy()
        links["stack_signal_date"] = links[["left_date", "right_date"]].max(axis=1)
        links["anchor_lane"] = "SAME_DAY"
        links.loc[links.left_date.gt(links.right_date), "anchor_lane"] = "MONSTER50"
        links.loc[links.right_date.gt(links.left_date), "anchor_lane"] = "RAPID20"
    links = links.rename(columns={"left_date": "m50_signal_date", "right_date": "rapid_signal_date"})
    links["session_gap"] = links["session_distance"].abs()
    result = links[["code", "m50_signal_date", "rapid_signal_date", "stack_signal_date", "anchor_lane", "session_gap"]].copy()
    return result.sort_values(["code", "stack_signal_date", "session_gap", "m50_signal_date", "rapid_signal_date"], kind="mergesort").drop_duplicates(["code", "stack_signal_date", "anchor_lane"], keep="first").reset_index(drop=True)
