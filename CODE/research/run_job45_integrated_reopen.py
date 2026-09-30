"""Matched current-carrier Job4.5 integrated research replay (2017-2025 only)."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job4_corrective_research as inherited
from CODE.research.job45_integrated_score import challenger, ownership_bridge
from CODE.research.run_job4_capital_priority import ROOT as SOURCE_ROOT, load_carrier, priority_scores
from CODE.research.run_job45_integrated_portfolio_engine import (
    RESEARCH_EXECUTION_ABSTRACTION, replay_year_target_weight,
)


ROOT = Path("DATA/derived/job45_integrated_reopen_20260930")
TASK = "JOB4_5-INTEGRATED-RUN1-IM-DUALPOOL-DYNAMICK-ADDON-REOPEN-20260930"
BASELINE = "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_replay_fingerprint(path: Path, current: dict[str, object]) -> None:
    """Preserve a failed pre-replay pin; never overwrite a material replay pin."""
    if path.exists():
        previous = json.loads(path.read_text(encoding="utf-8"))
        if previous != current:
            material = [
                child for child in path.parent.rglob("*") if child.is_file()
                and child.name not in {path.name, "pre_replay_fingerprint_history.json"}
            ]
            if material:
                raise ValueError(f"CANDIDATE_FINGERPRINT_DRIFT {path.parent.name}")
            history_path = path.parent / "pre_replay_fingerprint_history.json"
            history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else []
            prior_hash = sha(path)
            if not any(item["prior_sha256"] == prior_hash for item in history):
                history.append({"prior_sha256": prior_hash, "prior_fingerprint": previous,
                                "disposition": "SUPERSEDED_BEFORE_FIRST_REPLAY_YEAR"})
            history_path.write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")
    path.write_text(json.dumps(current, indent=2) + "\n", encoding="utf-8")

def candidate_catalog() -> dict[str, dict[str, object]]:
    """Predeclared matched mechanisms; no calendar-year tuning."""
    base: dict[str, object] = {
        "score_mode": "OWNERSHIP_BRIDGE", "pool_mode": "NONE",
        "dynamic_soft_slots": False, "dynamic_base_slots": 1,
        "contingency_action_reserve": False,
        "run1_weak_entry_first": True,
        "g_interaction_profile": "K_RECENTDOWN5_WEAK2_CONTRACT",
        "replacement_enabled": True,
        "early_exit_score_drop_ratio": 0.10,
        "staged_g_contingency": False,
        "staged_g_contract": False,
        "repeat_add_priority_enabled": True,
        "stock_early_exit_enabled": True,
    }
    rows = {
        "LEGACY_K1_MAIN": {"score_mode": "LEGACY"},
        "BRIDGE_K1_MAIN": {},
        "DEDUP_K1_MAIN": {"score_mode": "MINIMAL_DEDUP"},
        "DEDUP_INT_K1_MAIN": {"score_mode": "DEDUP_PLUS_INTERACTION"},
        "BRIDGE_K3_MAIN": {"dynamic_base_slots": 3},
        "BRIDGE_K5_MAIN": {"dynamic_base_slots": 5},
        "BRIDGE_K1_V3_MAIN": {},
        "NO_REPEAT_K1_MAIN": {"score_mode": "NO_REPEAT"},
        "BRIDGE_SOFT_MAIN": {"dynamic_soft_slots": True},
        "BRIDGE_SOFT_STRICT_ACT": {"dynamic_soft_slots": True, "pool_mode": "STRICT_NO_MAIN"},
        "BRIDGE_SOFT_FORCED_ACT": {"dynamic_soft_slots": True, "pool_mode": "FORCED"},
        "BRIDGE_SOFT_SAFE_MAIN": {"dynamic_soft_slots": True, "contingency_action_reserve": True},
        "BRIDGE_SOFT_V3_MAIN": {"dynamic_soft_slots": True,
                                 "contingency_action_reserve": True},
        "BRIDGE_SOFT_STAGED_MAIN": {"dynamic_soft_slots": True,
                                     "contingency_action_reserve": True,
                                     "staged_g_contingency": True},
        "BRIDGE_SOFT_STAGED_CONTRACT_MAIN": {"dynamic_soft_slots": True,
                                              "contingency_action_reserve": True,
                                              "staged_g_contingency": True,
                                              "staged_g_contract": True},
        "BRIDGE_SOFT_STAGED_CONTRACT_DIAGNOSTIC": {"dynamic_soft_slots": True,
                                                    "contingency_action_reserve": True,
                                                    "staged_g_contingency": True,
                                                    "staged_g_contract": True},
        "BRIDGE_SOFT_SAFE_STRICT_ACT": {"dynamic_soft_slots": True, "contingency_action_reserve": True,
                                        "pool_mode": "STRICT_NO_MAIN"},
        "BRIDGE_SOFT_SAFE_FORCED_ACT": {"dynamic_soft_slots": True, "contingency_action_reserve": True,
                                        "pool_mode": "FORCED"},
        "BRIDGE_SOFT_NO_REPLACEMENT": {"dynamic_soft_slots": True, "replacement_enabled": False},
        "BRIDGE_SOFT_NO_REPEAT": {"dynamic_soft_slots": True, "score_mode": "NO_REPEAT"},
        "BRIDGE_SOFT_NO_WEAK_EXIT": {"dynamic_soft_slots": True, "run1_weak_entry_first": False},
        "BRIDGE_SOFT_SAFE_NO_REPLACEMENT": {"dynamic_soft_slots": True,
                                            "contingency_action_reserve": True,
                                            "replacement_enabled": False},
        "BRIDGE_SOFT_SAFE_NO_REPEAT_PRIORITY": {"dynamic_soft_slots": True,
                                                 "contingency_action_reserve": True,
                                                 "score_mode": "NO_REPEAT"},
        "BRIDGE_SOFT_SAFE_NO_EARLY_EXIT": {"dynamic_soft_slots": True,
                                           "contingency_action_reserve": True,
                                           "early_exit_score_drop_ratio": None},
        "BRIDGE_SOFT_SAFE_NO_WEAK_ENTRY": {"dynamic_soft_slots": True,
                                            "contingency_action_reserve": True,
                                            "run1_weak_entry_first": False},
        "BRIDGE_SOFT_SAFE_G_NONE": {"dynamic_soft_slots": True,
                                    "contingency_action_reserve": True,
                                    "g_interaction_profile": "NONE"},
        "BRIDGE_SOFT_SAFE_NO_EARLY_EXIT_EXECUTION": {"dynamic_soft_slots": True,
                                                       "contingency_action_reserve": True,
                                                       "stock_early_exit_enabled": False},
        "BRIDGE_SOFT_SAFE_NO_REPEAT_ORDER_PRIORITY": {"dynamic_soft_slots": True,
                                                        "contingency_action_reserve": True,
                                                        "repeat_add_priority_enabled": False},
        "BRIDGE_SOFT_SAFE_NO_REPEAT_FULL": {"dynamic_soft_slots": True,
                                             "contingency_action_reserve": True,
                                             "score_mode": "NO_REPEAT",
                                             "repeat_add_priority_enabled": False},
    }
    return {name: {**base, **delta} for name, delta in rows.items()}


def assemble_rows(main: pd.DataFrame, broad: pd.DataFrame, *, include_activation: bool) -> pd.DataFrame:
    """Keep fixed Select075 main identities and disjoint pre-Select V3 candidates."""
    retained = main.copy()
    retained["candidate_pool"] = "MAIN"
    if not include_activation:
        return retained
    activation = broad.loc[~broad.index.isin(main.index)].copy()
    activation["candidate_pool"] = "ACTIVATION"
    joined = pd.concat([retained, activation]).sort_index(kind="mergesort")
    if joined.index.has_duplicates:
        raise ValueError("DUAL_POOL_IDENTITY_DUPLICATE")
    return joined


def run_cell(
    name: str, config: dict[str, object], main_bridge: pd.DataFrame,
    broad_bridge: pd.DataFrame, yellow: pd.DataFrame, original: pd.DataFrame,
    labels: pd.DataFrame, markets: dict[int, pd.DataFrame], *, cost_bps: float,
) -> str:
    if cost_bps not in {5.0, 10.0, 25.0}:
        raise ValueError("UNAUTHORIZED_COST_CELL")
    cell_id = name if cost_bps == 10.0 else f"{name}_COST{int(cost_bps):02d}"
    destination = ROOT / "replays" / cell_id
    destination.mkdir(parents=True, exist_ok=True)
    score_mode = str(config["score_mode"])
    pool_mode = str(config["pool_mode"])
    scored = assemble_rows(
        challenger(main_bridge, score_mode), challenger(broad_bridge, score_mode),
        include_activation=pool_mode != "NONE",
    )
    input_fingerprint = {
        "task_id": TASK, "candidate_id": cell_id, "config": config,
        "cost_bps": cost_bps,
        "fixed_v4_source_fingerprint_sha256": sha(
            SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json"
        ),
        "scored_frame_sha256": inherited.frame_hash(scored),
        "engine_sha256": sha(Path("CODE/research/run_job45_integrated_portfolio_engine.py")),
        "scorer_sha256": sha(Path("CODE/research/job45_integrated_score.py")),
        "runner_sha256": sha(Path("CODE/research/run_job45_integrated_reopen.py")),
        "main_rows": len(main_bridge), "activation_rows": len(scored) - len(main_bridge),
        "status": "PIT_PROXY_RESEARCH_ONLY_NOT_FROZEN", "uses_2026_outcomes": False,
    }
    fingerprint_path = destination / "candidate_input_fingerprint.json"
    write_replay_fingerprint(fingerprint_path, input_fingerprint)

    def monitored(trades, market, caps, sessions, **kwargs):
        nav, events, exposure, stats = replay_year_target_weight(
            trades, market, caps, sessions, **kwargs,
            strict_total_action_budget=10, strict_cap_first=True,
            run1_weak_entry_first=bool(config["run1_weak_entry_first"]),
            g_interaction_profile=str(config["g_interaction_profile"]),
            dynamic_base_slots=int(config["dynamic_base_slots"]),
            dynamic_soft_slots=bool(config["dynamic_soft_slots"]),
            contingency_action_reserve=bool(config["contingency_action_reserve"]),
            staged_g_contingency=bool(config["staged_g_contingency"]),
            staged_g_contract=bool(config["staged_g_contract"]),
            dynamic_replacement_margin=0.25,
            replacement_enabled=bool(config["replacement_enabled"]),
            repeat_add_priority_enabled=bool(config["repeat_add_priority_enabled"]),
            stock_early_exit_enabled=bool(config["stock_early_exit_enabled"]),
            dynamic_allocation_power=1.0,
            weak_single_proof_sessions=5, weak_repeat_proof_sessions=3,
            entry_pool_quantile=0.90, priority_mode="CONVICTION",
            no_trade_band_bps=25.0,
            early_exit_score_drop_ratio=config["early_exit_score_drop_ratio"],
            replacement_advantage_ratio=0.25,
            activation_mode=pool_mode,
            execution_abstraction=RESEARCH_EXECUTION_ABSTRACTION,
        )
        if int(stats["maximum_total_actions_per_day"]) > 10:
            raise ValueError("STRICT_TOTAL_ACTION10_VIOLATION")
        if not bool(stats["all_open_cap_invariants_pass"]) or int(stats["cap_shortfall_sessions"]):
            raise ValueError("G_RED_CAP_VIOLATION")
        year = int(sessions[0].year)
        (destination / "nav").mkdir(exist_ok=True)
        (destination / "events").mkdir(exist_ok=True)
        nav.to_csv(destination / "nav" / f"{year}.csv", index=False)
        events.to_csv(destination / "events" / f"{year}.csv.gz", index=False, compression="gzip")
        print("YEAR_DONE", cell_id, year, flush=True)
        return nav, events, exposure, stats

    try:
        annual, _, _ = gxm.replay_candidate(
            candidate_id=cell_id, scored_trades=scored, g=yellow, g_profile=cell_id,
            markets=markets, source=gxm.DEFAULT_SOURCE, original_g=original,
            output_root=ROOT, diagnostic_labels=labels,
            transaction_cost_bps=cost_bps, replay_function=monitored,
        )
    except ValueError as error:
        if "STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE" not in str(error):
            raise
        rejection = {
            "task_id": TASK, "candidate_id": cell_id, "status": "REJECTED_HARD_ACTION10_G_LIFECYCLE",
            "reason": str(error), "canonical": False, "uses_2026_outcomes": False,
            "partial_sha256": {
                path.relative_to(destination).as_posix(): sha(path)
                for path in sorted(destination.rglob("*")) if path.is_file()
                and path.name != "feasibility_rejection.json"
            },
        }
        (destination / "feasibility_rejection.json").write_text(
            json.dumps(rejection, indent=2) + "\n", encoding="utf-8"
        )
        return "REJECTED_HARD_ACTION10_G_LIFECYCLE"
    wealth = float(np.prod(1.0 + pd.to_numeric(annual.yearly_return)))
    if not bool(annual.all_open_cap_invariants_pass.all()) or int(annual.cap_shortfall_sessions.sum()):
        raise ValueError(f"G_RED_CAP_VIOLATION {cell_id}")
    if int(annual.maximum_total_actions_per_day.max()) > 10:
        raise ValueError(f"STRICT_TOTAL_ACTION10_VIOLATION {cell_id}")
    print("CELL_DONE", cell_id, "wealth", wealth, flush=True)
    return "COMPLETED_GUARDS_PASS"


def main() -> None:
    catalog = candidate_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", nargs="+", choices=tuple(catalog), required=True)
    parser.add_argument("--cost-bps", type=float, choices=(5.0, 10.0, 25.0), default=10.0)
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "candidate_catalog.json").write_text(json.dumps(catalog, indent=2) + "\n", encoding="utf-8")
    v3, select, yellow, original, labels, markets = load_carrier()
    main_scored = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    source_pin = json.loads((SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json").read_text(encoding="utf-8"))
    if inherited.frame_hash(main_scored) != source_pin["scored_frame_sha256"]:
        raise ValueError("FIXED_V4_SOURCE_DRIFT")
    broad_scored = priority_scores(v3, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    main_bridge = ownership_bridge(select, main_scored, yellow)
    broad_bridge = ownership_bridge(v3, broad_scored, yellow)
    disposition_path = ROOT / "replay_dispositions.csv"
    dispositions = pd.read_csv(disposition_path).to_dict("records") if disposition_path.exists() else []
    for name in args.candidates:
        print("CELL_START", name, args.cost_bps, flush=True)
        result = run_cell(name, catalog[name], main_bridge, broad_bridge, yellow, original,
                          labels, markets, cost_bps=args.cost_bps)
        dispositions = [row for row in dispositions if not (
            row["candidate_id"] == name and float(row["cost_bps"]) == args.cost_bps
        )]
        dispositions.append({"candidate_id": name, "cost_bps": args.cost_bps, "status": result})
        pd.DataFrame(dispositions).to_csv(disposition_path, index=False)
        print("CELL_RESULT", name, result, flush=True)


if __name__ == "__main__":
    main()
