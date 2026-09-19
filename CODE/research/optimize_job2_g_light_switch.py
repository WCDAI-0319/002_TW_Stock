"""Stage-2 bounded G light-switch optimization with a locked composition."""

from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import asdict, replace
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import Mapping

import pandas as pd

from CODE.research.evaluate_job2_g_composition import apply_g_cap, independent_trade_summary
from CODE.research.optimize_job2_g_full_composition import assert_pre_2026_only
from CODE.tw_g.engine import GEngineControls, validate_engine_controls, validate_pool_budgets
from CODE.tw_g.materialize import materialize_foundation


INITIAL_CAPITAL = 1_000_000.0


def locked_composition(lock: Mapping[str, object], *, composition_override: Mapping[str, object] | None = None) -> dict[str, dict[str, float]]:
    """Return the Stage-1 composition and categorically reject a Stage-2 override."""
    if composition_override is not None:
        raise ValueError("Stage 2 may not override G_COMPOSITION_STAGE_LOCK composition")
    pools = lock.get("selected_pool_budgets")
    sensors = lock.get("selected_sensor_weights")
    if not isinstance(pools, Mapping) or not isinstance(sensors, Mapping):
        raise ValueError("G_COMPOSITION_STAGE_LOCK lacks composition weights")
    return {
        "pool_budgets": validate_pool_budgets({str(key): float(value) for key, value in pools.items()}),
        "sensor_weights": {str(key): float(value) for key, value in sensors.items()},
    }


def yearly_reset_proxy(capped_trades: pd.DataFrame, *, initial_capital: float = INITIAL_CAPITAL) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Equal-notional independent-trade YEARLY_RESET accounting proxy.

    This applies each year's NT$1m independently and assigns equal notional to
    all frozen independent records in that year. It deliberately does not
    claim overlapping-trade allocation, cash, or an executable portfolio NAV.
    """
    required = {"signal_date", "cap_equivalent_return", "current_cap"}
    if missing := required - set(capped_trades.columns):
        raise ValueError(f"capped trade ledger missing columns: {sorted(missing)}")
    frame = capped_trades.copy()
    frame["signal_date"] = pd.to_datetime(frame["signal_date"], errors="raise").dt.normalize()
    frame["cap_equivalent_return"] = pd.to_numeric(frame["cap_equivalent_return"], errors="raise")
    frame["current_cap"] = pd.to_numeric(frame["current_cap"], errors="raise")
    frame["year"] = frame["signal_date"].dt.year
    annual_rows: list[dict[str, object]] = []
    path_rows: list[dict[str, object]] = []
    for year, rows in frame.groupby("year", sort=True):
        trade_count = len(rows)
        notional = initial_capital / trade_count
        daily = rows.groupby("signal_date", as_index=False).agg(
            cap_equivalent_profit_sum=("cap_equivalent_return", "sum"),
            raw_profit_sum=("realized_return", "sum") if "realized_return" in rows.columns else ("cap_equivalent_return", "sum"),
            mean_cap=("current_cap", "mean"),
            trade_count=("current_cap", "size"),
        )
        daily["year"] = int(year)
        daily["starting_capital"] = initial_capital
        daily["daily_profit_ntd"] = daily["cap_equivalent_profit_sum"] * notional
        daily["year_end_value"] = initial_capital + daily["daily_profit_ntd"].cumsum()
        daily["drawdown"] = daily["year_end_value"] / daily["year_end_value"].cummax() - 1.0
        path_rows.extend(daily.to_dict("records"))
        cap_sum = float(rows["cap_equivalent_return"].sum())
        raw = pd.to_numeric(rows.get("realized_return", rows["cap_equivalent_return"]), errors="raise")
        positive_raw = raw.where(raw.gt(0), 0.0)
        missed_upside = (positive_raw * (1.0 - rows["current_cap"])).sum()
        annual_rows.append(
            {
                "year": int(year),
                "starting_capital": initial_capital,
                "trade_count": trade_count,
                "equal_notional_per_trade_ntd": notional,
                "profit_sum_points": cap_sum,
                "yearly_profit_sum_ntd": cap_sum * notional,
                "year_end_value": initial_capital + cap_sum * notional,
                "yearly_return": cap_sum / trade_count,
                "mdd": float(daily["drawdown"].min()),
                "capital_utilization_proxy": float(rows["current_cap"].mean()),
                "idle_cash_proxy": float(1.0 - rows["current_cap"].mean()),
                "missed_upside_points": float(missed_upside),
                "capped_positive_trade_count": int((rows["current_cap"].lt(1.0) & raw.gt(0)).sum()),
                "capped_trade_count": int(rows["current_cap"].lt(1.0).sum()),
                "accounting_basis": "YEARLY_RESET_EQUAL_NOTIONAL_INDEPENDENT_TRADE_PROXY__NOT_PORTFOLIO_NAV",
            }
        )
    return pd.DataFrame(annual_rows), pd.DataFrame(path_rows)


def generate_light_switch_candidates(*, count: int, seed: int) -> list[dict[str, object]]:
    """Generate deterministic bounded variations of existing controls only."""
    if count < 1:
        raise ValueError("candidate count must be positive")
    defaults = GEngineControls()
    candidates: list[dict[str, object]] = [{"candidate_id": "LIGHT_SWITCH_BASELINE", "controls": defaults}]
    random = Random(seed)
    choices = {
        "yellow_stress_breadth": (0.4, 0.5, 0.6), "yellow_velocity": (70.0, 75.0, 80.0),
        "orange_stress_breadth": (1.25, 1.5, 1.75), "orange_min_non_p7_pools": (2, 3),
        "orange_velocity": (85.0, 90.0, 95.0), "orange_min_velocity_pools": (2, 3),
        "orange_extreme_percentile": (98.5, 99.5), "orange_secondary_percentile": (92.5, 95.0), "orange_secondary_count": (2, 3),
        "pressure_decay": (0.90, 0.93, 0.96), "pressure_increment": (2.0, 3.0, 4.0), "pressure_red": (15.0, 20.0, 25.0),
        "red_velocity": (92.5, 95.0, 97.5), "fast_red_min_pools": (2, 3), "fast_red_min_accelerations": (1, 2),
        "extreme_red_velocity": (97.5, 99.0), "extreme_red_min_pools": (2, 3),
        "catastrophic_percentile": (98.5, 99.5), "catastrophic_sensor_count": (2, 3),
        "single_pool_percentile": (92.5, 95.0), "single_pool_sensor_count": (2, 3), "single_pool_velocity": (97.5, 99.0), "single_pool_confirmation_observations": (1, 2),
        "p1_acceleration_velocity": (85.0, 90.0, 95.0), "p1_acceleration_ratio": (1.25, 1.5, 1.75),
        "p1_p3_window_max": (3, 5), "p1_p3_deterioration": (15.0, 20.0, 25.0),
        "p1_p3_velocity": (85.0, 90.0, 95.0), "p1_p3_strong_velocity": (90.0, 95.0, 97.5),
    }
    for index in range(1, count):
        override = {name: random.choice(values) for name, values in choices.items()}
        controls = validate_engine_controls(replace(defaults, **override))
        candidates.append({"candidate_id": f"LIGHT_SWITCH_{index:03d}", "controls": controls})
    return candidates


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage-lock", type=Path, required=True)
    parser.add_argument("--daily-ledger", type=Path, required=True)
    parser.add_argument("--historical-risks", type=Path, required=True)
    parser.add_argument("--certification", type=Path, required=True)
    parser.add_argument("--trade-ledger", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--candidate-count", type=int, default=48)
    parser.add_argument("--seed", type=int, default=20260919)
    args = parser.parse_args()
    if args.output_dir.exists():
        raise ValueError(f"output directory already exists: {args.output_dir}")
    lock = json.loads(args.stage_lock.read_text(encoding="utf-8"))
    composition = locked_composition(lock)
    daily = pd.read_csv(args.daily_ledger, keep_default_na=False)
    risks = pd.read_csv(args.historical_risks, low_memory=False)
    certification = pd.read_csv(args.certification, keep_default_na=False)
    trades = pd.read_csv(args.trade_ledger, low_memory=False)
    assert_pre_2026_only(daily["decision_date"])
    assert_pre_2026_only(trades["signal_date"])
    selected_sensor_weights = composition["sensor_weights"]
    current_weights = dict(zip(certification["sensor_id"].astype(str), pd.to_numeric(certification["sensor_weight"], errors="raise"), strict=True))
    if any(abs(current_weights.get(sensor, -1.0) - weight) > 1e-9 for sensor, weight in selected_sensor_weights.items()):
        raise ValueError("selected certification does not match locked Stage-1 sensor weights")
    args.output_dir.mkdir(parents=True)
    metrics: list[dict[str, object]] = []
    annual_rows: list[pd.DataFrame] = []
    candidates = generate_light_switch_candidates(count=args.candidate_count, seed=args.seed)
    with TemporaryDirectory(prefix="twg-stage2-") as temp:
        for candidate in candidates:
            replay = materialize_foundation(
                decision_dates=daily["decision_date"].astype(str).tolist(), fred_l1=pd.DataFrame(), additional_risks=risks,
                certification=certification, output_dir=Path(temp) / str(candidate["candidate_id"]), source_hashes={},
                source_evidence_verified=True, pool_budgets=composition["pool_budgets"], engine_controls=candidate["controls"], write_artifacts=False,
            )
            g_ledger = replay["daily_g_ledger_frame"]
            capped = apply_g_cap(trades, g_ledger)
            annual, _ = yearly_reset_proxy(capped)
            summary, _ = independent_trade_summary(capped)
            switch_turnover = int(g_ledger["g_state"].ne(g_ledger["g_state"].shift()).sum() - 1)
            metrics.append({
                "candidate_id": candidate["candidate_id"],
                "mean_yearly_return": float(annual["yearly_return"].mean()),
                "median_yearly_return": float(annual["yearly_return"].median()),
                "worst_yearly_return": float(annual["yearly_return"].min()),
                "mean_year_end_value": float(annual["year_end_value"].mean()),
                "worst_mdd": float(annual["mdd"].min()),
                "mean_capital_utilization_proxy": float(annual["capital_utilization_proxy"].mean()),
                "mean_idle_cash_proxy": float(annual["idle_cash_proxy"].mean()),
                "missed_upside_points": float(annual["missed_upside_points"].sum()),
                "capped_positive_trade_count": int(annual["capped_positive_trade_count"].sum()),
                "state_switch_turnover": switch_turnover,
                "cap_equivalent_profit_sum": float(summary.iloc[0]["cap_equivalent_profit_sum"]),
            })
            annual_rows.append(annual.assign(candidate_id=candidate["candidate_id"]))
    metrics_frame = pd.DataFrame(metrics)
    for metric in ("mean_yearly_return", "median_yearly_return", "worst_yearly_return"):
        metrics_frame[f"{metric}_rank"] = metrics_frame[metric].rank(method="average", pct=True)
    metrics_frame["stage2_primary_score"] = (
        0.50 * metrics_frame["mean_yearly_return_rank"] + 0.25 * metrics_frame["median_yearly_return_rank"] + 0.25 * metrics_frame["worst_yearly_return_rank"]
    )
    selected = metrics_frame.sort_values(["stage2_primary_score", "worst_mdd", "candidate_id"], ascending=[False, False, True], kind="mergesort").iloc[0].to_dict()
    selected_candidate = next(item for item in candidates if item["candidate_id"] == selected["candidate_id"])
    metrics_frame.sort_values("candidate_id", kind="mergesort").to_csv(args.output_dir / "light_switch_candidate_metrics.csv", index=False)
    pd.concat(annual_rows, ignore_index=True).sort_values(["candidate_id", "year"], kind="mergesort").to_csv(args.output_dir / "light_switch_yearly_reset.csv", index=False)
    pd.DataFrame([{"candidate_id": item["candidate_id"], **asdict(item["controls"])} for item in candidates]).to_csv(args.output_dir / "light_switch_candidate_controls.csv", index=False)
    result = {
        "lock_id": "G_LIGHT_SWITCH_STAGE2_RESULT", "status": "CANDIDATE_SELECTED_NOT_LIFECYCLE_FREEZE",
        "composition_lock_sha256": _sha256(args.stage_lock), "selected_candidate_id": selected["candidate_id"],
        "selected_controls": asdict(selected_candidate["controls"]), "selected_metrics": selected,
        "yearly_reset_basis": "NT$1,000,000 equal-notional independent-trade proxy; not portfolio NAV",
        "prohibited": ["composition mutation", "cap mapping mutation", "Recovery Wave 2 mutation", "2026 outcomes"],
    }
    (args.output_dir / "G_LIGHT_SWITCH_STAGE2_RESULT.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
