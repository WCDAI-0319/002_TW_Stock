"""Bounded full-seven-pool G composition optimization for the active Job2 gate."""

from __future__ import annotations

import argparse
import hashlib
import json
from random import Random
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Mapping, Set

import pandas as pd

from CODE.research.evaluate_job2_g_composition import apply_g_cap, independent_trade_summary
from CODE.tw_g.materialize import materialize_foundation
from CODE.tw_g.engine import validate_pool_budgets


def validate_composition_candidate(
    *,
    pool_budgets: Mapping[str, float],
    sensor_weights: Mapping[str, float],
    certification: pd.DataFrame,
    observed_sensor_ids: Set[str],
) -> dict[str, float]:
    """Validate that composition never promotes unavailable sensor evidence."""
    validate_pool_budgets(pool_budgets)
    required = {"pool", "sensor_id", "sensor_weight"}
    if missing := required - set(certification.columns):
        raise ValueError(f"certification missing columns: {sorted(missing)}")
    certification_ids = set(certification["sensor_id"].astype(str))
    observed = {str(sensor_id) for sensor_id in observed_sensor_ids}
    if not observed <= certification_ids:
        raise ValueError("observed sensor is absent from certification")
    if set(sensor_weights) != observed:
        raise ValueError("candidate must weight exactly the observed sensors and no unavailable sensor")
    normalized = {str(sensor_id): float(weight) for sensor_id, weight in sensor_weights.items()}
    if any(weight <= 0.0 for weight in normalized.values()):
        raise ValueError("every observed candidate sensor weight must be strictly positive")
    observed_rows = certification.loc[certification["sensor_id"].astype(str).isin(observed)].copy()
    observed_rows["candidate_weight"] = observed_rows["sensor_id"].astype(str).map(normalized)
    original = observed_rows.groupby("pool", sort=True)["sensor_weight"].sum()
    candidate = observed_rows.groupby("pool", sort=True)["candidate_weight"].sum()
    for pool in original.index:
        if abs(float(original[pool]) - float(candidate[pool])) > 1e-9:
            raise ValueError(f"candidate changes observed weight mass for {pool}")
    return normalized


def _normalized_gamma(random: Random, values: list[float]) -> list[float]:
    draws = [random.gammavariate(max(value, 1e-6), 1.0) for value in values]
    total = sum(draws)
    return [draw / total for draw in draws]


def generate_composition_candidates(
    certification: pd.DataFrame,
    observed_sensor_ids: Set[str],
    baseline_pool_budgets: Mapping[str, float],
    *,
    count: int,
    seed: int,
) -> list[dict[str, object]]:
    """Generate deterministic, strictly-positive full-composition candidates."""
    if count < 1:
        raise ValueError("candidate count must be positive")
    baseline_budgets = validate_pool_budgets(baseline_pool_budgets)
    observed = {str(sensor_id) for sensor_id in observed_sensor_ids}
    source = certification.copy()
    source["sensor_id"] = source["sensor_id"].astype(str)
    source["sensor_weight"] = pd.to_numeric(source["sensor_weight"], errors="raise")
    baseline_weights = dict(zip(source.loc[source.sensor_id.isin(observed), "sensor_id"], source.loc[source.sensor_id.isin(observed), "sensor_weight"], strict=True))
    validate_composition_candidate(
        pool_budgets=baseline_budgets,
        sensor_weights=baseline_weights,
        certification=source,
        observed_sensor_ids=observed,
    )
    observed_rows = source.loc[source.sensor_id.isin(observed)].copy()
    mass_by_pool = observed_rows.groupby("pool", sort=True)["sensor_weight"].sum().to_dict()
    if any(float(baseline_budgets[pool]) < float(mass_by_pool.get(pool, 0.0)) for pool in baseline_budgets):
        raise ValueError("baseline pool budget cannot be below observed sensor mass")
    minimums = {pool: float(mass_by_pool.get(pool, 0.0)) for pool in baseline_budgets}
    slack = 100.0 - sum(minimums.values())
    if slack < -1e-9:
        raise ValueError("observed sensor masses exceed the full composition budget")

    output: list[dict[str, object]] = [
        {
            "candidate_id": "COMPOSITION_BASELINE",
            "pool_budgets": baseline_budgets,
            "sensor_weights": baseline_weights,
        }
    ]
    random = Random(seed)
    pools = list(baseline_budgets)
    for index in range(1, count):
        allocation = _normalized_gamma(random, [baseline_budgets[pool] for pool in pools])
        budgets = {pool: minimums[pool] + slack * fraction for pool, fraction in zip(pools, allocation, strict=True)}
        weights: dict[str, float] = {}
        for pool, rows in observed_rows.groupby("pool", sort=True):
            rows = rows.sort_values("sensor_id")
            sensor_ids = rows["sensor_id"].tolist()
            original = rows["sensor_weight"].astype(float).tolist()
            fractions = _normalized_gamma(random, original)
            mass = sum(original)
            weights.update({sensor_id: mass * fraction for sensor_id, fraction in zip(sensor_ids, fractions, strict=True)})
        output.append(
            {
                "candidate_id": f"COMPOSITION_{index:03d}",
                "pool_budgets": validate_pool_budgets(budgets),
                "sensor_weights": validate_composition_candidate(
                    pool_budgets=budgets,
                    sensor_weights=weights,
                    certification=source,
                    observed_sensor_ids=observed,
                ),
            }
        )
    return output


def select_robust_candidate(candidate_metrics: pd.DataFrame) -> dict[str, object]:
    """Select the highest equal-rank sweet spot across primary Stage-1 dimensions."""
    primary = (
        "cap_equivalent_profit_sum",
        "median_year_profit_sum",
        "worst_year_profit_sum",
        "negative_return_avoided",
        "positive_return_retained",
    )
    required = {"candidate_id", *primary}
    if missing := required - set(candidate_metrics.columns):
        raise ValueError(f"candidate metrics missing columns: {sorted(missing)}")
    if candidate_metrics.empty:
        raise ValueError("cannot select from an empty composition candidate set")
    ranked = candidate_metrics.copy()
    for metric in primary:
        ranked[metric] = pd.to_numeric(ranked[metric], errors="raise")
        ranked[f"{metric}_rank"] = ranked[metric].rank(method="average", pct=True)
    ranked["robust_score"] = ranked[[f"{metric}_rank" for metric in primary]].mean(axis=1)
    selected = ranked.sort_values(
        ["robust_score", "worst_year_profit_sum", "median_year_profit_sum", "cap_equivalent_profit_sum", "candidate_id"],
        ascending=[False, False, False, False, True],
        kind="mergesort",
    ).iloc[0]
    return selected.to_dict()


def candidate_certification(certification: pd.DataFrame, sensor_weights: Mapping[str, float]) -> pd.DataFrame:
    """Apply a candidate only to listed, already-eligible sensor rows."""
    output = certification.copy()
    output["sensor_id"] = output["sensor_id"].astype(str)
    unknown = set(sensor_weights) - set(output["sensor_id"])
    if unknown:
        raise ValueError(f"candidate includes unknown sensors: {sorted(unknown)}")
    output.loc[output["sensor_id"].isin(sensor_weights), "sensor_weight"] = (
        output.loc[output["sensor_id"].isin(sensor_weights), "sensor_id"].map(sensor_weights)
    )
    return output


def evaluate_composition_candidate(
    *,
    candidate: Mapping[str, object],
    decision_dates: list[str],
    historical_risks: pd.DataFrame,
    certification: pd.DataFrame,
    frozen_trades: pd.DataFrame,
    scratch_dir: Path,
) -> tuple[dict[str, object], pd.DataFrame, pd.DataFrame]:
    """Replay one composition against fixed historical sources and Job1 trades."""
    candidate_weights = candidate["sensor_weights"]
    candidate_budgets = candidate["pool_budgets"]
    if not isinstance(candidate_weights, Mapping) or not isinstance(candidate_budgets, Mapping):
        raise ValueError("invalid composition candidate structure")
    replay = materialize_foundation(
        decision_dates=decision_dates,
        fred_l1=pd.DataFrame(),
        additional_risks=historical_risks,
        certification=candidate_certification(certification, candidate_weights),
        output_dir=scratch_dir,
        source_hashes={},
        source_evidence_verified=True,
        pool_budgets=candidate_budgets,
        write_artifacts=False,
    )
    g_ledger = replay["daily_g_ledger_frame"]
    if not isinstance(g_ledger, pd.DataFrame):
        raise ValueError("in-memory replay did not return a G daily ledger")
    capped = apply_g_cap(frozen_trades, g_ledger)
    summary, yearly = independent_trade_summary(capped)
    metrics = summary.iloc[0].to_dict()
    metrics.update(
        {
            "candidate_id": str(candidate["candidate_id"]),
            "median_year_profit_sum": float(yearly["cap_equivalent_profit_sum"].median()),
            "worst_year_profit_sum": float(yearly["cap_equivalent_profit_sum"].min()),
        }
    )
    return metrics, yearly, g_ledger


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def assert_pre_2026_only(dates: object) -> None:
    """Reject dates after the sealed historical optimization window."""
    parsed = pd.to_datetime(dates, errors="raise")
    years = pd.Series(parsed).dt.year
    if len(years) and int(years.max()) > 2025:
        raise ValueError("2026 and later outcomes are sealed from full composition optimization")


def _composition_rows(candidates: list[dict[str, object]]) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for candidate in candidates:
        candidate_id = str(candidate["candidate_id"])
        for pool, budget in dict(candidate["pool_budgets"]).items():
            rows.append({"candidate_id": candidate_id, "record_type": "POOL_BUDGET", "pool": pool, "sensor_id": "", "weight": budget})
        for sensor_id, weight in dict(candidate["sensor_weights"]).items():
            rows.append({"candidate_id": candidate_id, "record_type": "SENSOR_WEIGHT", "pool": sensor_id.split(".", 1)[0], "sensor_id": sensor_id, "weight": weight})
    return pd.DataFrame(rows).sort_values(["candidate_id", "record_type", "pool", "sensor_id"], kind="mergesort")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-ledger", type=Path, required=True)
    parser.add_argument("--historical-risks", type=Path, required=True)
    parser.add_argument("--certification", type=Path, required=True)
    parser.add_argument("--trade-ledger", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--candidate-count", type=int, default=64)
    parser.add_argument("--seed", type=int, default=20260919)
    args = parser.parse_args()
    if args.output_dir.exists():
        raise ValueError(f"output directory already exists: {args.output_dir}")

    daily = pd.read_csv(args.daily_ledger, keep_default_na=False)
    risks = pd.read_csv(args.historical_risks, low_memory=False)
    certification = pd.read_csv(args.certification, keep_default_na=False)
    trades = pd.read_csv(args.trade_ledger, low_memory=False)
    decision_dates = daily["decision_date"].astype(str).tolist()
    assert_pre_2026_only(decision_dates)
    assert_pre_2026_only(trades["signal_date"])
    observed_sensor_ids = set(risks["sensor_id"].astype(str))
    baseline_budgets = {"P1": 25.0, "P2": 15.0, "P3": 20.0, "P4": 12.0, "P5": 12.0, "P6": 8.0, "P7": 8.0}
    candidates = generate_composition_candidates(
        certification, observed_sensor_ids, baseline_budgets, count=args.candidate_count, seed=args.seed
    )
    args.output_dir.mkdir(parents=True)
    metrics_rows: list[dict[str, object]] = []
    yearly_rows: list[pd.DataFrame] = []
    with TemporaryDirectory(prefix="twg-stage1-") as temp:
        for candidate in candidates:
            metrics, yearly, _ = evaluate_composition_candidate(
                candidate=candidate,
                decision_dates=decision_dates,
                historical_risks=risks,
                certification=certification,
                frozen_trades=trades,
                scratch_dir=Path(temp) / str(candidate["candidate_id"]),
            )
            metrics_rows.append(metrics)
            yearly_rows.append(yearly.assign(candidate_id=str(candidate["candidate_id"])))
    metrics_frame = pd.DataFrame(metrics_rows).sort_values("candidate_id", kind="mergesort")
    yearly_frame = pd.concat(yearly_rows, ignore_index=True).sort_values(["candidate_id", "year"], kind="mergesort")
    selected = select_robust_candidate(metrics_frame)
    selected_candidate = next(candidate for candidate in candidates if candidate["candidate_id"] == selected["candidate_id"])
    final_certification = candidate_certification(certification, selected_candidate["sensor_weights"])
    materialize_foundation(
        decision_dates=decision_dates,
        fred_l1=pd.DataFrame(),
        additional_risks=risks,
        certification=final_certification,
        output_dir=args.output_dir / "selected_g_replay",
        source_hashes={
            "daily_ledger_sha256": _sha256_file(args.daily_ledger),
            "historical_risks_sha256": _sha256_file(args.historical_risks),
            "certification_sha256": _sha256_file(args.certification),
            "frozen_trade_ledger_sha256": _sha256_file(args.trade_ledger),
        },
        source_evidence_verified=True,
        pool_budgets=selected_candidate["pool_budgets"],
    )
    metrics_frame.to_csv(args.output_dir / "composition_candidate_metrics.csv", index=False)
    yearly_frame.to_csv(args.output_dir / "composition_candidate_yearly_profit_sum.csv", index=False)
    _composition_rows(candidates).to_csv(args.output_dir / "composition_candidate_weights.csv", index=False)
    lock = {
        "lock_id": "G_COMPOSITION_STAGE_LOCK",
        "status": "INTERNAL_STAGE_LOCKED_NOT_LIFECYCLE_FREEZE",
        "selected_candidate_id": selected["candidate_id"],
        "selected_pool_budgets": selected_candidate["pool_budgets"],
        "selected_sensor_weights": selected_candidate["sensor_weights"],
        "selection": {
            "primary_metrics": ["cap_equivalent_profit_sum", "median_year_profit_sum", "worst_year_profit_sum", "negative_return_avoided", "positive_return_retained"],
            "method": "equal_average_percentile_rank_with_deterministic_downside_tiebreak",
            "selected_metrics": selected,
        },
        "period": "2017-2025",
        "seed": args.seed,
        "candidate_count": args.candidate_count,
        "stage2_mutability": "COMPOSITION_LOCKED__LIGHT_SWITCH_SENSITIVITY_ONLY",
        "prohibited": ["2026 outcomes", "sensor/source/PIT changes", "G exposure-cap mapping changes", "Job1 Select/Entry/Profit/Exit changes"],
    }
    (args.output_dir / "G_COMPOSITION_STAGE_LOCK.json").write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(lock, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
