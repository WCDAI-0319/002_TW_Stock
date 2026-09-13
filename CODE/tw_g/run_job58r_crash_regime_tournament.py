"""Run the fixed JOB58R crash-regime candidate tournament.

This is research-only.  It neither imports nor alters the canonical engine.
"""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.tw_g.g4_job58r import (
    CANDIDATE_ROSTER,
    STATE_ORDER,
    build_causal_candidate_inputs,
    build_shock_control_registry,
    frozen_policy_contract,
    score_policy,
)
from CODE.tw_g.g4_research import spearman_correlation
from CODE.tw_g.red_event_registry import build_forward_labels


TASK = "JOB58R-G-CRASH-REGIME-CANDIDATE-TOURNAMENT-20260913"
STAMP = "20260913"
PRIMARY_EVENT_IDS = ("E002", "E004", "E005")
EVENT_LEVELS = ("YELLOW", "ORANGE", "RED")


def _hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _strict_jsonable(value):
    """Convert pandas/numpy missing metric values to explicit JSON nulls."""
    if isinstance(value, dict):
        return {str(key): _strict_jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_strict_jsonable(item) for item in value]
    if isinstance(value, (float, np.floating)):
        return float(value) if np.isfinite(value) else None
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.bool_):
        return bool(value)
    return value


def _json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(_strict_jsonable(value), indent=2, allow_nan=False) + "\n", encoding="utf-8")


def _finite(value: float | int | None) -> float | int | None:
    return float(value) if value is not None and np.isfinite(value) else None


def _labels_for_evaluation(labels: pd.DataFrame) -> pd.DataFrame:
    """Project ex-post labels onto the shared date key after policy scoring."""
    required = {"observation_date", "forward_max_drawdown_20", "forward_max_drawdown_60", "forward_max_drawdown_120"}
    if missing := required - set(labels.columns):
        raise ValueError(f"forward label schema missing: {sorted(missing)}")
    return labels.loc[:, sorted(required)].rename(columns={"observation_date": "decision_date"})


def _event_window(frame: pd.DataFrame, event: dict) -> pd.DataFrame:
    peak, trough = pd.Timestamp(event["peak_date"]), pd.Timestamp(event["trough_date"])
    start, end = peak - pd.offsets.BDay(60), trough + pd.offsets.BDay(60)
    dates = pd.to_datetime(frame["decision_date"])
    return frame.loc[(dates >= start) & (dates <= end)].copy()


def _drawdown_band(first: pd.Timestamp, peak: pd.Timestamp, closes: pd.Series) -> tuple[float, str]:
    drawdown = float(closes.loc[first] / closes.loc[peak] - 1.0)
    if first < peak:
        return drawdown, "pre-peak"
    if drawdown >= -0.05:
        return drawdown, "0..-5%"
    if drawdown >= -0.10:
        return drawdown, "-5..-10%"
    return drawdown, "below -10%"


def event_timing_rows(states: pd.DataFrame, closes: pd.Series, events: list[dict], candidate: str) -> list[dict]:
    """Use peak/trough only after scoring to describe first actual state entry."""
    scored = states.copy().sort_values("decision_date")
    scored["decision_date"] = pd.to_datetime(scored["decision_date"])
    closes = pd.Series(closes, copy=True)
    closes.index = pd.to_datetime(closes.index)
    rows = []
    for event in events:
        if event["severity"] not in {"MAJOR_15_20", "SEVERE_20_PLUS"}:
            continue
        peak = pd.Timestamp(event["peak_date"])
        window = _event_window(scored, event)
        for level in EVENT_LEVELS:
            entry = window.loc[(window["state"] == level) & (window["state"].shift().ne(level))]
            first = pd.Timestamp(entry.iloc[0]["decision_date"]) if not entry.empty else None
            if first is None:
                sessions, drawdown, band = None, None, None
            else:
                sessions = int(closes.index.get_loc(first) - closes.index.get_loc(peak))
                drawdown, band = _drawdown_band(first, peak, closes)
            rows.append({
                "candidate": candidate, "event_id": event["event_id"], "severity": event["severity"],
                "peak_date": peak.date().isoformat(), "state_level": level,
                "first_date": first.date().isoformat() if first is not None else None,
                "sessions_from_peak": sessions, "drawdown_at_first_state": _finite(drawdown),
                "red_drawdown_band": band if level == "RED" else None,
                "prepeak_bonus": bool(first is not None and first < peak),
            })
    return rows


def _twg3_states(ledger: pd.DataFrame) -> pd.DataFrame:
    aliases = {"G": "GREEN", "Y": "YELLOW", "O": "ORANGE", "R": "RED", "GREEN": "GREEN", "YELLOW": "YELLOW", "ORANGE": "ORANGE", "RED": "RED"}
    result = ledger.loc[:, ["decision_date", "g_state"]].copy()
    result["state"] = result.pop("g_state").map(aliases)
    result["state_severity"] = result["state"].map(STATE_ORDER)
    return result


def _control_rows(states: pd.DataFrame, controls: pd.DataFrame, candidate: str) -> list[dict]:
    rows = []
    dates = pd.to_datetime(states["decision_date"])
    for control in controls.to_dict("records"):
        peak, trough, recovery = (pd.Timestamp(control[key]) for key in ("peak_date", "trough_date", "recovery_date"))
        sample = states.loc[(dates >= peak) & (dates <= recovery)].copy()
        severity = sample["state"].map(STATE_ORDER)
        after_trough = sample.loc[pd.to_datetime(sample["decision_date"]) >= trough]
        green = after_trough.loc[after_trough["state"] == "GREEN"]
        normalized = int((pd.Timestamp(green.iloc[0]["decision_date"]) - trough).days) if not green.empty else None
        rows.append({
            "candidate": candidate, "control_id": control["control_id"], "peak_date": control["peak_date"],
            "max_drawdown": float(control["max_drawdown"]), "yellow_triggered": bool((severity >= 1).any()),
            "orange_triggered": bool((severity >= 2).any()), "red_triggered": bool((severity >= 3).any()),
            "red_days": int((severity == 3).sum()), "calendar_days_to_normalize": normalized,
        })
    return rows


def _calm_red_rate(states: pd.DataFrame, events: list[dict]) -> float:
    dates = pd.to_datetime(states["decision_date"])
    crash_window = pd.Series(False, index=states.index)
    for event in events:
        if event["severity"] not in {"MAJOR_15_20", "SEVERE_20_PLUS"}:
            continue
        peak = pd.Timestamp(event["peak_date"])
        recovery = pd.Timestamp(event["recovery_date"]) if pd.notna(event.get("recovery_date")) else pd.Timestamp(event["trough_date"]) + pd.offsets.BDay(60)
        crash_window |= (dates >= peak - pd.offsets.BDay(20)) & (dates <= recovery + pd.offsets.BDay(20))
    calm = states.loc[~crash_window]
    return float((calm["state"] == "RED").mean()) if len(calm) else float("nan")


def _red_exit_lag(states: pd.DataFrame, events: list[dict]) -> float | None:
    dates = pd.to_datetime(states["decision_date"])
    lags = []
    for event in events:
        if event["event_id"] not in PRIMARY_EVENT_IDS:
            continue
        trough = pd.Timestamp(event["trough_date"])
        sample = states.loc[dates >= trough]
        non_red = sample.loc[sample["state"] != "RED"]
        if not non_red.empty:
            prior_red = states.loc[(dates <= trough) & (states["state"] == "RED")]
            if not prior_red.empty:
                lags.append(int((pd.Timestamp(non_red.iloc[0]["decision_date"]) - trough).days))
    return _finite(np.mean(lags)) if lags else None


def _flicker_count(states: pd.DataFrame) -> int:
    red = (states["state"] == "RED").astype(int)
    group = red.ne(red.shift()).cumsum()
    return int(sum((chunk.iloc[0] == 1 and len(chunk) == 1) for _, chunk in red.groupby(group)))


def _candidate_summary(candidate: str, states: pd.DataFrame, event_rows: pd.DataFrame, control_rows: pd.DataFrame, labels: pd.DataFrame, events: list[dict]) -> dict:
    primary = event_rows.loc[(event_rows["event_id"].isin(PRIMARY_EVENT_IDS)) & (event_rows["state_level"] == "RED")]
    red_hits = primary["first_date"].notna()
    merged = states.merge(labels, on="decision_date", how="left")
    association = {}
    for horizon in (20, 60, 120):
        association[f"dd{horizon}_ordinal_risk_spearman"] = _finite(-spearman_correlation(merged["state_severity"], merged[f"forward_max_drawdown_{horizon}"]))
    controls = control_rows.loc[control_rows["candidate"] == candidate]
    return {
        "candidate": candidate,
        "primary_red_hits": int(red_hits.sum()), "primary_red_events": int(len(primary)),
        "primary_red_recall": _finite(red_hits.mean()) if len(primary) else None,
        "median_red_sessions_from_peak": _finite(primary.loc[red_hits, "sessions_from_peak"].median()) if red_hits.any() else None,
        "prepeak_red_bonus_events": int(primary.loc[red_hits, "prepeak_bonus"].sum()),
        "calm_red_rate": _finite(_calm_red_rate(states, events)),
        "shock_red_trigger_rate": _finite(controls["red_triggered"].mean()) if len(controls) else None,
        "shock_red_days_mean": _finite(controls["red_days"].mean()) if len(controls) else None,
        "shock_normalize_days_mean": _finite(controls["calendar_days_to_normalize"].mean()) if len(controls) else None,
        "red_exit_lag_days": _red_exit_lag(states, events),
        "state_transitions_per_100": _finite(100 * states["state"].ne(states["state"].shift()).sum() / len(states)),
        "one_day_red_flickers": _flicker_count(states),
        **association,
    }


def _pareto(comparison: pd.DataFrame) -> pd.DataFrame:
    maximized = ("primary_red_recall", "dd20_ordinal_risk_spearman", "dd60_ordinal_risk_spearman", "dd120_ordinal_risk_spearman")
    minimized = ("median_red_sessions_from_peak", "calm_red_rate", "shock_red_days_mean", "red_exit_lag_days")
    result = comparison.copy()
    result["pareto_dominated_by"] = ""
    for index, row in result.iterrows():
        dominated_by = []
        for other_index, other in result.iterrows():
            if index == other_index:
                continue
            ge = all((other[key] if pd.notna(other[key]) else -np.inf) >= (row[key] if pd.notna(row[key]) else -np.inf) for key in maximized)
            le = all((other[key] if pd.notna(other[key]) else np.inf) <= (row[key] if pd.notna(row[key]) else np.inf) for key in minimized)
            strict = any((other[key] if pd.notna(other[key]) else -np.inf) > (row[key] if pd.notna(row[key]) else -np.inf) for key in maximized) or any((other[key] if pd.notna(other[key]) else np.inf) < (row[key] if pd.notna(row[key]) else np.inf) for key in minimized)
            if ge and le and strict:
                dominated_by.append(other["candidate"])
        result.at[index, "pareto_dominated_by"] = ",".join(dominated_by)
    result["pareto_non_dominated"] = result["pareto_dominated_by"].eq("")
    result["credible"] = (result["primary_red_hits"] >= 2) & (result["calm_red_rate"].fillna(1.0) <= 0.35) & result["dd20_ordinal_risk_spearman"].notna()
    return result


def _loeo(event_rows: pd.DataFrame) -> pd.DataFrame:
    primary = event_rows.loc[(event_rows["event_id"].isin(PRIMARY_EVENT_IDS)) & (event_rows["state_level"] == "RED")]
    rows = []
    for candidate in primary["candidate"].unique():
        for omitted in PRIMARY_EVENT_IDS:
            kept = primary.loc[(primary["candidate"] == candidate) & (primary["event_id"] != omitted)]
            rows.append({"candidate": candidate, "omitted_event": omitted, "red_hits": int(kept["first_date"].notna().sum()), "events": int(len(kept)), "red_recall": _finite(kept["first_date"].notna().mean()) if len(kept) else None})
    return pd.DataFrame(rows)


def run(root: Path) -> dict:
    ledger_path = root / "DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/daily_g_ledger_2017_2025.csv"
    close_path = root / "DATA/derived/tw_g_job48/taiex_close_2017_2025.csv"
    event_path = root / "DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv"
    engine_path = root / "CODE/tw_g/engine.py"
    result_dir = root / "RESULTS"
    result_dir.mkdir(exist_ok=True)
    ledger = pd.read_csv(ledger_path, parse_dates=["decision_date"])
    close_frame = pd.read_csv(close_path, parse_dates=["observation_date"])
    events = pd.read_csv(event_path).to_dict("records")
    close_series = close_frame.set_index("observation_date")["close"].astype(float)
    source_hashes = {str(path.relative_to(root)): _hash(path) for path in (ledger_path, close_path, event_path, engine_path, root / "CODE/tw_g/g4_research.py", root / "CODE/tw_g/g4_safety.py")}
    contract = {"task_id": TASK, "stage": "FROZEN_BEFORE_SCORING", "period": "2017-01-01..2025-12-31", "uses_2026": False, "engine_sha256": source_hashes[str(engine_path.relative_to(root))], "source_hashes": source_hashes, "policy": frozen_policy_contract(), "benchmark": "TWG3 immutable state output used only as benchmark"}
    contract["contract_sha256"] = sha256(json.dumps(contract, sort_keys=True).encode()).hexdigest()
    _json(result_dir / f"JOB58R_G_CANDIDATE_TOURNAMENT_CONTRACT_{STAMP}.json", contract)
    controls = build_shock_control_registry(close_series, events)
    controls.to_csv(result_dir / f"JOB58R_G_SHOCK_CONTROL_REGISTRY_{STAMP}.csv", index=False)
    inputs = build_causal_candidate_inputs(ledger, close_frame)
    labels = _labels_for_evaluation(build_forward_labels(close_frame["observation_date"], close_frame["close"], horizons=(20, 60, 120)))
    all_states = {"TWG3": _twg3_states(ledger)}
    for candidate, profile in CANDIDATE_ROSTER.items():
        all_states[candidate] = score_policy(inputs, profile)
    event_records, control_records, summaries = [], [], []
    for candidate, states in all_states.items():
        event_records.extend(event_timing_rows(states, close_series, events, candidate))
        control_records.extend(_control_rows(states, controls, candidate))
    event_df, control_df = pd.DataFrame(event_records), pd.DataFrame(control_records)
    for candidate, states in all_states.items():
        summaries.append(_candidate_summary(candidate, states, event_df.loc[event_df["candidate"] == candidate], control_df, labels, events))
    comparison = _pareto(pd.DataFrame(summaries))
    loeo = _loeo(event_df)
    event_df.to_csv(result_dir / f"JOB58R_G_EVENT_TIMING_{STAMP}.csv", index=False)
    control_df.to_csv(result_dir / f"JOB58R_G_SHOCK_CONTROL_{STAMP}.csv", index=False)
    comparison.to_csv(result_dir / f"JOB58R_G_CANDIDATE_COMPARISON_{STAMP}.csv", index=False)
    loeo.to_csv(result_dir / f"JOB58R_G_LOEO_{STAMP}.csv", index=False)
    shortlist = comparison.loc[comparison["pareto_non_dominated"] & comparison["credible"], "candidate"].tolist()
    recommendation = "G_TOURNAMENT_READY_FOR_USER_SELECTION" if len(shortlist) >= 2 else "G_TOURNAMENT_NO_CREDIBLE_ALTERNATIVE"
    summary = {"task_id": TASK, "terminal_recommendation": recommendation, "research_only": True, "model_promoted": False, "uses_2026": False, "engine_changed": False, "contract_sha256": contract["contract_sha256"], "shock_control_count": int(len(controls)), "candidate_rows": comparison.to_dict("records"), "pareto_credible_non_dominated": shortlist, "user_choice_required": recommendation == "G_TOURNAMENT_READY_FOR_USER_SELECTION", "macro_fundamental_context": "not used: no existing causal, date-aligned frozen interface was available; missing data was not treated as healthy"}
    _json(result_dir / f"JOB58R_G_TOURNAMENT_SUMMARY_{STAMP}.json", summary)
    return summary


if __name__ == "__main__":
    print(json.dumps(_strict_jsonable(run(Path(__file__).resolve().parents[2])), sort_keys=True, allow_nan=False))
