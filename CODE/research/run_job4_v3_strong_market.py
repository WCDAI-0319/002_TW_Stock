"""Bounded, same-engine V3 strong-market diagnostics and candidate projections."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job3_loser_dilution_three_stage as job3
from CODE.research import run_job4_corrective_research as inherited
from CODE.research.run_job4_baseline_v2_salvage import transformed
from CODE.research.run_job4_target_weight_portfolio import replay_year_target_weight
from CODE.research.job4_baseline_v2_jev import _safe_adviser
from tools.jev_adapter import JevUnavailable, MODEL

TASK = "JOB4-V3-STRONG-MARKET-CAPTURE-2024-2025-20260928"
ROOT = Path("DATA/derived/job4_v3_strong_market_capture_20260928")
PRIOR_V3 = Path("DATA/derived/job4_baseline_v2_yellow75_interaction_20260928")
PRIOR_STATE = Path("DATA/derived/job4_baseline_v3_state_beta_resolver_20260928")
CORRECTIVE = Path("DATA/derived/job4_corrective_gcond_jev_20260927")
V3 = "SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G"
YELLOW = CORRECTIVE / "g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def overlap_map(v3_hash: str) -> pd.DataFrame:
    entries = [
        ("GREEN_RET20_TILT", "ALREADY_IN_V3", "GREEN signal-date Ret20 score tilt 1.5 relative to 1.0, exponent 1.2", "No additive replay"),
        ("MIDDLE130", "ALREADY_IN_V3", "FMB middle_power 1.3 with front_factor 0.5", "No additive replay"),
        ("YELLOW75_G", "ALREADY_IN_V3", "FALSE_BRAKE_YELLOW75 G ledger", "Keep unchanged"),
        ("ROBUST_SELECT110_CAP0125", "OVERLAPPING_REPLACEMENT", "Select>=0.75 and 1.25% per-code ceiling only YELLOW/ORANGE, Current G, no V3 score transforms", "Separate the existing YELLOW/ORANGE 1.25% cap from the overlapping selector and Current G; project cap only onto V3"),
        ("CAP0125_ON_V3", "COMPATIBLE_INCREMENT_NOT_IN_V3", "Replace V3 YELLOW/ORANGE 1.00% ceiling with 1.25%, retaining V3 rows/scores and Yellow75 G", "Test global-in-time and strong-state-only application"),
        ("SIZING001__GLOBAL", "OVERLAPPING_REPLACEMENT", "1.00% ceiling in every G state; V3 already uses 1.00% in YELLOW/ORANGE", "Never globally adopt; independent strong-state action is 1.00% ceiling in GREEN only"),
        ("SIZING001_STRONG_STATE_ON_V3", "COMPATIBLE_INCREMENT_NOT_IN_V3", "Apply inherited 1.00% per-code ceiling to GREEN only when the fixed strong state holds", "Keep V3 YELLOW/ORANGE 1.00% unchanged; do not call CAP0125 and SIZING001 additive"),
        ("COMPOSITE_SELECT_110", "OVERLAPPING_REPLACEMENT", "Select>=0.75 plus 1.00% YELLOW/ORANGE ceiling, Current G; V3 already has 1.00% YELLOW/ORANGE and Select>=0.70", "Project only the 0.75 selector replacement onto V3; no second cap"),
        ("RET20_TILT150__GREEN", "ALREADY_IN_V3", "GREEN-only Ret20 score tilt", "No duplicate score multiplication"),
        ("ROBUST_FMB_MIDDLE130", "ALREADY_IN_V3", "FMB Middle1.3 score transform", "No duplicate exponentiation"),
        ("RET20_TILT150__GLOBAL", "OVERLAPPING_REPLACEMENT", "Ret20 1.5 tilt all states; V3 already tilts GREEN", "Only a non-GREEN extension could be incremental; avoid double tilt"),
        ("FIXED10__GLOBAL", "OVERLAPPING_REPLACEMENT", "Replace Dynamic Trend20 lifecycle with fixed ten-session extension for ret20>=0.75, with FMB earlier BACK exit respected", "If ranked, project as replacement of V3 exit timing, not extra profit"),
        ("0050_RESIDUAL_BETA", "SEMANTICALLY_INCOMPATIBLE", "Evaluation-only total-return sleeve lacks certified same-wallet settlement", "Closed by prior Job4 task; do not reopen"),
        ("OLDER_I140_ALLOCATION034", "OLD_ENGINE_ONLY", "Older-engine routing/sizing evidence not same corrected carrier", "No summed gain or direct V3 projection"),
    ]
    frame = pd.DataFrame(entries, columns=["candidate_or_component", "overlap_class", "exact_semantics", "allowed_incremental_action"])
    frame["v3_scored_frame_sha256"] = v3_hash
    frame.to_csv(ROOT / "v3_component_overlap_map.csv", index=False)
    return frame


def state_signature(base: pd.DataFrame) -> pd.DataFrame:
    inherited_state = pd.read_csv(PRIOR_STATE / "state_signature_matrix.csv", parse_dates=["date"])
    if inherited_state.year.max() != 2025 or inherited_state.year.min() != 2017:
        raise ValueError("INHERITED_STATE_YEAR_DRIFT")
    panel = base.assign(eligible=pd.to_numeric(base.ret20_percentile).ge(.70))
    signal = panel.groupby("signal_date").agg(
        signal_candidate_count=("code", "size"), eligible_count=("eligible", "sum"),
        ret20_breadth=("eligible", "mean"), revenue_confirmed_share=("i_revenue_confirmed", "mean"),
        score_p50=("m_score", "median"), score_p90=("m_score", lambda s: float(s.quantile(.90)))).reset_index()
    signal["score_dispersion"] = signal.score_p90 / signal.score_p50.where(signal.score_p50.gt(0))
    state = inherited_state[["date", "year", "g_state_for_open", "g_cap_for_open_source",
                             "lag_0050_ret20", "lag_0050_ret60", "0050_halted"]].copy()
    state["previous_alpha_session"] = state.groupby("year").date.shift(1)
    state = state.merge(signal, left_on="previous_alpha_session", right_on="signal_date", how="left", validate="many_to_one")
    state.drop(columns=["signal_date"], inplace=True)
    state["strong_state"] = state.lag_0050_ret20.gt(0) & state.revenue_confirmed_share.ge(.40)
    state["state_rule"] = "lagged_adjusted_0050_ret20_gt_0_AND_prior_signal_revenue_share_ge_0p40"
    state.to_csv(ROOT / "strong_market_state_signature.csv", index=False)
    summary = state.groupby("year").agg(
        sessions=("date", "size"), strong_sessions=("strong_state", "sum"),
        strong_green=("strong_state", lambda x: int((x & state.loc[x.index, "g_state_for_open"].eq("GREEN")).sum())),
        strong_yellow_orange=("strong_state", lambda x: int((x & state.loc[x.index, "g_state_for_open"].isin(["YELLOW", "ORANGE"])).sum())),
        mean_lag_ret20=("lag_0050_ret20", "mean"),
        mean_revenue_share=("revenue_confirmed_share", "mean"),
        mean_eligible_count=("eligible_count", "mean"),
        signal_coverage=("revenue_confirmed_share", lambda x: float(x.notna().mean()))).reset_index()
    summary.to_csv(ROOT / "strong_market_state_year_diagnostics.csv", index=False)
    return state


def live_rank(stage: str, choices: dict[str, str], facts: dict, evidence_paths: list[Path]) -> dict:
    adviser, credential = _safe_adviser()
    record = {"task_id": TASK, "stage": stage, "model_requested": MODEL,
              "advisory_only": True, "credential": credential, "choices": choices,
              "facts": facts, "evidence_sha256": {p.as_posix(): digest(p) for p in evidence_paths}}
    if adviser is None:
        record.update(status="JEV_CAPABILITY_BLOCKED", failure_class="CREDENTIALS_UNAVAILABLE")
    else:
        try:
            answer = adviser({"checkpoint": stage, "decision_class": "bounded_job4_strong_market_hypothesis_or_candidate_ranking",
                              "risk_level": "MEDIUM", "input_scope": {
                                  "question": "Rank the named lawful hypotheses or survivors for the stated 2024/2025 research objective; retain abstention when evidence is insufficient.",
                                  "choices": choices}, "deterministic_facts": facts})
            record.update(status="LIVE_TYPED_RESPONSE", result=answer["result"],
                          confidence=answer["confidence"], service_metadata=answer["service_metadata"])
        except JevUnavailable as error:
            record.update(status="JEV_CAPABILITY_BLOCKED", failure_class=str(error))
        except ValueError:
            record.update(status="JEV_CAPABILITY_BLOCKED", failure_class="INVALID_TYPED_RESPONSE")
    name = "jev_strong_market_hypothesis_ranking.json" if stage == "STRONG_MARKET_HYPOTHESIS" else "jev_strong_market_final_ranking.json"
    (ROOT / name).write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"jev_stage": stage, "status": record["status"], "choice": record.get("result", {}).get("choice")}))
    return record


def prepare() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    base = job3.normalized_trades(gxm.DEFAULT_TRADES)
    fmb = inherited.restore_fmb(base, pd.read_csv(inherited.FMB, dtype={"code": str}, low_memory=False))
    yellow = pd.read_csv(YELLOW, parse_dates=["decision_date"])
    yellow["current_cap"] = yellow.current_cap.fillna(0.0)
    v3 = transformed(base, fmb, yellow, {"RET20_GREEN", "MIDDLE130"})
    pin = json.loads((PRIOR_V3 / "replays" / V3 / "corrective_input_fingerprint.json").read_text())
    if inherited.frame_hash(v3) != pin["scored_frame_sha256"] or inherited.frame_hash(yellow) != pin["g_frame_sha256"]:
        raise ValueError("V3_COMPONENT_INPUT_DRIFT")
    overlap = overlap_map(pin["scored_frame_sha256"])
    state = state_signature(base)
    annual = pd.read_csv(PRIOR_V3 / "replays" / V3 / "yearly_metrics.csv").set_index("year")
    summary = pd.read_csv(ROOT / "strong_market_state_year_diagnostics.csv").set_index("year")
    facts = {"objective": "NARROW_BOTH_2024_AND_2025_0050_GAPS_WITHOUT_MATERIAL_GEOMETRIC_OR_DOWNSIDE_LOSS",
             "v3_2024_return": float(annual.loc[2024, "yearly_return"]),
             "v3_2025_return": float(annual.loc[2025, "yearly_return"]),
             "benchmark_2024": float(annual.loc[2024, "formal_0050_return"]),
             "benchmark_2025": float(annual.loc[2025, "formal_0050_return"]),
             "matched_prior_effects_pp_2024_2025": {"CAP0125": [1.0449, .9731], "COMPOSITE_SELECT110": [1.2918, .8601],
                                                    "GREEN_RET20_ALREADY_IN_V3": [.7295, .8887],
                                                    "MIDDLE130_ALREADY_IN_V3": [.3528, .4059]},
             "exact_overlap_classes": dict(zip(overlap.candidate_or_component, overlap.overlap_class)),
             "state_summaries_diagnostic_year_only": summary.loc[[2019, 2024, 2025]].round(4).to_dict(orient="index"),
             "live_year_identity_allowed": False, "year2019": "NON_TARGET_HOLDOUT",
             "fixed_state_rule": "lagged adjusted 0050 ret20>0 AND prior-session revenue-confirmed share>=0.40",
             "beta_reopen": False, "sizing_grid": False}
    choices = {"CAP_CEILING_TOO_TIGHT": "Prioritize isolated existing 1.25% conditional per-code cap relaxation.",
               "POSITION_SIZING_TOO_CONSERVATIVE": "Prioritize independently isolated existing 1.00% strong-state GREEN sizing action and cap semantics.",
               "SELECTOR_CONCENTRATION_TOO_WEAK": "Prioritize exact nonduplicative Select .75 replacement on V3.",
               "WINNER_LIFECYCLE_TOO_SHORT": "Prioritize existing fixed-ten-session lifecycle replacement on V3.",
               "QUALITY_WEIGHT_TOO_FLAT": "Prioritize a non-GREEN Ret20-tilt extension without double-counting V3 GREEN tilt.",
               "NEED_MORE_EVIDENCE": "Abstain if the inherited overlap or observable state cannot distinguish a lawful action."}
    live_rank("STRONG_MARKET_HYPOTHESIS", choices, facts,
              [ROOT / "v3_component_overlap_map.csv", ROOT / "strong_market_state_signature.csv"])
    print(json.dumps({"overlap_rows": len(overlap), "state_rows": len(state),
                      "strong_2024": int(summary.loc[2024, "strong_sessions"]),
                      "strong_2025": int(summary.loc[2025, "strong_sessions"])}))


def replay_one(name: str, rows: pd.DataFrame, yellow: pd.DataFrame, markets: dict[int, pd.DataFrame],
               original: pd.DataFrame, labels: pd.DataFrame, state: pd.DataFrame) -> pd.DataFrame:
    dest = ROOT / "replays" / name
    dest.mkdir(parents=True, exist_ok=True)
    design = {"task_id": TASK, "candidate_id": name,
              "scored_frame_sha256": inherited.frame_hash(rows),
              "g_frame_sha256": inherited.frame_hash(yellow),
              "state_signature_sha256": digest(ROOT / "strong_market_state_signature.csv"),
              "fixed_v3_scored_frame_sha256": json.loads((PRIOR_V3 / "replays" / V3 / "corrective_input_fingerprint.json").read_text())["scored_frame_sha256"],
              "source_hashes": inherited.immutable_source_hashes(),
              "engine_sha256": digest(Path("CODE/research/run_job4_target_weight_portfolio.py")),
              "gxm_wrapper_sha256": digest(Path(gxm.__file__)),
              "original_g_frame_sha256": inherited.frame_hash(original),
              "diagnostic_labels_frame_sha256": inherited.frame_hash(labels),
              "runner_sha256": digest(Path(__file__)),
              "yearly_reset": True, "transaction_cost_bps": 0,
              "ceiling_semantics": {
                  "V3_CAP0125_GLOBAL": "YELLOW_ORANGE_0p0125_ALL_SESSIONS",
                  "V3_CAP0125_STRONG_STATE": "YELLOW_ORANGE_0p0125_IF_STRONG_ELSE_0p01",
                  "V3_SIZING001_STRONG_STATE": "GREEN_STRONG_0p01_AND_YELLOW_ORANGE_0p01",
                  "V3_QUALITY_RET20_NON_GREEN": "V3_CEILING_YELLOW_ORANGE_0p01",
                  "V3_SELECT075_REPLACEMENT": "V3_CEILING_YELLOW_ORANGE_0p01"}[name]}
    pin = dest / "candidate_input_fingerprint.json"
    if pin.exists():
        if json.loads(pin.read_text()) != design and (dest / "yearly_metrics.csv").exists():
            raise ValueError("CANDIDATE_IDENTITY_DRIFT " + name)
        if (dest / "yearly_metrics.csv").exists() and all((dest / "nav" / f"{year}.csv").exists() for year in range(2017, 2026)):
            print("REUSE_EXACT " + name, flush=True)
            return pd.read_csv(dest / "yearly_metrics.csv")
    pin.write_text(json.dumps(design, indent=2) + "\n")
    strong = state.set_index("date").strong_state.to_dict()
    g_by_date = state.set_index("date").g_state_for_open.to_dict()

    def monitored(trades, market, caps, sessions, **kwargs):
        mapping = gxm._state_map(yellow, sessions)
        ceiling = {}
        for row in mapping.itertuples(index=False):
            date = row.date
            observed = g_by_date.get(date)
            if observed != row.g_state_for_open and not (pd.isna(observed) and row.g_state_for_open in {"NA", "nan"}):
                raise ValueError(f"STRONG_G_STATE_CHRONOLOGY_MISMATCH {date!s} observed={observed!r} replay={row.g_state_for_open!r}")
            risky = row.g_state_for_open in {"YELLOW", "ORANGE"}
            if name == "V3_CAP0125_GLOBAL":
                value = .0125 if risky else 1.0
            elif name == "V3_CAP0125_STRONG_STATE":
                value = (.0125 if bool(strong.get(date, False)) else .01) if risky else 1.0
            elif name == "V3_SIZING001_STRONG_STATE":
                value = .01 if risky or (row.g_state_for_open == "GREEN" and bool(strong.get(date, False))) else 1.0
            else:
                value = .01 if risky else 1.0
            ceiling[date] = value
        nav, events, exposure, stats = replay_year_target_weight(
            trades, market, caps, sessions, per_code_ceiling_by_date=ceiling, **kwargs)
        year = int(sessions[0].year)
        (dest / "nav").mkdir(exist_ok=True)
        nav.to_csv(dest / "nav" / f"{year}.csv", index=False)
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
    rank = json.loads((ROOT / "jev_strong_market_hypothesis_ranking.json").read_text())
    if rank["status"] != "LIVE_TYPED_RESPONSE" or rank["result"]["choice"] not in rank["choices"]:
        raise ValueError("LIVE_JEV_PRIORITY_NOT_AVAILABLE")
    base, fmb, original, current, labels, markets = inherited.load_inputs()
    yellow = pd.read_csv(YELLOW, parse_dates=["decision_date"])
    yellow["current_cap"] = yellow.current_cap.fillna(0.0)
    v3 = transformed(base, fmb, yellow, {"RET20_GREEN", "MIDDLE130"})
    pin = json.loads((PRIOR_V3 / "replays" / V3 / "corrective_input_fingerprint.json").read_text())
    if inherited.frame_hash(v3) != pin["scored_frame_sha256"] or inherited.frame_hash(yellow) != pin["g_frame_sha256"]:
        raise ValueError("INHERITED_V3_IDENTITY_DRIFT")
    state = pd.read_csv(ROOT / "strong_market_state_signature.csv", parse_dates=["date", "previous_alpha_session"])
    global_tilt = transformed(base, fmb, yellow, {"RET20_GLOBAL", "MIDDLE130"})
    if not global_tilt.index.equals(v3.index):
        raise ValueError("GLOBAL_TILT_COHORT_CHANGED")
    green = base.signal_date.map(yellow.set_index("decision_date").g_state).eq("GREEN")
    if not np.allclose(global_tilt.loc[green.loc[v3.index], "m_score"], v3.loc[green.loc[v3.index], "m_score"]):
        raise ValueError("GREEN_RET20_DOUBLE_TILT")
    select075 = v3.loc[pd.to_numeric(base.ret20_percentile).loc[v3.index].ge(.75)].copy()
    designs = [
        ("V3_CAP0125_GLOBAL", v3),
        ("V3_CAP0125_STRONG_STATE", v3),
        ("V3_SIZING001_STRONG_STATE", v3),
        ("V3_QUALITY_RET20_NON_GREEN", global_tilt),
        ("V3_SELECT075_REPLACEMENT", select075),
    ]
    (ROOT / "bounded_candidate_design.json").write_text(json.dumps({
        "task_id": TASK, "baseline": V3, "baseline_scored_frame_sha256": pin["scored_frame_sha256"],
        "candidate_order": [name for name, _ in designs],
        "jev_priority": rank["result"]["ranked_choices"],
        "fixed_strong_rule": "lagged split-adjusted 0050 ret20>0 AND prior-session revenue-confirmed share>=0.40",
        "selector_replacement": ".75 only, no extra YELLOW/ORANGE ceiling",
        "quality_extension": "RET20 1.5 tilt only added in non-GREEN; GREEN is inherited exactly",
        "no_new_threshold_or_sizing_grid": True}, indent=2) + "\n")
    for name, rows in designs:
        replay_one(name, rows, yellow, markets, original, labels, state)


def analyze() -> None:
    source = PRIOR_V3 / "replays" / V3
    candidates = [("V3_GLOBAL", source)] + [(name, ROOT / "replays" / name) for name in
                  ("V3_CAP0125_GLOBAL", "V3_CAP0125_STRONG_STATE", "V3_SIZING001_STRONG_STATE",
                   "V3_QUALITY_RET20_NON_GREEN", "V3_SELECT075_REPLACEMENT")]
    annual = {name: pd.read_csv(path / "yearly_metrics.csv").set_index("year") for name, path in candidates}
    base = annual["V3_GLOBAL"]
    base_sample = base.loc[2018:2025]
    base_geo = float(np.expm1(np.log1p(base_sample.yearly_return).mean()))
    strongest = int(base_sample.yearly_return.idxmax())
    records, matrix, contributions = [], [], []
    state = pd.read_csv(ROOT / "strong_market_state_signature.csv", parse_dates=["date"])
    state = state.set_index("date")
    baseline_nav = {}
    for year in range(2017, 2026):
        baseline_nav[year] = pd.read_csv(source / "nav" / f"{year}.csv", parse_dates=["date"]).set_index("date")
    for name, path in candidates:
        sample = annual[name].loc[2018:2025]
        ret = sample.yearly_return.astype(float)
        geo = float(np.expm1(np.log1p(ret).mean()))
        loo = {str(year): float(np.expm1(np.log1p(ret.drop(year)).mean())) for year in ret.index}
        matched_loo = {str(year): 100 * (value - float(np.expm1(np.log1p(base_sample.yearly_return.drop(year)).mean())))
                       for year, value in ((int(k), v) for k, v in loo.items())}
        both = all(float(ret.loc[year] - base_sample.loc[year, "yearly_return"]) > 0 for year in (2024, 2025))
        cap = bool(sample.all_open_cap_invariants_pass.astype(str).eq("True").all())
        red_zero = True
        for check_year in range(2018, 2026):
            check_nav = pd.read_csv(path / "nav" / f"{check_year}.csv", parse_dates=["date"]).set_index("date")
            red_dates = state.index[(state.year.eq(check_year)) & state.g_state_for_open.eq("RED")]
            red = check_nav.reindex(red_dates)
            if len(red) and (red.g_cap_for_open.gt(1e-10).any() or
                             (red.gross_close - red.locked_exposure_open).gt(1e-6).any()):
                red_zero = False
        geo_not_worse = geo >= base_geo - 1e-10
        downside_not_worse = (float(sample.mdd.min()) >= float(base_sample.mdd.min()) - 1e-10 and
                              float(sample.loc[2022, "mdd"]) >= float(base_sample.loc[2022, "mdd"]) - 1e-10)
        downside_no_new_regime = (int(sample.mdd.idxmin()) == int(base_sample.mdd.idxmin()) and
                                  set(sample.index[sample.yearly_return.lt(0)]) ==
                                  set(base_sample.index[base_sample.yearly_return.lt(0)]))
        non_single = min(matched_loo.values()) >= -1e-10
        survivor = bool(name != "V3_GLOBAL" and both and cap and red_zero and geo_not_worse and
                        downside_no_new_regime and non_single)
        records.append({"candidate_id": name, "geometric_2018_2025": geo,
                        "arithmetic_2018_2025": float(ret.mean()), "delta_geo_vs_v3_pp": 100 * (geo - base_geo),
                        "return_2024": float(ret.loc[2024]), "excess_0050_2024": float(sample.loc[2024, "formal_0050_excess"]),
                        "delta_2024_vs_v3_pp": 100 * float(ret.loc[2024] - base_sample.loc[2024, "yearly_return"]),
                        "return_2025": float(ret.loc[2025]), "excess_0050_2025": float(sample.loc[2025, "formal_0050_excess"]),
                        "delta_2025_vs_v3_pp": 100 * float(ret.loc[2025] - base_sample.loc[2025, "yearly_return"]),
                        "return_2019_holdout": float(ret.loc[2019]),
                        "delta_2019_holdout_vs_v3_pp": 100 * float(ret.loc[2019] - base_sample.loc[2019, "yearly_return"]),
                        "return_2022": float(ret.loc[2022]), "mdd_2022": float(sample.loc[2022, "mdd"]),
                        "worst_annual_mdd": float(sample.mdd.min()), "v3_strongest_year": strongest,
                        "geo_ex_v3_strongest": float(np.expm1(np.log1p(ret.drop(strongest)).mean())),
                        "matched_geo_ex_v3_strongest_pp": matched_loo[str(strongest)],
                        "loyo_geo_min": min(loo.values()), "loyo_geo_max": max(loo.values()),
                        "loyo_matched_delta_min_pp": min(matched_loo.values()),
                        "loyo_json": json.dumps(loo, sort_keys=True),
                        "loyo_matched_delta_json": json.dumps(matched_loo, sort_keys=True),
                        "mean_utilization": float(sample.mean_gross_utilization.mean()),
                        "mean_idle_cash": float(sample.mean_idle_cash.mean()),
                        "leader_capital_day_share": float(sample.top_decile_capital_day_share.mean()),
                        "effective_holdings": float(sample.mean_effective_holdings.mean()),
                        "mean_turnover_notional": float(sample.turnover_notional.mean()),
                        "cap_invariants_pass": cap, "red_zero": red_zero,
                        "both_target_years_improve": both, "geo_not_worse": geo_not_worse,
                        "downside_not_worse_strict": downside_not_worse,
                        "downside_no_new_regime": downside_no_new_regime,
                        "loyo_non_single_strict": non_single, "strict_survivor": survivor})
        for year in (2019, 2024, 2025):
            row = annual[name].loc[year]
            matrix.append({"candidate_id": name, "year": year,
                           "role": "NON_TARGET_HOLDOUT" if year == 2019 else "TARGET_DIAGNOSTIC",
                           "return": float(row.yearly_return), "benchmark_0050_return": float(row.formal_0050_return),
                           "excess_0050": float(row.formal_0050_excess),
                           "matched_delta_vs_v3_pp": 100 * float(row.yearly_return - base.loc[year, "yearly_return"]),
                           "mdd": float(row.mdd)})
        for year in range(2018, 2026):
            nav = pd.read_csv(path / "nav" / f"{year}.csv", parse_dates=["date"]).set_index("date")
            baseline = baseline_nav[year]
            if not nav.index.equals(baseline.index):
                raise ValueError("NAV_DATE_MISMATCH " + name + " " + str(year))
            factor = nav.nav_close / nav.nav_close.shift(1).fillna(float(annual[name].loc[year, "starting_capital"]))
            base_factor = baseline.nav_close / baseline.nav_close.shift(1).fillna(float(base.loc[year, "starting_capital"]))
            if not (factor.gt(0).all() and base_factor.gt(0).all()):
                raise ValueError("NONPOSITIVE_DAILY_NAV_FACTOR")
            if not np.isclose(float(np.log(factor).sum()),
                              float(np.log1p(annual[name].loc[year, "yearly_return"])), atol=1e-10):
                raise ValueError("DAILY_ANNUAL_LOG_RECONCILIATION_FAILED " + name + " " + str(year))
            daily = pd.DataFrame({"daily_log_return": np.log(factor),
                                  "matched_log_delta": np.log(factor) - np.log(base_factor)})
            daily = daily.join(state[["strong_state", "g_state_for_open"]], how="left", validate="one_to_one")
            if daily.strong_state.isna().any():
                raise ValueError("STATE_NAV_DATE_MISMATCH")
            for (strong, g), group in daily.groupby(["strong_state", "g_state_for_open"], dropna=False):
                contributions.append({"candidate_id": name, "year": year, "strong_state": bool(strong),
                                      "g_state_for_open": str(g), "sessions": len(group),
                                      "sum_daily_log_return": float(group.daily_log_return.sum()),
                                      "matched_log_delta_vs_v3": float(group.matched_log_delta.sum())})
    comparison = pd.DataFrame(records)
    comparison.to_csv(ROOT / "strong_market_candidate_comparison.csv", index=False)
    pd.DataFrame(matrix).to_csv(ROOT / "strong_market_2024_2025_resolution_matrix.csv", index=False)
    pd.DataFrame(contributions).to_csv(ROOT / "state_contribution_attribution.csv", index=False)
    survivors = comparison.loc[comparison.strict_survivor, "candidate_id"].tolist()
    choices = {"KEEP_V3": "Retain fixed V3 baseline when lawful variants do not pass deterministic guards."}
    choices.update({"ADOPT_STRONG_MARKET_VARIANT_" + name: "Adopt the exact same-engine survivor " + name
                    for name in survivors})
    choices["NEED_MORE_EVIDENCE"] = "Abstain if robust causal attribution or source maturity is insufficient."
    facts = {"objective": "NARROW_2024_2025_UNDERCAPTURE_WHILE_MAXIMIZING_LONG_HORIZON_GEOMETRIC_RETURN",
             "survivor_ids": survivors, "deterministic_guards_cannot_be_overridden": True,
             "comparison": comparison.round(8).replace({np.nan: None}).to_dict(orient="records"),
             "target_matrix": pd.DataFrame(matrix).round(8).to_dict(orient="records"),
             "year2019": "NON_TARGET_HOLDOUT", "live_year_identity_allowed": False,
             "research_only": True, "beta_reopen": False}
    live_rank("STRONG_MARKET_FINAL", choices, facts,
              [ROOT / "strong_market_candidate_comparison.csv", ROOT / "strong_market_2024_2025_resolution_matrix.csv",
               ROOT / "state_contribution_attribution.csv"])
    print(comparison[["candidate_id", "geometric_2018_2025", "delta_2024_vs_v3_pp",
                      "delta_2025_vs_v3_pp", "strict_survivor"]].to_string(index=False))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["prepare", "replay", "analyze"])
    args = parser.parse_args()
    {"prepare": prepare, "replay": replay, "analyze": analyze}[args.stage]()
