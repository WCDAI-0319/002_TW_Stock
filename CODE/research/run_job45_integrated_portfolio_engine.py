"""Job4 full-cohort target-weight research portfolio engine.

The frozen upstream lifecycle supplies valid code intervals.  At each open, G
sets total exposure and positive decision-time I*M scores distribute that
exposure across unique valid codes.  This module is research-only and does not
alter the historical residual-capacity engine.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.job45_run1_transfer import is_positive_repeat_confirmation
from CODE.research.job45_g_dsm_interaction import PROFILES as G_INTERACTION_PROFILES, resolve_daily_policy
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.run_job2_block_g_portfolio_nav import (
    INITIAL_CAPITAL,
    _archive_for_year,
    _assert_trade_timing,
    _execution_caps,
    _load_trades,
    sha256,
    yearly_reset_trades_for_year,
)


TOLERANCE = 1e-7
DEFAULT_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
RESEARCH_EXECUTION_ABSTRACTION = "CONTINUOUS_FRACTIONAL_EQUIVALENT"


def validate_development_dates(dates: pd.Series | pd.DatetimeIndex) -> None:
    values = pd.to_datetime(dates, errors="raise")
    if len(values) and values.max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 input detected")


def residual_capacity_funding(*, current_gross: float, nav: float, g_cap: float) -> float:
    """Diagnostic statement of the historical engine's entry-capacity rule."""
    return max(0.0, g_cap * nav - current_gross)


def compress_daily_admissions(
    entries: pd.DataFrame,
    *,
    existing_active_codes: set[str],
    new_code_quantile: float,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return accepted and rejected decision-time entries for one session."""
    if not 0 <= new_code_quantile <= 1:
        raise ValueError("new-code admission quantile must be in [0, 1]")
    if entries.empty or new_code_quantile <= 0:
        return entries.copy(), entries.iloc[0:0].copy()
    required = {"code", "score"}
    if missing := required.difference(entries.columns):
        raise ValueError(f"entries missing {sorted(missing)}")
    rows = entries.copy()
    rows["code"] = rows.code.astype(str)
    rows["score"] = pd.to_numeric(rows.score, errors="raise")
    new_codes = rows.loc[~rows.code.isin(existing_active_codes)].groupby("code").score.max()
    if new_codes.empty:
        return rows, rows.iloc[0:0].copy()
    threshold = float(new_codes.quantile(new_code_quantile))
    accepted_codes = set(new_codes.loc[new_codes.ge(threshold)].index) | set(existing_active_codes)
    accepted = rows.loc[rows.code.isin(accepted_codes)].copy()
    rejected = rows.loc[~rows.code.isin(accepted_codes)].copy()
    return accepted, rejected


def apply_residual_deterioration_exit(
    targets: pd.DataFrame,
    *,
    previous_scores: dict[str, float],
    score_drop_ratio: float,
    execution_enabled: bool = True,
) -> pd.DataFrame:
    """Mark held losing codes whose decision-time score has deteriorated."""
    if not 0 < score_drop_ratio <= 1:
        raise ValueError("score-drop ratio must be in (0, 1]")
    output = targets.copy()
    prior = output.code.map(previous_scores)
    score = pd.to_numeric(output.score, errors="coerce")
    held = pd.to_numeric(output.current_notional, errors="raise").gt(TOLERANCE)
    losing = pd.to_numeric(output.unrealized_return, errors="raise").lt(0)
    valid = output.valid.fillna(False).astype(bool)
    output["early_exit"] = (
        held & losing & valid & prior.notna() & score.le(prior * (1.0 - score_drop_ratio))
    ) if execution_enabled else False
    output.loc[output.early_exit, "target_notional"] = 0.0
    output["delta_notional"] = output.target_notional - output.current_notional
    return output


def suppress_weak_replacement_candidates(
    valid_scores: pd.DataFrame,
    current: pd.DataFrame,
    *,
    prior_at_cap: bool,
    replacement_advantage_ratio: float,
) -> tuple[pd.DataFrame, set[str]]:
    """Exclude unheld challengers that cannot justify replacing a held valid code.

    This filter is evaluated from current holdings on every session, so a weak
    challenger cannot evade the replacement threshold merely by remaining in
    the active signal set after its entry date.
    """
    if not np.isfinite(replacement_advantage_ratio) or replacement_advantage_ratio < 0:
        raise ValueError("replacement advantage ratio must be finite and non-negative")
    output = valid_scores.copy()
    if output.empty or not prior_at_cap or replacement_advantage_ratio <= 0:
        return output, set()
    holdings = current[["code", "current_notional"]].copy()
    holdings["code"] = holdings.code.astype(str)
    holdings["current_notional"] = pd.to_numeric(holdings.current_notional, errors="raise")
    output["code"] = output.code.astype(str)
    output["score"] = pd.to_numeric(output.score, errors="raise")
    joined = output.merge(holdings, on="code", how="left")
    joined["current_notional"] = joined.current_notional.fillna(0.0)
    held = joined.loc[joined.current_notional.gt(TOLERANCE), "score"]
    if held.empty:
        return output, set()
    required = float(held.min()) * (1.0 + replacement_advantage_ratio)
    suppressed = set(
        joined.loc[
            joined.current_notional.le(TOLERANCE) & joined.score.lt(required), "code"
        ].astype(str)
    )
    return output.loc[~output.code.isin(suppressed)].copy(), suppressed


def dynamic_slot_transition(
    valid_scores: pd.DataFrame,
    *,
    current_codes: set[str],
    holding_states: dict[str, str],
    desired_slots: int,
    replacement_margin: float,
    weak_proof_passed_codes: set[str] | None = None,
    weak_entry_allowed_codes: set[str] | None = None,
    strong_ignition_codes: set[str] | None = None,
    strong_override_margin: float = 0.05,
    protect_strong: bool = True,
    contract_excess_slots: bool = False,
    allow_replacement: bool = True,
) -> tuple[pd.DataFrame, dict[str, str]]:
    """Apply persistent entry/hold/replacement transitions to one open.

    By default, desired slots constrain admissions, not existing holdings.
    A W2 opt-in contracts excess non-STRONG holdings after a conditional K
    trigger expires. STRONG protection and inherited G/RED reduction remain
    independent; this is not an unconditional daily Top-K liquidation.
    """
    if desired_slots < 0:
        raise ValueError("desired slots must be non-negative")
    if not np.isfinite(replacement_margin) or replacement_margin < 0:
        raise ValueError("replacement margin must be finite and non-negative")
    if not np.isfinite(strong_override_margin) or strong_override_margin < 0:
        raise ValueError("strong override margin must be finite and non-negative")
    required = {"code", "score"}
    if missing := required.difference(valid_scores.columns):
        raise ValueError(f"valid scores missing {sorted(missing)}")
    scores = valid_scores[["code", "score"]].copy()
    scores["code"] = scores.code.astype(str)
    scores["score"] = pd.to_numeric(scores.score, errors="raise")
    if (~np.isfinite(scores.score) | scores.score.le(0)).any():
        raise ValueError("dynamic slot scores must be finite and positive")
    scores = scores.groupby("code", as_index=False, sort=True).score.max()
    scores = scores.sort_values(["score", "code"], ascending=[False, True]).reset_index(drop=True)
    scores["entry_rank"] = np.arange(1, len(scores) + 1)
    proof_passed = set() if weak_proof_passed_codes is None else {str(code) for code in weak_proof_passed_codes}
    weak_entry_allowed = (
        set()
        if weak_entry_allowed_codes is None
        else {str(code) for code in weak_entry_allowed_codes}
    )
    strong_ignition = set() if strong_ignition_codes is None else {str(code) for code in strong_ignition_codes}
    state_by_code = {str(code): str(state).upper() for code, state in holding_states.items()}
    current = {str(code) for code in current_codes}
    available = set(scores.code)
    rank = scores.set_index("code").entry_rank.to_dict()
    score = scores.set_index("code").score.to_dict()
    states = {code: state_by_code.get(code, "NORMAL") for code in available | current}
    transitions: dict[str, str] = {}
    selected: set[str] = set()

    for code in sorted(current):
        state = states.get(code, "DETERIORATING")
        if code not in available:
            transitions[code] = "EXIT_NO_VALID_CANDIDATE"
        elif state == "DETERIORATING":
            transitions[code] = "EXIT_STOCK_SPECIFIC_DETERIORATION"
        elif state == "WEAK" and code not in proof_passed:
            transitions[code] = "EXIT_WEAK_PROOF_FAILED"
        else:
            selected.add(code)
            transitions[code] = (
                "HOLD_STRONG_PERSISTENCE"
                if state == "STRONG"
                else "HOLD_WEAK_PROOF_PASS"
                if state == "WEAK"
                else "HOLD_RANK_HYSTERESIS"
            )

    if contract_excess_slots and desired_slots > 0:
        while len(selected) > desired_slots:
            replaceable = [code for code in selected if not protect_strong or states.get(code) != "STRONG"]
            if not replaceable:
                break
            weakest = min(replaceable, key=lambda code: (score.get(code, 0.0), code))
            selected.remove(weakest)
            transitions[weakest] = "EXIT_G_CONDITIONED_SLOT_CONTRACTION"

    initial_holding_count = len(selected)
    # D72 is entry-first: an exact Run1 WEAK identity may enter a vacancy and
    # then receive its proof window. It never acts as a replacement challenger.
    entrants = [
        code for code in scores.code.astype(str)
        if code not in selected
        and (
            states.get(code, "NORMAL") in {"STRONG", "NORMAL"}
            or (states.get(code) == "WEAK" and code in weak_entry_allowed)
        )
    ]
    while len(selected) < desired_slots and entrants:
        code = entrants.pop(0)
        selected.add(code)
        transitions[code] = "ENTER_DYNAMIC_SLOT"

    # Once full, rank jitter is insufficient. A challenger must clear the tested
    # margin against the weakest non-STRONG holding; exceptional ignition uses a
    # separately tested, narrower hurdle, never a hindsight return label.
    if allow_replacement and desired_slots > 0 and initial_holding_count >= desired_slots:
        for challenger in entrants:
            if states.get(challenger) == "WEAK":
                continue
            replaceable = [code for code in selected if not protect_strong or states.get(code) != "STRONG"]
            if not replaceable:
                break
            weakest = min(replaceable, key=lambda code: (score.get(code, 0.0), code))
            margin = strong_override_margin if challenger in strong_ignition else replacement_margin
            if score.get(challenger, 0.0) + TOLERANCE < score.get(weakest, 0.0) * (1.0 + margin):
                continue
            selected.remove(weakest)
            transitions[weakest] = "EXIT_REPLACED_BY_ADVANTAGED_CHALLENGER"
            selected.add(challenger)
            transitions[challenger] = (
                "REPLACE_BY_STRONG_IGNITION"
                if challenger in strong_ignition
                else "REPLACE_BY_TESTED_MARGIN"
            )
            break

    for code in sorted(available - selected):
        transitions.setdefault(code, "WAIT_OUTSIDE_DYNAMIC_SLOT")
    output = scores.loc[scores.code.isin(selected)].copy()
    output["holding_state"] = output.code.map(states)
    output["transition"] = output.code.map(transitions)
    return output.reset_index(drop=True), transitions


def compute_code_targets(
    current: pd.DataFrame,
    valid_scores: pd.DataFrame,
    *,
    nav: float,
    g_cap: float,
    allocation_power: float = 1.0,
) -> pd.DataFrame:
    """Compute deterministic code targets with untradable exposure locked.

    Multiple valid identities for a code collapse to the maximum decision-time
    score, preventing overlap from multiplying capital.  Under the canonical
    baseline every score is one, so this is exactly equal-M by unique code.
    """
    if not np.isfinite(nav) or nav < 0 or not np.isfinite(g_cap) or not 0 <= g_cap <= 1:
        raise ValueError("invalid NAV or G cap")
    if not np.isfinite(allocation_power) or not 0.5 <= allocation_power <= 2.0:
        raise ValueError("allocation power must be in the bounded [0.5, 2.0] range")
    required_current = {"code", "current_notional", "tradable"}
    required_valid = {"code", "score"}
    if missing := required_current.difference(current.columns):
        raise ValueError(f"current missing {sorted(missing)}")
    if missing := required_valid.difference(valid_scores.columns):
        raise ValueError(f"valid scores missing {sorted(missing)}")

    held = current.copy()
    held["code"] = held.code.astype(str)
    held["current_notional"] = pd.to_numeric(held.current_notional, errors="raise")
    held = held.groupby("code", as_index=False, sort=True).agg(
        current_notional=("current_notional", "sum"), tradable=("tradable", "all")
    )
    scores = valid_scores.copy()
    scores["code"] = scores.code.astype(str)
    scores["score"] = pd.to_numeric(scores.score, errors="raise")
    if (~np.isfinite(scores.score) | scores.score.le(0)).any():
        raise ValueError("scores must be finite and positive")
    scores = scores.groupby("code", as_index=False, sort=True).score.max()

    codes = sorted(set(held.code) | set(scores.code))
    result = pd.DataFrame({"code": pd.Series(codes, dtype=str)})
    result = result.merge(held, on="code", how="left").merge(scores, on="code", how="left")
    result["current_notional"] = result.current_notional.fillna(0.0)
    result["tradable"] = result.tradable.fillna(True).astype(bool)
    result["valid"] = result.score.notna()
    result["locked"] = result.current_notional.gt(TOLERANCE) & ~result.tradable
    locked = float(result.loc[result.locked, "current_notional"].sum())
    cap_value = g_cap * nav
    deployable = max(0.0, cap_value - locked)
    eligible = result.valid & result.tradable
    result["allocation_weight"] = result.score.pow(allocation_power)
    score_sum = float(result.loc[eligible, "allocation_weight"].sum())
    result["target_notional"] = 0.0
    result.loc[result.locked, "target_notional"] = result.loc[result.locked, "current_notional"]
    if score_sum > 0 and deployable > 0:
        result.loc[eligible, "target_notional"] = deployable * result.loc[eligible, "allocation_weight"] / score_sum
    result["delta_notional"] = result.target_notional - result.current_notional
    result["cap_value"] = cap_value
    result["cap_shortfall"] = max(0.0, locked - cap_value)
    return result.sort_values("code").reset_index(drop=True)


def select_target_orders(
    targets: pd.DataFrame,
    *,
    nav: float,
    no_trade_band_bps: float = 0.0,
    action_budget_per_side: int | None = None,
    routine_action_budget_total: int | None = None,
    strict_total_action_budget: int | None = None,
    priority_mode: str = "EXACT",
    replacement_advantage_ratio: float = 0.0,
    prior_at_cap: bool = False,
) -> pd.DataFrame:
    """Select deterministic target deltas under an explicit execution constraint.

    Target weights remain the objective.  A no-trade band may suppress small
    deviations, and an optional per-side action budget makes execution priority
    economically meaningful.  Reductions always precede additions.
    """
    if not np.isfinite(nav) or nav < 0:
        raise ValueError("invalid NAV")
    if not np.isfinite(no_trade_band_bps) or no_trade_band_bps < 0:
        raise ValueError("no-trade band must be non-negative")
    if action_budget_per_side is not None and action_budget_per_side < 1:
        raise ValueError("action budget per side must be positive")
    if routine_action_budget_total is not None and routine_action_budget_total < 1:
        raise ValueError("routine action budget must be positive")
    if strict_total_action_budget is not None and strict_total_action_budget < 1:
        raise ValueError("strict total action budget must be positive")
    if strict_total_action_budget is not None and routine_action_budget_total is not None:
        raise ValueError("routine and strict total action budgets are mutually exclusive")
    if action_budget_per_side is not None and routine_action_budget_total is not None:
        raise ValueError("per-side and total action budgets are mutually exclusive")
    if not np.isfinite(replacement_advantage_ratio) or replacement_advantage_ratio < 0:
        raise ValueError("replacement advantage ratio must be finite and non-negative")
    allowed = {
        "EXACT",
        "LARGEST_ERROR",
        "CONVICTION",
        "PROFIT_HARVEST",
        "DETERIORATION_X_PROFIT",
        "EVENT",
        "OPPORTUNISTIC_ADD_REDUCE",
    }
    if priority_mode not in allowed:
        raise ValueError(f"unsupported priority mode: {priority_mode}")
    output = targets.copy()
    for column, default in (
        ("score_change", 0.0),
        ("unrealized_return", 0.0),
        ("repeat_strengthening", False),
        ("newly_valid", False),
        ("mandatory_exit", False),
        ("early_exit", False),
    ):
        if column not in output:
            output[column] = default
    threshold = nav * no_trade_band_bps / 10_000.0
    target_notional = (
        pd.to_numeric(output["target_notional"], errors="raise")
        if "target_notional" in output
        else pd.to_numeric(output.current_notional, errors="raise")
        + pd.to_numeric(output.delta_notional, errors="raise")
    )
    mandatory_full_exit = (
        output.mandatory_exit.fillna(False).astype(bool)
        & output.current_notional.gt(TOLERANCE)
        & target_notional.le(TOLERANCE)
        & output.delta_notional.lt(-TOLERANCE)
    )
    output = output.loc[
        output.tradable.astype(bool)
        & (mandatory_full_exit | output.delta_notional.abs().gt(max(TOLERANCE, threshold)))
    ].copy()
    if replacement_advantage_ratio > 0 and prior_at_cap and not output.empty:
        held_scores = pd.to_numeric(
            output.loc[
                output.current_notional.gt(TOLERANCE)
                & output.valid.fillna(False).astype(bool)
                & output.score.notna(),
                "score",
            ],
            errors="raise",
        )
        if not held_scores.empty:
            required_score = float(held_scores.min()) * (1.0 + replacement_advantage_ratio)
            weak_new_addition = (
                output.delta_notional.gt(0)
                & output.newly_valid.fillna(False).astype(bool)
                & pd.to_numeric(output.score, errors="coerce").lt(required_score)
            )
            output = output.loc[~weak_new_addition].copy()
    output["normalized_target_error"] = output.delta_notional.abs() / max(nav, TOLERANCE)
    reductions = output.loc[output.delta_notional.lt(0)].copy()
    additions = output.loc[output.delta_notional.gt(0)].copy()

    if priority_mode == "EXACT":
        reductions = reductions.sort_values("code")
        additions = additions.sort_values("code")
    elif priority_mode == "LARGEST_ERROR":
        reductions = reductions.sort_values(["normalized_target_error", "code"], ascending=[False, True])
        additions = additions.sort_values(["normalized_target_error", "code"], ascending=[False, True])
    elif priority_mode == "CONVICTION":
        reductions = reductions.sort_values(
            ["score_change", "normalized_target_error", "code"], ascending=[True, False, True]
        )
        additions = additions.sort_values(
            ["score_change", "repeat_strengthening", "normalized_target_error", "code"],
            ascending=[False, False, False, True],
        )
    elif priority_mode == "PROFIT_HARVEST":
        reductions = reductions.sort_values(
            ["unrealized_return", "normalized_target_error", "code"], ascending=[False, False, True]
        )
        additions = additions.sort_values(["normalized_target_error", "code"], ascending=[False, True])
    elif priority_mode == "DETERIORATION_X_PROFIT":
        reductions = reductions.sort_values(
            ["score_change", "unrealized_return", "normalized_target_error", "code"],
            ascending=[True, False, False, True],
        )
        additions = additions.sort_values(
            ["score_change", "normalized_target_error", "code"], ascending=[False, False, True]
        )
    elif priority_mode == "EVENT":
        reductions = reductions.sort_values(["normalized_target_error", "code"], ascending=[False, True])
        additions = additions.sort_values(
            ["repeat_strengthening", "score_change", "normalized_target_error", "code"],
            ascending=[False, False, False, True],
        )
    else:
        reductions = reductions.sort_values(
            ["score_change", "unrealized_return", "normalized_target_error", "code"],
            ascending=[True, False, False, True],
        )
        additions = additions.sort_values(
            ["score_change", "repeat_strengthening", "normalized_target_error", "code"],
            ascending=[False, False, False, True],
        )
    if action_budget_per_side is not None:
        reductions = reductions.head(action_budget_per_side)
        additions = additions.head(action_budget_per_side)
    ordered = pd.concat([reductions, additions], ignore_index=True)
    if strict_total_action_budget is not None:
        mandatory = ordered.loc[ordered.mandatory_exit.fillna(False).astype(bool)].copy()
        routine = ordered.loc[~ordered.mandatory_exit.fillna(False).astype(bool)].copy()
        if len(mandatory) > strict_total_action_budget:
            raise ValueError("STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: mandatory lifecycle actions exceed daily limit")
        return pd.concat(
            [mandatory, routine.head(strict_total_action_budget - len(mandatory))],
            ignore_index=True,
        )
    if routine_action_budget_total is None:
        return ordered

    mandatory = ordered.loc[ordered.mandatory_exit.fillna(False).astype(bool)].copy()
    routine = ordered.loc[~ordered.mandatory_exit.fillna(False).astype(bool)].copy()
    routine_reductions = routine.loc[routine.delta_notional.lt(0)]
    routine_additions = routine.loc[routine.delta_notional.gt(0)]
    if routine_reductions.empty:
        selected_routine = routine_additions.head(routine_action_budget_total)
    elif routine_additions.empty:
        selected_routine = routine_reductions.head(routine_action_budget_total)
    else:
        reduction_slots = min(len(routine_reductions), routine_action_budget_total // 2)
        chosen_reductions = routine_reductions.head(reduction_slots)
        addition_slots = routine_action_budget_total - len(chosen_reductions)
        chosen_additions = routine_additions.head(addition_slots)
        remaining = routine_action_budget_total - len(chosen_reductions) - len(chosen_additions)
        if remaining:
            chosen_reductions = pd.concat(
                [chosen_reductions, routine_reductions.iloc[reduction_slots:].head(remaining)]
            )
        selected_routine = pd.concat([chosen_reductions, chosen_additions], ignore_index=True)
    return pd.concat(
        [
            mandatory.loc[mandatory.delta_notional.lt(0)],
            selected_routine.loc[selected_routine.delta_notional.lt(0)],
            mandatory.loc[mandatory.delta_notional.gt(0)],
            selected_routine.loc[selected_routine.delta_notional.gt(0)],
        ],
        ignore_index=True,
    )


def select_strict_cap_first_orders(
    targets: pd.DataFrame,
    *, nav: float, gross_before: float, g_cap: float,
    locked_cap_excess: float, action_budget: int,
    no_trade_band_bps: float, priority_mode: str,
    replacement_advantage_ratio: float, prior_at_cap: bool,
) -> pd.DataFrame:
    """Honor lifecycle and G exposure before discretionary target rebalancing.

    Target weights do not require trading every holding on a contraction day.
    If ten target-sized reductions cannot meet G, deepen selected reductions
    up to current inventory; never relax the cap or count holdings as orders.
    """
    all_orders = select_target_orders(
        targets, nav=nav, no_trade_band_bps=no_trade_band_bps,
        priority_mode=priority_mode,
        replacement_advantage_ratio=replacement_advantage_ratio,
        prior_at_cap=prior_at_cap,
    )
    all_orders["cap_enforcement"] = False
    required = max(0.0, gross_before - g_cap * nav - locked_cap_excess)
    mandatory = all_orders.loc[all_orders.mandatory_exit.fillna(False).astype(bool)].copy()
    if len(mandatory) > action_budget:
        raise ValueError("STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: mandatory lifecycle actions exceed daily limit")
    selected = mandatory.copy()
    selected_codes = set(selected.code.astype(str))
    reduction = float(-selected.loc[selected.delta_notional.lt(0), "delta_notional"].sum())
    reductions = all_orders.loc[all_orders.delta_notional.lt(0) & ~all_orders.code.isin(selected_codes)].copy()
    reductions = reductions.sort_values(["delta_notional", "code"], ascending=[True, True])
    for _, row in reductions.iterrows():
        if reduction + TOLERANCE >= required or len(selected) >= action_budget:
            break
        selected = pd.concat([selected, row.to_frame().T], ignore_index=True)
        selected_codes.add(str(row.code))
        reduction += -float(row.delta_notional)
    if reduction + TOLERANCE < required:
        for index in selected.loc[selected.delta_notional.lt(0)].sort_values(
            ["current_notional", "code"], ascending=[False, True]
        ).index:
            room = float(selected.at[index, "current_notional"] + selected.at[index, "delta_notional"])
            extra = min(max(0.0, room), required - reduction)
            if extra > TOLERANCE:
                selected.at[index, "delta_notional"] = float(selected.at[index, "delta_notional"]) - extra
                selected.at[index, "target_notional"] = float(selected.at[index, "target_notional"]) - extra
                selected.at[index, "cap_enforcement"] = True
                reduction += extra
            if reduction + TOLERANCE >= required:
                break
    if reduction + TOLERANCE < required:
        # The first pass follows target errors.  Its failure is not proof of
        # infeasibility: ten different held names may carry more sellable
        # inventory.  Test the maximum-reducible ten-order bound exactly.
        selected = mandatory.copy()
        selected_codes = set(selected.code.astype(str))
        reduction = float(-selected.loc[selected.delta_notional.lt(0), "delta_notional"].sum())
        inventory = targets.loc[
            targets.tradable.astype(bool)
            & targets.current_notional.gt(TOLERANCE)
            & ~targets.code.isin(selected_codes)
        ].sort_values(["current_notional", "code"], ascending=[False, True])
        available = float(inventory.head(action_budget - len(selected)).current_notional.sum())
        if reduction + available + TOLERANCE < required:
            raise ValueError(
                "STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: maximum reducible inventory in ten orders below inherited G requirement"
            )
        for _, row in inventory.iterrows():
            if reduction + TOLERANCE >= required or len(selected) >= action_budget:
                break
            amount = min(float(row.current_notional), required - reduction)
            if amount <= TOLERANCE:
                continue
            row = row.copy()
            row["delta_notional"] = -amount
            row["target_notional"] = float(row.current_notional) - amount
            row["cap_enforcement"] = True
            selected = pd.concat([selected, row.to_frame().T], ignore_index=True)
            selected_codes.add(str(row.code))
            reduction += amount
    remaining = all_orders.loc[~all_orders.code.isin(selected_codes)].copy()
    selected = pd.concat([selected, remaining.head(action_budget - len(selected))], ignore_index=True)
    return pd.concat(
        [selected.loc[selected.delta_notional.lt(0)], selected.loc[selected.delta_notional.gt(0)]],
        ignore_index=True,
    )


def classify_target_increase_reason(
    *, prior_quantity: float, newly_valid: bool, activation: bool,
    addon_new_identity: bool, repeat_strengthening: bool, score_change: float,
    cap_recovered: bool, cash_released: bool,
) -> str:
    """Assign exactly one primary cause to a funded increase order.

    This is an order-cause taxonomy, not a claim that the order produced alpha.
    """
    if prior_quantity <= TOLERANCE:
        if activation:
            return "NEW_ACTIVATION_ENTRY"
        if addon_new_identity:
            return "ADDON_NEW_IDENTITY"
        return "NEW_MAIN_ENTRY"
    if repeat_strengthening and score_change > TOLERANCE:
        return "REPEAT_STRENGTH_ADD"
    if cap_recovered:
        return "G_CAP_RECOVERY_ADD"
    if cash_released:
        return "CASH_RELEASE_REALLOCATION_ADD"
    if score_change > TOLERANCE:
        return "SCORE_REALLOCATION_ADD"
    return "OTHER_EXPLICIT_REASON"


def soft_slot_count(
    holding_states: dict[str, str], *, cap: float, cash_fraction: float,
    healthy_held_count: int,
) -> int:
    """Year-agnostic soft breadth from candidate quality, G and portfolio load.

    A slot is an admission aspiration, never an exemption from Action10 or G.
    Weak names contribute little and deteriorating names contribute nothing.
    """
    if not 0.0 <= cap <= 1.0 or not 0.0 <= cash_fraction <= 1.0:
        raise ValueError("soft-slot cap/cash fractions must be in [0, 1]")
    if healthy_held_count < 0:
        raise ValueError("healthy held count cannot be negative")
    if cap <= TOLERANCE or not holding_states:
        return 0
    weights = {"STRONG": 1.0, "NORMAL": 0.6, "WEAK": 0.25, "DETERIORATING": 0.0}
    quality_breadth = sum(weights.get(state, 0.0) for state in holding_states.values())
    if quality_breadth <= TOLERANCE:
        return 0
    cash_room = 0.75 + 0.25 * cash_fraction
    aspiration = int(np.ceil(quality_breadth * cap * cash_room - TOLERANCE))
    return min(15, len(holding_states), max(healthy_held_count, aspiration))


def activation_cash_competition(ret20_percentile: float) -> float:
    """Research-only graduated deployment inside the inherited 0.70–0.75 band."""
    if not np.isfinite(ret20_percentile):
        raise ValueError("activation quality is unavailable")
    return float(np.clip((ret20_percentile - 0.70) / 0.05, 0.0, 1.0))


def contingency_fundable_slots(
    *, soft_desired_slots: int, total_action_budget: int,
    cap: float | None = None, staged: bool = False,
) -> int:
    """G-staged admission experiment; daily Action10 remains an order, not K, limit."""
    if soft_desired_slots < 0 or total_action_budget < 1:
        raise ValueError("invalid contingency slot inputs")
    if staged:
        if cap is None or not 0.0 <= cap <= 1.0:
            raise ValueError("staged contingency requires current G cap in [0, 1]")
        if cap <= TOLERANCE:
            return 0
        if cap >= 1.0 - TOLERANCE:
            return soft_desired_slots
    return min(soft_desired_slots, total_action_budget)


def staged_contraction_controls(
    *, cap: float, staged_contract: bool,
    protect_strong: bool, contract_excess: bool,
) -> tuple[bool, bool]:
    """Stage a G-risk reduction before RED, including STRONG only when required."""
    if not 0.0 <= cap <= 1.0:
        raise ValueError("staged contraction requires current G cap in [0, 1]")
    if staged_contract and cap < 1.0 - TOLERANCE:
        return False, True
    return protect_strong, contract_excess


def enforce_mandatory_action_count(
    targets: pd.DataFrame, *, date: pd.Timestamp, budget: int,
) -> None:
    """Report the exact hard lifecycle conflict before order selection."""
    mandatory = targets.loc[
        targets.tradable.astype(bool)
        & targets.mandatory_exit.fillna(False).astype(bool)
        & targets.delta_notional.lt(-TOLERANCE)
    ]
    if len(mandatory) > budget:
        raise ValueError(
            "STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: "
            f"{pd.Timestamp(date).date()} mandatory_count={len(mandatory)} "
            f"budget={budget} codes={','.join(mandatory.code.astype(str))}"
        )


def replay_year_target_weight(
    trades: pd.DataFrame,
    market: pd.DataFrame,
    execution_caps: dict[pd.Timestamp, float],
    sessions: pd.DatetimeIndex,
    *,
    initial_capital: float = INITIAL_CAPITAL,
    no_trade_band_bps: float = 0.0,
    action_budget_per_side: int | None = None,
    routine_action_budget_total: int | None = None,
    strict_total_action_budget: int | None = None,
    strict_cap_first: bool = False,
    dynamic_base_slots: int | None = None,
    dynamic_expansion_slots: int | None = None,
    dynamic_expansion_breadth: int = 5,
    dynamic_risk_scale_slots: bool = False,
    dynamic_soft_slots: bool = False,
    contingency_action_reserve: bool = False,
    staged_g_contingency: bool = False,
    staged_g_contract: bool = False,
    replacement_enabled: bool = True,
    repeat_add_priority_enabled: bool = True,
    stock_early_exit_enabled: bool = True,
    dynamic_replacement_margin: float = 0.25,
    dynamic_allocation_power: float = 1.0,
    weak_single_proof_sessions: int = 5,
    weak_repeat_proof_sessions: int = 3,
    run1_weak_entry_first: bool = False,
    g_interaction_profile: str = "NONE",
    priority_mode: str = "EXACT",
    entry_pool_quantile: float = 0.0,
    early_exit_score_drop_ratio: float | None = None,
    replacement_advantage_ratio: float = 0.0,
    transaction_cost_bps: float = 0.0,
    execution_abstraction: str = RESEARCH_EXECUTION_ABSTRACTION,
    liquidity_fraction_prior_session: float | None = None,
    liquidity_inventory_fraction_prior_session: float | None = None,
    per_code_ceiling_by_date: dict[pd.Timestamp, float] | None = None,
    activation_mode: str = "NONE",
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, float | int | bool | str]]:
    """Replay daily research targets with continuous fractional-equivalent shares.

    This abstraction is deterministic portfolio accounting, not a claim about
    exchange-valid lots, queue position, capacity, or realized fills.
    """
    if execution_abstraction != RESEARCH_EXECUTION_ABSTRACTION:
        raise ValueError("unsupported execution abstraction")
    if activation_mode not in {"NONE", "STRICT_NO_MAIN", "FORCED"}:
        raise ValueError("unsupported activation mode")
    rows = trades.copy()
    for column in ("signal_date", "entry_date", "exit_date"):
        rows[column] = pd.to_datetime(rows[column], errors="raise")
        validate_development_dates(rows[column])
    rows["code"] = rows.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    rows["score"] = pd.to_numeric(rows.get("m_score", 1.0), errors="raise")
    rows["identity"] = np.arange(len(rows)) if "trade_id" not in rows else rows.trade_id
    identity_metadata = rows.set_index("identity", drop=False).to_dict(orient="index")
    entries = {date: block for date, block in rows.groupby("entry_date", sort=False)}
    exits = {date: block for date, block in rows.groupby("exit_date", sort=False)}

    prices = market.copy()
    prices["date"] = pd.to_datetime(prices.date, errors="raise")
    prices["code"] = prices.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    market_days = {date: block.set_index("code") for date, block in prices.groupby("date", sort=True)}
    active: dict[str, dict[object, float]] = {}
    shares: dict[str, float] = {}
    average_cost: dict[str, float] = {}
    last_mark: dict[str, float] = {}
    previous_scores: dict[str, float] = {}
    weak_age_sessions: dict[str, int] = {}
    previous_g_cap: float | None = None
    g_downgrade_age_sessions: int | None = None
    prior_session_volume: dict[str, float] = {}
    pending_mandatory_exit_codes: set[str] = set()
    cash = float(initial_capital)
    nav_rows: list[dict[str, object]] = []
    event_rows: list[dict[str, object]] = []
    exposure_rows: list[dict[str, object]] = []
    increases = decreases = action_count = new_at_cap = cap_enforcement_actions = 0
    routine_action_count = mandatory_exception_count = admissions_suppressed = 0
    early_exit_actions = 0
    dynamic_entries = dynamic_replacements = dynamic_weak_exits = 0
    dynamic_weak_failure_codes: set[str] = set()
    redistributed = turnover = transaction_cost = 0.0
    tracking_error_sum = missed_target_sum = 0.0
    liquidity_capped_actions = 0
    liquidity_unfilled_notional = 0.0
    if transaction_cost_bps < 0 or not np.isfinite(transaction_cost_bps):
        raise ValueError("transaction cost must be finite and non-negative")
    if not 0 <= entry_pool_quantile <= 1:
        raise ValueError("entry-pool quantile must be in [0, 1]")
    if early_exit_score_drop_ratio is not None and not 0 < early_exit_score_drop_ratio <= 1:
        raise ValueError("early-exit score-drop ratio must be in (0, 1]")
    if dynamic_base_slots is not None and not 1 <= dynamic_base_slots <= 10:
        raise ValueError("dynamic base slots must be in [1, 10]")
    if dynamic_soft_slots and dynamic_base_slots is None:
        raise ValueError("soft dynamic slots require the state-machine path")
    if contingency_action_reserve and (not dynamic_soft_slots or strict_total_action_budget is None):
        raise ValueError("contingency reserve requires soft slots and strict total Action10")
    if staged_g_contingency and not contingency_action_reserve:
        raise ValueError("staged G contingency requires the action reserve")
    if staged_g_contract and not staged_g_contingency:
        raise ValueError("staged G contract requires staged contingency")
    if dynamic_expansion_slots is not None and not (
        dynamic_base_slots is not None
        and dynamic_base_slots <= dynamic_expansion_slots <= 15
    ):
        raise ValueError("dynamic expansion slots must be between base slots and 15")
    if dynamic_expansion_breadth < 1:
        raise ValueError("dynamic expansion breadth must be positive")
    if g_interaction_profile not in G_INTERACTION_PROFILES:
        raise ValueError("unknown G×DSM interaction profile")
    if g_interaction_profile != "NONE" and dynamic_base_slots is None:
        raise ValueError("G×DSM profile requires dynamic slots")
    if not np.isfinite(dynamic_replacement_margin) or dynamic_replacement_margin < 0:
        raise ValueError("dynamic replacement margin must be finite and non-negative")
    if not np.isfinite(dynamic_allocation_power) or not 0.5 <= dynamic_allocation_power <= 2.0:
        raise ValueError("dynamic allocation power must be in the bounded [0.5, 2.0] range")
    if weak_single_proof_sessions < 1 or weak_repeat_proof_sessions < 1:
        raise ValueError("weak proof windows must be positive trading-session counts")
    if liquidity_fraction_prior_session is not None and (
        not np.isfinite(liquidity_fraction_prior_session)
        or not 0 < liquidity_fraction_prior_session <= 1
    ):
        raise ValueError("prior-session liquidity fraction must be in (0, 1]")
    if liquidity_inventory_fraction_prior_session is not None and (
        not np.isfinite(liquidity_inventory_fraction_prior_session)
        or not 0 < liquidity_inventory_fraction_prior_session <= 1
    ):
        raise ValueError("prior-session inventory fraction must be in (0, 1]")
    cost_rate = transaction_cost_bps / 10_000.0

    for date in pd.DatetimeIndex(sessions):
        cap_for_policy = float(execution_caps.get(date, 0.0) or 0.0)
        if previous_g_cap is not None and cap_for_policy < previous_g_cap - 1e-9:
            g_downgrade_age_sessions = 0
        elif g_downgrade_age_sessions is not None:
            g_downgrade_age_sessions += 1
        recent_g_downgrade = g_downgrade_age_sessions is not None and g_downgrade_age_sessions < 5
        admission_policy = resolve_daily_policy(
            g_interaction_profile, cap=cap_for_policy, prior_cap=previous_g_cap,
            weak_stock_evidence=False, strong_breadth=0,
            base_slots=dynamic_base_slots or 1, base_quantile=entry_pool_quantile,
            base_score_drop_ratio=early_exit_score_drop_ratio,
            base_replacement_margin=dynamic_replacement_margin,
            recent_g_downgrade=recent_g_downgrade,
        )
        day_exit_reasons: dict[str, list[str]] = {}
        for row in exits.get(date, pd.DataFrame()).itertuples(index=False):
            day_exit_reasons.setdefault(row.code, []).append(str(getattr(row, "exit_reason", "")))
            identities = active.get(row.code)
            if identities is not None:
                identities.pop(row.identity, None)
                if not identities:
                    active.pop(row.code, None)
        newly_valid: set[str] = set()
        repeat_strengthening: set[str] = set()
        day_entries = entries.get(date, pd.DataFrame()).copy()
        if "candidate_pool" in day_entries:
            if activation_mode == "NONE":
                day_entries = day_entries.loc[
                    ~day_entries.candidate_pool.astype(str).str.upper().eq("ACTIVATION")
                ].copy()
            elif activation_mode == "STRICT_NO_MAIN":
                held_main = any(
                    any(str(identity_metadata[identity].get("candidate_pool", "MAIN")).upper() != "ACTIVATION"
                        for identity in identities if identity in identity_metadata)
                    for identities in active.values()
                )
                entering_main = (
                    not day_entries.empty
                    and day_entries.candidate_pool.astype(str).str.upper().ne("ACTIVATION").any()
                )
                if held_main or entering_main:
                    day_entries = day_entries.loc[
                        ~day_entries.candidate_pool.astype(str).str.upper().eq("ACTIVATION")
                    ].copy()
                    for code, identities in list(active.items()):
                        for identity in list(identities):
                            if (identity in identity_metadata and
                                str(identity_metadata[identity].get("candidate_pool", "MAIN")).upper() == "ACTIVATION"):
                                identities.pop(identity)
                        if not identities:
                            active.pop(code)
        accepted_entries, rejected_entries = compress_daily_admissions(
            day_entries,
            existing_active_codes=set(active),
            new_code_quantile=admission_policy.admission_quantile,
        )
        admissions_suppressed += int(rejected_entries.code.nunique()) if not rejected_entries.empty else 0
        if dynamic_base_slots is not None and "d69_block" in accepted_entries:
            d69_rejected = accepted_entries.d69_block.fillna(False).astype(bool)
            if "run_one_state" in accepted_entries:
                d69_rejected &= ~accepted_entries.run_one_state.astype(str).str.upper().eq("STRONG_IGNITION")
            admissions_suppressed += int(accepted_entries.loc[d69_rejected, "code"].nunique())
            accepted_entries = accepted_entries.loc[~d69_rejected].copy()
        for row in accepted_entries.itertuples(index=False):
            active.setdefault(row.code, {})[row.identity] = float(row.score)
            newly_valid.add(row.code)
            repeat_count = getattr(row, "prior_same_code_state_10_sessions", 0)
            repeat_flag = getattr(row, "d72_weak_repeat_pressure", False)
            positive_repeat = (
                is_positive_repeat_confirmation(
                    run_one_state=getattr(row, "run_one_state", ""),
                    ignition_type=getattr(row, "ignition_type", ""),
                    revenue_confirmed=getattr(row, "i_revenue_confirmed", False),
                    d72_weak_repeat_pressure=repeat_flag,
                )
                if run1_weak_entry_first
                else (pd.notna(repeat_count) and float(repeat_count) > 0) or bool(repeat_flag)
            )
            if positive_repeat:
                repeat_strengthening.add(row.code)
        newly_mandatory_exit_codes = {
            code
            for code, reasons in day_exit_reasons.items()
            if code not in active
            and reasons
            and all(reason in {"TERMINAL_40BD", "max_hold_20bd"} for reason in reasons)
        }
        pending_mandatory_exit_codes.update(newly_mandatory_exit_codes)
        pending_mandatory_exit_codes.difference_update(active)
        mandatory_exit_codes = set(pending_mandatory_exit_codes)

        day = market_days.get(date, pd.DataFrame(columns=["open", "close"]))
        opening = day.open if "open" in day else pd.Series(dtype=float)
        closing = day.close if "close" in day else pd.Series(dtype=float)
        codes = sorted(set(shares) | set(active))
        current_rows = []
        for code in codes:
            open_price = opening.get(code, np.nan)
            tradable = bool(np.isfinite(open_price) and open_price > 0)
            mark = float(open_price) if tradable else last_mark.get(code, np.nan)
            notional = shares.get(code, 0.0) * mark if np.isfinite(mark) else 0.0
            current_rows.append((code, notional, tradable))
        current = pd.DataFrame(current_rows, columns=["code", "current_notional", "tradable"])
        gross_before = float(current.current_notional.sum()) if not current.empty else 0.0
        nav_open = cash + gross_before
        cap = cap_for_policy
        prior_at_cap = gross_before >= cap * nav_open - TOLERANCE and cap > 0
        valid = pd.DataFrame(
            [(code, max(identity_scores.values())) for code, identity_scores in active.items()],
            columns=["code", "score"],
        )
        # A stock-specific loss plus a decline in its current decision score is
        # required before a G downgrade can trigger the bounded joint policies.
        # The score belongs to the active decision-time carrier, not a future P&L.
        weak_stock_evidence = False
        for held in current.loc[current.current_notional.gt(TOLERANCE)].itertuples(index=False):
            cost_basis = average_cost.get(str(held.code), np.nan)
            open_price = opening.get(str(held.code), np.nan)
            prior_score = previous_scores.get(str(held.code), np.nan)
            code_scores = valid.loc[valid.code.eq(str(held.code)), "score"]
            if (np.isfinite(cost_basis) and cost_basis > 0 and np.isfinite(open_price)
                and open_price < cost_basis and np.isfinite(prior_score) and prior_score > 0
                and not code_scores.empty and float(code_scores.max()) <= prior_score * 0.95):
                weak_stock_evidence = True
                break
        g_policy = resolve_daily_policy(
            g_interaction_profile, cap=cap, prior_cap=previous_g_cap,
            weak_stock_evidence=weak_stock_evidence, strong_breadth=0,
            base_slots=dynamic_base_slots or 1, base_quantile=entry_pool_quantile,
            base_score_drop_ratio=early_exit_score_drop_ratio,
            base_replacement_margin=dynamic_replacement_margin,
            recent_g_downgrade=recent_g_downgrade,
        )
        holding_states: dict[str, str] = {}
        weak_proof_passed_codes: set[str] = set()
        weak_entry_allowed_codes: set[str] = set()
        strong_ignition_codes: set[str] = set()
        strong_breadth = 0
        desired_slots = np.nan
        fundable_slots = np.nan
        selected_slot_transitions: dict[str, str] = {}
        if dynamic_base_slots is not None:
            for code, identities in active.items():
                metadata = [identity_metadata[key] for key in identities if key in identity_metadata]
                if not metadata:
                    holding_states[code] = "WEAK"
                    continue
                confirmed = any(bool(row.get("i_revenue_confirmed", False)) for row in metadata)
                run1_states = {str(row.get("run_one_state", "")).upper() for row in metadata}
                exact_strong_state = "STRONG_IGNITION" in run1_states
                exact_weak_state = "WEAK_IGNITION" in run1_states
                repeated_confirmed = any(
                    bool(row.get("i_revenue_confirmed", False))
                    and str(row.get("ignition_type", "")) == "REPEAT_SAME_LANE_IGNITION"
                    for row in metadata
                )
                repeat_weak = any(bool(row.get("d72_weak_repeat_pressure", False)) for row in metadata)
                if exact_strong_state or (confirmed and repeated_confirmed):
                    holding_states[code] = "STRONG"
                    strong_ignition_codes.add(code)
                    weak_age_sessions.pop(code, None)
                    continue
                # Unknown/unmapped state and RADAR tier are not weak labels.
                # Only exact Run1 weak-state or D72 repeat-weak pressure enters
                # the bounded weak-proof lifecycle.
                weak = exact_weak_state or repeat_weak
                if not weak:
                    holding_states[code] = "NORMAL"
                    weak_age_sessions.pop(code, None)
                    continue
                # D72 allows entry before proof. Start proof age only after the
                # code has actually received capital; otherwise the former
                # zero-default unrealized return normalized WEAK before entry.
                if run1_weak_entry_first:
                    weak_entry_allowed_codes.add(code)
                if run1_weak_entry_first and shares.get(code, 0.0) <= TOLERANCE:
                    holding_states[code] = "WEAK"
                    weak_proof_passed_codes.add(code)
                    weak_age_sessions.pop(code, None)
                    continue
                weak_age = weak_age_sessions.get(code, 0) + 1
                weak_age_sessions[code] = weak_age
                horizon = weak_repeat_proof_sessions if repeat_weak else weak_single_proof_sessions
                code_score = float(valid.loc[valid.code.eq(code), "score"].max())
                score_improved = code_score > previous_scores.get(code, 0.0) + TOLERANCE
                opening_price = float(opening.get(code, np.nan)) if not opening.empty else np.nan
                entry_cost = average_cost.get(code, np.nan)
                has_cost_basis = bool(
                    np.isfinite(opening_price) and np.isfinite(entry_cost) and entry_cost > 0
                )
                unrealized = opening_price / entry_cost - 1.0 if has_cost_basis else np.nan
                has_proof = confirmed or score_improved or (has_cost_basis and unrealized >= 0)
                if has_proof:
                    holding_states[code] = "NORMAL"
                    weak_age_sessions.pop(code, None)
                elif weak_age >= horizon:
                    holding_states[code] = "DETERIORATING"
                    dynamic_weak_failure_codes.add(code)
                else:
                    holding_states[code] = "WEAK"
                    weak_proof_passed_codes.add(code)  # bounded proof window remains open

            # Independent deterioration proof: decision-time score loss plus an
            # unrealized loss. It can exit STRONG too; weak timing never does.
            for code in list(holding_states):
                code_score = float(valid.loc[valid.code.eq(code), "score"].max()) if valid.code.eq(code).any() else 0.0
                prior_score = previous_scores.get(code, 0.0)
                open_price = float(opening.get(code, np.nan)) if not opening.empty else np.nan
                cost_basis = average_cost.get(code, np.nan)
                losing = bool(np.isfinite(open_price) and np.isfinite(cost_basis) and cost_basis > 0 and open_price < cost_basis)
                if g_policy.score_drop_ratio is not None and prior_score > 0 and losing and code_score <= prior_score * (1.0 - g_policy.score_drop_ratio):
                    holding_states[code] = "DETERIORATING"
                    weak_proof_passed_codes.discard(code)
            strong_breadth = sum(state == "STRONG" for state in holding_states.values())
            slot_policy = resolve_daily_policy(
                g_interaction_profile, cap=cap, prior_cap=previous_g_cap,
                weak_stock_evidence=weak_stock_evidence, strong_breadth=strong_breadth,
                base_slots=dynamic_base_slots, base_quantile=entry_pool_quantile,
                base_score_drop_ratio=early_exit_score_drop_ratio,
                base_replacement_margin=dynamic_replacement_margin,
                recent_g_downgrade=recent_g_downgrade,
            )
            raw_slots = slot_policy.slots
            if dynamic_soft_slots:
                healthy_held = sum(
                    shares.get(code, 0.0) > TOLERANCE and state in {"STRONG", "NORMAL"}
                    for code, state in holding_states.items()
                )
                raw_slots = soft_slot_count(
                    holding_states, cap=cap,
                    cash_fraction=min(1.0, max(0.0, cash / max(nav_open, TOLERANCE))),
                    healthy_held_count=healthy_held,
                )
            elif dynamic_expansion_slots is not None and strong_breadth >= dynamic_expansion_breadth:
                raw_slots = dynamic_expansion_slots
            if cap <= 0:
                desired_slots = 0
            elif dynamic_risk_scale_slots and not dynamic_soft_slots:
                desired_slots = max(1, int(np.floor(raw_slots * cap + TOLERANCE)))
            else:
                desired_slots = raw_slots
            fundable_slots = (
                contingency_fundable_slots(
                    soft_desired_slots=int(desired_slots),
                    total_action_budget=int(strict_total_action_budget),
                    cap=cap, staged=staged_g_contingency,
                )
                if contingency_action_reserve else desired_slots
            )
            held_codes = set(current.loc[current.current_notional.gt(TOLERANCE), "code"].astype(str))
            protect_strong, contract_excess = staged_contraction_controls(
                cap=cap, staged_contract=staged_g_contract,
                protect_strong=g_policy.protect_strong,
                contract_excess=slot_policy.contract_excess_slots,
            )
            selected_valid, selected_slot_transitions = dynamic_slot_transition(
                valid,
                current_codes=held_codes,
                holding_states=holding_states,
                desired_slots=int(fundable_slots),
                replacement_margin=g_policy.replacement_margin,
                weak_proof_passed_codes=weak_proof_passed_codes,
                weak_entry_allowed_codes=weak_entry_allowed_codes,
                strong_ignition_codes=strong_ignition_codes,
                protect_strong=protect_strong,
                contract_excess_slots=contract_excess,
                allow_replacement=replacement_enabled,
            )
            dynamic_entries += sum(value == "ENTER_DYNAMIC_SLOT" for value in selected_slot_transitions.values())
            dynamic_replacements += sum(
                value in {"REPLACE_BY_TESTED_MARGIN", "REPLACE_BY_STRONG_IGNITION"}
                for value in selected_slot_transitions.values()
            )
            dynamic_weak_exits += sum(
                code in dynamic_weak_failure_codes
                and value in {"EXIT_WEAK_PROOF_FAILED", "EXIT_STOCK_SPECIFIC_DETERIORATION"}
                for code, value in selected_slot_transitions.items()
            )
            valid = selected_valid[["code", "score"]].copy()
        valid, _replacement_suppressed = suppress_weak_replacement_candidates(
            valid,
            current,
            prior_at_cap=prior_at_cap,
            replacement_advantage_ratio=replacement_advantage_ratio,
        )
        opportunity_scale = (
            min(1.0, len(valid) / max(float(fundable_slots), 1.0))
            if dynamic_base_slots is not None and float(fundable_slots) > 0
            else 0.0
            if dynamic_base_slots is not None
            else 1.0
        )
        target_cap = cap * opportunity_scale * g_policy.cap_utilization
        if activation_mode == "STRICT_NO_MAIN" and not valid.empty:
            has_main = any(
                str(identity_metadata[identity].get("candidate_pool", "MAIN")).upper() != "ACTIVATION"
                for code in valid.code.astype(str)
                for identity in active.get(code, {})
                if identity in identity_metadata
            )
            if not has_main:
                activation_quality = [
                    float(identity_metadata[identity].get("ret20_percentile", np.nan))
                    for code in valid.code.astype(str)
                    for identity in active.get(code, {})
                    if identity in identity_metadata
                ]
                if not activation_quality or not np.isfinite(activation_quality).all():
                    raise ValueError("ACTIVATION_QUALITY_UNAVAILABLE")
                target_cap *= activation_cash_competition(max(activation_quality))
        targets = compute_code_targets(
            current,
            valid,
            nav=nav_open,
            g_cap=target_cap,
            allocation_power=dynamic_allocation_power if dynamic_base_slots is not None else 1.0,
        )
        # Research sizing policy only: no action budget or execution optimization.
        # Locked/untradable holdings cannot be sold; clipping retains excess cash.
        if per_code_ceiling_by_date is not None:
            ceiling = float(per_code_ceiling_by_date.get(date, 1.0))
            if not np.isfinite(ceiling) or not 0 < ceiling <= 1:
                raise ValueError("per-code sizing ceiling must be in (0, 1]")
            movable = targets.tradable & ~targets.locked
            targets.loc[movable, "target_notional"] = targets.loc[movable, "target_notional"].clip(upper=nav_open * ceiling)
            targets["delta_notional"] = targets.target_notional - targets.current_notional
        if liquidity_inventory_fraction_prior_session is not None:
            inventory_limit = pd.Series(
                [
                    prior_session_volume.get(code, 0.0)
                    * float(opening.get(code, 0.0))
                    * liquidity_inventory_fraction_prior_session
                    for code in targets.code
                ],
                index=targets.index,
            )
            movable = targets.tradable & ~targets.locked
            targets.loc[movable, "target_notional"] = targets.loc[movable, "target_notional"].clip(
                upper=inventory_limit.loc[movable]
            )
            targets["delta_notional"] = targets.target_notional - targets.current_notional
        targets["score_change"] = [
            (float(score) - previous_scores.get(code, 0.0)) if pd.notna(score) else -previous_scores.get(code, 0.0)
            for code, score in zip(targets.code, targets.score)
        ]
        targets["unrealized_return"] = [
            (float(opening.get(code)) / average_cost[code] - 1.0)
            if code in average_cost and np.isfinite(opening.get(code, np.nan)) and average_cost[code] > 0
            else 0.0
            for code in targets.code
        ]
        targets["repeat_strengthening"] = (
            targets.code.isin(repeat_strengthening) if repeat_add_priority_enabled else False
        )
        targets["newly_valid"] = targets.code.isin(newly_valid)
        targets["mandatory_exit"] = (
            targets.code.isin(mandatory_exit_codes)
            & targets.current_notional.gt(TOLERANCE)
            & targets.target_notional.le(TOLERANCE)
            & targets.delta_notional.lt(-TOLERANCE)
        )
        if early_exit_score_drop_ratio is None:
            targets["early_exit"] = False
        else:
            targets = apply_residual_deterioration_exit(
                targets,
                previous_scores=previous_scores,
                score_drop_ratio=early_exit_score_drop_ratio,
                execution_enabled=stock_early_exit_enabled,
            )
            for code in targets.loc[targets.early_exit, "code"]:
                active.pop(str(code), None)
        locked_exposure_before = (
            float(current.loc[~current.tradable, "current_notional"].sum())
            if not current.empty
            else 0.0
        )
        locked_cap_excess_before = max(0.0, locked_exposure_before - cap * nav_open)

        day_decrease = float(-targets.loc[targets.tradable & targets.delta_notional.lt(-TOLERANCE), "delta_notional"].sum())
        day_new_increase = float(targets.loc[targets.code.isin(newly_valid) & targets.tradable & targets.delta_notional.gt(TOLERANCE), "delta_notional"].sum())
        redistributed += min(day_decrease, day_new_increase)
        if prior_at_cap:
            new_at_cap += int((targets.code.isin(newly_valid) & targets.delta_notional.gt(TOLERANCE)).sum())

        if strict_total_action_budget is not None:
            enforce_mandatory_action_count(
                targets, date=date, budget=strict_total_action_budget,
            )

        ordered = select_target_orders(
            targets,
            nav=nav_open,
            no_trade_band_bps=no_trade_band_bps,
            action_budget_per_side=action_budget_per_side,
            routine_action_budget_total=routine_action_budget_total,
            strict_total_action_budget=strict_total_action_budget,
            priority_mode=priority_mode,
            replacement_advantage_ratio=replacement_advantage_ratio,
            prior_at_cap=prior_at_cap,
        )
        ordered["cap_enforcement"] = False
        required_reduction = max(
            0.0, gross_before - cap * nav_open - locked_cap_excess_before
        )
        selected_reduction = float(
            -ordered.loc[ordered.delta_notional.lt(0), "delta_notional"].sum()
        )
        if selected_reduction + TOLERANCE < required_reduction:
            selected_pairs = set(
                zip(ordered.code, np.sign(ordered.delta_notional).astype(int))
            )
            extras = targets.loc[
                targets.tradable.astype(bool)
                & targets.delta_notional.lt(-TOLERANCE)
                & ~pd.Series(
                    [
                        (code, -1) in selected_pairs
                        for code in targets.code
                    ],
                    index=targets.index,
                )
            ].copy()
            extras = extras.sort_values(
                ["delta_notional", "code"], ascending=[True, True]
            )
            extras["cap_enforcement"] = True
            accumulated = selected_reduction
            keep: list[int] = []
            for extra_index, extra in extras.iterrows():
                keep.append(extra_index)
                accumulated += -float(extra.delta_notional)
                if accumulated + TOLERANCE >= required_reduction:
                    break
            if keep:
                ordered = pd.concat([ordered, extras.loc[keep]], ignore_index=True)
                ordered = pd.concat(
                    [
                        ordered.loc[ordered.delta_notional.lt(0)],
                        ordered.loc[ordered.delta_notional.gt(0)],
                    ],
                    ignore_index=True,
                )
        if strict_cap_first:
            if strict_total_action_budget is None:
                raise ValueError("strict cap-first selection requires a total action budget")
            try:
                ordered = select_strict_cap_first_orders(
                    targets, nav=nav_open, gross_before=gross_before, g_cap=cap,
                    locked_cap_excess=locked_cap_excess_before,
                    action_budget=strict_total_action_budget,
                    no_trade_band_bps=no_trade_band_bps,
                    priority_mode=priority_mode,
                    replacement_advantage_ratio=replacement_advantage_ratio,
                    prior_at_cap=prior_at_cap,
                )
            except ValueError as error:
                raise ValueError(f"{error} on {date:%Y-%m-%d}") from error
        if strict_total_action_budget is not None and len(ordered) > strict_total_action_budget:
            raise ValueError(
                "STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: G/RED or lifecycle reductions require "
                f"{len(ordered)} selected actions for daily limit {strict_total_action_budget} on {date:%Y-%m-%d}"
            )
        gross_execution = gross_before
        day_routine_actions = 0
        day_mandatory_exceptions = 0
        for target in ordered.itertuples(index=False):
            price = float(opening[target.code])
            delta = float(target.delta_notional)
            increase_reason = ""
            liquidity_limit = (
                float("inf")
                if liquidity_fraction_prior_session is None
                else prior_session_volume.get(target.code, 0.0)
                * price
                * liquidity_fraction_prior_session
            )
            if delta < 0:
                amount = min(-delta, shares.get(target.code, 0.0) * price, liquidity_limit)
                if amount <= TOLERANCE:
                    continue
                shares[target.code] = max(0.0, shares.get(target.code, 0.0) - amount / price)
                fee = amount * cost_rate
                cash += amount - fee
                gross_execution -= amount
                event_type = "TARGET_DECREASE"
                decreases += 1
            else:
                residual_cap = max(0.0, cap * nav_open - gross_execution)
                amount = min(delta, cash / (1.0 + cost_rate), residual_cap, liquidity_limit)
                if amount <= TOLERANCE:
                    continue
                prior_quantity = shares.get(target.code, 0.0)
                identity_rows = [
                    identity_metadata[identity]
                    for identity in active.get(target.code, {})
                    if identity in identity_metadata
                ]
                increase_reason = classify_target_increase_reason(
                    prior_quantity=prior_quantity,
                    newly_valid=bool(target.newly_valid),
                    activation=any(str(row.get("candidate_pool", "MAIN")).upper() == "ACTIVATION"
                                   for row in identity_rows),
                    addon_new_identity=any(str(row.get("run_one_state", "")).upper() == "BALANCED_ADDON"
                                           for row in identity_rows),
                    repeat_strengthening=bool(target.repeat_strengthening),
                    score_change=float(target.score_change),
                    cap_recovered=previous_g_cap is not None and cap > previous_g_cap + TOLERANCE,
                    cash_released=day_decrease > TOLERANCE,
                )
                added_quantity = amount / price
                new_quantity = prior_quantity + added_quantity
                average_cost[target.code] = (
                    prior_quantity * average_cost.get(target.code, price) + added_quantity * price
                ) / new_quantity
                shares[target.code] = new_quantity
                fee = amount * cost_rate
                cash -= amount + fee
                gross_execution += amount
                event_type = "TARGET_INCREASE"
                increases += 1
            transaction_cost += fee
            turnover += amount
            action_count += 1
            mandatory_lifecycle_exit = bool(target.mandatory_exit) and delta < -TOLERANCE
            mandatory_cap_reduction = bool(target.cap_enforcement) and delta < -TOLERANCE
            mandatory_exception = mandatory_lifecycle_exit or mandatory_cap_reduction
            mandatory_reason = (
                "INHERITED_LIFECYCLE_EXIT"
                if mandatory_lifecycle_exit
                else "G_RED_CAP_ENFORCEMENT"
                if mandatory_cap_reduction
                else ""
            )
            if mandatory_exception:
                mandatory_exception_count += 1
                day_mandatory_exceptions += 1
            else:
                routine_action_count += 1
                day_routine_actions += 1
            early_exit_actions += int(bool(target.early_exit))
            liquidity_capped = amount + TOLERANCE < abs(delta) and liquidity_limit + TOLERANCE < abs(delta)
            liquidity_capped_actions += int(liquidity_capped)
            if liquidity_capped:
                liquidity_unfilled_notional += abs(delta) - amount
            event_rows.append({"date": date, "event_type": event_type, "code": target.code,
                               "price": price, "notional": amount,
                               "research_share_quantity": amount / price,
                               "execution_abstraction": execution_abstraction,
                               "current_before": target.current_notional,
                               "target_notional": target.target_notional, "score": target.score,
                               "newly_valid": target.code in newly_valid, "prior_at_g_cap": prior_at_cap,
                               "routine_action": not mandatory_exception,
                               "mandatory_exception": mandatory_exception,
                               "mandatory_reason": mandatory_reason,
                               "target_increase_reason": increase_reason,
                               "early_exit": bool(target.early_exit),
                               "holding_state": holding_states.get(str(target.code), ""),
                               "slot_transition": selected_slot_transitions.get(str(target.code), ""),
                               "cap_enforcement": bool(target.cap_enforcement),
                               "liquidity_cap_notional": liquidity_limit if np.isfinite(liquidity_limit) else np.nan,
                               "liquidity_capped": liquidity_capped})
            cap_enforcement_actions += int(bool(target.cap_enforcement))
            if shares.get(target.code, 0.0) <= TOLERANCE:
                shares.pop(target.code, None)
                average_cost.pop(target.code, None)
                pending_mandatory_exit_codes.discard(str(target.code))

        gross_open = 0.0
        for code, quantity in shares.items():
            open_price = opening.get(code, np.nan)
            mark = float(open_price) if np.isfinite(open_price) else last_mark[code]
            gross_open += quantity * mark
        gross_close = 0.0
        for code, quantity in shares.items():
            close_price = closing.get(code, np.nan)
            if np.isfinite(close_price) and close_price > 0:
                last_mark[code] = float(close_price)
            gross_close += quantity * last_mark[code]
        nav_close = cash + gross_close
        locked_exposure = float(current.loc[~current.tradable, "current_notional"].sum()) if not current.empty else 0.0
        locked_cap_excess = max(0.0, locked_exposure - cap * nav_open)
        cap_shortfall = max(0.0, gross_open - cap * nav_open - locked_cap_excess)
        actual_open = {
            code: quantity * (float(opening.get(code)) if np.isfinite(opening.get(code, np.nan)) else last_mark[code])
            for code, quantity in shares.items()
        }
        target_error = float(sum(abs(actual_open.get(row.code, 0.0) - row.target_notional) for row in targets.itertuples()))
        tracking_error = target_error / nav_open if nav_open > TOLERANCE else 0.0
        tracking_error_sum += tracking_error
        missed_target_sum += target_error
        nav_rows.append({"date": date, "g_cap_for_open": cap, "opening_nav": nav_open,
                         "cash_close": cash, "gross_open": gross_open, "gross_close": gross_close,
                         "nav_close": nav_close, "mean_g_utilization": 0.0 if cap * nav_open <= TOLERANCE else gross_open / (cap * nav_open),
                         "locked_exposure_open": locked_exposure, "locked_cap_excess": locked_cap_excess,
                         "executable_cap_shortfall": cap_shortfall,
                         "target_tracking_error": tracking_error,
                         "missed_target_notional": target_error,
                         "transaction_cost_cumulative": transaction_cost,
                         "routine_action_count": day_routine_actions,
                         "mandatory_exception_count": day_mandatory_exceptions,
                         "maximum_total_actions_count": day_routine_actions + day_mandatory_exceptions,
                         "desired_slot_count": desired_slots,
                         "fundable_slot_count": fundable_slots,
                         "contingency_action_reserve": contingency_action_reserve,
                         "staged_g_contingency": staged_g_contingency,
                         "staged_g_contract": staged_g_contract,
                         "g_interaction_profile": g_interaction_profile,
                         "g_downgrade": g_policy.g_downgrade,
                         "g_recent_downgrade": recent_g_downgrade,
                         "weak_stock_evidence": weak_stock_evidence,
                         "conditional_slot_contractions": sum(
                             value == "EXIT_G_CONDITIONED_SLOT_CONTRACTION"
                             for value in selected_slot_transitions.values()
                         ),
                         "policy_cap_utilization": g_policy.cap_utilization,
                         "policy_admission_quantile": admission_policy.admission_quantile,
                         "policy_replacement_margin": g_policy.replacement_margin,
                         "policy_score_drop_ratio": g_policy.score_drop_ratio,
                         "policy_protect_strong": g_policy.protect_strong,
                         "strong_opportunity_breadth": strong_breadth,
                         "eligible_opportunity_count": len(valid),
                         "opportunity_slots_unfilled": max(0.0, float(desired_slots) - len(valid)) if dynamic_base_slots is not None else 0.0,
                         "g_required_cash": max(0.0, nav_close * (1.0 - cap)),
                         "opportunity_required_cash": max(0.0, nav_close * (cap - target_cap)),
                         "avoidable_idle_cash": max(0.0, cash - max(0.0, nav_close * (1.0 - cap)) - max(0.0, nav_close * (cap - target_cap))),
                         "state_strong_count": sum(value == "STRONG" for value in holding_states.values()),
                         "state_normal_count": sum(value == "NORMAL" for value in holding_states.values()),
                         "state_weak_count": sum(value == "WEAK" for value in holding_states.values()),
                         "state_deteriorating_count": sum(value == "DETERIORATING" for value in holding_states.values()),
                         "dynamic_entries_cumulative": dynamic_entries,
                         "dynamic_replacements_cumulative": dynamic_replacements,
                         "dynamic_weak_exits_cumulative": dynamic_weak_exits,
                         "slot_transition_decisions": json.dumps(
                             selected_slot_transitions, sort_keys=True, separators=(",", ":")
                         ),
                         "open_cap_invariant": cap_shortfall <= TOLERANCE})
        for code, quantity in sorted(shares.items()):
            notional = quantity * last_mark[code]
            exposure_rows.append({"date": date, "code": code, "notional": notional,
                                  "portfolio_weight": notional / nav_close if nav_close else 0.0,
                                  "valid": code in active, "score": max(active.get(code, {None: np.nan}).values())})
        previous_scores = {code: max(values.values()) for code, values in active.items()}
        previous_g_cap = cap
        if "volume" in day:
            prior_session_volume = {
                str(code): float(volume)
                for code, volume in day.volume.items()
                if np.isfinite(volume) and volume > 0
            }

    nav = pd.DataFrame(nav_rows)
    if routine_action_budget_total is not None and nav.routine_action_count.max() > routine_action_budget_total:
        raise ValueError("ROUTINE_ACTION_BUDGET_EXCEEDED")
    if strict_total_action_budget is not None and (
        nav.routine_action_count + nav.mandatory_exception_count
    ).max() > strict_total_action_budget:
        raise ValueError("STRICT_TOTAL_ACTION_BUDGET_EXCEEDED")
    nav["drawdown"] = nav.nav_close / nav.nav_close.cummax() - 1.0
    events = pd.DataFrame(event_rows)
    exposure = pd.DataFrame(exposure_rows)
    stats: dict[str, float | int | bool | str] = {
        "execution_abstraction": execution_abstraction,
        "starting_capital": initial_capital,
        "year_end_value": float(nav.nav_close.iloc[-1]),
        "yearly_return": float(nav.nav_close.iloc[-1] / initial_capital - 1.0),
        "mdd": float(nav.drawdown.min()),
        "mean_gross_utilization": float((nav.gross_close / nav.nav_close).mean()),
        "mean_idle_cash": float((nav.cash_close / nav.nav_close).mean()),
        "mean_g_required_cash": float((nav.g_required_cash / nav.nav_close).mean()),
        "mean_opportunity_required_cash": float((nav.opportunity_required_cash / nav.nav_close).mean()),
        "mean_avoidable_idle_cash": float((nav.avoidable_idle_cash / nav.nav_close).mean()),
        "dynamic_slots_enabled": dynamic_base_slots is not None,
        "dynamic_allocation_power": dynamic_allocation_power if dynamic_base_slots is not None else 1.0,
        "maximum_desired_slots": int(nav.desired_slot_count.max()) if dynamic_base_slots is not None else 0,
        "mean_strong_opportunity_breadth": float(nav.strong_opportunity_breadth.mean()),
        "dynamic_entries": dynamic_entries,
        "dynamic_replacements": dynamic_replacements,
        "dynamic_weak_exits": dynamic_weak_exits,
        "mean_g_cap_utilization": float(nav.mean_g_utilization.mean()),
        "turnover_notional": turnover,
        "action_count": action_count,
        "routine_action_count": routine_action_count,
        "maximum_routine_actions_per_day": int(nav.routine_action_count.max()),
        "maximum_total_actions_per_day": int((nav.routine_action_count + nav.mandatory_exception_count).max()),
        "p95_routine_actions_per_day": float(nav.routine_action_count.quantile(0.95)),
        "mean_routine_actions_per_day": float(nav.routine_action_count.mean()),
        "routine_days_over_budget": int(
            (nav.routine_action_count > (routine_action_budget_total or 10)).sum()
        ),
        "mandatory_exception_count": mandatory_exception_count,
        "mandatory_exception_days": int((nav.mandatory_exception_count > 0).sum()),
        "admissions_suppressed": admissions_suppressed,
        "early_exit_actions": early_exit_actions,
        "cap_enforcement_actions": cap_enforcement_actions,
        "target_increases": increases,
        "target_decreases": decreases,
        "new_code_funded_at_prior_g_cap": new_at_cap,
        "capital_redistributed_to_new_codes": redistributed,
        "mean_target_tracking_error": tracking_error_sum / len(nav),
        "missed_target_notional_sum": missed_target_sum,
        "transaction_cost_ntd": transaction_cost,
        "liquidity_capped_actions": liquidity_capped_actions,
        "liquidity_unfilled_notional_ntd": liquidity_unfilled_notional,
        "maximum_cap_shortfall": float(nav.executable_cap_shortfall.max()),
        "cap_shortfall_sessions": int((nav.executable_cap_shortfall > TOLERANCE).sum()),
        "maximum_locked_exposure": float(nav.locked_exposure_open.max()),
        "maximum_locked_cap_excess": float(nav.locked_cap_excess.max()),
        "locked_exposure_sessions": int((nav.locked_exposure_open > TOLERANCE).sum()),
        "all_open_cap_invariants_pass": bool(nav.open_cap_invariant.all()),
    }
    return nav, events, exposure, stats


def run(trades_path: Path, g_ledger_path: Path, source: Path, output_dir: Path) -> None:
    """Run the strict canonical I=1, M=1 yearly-reset baseline."""
    trades = _load_trades(trades_path)
    for column in ("signal_date", "entry_date", "exit_date"):
        validate_development_dates(trades[column])
    if not np.allclose(pd.to_numeric(trades.m_score, errors="raise"), 1.0):
        raise ValueError("strict canonical target-weight baseline requires M=1")
    output_dir.mkdir(parents=True, exist_ok=True)
    annual: list[dict[str, object]] = []
    nav_frames: list[pd.DataFrame] = []
    event_frames: list[pd.DataFrame] = []
    exposure_frames: list[pd.DataFrame] = []
    for year in range(2017, 2026):
        market = load_nested_yearly_market_csv(_archive_for_year(source, year), year)
        market["date"] = pd.to_datetime(market.date, errors="raise")
        sessions = pd.DatetimeIndex(sorted(market.date.unique()))
        execution_caps, direct_caps = _execution_caps(g_ledger_path, sessions)
        year_trades = yearly_reset_trades_for_year(trades, year)
        _assert_trade_timing(year_trades, market, direct_caps)
        relevant = set(year_trades.code)
        year_market = market.loc[market.code.astype(str).str.zfill(4).isin(relevant)].copy()
        nav, events, exposure, stats = replay_year_target_weight(
            year_trades, year_market, execution_caps, sessions
        )
        nav["year"] = year
        events["year"] = year
        exposure["year"] = year
        nav_frames.append(nav)
        if not events.empty:
            event_frames.append(events)
        if not exposure.empty:
            exposure_frames.append(exposure)
        annual.append({"year": year, **stats, "frozen_trade_identities_in_year": len(year_trades)})
    annual_frame = pd.DataFrame(annual)
    annual_frame.to_csv(output_dir / "yearly_reset_portfolio_profit_sum.csv", index=False)
    pd.concat(nav_frames, ignore_index=True).to_csv(
        output_dir / "daily_mark_to_market_nav.csv.gz", index=False, compression="gzip"
    )
    pd.concat(event_frames, ignore_index=True).to_csv(
        output_dir / "target_weight_events.csv.gz", index=False, compression="gzip"
    )
    pd.concat(exposure_frames, ignore_index=True).to_csv(
        output_dir / "daily_code_exposure.csv.gz", index=False, compression="gzip"
    )
    manifest = {
        "basis": "FULL_ACTIVE_CODE_COHORT_TARGET_WEIGHT__YEARLY_RESET__FRACTIONAL_ZERO_COST_RESEARCH_EXECUTION",
        "status": "RESEARCH_BASELINE_NOT_FROZEN",
        "uses_2026_outcomes": False,
        "information_i": "NEUTRAL_1_00",
        "allocation_m": "EQUAL_SCORE_1_00_BY_UNIQUE_ACTIVE_CODE",
        "g_outer_cap": "COMPOSITION_027__LIGHT_SWITCH_015",
        "lifecycle": "FROZEN_OBS10_ENTRY_EXIT_VALIDITY_DATES",
        "rebalance_execution": "DAILY_OBSERVABLE_OPEN__SELLS_BEFORE_BUYS",
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "trade_input_sha256": sha256(trades_path),
        "g_ledger_sha256": sha256(g_ledger_path),
        "market_archive_sha256": {
            str(_archive_for_year(source, year).name): sha256(_archive_for_year(source, year))
            for year in (2017, 2022)
        },
        "all_open_cap_invariants_pass": bool(annual_frame.all_open_cap_invariants_pass.all()),
        "maximum_cap_shortfall": float(annual_frame.maximum_cap_shortfall.max()),
        "cap_shortfall_sessions": int(annual_frame.cap_shortfall_sessions.sum()),
        "mean_year_end_value": float(annual_frame.year_end_value.mean()),
        "profit_sum_ntd": float((annual_frame.year_end_value - INITIAL_CAPITAL).sum()),
    }
    (output_dir / "portfolio_nav_result.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--g-ledger", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    run(args.trades, args.g_ledger, args.source, args.output_dir)


if __name__ == "__main__":
    main()
