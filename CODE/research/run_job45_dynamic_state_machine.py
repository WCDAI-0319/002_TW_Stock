"""Run the bounded Run1-informed dynamic state-machine candidate matrix."""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
from pathlib import Path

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


ROOT = Path("DATA/derived/job45_dynamic_state_machine_20260929")
TASK = "JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929"
BASELINE = "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT"
PRIMARY_COST_BPS = 10.0


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def classify_candidate_failure(error: ValueError) -> str | None:
    if "STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE" in str(error):
        return "REJECTED_ACTION10_G_CONTRACTION"
    return None


def resume_identity_compatible(previous: dict[str, object], current: dict[str, object]) -> bool:
    """Permit only orchestration/error-recording edits across a partial replay."""
    previous = dict(previous)
    current = dict(current)
    # This flag was added after early partials; absence means the engine's
    # declared default (False), not a different risk/slot mapping.
    previous.setdefault("dynamic_risk_scale_slots", False)
    current.setdefault("dynamic_risk_scale_slots", False)
    previous.setdefault("candidate_family", previous.get("candidate_id"))
    current.setdefault("candidate_family", current.get("candidate_id"))
    fields = set(previous) | set(current)
    return all(
        previous.get(field) == current.get(field)
        for field in fields
        if field != "runner_replay_semantics_sha256"
    )


def replay_candidate_id(candidate_id: str, cost_bps: float) -> str:
    if cost_bps == 10.0:
        return candidate_id
    if cost_bps not in {5.0, 25.0}:
        raise ValueError("only 5, 10 and 25 bps replay costs are authorized")
    return f"{candidate_id}_COST{int(cost_bps):02d}"


def replay_output_id(config: dict[str, object], cost_bps: float) -> str:
    return replay_candidate_id(str(config["candidate_id"]), cost_bps)


def resolve_candidate_family(config: dict[str, object]) -> str:
    value = config.get("candidate_family_id")
    if value is None or (isinstance(value, float) and pd.isna(value)):
        value = config["candidate_id"]
    return str(value)


def mark_invalidated_replay(run_id: str, reason: str) -> Path:
    directory = ROOT / "replays" / run_id
    if not directory.is_dir():
        raise FileNotFoundError(directory)
    inventory = {
        path.relative_to(directory).as_posix(): sha(path)
        for path in sorted(directory.rglob("*"))
        if path.is_file() and path.name != "invalidated_run.json"
    }
    marker = {
        "task_id": TASK,
        "replay_id": run_id,
        "status": "INVALIDATED_PARTIAL_RUN",
        "canonical": False,
        "reason": reason,
        "artifact_sha256": inventory,
        "uses_2026_outcomes": False,
    }
    path = directory / "invalidated_run.json"
    path.write_text(json.dumps(marker, indent=2) + "\n", encoding="utf-8")
    return path


def candidate_catalog() -> pd.DataFrame:
    """Mechanism-first matched cells; no Cartesian hyperparameter sweep."""
    common: dict[str, object] = {
        "entry_pool_quantile": 0.90,
        "early_exit_score_drop_ratio": 0.10,
        "replacement_advantage_ratio": 0.25,
        "priority_mode": "CONVICTION",
        "no_trade_band_bps": 25.0,
        "dynamic_expansion_breadth": 5,
        "dynamic_risk_scale_slots": False,
        "weak_single_proof_sessions": 5,
        "weak_repeat_proof_sessions": 3,
        "dynamic_replacement_margin": 0.25,
        "dynamic_allocation_power": 1.0,
        "strict_total_action_budget": 10,
    }
    rows: list[dict[str, object]] = []

    def add(candidate_id: str, **delta: object) -> None:
        rows.append({"candidate_id": candidate_id, **common, **delta})

    # Matched strict-total baseline and coarse base-slot neighborhood.
    add("DSM_STRICT_A10_CONTROL", dynamic_base_slots=None, dynamic_expansion_slots=None)
    for slots in (1, 3, 5, 8, 10):
        add(f"DSM_K{slots}", dynamic_base_slots=slots, dynamic_expansion_slots=None)

    # G x breadth x K, followed by focused threshold/margin/allocation ablations.
    add("DSM_K5_EXP12_B5", dynamic_base_slots=5, dynamic_expansion_slots=12)
    add("DSM_K5_GSCALED", dynamic_base_slots=5, dynamic_risk_scale_slots=True)
    add("DSM_K5_EXP12_GSCALED_B5", dynamic_base_slots=5, dynamic_expansion_slots=12,
        dynamic_risk_scale_slots=True)
    add("DSM_K8_EXP15_B5", dynamic_base_slots=8, dynamic_expansion_slots=15)
    add("DSM_K5_EXP12_B3", dynamic_base_slots=5, dynamic_expansion_slots=12, dynamic_expansion_breadth=3)
    add("DSM_K5_EXP12_Q75", dynamic_base_slots=5, dynamic_expansion_slots=12, entry_pool_quantile=0.75)
    add("DSM_K5_EXP12_WEAK3", dynamic_base_slots=5, dynamic_expansion_slots=12, weak_single_proof_sessions=3)
    add("DSM_K5_EXP12_MARGIN10", dynamic_base_slots=5, dynamic_expansion_slots=12, dynamic_replacement_margin=0.10)
    add("DSM_K5_EXP12_MARGIN50", dynamic_base_slots=5, dynamic_expansion_slots=12, dynamic_replacement_margin=0.50)
    add("DSM_K5_EXP12_POWER125", dynamic_base_slots=5, dynamic_expansion_slots=12, dynamic_allocation_power=1.25)
    add("DSM_K1_Q75", dynamic_base_slots=1, entry_pool_quantile=0.75)
    add("DSM_K1_MARGIN10", dynamic_base_slots=1, dynamic_replacement_margin=0.10)
    add("DSM_K1_MARGIN50", dynamic_base_slots=1, dynamic_replacement_margin=0.50)
    add("DSM_K1_POWER125", dynamic_base_slots=1, dynamic_allocation_power=1.25)
    add(
        "DSM_K5_EXP12_INTEGRATED",
        dynamic_base_slots=5,
        dynamic_expansion_slots=12,
        dynamic_allocation_power=1.25,
        weak_single_proof_sessions=3,
    )
    add(
        "DSM_K5_EXP12_INTEGRATED_R2",
        dynamic_base_slots=5,
        dynamic_expansion_slots=12,
        dynamic_allocation_power=1.25,
        weak_single_proof_sessions=3,
        candidate_family_id="DSM_K5_EXP12_INTEGRATED",
    )
    return pd.DataFrame(rows).sort_values("candidate_id").reset_index(drop=True)


def interaction_matrix() -> pd.DataFrame:
    """Seven matched cells: strict control plus the six declared interactions."""
    cells = [
        ("CONTROL", "Strict total Action10 matched A10 incumbent replay", "DSM_STRICT_A10_CONTROL", ""),
        ("G_BREADTH_K", "G x opportunity breadth x base/expansion K",
         "DSM_K1;DSM_K3;DSM_K5;DSM_K5_GSCALED;DSM_K5_EXP12_B3;DSM_K5_EXP12_B5;DSM_K5_EXP12_GSCALED_B5;DSM_K8_EXP15_B5",
         "DSM_K5"),
        ("ENTRY_HOLD_WEAK", "Entry threshold x hold tolerance x weak proof",
         "DSM_K5;DSM_K5_EXP12_Q75;DSM_K5_EXP12_WEAK3", "DSM_K5"),
        ("CHALLENGER_HOLD_OPPORTUNITY", "Challenger margin x hold state x opportunity strength",
         "DSM_K5;DSM_K5_EXP12_MARGIN10;DSM_K5_EXP12_MARGIN50", "DSM_K5"),
        ("K_ALLOCATION_IDLE_CASH", "K x bounded allocation concentration x idle cash",
         "DSM_K1;DSM_K3;DSM_K5;DSM_K5_EXP12_POWER125;DSM_K5_EXP12_INTEGRATED_R2", "DSM_K5"),
        ("EXPANSION_G_ACTION10", "Expansion x G contraction x strict total Action10 feasibility",
         "DSM_K5;DSM_K8;DSM_K10;DSM_K5_EXP12_B3;DSM_K5_EXP12_B5;DSM_K5_EXP12_GSCALED_B5;DSM_K8_EXP15_B5", "DSM_K5"),
        ("FULL_INTEGRATION", "Integrated state-machine interaction after matched ablations",
         "DSM_K5;DSM_K5_EXP12_INTEGRATED_R2", "DSM_K5"),
    ]
    return pd.DataFrame(cells, columns=["cell_id", "interaction_family", "candidate_ids", "matched_comparator_ids"])


def run_cell(config: dict[str, object], rows: pd.DataFrame, yellow: pd.DataFrame,
             original: pd.DataFrame, labels: pd.DataFrame, markets: dict[int, pd.DataFrame],
             cost_bps: float = PRIMARY_COST_BPS) -> str:
    config = {
        key: None if isinstance(value, float) and pd.isna(value) else value
        for key, value in config.items()
    }
    candidate_family = resolve_candidate_family(config)
    candidate_id = replay_output_id(config, cost_bps)
    destination = ROOT / "replays" / candidate_id
    destination.mkdir(parents=True, exist_ok=True)
    identity = {
        **config,
        "candidate_family": candidate_family,
        "candidate_id": candidate_id,
        "task_id": TASK,
        "fixed_target_candidate_id": BASELINE,
        "source_candidate_pin_sha256": sha(
            SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json"
        ),
        "scored_frame_sha256": inherited.frame_hash(rows),
        "engine_sha256": sha(Path("CODE/research/run_job4_target_weight_portfolio.py")),
        "runner_replay_semantics_sha256": hashlib.sha256(
            inspect.getsource(run_cell).replace("\r\n", "\n").encode("utf-8")
        ).hexdigest(),
        "execution_abstraction": RESEARCH_EXECUTION_ABSTRACTION,
        "transaction_cost_bps": cost_bps,
        "status": "PIT_PROXY_RESEARCH_ONLY_NOT_FROZEN",
        "uses_2026_outcomes": False,
        "per_code_ceiling": None,
    }
    fingerprint = destination / "candidate_input_fingerprint.json"
    if fingerprint.exists():
        previous = json.loads(fingerprint.read_text(encoding="utf-8"))
        if not resume_identity_compatible(previous, identity):
            raise ValueError(f"CANDIDATE_IDENTITY_DRIFT {candidate_id}")
        if previous.get("runner_replay_semantics_sha256") != identity.get("runner_replay_semantics_sha256"):
            history_path = destination / "candidate_fingerprint_history.json"
            history = json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else []
            old_sha = hashlib.sha256(
                json.dumps(previous, sort_keys=True, separators=(",", ":")).encode("utf-8")
            ).hexdigest()
            if not any(item.get("fingerprint_sha256") == old_sha for item in history):
                history.append({
                    "fingerprint_sha256": old_sha,
                    "prior_fingerprint": previous,
                    "compatible_change": "runner error-classification/persistence wrapper only; engine, carrier, parameters and cost unchanged",
                })
            history_path.write_text(json.dumps(history, indent=2) + "\n", encoding="utf-8")
    fingerprint.write_text(json.dumps(identity, indent=2) + "\n", encoding="utf-8")

    def monitored(trades, market, caps, sessions, **kwargs):
        nav, events, exposure, stats = replay_year_target_weight(
            trades,
            market,
            caps,
            sessions,
            **kwargs,
            strict_total_action_budget=int(config["strict_total_action_budget"]),
            strict_cap_first=bool(config.get("strict_cap_first", False)),
            run1_weak_entry_first=bool(config.get("run1_weak_entry_first", False)),
            g_interaction_profile=str(config.get("g_interaction_profile") or "NONE"),
            dynamic_base_slots=(int(config["dynamic_base_slots"])
                                if pd.notna(config["dynamic_base_slots"]) else None),
            dynamic_expansion_slots=(int(config["dynamic_expansion_slots"])
                                     if pd.notna(config["dynamic_expansion_slots"]) else None),
            dynamic_expansion_breadth=int(config["dynamic_expansion_breadth"]),
            dynamic_risk_scale_slots=bool(config["dynamic_risk_scale_slots"]),
            dynamic_replacement_margin=float(config["dynamic_replacement_margin"]),
            dynamic_allocation_power=float(config["dynamic_allocation_power"]),
            weak_single_proof_sessions=int(config["weak_single_proof_sessions"]),
            weak_repeat_proof_sessions=int(config["weak_repeat_proof_sessions"]),
            entry_pool_quantile=float(config["entry_pool_quantile"]),
            priority_mode=str(config["priority_mode"]),
            no_trade_band_bps=float(config["no_trade_band_bps"]),
            early_exit_score_drop_ratio=float(config["early_exit_score_drop_ratio"]),
            replacement_advantage_ratio=float(config["replacement_advantage_ratio"]),
            execution_abstraction=RESEARCH_EXECUTION_ABSTRACTION,
        )
        if int(stats["maximum_total_actions_per_day"]) > 10:
            raise ValueError(f"ACTION10_TOTAL_VIOLATION {candidate_id}")
        if not bool(stats["all_open_cap_invariants_pass"]) or int(stats["cap_shortfall_sessions"]):
            raise ValueError(f"G_CAP_VIOLATION {candidate_id}")
        year = int(sessions[0].year)
        (destination / "nav").mkdir(exist_ok=True)
        (destination / "events").mkdir(exist_ok=True)
        nav.to_csv(destination / "nav" / f"{year}.csv", index=False)
        events.to_csv(destination / "events" / f"{year}.csv.gz", index=False, compression="gzip")
        print("YEAR_DONE", candidate_id, year, flush=True)
        return nav, events, exposure, stats

    try:
        annual, _, _ = gxm.replay_candidate(
            candidate_id=candidate_id,
            scored_trades=rows,
            g=yellow,
            g_profile=candidate_id,
            markets=markets,
            source=gxm.DEFAULT_SOURCE,
            original_g=original,
            output_root=ROOT,
            diagnostic_labels=labels,
            transaction_cost_bps=cost_bps,
            replay_function=monitored,
        )
    except ValueError as error:
        disposition = classify_candidate_failure(error)
        if disposition is None:
            raise
        partial_inventory = {
            path.relative_to(destination).as_posix(): sha(path)
            for path in sorted(destination.rglob("*"))
            if path.is_file() and path.name != "feasibility_rejection.json"
        }
        rejection = {
            "task_id": TASK,
            "candidate_id": candidate_id,
            "status": disposition,
            "canonical": False,
            "reason": str(error),
            "uses_2026_outcomes": False,
            "partial_artifact_sha256": partial_inventory,
            "decision": "candidate is infeasible under inherited G/lifecycle and hard total Action10; do not relax either constraint",
        }
        (destination / "feasibility_rejection.json").write_text(
            json.dumps(rejection, indent=2) + "\n", encoding="utf-8"
        )
        return disposition
    if (annual.maximum_total_actions_per_day > 10).any():
        raise ValueError(f"ACTION10_TOTAL_VIOLATION {candidate_id}")
    if not annual.all_open_cap_invariants_pass.all() or int(annual.cap_shortfall_sessions.sum()):
        raise ValueError(f"G_CAP_VIOLATION {candidate_id}")
    return "COMPLETED_GUARDS_PASS"


def main() -> None:
    catalog = candidate_catalog()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidates", nargs="+", choices=tuple(catalog.candidate_id), required=True)
    parser.add_argument("--cost-bps", nargs="+", type=float, choices=(5.0, 10.0, 25.0), default=(10.0,))
    args = parser.parse_args()
    ROOT.mkdir(parents=True, exist_ok=True)
    catalog.to_csv(ROOT / "candidate_catalog.csv", index=False)
    interaction_matrix().to_csv(ROOT / "matched_seven_cell_causal_matrix.csv", index=False)
    _, select, yellow, original, labels, markets = load_carrier()
    rows = priority_scores(select, tier_mode="I_X_TIER", repeat_schedule="DIMINISHING_050_025")
    expected = json.loads(
        (SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json").read_text(encoding="utf-8")
    )
    if inherited.frame_hash(rows) != expected["scored_frame_sha256"]:
        raise ValueError("V4_FIXED_TARGET_DRIFT")
    configs = catalog.set_index("candidate_id").to_dict("index")
    disposition_path = ROOT / "candidate_run_dispositions.csv"
    outcomes = (
        pd.read_csv(disposition_path).to_dict("records")
        if disposition_path.exists()
        else []
    )
    for candidate_id in args.candidates:
        for cost_bps in args.cost_bps:
            run_id = replay_candidate_id(candidate_id, cost_bps)
            print("REPLAY_START", run_id, flush=True)
            status = run_cell(
                configs[candidate_id] | {"candidate_id": candidate_id},
                rows,
                yellow,
                original,
                labels,
                markets,
                cost_bps,
            )
            outcomes = [
                row for row in outcomes
                if not (row.get("candidate_id") == run_id and float(row.get("transaction_cost_bps", -1)) == cost_bps)
            ]
            outcomes.append({"candidate_id": run_id, "candidate_family": candidate_id,
                             "transaction_cost_bps": cost_bps, "status": status})
            pd.DataFrame(outcomes).to_csv(disposition_path, index=False)
            print("REPLAY_DONE", run_id, status, flush=True)


if __name__ == "__main__":
    main()
