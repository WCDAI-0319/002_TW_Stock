"""Job4.5 Action10 compound-return research runner."""

from __future__ import annotations

import argparse
import hashlib
import inspect
import itertools
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job4_corrective_research as inherited
from CODE.research.run_job4_capital_priority import (
    ROOT as SOURCE_ROOT,
    load_carrier,
    priority_scores,
)
from CODE.research.run_job4_target_weight_portfolio import (
    RESEARCH_EXECUTION_ABSTRACTION,
    replay_year_target_weight,
)


ROOT = Path("DATA/derived/job45_action10_reopen_20260929")
TASK = "JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929"
BASELINE = "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT"
PRIMARY_COST_BPS = 10.0
SENSITIVITY_COST_BPS = (5.0, 10.0, 25.0)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def function_source_sha(function) -> str:
    source = inspect.getsource(function).replace("\r\n", "\n")
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def factorial_candidates() -> pd.DataFrame:
    """Return the declared four-mechanism factorial search matrix."""
    rows: list[dict[str, object]] = []
    for pool, routing, early_exit, replacement in itertools.product((False, True), repeat=4):
        candidate_id = "A10_" + "".join(
            f"{label}{int(value)}"
            for label, value in zip("PREN", (pool, routing, early_exit, replacement))
        )
        rows.append(
            {
                "candidate_id": candidate_id,
                "pool_compression": pool,
                "capital_routing": routing,
                "early_exit": early_exit,
                "replacement_suppression": replacement,
                "entry_pool_quantile": 0.75 if pool else 0.0,
                "priority_mode": "OPPORTUNISTIC_ADD_REDUCE" if routing else "LARGEST_ERROR",
                "early_exit_score_drop_ratio": 0.25 if early_exit else np.nan,
                "no_trade_band_bps": 25.0 if replacement else 0.0,
                "replacement_advantage_ratio": 0.10 if replacement else 0.0,
                "routine_action_budget_total": 10,
                "transaction_cost_bps": PRIMARY_COST_BPS,
            }
        )
    return pd.DataFrame(rows).sort_values("candidate_id").reset_index(drop=True)


def candidate_catalog() -> pd.DataFrame:
    """Return factorial candidates plus the bounded integrated neighborhood."""
    factorial = factorial_candidates()
    base = factorial.loc[factorial.candidate_id.eq("A10_P1R1E1N1")].iloc[0].to_dict()
    variants = {
        "A10_Q50": {"entry_pool_quantile": 0.50},
        "A10_Q90": {"entry_pool_quantile": 0.90},
        "A10_D10": {"early_exit_score_drop_ratio": 0.10},
        "A10_D50": {"early_exit_score_drop_ratio": 0.50},
        "A10_B10": {"no_trade_band_bps": 10.0},
        "A10_B50": {"no_trade_band_bps": 50.0},
        "A10_ADV05": {"replacement_advantage_ratio": 0.05},
        "A10_ADV25": {"replacement_advantage_ratio": 0.25},
        "A10_ROUTE_CONVICTION": {"priority_mode": "CONVICTION"},
        "A10_ROUTE_DETERIORATION": {"priority_mode": "DETERIORATION_X_PROFIT"},
        "A10_ROUTE_EVENT": {"priority_mode": "EVENT"},
        "A10_Q90_D10": {
            "entry_pool_quantile": 0.90,
            "early_exit_score_drop_ratio": 0.10,
        },
        "A10_Q90_D10_ROUTE_CONVICTION": {
            "entry_pool_quantile": 0.90,
            "early_exit_score_drop_ratio": 0.10,
            "priority_mode": "CONVICTION",
        },
        "A10_Q90_D10_ADV25": {
            "entry_pool_quantile": 0.90,
            "early_exit_score_drop_ratio": 0.10,
            "replacement_advantage_ratio": 0.25,
        },
        "A10_Q90_D10_ROUTE_CONVICTION_ADV25": {
            "entry_pool_quantile": 0.90,
            "early_exit_score_drop_ratio": 0.10,
            "priority_mode": "CONVICTION",
            "replacement_advantage_ratio": 0.25,
        },
    }
    neighbors = []
    for candidate_id, delta in variants.items():
        config = dict(base)
        config.update(delta)
        config["candidate_id"] = candidate_id
        neighbors.append(config)
    return pd.concat([factorial, pd.DataFrame(neighbors)], ignore_index=True).sort_values(
        "candidate_id"
    ).reset_index(drop=True)


def select_action10_winner(
    candidates: pd.DataFrame,
    *,
    numerical_tolerance: float = 1e-12,
) -> pd.DataFrame:
    """Select compound-return winner(s) after deterministic Action10 filtering."""
    required = {
        "candidate_id",
        "compounded_terminal_wealth",
        "maximum_routine_actions_per_day",
        "all_deterministic_guards_pass",
    }
    if missing := required.difference(candidates.columns):
        raise ValueError(f"candidate matrix missing {sorted(missing)}")
    lawful = candidates.loc[
        candidates.maximum_routine_actions_per_day.le(10)
        & candidates.all_deterministic_guards_pass.astype(bool)
    ].copy()
    if lawful.empty:
        return lawful
    best = float(lawful.compounded_terminal_wealth.max())
    return lawful.loc[
        pd.to_numeric(lawful.compounded_terminal_wealth).sub(best).abs().le(numerical_tolerance)
    ].sort_values("candidate_id").reset_index(drop=True)


def cell_id(candidate_id: str, cost_bps: float) -> str:
    return f"{candidate_id}_COST{int(cost_bps):02d}"


def run_cell(
    config: dict[str, object],
    cost_bps: float,
    rows: pd.DataFrame,
    yellow: pd.DataFrame,
    original: pd.DataFrame,
    labels: pd.DataFrame,
    markets: dict[int, pd.DataFrame],
) -> None:
    family = str(config["candidate_id"])
    name = cell_id(family, cost_bps)
    destination = ROOT / "replays" / name
    destination.mkdir(parents=True, exist_ok=True)
    early = config["early_exit_score_drop_ratio"]
    early_value = None if pd.isna(early) else float(early)
    design = {
        "task_id": TASK,
        "candidate_id": name,
        "candidate_family": family,
        "fixed_target_candidate_id": BASELINE,
        "source_candidate_pin_sha256": sha(
            SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json"
        ),
        "engine_sha256": sha(Path("CODE/research/run_job4_target_weight_portfolio.py")),
        "runner_replay_semantics_sha256": function_source_sha(run_cell),
        "execution_abstraction": RESEARCH_EXECUTION_ABSTRACTION,
        "pool_compression": bool(config["pool_compression"]),
        "capital_routing": bool(config["capital_routing"]),
        "early_exit": bool(config["early_exit"]),
        "replacement_suppression": bool(config["replacement_suppression"]),
        "entry_pool_quantile": float(config["entry_pool_quantile"]),
        "priority_mode": str(config["priority_mode"]),
        "early_exit_score_drop_ratio": early_value,
        "no_trade_band_bps": float(config["no_trade_band_bps"]),
        "replacement_advantage_ratio": float(config["replacement_advantage_ratio"]),
        "routine_action_budget_total": int(config["routine_action_budget_total"]),
        "transaction_cost_bps": float(cost_bps),
        "primary_ranking_cost_bps": PRIMARY_COST_BPS,
        "mandatory_exception_semantics": [
            "INHERITED_LIFECYCLE_EXIT",
            "G_RED_CAP_ENFORCEMENT",
        ],
        "profit_taking_is_routine": True,
        "simultaneous_holdings_cap": None,
        "daily_liquidity_role": "DIAGNOSTIC_ONLY_NOT_A_RESEARCH_SURVIVAL_GATE",
        "status": "PIT_PROXY_RESEARCH_ONLY_NOT_FROZEN",
        "uses_2026_outcomes": False,
    }
    fingerprint = destination / "candidate_input_fingerprint.json"
    if fingerprint.exists():
        previous = json.loads(fingerprint.read_text(encoding="utf-8"))
        identity_fields = {
            "candidate_id",
            "candidate_family",
            "fixed_target_candidate_id",
            "source_candidate_pin_sha256",
            "engine_sha256",
            "execution_abstraction",
            "pool_compression",
            "capital_routing",
            "early_exit",
            "replacement_suppression",
            "entry_pool_quantile",
            "priority_mode",
            "early_exit_score_drop_ratio",
            "no_trade_band_bps",
            "replacement_advantage_ratio",
            "routine_action_budget_total",
            "transaction_cost_bps",
        }
        if any(previous.get(field) != design.get(field) for field in identity_fields):
            raise ValueError("CANDIDATE_IDENTITY_DRIFT " + name)
    fingerprint.write_text(json.dumps(design, indent=2) + "\n", encoding="utf-8")

    def monitored(trades, market, caps, sessions, **kwargs):
        state = gxm._state_map(yellow, sessions)
        ceiling = {
            row.date: (0.01 if row.g_state_for_open in {"YELLOW", "ORANGE"} else 1.0)
            for row in state.itertuples(index=False)
        }
        nav, events, exposure, stats = replay_year_target_weight(
            trades,
            market,
            caps,
            sessions,
            **kwargs,
            no_trade_band_bps=float(config["no_trade_band_bps"]),
            routine_action_budget_total=int(config["routine_action_budget_total"]),
            priority_mode=str(config["priority_mode"]),
            entry_pool_quantile=float(config["entry_pool_quantile"]),
            early_exit_score_drop_ratio=early_value,
            replacement_advantage_ratio=float(config["replacement_advantage_ratio"]),
            execution_abstraction=RESEARCH_EXECUTION_ABSTRACTION,
            per_code_ceiling_by_date=ceiling,
        )
        year = int(sessions[0].year)
        (destination / "nav").mkdir(exist_ok=True)
        (destination / "events").mkdir(exist_ok=True)
        nav.to_csv(destination / "nav" / f"{year}.csv", index=False)
        events.to_csv(destination / "events" / f"{year}.csv.gz", index=False, compression="gzip")
        print("YEAR_DONE", name, year, flush=True)
        return nav, events, exposure, stats

    annual, _, _ = gxm.replay_candidate(
        candidate_id=name,
        scored_trades=rows,
        g=yellow,
        g_profile=name,
        markets=markets,
        source=gxm.DEFAULT_SOURCE,
        original_g=original,
        output_root=ROOT,
        diagnostic_labels=labels,
        transaction_cost_bps=float(cost_bps),
        replay_function=monitored,
    )
    if int(annual.maximum_routine_actions_per_day.max()) > 10:
        raise ValueError("ACTION10_VIOLATION " + name)
    if int(annual.routine_days_over_budget.sum()) != 0:
        raise ValueError("ACTION10_DAY_VIOLATION " + name)
    if not bool(annual.all_open_cap_invariants_pass.all()):
        raise ValueError("G_CAP_VIOLATION " + name)
    if int(annual.cap_shortfall_sessions.sum()) != 0:
        raise ValueError("CAP_SHORTFALL " + name)


def main() -> None:
    matrix = candidate_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", nargs="+", choices=tuple(matrix.candidate_id), required=True)
    parser.add_argument("--cost-bps", nargs="+", type=float, choices=SENSITIVITY_COST_BPS, required=True)
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    factorial_candidates().to_csv(ROOT / "factorial_design.csv", index=False)
    matrix.to_csv(ROOT / "research_candidate_catalog.csv", index=False)
    _, select, yellow, original, labels, markets = load_carrier()
    rows = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    expected = json.loads(
        (SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json").read_text(encoding="utf-8")
    )
    if inherited.frame_hash(rows) != expected["scored_frame_sha256"]:
        raise ValueError("V4_FIXED_TARGET_DRIFT")
    configs = matrix.set_index("candidate_id").to_dict("index")
    for candidate in args.candidates:
        for cost_bps in args.cost_bps:
            print("REPLAY_START", cell_id(candidate, cost_bps), flush=True)
            run_cell(configs[candidate] | {"candidate_id": candidate}, cost_bps, rows, yellow, original, labels, markets)
            print("REPLAY_DONE", cell_id(candidate, cost_bps), flush=True)


if __name__ == "__main__":
    main()
