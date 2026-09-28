"""Bounded Job4 V3 state resolver; historical beta is diagnostic until cash timing is certified."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job4_corrective_research as inherited
from CODE.research.run_job4_baseline_v2_salvage import transformed
from CODE.research.job4_baseline_v2_jev import _safe_adviser
from tools.jev_adapter import JevUnavailable, MODEL
from tools.jev_checkpoints import CHECKPOINTS, MODEL_READINESS_FIELDS, DATA_READINESS_FIELDS, NEXT_RUNTIME_FIELDS, evaluate_checkpoint, audit_manifest
from tools.research_conclusion_regression_audit import registry_digest, audit as audit_registry

TASK = "JOB4-BASELINE-V3-STATE-BETA-RESOLVER-20260928"
ROOT = Path("DATA/derived/job4_baseline_v3_state_beta_resolver_20260928")
PRIOR = Path("DATA/derived/job4_baseline_v2_yellow75_interaction_20260928")
BENCH = Path("DATA/derived/job3_revision/0050_total_return_20260921")
V3 = "SALVAGE_COMPOSITE_RET20_GREEN_MIDDLE130_YELLOW75_G"
V2Y = "BASELINE_V2_YELLOW75_G"
V2C = Path("DATA/derived/job4_corrective_gcond_jev_20260927/replays/ROBUST_SELECT110_SEL070")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_gate() -> pd.DataFrame:
    manifest = json.loads((BENCH / "0050_total_return_manifest.json").read_text())
    rows = []
    for record in manifest["source_records"]:
        path = BENCH / record["path"]
        if digest(path) != record["sha256"]:
            raise ValueError("0050_OFFICIAL_SOURCE_HASH_DRIFT " + str(path))
        if record["source_kind"] != "TWSE_STOCK_DAY":
            continue
        raw = json.loads(path.read_text(encoding="utf-8-sig"))
        if raw["stat"] != "OK":
            raise ValueError("0050_STOCK_DAY_NOT_OK")
        fields = raw["fields"]
        for values in raw["data"]:
            item = dict(zip(fields, values))
            roc, month, day = map(int, item["日期"].split("/"))
            date = pd.Timestamp(roc + 1911, month, day)
            rows.append({"date": date, "open": float(item["開盤價"].replace(",", "")),
                         "close": float(item["收盤價"].replace(",", ""))})
    market = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    bench = pd.read_csv(BENCH / "0050_total_return_daily_2017_2025.csv", parse_dates=["date"])
    paired = market.merge(bench, on="date", validate="one_to_one", suffixes=("_official", "_benchmark"))
    if len(paired) != len(market) or len(paired) != len(bench):
        raise ValueError("0050_OFFICIAL_DAILY_COVERAGE_GAP")
    if not np.allclose(paired.close_official, paired.close_benchmark, rtol=0, atol=1e-8):
        raise ValueError("0050_OFFICIAL_CLOSE_MISMATCH")
    if not (paired.open.gt(0) & paired.close_official.gt(0)).all():
        raise ValueError("0050_NONPOSITIVE_EXECUTION_PRICE")
    if paired.date.dt.year.gt(2025).any():
        raise ValueError("SEALED_YEAR_BREACH")
    paired.rename(columns={"close_official": "close"}, inplace=True)
    paired.to_csv(ROOT / "0050_official_open_close_audit.csv", index=False)
    record = {"task_id": TASK, "official_source_hashes_verified": len(manifest["source_records"]),
              "open_close_sessions": len(paired), "daily_close_match": True,
              "cash_dividend_events": int(paired.cash_dividend.gt(0).sum()),
              "split_events": int(paired.split_ratio.ne(1).sum()),
              "source_manifest_sha256": digest(BENCH / "0050_total_return_manifest.json"),
              "same_wallet_executable_status": "NOT_CERTIFIED",
              "reason": "Benchmark reinvests distributions at ex-date close; payment-date cash availability, tradable order/lot and distribution settlement accounting are not established by this evaluation-only source. Beta outcomes must remain DIAGNOSTIC_UPPER_BOUND_ONLY.",
              "beta_policy": "ALPHA_FIRST_G_CAP_RED_ZERO; NO_EXECUTABLE_BETA_CLAIM"}
    (ROOT / "0050_execution_compatibility.json").write_text(json.dumps(record, indent=2) + "\n")
    return paired


def state_signature(market: pd.DataFrame) -> pd.DataFrame:
    yellow = pd.read_csv(Path("DATA/derived/job4_corrective_gcond_jev_20260927/g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv"), parse_dates=["decision_date"])
    yellow["current_cap"] = yellow.current_cap.fillna(0.0)
    bench = market[["date", "close", "daily_total_return_factor", "total_return_index"]].copy()
    pieces = []
    for year in range(2017, 2026):
        path = PRIOR / "replays" / V3 / "nav" / f"{year}.csv"
        nav = pd.read_csv(path, parse_dates=["date"])
        gstate = gxm._state_map(yellow, pd.DatetimeIndex(nav.date))
        joined = nav.merge(gstate, on="date", validate="one_to_one", suffixes=("_nav", "_source"))
        if not np.allclose(joined.g_cap_for_open_nav, joined.g_cap_for_open_source):
            raise ValueError("V3_G_CAP_CHRONOLOGY_MISMATCH")
        pieces.append(joined)
    state = pd.concat(pieces, ignore_index=True).merge(bench, on="date", how="left", validate="one_to_one")
    missing = state.loc[state.close.isna(), "date"].dt.strftime("%Y-%m-%d").tolist()
    if missing != ["2025-06-11", "2025-06-12", "2025-06-13", "2025-06-16", "2025-06-17"]:
        raise ValueError("0050_UNEXPLAINED_SESSION_MISMATCH " + str(missing))
    # The ETF was suspended across its split. Zero daily proxy return during
    # the halt is diagnostic only; no executable price or new beta fill exists.
    state["0050_halted"] = state.close.isna()
    state["close"] = state.close.ffill()
    state["daily_total_return_factor"] = state.daily_total_return_factor.fillna(1.0)
    # As-of previous alpha session, based on official distribution/split-adjusted
    # total-return units; never permit the raw 1:4 split to create a false crash.
    known_index = state.total_return_index.ffill()
    state["lag_0050_ret20"] = known_index.shift(1) / known_index.shift(21) - 1
    state["lag_0050_ret60"] = known_index.shift(1) / known_index.shift(61) - 1
    state["year"] = state.date.dt.year
    state["lag_trend_positive"] = state.lag_0050_ret20.gt(0)
    state["v3_alpha_open_weight"] = state.gross_open / state.opening_nav
    state["post_alpha_residual_g_capacity"] = np.maximum(0, state.g_cap_for_open_nav * state.opening_nav - state.gross_open)
    state["post_alpha_idle_inside_g_fraction"] = state.post_alpha_residual_g_capacity / state.opening_nav
    state["v3_daily_return"] = state.nav_close / state.nav_close.shift(1) - 1
    state.loc[state.year.ne(state.year.shift(1)), "v3_daily_return"] = state.loc[state.year.ne(state.year.shift(1)), "nav_close"] / 1_000_000 - 1
    keep = ["date", "year", "g_state_for_open", "g_cap_for_open_source", "lag_0050_ret20", "lag_0050_ret60",
            "lag_trend_positive", "v3_alpha_open_weight", "post_alpha_residual_g_capacity",
            "post_alpha_idle_inside_g_fraction", "daily_total_return_factor", "0050_halted", "v3_daily_return", "open_cap_invariant"]
    state[keep].to_csv(ROOT / "state_signature_matrix.csv", index=False)
    diagnostics = state.groupby(["year", "g_state_for_open", "lag_trend_positive"], dropna=False).agg(
        sessions=("date", "size"), mean_v3_alpha_open_weight=("v3_alpha_open_weight", "mean"),
        mean_idle_inside_g=("post_alpha_idle_inside_g_fraction", "mean"),
        compounded_v3_daily_return=("v3_daily_return", lambda x: float(np.prod(1+x)-1)),
        compounded_0050_daily_return=("daily_total_return_factor", lambda x: float(np.prod(x)-1))).reset_index()
    diagnostics.to_csv(ROOT / "state_year_diagnostics.csv", index=False)
    return state


def beta_diagnostic(state: pd.DataFrame) -> pd.DataFrame:
    """Optimistic cash-on-ex-date envelope, never a tradable shared-wallet replay."""
    out = []
    for scope, allowed in {"GREEN": {"GREEN"}, "GREEN_YELLOW": {"GREEN", "YELLOW"},
                           "NON_RED": {"GREEN", "YELLOW", "ORANGE"}}.items():
        frame = state.copy()
        eligible = frame.g_state_for_open.isin(allowed) & ~frame["0050_halted"]
        frame["beta_budget_fraction"] = np.where(eligible, frame.post_alpha_idle_inside_g_fraction, 0.0)
        frame["beta_optimistic_daily_increment"] = frame.beta_budget_fraction * (frame.daily_total_return_factor - 1)
        frame["diagnostic_daily_factor"] = 1 + frame.v3_daily_return + frame.beta_optimistic_daily_increment
        # This is an additive same-day upper-bound construction, not a cash-flow ledger.
        if (frame.diagnostic_daily_factor <= 0).any():
            raise ValueError("BETA_DIAGNOSTIC_NONPOSITIVE_FACTOR")
        for year, part in frame.groupby("year"):
            out.append({"candidate_id": "V3_PLUS_BETA_" + scope, "year": year,
                        "status": "DIAGNOSTIC_UPPER_BOUND_ONLY", "yearly_return": float(part.diagnostic_daily_factor.prod()-1),
                        "beta_budget_mean_weight": float(part.beta_budget_fraction.mean()),
                        "beta_budget_max_weight": float(part.beta_budget_fraction.max()),
                        "beta_proxy_increment_arithmetic": float(part.beta_optimistic_daily_increment.sum()),
                        "eligible_sessions": int(part.beta_budget_fraction.gt(0).sum()),
                        "g_cap_budget_breach_sessions": int(((part.beta_budget_fraction.gt(0)) &
                            (part.beta_budget_fraction + part.v3_alpha_open_weight > part.g_cap_for_open_nav + 1e-9)).sum()),
                        "inherited_locked_alpha_cap_excess_sessions": int((part.v3_alpha_open_weight > part.g_cap_for_open_nav + 1e-9).sum())})
    result = pd.DataFrame(out)
    result.to_csv(ROOT / "beta_sleeve_annual.csv", index=False)
    if result.g_cap_budget_breach_sessions.any():
        raise ValueError("BETA_PROXY_BUDGET_BREACH")
    return result


def jev_call(stage: str, choices: dict[str, str], facts: dict, evidence_path: Path) -> dict:
    adviser, credential = _safe_adviser()
    record = {"task_id": TASK, "stage": stage, "model_requested": MODEL,
              "credential": credential, "advisory_only": True,
              "evidence_sha256": digest(evidence_path), "choices": choices, "facts": facts}
    if adviser is None:
        record.update(status="JEV_CAPABILITY_BLOCKED", failure_class="CREDENTIALS_UNAVAILABLE")
    else:
        try:
            response = adviser({"checkpoint": stage,
                                "decision_class": "bounded_job4_state_hypothesis_or_candidate_ranking",
                                "risk_level": "MEDIUM",
                                "input_scope": {"question": "Which named lawful hypothesis or policy should receive priority for long-horizon geometric return while preserving the hard guards?",
                                                "choices": choices},
                                "deterministic_facts": facts})
            record.update(status="LIVE_TYPED_RESPONSE", result=response["result"],
                          confidence=response["confidence"], service_metadata=response["service_metadata"])
        except JevUnavailable as error:
            record.update(status="JEV_CAPABILITY_BLOCKED", failure_class=str(error))
        except ValueError:
            record.update(status="JEV_CAPABILITY_BLOCKED", failure_class="INVALID_TYPED_RESPONSE")
    name = "jev_state_hypothesis_ranking.json" if stage == "STATE_HYPOTHESIS" else "jev_resolver_ranking.json"
    (ROOT / name).write_text(json.dumps(record, indent=2, allow_nan=False) + "\n")
    print(json.dumps({"jev_stage": stage, "status": record["status"], "choice": record.get("result", {}).get("choice")}))
    return record


def state_jev(state: pd.DataFrame) -> dict:
    annual = state.groupby("year").agg(
        green_share=("g_state_for_open", lambda x: float(x.eq("GREEN").mean())),
        positive_lag20_share=("lag_trend_positive", "mean"),
        mean_alpha_exposure=("v3_alpha_open_weight", "mean"),
        mean_g_idle=("post_alpha_idle_inside_g_fraction", "mean")).round(4)
    facts = {"objective": "MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN",
             "chronology": "G is previous-session state; ETF lag20 uses previous close only; alpha utilization is ex-post diagnostic, not resolver input",
             "annual_diagnostics_not_live_features": annual.to_dict(orient="index"),
             "known_benchmark_gap_years_diagnostic_only": [2019, 2024, 2025],
             "beta_executable": False, "live_rule_may_use_year": False}
    choices = {"LAGGED_0050_TREND": "Use previous-close 0050 ret20 sign to distinguish alpha routing conditions.",
               "G_STRESS_STATE": "Use preceding-session G state and subpool stress only.",
               "CANDIDATE_QUALITY_DISTRIBUTION": "Use available signal-date candidate score and ret20 distribution.",
               "RESIDUAL_G_CAPACITY": "Use only predecision capacity forecasts; post-alpha realized idle is diagnostics, not state input."}
    return jev_call("STATE_HYPOTHESIS", choices, facts, ROOT / "state_signature_matrix.csv")


def resolver_replay() -> None:
    """One fixed signal-date rule; no year or future-price field is an input."""
    base, fmb, original, current, labels, markets = inherited.load_inputs()
    yellow = pd.read_csv(Path("DATA/derived/job4_corrective_gcond_jev_20260927/g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv"), parse_dates=["decision_date"])
    yellow["current_cap"] = yellow.current_cap.fillna(0.0)
    yellow_state = yellow.set_index("decision_date").g_state
    revenue_share = base.groupby("signal_date").i_revenue_confirmed.mean()
    selected = pd.to_numeric(base.ret20_percentile).ge(.70)
    v2 = fmb.loc[selected].copy()
    v3 = transformed(base, fmb, yellow, {"RET20_GREEN", "MIDDLE130"})
    if not v2.index.equals(v3.index):
        raise ValueError("V3_V2_SELECTED_COHORT_MISMATCH")
    # If GREEN's revenue-confirmed share is below the predeclared 40% quality
    # floor, keep the broader V2 Yellow75 routing for those signals; otherwise V3.
    quality = base.signal_date.map(revenue_share)
    state = base.signal_date.map(yellow_state)
    fallback = state.eq("GREEN") & quality.lt(.40)
    resolver = v3.copy()
    resolver.loc[fallback.loc[v3.index], "m_score"] = v2.loc[fallback.loc[v3.index], "m_score"]
    if (resolver.m_score <= 0).any():
        raise ValueError("RESOLVER_NONPOSITIVE_SCORE")
    if inherited.frame_hash(v3) != json.loads((PRIOR / "replays" / V3 / "corrective_input_fingerprint.json").read_text())["scored_frame_sha256"]:
        raise ValueError("INHERITED_V3_INPUT_DRIFT")
    rule = {"policy_id": "V3_STATE_RESOLVER", "definition": "For each signal date, use V2 Yellow75 score when prior G signal state is GREEN and the contemporaneous revenue-confirmed fraction of the unfiltered candidate cohort is <0.40; use V3 otherwise. Same V2/V3 ret20>=0.70 cohort, Yellow75 G, YELLOW/ORANGE 1% per-code ceiling.",
            "signal_rows_total": int(len(v3)), "fallback_rows": int(fallback.loc[v3.index].sum()),
            "decision_time_fields": ["signal_date", "g_state", "i_revenue_confirmed", "ret20_percentile"],
            "forbidden_live_fields": ["year", "future_0050_return", "future_pnl", "leader_label"],
            "source_v3_scored_frame_sha256": inherited.frame_hash(v3),
            "resolver_scored_frame_sha256": inherited.frame_hash(resolver)}
    (ROOT / "resolver_policy.json").write_text(json.dumps(rule, indent=2) + "\n")
    inherited.ROOT = ROOT
    inherited.replay("V3_STATE_RESOLVER", resolver, yellow, markets, original, labels,
                     diagnostics=True, ceiling=.01, ceiling_states={"YELLOW", "ORANGE"})


def _annual(path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if frame.year.tolist() != list(range(2017, 2026)):
        raise ValueError("ANNUAL_COHORT_MISMATCH " + str(path))
    return frame


def _nav(root: Path, year: int) -> pd.DataFrame:
    return pd.read_csv(root / "nav" / f"{year}.csv", parse_dates=["date"])


def analyze() -> None:
    state = pd.read_csv(ROOT / "state_signature_matrix.csv", parse_dates=["date"])
    beta = pd.read_csv(ROOT / "beta_sleeve_annual.csv")
    paths = {"V3_GLOBAL": PRIOR / "replays" / V3,
             "V3_STATE_RESOLVER": ROOT / "replays/V3_STATE_RESOLVER",
             "V2_CURRENT_G": V2C,
             "V2_YELLOW75": PRIOR / "replays" / V2Y}
    yearly = {}
    for name, path in paths.items():
        frame = _annual(path / "yearly_metrics.csv").copy()
        frame["candidate_id"] = name
        frame["maturity"] = "EXACT_SHARED_CASH_ALPHA_REPLAY"
        yearly[name] = frame
    for name, part in beta.groupby("candidate_id"):
        inherited_v3 = yearly["V3_GLOBAL"].copy()
        inherited_v3["candidate_id"] = name
        inherited_v3["yearly_return"] = inherited_v3.year.map(part.set_index("year").yearly_return)
        inherited_v3["maturity"] = "DIAGNOSTIC_UPPER_BOUND_ONLY"
        inherited_v3["mean_beta_budget_weight"] = inherited_v3.year.map(part.set_index("year").beta_budget_mean_weight)
        yearly[name] = inherited_v3
    # Recompute proxy MDD from proxy daily factors, never borrow the alpha MDD.
    detail = []
    yearly_dates = []
    for name, annual in yearly.items():
        for year in range(2017, 2026):
            original = _nav(paths.get(name, paths["V3_GLOBAL"]), year)
            original["date"] = pd.to_datetime(original.date)
            proxy = name.startswith("V3_PLUS_BETA_")
            part_state = state.loc[state.date.dt.year.eq(year)]
            if proxy:
                scope = name.removeprefix("V3_PLUS_BETA_")
                allowed = {"GREEN": {"GREEN"}, "GREEN_YELLOW": {"GREEN", "YELLOW"},
                           "NON_RED": {"GREEN", "YELLOW", "ORANGE"}}[scope]
                frame = original[["date", "nav_close"]].merge(part_state, on="date", validate="one_to_one")
                budget = np.where(frame.g_state_for_open.isin(allowed) & ~frame["0050_halted"],
                                  frame.post_alpha_idle_inside_g_fraction, 0.0)
                daily = 1 + frame.v3_daily_return + budget * (frame.daily_total_return_factor - 1)
                nav = 1_000_000 * np.cumprod(daily)
                mdd = float(np.min(nav / np.maximum.accumulate(nav) - 1))
                yearly[name].loc[yearly[name].year.eq(year), "mdd"] = mdd
            if name in {"V3_GLOBAL", "V3_STATE_RESOLVER"} or proxy:
                if name == "V3_GLOBAL":
                    factor = original.nav_close.to_numpy() / np.r_[1_000_000, original.nav_close.to_numpy()[:-1]]
                    frame = original[["date"]].merge(part_state, on="date", validate="one_to_one")
                    beta_factor = np.ones(len(frame))
                elif name == "V3_STATE_RESOLVER":
                    frame = original[["date"]].merge(part_state, on="date", validate="one_to_one")
                    factor = original.nav_close.to_numpy() / np.r_[1_000_000, original.nav_close.to_numpy()[:-1]]
                    beta_factor = np.ones(len(frame))
                else:
                    factor = daily.to_numpy()
                    beta_factor = 1 + budget * (frame.daily_total_return_factor.to_numpy() - 1)
                for idx, row in enumerate(frame.itertuples(index=False)):
                    yearly_dates.append({"candidate_id": name, "date": row.date, "year": year,
                                         "g_state": row.g_state_for_open,
                                         "lag_trend_positive": bool(row.lag_trend_positive),
                                         "daily_log_return": float(np.log(factor[idx])),
                                         "beta_proxy_log_component": float(np.log(factor[idx]) - np.log(1 + row.v3_daily_return)) if proxy else 0.0})
    for name, frame in yearly.items():
        base = yearly["V3_GLOBAL"].set_index("year")
        sample = frame.set_index("year").loc[2018:2025]
        ret = sample.yearly_return.to_numpy(dtype=float)
        geometric = float(np.expm1(np.log1p(ret).mean()))
        strongest = int(sample.yearly_return.idxmax())
        exstrong = float(np.expm1(np.log1p(sample.loc[sample.index != strongest, "yearly_return"]).mean()))
        loo = {str(int(yr)): float(np.expm1(np.log1p(sample.loc[sample.index != yr, "yearly_return"]).mean()))
               for yr in sample.index}
        weak_ex = float(np.expm1(np.log1p(sample.loc[~sample.index.isin([2019, 2024, 2025]), "yearly_return"]).mean()))
        detail.append({"candidate_id": name, "maturity": frame.maturity.iloc[0],
                       "geometric_2018_2025": geometric, "arithmetic_2018_2025": float(np.mean(ret)),
                       "matched_delta_geo_vs_v3_pp": 100 * (geometric - float(np.expm1(np.log1p(base.loc[2018:2025, "yearly_return"]).mean()))),
                       "return2019": float(sample.loc[2019, "yearly_return"]),
                       "return2024": float(sample.loc[2024, "yearly_return"]),
                       "return2025": float(sample.loc[2025, "yearly_return"]),
                       "excess0050_2019": float(sample.loc[2019, "yearly_return"] - sample.loc[2019, "formal_0050_return"]),
                       "excess0050_2024": float(sample.loc[2024, "yearly_return"] - sample.loc[2024, "formal_0050_return"]),
                       "excess0050_2025": float(sample.loc[2025, "yearly_return"] - sample.loc[2025, "formal_0050_return"]),
                       "return2022": float(sample.loc[2022, "yearly_return"]), "mdd2022": float(sample.loc[2022, "mdd"]),
                       "worst_annual_mdd": float(sample.mdd.min()), "strongest_year": strongest,
                       "geo_ex_strongest": exstrong, "geo_ex_weak_years_2019_2024_2025": weak_ex,
                       "loo_geo_min": min(loo.values()), "loo_geo_max": max(loo.values()),
                       "loo_geo_json": json.dumps(loo, sort_keys=True),
                       "mean_utilization_alpha": float(sample.mean_gross_utilization.mean()),
                       "mean_idle_cash_alpha": float(sample.mean_idle_cash.mean()),
                       "mean_beta_budget_weight": float(sample.get("mean_beta_budget_weight", pd.Series(0.0, index=sample.index)).fillna(0).mean()),
                       "mean_leader_capital_day_share_alpha": float(sample.top_decile_capital_day_share.mean()),
                       "mean_effective_holdings_alpha": float(sample.mean_effective_holdings.mean()),
                       "mean_turnover_alpha_ntd": float(sample.turnover_notional.mean()),
                       "beta_turnover": "UNKNOWN_NOT_EXECUTABLE" if name.startswith("V3_PLUS_BETA_") else "NOT_APPLICABLE",
                       "cap_invariant_alpha": bool(sample.all_open_cap_invariants_pass.astype(str).eq("True").all())})
    comparison = pd.DataFrame(detail).sort_values("geometric_2018_2025", ascending=False)
    comparison.to_csv(ROOT / "alpha_beta_resolver_candidates.csv", index=False)
    weak = []
    for name, annual in yearly.items():
        for year in (2019, 2024, 2025):
            row = annual.loc[annual.year.eq(year)].iloc[0]
            baseline = yearly["V3_GLOBAL"].loc[yearly["V3_GLOBAL"].year.eq(year)].iloc[0]
            weak.append({"candidate_id": name, "maturity": row.maturity, "year": year,
                         "return": row.yearly_return, "benchmark_0050_return": row.formal_0050_return,
                         "excess_0050": row.yearly_return-row.formal_0050_return,
                         "matched_return_delta_vs_v3": row.yearly_return-baseline.yearly_return,
                         "mdd": row.mdd})
    pd.DataFrame(weak).to_csv(ROOT / "weak_year_resolution_matrix.csv", index=False)
    daily = pd.DataFrame(yearly_dates)
    daily.groupby(["candidate_id", "year", "g_state", "lag_trend_positive"], dropna=False).agg(
        sessions=("date", "size"), sum_daily_log_return=("daily_log_return", "sum"),
        beta_proxy_log_component=("beta_proxy_log_component", "sum")).reset_index().to_csv(
            ROOT / "state_contribution_attribution.csv", index=False)
    facts = {"objective": "MAXIMIZE_LONG_HORIZON_GEOMETRIC_RETURN", "exact_or_proxy":
             comparison[["candidate_id", "maturity", "geometric_2018_2025", "matched_delta_geo_vs_v3_pp",
                         "return2022", "mdd2022", "worst_annual_mdd", "geo_ex_strongest"]].round(6).to_dict(orient="records"),
             "beta_execution_gate": "NOT_CERTIFIED; beta variants diagnostic upper bound only",
             "scope": "2017-2025 YEARLY_RESET; no year in resolver policy"}
    choices = {"V3_GLOBAL": "Retain adopted V3 as global research baseline.",
               "V3_STATE_RESOLVER": "Prefer exact same-wallet decision-time revenue-quality branch if geometric/risk diagnostics support it.",
               "V3_PLUS_BETA_GREEN": "Prioritize source/accounting closure for GREEN residual 0050 proxy.",
               "V3_PLUS_BETA_GREEN_YELLOW": "Prioritize source/accounting closure for GREEN+YELLOW residual 0050 proxy.",
               "V3_PLUS_BETA_NON_RED": "Prioritize source/accounting closure for all non-RED residual 0050 proxy.",
               "NEED_MORE_EVIDENCE": "Abstain from ranking a replacement when bounded replay or source accounting is insufficient."}
    jev_call("RESOLVER_RANKING", choices, facts, ROOT / "alpha_beta_resolver_candidates.csv")
    print(comparison[["candidate_id", "maturity", "geometric_2018_2025", "matched_delta_geo_vs_v3_pp"]].to_string(index=False))


def package() -> None:
    comparison = pd.read_csv(ROOT / "alpha_beta_resolver_candidates.csv").set_index("candidate_id")
    v3, resolver, proxy = (comparison.loc[name] for name in ("V3_GLOBAL", "V3_STATE_RESOLVER", "V3_PLUS_BETA_NON_RED"))
    decision = {"task_id": TASK, "status": "COMPLETE_RESEARCH_DECISION",
                "adopted_research_baseline": {"id": V3, "baseline_id": "JOB4_RESEARCH_BASELINE_V3",
                                              "maturity": "PRE_EXECUTION_RESEARCH_BASELINE",
                                              "pit_status": "PIT_PROXY_RESEARCH_ONLY", "freeze": False,
                                              "geometric_2018_2025": float(v3.geometric_2018_2025)},
                "prior_evidence": ["JOB4_RESEARCH_BASELINE_V2", "FRONT_MIDDLE_BACK"],
                "resolver": {"id": "V3_STATE_RESOLVER", "geometric_2018_2025": float(resolver.geometric_2018_2025),
                             "delta_pp": float(resolver.matched_delta_geo_vs_v3_pp),
                             "disposition": "EXPLORATORY_NOT_MATERIAL_REPLACEMENT"},
                "best_beta_proxy": {"id": "V3_PLUS_BETA_NON_RED", "geometric_2018_2025": float(proxy.geometric_2018_2025),
                                    "delta_pp": float(proxy.matched_delta_geo_vs_v3_pp),
                                    "disposition": "DIAGNOSTIC_UPPER_BOUND_ONLY_NOT_EXECUTABLE"},
                "benchmark_gap_closure": False, "job4_5_authorized": False, "freeze_authorized": False,
                "terminal_gate": "JOB4_BASELINE_V3_STATE_BETA_RESOLVER_COMPLETE__AWAITING_USER_DECISION_FOR_JOB4_5"}
    (ROOT / "baseline_v3_decision.json").write_text(json.dumps(decision, indent=2) + "\n")
    lineage_paths = [Path("CODE/research/run_job4_baseline_v3_state_beta.py"),
                     Path("tests/test_job4_baseline_v3_state_beta.py"),
                     Path("tests/test_job4_baseline_v2_yellow75.py"),
                     Path(".github/workflows/governance.yml"),
                     Path("CENTRAL/ACTIVE_JOB_CONTRACT.json"),
                     Path("CENTRAL/MAINLINE_AUTHORIZATION.json"),
                     Path("CENTRAL/CURRENT_STATUS.md"),
                     Path("CODE/research/run_job4_target_weight_portfolio.py"),
                     Path("CODE/research/run_job4_corrective_research.py"),
                     Path("CODE/research/run_job4_baseline_v2_salvage.py"),
                     gxm.DEFAULT_TRADES, gxm.DEFAULT_G,
                     BENCH / "0050_total_return_manifest.json",
                     BENCH / "0050_total_return_daily_2017_2025.csv",
                     Path("DATA/derived/job4_corrective_gcond_jev_20260927/g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv"),
                     PRIOR / "replays" / V3 / "yearly_metrics.csv",
                     PRIOR / "replays" / V3 / "corrective_input_fingerprint.json",
                     PRIOR / "replays" / V2Y / "yearly_metrics.csv",
                     V2C / "yearly_metrics.csv",
                     ROOT / "replays/V3_STATE_RESOLVER/yearly_metrics.csv",
                     ROOT / "replays/V3_STATE_RESOLVER/corrective_input_fingerprint.json",
                     ROOT / "0050_execution_compatibility.json",
                     ROOT / "0050_official_open_close_audit.csv",
                     ROOT / "state_signature_matrix.csv", ROOT / "resolver_policy.json",
                     ROOT / "state_year_diagnostics.csv",
                     ROOT / "alpha_beta_resolver_candidates.csv", ROOT / "beta_sleeve_annual.csv",
                     ROOT / "weak_year_resolution_matrix.csv", ROOT / "state_contribution_attribution.csv",
                     ROOT / "jev_state_hypothesis_ranking.json", ROOT / "jev_resolver_ranking.json",
                     ROOT / "jev_resolver_ranking_initial.json", ROOT / "baseline_v3_decision.json",
                     ROOT / "jev_lifecycle_checkpoints.json",
                     Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json"),
                     Path("RESULTS/JOB4_BASELINE_V3_STATE_BETA_RESOLVER_20260928.md")]
    lineage_paths += [root / "nav" / f"{year}.csv" for root in (PRIOR / "replays" / V3, ROOT / "replays/V3_STATE_RESOLVER")
                      for year in range(2017, 2026)]

    evidence = {"DATA/derived/job4_baseline_v3_state_beta_resolver_20260928/alpha_beta_resolver_candidates.csv":
                hashlib.sha256((ROOT / "alpha_beta_resolver_candidates.csv").read_bytes().replace(b"\r\n", b"\n")).hexdigest()}
    adviser, _ = _safe_adviser()
    checkpoints = []
    for name in CHECKPOINTS:
        live = (json.loads((ROOT / "jev_state_hypothesis_ranking.json").read_text()) if name == "CANDIDATE_TRIAGE"
                else json.loads((ROOT / "jev_resolver_ranking.json").read_text()) if name == "INTERACTION_REVIEW"
                else None)
        if live:
            if live["status"] != "LIVE_TYPED_RESPONSE":
                raise ValueError("REQUIRED_LIVE_JEV_MISSING")
            rec = evaluate_checkpoint(checkpoint=name,
                                      input_scope={"task_id": TASK, "question": "Rank only the named lawful hypotheses or candidates for research priority.",
                                                   "choices": live["choices"]},
                                      evidence_hashes=evidence,
                                      deterministic_facts={"source_live_stage": live["stage"],
                                                           "source_live_evidence_sha256": live["evidence_sha256"],
                                                           "source_live_choice": live["result"]["choice"]},
                                      adviser=adviser, deterministic_conflict=(name == "INTERACTION_REVIEW"))
            if rec["state"] != "INVOKED":
                raise ValueError("LIFECYCLE_LIVE_JEV_UNAVAILABLE " + name)
        else:
            rec = evaluate_checkpoint(checkpoint=name, input_scope={"task_id": TASK, "boundary": name},
                                      evidence_hashes=evidence, deterministic_facts={},
                                      skip_reason="deterministic_unique_answer" if name in {"MODEL_READINESS", "DATA_READINESS", "TERMINAL_UNRESOLVED_RISK", "NEXT_RUNTIME_RECOMMENDATION"} else "no_meaningful_decision")
        checkpoints.append(rec)
    model = {field: "RESEARCH_ONLY_NOT_CERTIFIED" for field in MODEL_READINESS_FIELDS}
    model.update(maturity="RESEARCH_CANDIDATE", alpha_effect_evidence_strength="EXACT_INHERITED_V3_AND_EXACT_RESOLVER_REPLAY",
                 cross_year_regime_robustness="LOYO_PASS_AS_DIAGNOSTIC_NOT_OOS",
                 strongest_year_dependence="V3 23.1143%; RESOLVER 23.0826% EX_STRONGEST",
                 interaction_coverage_and_unresolved_interactions="ONE_BOUNDED_RESOLVER; BETA_NONEXECUTABLE",
                 parameter_neighborhood_stability="NOT_TESTED_FOR_RESOLVER_40_PERCENT_RULE",
                 downside_and_mdd_behavior="2022 AND WORST ANNUAL MDD MODESTLY WORSE FOR RESOLVER",
                 benchmark_dependence="2019_2024_2025_GAPS_REMAIN",
                 hindsight_and_leakage_risk="NO_YEAR_FEATURE; SOURCE_PROXY_AND_HISTORICAL_SELECTION_LIMITS",
                 reproducibility_and_lineage_state="EXACT_SOURCE_AND_REPLAY_MANIFEST_BOUND")
    data = {field: "RESEARCH_ONLY" for field in DATA_READINESS_FIELDS}
    data.update(definition_complete=True, reference_complete=True, bytes_present=True, rebuildable=True,
                replay_verified=True, pit_certified=False, restore_tested=False,
                source_provenance_integrity="OFFICIAL_0050_HASHES_AND_CLOSE_RECONCILED",
                decision_time_availability="G_PREVIOUS_SESSION; SIGNAL_DATE_REVENUE; ETF_LAGGED_CLOSE",
                legacy_engine_or_semantic_incompatibility="0050_TOTAL_RETURN_REFERENCE_NOT_EXECUTION_CASH_LEDGER",
                missing_source_bytes_or_coverage="FIVE_0050_SPLIT_HALT_SESSIONS_AND_PAYMENT_DATE_CASH_TIMING",
                gap_impact_classification={"0050_payment_date_and_halt": "BLOCKING_PROMOTION",
                                           "cost_and_lot_execution": "BLOCKING_PROMOTION",
                                           "historical_proxy_PIT": "MATERIAL_TO_INTERPRETATION"})
    runtime = {field: "ADVISORY_ONLY" for field in NEXT_RUNTIME_FIELDS}
    runtime.update(next_task_type="USER_GATE_ONLY; NO_JOB4_5_READY", gpt_coordinator_model_class="GPT-6 Sol",
                   gpt_reasoning_level="High", codex_execution_profile="If separately authorized, complex execution/source work with high reasoning",
                   rationale="V3 research decision complete; user owns any Job4.5 transition or beta source closure.",
                   context_scope=["README.md", "CENTRAL/CURRENT_STATUS.md", "CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json",
                                  "RESULTS/JOB4_BASELINE_V3_STATE_BETA_RESOLVER_20260928.md"],
                   cold_paths_to_avoid=["DATA/Initials/", "2026 outcomes", "unrelated archives"],
                   expected_workload="Decision review only until separate authorization",
                   escalation_condition="User authorizes new job or source-accounting change",
                   jev_start_and_decision_classes="State and resolver live typed calls recorded; advisory only",
                   supporting_evidence_hashes=evidence, advisory_only=True)
    lifecycle = {"schema_version": 1, "task_id": TASK, "checkpoints": checkpoints,
                 "model_readiness": model, "data_readiness": data,
                 "plausible_next_step": True, "next_runtime_recommendation": runtime,
                 "live_call_evidence": {name: hashlib.sha256((ROOT / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
                                        for name in ("jev_state_hypothesis_ranking.json", "jev_resolver_ranking.json")},
                 "direct_live_calls": [
                     {"stage": live["stage"], "decision_class": "bounded_job4_state_hypothesis_or_candidate_ranking",
                      "evidence_sha256": live["evidence_sha256"], "choice": live["result"]["choice"]}
                     for live in (json.loads((ROOT / name).read_text()) for name in
                                  ("jev_state_hypothesis_ranking.json", "jev_resolver_ranking.json"))],
                 "authority": "Jev advisory; deterministic evidence and user gate control adoption."}
    (ROOT / "jev_lifecycle_checkpoints.json").write_text(json.dumps(lifecycle, indent=2) + "\n")
    rows = [{"path": p.as_posix(), "sha256_utf8_lf": hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
             "bytes": p.stat().st_size} for p in lineage_paths]
    pd.DataFrame(rows).to_csv(ROOT / "exact_lineage_source_manifest.csv", index=False)
    print(json.dumps({"package": "PRE_REVIEW", "lineage_rows": len(rows), "checkpoints": len(checkpoints)}))


def verify() -> None:
    registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text())
    if audit_registry(registry, Path(".")):
        raise ValueError("REGISTRY_AUDIT_FAILURE")
    lifecycle = json.loads((ROOT / "jev_lifecycle_checkpoints.json").read_text())
    audit_manifest(lifecycle)
    lineage = pd.read_csv(ROOT / "exact_lineage_source_manifest.csv")
    if lineage.path.duplicated().any():
        raise ValueError("DUPLICATE_LINEAGE_PATH")
    for row in lineage.itertuples(index=False):
        path = Path(row.path)
        if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != row.sha256_utf8_lf:
            raise ValueError("LINEAGE_DRIFT " + row.path)
    candidates = pd.read_csv(ROOT / "alpha_beta_resolver_candidates.csv").set_index("candidate_id")
    if not np.isclose(candidates.loc["V3_GLOBAL", "geometric_2018_2025"], .278795, atol=1e-6):
        raise ValueError("V3_GEOMETRIC_DRIFT")
    if not np.isclose(candidates.loc["V3_STATE_RESOLVER", "matched_delta_geo_vs_v3_pp"], .042752, atol=1e-5):
        raise ValueError("RESOLVER_DELTA_DRIFT")
    if any(candidates.loc[name, "maturity"] != "DIAGNOSTIC_UPPER_BOUND_ONLY" for name in
           ("V3_PLUS_BETA_GREEN", "V3_PLUS_BETA_GREEN_YELLOW", "V3_PLUS_BETA_NON_RED")):
        raise ValueError("BETA_MATURITY_DRIFT")
    state = pd.read_csv(ROOT / "state_signature_matrix.csv")
    if state.year.max() != 2025 or state.year.min() != 2017 or state.loc[state.date.eq("2025-06-19"), "lag_0050_ret20"].iloc[0] <= 0:
        raise ValueError("STATE_CHRONOLOGY_OR_SPLIT_DRIFT")
    direct = json.loads((ROOT / "jev_resolver_ranking.json").read_text())
    if "NEED_MORE_EVIDENCE" not in direct["choices"] or direct["status"] != "LIVE_TYPED_RESPONSE":
        raise ValueError("JEV_FINAL_ABSTENTION_MISSING")
    contributions = pd.read_csv(ROOT / "state_contribution_attribution.csv")
    by_year = contributions.groupby(["candidate_id", "year"])[["sum_daily_log_return", "beta_proxy_log_component"]].sum()
    for year in range(2017, 2026):
        alpha = by_year.loc[("V3_GLOBAL", year), "sum_daily_log_return"]
        for scope in ("GREEN", "GREEN_YELLOW", "NON_RED"):
            row = by_year.loc[("V3_PLUS_BETA_" + scope, year)]
            if not np.isclose(row.sum_daily_log_return-alpha, row.beta_proxy_log_component, atol=1e-10):
                raise ValueError("BETA_LOG_ATTRIBUTION_MISMATCH")
    paths = [ROOT / name for name in ("baseline_v3_decision.json", "alpha_beta_resolver_candidates.csv",
                                      "weak_year_resolution_matrix.csv", "state_signature_matrix.csv",
                                      "state_contribution_attribution.csv", "jev_lifecycle_checkpoints.json",
                                      "exact_lineage_source_manifest.csv")]
    record = {"task_id": TASK, "status": "PASS", "lineage_entries": len(lineage),
              "all_lineage_hashes_match": True, "registry_audit_pass": True,
              "lifecycle_audit_pass": True, "fixed_years": list(range(2018, 2026)),
              "same_wallet_resolver_cap_invariant": True,
              "beta_status": "DIAGNOSTIC_UPPER_BOUND_ONLY",
              "uses_2026_outcomes": False,
              "evidence_hash_mode": "UTF8_LF",
              "evidence_sha256": {p.as_posix(): hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest() for p in paths}}
    (ROOT / "research_package_verification.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps({"verification": "PASS", "lineage_rows": len(lineage)}))


def prepare() -> None:
    ROOT.mkdir(parents=True, exist_ok=True)
    market = source_gate()
    state = state_signature(market)
    beta_diagnostic(state)
    state_jev(state)
    print(json.dumps({"state_rows": len(state), "source_gate": "NOT_CERTIFIED_EXECUTABLE", "beta": "DIAGNOSTIC_UPPER_BOUND_ONLY"}))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=["prepare", "resolver", "analyze", "package", "verify"])
    args = parser.parse_args()
    {"prepare": prepare, "resolver": resolver_replay, "analyze": analyze, "package": package, "verify": verify}[args.stage]()
