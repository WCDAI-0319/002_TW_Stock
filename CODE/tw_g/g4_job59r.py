"""Fixed C1-entry/C5-exit fusion policies for JOB59R research only."""
from __future__ import annotations

from collections import OrderedDict
from dataclasses import dataclass, asdict

import pandas as pd

from CODE.tw_g.g4_job58r import CANDIDATE_ROSTER, STATE_ORDER, validate_candidate_input_frame


@dataclass(frozen=True)
class FusionProfile:
    candidate_id: str
    red_structural_confirmation: bool
    c5_hysteresis_after_red_only: bool
    confirmation_floor: float = 0.38


FUSION_ROSTER = OrderedDict((
    ("F1_C1_ENTRY_C5_EXIT", FusionProfile("F1_C1_ENTRY_C5_EXIT", False, True)),
    ("F2_C1_ENTRY_C5_EXIT_CONFIRM", FusionProfile("F2_C1_ENTRY_C5_EXIT_CONFIRM", True, True)),
    ("F3_C1_FAST_WITH_C5_HYSTERESIS", FusionProfile("F3_C1_FAST_WITH_C5_HYSTERESIS", False, False)),
))


def frozen_fusion_contract() -> dict:
    return {"fusions": [asdict(profile) for profile in FUSION_ROSTER.values()], "entry": "C1_FAST_DAMAGE thresholds and one-step escalation unchanged", "exit": "C5_RECOVERY_AWARE two-session hysteresis", "F2_gate": "structural_stress >= 0.38 immediately before RED", "parameters_selected_on_outcomes": False}


def score_fusion(inputs: pd.DataFrame, profile: FusionProfile) -> pd.DataFrame:
    """Score a predeclared C1-entry/C5-exit composition without event inputs."""
    validate_candidate_input_frame(inputs)
    c1 = CANDIDATE_ROSTER["C1_FAST_DAMAGE"]
    frame = inputs.copy().sort_values("decision_date").reset_index(drop=True)
    price = .50 * frame.price_damage + .30 * frame.price_velocity + .20 * frame.trend_damage
    raw = c1.price_weight * price + c1.structural_weight * frame.structural_stress
    current, recovery, states = "GREEN", 0, []
    names = tuple(STATE_ORDER)
    for _, row in frame.assign(_raw=raw).iterrows():
        value = float(row._raw)
        desired = "RED" if value >= c1.red_threshold else "ORANGE" if value >= c1.orange_threshold else "YELLOW" if value >= c1.yellow_threshold else "GREEN"
        if profile.red_structural_confirmation and desired == "RED" and float(row.structural_stress) < profile.confirmation_floor:
            desired = "ORANGE"
        if STATE_ORDER[desired] > STATE_ORDER[current]:
            recovery = 0
            current = desired if STATE_ORDER[desired] <= STATE_ORDER[current] + 1 else names[STATE_ORDER[current] + 1]
        elif STATE_ORDER[desired] < STATE_ORDER[current]:
            c5_exit_applies = not profile.c5_hysteresis_after_red_only or current == "RED"
            if c5_exit_applies:
                recovery += 1
                if recovery >= 2:
                    current, recovery = desired, 0
            else:
                current, recovery = desired, 0
        else:
            recovery = 0
        states.append(current)
    frame["raw_stress"] = raw.clip(0.0, 1.0)
    frame["state"] = states
    frame["state_severity"] = frame.state.map(STATE_ORDER).astype(int)
    return frame
