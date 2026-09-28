"""Bounded current-carrier Job4 tier/repeat target-priority closure."""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job3_loser_dilution_three_stage as job3
from CODE.research import run_job4_corrective_research as inherited
from CODE.research.build_job4_signal_time_repeat_metadata import build as build_signal_time_events
from CODE.research.job4_baseline_v2_jev import _safe_adviser
from CODE.research.run_job4_baseline_v2_salvage import transformed
from CODE.research.run_job4_target_weight_portfolio import replay_year_target_weight
from tools.jev_adapter import JevUnavailable, MODEL

TASK = "JOB4-V3-CAPITAL-PRIORITY-COVERAGE-CLOSURE-20260928"
ROOT = Path("DATA/derived/job4_v3_capital_priority_coverage_20260928")
V3ROOT = Path("DATA/derived/job4_baseline_v2_yellow75_interaction_20260928")
SELECTROOT = Path("DATA/derived/job4_v3_strong_market_capture_20260928")
V3 = "SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G"
YELLOW = Path("DATA/derived/job4_corrective_gcond_jev_20260927/g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv")
BASE_PATH = V3ROOT / "replays" / V3
SELECT_PATH = SELECTROOT / "replays/V3_SELECT075_REPLACEMENT"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def function_source_sha(function) -> str:
    """Bind exact function source without Python bytecode or checkout paths."""
    source = inspect.getsource(function).replace("\r\n", "\n")
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


def priority_scores(rows: pd.DataFrame, *, tier_mode: str | None, repeat_schedule: str | None) -> pd.DataFrame:
    """Multiply existing V3 scores, leaving cohort/exit/G unchanged.

    The engine renormalizes active code scores under the same G cap; these are
    relative target priorities, not cash injections or execution throttles.
    """
    out = rows.copy()
    if tier_mode is not None:
        if tier_mode not in {"I_ONLY", "TIER_ONLY", "I_X_TIER"}:
            raise ValueError("UNKNOWN_INHERITED_TIER_MODE")
        tier = out.tier_identity.map({"RAPID20_HIGH_PRECISION": 1.25,
                                      "RAPID20_CORE": 1.0, "MONSTER50_CORE": 1.0,
                                      "RAPID20_RADAR": .75, "MONSTER50_RADAR": .75})
        if tier.isna().any():
            raise ValueError("UNKNOWN_NATIVE_TIER_IDENTITY")
        confirmed = out.i_revenue_confirmed.fillna(False).astype(bool)
        available = out.i_revenue_available.fillna(False).astype(bool)
        info = pd.Series(1.0, index=out.index)
        info.loc[confirmed] = 1.25
        info.loc[available & ~confirmed] = .75
        factor = {"I_ONLY": info, "TIER_ONLY": tier, "I_X_TIER": info * tier}[tier_mode]
        out["m_score"] = pd.to_numeric(out.m_score) * factor
    if repeat_schedule is not None:
        if repeat_schedule not in {"SECOND_ONLY_025", "DIMINISHING_050_025"}:
            raise ValueError("UNKNOWN_INHERITED_REPEAT_SCHEDULE")
        required = {"ignition_type", "repeat_ignition_number"}
        if not required.issubset(out.columns):
            raise ValueError("MISSING_DECISION_TIME_IGNITION_EVENT")
        eligible = (out.ignition_type.eq("REPEAT_SAME_LANE_IGNITION") &
                    out.i_revenue_confirmed.fillna(False).astype(bool))
        ordinal = pd.to_numeric(out.repeat_ignition_number, errors="raise")
        bonus = pd.Series(0.0, index=out.index)
        if repeat_schedule == "SECOND_ONLY_025":
            bonus.loc[eligible & ordinal.eq(1)] = .25
        else:
            bonus.loc[eligible & ordinal.eq(1)] = .50
            bonus.loc[eligible & ordinal.gt(1)] = .25
        out["m_score"] = pd.to_numeric(out.m_score) * (1 + bonus)
        out["repeat_priority_bonus"] = bonus
    if not np.isfinite(out.m_score).all() or out.m_score.le(0).any():
        raise ValueError("INVALID_PRIORITY_SCORE")
    return out


def coverage() -> pd.DataFrame:
    # Exact evidence pointers; the two gaps are not inferred from missing paths.
    rows = [
        ("FRONT", "FULL_NAV_OLDER_COMPATIBLE_CARRIER", "RADAR weak-entry downweight .50, alone and matched factorial before adopted V3", "RESULTS/JOB3_LOSER_DILUTION_THREE_STAGE_CONTINUATION_20260927.md"),
        ("MIDDLE", "FULL_NAV_OLDER_COMPATIBLE_CARRIER", "post-admission score concentration tested before adopted V3; power 1.3 is retained inside V3", "RESULTS/JOB3_GENERAL_SOLUTION_GXM_CONCENTRATION_20260927.md;RESULTS/JOB3_LOSER_DILUTION_THREE_STAGE_CONTINUATION_20260927.md"),
        ("BACK", "FULL_NAV_OLDER_COMPATIBLE_CARRIER", "early weak-name exit, alone and matched factorial before adopted V3", "RESULTS/JOB3_LOSER_DILUTION_THREE_STAGE_CONTINUATION_20260927.md"),
        ("FRONT_MIDDLE_BACK", "FULL_NAV_OLDER_COMPATIBLE_CARRIER", "all seven causal cells and baseline on earlier corrected carrier; FMB components inherited by V3", "RESULTS/JOB3_LOSER_DILUTION_THREE_STAGE_CONTINUATION_20260927.md"),
        ("SELECT", "FULL_NAV_CURRENT_CARRIER", "V3 Select .75 replacement full corrected NAV", "RESULTS/JOB4_V3_STRONG_MARKET_CAPTURE_2024_2025_20260928.md"),
        ("ALLOCATION", "FULL_NAV_OLDER_COMPATIBLE_CARRIER", "Allocation-034 plus current V3 score concentration; do not sum gains", "RESULTS/JOB3_THIRD_REVISION_ALLOCATION_SIZING_COUNTERFACTUAL_20260922.md;RESULTS/JOB3_GENERAL_SOLUTION_GXM_CONCENTRATION_20260927.md"),
        ("SIZING_CAP", "FULL_NAV_CURRENT_CARRIER", "V3 strong-market CAP/Sizing exact replay", "RESULTS/JOB4_V3_STRONG_MARKET_CAPTURE_2024_2025_20260928.md"),
        ("LIFECYCLE", "FULL_NAV_OLDER_COMPATIBLE_CARRIER", "Dynamic Trend20 and fixed lifecycle comparison on earlier carrier/engine; closed for this scope", "RESULTS/JOB4_IM_ADDREDUCE_LIFECYCLE_OPTIMIZATION_20260926.md"),
        ("GENERIC_ADD_REDUCE", "FULL_NAV_OLDER_COMPATIBLE_CARRIER", "execution throttle/action-budget vs exact target on earlier carrier/engine; distinct from signal target promotion", "RESULTS/JOB4_IM_ADDREDUCE_LIFECYCLE_OPTIMIZATION_20260926.md"),
        ("G_CONDITIONING", "FULL_NAV_CURRENT_CARRIER", "current and Yellow75 G/full NAV", "RESULTS/JOB4_V3_STRONG_MARKET_CAPTURE_2024_2025_20260928.md"),
        ("STRONG_WEAK_TIER_CAPITAL_PRIORITY", "SCREEN_OR_PROXY_ONLY", "native-tier 1.25/1/.75 and I 1.25/1/.75 only cheap cohort proxy; V3 FRONT RADAR .50 is overlapping direction but not same tier/I factor", "CODE/research/screen_job3_i_tier_interaction.py;RESULTS/JOB3_LOSER_DILUTION_THREE_STAGE_CONTINUATION_20260927.md"),
        ("REPEAT_CONFIRMATION_CAPITAL_PROMOTION", "SCREEN_OR_PROXY_ONLY", "decision-time I-confirmed repeat orders and problem-year screens; no exact-target V3 priority NAV; generic Add/Reduce is execution throttle", "CODE/research/build_job3_i_repeat_add_orders.py;DATA/derived/job3_third_revision/pool_ignition_addon_20260922/repeat_add_problem_year_screen.csv;RESULTS/JOB4_IM_ADDREDUCE_LIFECYCLE_OPTIMIZATION_20260926.md"),
    ]
    matrix = pd.DataFrame(rows, columns=["mechanism", "coverage_class", "exact_semantics_and_boundary", "evidence_paths"])
    matrix["current_v3_full_nav_gap"] = matrix.mechanism.isin(["STRONG_WEAK_TIER_CAPITAL_PRIORITY", "REPEAT_CONFIRMATION_CAPITAL_PROMOTION"])
    matrix.to_csv(ROOT / "mechanism_coverage_matrix.csv", index=False)
    return matrix


def live_coverage(matrix: pd.DataFrame) -> dict:
    choices = {
        "RUN_TIER_PRIORITY_ONLY": "Only native-tier/I relative target priority needs current-V3 NAV.",
        "RUN_REPEAT_PROMOTION_ONLY": "Only I-confirmed repeat relative target promotion needs current-V3 NAV.",
        "RUN_BOTH_AS_BOUNDED_INTERACTION": "Both distinct gaps need standalone and minimal matched interaction tests.",
        "ALL_RELEVANT_MECHANISMS_ALREADY_CLOSED": "Exact evidence closes both proposed mechanisms; no replay.",
        "NEED_MORE_EVIDENCE": "Abstain if source or semantic coverage cannot be resolved.",
    }
    facts = {
        "coverage": matrix[["mechanism", "coverage_class", "exact_semantics_and_boundary"]].to_dict("records"),
        "reference_v3_geometric": .278795, "select075_geometric": .283304,
        "select075_matched_delta_2024_pp": 1.4198, "select075_matched_delta_2025_pp": 1.1186,
        "repeat_screen_2024_second_add25_points": -.001112099452645811,
        "repeat_screen_2025_second_add25_points": -.011346918068058784,
        "repeat_screen_2024_third_plus_add25_points": .00783555668589849,
        "repeat_screen_2025_third_plus_add25_points": .0017383029832768342,
        "closed_research_not_reopened": True, "no_new_mechanism": True,
    }
    adviser, credential = _safe_adviser()
    record = {"task_id": TASK, "stage": "MECHANISM_COVERAGE", "model_requested": MODEL,
              "advisory_only": True, "credential": credential, "choices": choices, "facts": facts,
              "evidence_sha256": {str(ROOT / "mechanism_coverage_matrix.csv"): sha(ROOT / "mechanism_coverage_matrix.csv")},
              "called_at_utc": datetime.now(timezone.utc).isoformat()}
    if adviser is None:
        record.update(status="JEV_CAPABILITY_BLOCKED", failure_class="CREDENTIALS_UNAVAILABLE")
    else:
        try:
            answer = adviser({"checkpoint": "MECHANISM_COVERAGE", "decision_class": "bounded_job4_capital_priority_coverage",
                              "risk_level": "MEDIUM", "input_scope": {"question": "Rank only lawful unclosed mechanisms; use exact coverage and abstain if insufficient.", "choices": choices},
                              "deterministic_facts": facts})
            record.update(status="LIVE_TYPED_RESPONSE", result=answer["result"], confidence=answer["confidence"], service_metadata=answer["service_metadata"])
        except JevUnavailable as error:
            record.update(status="JEV_CAPABILITY_BLOCKED", failure_class=str(error))
        except ValueError:
            record.update(status="JEV_CAPABILITY_BLOCKED", failure_class="INVALID_TYPED_RESPONSE")
    (ROOT / "jev_mechanism_coverage_ranking.json").write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"jev_status": record["status"], "choice": record.get("result", {}).get("choice")}))
    return record


def prepare() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    matrix = coverage()
    live_coverage(matrix)


def load_carrier():
    base, fmb, original, _current, labels, markets = inherited.load_inputs()
    yellow = pd.read_csv(YELLOW, parse_dates=["decision_date"])
    yellow["current_cap"] = yellow.current_cap.fillna(0.0)
    v3 = transformed(base, fmb, yellow, {"RET20_GREEN", "MIDDLE130"})
    pin = json.loads((BASE_PATH / "corrective_input_fingerprint.json").read_text())
    if inherited.frame_hash(v3) != pin["scored_frame_sha256"] or inherited.frame_hash(yellow) != pin["g_frame_sha256"]:
        raise ValueError("EXACT_V3_CARRIER_DRIFT")
    select = v3.loc[pd.to_numeric(base.ret20_percentile).loc[v3.index].ge(.75)].copy()
    select_pin = json.loads((SELECT_PATH / "candidate_input_fingerprint.json").read_text())
    if inherited.frame_hash(select) != select_pin["scored_frame_sha256"]:
        raise ValueError("EXACT_SELECT075_CARRIER_DRIFT")
    # Ordinals must be computed from the pre-select carrier so filtering cannot
    # spuriously relabel a later repeat as a first ignition.
    events_path = ROOT / "signal_time_ignition_metadata_pit.csv.gz"
    if events_path.exists():
        event = pd.read_csv(events_path, index_col="carrier_index")
        if len(event) != len(base) or not event.index.equals(base.index):
            raise ValueError("IGNITION_METADATA_CACHE_DRIFT")
    else:
        event = build_signal_time_events(base)
        event.index.name = "carrier_index"
        event.to_csv(events_path, compression="gzip")
    # Existing decision-time flags are the same existing positive+accelerating
    # revenue definition; a nonzero mismatch forbids the promotion replay.
    replicated = base.positive_yoy.fillna(False).astype(bool) & base.accelerating_yoy.fillna(False).astype(bool)
    disagreement = int(base.i_revenue_confirmed.fillna(False).astype(bool).ne(replicated).sum())
    if disagreement:
        raise ValueError(f"I_REVENUE_CONFIRMATION_DISAGREEMENT {disagreement}")
    v3 = v3.join(event)
    select = select.join(event)
    if v3[["ignition_type", "repeat_ignition_number"]].isna().any().any():
        raise ValueError("V3_EVENT_JOIN_MISSING")
    legacy_path = ROOT / "decision_time_ignition_metadata.csv.gz"
    legacy_audit = {}
    if legacy_path.exists():
        legacy = pd.read_csv(legacy_path, index_col="carrier_index")
        if legacy.index.equals(event.index):
            invalid_old_repeat = (legacy.ignition_type.eq("REPEAT_SAME_LANE_IGNITION") &
                                  ~event.ignition_type.eq("REPEAT_SAME_LANE_IGNITION") &
                                  base.i_revenue_confirmed.fillna(False).astype(bool))
            legacy_audit = {"inherited_entry_order_metadata_sha256": sha(legacy_path),
                            "old_i_confirmed_repeats_not_signal_time_repeat": int(invalid_old_repeat.sum()),
                            "old_i_confirmed_repeats_not_signal_time_repeat_select075": int(invalid_old_repeat.loc[select.index].sum())}
    (ROOT / "carrier_eligibility_audit.json").write_text(json.dumps({
        "base_rows": len(base), "v3_rows": len(v3), "select075_rows": len(select),
        "confirmed_flag_disagreements": disagreement,
        "v3_repeat_i_confirmed": int((v3.ignition_type.eq("REPEAT_SAME_LANE_IGNITION") & v3.i_revenue_confirmed).sum()),
        "select075_repeat_i_confirmed": int((select.ignition_type.eq("REPEAT_SAME_LANE_IGNITION") & select.i_revenue_confirmed).sum()),
        "event_metadata_sha256": sha(events_path),
        "signal_before_entry": bool((base.signal_date < base.entry_date).all()),
        "max_trade_date": str(base.exit_date.max().date()),
        "same_signal_batch_semantics": "strict_prior_signal_batch_and_prior_entry_le_signal_close_lt_prior_exit",
        "exploratory_entry_order_replay_superseded": True, **legacy_audit,
    }, indent=2) + "\n")
    return v3, select, yellow, original, labels, markets


def replay_one(name: str, rows: pd.DataFrame, yellow: pd.DataFrame, original: pd.DataFrame,
               labels: pd.DataFrame, markets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    dest = ROOT / "replays" / name
    dest.mkdir(parents=True, exist_ok=True)
    design = {"task_id": TASK, "candidate_id": name,
              "scored_frame_sha256": inherited.frame_hash(rows),
              "g_frame_sha256": inherited.frame_hash(yellow),
              "source_hashes": inherited.immutable_source_hashes(),
              "original_g_frame_sha256": inherited.frame_hash(original),
              "labels_frame_sha256": inherited.frame_hash(labels),
              "engine_sha256": sha(Path("CODE/research/run_job4_target_weight_portfolio.py")),
              "gxm_wrapper_sha256": sha(Path(gxm.__file__)),
              "priority_logic_sha256": function_source_sha(priority_scores),
              "replay_callback_logic_sha256": function_source_sha(replay_one),
              "event_metadata_sha256": sha(ROOT / "signal_time_ignition_metadata_pit.csv.gz"),
              "yellow_orange_per_code_ceiling": .01,
              "execution": "EXACT_TARGET_SHARED_CASH_YEARLY_RESET_NEXT_OPEN_NO_LEVERAGE",
              "transaction_cost_bps": 0}
    pin = dest / "candidate_input_fingerprint.json"
    complete = ((dest / "yearly_metrics.csv").exists() and
                all((dest / "nav" / f"{year}.csv").exists() and
                    (dest / "exposure" / f"{year}.csv.gz").exists() for year in range(2017, 2026)))
    if complete and not pin.exists():
        raise ValueError("CANDIDATE_PIN_MISSING " + name)
    if pin.exists() and json.loads(pin.read_text()) != design:
        raise ValueError("CANDIDATE_IDENTITY_DRIFT " + name)
    if complete:
        print("REUSE_EXACT " + name, flush=True)
        return pd.read_csv(dest / "yearly_metrics.csv")
    pin.write_text(json.dumps(design, indent=2) + "\n")

    def monitored(trades, market, caps, sessions, **kwargs):
        state = gxm._state_map(yellow, sessions)
        ceiling = {r.date: (.01 if r.g_state_for_open in {"YELLOW", "ORANGE"} else 1.0)
                   for r in state.itertuples(index=False)}
        nav, events, exposure, stats = replay_year_target_weight(
            trades, market, caps, sessions, per_code_ceiling_by_date=ceiling, **kwargs)
        year = int(sessions[0].year)
        (dest / "nav").mkdir(exist_ok=True)
        (dest / "exposure").mkdir(exist_ok=True)
        nav.to_csv(dest / "nav" / f"{year}.csv", index=False)
        exposure.to_csv(dest / "exposure" / f"{year}.csv.gz", index=False, compression="gzip")
        print("YEAR_DONE " + name + " " + str(year), flush=True)
        return nav, events, exposure, stats

    print("REPLAY_START " + name, flush=True)
    result = gxm.replay_candidate(candidate_id=name, scored_trades=rows, g=yellow, g_profile=name,
                                  markets=markets, source=gxm.DEFAULT_SOURCE, original_g=original,
                                  output_root=ROOT, diagnostic_labels=labels,
                                  replay_function=monitored)
    print("REPLAY_DONE " + name, flush=True)
    return result[0]


def replay() -> None:
    ranking = json.loads((ROOT / "jev_mechanism_coverage_ranking.json").read_text())
    if ranking["status"] != "LIVE_TYPED_RESPONSE":
        raise ValueError("LIVE_JEV_COVERAGE_UNAVAILABLE")
    matrix = pd.read_csv(ROOT / "mechanism_coverage_matrix.csv").set_index("mechanism")
    if (matrix.loc[["STRONG_WEAK_TIER_CAPITAL_PRIORITY", "REPEAT_CONFIRMATION_CAPITAL_PROMOTION"], "coverage_class"]
            != "SCREEN_OR_PROXY_ONLY").any():
        raise ValueError("UNSUPPORTED_COVERAGE_REPLAY")
    v3, select, yellow, original, labels, markets = load_carrier()
    designs = [("V3_GLOBAL", v3), ("V3_SELECT075_REPLACEMENT", select)]
    designs += [("TIER_" + mode, priority_scores(select, tier_mode=mode, repeat_schedule=None))
                for mode in ("I_ONLY", "TIER_ONLY", "I_X_TIER")]
    designs += [("REPEAT_" + schedule, priority_scores(select, tier_mode=None, repeat_schedule=schedule))
                for schedule in ("SECOND_ONLY_025", "DIMINISHING_050_025")]
    for name, rows in designs:
        replay_one(name, rows, yellow, original, labels, markets)


def replay_pit() -> None:
    """Correct the inherited entry-order screen without rerunning tier/V3 NAV."""
    _v3, select, yellow, original, labels, markets = load_carrier()
    for schedule in ("SECOND_ONLY_025", "DIMINISHING_050_025"):
        name = "REPEAT_" + schedule + "_SIGNAL_PIT"
        rows = priority_scores(select, tier_mode=None, repeat_schedule=schedule)
        replay_one(name, rows, yellow, original, labels, markets)


def replay_tier_pit() -> None:
    """Rebind tier cells to the corrected signal-time metadata and callback pin."""
    _v3, select, yellow, original, labels, markets = load_carrier()
    for mode in ("I_ONLY", "TIER_ONLY", "I_X_TIER"):
        replay_one("TIER_" + mode + "_SIGNAL_PIT", priority_scores(select, tier_mode=mode, repeat_schedule=None),
                   yellow, original, labels, markets)


def standalone_choice() -> tuple[str, str]:
    """Predeclared no-grid interaction choice from measured standalone evidence."""
    reference = pd.read_csv(SELECT_PATH / "yearly_metrics.csv").set_index("year")
    tier_modes = ["I_ONLY", "TIER_ONLY", "I_X_TIER"]
    choices = []
    for mode in tier_modes:
        candidate = pd.read_csv(ROOT / "replays" / ("TIER_" + mode) / "yearly_metrics.csv").set_index("year")
        sample = candidate.loc[2018:2025, "yearly_return"]
        geo = float(np.expm1(np.log1p(sample).mean()))
        target_delta = float((candidate.loc[[2024, 2025], "yearly_return"] - reference.loc[[2024, 2025], "yearly_return"]).sum())
        choices.append((target_delta, geo, mode))
    chosen_tier = max(choices)[2]
    # Existing screens show second-only negative in both 2024/25; third-plus
    # is positive in both. The inherited diminishing schedule is the only
    # lawful schedule with a third-plus effect, independent of NAV outcomes.
    return chosen_tier, "DIMINISHING_050_025"


def interaction() -> None:
    tier_mode, schedule = standalone_choice()
    v3, select, yellow, original, labels, markets = load_carrier()
    name = "TIER_" + tier_mode + "__REPEAT_" + schedule + "_SIGNAL_PIT"
    rows = priority_scores(select, tier_mode=tier_mode, repeat_schedule=schedule)
    (ROOT / "interaction_choice.json").write_text(json.dumps({
        "tier_mode": tier_mode, "repeat_schedule": schedule, "candidate_id": name,
        "tier_selection": "max_2024_2025_sum_matched_return_then_2018_2025_geo_among_three_inherited_modes",
        "repeat_selection": "prior_problem_year_screen_second_only_negative_both_years_third_plus_positive_both_years",
        "not_new_grid": True, "jev_coverage_choice": json.loads((ROOT / "jev_mechanism_coverage_ranking.json").read_text())["result"]["choice"]}, indent=2) + "\n")
    replay_one(name, rows, yellow, original, labels, markets)


def _active_metadata(rows: pd.DataFrame, year: int, exposure: pd.DataFrame,
                     sessions: pd.DatetimeIndex) -> pd.DataFrame:
    trades = gxm.yearly_reset_trades_for_year(rows, year).copy()
    if trades.empty or exposure.empty:
        return pd.DataFrame(columns=["date", "code", "tier_identity", "repeat_priority_bonus"])
    trades["priority_identity"] = np.arange(len(trades))
    entries = {date: group for date, group in trades.groupby("entry_date", sort=False)}
    exits = {date: group for date, group in trades.groupby("exit_date", sort=False)}
    active: dict[str, dict[int, tuple[float, str, float]]] = {}
    records = []
    # The replay advances identity state on *every* market session, including
    # G=0 sessions with no funded exposure. Skipping those loses later-valid
    # identities when capital reopens.
    for date in sessions:
        for row in exits.get(date, pd.DataFrame()).itertuples(index=False):
            code = str(row.code).zfill(4)
            if code in active:
                active[code].pop(row.priority_identity, None)
                if not active[code]:
                    active.pop(code)
        for row in entries.get(date, pd.DataFrame()).itertuples(index=False):
            code = str(row.code).zfill(4)
            active.setdefault(code, {})[row.priority_identity] = (
                float(row.m_score), str(row.tier_identity), float(getattr(row, "repeat_priority_bonus", 0.0)))
        for code, identities in active.items():
            score, tier, bonus = max(identities.values(), key=lambda value: value[0])
            records.append((date, code, tier, bonus))
    return pd.DataFrame(records, columns=["date", "code", "tier_identity", "repeat_priority_bonus"])


def downside_regime_guard(candidate: pd.DataFrame, reference: pd.DataFrame) -> bool:
    """Reject new losing years, a shifted worst-drawdown year, or weaker 2022 MDD.

    The magnitude of worst-year MDD drift is reported separately; no invented
    tolerance or zero-deterioration rule is silently substituted for regime.
    """
    return bool(set(candidate.index[candidate.yearly_return.lt(0)]) <=
                set(reference.index[reference.yearly_return.lt(0)]) and
                int(candidate.mdd.idxmin()) == int(reference.mdd.idxmin()) and
                float(candidate.loc[2022, "mdd"]) >= float(reference.loc[2022, "mdd"]))


def analyze() -> None:
    choice = json.loads((ROOT / "interaction_choice.json").read_text())
    names = ["V3_GLOBAL", "V3_SELECT075_REPLACEMENT", "TIER_I_ONLY_SIGNAL_PIT", "TIER_TIER_ONLY_SIGNAL_PIT", "TIER_I_X_TIER_SIGNAL_PIT",
             "REPEAT_SECOND_ONLY_025_SIGNAL_PIT", "REPEAT_DIMINISHING_050_025_SIGNAL_PIT", choice["candidate_id"]]
    annual = {name: pd.read_csv(ROOT / "replays" / name / "yearly_metrics.csv").set_index("year") for name in names}
    for mode in ("I_ONLY", "TIER_ONLY", "I_X_TIER"):
        exploratory = pd.read_csv(ROOT / "replays" / ("TIER_" + mode) / "yearly_metrics.csv").set_index("year")
        corrected = annual["TIER_" + mode + "_SIGNAL_PIT"]
        if not np.allclose(exploratory.yearly_return, corrected.yearly_return, atol=1e-12, rtol=0):
            raise ValueError("TIER_SCORE_SHOULD_NOT_DEPEND_ON_REPEAT_METADATA " + mode)
    for name, reference in (("V3_GLOBAL", BASE_PATH), ("V3_SELECT075_REPLACEMENT", SELECT_PATH)):
        inherited_annual = pd.read_csv(reference / "yearly_metrics.csv").set_index("year")
        if not np.allclose(annual[name].yearly_return, inherited_annual.yearly_return, atol=1e-12, rtol=0):
            raise ValueError("REFERENCE_NAV_NONIDENTICAL " + name)
    v3, select, yellow, original, labels, markets = load_carrier()
    del markets
    carrier = {"V3_GLOBAL": v3, "V3_SELECT075_REPLACEMENT": select}
    carrier.update({"TIER_" + mode + "_SIGNAL_PIT": priority_scores(select, tier_mode=mode, repeat_schedule=None)
                    for mode in ("I_ONLY", "TIER_ONLY", "I_X_TIER")})
    carrier.update({"REPEAT_" + schedule + "_SIGNAL_PIT": priority_scores(select, tier_mode=None, repeat_schedule=schedule)
                    for schedule in ("SECOND_ONLY_025", "DIMINISHING_050_025")})
    carrier[choice["candidate_id"]] = priority_scores(select, tier_mode=choice["tier_mode"], repeat_schedule=choice["repeat_schedule"])
    ref = annual["V3_SELECT075_REPLACEMENT"]
    base = annual["V3_GLOBAL"]
    sample_base = base.loc[2018:2025, "yearly_return"]
    sample_ref = ref.loc[2018:2025, "yearly_return"]
    strongest = int(sample_base.idxmax())
    comparison, annual_rows, interaction_rows = [], [], []
    for name in names:
        frame = annual[name]
        if set(range(2017, 2026)) != set(frame.index):
            raise ValueError("INCOMPLETE_REPLAY_YEARS " + name)
        if not frame.all_open_cap_invariants_pass.astype(str).eq("True").all():
            raise ValueError("CAP_INVARIANT_FAILED " + name)
        if not np.allclose(frame.code_pnl_reconciliation_ntd, 0.0, atol=1e-4):
            raise ValueError("CODE_PNL_RECONCILIATION_FAILED " + name)
        sample = frame.loc[2018:2025]
        ret = sample.yearly_return.astype(float)
        geo = float(np.expm1(np.log1p(ret).mean()))
        loo = {year: float(np.expm1(np.log1p(ret.drop(year)).mean())) for year in range(2018, 2026)}
        matched_loo = {year: 100 * (value - float(np.expm1(np.log1p(sample_ref.drop(year)).mean())))
                       for year, value in loo.items()}
        capital, weights, tier_notionals, repeat_notional, red_zero = 0.0, [], {}, 0.0, True
        for year in range(2018, 2026):
            dest = ROOT / "replays" / name
            exp = pd.read_csv(dest / "exposure" / f"{year}.csv.gz", dtype={"code": str}, parse_dates=["date"])
            nav = pd.read_csv(dest / "nav" / f"{year}.csv", parse_dates=["date"])
            red = gxm._state_map(yellow, pd.DatetimeIndex(nav.date)).set_index("date")
            red_days = red.index[red.g_state_for_open.eq("RED")]
            red_nav = nav.set_index("date").reindex(red_days)
            if len(red_nav) and (red_nav.g_cap_for_open.gt(1e-10).any() or
                                 (red_nav.gross_close - red_nav.locked_exposure_open).gt(1e-6).any()):
                red_zero = False
            if exp.empty:
                continue
            exp["code"] = exp.code.str.zfill(4)
            capital += float(exp.notional.sum())
            weights.extend(exp.portfolio_weight.astype(float).tolist())
            meta = _active_metadata(carrier[name], year, exp, pd.DatetimeIndex(nav.date))
            joint = exp.merge(meta, on=["date", "code"], how="left", validate="many_to_one")
            if joint.valid.fillna(False).astype(bool).any() and joint.loc[joint.valid.fillna(False).astype(bool), "tier_identity"].isna().any():
                raise ValueError("ACTIVE_TIER_ATTRIBUTION_MISSING " + name)
            for tier, amount in joint.groupby("tier_identity", dropna=False).notional.sum().items():
                tier_notionals[str(tier)] = tier_notionals.get(str(tier), 0.0) + float(amount)
            repeat_notional += float(joint.loc[joint.repeat_priority_bonus.fillna(0).gt(0), "notional"].sum())
        tier_strong = tier_notionals.get("RAPID20_HIGH_PRECISION", 0.0) / capital if capital else np.nan
        tier_weak = (tier_notionals.get("RAPID20_RADAR", 0.0) + tier_notionals.get("MONSTER50_RADAR", 0.0)) / capital if capital else np.nan
        delta24 = 100 * float(frame.loc[2024, "yearly_return"] - ref.loc[2024, "yearly_return"])
        delta25 = 100 * float(frame.loc[2025, "yearly_return"] - ref.loc[2025, "yearly_return"])
        record = {"candidate_id": name, "geometric_2018_2025": geo, "arithmetic_2018_2025": float(ret.mean()),
                  "delta_geometric_vs_select075_pp": 100 * (geo - float(np.expm1(np.log1p(sample_ref).mean()))),
                  "return_2024": float(ret.loc[2024]), "return_2025": float(ret.loc[2025]),
                  "delta_2024_vs_v3_pp": 100 * float(ret.loc[2024] - base.loc[2024, "yearly_return"]),
                  "delta_2025_vs_v3_pp": 100 * float(ret.loc[2025] - base.loc[2025, "yearly_return"]),
                  "delta_2024_vs_select075_pp": delta24, "delta_2025_vs_select075_pp": delta25,
                  "return_2019_holdout": float(ret.loc[2019]),
                  "delta_2019_vs_select075_pp": 100 * float(ret.loc[2019] - ref.loc[2019, "yearly_return"]),
                  "return_2022": float(ret.loc[2022]), "mdd_2022": float(sample.loc[2022, "mdd"]),
                  "worst_annual_mdd": float(sample.mdd.min()), "v3_strongest_year": strongest,
                  "geo_ex_v3_strongest": loo[strongest], "matched_geo_ex_v3_strongest_pp": matched_loo[strongest],
                  "loyo_geo_min": min(loo.values()), "loyo_geo_max": max(loo.values()),
                  "loyo_matched_delta_min_pp": min(matched_loo.values()),
                  "loyo_matched_delta_json": json.dumps(matched_loo, sort_keys=True),
                  "effective_holdings": float(sample.mean_effective_holdings.mean()),
                  "executed_weight_p50": float(np.quantile(weights, .50)),
                  "executed_weight_p90": float(np.quantile(weights, .90)),
                  "executed_weight_p95": float(np.quantile(weights, .95)),
                  "executed_weight_max": float(np.max(weights)),
                  "top_decile_capital_day_share": float(sample.top_decile_capital_day_share.mean()),
                  "turnover_notional_mean": float(sample.turnover_notional.mean()),
                  "mean_gross_utilization": float(sample.mean_gross_utilization.mean()),
                  "mean_idle_cash": float(sample.mean_idle_cash.mean()),
                  "repeat_promoted_capital_share": repeat_notional / capital if capital else np.nan,
                  "strong_tier_capital_share": tier_strong, "weak_tier_capital_share": tier_weak,
                  "cap_invariants_pass": True, "red_safety_pass": red_zero,
                  "both_target_years_improve_vs_select075": bool(delta24 > 0 and delta25 > 0),
                  "geo_preserved_vs_select075": bool(geo >= float(np.expm1(np.log1p(sample_ref).mean())) - 1e-10),
                  "no_single_year_explains_gain": bool(min(matched_loo.values()) >= -1e-10),
                  "downside_regime_no_new_negative_year": bool(set(ret.index[ret.lt(0)]) <= set(sample_ref.index[sample_ref.lt(0)])),
                  "worst_mdd_not_worse": bool(float(sample.mdd.min()) >= float(ref.loc[2018:2025, "mdd"].min()) - 1e-10),
                  "no_new_structural_downside_regime": downside_regime_guard(sample, ref.loc[2018:2025]),
                  "source_annual_sha256": sha(ROOT / "replays" / name / "yearly_metrics.csv")}
        record["survives_strict"] = bool(name not in {"V3_GLOBAL", "V3_SELECT075_REPLACEMENT"} and
                                         record["both_target_years_improve_vs_select075"] and
                                         record["geo_preserved_vs_select075"] and record["no_single_year_explains_gain"] and
                                         record["downside_regime_no_new_negative_year"] and
                                         record["no_new_structural_downside_regime"] and red_zero)
        comparison.append(record)
        for year in range(2018, 2026):
            annual_rows.append({"candidate_id": name, "year": year,
                                "role": "NON_TARGET_HOLDOUT" if year == 2019 else ("TARGET_DIAGNOSTIC" if year in {2024, 2025} else "ROBUSTNESS"),
                                **{key: frame.loc[year, key] for key in ("yearly_return", "mdd", "formal_0050_return", "formal_0050_excess", "turnover_notional", "mean_gross_utilization", "mean_idle_cash", "mean_effective_holdings", "top_decile_capital_day_share")},
                                "matched_delta_vs_v3_pp": 100 * float(frame.loc[year, "yearly_return"] - base.loc[year, "yearly_return"]),
                                "matched_delta_vs_select075_pp": 100 * float(frame.loc[year, "yearly_return"] - ref.loc[year, "yearly_return"])})
    table = pd.DataFrame(comparison)
    table.to_csv(ROOT / "missing_mechanism_replay_comparison.csv", index=False)
    pd.DataFrame(annual_rows).to_csv(ROOT / "capital_priority_annual.csv", index=False)
    combo = choice["candidate_id"]
    tier = "TIER_" + choice["tier_mode"] + "_SIGNAL_PIT"
    repeat = "REPEAT_" + choice["repeat_schedule"] + "_SIGNAL_PIT"
    matrix = []
    for year in range(2018, 2026):
        vals = {key: float(annual[key].loc[year, "yearly_return"]) for key in ("V3_SELECT075_REPLACEMENT", tier, repeat, combo)}
        interaction = vals[combo] - vals[tier] - vals[repeat] + vals["V3_SELECT075_REPLACEMENT"]
        matrix.append({"year": year, "reference": vals["V3_SELECT075_REPLACEMENT"],
                       "tier": vals[tier], "repeat": vals[repeat], "combined": vals[combo],
                       "matched_interaction_return_pp": 100 * interaction,
                       "arithmetic_four_cell_reconciles": bool(np.isclose(interaction, vals[combo] - vals[tier] - vals[repeat] + vals["V3_SELECT075_REPLACEMENT"]))})
    pd.DataFrame(matrix).to_csv(ROOT / "capital_priority_interaction.csv", index=False)
    print(table[["candidate_id", "geometric_2018_2025", "delta_2024_vs_select075_pp", "delta_2025_vs_select075_pp", "survives_strict"]].to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["prepare", "replay", "replay_pit", "replay_tier_pit", "interaction", "analyze"])
    args = parser.parse_args()
    {"prepare": prepare, "replay": replay, "replay_pit": replay_pit, "replay_tier_pit": replay_tier_pit,
     "interaction": interaction, "analyze": analyze}[args.stage]()
