"""Exact-source Run1 state helpers for the Job4.5 dynamic replay.

Only classifications supported by retained decision-time fields live here.
The retained authority does not provide an exact Monster50 base-D5 failure
predicate, and the current carrier has no mapped ``BALANCED_ADDON`` identities,
so neither is inferred.
"""

from __future__ import annotations


WEAK_FAILURE_STATES = frozenset({"WEAK_IGNITION", "BALANCED_ADDON"})


def is_positive_repeat_confirmation(
    *,
    run_one_state: object,
    ignition_type: object,
    revenue_confirmed: object,
    d72_weak_repeat_pressure: object,
) -> bool:
    """Distinguish positive repeat confirmation from weak-repeat failure."""

    state = str(run_one_state).upper()
    return bool(
        bool(revenue_confirmed)
        and str(ignition_type) == "REPEAT_SAME_LANE_IGNITION"
        and state not in WEAK_FAILURE_STATES
        and not bool(d72_weak_repeat_pressure)
    )


EXACT_D72_TRANSFER_LIMITS = {
    "weak_entry_first": "SUPPORTED",
    "repeat_weak_d3_scope": "SUPPORTED_BY_D72_PRESSURE_FIELD",
    "repeat_weak_d3_trigger": "SUPPORTED_IN_SEPARATE_IDENTITY_RECONSTRUCTION",
    "base_weak_d5_failure_predicate": "UNRESOLVED_DO_NOT_INFER",
    "balanced_addon_mapping": "UNAVAILABLE_ZERO_MAPPED_IDENTITIES",
    "pooled_code_target_exact_lot_exit": "UNAVAILABLE_IN_CURRENT_ENGINE",
}
