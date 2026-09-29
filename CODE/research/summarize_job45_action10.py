"""Summarize Job4.5 Action10 research evidence."""

from __future__ import annotations

import hashlib
import json
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.run_job45_action10_research import select_action10_winner
from CODE.research.run_job4_capital_priority import ROOT as SOURCE_ROOT


ROOT = Path("DATA/derived/job45_action10_reopen_20260929")
REPLAYS = ROOT / "replays"
PRIMARY_COST_BPS = 10
YEARS = tuple(range(2017, 2026))
WINNER = "A10_Q90_D10_ADV25"
CONTROL = "A10_P0R0E0N0"
SERIOUS_SURVIVORS = (
    "A10_Q90_D10_ADV25",
    "A10_Q90_D10_ROUTE_CONVICTION_ADV25",
    "A10_Q90_D10",
    "A10_Q90_D10_ROUTE_CONVICTION",
    "A10_Q90",
    "A10_ROUTE_CONVICTION",
)


def compound_metrics(annual_returns: pd.Series) -> tuple[float, float]:
    values = pd.to_numeric(annual_returns, errors="raise").astype(float)
    if values.empty:
        raise ValueError("annual_returns must not be empty")
    if not np.isfinite(values).all():
        raise ValueError("annual_returns must be finite")
    if (values <= -1.0).any():
        raise ValueError("annual_returns must be greater than -1")

    wealth = float(np.prod(1.0 + values.to_numpy()))
    geometric = float(wealth ** (1.0 / len(values)) - 1.0)
    return wealth, geometric


def action_distribution(nav: pd.DataFrame) -> dict[str, float | int]:
    required = {"routine_action_count", "mandatory_exception_count"}
    missing = required.difference(nav.columns)
    if missing:
        raise ValueError(f"nav missing columns: {sorted(missing)}")
    if nav.empty:
        raise ValueError("nav must not be empty")

    routine = pd.to_numeric(nav["routine_action_count"], errors="raise").astype(float)
    mandatory = pd.to_numeric(nav["mandatory_exception_count"], errors="raise").astype(float)
    if not np.isfinite(routine).all() or not np.isfinite(mandatory).all():
        raise ValueError("action counts must be finite")
    if (routine < 0).any() or (mandatory < 0).any():
        raise ValueError("action counts must be nonnegative")

    return {
        "maximum_routine_actions_per_day": int(routine.max()),
        "p95_routine_actions_per_day": float(routine.quantile(0.95)),
        "mean_routine_actions_per_day": float(routine.mean()),
        "routine_days_over_10": int((routine > 10).sum()),
        "mandatory_exception_count": int(mandatory.sum()),
        "mandatory_exception_days": int((mandatory > 0).sum()),
    }


def factorial_contrasts(
    matrix: pd.DataFrame,
    factors: list[str],
    metric: str,
) -> pd.DataFrame:
    if not factors:
        raise ValueError("at least one factor is required")
    required = set(factors) | {metric}
    missing = required.difference(matrix.columns)
    if missing:
        raise ValueError(f"matrix missing columns: {sorted(missing)}")
    expected_rows = 2 ** len(factors)
    if len(matrix) != expected_rows or matrix[factors].drop_duplicates().shape[0] != expected_rows:
        raise ValueError("factorial matrix must contain each factor combination exactly once")

    values = pd.to_numeric(matrix[metric], errors="raise").astype(float)
    if not np.isfinite(values).all():
        raise ValueError(f"{metric} must be finite")

    coded: dict[str, pd.Series] = {}
    for factor in factors:
        uniques = set(matrix[factor].dropna().unique().tolist())
        if uniques != {False, True} and uniques != {0, 1}:
            raise ValueError(f"factor {factor} must contain boolean low/high levels")
        coded[factor] = matrix[factor].astype(bool).map({False: -1.0, True: 1.0})

    rows: list[dict[str, float | int | str]] = []
    for order in range(1, len(factors) + 1):
        for subset in combinations(factors, order):
            sign = pd.Series(1.0, index=matrix.index)
            for factor in subset:
                sign = sign * coded[factor]
            coefficient = float((values * sign).mean())
            rows.append(
                {
                    "effect": ":".join(subset),
                    "order": order,
                    "coefficient": coefficient,
                    "high_minus_low_effect": 2.0 * coefficient,
                }
            )
    return pd.DataFrame(rows)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replay_dir(candidate: str, cost_bps: int) -> Path:
    return REPLAYS / f"{candidate}_COST{cost_bps:02d}"


def read_events(candidate: str, cost_bps: int, year: int) -> pd.DataFrame:
    path = replay_dir(candidate, cost_bps) / "events" / f"{year}.csv.gz"
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame()


def candidate_summary(candidate: str, cost_bps: int) -> dict[str, object]:
    root = replay_dir(candidate, cost_bps)
    annual = pd.read_csv(root / "yearly_metrics.csv")
    fingerprint = json.loads((root / "candidate_input_fingerprint.json").read_text(encoding="utf-8"))
    if tuple(annual.year.astype(int)) != YEARS:
        raise ValueError(f"YEAR_COVERAGE_DRIFT {candidate} cost={cost_bps}")
    nav = pd.concat(
        [pd.read_csv(root / "nav" / f"{year}.csv") for year in YEARS],
        ignore_index=True,
    )
    event_blocks = [read_events(candidate, cost_bps, year) for year in YEARS]
    events = pd.concat([block for block in event_blocks if not block.empty], ignore_index=True)
    if events.empty:
        mandatory_semantics_valid = True
    else:
        mandatory = events.loc[events.mandatory_exception.astype(bool)].copy()
        lifecycle = mandatory.loc[mandatory.mandatory_reason.eq("INHERITED_LIFECYCLE_EXIT")]
        mandatory_semantics_valid = bool(
            (~(events.routine_action.astype(bool) & events.mandatory_exception.astype(bool))).all()
            and mandatory.event_type.eq("TARGET_DECREASE").all()
            and set(mandatory.mandatory_reason.dropna()).issubset(
                {"INHERITED_LIFECYCLE_EXIT", "G_RED_CAP_ENFORCEMENT"}
            )
            and pd.to_numeric(lifecycle.target_notional, errors="raise").le(1e-7).all()
        )
    wealth, geometric = compound_metrics(annual.yearly_return)
    actions = action_distribution(nav)
    max_cap_shortfall = float(pd.to_numeric(annual.maximum_cap_shortfall).max())
    all_guards = bool(
        actions["maximum_routine_actions_per_day"] <= 10
        and actions["routine_days_over_10"] == 0
        and annual.all_open_cap_invariants_pass.astype(bool).all()
        and int(annual.cap_shortfall_sessions.sum()) == 0
        and max_cap_shortfall <= 1e-6
        and float(pd.to_numeric(nav.cash_close).min()) >= -1e-6
        and mandatory_semantics_valid
        and not bool(fingerprint["uses_2026_outcomes"])
    )
    by_year = annual.set_index("year")
    return {
        "candidate_id": candidate,
        "transaction_cost_bps": cost_bps,
        "compounded_terminal_wealth": wealth,
        "same_chain_geometric_return": geometric,
        "return_2019": float(by_year.loc[2019, "yearly_return"]),
        "return_2024": float(by_year.loc[2024, "yearly_return"]),
        "return_2025": float(by_year.loc[2025, "yearly_return"]),
        "worst_annual_mdd": float(annual.mdd.min()),
        "annual_return_min": float(annual.yearly_return.min()),
        "annual_return_max": float(annual.yearly_return.max()),
        **actions,
        "routine_action_count": int(annual.routine_action_count.sum()),
        "mandatory_exception_count_annual": int(annual.mandatory_exception_count.sum()),
        "admissions_suppressed": int(annual.admissions_suppressed.sum()),
        "early_exit_actions": int(annual.early_exit_actions.sum()),
        "turnover_notional": float(annual.turnover_notional.sum()),
        "mean_idle_cash": float(annual.mean_idle_cash.mean()),
        "mean_target_tracking_error": float(annual.mean_target_tracking_error.mean()),
        "maximum_cap_shortfall": max_cap_shortfall,
        "cap_shortfall_sessions": int(annual.cap_shortfall_sessions.sum()),
        "all_open_cap_invariants_pass": bool(annual.all_open_cap_invariants_pass.astype(bool).all()),
        "cash_nonnegative": bool(float(pd.to_numeric(nav.cash_close).min()) >= -1e-6),
        "mandatory_exception_semantics_valid": mandatory_semantics_valid,
        "coverage_2017_2025": True,
        "uses_2026_outcomes": bool(fingerprint["uses_2026_outcomes"]),
        "all_deterministic_guards_pass": all_guards,
        "fingerprint_sha256": sha256(root / "candidate_input_fingerprint.json"),
    }


def build_primary_summary(catalog: pd.DataFrame) -> pd.DataFrame:
    rows = [candidate_summary(str(candidate), PRIMARY_COST_BPS) for candidate in catalog.candidate_id]
    result = pd.DataFrame(rows).sort_values(
        ["compounded_terminal_wealth", "candidate_id"], ascending=[False, True]
    )
    result.insert(0, "compound_rank", range(1, len(result) + 1))
    return result.reset_index(drop=True)


def build_factorial_effects(primary: pd.DataFrame) -> pd.DataFrame:
    design = pd.read_csv(ROOT / "factorial_design.csv")
    matrix = design.merge(primary, on="candidate_id", validate="one_to_one")
    factors = ["pool_compression", "capital_routing", "early_exit", "replacement_suppression"]
    frames = []
    for metric in (
        "compounded_terminal_wealth",
        "same_chain_geometric_return",
        "routine_action_count",
        "mandatory_exception_count",
        "admissions_suppressed",
        "early_exit_actions",
    ):
        effects = factorial_contrasts(matrix, factors, metric)
        effects.insert(0, "metric", metric)
        frames.append(effects)
    return pd.concat(frames, ignore_index=True)


def build_cost_sensitivity() -> pd.DataFrame:
    rows = [candidate_summary(candidate, cost) for candidate in SERIOUS_SURVIVORS for cost in (5, 10, 25)]
    return pd.DataFrame(rows).sort_values(["candidate_id", "transaction_cost_bps"]).reset_index(drop=True)


def build_attribution() -> tuple[pd.DataFrame, pd.DataFrame]:
    winner_annual = pd.read_csv(replay_dir(WINNER, 10) / "yearly_metrics.csv").set_index("year")
    control_annual = pd.read_csv(replay_dir(CONTROL, 10) / "yearly_metrics.csv").set_index("year")
    attribution_rows: list[dict[str, object]] = []
    destination_rows: list[dict[str, object]] = []
    for year in (2024, 2025):
        events = read_events(WINNER, 10, year)
        early = events.loc[events.early_exit.astype(bool)] if not events.empty else events
        early_dates = set(early.date.astype(str)) if not early.empty else set()
        additions = events.loc[
            events.event_type.eq("TARGET_INCREASE") & events.date.astype(str).isin(early_dates)
        ] if not events.empty else events
        released = float(pd.to_numeric(early.notional).sum()) if not early.empty else 0.0
        redeployed = float(pd.to_numeric(additions.notional).sum()) if not additions.empty else 0.0
        new_redeployed = float(
            pd.to_numeric(additions.loc[additions.newly_valid.astype(bool), "notional"]).sum()
        ) if not additions.empty else 0.0
        w = winner_annual.loc[year]
        c = control_annual.loc[year]
        attribution_rows.append(
            {
                "year": year,
                "winner_return": float(w.yearly_return),
                "action10_control_return": float(c.yearly_return),
                "return_delta_percentage_points": 100.0 * float(w.yearly_return - c.yearly_return),
                "weak_admissions_avoided": int(w.admissions_suppressed),
                "early_exit_actions": int(w.early_exit_actions),
                "early_exit_capital_released_ntd": released,
                "same_day_target_increase_ntd": redeployed,
                "same_day_newly_valid_target_increase_ntd": new_redeployed,
                "routine_action_count": int(w.routine_action_count),
                "maximum_routine_actions_per_day": int(w.maximum_routine_actions_per_day),
                "mandatory_exception_count": int(w.mandatory_exception_count),
            }
        )
        if not additions.empty:
            grouped = additions.groupby(["code", "newly_valid"], as_index=False).agg(
                target_increase_notional_ntd=("notional", "sum"), action_count=("notional", "size")
            ).sort_values(["target_increase_notional_ntd", "code"], ascending=[False, True])
            grouped.insert(0, "year", year)
            grouped.insert(1, "destination_rank", range(1, len(grouped) + 1))
            destination_rows.extend(grouped.to_dict("records"))
    return pd.DataFrame(attribution_rows), pd.DataFrame(destination_rows)


def write_manifest(outputs: list[Path]) -> None:
    replay_outputs = sorted(path for path in REPLAYS.rglob("*") if path.is_file())
    generated_profiles = sorted(
        path for path in (ROOT / "generated_g_profiles").rglob("*") if path.is_file()
    )
    manifest = {
        "task_id": "JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929",
        "primary_ranking_cost_bps": 10,
        "ranking_kpi": "compounded_terminal_wealth_2017_2025_same_chain",
        "routine_action_budget_total": 10,
        "winner": WINNER,
        "uses_2026_outcomes": False,
        "source_files": {
            "engine": {
                "path": "CODE/research/run_job4_target_weight_portfolio.py",
                "sha256": sha256(Path("CODE/research/run_job4_target_weight_portfolio.py")),
            },
            "runner": {
                "path": "CODE/research/run_job45_action10_research.py",
                "sha256": sha256(Path("CODE/research/run_job45_action10_research.py")),
            },
            "source_candidate_pin": {
                "path": (
                    SOURCE_ROOT
                    / "replays"
                    / "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT"
                    / "candidate_input_fingerprint.json"
                ).as_posix(),
                "sha256": sha256(
                    SOURCE_ROOT
                    / "replays"
                    / "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT"
                    / "candidate_input_fingerprint.json"
                ),
            },
        },
        "outputs": [
            {"path": path.as_posix(), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in outputs
        ],
        "replay_output_count": len(replay_outputs),
        "replay_outputs": [
            {"path": path.as_posix(), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in replay_outputs
        ],
        "generated_profile_count": len(generated_profiles),
        "generated_profiles": [
            {"path": path.as_posix(), "sha256": sha256(path), "bytes": path.stat().st_size}
            for path in generated_profiles
        ],
    }
    (ROOT / "research_execution_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )


def main() -> None:
    catalog = pd.read_csv(ROOT / "research_candidate_catalog.csv")
    primary = build_primary_summary(catalog)
    primary_path = ROOT / "primary_candidate_summary.csv"
    primary.to_csv(primary_path, index=False)

    effects = build_factorial_effects(primary)
    effects_path = ROOT / "factorial_interaction_effects.csv"
    effects.to_csv(effects_path, index=False)

    sensitivity = build_cost_sensitivity()
    sensitivity_path = ROOT / "serious_survivor_cost_sensitivity.csv"
    sensitivity.to_csv(sensitivity_path, index=False)

    winner_yearly = pd.read_csv(replay_dir(WINNER, 10) / "yearly_metrics.csv")
    winner_yearly_path = ROOT / "winner_yearly_metrics.csv"
    winner_yearly.to_csv(winner_yearly_path, index=False)

    distribution_rows = []
    for year in YEARS:
        nav = pd.read_csv(replay_dir(WINNER, 10) / "nav" / f"{year}.csv")
        distribution_rows.append({"year": year, **action_distribution(nav)})
    distribution_path = ROOT / "winner_action_distribution.csv"
    pd.DataFrame(distribution_rows).to_csv(distribution_path, index=False)

    attribution, destinations = build_attribution()
    attribution_path = ROOT / "causal_attribution_2024_2025.csv"
    destinations_path = ROOT / "released_capital_destinations_2024_2025.csv"
    attribution.to_csv(attribution_path, index=False)
    destinations.to_csv(destinations_path, index=False)

    guard_columns = [
        "candidate_id", "coverage_2017_2025", "maximum_routine_actions_per_day",
        "routine_days_over_10", "all_open_cap_invariants_pass", "maximum_cap_shortfall",
        "cap_shortfall_sessions", "cash_nonnegative", "uses_2026_outcomes",
        "mandatory_exception_semantics_valid",
        "all_deterministic_guards_pass",
    ]
    guard_path = ROOT / "research_guard_matrix.csv"
    primary[guard_columns].to_csv(guard_path, index=False)

    selected = select_action10_winner(primary, numerical_tolerance=1e-12)
    tied = selected.candidate_id.tolist()
    if tied != [WINNER]:
        raise ValueError(f"WINNER_DRIFT expected={WINNER} actual={tied}")
    winner_row = selected.iloc[0]
    selection = {
        "winner": WINNER,
        "unique_winner": True,
        "sole_ranking_kpi": "compounded_terminal_wealth_2017_2025_same_chain",
        "primary_ranking_cost_bps": 10,
        "compounded_terminal_wealth": float(winner_row.compounded_terminal_wealth),
        "same_chain_geometric_return": float(winner_row.same_chain_geometric_return),
        "numerical_tie_tolerance": 1e-12,
        "serious_survivors": list(SERIOUS_SURVIVORS),
        "status": "RESEARCH_ONLY_NOT_FROZEN",
        "uses_2026_outcomes": False,
    }
    selection_path = ROOT / "winner_selection.json"
    selection_path.write_text(json.dumps(selection, indent=2) + "\n", encoding="utf-8")

    outputs = [
        primary_path, effects_path, sensitivity_path, winner_yearly_path,
        distribution_path, attribution_path, destinations_path, guard_path, selection_path,
    ]
    write_manifest(outputs)
    print(json.dumps(selection, indent=2))


if __name__ == "__main__":
    main()
