"""Bounded JOB59R C1/C5 fusion validation on frozen JOB58R evidence."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path

import pandas as pd

from CODE.tw_g.g4_job58r import CANDIDATE_ROSTER, build_causal_candidate_inputs, score_policy
from CODE.tw_g.g4_job59r import FUSION_ROSTER, frozen_fusion_contract, score_fusion
from CODE.tw_g.red_event_registry import build_forward_labels
from CODE.tw_g.run_job58r_crash_regime_tournament import (_candidate_summary, _control_rows, _labels_for_evaluation, _loeo, _pareto, _strict_jsonable, _twg3_states, event_timing_rows)

TASK = "JOB59R-G-C1-C5-FUSION-VALIDATION-20260914"
STAMP = "20260914"


def _hash(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(_strict_jsonable(value), indent=2, allow_nan=False) + "\n", encoding="utf-8")


def run(root: Path) -> dict:
    ledger_path = root / "DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/daily_g_ledger_2017_2025.csv"
    close_path = root / "DATA/derived/tw_g_job48/taiex_close_2017_2025.csv"
    event_path = root / "DATA/derived/tw_g_job48/red_event_registry_2017_2025.csv"
    control_path = root / "RESULTS/JOB58R_G_SHOCK_CONTROL_REGISTRY_20260913.csv"
    job58_contract = root / "RESULTS/JOB58R_G_CANDIDATE_TOURNAMENT_CONTRACT_20260913.json"
    engine_path = root / "CODE/tw_g/engine.py"
    out = root / "RESULTS"; out.mkdir(exist_ok=True)
    ledger = pd.read_csv(ledger_path, parse_dates=["decision_date"])
    close = pd.read_csv(close_path, parse_dates=["observation_date"])
    events = pd.read_csv(event_path).to_dict("records")
    controls = pd.read_csv(control_path)
    hashes = {str(path.relative_to(root)): _hash(path) for path in (ledger_path, close_path, event_path, control_path, job58_contract, engine_path)}
    contract = {"task_id": TASK, "stage": "FROZEN_BEFORE_SCORING", "inherited_job58_contract_sha256": _hash(job58_contract), "reused_event_registry_sha256": hashes[str(event_path.relative_to(root))], "reused_control_registry_sha256": hashes[str(control_path.relative_to(root))], "engine_sha256": hashes[str(engine_path.relative_to(root))], "fusion": frozen_fusion_contract(), "comparators": ["TWG3", "C1_FAST_DAMAGE", "C5_RECOVERY_AWARE"], "uses_2026": False}
    contract["contract_sha256"] = sha256(json.dumps(contract, sort_keys=True).encode()).hexdigest()
    _write_json(out / f"JOB59R_G_FUSION_CONTRACT_{STAMP}.json", contract)
    inputs = build_causal_candidate_inputs(ledger, close)
    close_series = close.set_index("observation_date")["close"].astype(float)
    labels = _labels_for_evaluation(build_forward_labels(close.observation_date, close.close, horizons=(20, 60, 120)))
    states = {"TWG3": _twg3_states(ledger), "C1_FAST_DAMAGE": score_policy(inputs, CANDIDATE_ROSTER["C1_FAST_DAMAGE"]), "C5_RECOVERY_AWARE": score_policy(inputs, CANDIDATE_ROSTER["C5_RECOVERY_AWARE"])}
    states.update({name: score_fusion(inputs, profile) for name, profile in FUSION_ROSTER.items()})
    event_rows, control_rows = [], []
    for name, frame in states.items():
        event_rows.extend(event_timing_rows(frame, close_series, events, name))
        control_rows.extend(_control_rows(frame, controls, name))
    event_df, control_df = pd.DataFrame(event_rows), pd.DataFrame(control_rows)
    comparison = _pareto(pd.DataFrame([_candidate_summary(name, frame, event_df.loc[event_df.candidate == name], control_df, labels, events) for name, frame in states.items()]))
    loeo = _loeo(event_df)
    event_df.to_csv(out / f"JOB59R_G_FUSION_EVENT_TIMING_{STAMP}.csv", index=False)
    control_df.to_csv(out / f"JOB59R_G_FUSION_SHOCK_CONTROL_{STAMP}.csv", index=False)
    comparison.to_csv(out / f"JOB59R_G_FUSION_COMPARISON_{STAMP}.csv", index=False)
    loeo.to_csv(out / f"JOB59R_G_FUSION_LOEO_{STAMP}.csv", index=False)
    fusion = comparison.loc[comparison.candidate.isin(FUSION_ROSTER)]
    credible = fusion.loc[fusion.pareto_non_dominated & fusion.credible, "candidate"].tolist()
    recommendation = "G_FUSION_READY_FOR_USER_SELECTION" if credible else "G_FUSION_NO_CREDIBLE_IMPROVEMENT"
    result = {"task_id": TASK, "terminal_recommendation": recommendation, "contract_sha256": contract["contract_sha256"], "reused_controls": True, "research_only": True, "model_promoted": False, "engine_changed": False, "uses_2026": False, "credible_non_dominated_fusions": credible, "comparison": comparison.to_dict("records")}
    _write_json(out / f"JOB59R_G_FUSION_SUMMARY_{STAMP}.json", result)
    return result


if __name__ == "__main__":
    print(json.dumps(_strict_jsonable(run(Path(__file__).resolve().parents[2])), sort_keys=True, allow_nan=False))
