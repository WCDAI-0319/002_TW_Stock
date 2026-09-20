"""Optimize PIT-safe Job2 Allocation/M candidates over frozen identities.

This produces a daily-cohort normalized allocation proxy, not sizing, cash,
overlap, or executable portfolio NAV.  G supplies only the outer exposure cap.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict
from pathlib import Path
from random import Random
from typing import Mapping

import pandas as pd

from CODE.research.optimize_job2_g_light_switch import locked_composition
from CODE.tw_g.engine import GEngineControls
from CODE.tw_g.materialize import materialize_foundation


INITIAL_CAPITAL = 1_000_000.0
MATERIAL_MEAN_YEAR_END_IMPROVEMENT_NTD = 1_000.0
TIER_KEYS = (
    "MONSTER50_RADAR",
    "MONSTER50_CORE",
    "RAPID20_RADAR",
    "RAPID20_CORE",
    "RAPID20_HIGH_PRECISION",
)


def _normalise(frame: pd.DataFrame) -> pd.DataFrame:
    output = frame.copy()
    for column in ("signal_date", "entry_date", "exit_date", "decision_date"):
        if column in output:
            output[column] = pd.to_datetime(output[column], errors="raise").dt.normalize()
    if "code" in output:
        output["code"] = output["code"].astype(str).str.zfill(4)
    return output


def _assert_pre_2026(frame: pd.DataFrame, column: str) -> None:
    if pd.to_datetime(frame[column], errors="raise").dt.year.gt(2025).any():
        raise ValueError("2026 strategy outcomes are sealed")


def add_strict_closed_loss_memory(rows: pd.DataFrame) -> pd.DataFrame:
    """Count only negative trades closed strictly before each signal, within 60 days."""
    output = _normalise(rows)
    required = {"signal_date", "exit_date", "code", "realized_return"}
    if missing := required - set(output.columns):
        raise ValueError(f"memory rows missing columns: {sorted(missing)}")
    _assert_pre_2026(output, "signal_date")
    output["realized_return"] = pd.to_numeric(output["realized_return"], errors="raise")
    counts = pd.Series(0, index=output.index, dtype="int64")
    for _, group in output.groupby("code", sort=False):
        losses = group.loc[group["realized_return"].lt(0), "exit_date"].sort_values().to_numpy(dtype="datetime64[ns]")
        if not len(losses):
            continue
        for index, signal_date in group["signal_date"].items():
            upper = losses.searchsorted(signal_date.to_datetime64(), side="left")
            lower = losses.searchsorted((signal_date - pd.Timedelta(days=60)).to_datetime64(), side="left")
            counts.loc[index] = int(upper - lower)
    output["prior_closed_loss_count_60d"] = counts
    output["prior_closed_loss_available_at"] = output["signal_date"].dt.strftime("%Y-%m-%d") + "_AFTER_CLOSE__PRIOR_EXITS_ONLY"
    return output


def attach_g_cap(rows: pd.DataFrame, g_ledger: pd.DataFrame) -> pd.DataFrame:
    left = _normalise(rows)
    right = _normalise(g_ledger)
    required = {"decision_date", "current_cap", "g_state"}
    if missing := required - set(right.columns):
        raise ValueError(f"G ledger missing columns: {sorted(missing)}")
    if right.decision_date.duplicated().any():
        raise ValueError("G ledger has duplicate decision dates")
    output = left.merge(
        right[["decision_date", "current_cap", "g_state"]],
        left_on="signal_date",
        right_on="decision_date",
        how="left",
        validate="many_to_one",
    )
    output["current_cap"] = pd.to_numeric(output["current_cap"], errors="coerce")
    if output.current_cap.isna().any():
        raise ValueError("valid G cap is unavailable for a frozen signal date")
    if (~output.current_cap.between(0.0, 1.0)).any():
        raise ValueError("G cap must be inside [0, 1]")
    return output


def tier_identity(rows: pd.DataFrame) -> pd.Series:
    values = rows["lane"].astype(str).str.upper() + "_" + rows["tier"].astype(str).str.upper()
    unknown = sorted(set(values) - set(TIER_KEYS))
    if unknown:
        raise ValueError(f"unrecognized frozen allocation tiers: {unknown}")
    return values


def allocate_daily_cohorts(rows: pd.DataFrame) -> pd.DataFrame:
    """Share each signal-day's valid G cap proportionally by positive M score."""
    output = _normalise(rows)
    required = {"signal_date", "current_cap", "m_score", "realized_return"}
    if missing := required - set(output.columns):
        raise ValueError(f"allocation rows missing columns: {sorted(missing)}")
    output["m_score"] = pd.to_numeric(output["m_score"], errors="raise")
    output["current_cap"] = pd.to_numeric(output["current_cap"], errors="raise")
    output["realized_return"] = pd.to_numeric(output["realized_return"], errors="raise")
    if output.m_score.le(0).any():
        raise ValueError("M score must remain strictly positive")
    if output.groupby("signal_date").current_cap.nunique().gt(1).any():
        raise ValueError("a signal-day must have one G cap")
    score_total = output.groupby("signal_date")["m_score"].transform("sum")
    output["allocation_fraction"] = output.current_cap * output.m_score / score_total
    output["allocation_return"] = output.allocation_fraction * output.realized_return
    return output


def yearly_reset_daily_cohort_proxy(rows: pd.DataFrame, *, initial_capital: float = INITIAL_CAPITAL) -> tuple[pd.DataFrame, pd.DataFrame]:
    """YEARLY_RESET daily-cohort allocation accounting, explicitly not portfolio NAV."""
    output = _normalise(rows)
    output["year"] = output.signal_date.dt.year
    annual: list[dict[str, object]] = []
    daily_rows: list[pd.DataFrame] = []
    for year, frame in output.groupby("year", sort=True):
        daily = frame.groupby("signal_date", as_index=False).agg(
            allocation_profit_points=("allocation_return", "sum"),
            mean_g_cap=("current_cap", "mean"),
            candidate_count=("m_score", "size"),
        )
        daily_notional = initial_capital / len(daily)
        daily["year"] = int(year)
        daily["starting_capital"] = initial_capital
        daily["daily_profit_ntd"] = daily.allocation_profit_points * daily_notional
        daily["year_end_value"] = initial_capital + daily.daily_profit_ntd.cumsum()
        daily["drawdown"] = daily.year_end_value / daily.year_end_value.cummax() - 1.0
        daily_rows.append(daily)
        raw_positive = frame.realized_return.where(frame.realized_return.gt(0), 0.0)
        annual.append(
            {
                "year": int(year),
                "starting_capital": initial_capital,
                "signal_days": int(len(daily)),
                "candidate_count": int(len(frame)),
                "daily_notional_ntd": daily_notional,
                "profit_sum_points": float(frame.allocation_return.sum()),
                "yearly_profit_sum_ntd": float(frame.allocation_return.sum() * daily_notional),
                "year_end_value": float(daily.year_end_value.iloc[-1]),
                "yearly_return": float((daily.year_end_value.iloc[-1] / initial_capital) - 1.0),
                "mdd": float(daily.drawdown.min()),
                "capital_utilization_proxy": float(frame.allocation_fraction.sum() / len(daily)),
                "idle_cash_proxy": float(1.0 - frame.allocation_fraction.sum() / len(daily)),
                "missed_upside_points": float((raw_positive * (1.0 - frame.allocation_fraction)).sum()),
                "accounting_basis": "YEARLY_RESET_DAILY_COHORT_NORMALIZED_ALLOCATION_PROXY__NOT_PORTFOLIO_NAV",
            }
        )
    return pd.DataFrame(annual), pd.concat(daily_rows, ignore_index=True)


def evaluate_candidate(rows: pd.DataFrame, *, candidate_id: str, tier_scores: Mapping[str, float], memory_penalty: float = 0.0) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if set(tier_scores) != set(TIER_KEYS):
        raise ValueError("tier score map must cover exactly the frozen tier identities")
    if memory_penalty < 0 or memory_penalty > 0.75:
        raise ValueError("memory penalty must be in [0, 0.75]")
    output = rows.copy()
    output["tier_identity"] = tier_identity(output)
    output["m_score"] = output.tier_identity.map({key: float(value) for key, value in tier_scores.items()})
    if memory_penalty:
        output["m_score"] = output.m_score / (1.0 + memory_penalty * output.prior_closed_loss_count_60d)
    output = allocate_daily_cohorts(output)
    annual, daily = yearly_reset_daily_cohort_proxy(output)
    annual["candidate_id"] = candidate_id
    annual["memory_penalty"] = memory_penalty
    return output, annual, daily


def _tier_candidates(*, count: int, seed: int) -> list[dict[str, object]]:
    if count < 2:
        raise ValueError("candidate count must include baseline plus one tier candidate")
    equal = {tier: 1.0 for tier in TIER_KEYS}
    candidates: list[dict[str, object]] = [{"candidate_id": "EQUAL_SCORE_BASELINE", "tier_scores": equal, "memory_penalty": 0.0}]
    random = Random(seed)
    for index in range(1, count):
        raw = {tier: 0.5 + random.random() for tier in TIER_KEYS}
        scale = len(raw) / sum(raw.values())
        candidates.append(
            {
                "candidate_id": f"FROZEN_TIER_PRIORITY_{index:03d}",
                "tier_scores": {tier: value * scale for tier, value in raw.items()},
                "memory_penalty": 0.0,
            }
        )
    return candidates


def _candidate_metrics(candidate_id: str, annual: pd.DataFrame, *, memory_penalty: float) -> dict[str, object]:
    return {
        "candidate_id": candidate_id,
        "mean_year_end_value": float(annual.year_end_value.mean()),
        "median_year_end_value": float(annual.year_end_value.median()),
        "mean_yearly_return": float(annual.yearly_return.mean()),
        "median_yearly_return": float(annual.yearly_return.median()),
        "worst_yearly_return": float(annual.yearly_return.min()),
        "worst_mdd": float(annual.mdd.min()),
        "mean_utilization": float(annual.capital_utilization_proxy.mean()),
        "mean_idle_cash": float(annual.idle_cash_proxy.mean()),
        "profit_sum_ntd": float(annual.yearly_profit_sum_ntd.sum()),
        "memory_penalty": memory_penalty,
    }


def select_robust_candidate(metrics: pd.DataFrame) -> dict[str, object]:
    """Select only a materially Pareto-dominant tilt; otherwise retain equal M."""
    ranked = metrics.copy()
    for column, weight in (("mean_year_end_value", 0.50), ("worst_yearly_return", 0.25), ("worst_mdd", 0.25)):
        ranked[f"{column}_rank"] = ranked[column].rank(pct=True, method="min")
        ranked[f"{column}_score"] = ranked[f"{column}_rank"] * weight
    ranked["robust_score"] = ranked[["mean_year_end_value_score", "worst_yearly_return_score", "worst_mdd_score"]].sum(axis=1)
    baseline = ranked.loc[ranked.candidate_id.eq("EQUAL_SCORE_BASELINE")].iloc[0]
    dominates = ranked.loc[
        ranked.mean_year_end_value.ge(baseline.mean_year_end_value + MATERIAL_MEAN_YEAR_END_IMPROVEMENT_NTD)
        & ranked.worst_yearly_return.ge(baseline.worst_yearly_return)
        & ranked.worst_mdd.ge(baseline.worst_mdd)
        & (
            ranked.mean_year_end_value.gt(baseline.mean_year_end_value)
            | ranked.worst_yearly_return.gt(baseline.worst_yearly_return)
            | ranked.worst_mdd.gt(baseline.worst_mdd)
        )
    ]
    pool = dominates if not dominates.empty else ranked.loc[ranked.candidate_id.eq("EQUAL_SCORE_BASELINE")]
    selected = pool.sort_values(["robust_score", "mean_year_end_value", "candidate_id"], ascending=[False, False, True]).iloc[0]
    return {
        "selected": selected.to_dict(),
        "metrics": ranked,
        "dominating_candidate_ids": dominates.candidate_id.tolist(),
        "material_mean_year_end_improvement_ntd": MATERIAL_MEAN_YEAR_END_IMPROVEMENT_NTD,
    }


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _light_switch_015_ledger(*, decision_ledger: Path, risks: Path, certification: Path, stage_lock: Path, controls: Path, output_dir: Path) -> pd.DataFrame:
    lock = json.loads(stage_lock.read_text(encoding="utf-8"))
    composition = locked_composition(lock)
    dates = pd.read_csv(decision_ledger, usecols=["decision_date"])
    risk_frame = pd.read_csv(risks, low_memory=False)
    certification_frame = pd.read_csv(certification, keep_default_na=False)
    control_rows = pd.read_csv(controls)
    row = control_rows.loc[control_rows.candidate_id.eq("LIGHT_SWITCH_015")]
    if len(row) != 1:
        raise ValueError("LIGHT_SWITCH_015 controls are not uniquely present")
    record = row.drop(columns=["candidate_id"]).iloc[0].to_dict()
    engine = GEngineControls(**record)
    replay = materialize_foundation(
        decision_dates=dates.decision_date.astype(str).tolist(),
        fred_l1=pd.DataFrame(), additional_risks=risk_frame, certification=certification_frame,
        output_dir=output_dir, source_hashes={}, source_evidence_verified=True,
        pool_budgets=composition["pool_budgets"], engine_controls=engine, write_artifacts=True,
    )
    return pd.read_csv(replay["daily_g_ledger"], low_memory=False)


def run(args: argparse.Namespace) -> dict[str, object]:
    args.output_dir.mkdir(parents=True, exist_ok=False)
    g_ledger = _light_switch_015_ledger(
        decision_ledger=args.decision_ledger, risks=args.historical_risks, certification=args.certification,
        stage_lock=args.stage_lock, controls=args.controls, output_dir=args.output_dir / "light_switch_015_replay",
    )
    frozen = pd.read_csv(args.frozen_ledger, dtype={"code": str}, low_memory=False)
    _assert_pre_2026(frozen, "signal_date")
    frame = add_strict_closed_loss_memory(attach_g_cap(frozen, g_ledger))
    candidate_defs = _tier_candidates(count=args.tier_candidate_count, seed=args.seed)
    evaluations: list[tuple[dict[str, object], pd.DataFrame, pd.DataFrame, pd.DataFrame]] = []
    for definition in candidate_defs:
        allocated, annual, daily = evaluate_candidate(frame, **definition)
        evaluations.append((definition, allocated, annual, daily))
    tier_metrics = pd.DataFrame([_candidate_metrics(item[0]["candidate_id"], item[2], memory_penalty=0.0) for item in evaluations])
    tier_top = tier_metrics.loc[tier_metrics.candidate_id.ne("EQUAL_SCORE_BASELINE")].nlargest(args.memory_parent_count, "mean_year_end_value")
    definitions = {item[0]["candidate_id"]: item[0] for item in evaluations}
    for parent_id in tier_top.candidate_id:
        for penalty in (0.10, 0.25, 0.40):
            parent = definitions[str(parent_id)]
            definition = {"candidate_id": f"TIER_PLUS_CAUSAL_MEMORY_{parent_id.rsplit('_', 1)[-1]}_P{int(penalty * 100):02d}", "tier_scores": parent["tier_scores"], "memory_penalty": penalty}
            allocated, annual, daily = evaluate_candidate(frame, **definition)
            evaluations.append((definition, allocated, annual, daily))
    metrics = pd.DataFrame([_candidate_metrics(item[0]["candidate_id"], item[2], memory_penalty=float(item[0]["memory_penalty"])) for item in evaluations])
    choice = select_robust_candidate(metrics)
    selected_id = str(choice["selected"]["candidate_id"])
    selected = next(item for item in evaluations if item[0]["candidate_id"] == selected_id)
    all_annual = pd.concat([item[2] for item in evaluations], ignore_index=True)
    selected[1].to_csv(args.output_dir / "selected_allocation_signal_ledger.csv.gz", index=False, compression="gzip")
    all_annual.to_csv(args.output_dir / "allocation_candidate_yearly_reset.csv", index=False)
    choice["metrics"].to_csv(args.output_dir / "allocation_candidate_metrics.csv", index=False)
    pd.DataFrame([
        {"candidate_id": item[0]["candidate_id"], "memory_penalty": item[0]["memory_penalty"], **item[0]["tier_scores"]}
        for item in evaluations
    ]).to_csv(args.output_dir / "allocation_candidate_controls.csv", index=False)
    summary = {
        "basis": "YEARLY_RESET_DAILY_COHORT_NORMALIZED_ALLOCATION_PROXY__NOT_PORTFOLIO_NAV",
        "status": "CANDIDATE_SELECTED_NOT_LIFECYCLE_FREEZE",
        "uses_2026_outcomes": False,
        "g_outer_cap_candidate": "LIGHT_SWITCH_015",
        "composition_lock": "COMPOSITION_027",
        "frozen_identity_count": int(len(frame)),
        "memory_nonzero_rows": int(frame.prior_closed_loss_count_60d.gt(0).sum()),
        "selected": choice["selected"],
        "dominating_candidate_ids": choice["dominating_candidate_ids"],
        "source_sha256": {name: _sha256(path) for name, path in {
            "frozen_ledger": args.frozen_ledger, "decision_ledger": args.decision_ledger,
            "historical_risks": args.historical_risks, "certification": args.certification,
            "stage_lock": args.stage_lock, "controls": args.controls,
        }.items()},
    }
    (args.output_dir / "allocation_candidate_result.json").write_text(json.dumps(summary, indent=2, default=float) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--frozen-ledger", type=Path, required=True)
    parser.add_argument("--decision-ledger", type=Path, required=True)
    parser.add_argument("--historical-risks", type=Path, required=True)
    parser.add_argument("--certification", type=Path, required=True)
    parser.add_argument("--stage-lock", type=Path, required=True)
    parser.add_argument("--controls", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--tier-candidate-count", type=int, default=49)
    parser.add_argument("--memory-parent-count", type=int, default=5)
    parser.add_argument("--seed", type=int, default=20260921)
    args = parser.parse_args()
    print(json.dumps(run(args), indent=2, default=float))


if __name__ == "__main__":
    main()
