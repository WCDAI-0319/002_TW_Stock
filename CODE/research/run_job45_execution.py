"""Job4.5 matched execution-policy replay on the fixed Job4 V4 carrier."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research.run_job4_capital_priority import (
    ROOT as SOURCE_ROOT,
    load_carrier,
    priority_scores,
)
from CODE.research.run_job4_target_weight_portfolio import replay_year_target_weight


ROOT = Path("DATA/derived/job45_execution_20260929")
BASELINE = "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT"
CELLS = {
    "EXACT_COST10": (0.0, None, "EXACT"),
    "EXACT_COST10_RECONCILED": (0.0, None, "EXACT"),
    "BAND05_COST10": (5.0, None, "EXACT"),
    "BAND10_COST10": (10.0, None, "EXACT"),
    "BAND05_LIQ05_COST10": (5.0, None, "EXACT", 0.05),
    "BAND05_LIQ100_COST10": (5.0, None, "EXACT", 1.0),
    "BAND05_INVENTORY05_EXEC100_COST10": (5.0, None, "EXACT", 1.0, 0.05),
    "BUDGET100_ERROR_COST10": (5.0, 100, "LARGEST_ERROR"),
    "BUDGET100_EVENT_COST10": (5.0, 100, "EVENT"),
    "BUDGET100_CONVICTION_COST10": (5.0, 100, "CONVICTION"),
    "BUDGET100_DETERIORATION_COST10": (5.0, 100, "DETERIORATION_X_PROFIT"),
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_cell(
    name: str,
    rows: pd.DataFrame,
    yellow: pd.DataFrame,
    original: pd.DataFrame,
    labels: pd.DataFrame,
    markets: dict[int, pd.DataFrame],
) -> None:
    parameters = CELLS[name]
    band, budget, mode = parameters[:3]
    liquidity_fraction = parameters[3] if len(parameters) >= 4 else None
    inventory_fraction = parameters[4] if len(parameters) == 5 else None
    dest = ROOT / "replays" / name
    dest.mkdir(parents=True, exist_ok=True)
    design = {
        "task_id": "JOB4_5-EXECUTION-OPTIMIZATION-TRANSITION-REARM-20260929",
        "candidate_id": name,
        "fixed_target_candidate_id": BASELINE,
        "scored_frame_sha256": gxm.frame_hash(rows) if hasattr(gxm, "frame_hash") else None,
        "source_candidate_pin_sha256": digest(SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json"),
        "engine_sha256": digest(Path("CODE/research/run_job4_target_weight_portfolio.py")),
        "runner_sha256": digest(Path(__file__)),
        "no_trade_band_bps": band,
        "action_budget_per_side": budget,
        "priority_mode": mode,
        "transaction_cost_bps": 10.0,
        "liquidity_fraction_prior_session": liquidity_fraction,
        "liquidity_inventory_fraction_prior_session": inventory_fraction,
        "yellow_orange_per_code_ceiling": 0.01,
        "status": "PIT_PROXY_RESEARCH_ONLY_NOT_FROZEN",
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
        nav, events, exposure, stats = replay_year_target_weight(
            trades,
            market,
            caps,
            sessions,
            no_trade_band_bps=band,
            action_budget_per_side=budget,
            priority_mode=mode,
            liquidity_fraction_prior_session=liquidity_fraction,
            liquidity_inventory_fraction_prior_session=inventory_fraction,
            per_code_ceiling_by_date=ceiling,
            **kwargs,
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
        transaction_cost_bps=10.0,
        replay_function=monitored,
    )
    if not annual.all_open_cap_invariants_pass.all():
        raise ValueError("G_CAP_VIOLATION " + name)
    if annual.cap_shortfall_sessions.sum() != 0:
        raise ValueError("CAP_SHORTFALL " + name)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cells", nargs="+", choices=tuple(CELLS), required=True)
    args = parser.parse_args()
    _, select, yellow, original, labels, markets = load_carrier()
    rows = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    expected = json.loads(
        (SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json").read_text(encoding="utf-8")
    )
    from CODE.research import run_job4_corrective_research as inherited

    if inherited.frame_hash(rows) != expected["scored_frame_sha256"]:
        raise ValueError("V4_FIXED_TARGET_DRIFT")
    for name in args.cells:
        print("REPLAY_START", name, flush=True)
        run_cell(name, rows, yellow, original, labels, markets)
        print("REPLAY_DONE", name, flush=True)


if __name__ == "__main__":
    main()
