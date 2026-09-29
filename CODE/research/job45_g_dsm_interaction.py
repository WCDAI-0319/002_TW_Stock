"""Bounded, year-agnostic G×DSM research policies.

Inputs are existing decision-time G cap, its prior-session value, and a
stock-specific loss-plus-score proof observable at the current open.  These
policies never increase or redefine the inherited G cap.
"""
from __future__ import annotations

from dataclasses import dataclass


PROFILES = {
    "NONE", "K_ORANGE2", "K_NONGREEN2", "K_DOWN_WEAK2", "K_FASTDOWN_WEAK2",
    "EXPOSURE_DOWN_WEAK90", "ENTRY_DOWN_Q95", "HOLD_DOWN05",
    "REPLACE_DOWN_MARGIN10", "WINNER_DOWN_UNPROTECT",
    "BREADTH_GREEN_K3", "INTEGRATED_K2_HOLD05",
    "K_ORANGE2_CONTRACT", "K_DOWN_WEAK2_CONTRACT",
    "K_RECENTDOWN5_WEAK2_CONTRACT", "HOLD_RECENTDOWN5_05",
    "INTEGRATED_RECENTDOWN5",
}

CONTRACTING_PROFILES = {
    "K_ORANGE2_CONTRACT", "K_DOWN_WEAK2_CONTRACT",
    "K_RECENTDOWN5_WEAK2_CONTRACT", "INTEGRATED_RECENTDOWN5",
}


@dataclass(frozen=True)
class DailyPolicy:
    admission_quantile: float
    slots: int
    cap_utilization: float
    score_drop_ratio: float | None
    replacement_margin: float
    protect_strong: bool
    g_downgrade: bool
    weak_stock_evidence: bool
    recent_g_downgrade: bool
    contract_excess_slots: bool


def resolve_daily_policy(
    profile: str, *, cap: float, prior_cap: float | None,
    weak_stock_evidence: bool, strong_breadth: int, base_slots: int,
    base_quantile: float, base_score_drop_ratio: float | None,
    base_replacement_margin: float,
    recent_g_downgrade: bool = False,
) -> DailyPolicy:
    if profile not in PROFILES:
        raise ValueError(f"unknown G×DSM research profile: {profile}")
    if not 0 <= cap <= 1 or (prior_cap is not None and not 0 <= prior_cap <= 1):
        raise ValueError("G caps must be inherited values in [0,1]")
    if not 1 <= base_slots <= 10 or strong_breadth < 0:
        raise ValueError("invalid base slots or strong breadth")
    down = prior_cap is not None and cap < prior_cap - 1e-9
    fast_down = down and prior_cap - cap >= 0.25 - 1e-9
    stock_down = down and weak_stock_evidence
    recent_stock_down = recent_g_downgrade and weak_stock_evidence and 0 < cap < 1 - 1e-9
    slots = base_slots
    utilization = 1.0
    quantile = base_quantile
    drop = base_score_drop_ratio
    margin = base_replacement_margin
    protect = True

    if profile in {"K_ORANGE2", "K_ORANGE2_CONTRACT"} and 0 < cap <= 0.5 + 1e-9:
        slots = max(base_slots, 2)
    elif profile == "K_NONGREEN2" and 0 < cap < 1 - 1e-9:
        slots = max(base_slots, 2)
    elif profile in {"K_DOWN_WEAK2", "INTEGRATED_K2_HOLD05", "K_DOWN_WEAK2_CONTRACT"} and stock_down:
        slots = max(base_slots, 2)
    elif profile in {"K_RECENTDOWN5_WEAK2_CONTRACT", "INTEGRATED_RECENTDOWN5"} and recent_stock_down:
        slots = max(base_slots, 2)
    elif profile == "K_FASTDOWN_WEAK2" and fast_down and weak_stock_evidence:
        slots = max(base_slots, 2)
    elif profile == "BREADTH_GREEN_K3" and cap >= 1 - 1e-9 and strong_breadth >= 5:
        slots = max(base_slots, 3)

    if profile == "EXPOSURE_DOWN_WEAK90" and stock_down:
        utilization = 0.9
    if profile == "ENTRY_DOWN_Q95" and down:
        quantile = max(base_quantile, 0.95)
    if profile in {"HOLD_DOWN05", "INTEGRATED_K2_HOLD05"} and down:
        drop = min(base_score_drop_ratio, 0.05) if base_score_drop_ratio is not None else 0.05
    if profile in {"HOLD_RECENTDOWN5_05", "INTEGRATED_RECENTDOWN5"} and recent_stock_down:
        drop = min(base_score_drop_ratio, 0.05) if base_score_drop_ratio is not None else 0.05
    if profile == "REPLACE_DOWN_MARGIN10" and stock_down:
        margin = min(base_replacement_margin, 0.10)
    if profile == "WINNER_DOWN_UNPROTECT" and stock_down:
        protect = False
    return DailyPolicy(quantile, slots, utilization, drop, margin, protect, down,
                       weak_stock_evidence, recent_g_downgrade,
                       profile in CONTRACTING_PROFILES)
