"""Chronological evaluation of one B1-derived, ridge-only JOB57R challenger."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.tw_g.g4_job57r import ChallengerConfig, choose_ridge_lambda, fit_challenger_fold, validate_single_challenger
from CODE.tw_g.g4_research import build_feature_frame, evaluate_event_warning, spearman_correlation
from CODE.tw_g.g4_safety import safety_band
from CODE.tw_g.red_event_registry import build_forward_labels
from CODE.tw_g.run_job52_g4_research import FEATURES, _fold_metrics, _hazard, _safety_from_hazard


TASK = "JOB57R-G-EXISTING-FOUNDATION-VALIDATION-TUNING-20260913"
STAMP = "20260913"
PRIMARY_YEARS = (2020, 2022, 2024)
CONTROL_YEAR = 2021
CHALLENGER = ChallengerConfig("B1R_RIDGE_LAMBDA", (1.0, 5.0, 20.0))


def _hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _finite_or_none(value: float) -> float | None:
    return float(value) if np.isfinite(value) else None


def _load(root: Path) -> tuple[pd.DataFrame, list[dict], dict[str, str]]:
    ledger_path = root / "DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/daily_g_ledger_2017_2025.csv"
    close_path = root / "DATA/derived/tw_g_job48/taiex_close_2017_2025.csv"
    event_path = root / "DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv"
    paths = (ledger_path, close_path, event_path, root / "CODE/tw_g/g4_research.py", root / "CODE/tw_g/g4_safety.py", root / "CODE/tw_g/run_job52_g4_research.py", root / "CODE/tw_g/engine.py")
    ledger = pd.read_csv(ledger_path)
    ledger["decision_date"] = pd.to_datetime(ledger["decision_date"])
    close = pd.read_csv(close_path)
    events = pd.read_csv(event_path).to_dict("records")
    features = build_feature_frame(ledger)
    labels = build_forward_labels(pd.to_datetime(close["observation_date"]), close["close"], horizons=(20, 60, 120))
    data = features.merge(labels[["observation_date", "forward_max_drawdown_20", "forward_max_drawdown_60", "forward_max_drawdown_120"]], left_on="decision_date", right_on="observation_date", how="left").drop(columns="observation_date")
    data = data.merge(ledger[["decision_date", "g_state"]], on="decision_date", how="left").sort_values("decision_date").set_index("decision_date")
    return data, events, {str(path.relative_to(root)): _hash(path) for path in paths}


def _scored_metrics(scored: pd.DataFrame, warnings: pd.Series, events: list[dict], candidate: str, year: int) -> tuple[list[dict], dict]:
    event_rows, metrics = _fold_metrics(scored, warnings, events, "B1", year)
    for row in event_rows:
        row["candidate"] = candidate
    metrics["candidate"] = candidate
    return event_rows, metrics


def challenger_input_frame(frame: pd.DataFrame) -> pd.DataFrame:
    """Project shared comparison data onto the frozen challenger interface."""
    projected = frame.loc[:, [*FEATURES, "forward_max_drawdown_20", "forward_max_drawdown_60", "forward_max_drawdown_120"]].reset_index()
    return projected.rename(columns={"forward_max_drawdown_20": "dd20", "forward_max_drawdown_60": "dd60", "forward_max_drawdown_120": "dd120"})


def _reentry_rows(warnings: pd.Series, events: list[dict], candidate: str, year: int) -> list[dict]:
    rows = []
    for event in events:
        if int(str(event["peak_date"])[:4]) != year or event["event_id"] not in {"E002", "E004", "E005"}:
            continue
        start = pd.Timestamp(event["trough_date"])
        after = warnings.loc[warnings.index >= start]
        lag = None
        for index in range(max(0, len(after) - 4)):
            if not after.iloc[index:index + 5].any():
                lag = int(index)
                break
        rows.append({"candidate": candidate, "event_id": event["event_id"], "fold_year": year, "trough_date": start.date().isoformat(), "five_session_safe_reentry_lag": lag})
    return rows


def _evaluate_b1(train: pd.DataFrame, test: pd.DataFrame, events: list[dict], year: int) -> tuple[pd.DataFrame, list[dict], dict]:
    train_h, test_h = _hazard(train, test, "B1")
    _, safety, threshold = _safety_from_hazard(train_h, test_h)
    scored = test.copy()
    scored["safety_score"] = np.clip(safety, 0, 100)
    scored["band"] = scored["safety_score"].map(safety_band)
    scored["warning_threshold"] = threshold
    warnings = scored["safety_score"] <= threshold
    events_out, metrics = _scored_metrics(scored, warnings, events, "JOB52_B1", year)
    metrics["ridge_lambda"] = 5.0
    return scored, events_out, metrics


def _evaluate_challenger(train: pd.DataFrame, test: pd.DataFrame, events: list[dict], year: int) -> tuple[pd.DataFrame, list[dict], dict]:
    train_frame, test_frame = challenger_input_frame(train), challenger_input_frame(test)
    ridge_lambda = choose_ridge_lambda(train_frame, FEATURES, CHALLENGER)
    fitted = fit_challenger_fold(train_frame, test_frame, FEATURES, CHALLENGER, ridge_lambda)
    scored = test.copy()
    scored["safety_score"] = fitted["test_safety"]
    scored["band"] = scored["safety_score"].map(safety_band)
    scored["warning_threshold"] = fitted["warning_threshold"]
    warnings = scored["safety_score"] <= fitted["warning_threshold"]
    events_out, metrics = _scored_metrics(scored, warnings, events, CHALLENGER.candidate_id, year)
    metrics["ridge_lambda"] = ridge_lambda
    metrics["coefficient_sha256"] = sha256(np.asarray(fitted["weights"], dtype=float).tobytes()).hexdigest()
    return scored, events_out, metrics


def _evaluate_twg3(test: pd.DataFrame, events: list[dict], year: int) -> tuple[pd.DataFrame, list[dict], dict]:
    scores = {"G": 100.0, "Y": 70.0, "O": 50.0, "R": 20.0}
    scored = test.copy()
    scored["safety_score"] = scored["g_state"].map(scores)
    scored["band"] = scored["g_state"]
    scored["warning_threshold"] = 20.0
    warnings = scored["safety_score"].le(20.0).fillna(False)
    events_out, metrics = _scored_metrics(scored, warnings, events, "TWG3", year)
    return scored, events_out, metrics


def _aggregate(folds: pd.DataFrame, events: pd.DataFrame, candidate: str) -> dict:
    subset = folds[(folds.candidate == candidate) & (folds.fold_year.isin(PRIMARY_YEARS))]
    event_subset = events[events.candidate == candidate]
    hits = int(event_subset.primary_hit.sum()) if not event_subset.empty else 0
    total = int(len(event_subset))
    return {"candidate": candidate, "primary_hits": hits, "primary_events": total, "primary_recall": hits / total if total else None, "calm_warning_rate": _finite_or_none(subset.calm_warning_rate.mean()), "dd20_spearman": _finite_or_none(subset.dd20_spearman.mean()), "dd60_spearman": _finite_or_none(subset.dd60_spearman.mean()), "dd120_spearman": _finite_or_none(subset.dd120_spearman.mean()), "max_event_hit_share": _finite_or_none(event_subset.groupby("event_id").primary_hit.mean().max()) if not event_subset.empty else None, "year_hit_count": int((subset.primary_hits > 0).sum())}


def run(root: Path) -> dict:
    validate_single_challenger([CHALLENGER])
    data, events, hashes = _load(root)
    all_folds, all_events, all_reentry = [], [], []
    for year in PRIMARY_YEARS + (CONTROL_YEAR,):
        train, test = data.loc[data.index.year < year].copy(), data.loc[data.index.year == year].copy()
        for evaluator in (_evaluate_twg3, _evaluate_b1, _evaluate_challenger):
            if evaluator is _evaluate_twg3:
                scored, event_rows, metrics = evaluator(test, events, year)
            else:
                scored, event_rows, metrics = evaluator(train, test, events, year)
            warnings = scored["safety_score"].le(float(scored["warning_threshold"].iloc[0])).fillna(False)
            all_folds.append(metrics)
            all_events.extend(event_rows)
            all_reentry.extend(_reentry_rows(warnings, events, metrics["candidate"], year))
    folds, event_matrix, reentry = pd.DataFrame(all_folds), pd.DataFrame(all_events), pd.DataFrame(all_reentry)
    result_dir = root / "RESULTS"
    result_dir.mkdir(exist_ok=True)
    folds.to_csv(result_dir / f"JOB57R_G_FOLD_COMPARISON_{STAMP}.csv", index=False)
    event_matrix.to_csv(result_dir / f"JOB57R_G_EVENT_COMPARISON_{STAMP}.csv", index=False)
    reentry.to_csv(result_dir / f"JOB57R_G_REENTRY_COMPARISON_{STAMP}.csv", index=False)
    summary = [_aggregate(folds, event_matrix, candidate) for candidate in ("TWG3", "JOB52_B1", CHALLENGER.candidate_id)]
    challenger = next(row for row in summary if row["candidate"] == CHALLENGER.candidate_id)
    b1 = next(row for row in summary if row["candidate"] == "JOB52_B1")
    ready = challenger["primary_recall"] >= b1["primary_recall"] and challenger["calm_warning_rate"] <= b1["calm_warning_rate"] and min(challenger[key] for key in ("dd20_spearman", "dd60_spearman", "dd120_spearman")) > 0 and challenger["year_hit_count"] >= 2
    return {"task_id": TASK, "challenger": {"id": CHALLENGER.candidate_id, "frozen_axis": "ridge_lambda_only", "ridge_lambda_grid": list(CHALLENGER.ridge_lambda_grid), "warning_quantile": CHALLENGER.warning_quantile}, "input_hashes": hashes, "folds": {"primary": list(PRIMARY_YEARS), "control": CONTROL_YEAR}, "comparison": summary, "reentry_rows": len(reentry), "recommendation": "G_EXISTING_FOUNDATION_CHALLENGER_READY_FOR_ROBUSTNESS" if ready else "TWG3_REMAINS_BEST_AVAILABLE", "research_only": True, "uses_2026": False, "engine_changed": False}


if __name__ == "__main__":
    outcome = run(Path(__file__).resolve().parents[2])
    destination = Path(__file__).resolve().parents[2] / f"RESULTS/JOB57R_G_EXISTING_FOUNDATION_SUMMARY_{STAMP}.json"
    destination.write_text(json.dumps(outcome, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(outcome, sort_keys=True))
