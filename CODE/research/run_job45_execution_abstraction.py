"""Replay Job4.5 under the authorized fractional-equivalent research contract."""

from __future__ import annotations

import argparse
import hashlib
import json
from collections.abc import Mapping
from pathlib import Path

import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research.run_job4_capital_priority import (
    ROOT as SOURCE_ROOT,
    load_carrier,
    priority_scores,
)
from CODE.research.run_job4_target_weight_portfolio import (
    RESEARCH_EXECUTION_ABSTRACTION,
    replay_year_target_weight,
)


ROOT = Path("DATA/derived/job45_execution_abstraction_20260929")
TASK = "JOB4_5-RESEARCH-EXECUTION-ABSTRACTION-REOPEN-20260929"
BASELINE = "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT"
RESEARCH_COST_BPS = (5.0, 10.0, 25.0)
FAMILIES = {
    "EXACT": (0.0, None, "EXACT", "TRACK_A_CONTROL"),
    "BAND05": (5.0, None, "EXACT", "TRACK_A_EFFICIENCY"),
    "BAND10": (10.0, None, "EXACT", "TRACK_A_EFFICIENCY"),
    "BUDGET050_ERROR": (5.0, 50, "LARGEST_ERROR", "TRACK_A_EFFICIENCY_NEIGHBOR"),
    "BUDGET100_ERROR": (5.0, 100, "LARGEST_ERROR", "TRACK_A_EFFICIENCY"),
    "BUDGET200_ERROR": (5.0, 200, "LARGEST_ERROR", "TRACK_A_EFFICIENCY_NEIGHBOR"),
    "BUDGET100_EVENT": (5.0, 100, "EVENT", "TRACK_B_ADD_REDUCE"),
    "BUDGET100_CONVICTION": (5.0, 100, "CONVICTION", "TRACK_B_ADD_REDUCE"),
    "BUDGET100_DETERIORATION": (5.0, 100, "DETERIORATION_X_PROFIT", "TRACK_B_ADD_REDUCE"),
    "BUDGET100_PROFIT_HARVEST": (5.0, 100, "PROFIT_HARVEST", "TRACK_B_ADD_REDUCE"),
    "BUDGET100_OPPORTUNISTIC": (5.0, 100, "OPPORTUNISTIC_ADD_REDUCE", "TRACK_B_INTEGRATED_ADD_REDUCE"),
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cell_id(family: str, cost_bps: float) -> str:
    return f"{family}_COST{int(cost_bps):02d}"


def research_candidate_eligible(row: Mapping[str, object]) -> bool:
    """Apply research guards without treating capacity diagnostics as hard gates."""
    return bool(
        row.get("execution_abstraction") == RESEARCH_EXECUTION_ABSTRACTION
        and row.get("g_and_accounting_guard_pass") is True
        and row.get("fixed_v4_pin_match") is True
        and row.get("uses_2026_outcomes") is False
    )


def build_replay_kwargs(
    *,
    band: float,
    budget: int | None,
    mode: str,
    ceiling: dict[pd.Timestamp, float],
    coordinator_kwargs: Mapping[str, object],
) -> dict[str, object]:
    """Bind policy options while preserving the coordinator's single cost input."""
    return {
        **dict(coordinator_kwargs),
        "no_trade_band_bps": band,
        "action_budget_per_side": budget,
        "priority_mode": mode,
        "execution_abstraction": RESEARCH_EXECUTION_ABSTRACTION,
        "per_code_ceiling_by_date": ceiling,
    }


def run_cell(
    family: str,
    cost_bps: float,
    rows: pd.DataFrame,
    yellow: pd.DataFrame,
    original: pd.DataFrame,
    labels: pd.DataFrame,
    markets: dict[int, pd.DataFrame],
) -> None:
    band, budget, mode, track = FAMILIES[family]
    name = cell_id(family, cost_bps)
    dest = ROOT / "replays" / name
    dest.mkdir(parents=True, exist_ok=True)
    design = {
        "task_id": TASK,
        "candidate_id": name,
        "candidate_family": family,
        "track": track,
        "fixed_target_candidate_id": BASELINE,
        "source_candidate_pin_sha256": digest(
            SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json"
        ),
        "engine_sha256": digest(Path("CODE/research/run_job4_target_weight_portfolio.py")),
        "runner_sha256": digest(Path(__file__)),
        "execution_abstraction": RESEARCH_EXECUTION_ABSTRACTION,
        "no_trade_band_bps": band,
        "action_budget_per_side": budget,
        "priority_mode": mode,
        "transaction_cost_bps": cost_bps,
        "yellow_orange_per_code_ceiling": 0.01,
        "exact_intraday_capacity_hard_gate": False,
        "integer_or_board_lot_rounding": False,
        "daily_liquidity_role": "DIAGNOSTIC_SENSITIVITY_ONLY",
        "cost_maturity": "UNCALIBRATED_RESEARCH_SENSITIVITY",
        "status": "PIT_PROXY_RESEARCH_ONLY_NOT_FROZEN",
        "uses_2026_outcomes": False,
    }
    pin = dest / "candidate_input_fingerprint.json"
    if pin.exists() and json.loads(pin.read_text(encoding="utf-8")) != design:
        raise ValueError("CANDIDATE_IDENTITY_DRIFT " + name)
    pin.write_text(json.dumps(design, indent=2) + "\n", encoding="utf-8")

    def monitored(trades, market, caps, sessions, **kwargs):
        state = gxm._state_map(yellow, sessions)
        ceiling = {
            row.date: (0.01 if row.g_state_for_open in {"YELLOW", "ORANGE"} else 1.0)
            for row in state.itertuples(index=False)
        }
        options = build_replay_kwargs(
            band=band,
            budget=budget,
            mode=mode,
            ceiling=ceiling,
            coordinator_kwargs=kwargs,
        )
        nav, events, exposure, stats = replay_year_target_weight(
            trades, market, caps, sessions, **options
        )
        year = int(sessions[0].year)
        (dest / "nav").mkdir(exist_ok=True)
        (dest / "events").mkdir(exist_ok=True)
        nav.to_csv(dest / "nav" / f"{year}.csv", index=False)
        events.to_csv(dest / "events" / f"{year}.csv.gz", index=False, compression="gzip")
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
        transaction_cost_bps=cost_bps,
        replay_function=monitored,
    )
    if not annual.all_open_cap_invariants_pass.all():
        raise ValueError("G_CAP_VIOLATION " + name)
    if annual.cap_shortfall_sessions.sum() != 0:
        raise ValueError("CAP_SHORTFALL " + name)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--families", nargs="+", choices=tuple(FAMILIES), required=True)
    parser.add_argument("--cost-bps", nargs="+", type=float, choices=RESEARCH_COST_BPS, required=True)
    args = parser.parse_args()
    _, select, yellow, original, labels, markets = load_carrier()
    rows = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    expected = json.loads(
        (SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json").read_text(encoding="utf-8")
    )
    from CODE.research import run_job4_corrective_research as inherited

    if inherited.frame_hash(rows) != expected["scored_frame_sha256"]:
        raise ValueError("V4_FIXED_TARGET_DRIFT")
    for family in args.families:
        for cost_bps in args.cost_bps:
            print("REPLAY_START", cell_id(family, cost_bps), flush=True)
            run_cell(family, cost_bps, rows, yellow, original, labels, markets)
            print("REPLAY_DONE", cell_id(family, cost_bps), flush=True)


if __name__ == "__main__":
    main()
