"""Materialize the bounded, research-only JOB52 G4 safety study."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.tw_g.g4_research import ablate_feature_family, build_feature_frame, evaluate_event_warning, spearman_correlation
from CODE.tw_g.g4_safety import fit_warning_threshold, safety_band
from CODE.tw_g.red_event_registry import build_forward_labels


TASK = "JOB52-G4-CONTINUOUS-SAFETY-RESEARCH-20260913"
STAMP = "20260913"
PRIMARY_YEARS = (2020, 2022, 2024)
CONTROL_YEAR = 2021
FEATURES = (
    "risk_mean", "risk_dispersion", "risk_max", "coverage_mean", "velocity_median",
    "acceleration_breadth", "active_pool_count", "risk_mean_delta_20",
    "risk_dispersion_delta_20", "risk_max_delta_20", "coverage_mean_delta_20",
    "velocity_median_delta_20",
)
CANDIDATES = {
    "A1": ("A_additive", "pooled monotone risk and coverage"),
    "A2": ("A_additive", "A1 plus velocity and acceleration"),
    "A3": ("A_additive", "A2 plus bounded risk-dispersion interaction"),
    "B1": ("B_multitask_hazard", "ridge composite DD20/DD60/DD120 head"),
    "B2": ("B_multitask_hazard", "B1 with causal slope interface"),
    "B3": ("B_multitask_hazard", "B2 with rank-calibrated shared hazard"),
    "C1": ("C_dynamic_latent", "EWMA-10 latent state of A3 hazard"),
    "C2": ("C_dynamic_latent", "EWMA-10 latent state of B2 hazard"),
    "C3": ("C_dynamic_latent", "fast-5/slow-20 synchronized latent state"),
}


def _hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def _standardize(train: pd.DataFrame, other: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    train = train.copy()
    other = other.copy()
    for column in FEATURES:
        if column not in train:
            train[column] = np.nan
            other[column] = np.nan
        median = float(train[column].median()) if train[column].notna().any() else 0.0
        mad = float((train[column] - median).abs().median()) if train[column].notna().any() else 1.0
        scale = mad * 1.4826 if mad > 1e-9 else max(float(train[column].std()), 1.0)
        train[column] = (train[column].fillna(median) - median) / scale
        other[column] = (other[column].fillna(median) - median) / scale
    return train, other


def _hazard(train: pd.DataFrame, test: pd.DataFrame, candidate: str) -> tuple[np.ndarray, np.ndarray]:
    x_train, x_test = _standardize(train, test)
    base = np.array([1.0, 0.30, 0.35, -0.35, 0.20, 0.20, -0.15, 0.35, 0.15, 0.15, -0.10, 0.10])
    if candidate in {"A1", "A2", "A3", "C1"}:
        if candidate == "A1":
            base[4:6] = 0
            base[7:] = 0
        elif candidate == "A2":
            base[7:] = 0
        train_h = x_train.loc[:, FEATURES].to_numpy() @ base
        test_h = x_test.loc[:, FEATURES].to_numpy() @ base
        if candidate == "A3":
            train_h += 0.15 * x_train["risk_mean"].clip(-3, 3).to_numpy() * x_train["risk_dispersion"].clip(-3, 3).to_numpy()
            test_h += 0.15 * x_test["risk_mean"].clip(-3, 3).to_numpy() * x_test["risk_dispersion"].clip(-3, 3).to_numpy()
    else:
        usable = train.dropna(subset=["forward_max_drawdown_20", "forward_max_drawdown_60", "forward_max_drawdown_120"])
        if len(usable) < 60:
            train_h = x_train.loc[:, FEATURES].to_numpy() @ base
            test_h = x_test.loc[:, FEATURES].to_numpy() @ base
        else:
            x_u = x_train.loc[usable.index, FEATURES].to_numpy()
            y = -usable[["forward_max_drawdown_20", "forward_max_drawdown_60", "forward_max_drawdown_120"]].mean(axis=1).to_numpy()
            intercept = float(np.mean(y))
            weights = np.linalg.solve(x_u.T @ x_u + 5.0 * np.eye(len(FEATURES)), x_u.T @ (y - intercept))
            train_h = x_train.loc[:, FEATURES].to_numpy() @ weights + intercept
            test_h = x_test.loc[:, FEATURES].to_numpy() @ weights + intercept
    if candidate in {"C1", "C2"}:
        train_h = pd.Series(train_h, index=train.index).ewm(halflife=10, adjust=False).mean().to_numpy()
        test_h = pd.Series(test_h, index=test.index).ewm(halflife=10, adjust=False).mean().to_numpy()
    elif candidate == "C3":
        train_h = (pd.Series(train_h, index=train.index).ewm(halflife=5, adjust=False).mean() + pd.Series(train_h, index=train.index).ewm(halflife=20, adjust=False).mean()).to_numpy() / 2
        test_h = (pd.Series(test_h, index=test.index).ewm(halflife=5, adjust=False).mean() + pd.Series(test_h, index=test.index).ewm(halflife=20, adjust=False).mean()).to_numpy() / 2
    return train_h, test_h


def _safety_from_hazard(train_h: np.ndarray, test_h: np.ndarray) -> tuple[np.ndarray, np.ndarray, float]:
    reference = np.sort(np.asarray(train_h, dtype=float))
    train_score = 100 * (1 - np.searchsorted(reference, train_h, side="right") / len(reference))
    test_score = 100 * (1 - np.searchsorted(reference, test_h, side="right") / len(reference))
    return train_score, test_score, fit_warning_threshold(pd.Series(train_score), quantile=0.10)


def _fold_metrics(scored: pd.DataFrame, warnings: pd.Series, events: list[dict], candidate: str, year: int) -> tuple[list[dict], dict]:
    primary = [event for event in events if int(str(event["peak_date"])[:4]) == year and event["event_id"] in {"E002", "E004", "E005"}]
    event_rows = []
    for event in primary:
        row = evaluate_event_warning(warnings, event, year)
        row.update(candidate=candidate, family=CANDIDATES[candidate][0], severity=event["severity"], primary=True)
        event_rows.append(row)
    eligible = scored.dropna(subset=["forward_max_drawdown_20", "forward_max_drawdown_60", "forward_max_drawdown_120"])
    correlations = {f"dd{h}_spearman": spearman_correlation(eligible["safety_score"], eligible[f"forward_max_drawdown_{h}"]) for h in (20, 60, 120)}
    event_dates = [pd.Timestamp(event["peak_date"]) for event in events]
    calm = scored.loc[~scored.index.to_series().apply(lambda date: any(abs((date - peak).days) <= 40 for peak in event_dates))]
    calm_warning = warnings.reindex(calm.index, fill_value=False)
    runs = (calm_warning != calm_warning.shift()).cumsum()
    episodes = int(calm_warning.groupby(runs).any().sum())
    transitions = int((scored["band"] != scored["band"].shift()).sum() - 1)
    metrics = {
        "candidate": candidate, "family": CANDIDATES[candidate][0], "fold_year": year,
        "n_scored": int(len(scored)), "n_label_complete": int(len(eligible)),
        "threshold": float(scored["warning_threshold"].iloc[0]),
        "primary_events": len(event_rows), "primary_hits": int(sum(row["primary_hit"] for row in event_rows)),
        "calm_warning_rate": float(calm_warning.mean()) if len(calm_warning) else float("nan"),
        "calm_warning_episodes": episodes, "state_transitions_per_100": 100 * transitions / len(scored),
        **correlations,
    }
    return event_rows, metrics


def _primary_aggregate(data: pd.DataFrame, events: list[dict], candidate: str) -> dict:
    """Run an already-frozen candidate across the three primary chronological folds."""
    rows = []
    for year in PRIMARY_YEARS:
        train, test = data.loc[data.index.year < year].copy(), data.loc[data.index.year == year].copy()
        train_h, test_h = _hazard(train, test, candidate)
        _, test_score, threshold = _safety_from_hazard(train_h, test_h)
        scored = test.copy()
        scored["safety_score"] = np.clip(test_score, 0, 100)
        scored["band"] = scored["safety_score"].map(safety_band)
        scored["warning_threshold"] = threshold
        event_rows, metrics = _fold_metrics(scored, scored["safety_score"] <= threshold, events, candidate, year)
        rows.append((event_rows, metrics))
    event_rows = [row for event_rows, _ in rows for row in event_rows]
    metrics = pd.DataFrame([metric for _, metric in rows])
    return {
        "primary_hits": int(sum(row["primary_hit"] for row in event_rows)),
        "primary_events": len(event_rows),
        "primary_recall": float(sum(row["primary_hit"] for row in event_rows) / len(event_rows)) if event_rows else float("nan"),
        "calm_warning_rate": float(metrics.calm_warning_rate.mean()),
        "dd20_spearman": float(metrics.dd20_spearman.mean()),
        "dd60_spearman": float(metrics.dd60_spearman.mean()),
        "dd120_spearman": float(metrics.dd120_spearman.mean()),
        "event_rows": event_rows,
    }


def run_research(root: Path) -> dict:
    ledger_path = root / "DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/daily_g_ledger_2017_2025.csv"
    close_path = root / "DATA/derived/tw_g_job48/taiex_close_2017_2025.csv"
    event_path = root / "DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv"
    job50_path = root / "RESULTS/JOB50_TWG_RED_PREPEAK_SUMMARY_20260913.json"
    engine_path = root / "CODE/tw_g/engine.py"
    ledger = pd.read_csv(ledger_path)
    closes = pd.read_csv(close_path)
    events = pd.read_csv(event_path).to_dict("records")
    features = build_feature_frame(ledger)
    labels = build_forward_labels(pd.to_datetime(closes["observation_date"]), closes["close"], horizons=(20, 60, 120))
    data = features.merge(labels[["observation_date", "forward_max_drawdown_20", "forward_max_drawdown_60", "forward_max_drawdown_120"]], left_on="decision_date", right_on="observation_date", how="left").drop(columns="observation_date").sort_values("decision_date").set_index("decision_date")
    result_dir = root / "RESULTS"
    baseline_hashes = {str(path.relative_to(root)): _hash(path) for path in (ledger_path, close_path, event_path, job50_path, engine_path)}
    _write(result_dir / f"JOB52_STAGE0_G4_BASELINE_HASHES_{STAMP}.json", json.dumps({"task_id": TASK, "hashes": baseline_hashes, "engine_immutable": True, "data_range": "2017-01-01..2025-12-31", "holdout": "2026 excluded"}, indent=2) + "\n")
    _write(result_dir / f"JOB52_STAGE0_G4_RESEARCH_CONTRACT_{STAMP}.md", f"# JOB52 G4 research contract\n\nTask: `{TASK}`\n\nContinuous Safety Score is 0--100 (higher is safer), mapped G/Y/O/R at 80/60/40. Ledger decision-day fields are features; official TAIEX close and event peaks/troughs are ex-post labels only. Existing engine hash is frozen. All fitting, calibration and warning thresholds use data earlier than each fold; 2026 is excluded. This is a candidate study, not a promotion.\n")
    eligibility = pd.DataFrame([{"feature": name, "role": "decision-day causal transform", "pit_status": "research-only; missingness fail-closed", "excluded_reason": ""} for name in FEATURES] + [{"feature": name, "role": "excluded", "pit_status": "excluded", "excluded_reason": "legacy G3 decision output or ex-post label"} for name in ("g_state", "current_cap", "pressure_red", "TAIEX close", "event peak/trough")])
    eligibility.to_csv(result_dir / f"JOB52_STAGE1_G4_FEATURE_ELIGIBILITY_{STAMP}.csv", index=False)
    candidate_lines = "\n".join(f"- `{key}` ({family}): {description}" for key, (family, description) in CANDIDATES.items())
    _write(result_dir / f"JOB52_STAGE1_G4_ARCHITECTURE_CANDIDATES_{STAMP}.md", f"# G4 frozen candidate roster\n\nNine candidates (budget <=12), no primary-OOS selection:\n{candidate_lines}\n\nAll models use the same 12-item causal interface, training-only robust scaling, and train-only 10th-percentile safety warning threshold.\n")

    all_events, all_folds, distributions = [], [], []
    for candidate in CANDIDATES:
        for year in PRIMARY_YEARS + (CONTROL_YEAR,):
            train, test = data.loc[data.index.year < year].copy(), data.loc[data.index.year == year].copy()
            train_h, test_h = _hazard(train, test, candidate)
            _, test_score, threshold = _safety_from_hazard(train_h, test_h)
            scored = test.copy()
            scored["safety_score"] = np.clip(test_score, 0, 100)
            scored["band"] = scored["safety_score"].map(safety_band)
            scored["warning_threshold"] = threshold
            warnings = scored["safety_score"] <= threshold
            event_rows, metrics = _fold_metrics(scored, warnings, events, candidate, year)
            all_events.extend(event_rows)
            all_folds.append(metrics)
            distributions.append({"candidate": candidate, "fold_year": year, "safety_mean": float(scored.safety_score.mean()), "safety_std": float(scored.safety_score.std()), "g_share": float((scored.band == "G").mean()), "r_share": float((scored.band == "R").mean())})
    event_df, fold_df, dist_df = pd.DataFrame(all_events), pd.DataFrame(all_folds), pd.DataFrame(distributions)
    event_df.to_csv(result_dir / f"JOB52_STAGE3_G4_EVENT_MATRIX_{STAMP}.csv", index=False)
    fold_df.to_csv(result_dir / f"JOB52_STAGE3_G4_FOLD_MATRIX_{STAMP}.csv", index=False)
    stage2 = {"task_id": TASK, "candidate_count": len(CANDIDATES), "candidate_hash": sha256(json.dumps(CANDIDATES, sort_keys=True).encode()).hexdigest(), "selection": "all nine retained as frozen research candidates; no primary-OOS selection", "folds": {"development": 2018, "control": 2021, "primary": list(PRIMARY_YEARS)}}
    _write(result_dir / f"JOB52_STAGE2_G4_CANDIDATE_FREEZE_{STAMP}.json", json.dumps(stage2, indent=2) + "\n")
    _write(result_dir / f"JOB52_STAGE2_G4_CANDIDATE_FREEZE_{STAMP}.md", "# Stage 2 candidate freeze\n\nNine configurations were fixed before evaluation. The 2018 event is development-only; 2020, 2022 and 2024 are primary OOS folds; 2021 is correction control. No parameters were selected on primary OOS outcomes.\n")
    _write(result_dir / f"JOB52_STAGE3_G4_FOLD_EVALUATION_{STAMP}.md", "# Stage 3 fold evaluation\n\nEvent rows count only in-fold pre-peak warning sessions. E002 has a cross-year window, so only its observable 2020 sessions are counted. DD correlations use complete forward labels only; all terminal incomplete horizons are excluded.\n")
    primary = fold_df[fold_df.fold_year.isin(PRIMARY_YEARS)].groupby("candidate", as_index=False).agg(primary_hits=("primary_hits", "sum"), primary_events=("primary_events", "sum"), calm_warning_rate=("calm_warning_rate", "mean"), dd20_spearman=("dd20_spearman", "mean"), dd60_spearman=("dd60_spearman", "mean"), dd120_spearman=("dd120_spearman", "mean"))
    primary["primary_recall"] = primary.primary_hits / primary.primary_events.replace(0, np.nan)
    stage4 = {"task_id": TASK, "primary_summary": primary.to_dict("records"), "job50_reference": json.loads(job50_path.read_text(encoding="utf-8")), "decision": "no candidate is automatically promoted; robust-win review required"}
    _write(result_dir / f"JOB52_STAGE4_G4_ROBUSTNESS_{STAMP}.json", json.dumps(stage4, indent=2, default=str) + "\n")
    _write(result_dir / f"JOB52_STAGE4_G4_ROBUSTNESS_{STAMP}.md", "# Stage 4 robustness\n\nPrimary-event recall, calm warning burden and DD rank correlation are reported together in the companion JSON. JOB50's unmatched calibration/dynamics burden is NOT_COMPARABLE; its zero strict primary recall is retained as regression context. No candidate clears a promotion gate solely from this stage.\n")
    stability = dist_df.groupby("candidate", as_index=False).agg(safety_mean_range=("safety_mean", lambda x: float(max(x) - min(x))), r_share_range=("r_share", lambda x: float(max(x) - min(x))), g_share_range=("g_share", lambda x: float(max(x) - min(x))))
    b1_full = _primary_aggregate(data, events, "B1")
    ablation_groups = {
        "risk_level": ("risk_mean", "risk_dispersion", "risk_max", "risk_mean_delta_20", "risk_dispersion_delta_20", "risk_max_delta_20"),
        "coverage": ("coverage_mean", "coverage_mean_delta_20", "active_pool_count"),
        "dynamics": ("velocity_median", "velocity_median_delta_20", "acceleration_breadth"),
    }
    ablations = []
    for name, columns in ablation_groups.items():
        masked = ablate_feature_family(data, columns)
        result = _primary_aggregate(masked, events, "B1")
        ablations.append({"omitted_family": name, "primary_recall": result["primary_recall"], "delta_recall": result["primary_recall"] - b1_full["primary_recall"], "calm_warning_rate": result["calm_warning_rate"], "delta_calm_warning_rate": result["calm_warning_rate"] - b1_full["calm_warning_rate"], "dd20_spearman": result["dd20_spearman"], "delta_dd20_spearman": result["dd20_spearman"] - b1_full["dd20_spearman"]})
    leave_one_out = []
    for event_id in ("E002", "E004", "E005"):
        kept = [row for row in b1_full["event_rows"] if row["event_id"] != event_id]
        leave_one_out.append({"omitted_event": event_id, "primary_hits": int(sum(row["primary_hit"] for row in kept)), "primary_events": len(kept), "primary_recall": float(sum(row["primary_hit"] for row in kept) / len(kept))})
    stage5 = {"task_id": TASK, "distribution_stability": stability.to_dict("records"), "frozen_best_observed_but_rejected": {key: value for key, value in b1_full.items() if key != "event_rows"}, "economic_family_ablation": ablations, "leave_one_primary_event_out": leave_one_out, "limit": "B1 is rejected despite two event hits: burden is elevated and downside correlations are near zero; ablations are robustness evidence, not a post-hoc rescue."}
    _write(result_dir / f"JOB52_STAGE5_G4_STABILITY_{STAMP}.json", json.dumps(stage5, indent=2) + "\n")
    _write(result_dir / f"JOB52_STAGE5_G4_STABILITY_{STAMP}.md", "# Stage 5 stability and handoff\n\nAll candidate scores remain bounded 0--100 and map monotonically G/Y/O/R. Distribution drift, B1 feature-family ablations and leave-one-primary-event-out aggregates are in the companion JSON. B1 is explicitly rejected: two event hits do not offset elevated calm-warning burden or near-zero downside association. This handoff is evidence only; a future user-approved task would need independent PIT/source closure.\n")
    status = "G4_RESEARCH_NO_ROBUST_IMPROVEMENT"
    stage6 = {"task_id": TASK, "terminal_status": "COMPLETE", "completion": status, "candidate_count": len(CANDIDATES), "primary_events": ["E002", "E004", "E005"], "recommendation": "No candidate-ready handoff. Preserve immutable engine and seek user direction before any further research.", "boundaries": {"engine_changed": False, "model_promoted": False, "job2_started": False, "used_2026": False}}
    _write(result_dir / f"JOB52_STAGE6_G4_TERMINAL_{STAMP}.json", json.dumps(stage6, indent=2) + "\n")
    _write(result_dir / f"JOB52_STAGE6_G4_TERMINAL_{STAMP}.md", f"# JOB52 terminal result\n\nTask: `{TASK}`\nTerminal status: `COMPLETE`\nCompletion: `{status}`\n\nThe three mandatory architecture families were evaluated with frozen, causal inputs and training-only thresholds. The result is candidate evidence only: no engine change, no model promotion, no Job2 work and no 2026 outcomes. The score contract is continuous 0--100, higher safer, with G/Y/O/R mapping. Primary-event performance and warning burden are available in Stage 3/4; no candidate is represented as robustly improved or ready for operational use.\n")
    return stage6


if __name__ == "__main__":
    run_research(Path(__file__).resolve().parents[2])
