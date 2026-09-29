"""Read-only W1.5 extraction from the exact W1 verified DSM replay cells.

This does not replay, inspect 2026, or infer unavailable candidate-queue ranks.
"""

import csv
import gzip
import json
from pathlib import Path


ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
REPLAYS = ROOT / "w1_verified/replays"
OLD = Path("DATA/derived/job45_dynamic_state_machine_20260929")
OUT = ROOT / "w15_weak_year_causal_attribution.json"
YEARS = (2019, 2020, 2021, 2022, 2024, 2025)
K = (1, 2, 3, 5)
FOCUS_CODES = {
    2019: ("4536", "8059", "6667", "3363"),
    2020: ("4702", "4760", "3067", "3373", "3552", "6169"),
    2021: ("2609", "6104"),
    2022: ("5227", "1218", "4946", "4911", "6133"),
    2024: ("2362", "8937"),
    2025: ("1597", "8096", "2344", "5475"),
}
EVENT_DATES = {
    2019: ("2019-09-17", "2019-09-26", "2019-11-15", "2019-11-22", "2019-12-26"),
    2020: ("2020-01-03", "2020-01-14", "2020-01-31", "2020-02-03", "2020-02-07", "2020-02-13", "2020-02-20", "2020-02-25", "2020-03-13", "2020-03-16", "2020-03-27", "2020-07-01"),
    2021: ("2021-01-05", "2021-01-08", "2021-01-20", "2021-02-02"),
    2022: ("2022-01-04", "2022-01-17", "2022-03-08", "2022-03-18", "2022-03-30", "2022-12-06", "2022-12-20", "2022-12-23", "2022-12-26"),
    2024: ("2024-09-10", "2024-12-31"),
    2025: ("2025-01-03", "2025-01-09", "2025-02-03", "2025-03-11", "2025-03-18", "2025-10-16"),
}


def records(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def numeric(value):
    return None if value in ("", None) else float(value)


def annual(root, year):
    row = next(row for row in records(root / "yearly_metrics.csv") if row["year"] == str(year))
    columns = (
        "yearly_return", "mdd", "mean_gross_utilization", "mean_g_cap_utilization",
        "mean_g_required_cash", "mean_opportunity_required_cash", "mean_avoidable_idle_cash",
        "mean_effective_holdings", "mean_strong_opportunity_breadth", "dynamic_entries",
        "dynamic_replacements", "dynamic_weak_exits", "transaction_cost_ntd",
        "portfolio_pnl_ntd", "maximum_total_actions_per_day", "action_count",
        "early_exit_actions", "cap_shortfall_sessions", "formal_0050_return",
    )
    return {column: numeric(row[column]) for column in columns}


def code_pnl(root, year):
    return {row["code"]: float(row["captured_price_pnl_ntd"])
            for row in records(root / "code_pnl_attribution.csv.gz") if row["year"] == str(year)}


def event_evidence(root, year, codes):
    events = records(root / "events" / f"{year}.csv.gz")
    output = {}
    for code in codes:
        rows = [row for row in events if row["code"] == code]
        if not rows:
            continue
        first = next((row for row in rows if row["event_type"] == "TARGET_INCREASE"), rows[0])
        first_price = float(first["price"])
        observed_prices = [(row["date"], float(row["price"])) for row in rows if row["price"]]
        score_changes = []
        for row in rows:
            if row["score"]:
                score = float(row["score"])
                if not score_changes or score != score_changes[-1]["score"]:
                    score_changes.append({"date": row["date"], "score": score})
        output[code] = {
            "first_funded_event_date": first["date"],
            "first_funded_execution_open_price": first_price,
            "first_funded_score": numeric(first["score"]),
            "first_funded_state": first["holding_state"],
            "first_funded_transition": first["slot_transition"],
            "first_observed_trade_price_below_90pct_of_entry": next(
                ({"date": date, "price": price} for date, price in observed_prices
                 if date > first["date"] and price <= first_price * .9), None),
            "first_observed_trade_price_below_80pct_of_entry": next(
                ({"date": date, "price": price} for date, price in observed_prices
                 if date > first["date"] and price <= first_price * .8), None),
            "decision_score_changes_on_funded_event_days": score_changes,
            "explicit_exit_events": [
                {"date": row["date"], "transition": row["slot_transition"], "execution_open_price": numeric(row["price"])}
                for row in rows if row["slot_transition"].startswith("EXIT")],
            "last_event_date": rows[-1]["date"],
        }
    return output


ASSESSMENTS = {
    2019: {
        "primary_cause": "K1 concentration plus lifecycle/selection interaction; not G-only. A large early winner was followed by several single-name weak outcomes.",
        "selection_vs_concentration": "The first K2 alternative 3363 was scored 4.066 versus funded K1 4536 at 4.329 on 2019-01-03; ex-post outperformance is not proof the ranker was wrong ex ante. Concentration amplified later K1 6667/8059 losses.",
        "g_lead": "MIXED: YELLOW sessions lost 203274 NTD, but ORANGE gained 250059 NTD; 6667 entered on a GREEN cap-1.0 day. No monotone G-only repair is identified.",
        "earlier_deterioration": "8059 event score fell 6.818 to 4.985 on 2019-09-26 and remained funded until 2019-11-22; this is a decision-time lead. Whether earlier exit improves full-chain wealth is untested.",
        "stronger_challenger_while_held": "UNKNOWN: K2/K3 funded alternatives at the same decision times, but exact incumbent-versus-queue score/margin and eligibility are not logged in replay outputs.",
        "k2_k3_dynamic_k": "Matched fixed K2/K3/K5 gave 25.59/15.99/17.97% versus K1 7.63%; dynamic-K improvement at decision time remains untested.",
        "repeatable_repair_family": "Selective concentration/hold proof when stock evidence weakens; not year identity or standalone G cap.",
        "confidence": "MODERATE",
    },
    2020: {
        "primary_cause": "Concentration of 4702/4760 losses plus capital routing away from already lawful alternatives; G reduced exposure only after substantial initial drawdown and later permitted re-entry. Selection, lifecycle, and G interact.",
        "selection_vs_concentration": "K1 4702/4760 gross price P&L was -463689 NTD; K3 admitted positive contributors 3373/3552/6169 while K1 held its narrow path. Their future gains are oracle outcomes, not decision-time rankings.",
        "g_lead": "YES BUT INSUFFICIENT: cap fell to 0.8 on 2020-01-07, 0.5 on 01-31, RED on 02-03; fell again to 0.5 on 02-25 and RED on 03-16. K1 nevertheless lost 316182 NTD on YELLOW-state sessions and 102398 on ORANGE.",
        "earlier_deterioration": "Execution-event 4702 price had fallen >10% by 2020-01-14; 4760 >10% by 02-13 and >20% by 02-20, with explicit stock-specific exit only 07-01. Open-price declines are diagnostic, not prior-close live triggers; the funded event score stayed near 6.819 until June.",
        "stronger_challenger_while_held": "UNKNOWN: lawful K2/K3 alternatives were funded, including 3067 on 2020-02-07, but their exact replacement margin against the K1 incumbent cannot be reconstructed from emitted events.",
        "k2_k3_dynamic_k": "Matched K2/K3/K5 returns were +17.00/+27.52/+29.36% versus K1 -30.43%; these are fixed predeclared K policies, not hindsight switching. Dynamic-K improvement remains untested.",
        "repeatable_repair_family": "G-fragility x concentration and stock-level proof/hold interaction; avoid blanket price-only exit because 2021 control suffered a deeper early decline before winning.",
        "confidence": "HIGH_FOR_MATCHED_K_AND_LOSS_CODES__MODERATE_FOR_MECHANISM",
    },
    2022: {
        "primary_cause": "Concentrated weak-name path under fragile G, not too-little G de-risking alone: RED prevented deployment for 99 sessions, yet losses accrued mostly in YELLOW. Lifecycle/entry proof and concentration interact.",
        "selection_vs_concentration": "5227 and 1218 cost K1 -242829 NTD gross; K2/K3/K5 diluted those names and admitted other lawful candidates. First K2 alternative 4946 scored 5.368 versus K1 5227 5.426 on 2022-01-04, so ex-post win is not ex-ante rank-error proof.",
        "g_lead": "PARTIAL: cap 0.8 on 2022-01-07 before 5227's observed >10% decline on 01-17; cap 0.5 by 03-08 and RED from 04-28. December 1218 entered at cap 0.8 and fell while cap 0.5. Still, G's 61.02% required cash shows substantial protection already.",
        "earlier_deterioration": "5227 observed trade price fell >10% by 2022-01-17; decision score dropped 6.784 to 5.533 on 03-18, twelve calendar days before exit. 1218 score fell only on 12-23, one session before exit. Price-only lead is not a validated PIT exit trigger.",
        "stronger_challenger_while_held": "UNKNOWN: K2/K3 alternatives 4946, 4911 and 6133 were funded, but emitted replay events omit the full incumbent/queue comparison at each K1 decision.",
        "k2_k3_dynamic_k": "Matched K2/K3/K5 returns were -13.20/-9.68/-9.89% versus K1 -30.26%; fixed diversification mitigated but did not eliminate loss. Dynamic-K improvement remains untested.",
        "repeatable_repair_family": "Fragile-G concentration and quality/proof interaction; no evidence for blanket lower total G cap or RED-rule change.",
        "confidence": "HIGH_FOR_MATCHED_K_AND_G_EXPOSURE__MODERATE_FOR_MECHANISM",
    },
    2021: {
        "primary_cause": "POSITIVE_CONTROL: K1 winner persistence/concentration, especially 2609; early price weakness did not imply failure.",
        "selection_vs_concentration": "2609 was funded on 2021-01-05 under the same policy in K1/K2/K3/K5; K1's much larger captured P&L is concentration/routing, not discovery of a missing symbol.",
        "g_lead": "YELLOW sessions lost 2427951 NTD while GREEN gained 8178419; a YELLOW-only cut could interfere with ongoing winner recovery and is not validated by annual attribution.",
        "earlier_deterioration": "2609 event execution price fell below 80% of entry by 2021-01-20, yet gross captured P&L was +3578750 NTD. Blanket drawdown/weak-proof exit fails this control.",
        "stronger_challenger_while_held": "UNKNOWN/NOT_NEEDED: the full queue is absent and observed K1 persistence created the gain.",
        "k2_k3_dynamic_k": "K2/K3/K5 returned +188.86/+216.17/+97.77% against K1 +543.62%; fixed diversification sacrificed substantial positive-control gains. Dynamic K must preserve this path.",
        "repeatable_repair_family": "Protect confirmed winners and require stock-specific failure evidence before trimming concentration.",
        "confidence": "HIGH",
    },
    2024: {
        "primary_cause": "POSITIVE_CONTROL: concentration into 8937 after early 2362 loss.",
        "selection_vs_concentration": "8937 is present in wider K runs; K1 gross captured P&L +1764887 NTD versus K3 +573508, so routing rather than absent-name discovery dominates.",
        "g_lead": "YELLOW and ORANGE sessions gained 714455 and 218066 NTD. Blanket fragile-G de-risking would risk this path; 8937 entered at cap 0.8 on 2024-09-10.",
        "earlier_deterioration": "Early 2362 loser exited on 03-19; no replay establishes a superior earlier PIT proof rule. 8937 persisted to year end despite a later score drop.",
        "stronger_challenger_while_held": "UNKNOWN from emitted candidate queue; no replacement in K1.",
        "k2_k3_dynamic_k": "K2/K3/K5 returned +83.97/+141.41/+69.53% versus K1 +208.87%; fixed diversification reduced gain.",
        "repeatable_repair_family": "Preserve strong-winner persistence even in YELLOW/ORANGE if stock proof remains strong.",
        "confidence": "HIGH_FOR_OUTCOME__LIMITED_FOR_CHALLENGER",
    },
    2025: {
        "primary_cause": "POSITIVE_CONTROL WITH EARLY LOSERS: 1597/8096 losses were more than offset by concentrated 5475/2344 gains.",
        "selection_vs_concentration": "K1 lost -394095 NTD gross on negative codes but gained +2826129 on positive codes; 2344 and 5475 were shared with wider K runs.",
        "g_lead": "YELLOW and ORANGE sessions gained 542710 and 65175 NTD; both early 1597 loser and late 2344 winner entered under cap 0.8, so state alone does not discriminate.",
        "earlier_deterioration": "1597 price fell >10% by 01-09, exited 03-18; 8096 also fell >20% by 03-31. Yet full-year K1 won through later persistence. Exit study must isolate weak names without suppressing subsequent admission.",
        "stronger_challenger_while_held": "UNKNOWN from emitted candidate queue.",
        "k2_k3_dynamic_k": "K2/K3/K5 returned +162.09/+80.97/+65.03% versus K1 +239.55%; fixed diversification reduced gain.",
        "repeatable_repair_family": "Selective loser proof plus rapid lawful re-routing, while retaining strong-winner concentration.",
        "confidence": "HIGH_FOR_OUTCOME__MODERATE_FOR_EARLIER_EXIT",
    },
}


def dimension_matrix(year, annuals):
    weak = year in (2019, 2020, 2022)
    k1 = annuals["K1"]
    return {
        "selection_ranking": {"finding": "EX_POST_MISROUTING_BUT_EX_ANTE_RANK_ERROR_UNKNOWN" if weak else "SHARED_WINNERS_SELECTED",
                              "evidence": "Matched wider-K admissions and per-code P&L; complete daily scored queue absent."},
        "concentration": {"finding": "DOMINANT_AMPLIFIER" if weak else "DOMINANT_GAIN_MECHANISM",
                          "evidence": f"K1 mean effective holdings {k1['mean_effective_holdings']:.3f}; matched K2/K3/K5 annual returns in matched_fixed_policy_metrics."},
        "g_exposure_timing": {"finding": ("MIXED_NOT_PRIMARY" if year == 2019 else "INTERACTION_POSSIBLE" if weak else "NON_GREEN_WINNER_EXPOSURE_MUST_BE_PRESERVED"),
                              "evidence": "Same G caps across matched K runs; exact G-state attribution and dated cap changes included."},
        "entry_ignition_timing": {"finding": "POSSIBLE_BUT_COUNTERFACTUAL_UNTESTED" if weak else "EARLY_LOSER_OR_WINNER_ENTRY_CONTROL",
                                  "evidence": "Funded admission date, score, state and same-date G cap included; no alternate-entry replay."},
        "hold_hysteresis": {"finding": "PIT_SCORE_LEAD_IN_SOME_NAMES_NOT_PROVEN_NET_BENEFIT" if weak else "WINNER_PERSISTENCE_PROTECTIVE",
                            "evidence": "Funded score changes and explicit stock-deterioration exits included; trade-open prices are diagnostic only."},
        "weak_no_follow_through_proof": {"finding": "INACTIVE_EXACT_D72_UNAVAILABLE",
                                         "evidence": f"K1 dynamic weak exits {int(k1['dynamic_weak_exits'])}; W1 Run1 fidelity records exact D72 source/lot gaps."},
        "challenger_replacement": {"finding": "STRONGER_CHALLENGER_UNIDENTIFIED",
                                    "evidence": f"K1 replacement pairs {int(k1['dynamic_replacements'])}; full daily incumbent-versus-queue margins not emitted."},
        "opportunity_scarcity": {"finding": "BREADTH_NOT_SCARCE__ACTIONABLE_QUALITY_UNKNOWN" if weak else "BREADTH_PRESENT",
                                 "evidence": f"Mean strong breadth {k1['mean_strong_opportunity_breadth']:.2f}; opportunity-required cash fraction {k1['mean_opportunity_required_cash']:.4f}."},
        "exit_winner_loss_asymmetry": {"finding": "LOSER_EXIT_LAG_POSSIBLE__BLANKET_EXIT_HARMS_CONTROL" if weak else "BLANKET_EARLY_EXIT_RISK",
                                       "evidence": "2019/2020/2022 loser transitions versus 2021 2609 early drawdown and later +3.579m captured gross P&L."},
        "action_budget": {"finding": "NOT_BINDING_IN_K1_OR_MATCHED_K2_K3_K5",
                          "evidence": f"K1 maximum total actions/day {int(k1['maximum_total_actions_per_day'])}; matched K maxima {[int(annuals[f'K{k}']['maximum_total_actions_per_day']) for k in (2,3,5)]}; all <=10."},
        "cost_execution": {"finding": "SECONDARY_NOT_PRIMARY__FRACTIONAL_EXECUTION_LIMITATION",
                           "evidence": f"K1 exact cost {k1['transaction_cost_ntd']:.2f} NTD on 1m annual start; matched-K return direction persists at 10bps. Execution is continuous-fractional-equivalent."},
    }


def build():
    reference = {(int(row["year"]), row["candidate_id"]): float(row["annual_return"])
                 for row in records(OLD / "incumbent_year_comparison.csv")}
    output = {
        "schema_version": 1,
        "task_id": "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929",
        "work_unit": "W1.5_K1_WEAK_YEAR_CAUSAL_ATTRIBUTION",
        "status": "DIAGNOSTIC_COMPLETE_WITH_IDENTIFIED_UNKNOWN_COUNTERFACTUALS",
        "uses_2026_outcomes": False,
        "scope": "2017-2025 same-chain 10bps W1 verified K1/K2/K3/K5; years 2019/2020/2022 weak, 2021/2024/2025 positive controls; 2018 and 2023 not materially weak by K1 absolute/0050 comparison.",
        "method": "Gross code price P&L plus portfolio costs is an exact additive annual accounting waterfall. K2/K3/K5 are fixed-policy matched replays, not decision-time oracle switching. G attribution is contemporaneous, not predictive by itself. Event prices are execution-open diagnostics; only emitted decision score, state, opportunity breadth, and G cap are decision-time proxies. Exact queue ranks and lot-level proof are unavailable.",
        "source_paths": [str(ROOT / "w1_coverage.json"), str(ROOT / "w1_repair_guard_matrix.csv"),
                         str(ROOT / "concentration_report.md"), str(ROOT / "run1_fidelity_audit.json"),
                         str(REPLAYS / "DSM_K{1,2,3,5}_CAPFIRST_V2"),
                         str(OLD / "incumbent_year_comparison.csv")],
        "year_matrix": [],
        "cross_year_diagnosis": {
            "repeated_causes": ["single-name concentration magnifies weak-name misses in 2019/2020/2022", "G YELLOW contains substantial losses in all three weak years, but also gains in 2024/2025", "stock-specific weak proof/hold can lag observable deterioration, while 2021 winner survived deeper early drawdown"],
            "g_interaction_families_for_W2": [
                {"family": "G_STATE_X_K_CONCENTRATION", "support": "JUSTIFIED_TEST", "reason": "fixed K2/K3/K5 mitigate each weak year at nearly identical G utilization, while fixed diversification sacrifices 2021/2024/2025; conditional concentration is the causal hypothesis."},
                {"family": "G_TRANSITION_X_STOCK_LEVEL_HOLD_PROOF", "support": "JUSTIFIED_BOUNDED_TEST", "reason": "2020/2022 cap deterioration precedes portions of code loss; require independent stock-specific weak evidence and preserve 2021 winner. G transition alone is not an exit rule."},
                {"family": "G_STATE_X_ENTRY_THRESHOLD", "support": "WEAK_CONDITIONAL_TEST_ONLY", "reason": "early green and yellow losers coexist with yellow winners; test only with contemporaneous stock proof, not a blanket G threshold."},
                {"family": "G_STATE_X_TOTAL_EXPOSURE", "support": "NOT_PRIMARY_CAUSAL_REPAIR", "reason": "G already restricted 2022 cash/RED and all K runs share G; blanket reduction threatens 2024/2025 yellow gains."},
                {"family": "G_STATE_X_CHALLENGER_REPLACEMENT_HURDLE", "support": "INSUFFICIENT_QUEUE_EVIDENCE", "reason": "replay events lack full candidate versus incumbent score/margin at each decision."},
                {"family": "G_STATE_X_WINNER_PERSISTENCE", "support": "PROTECTIVE_GUARD_NOT_LOOSENED_EXIT", "reason": "2021/2024/2025 concentration gains depend on retaining winners across non-GREEN states."},
                {"family": "G_STATE_X_OPPORTUNITY_BREADTH", "support": "SECONDARY_MATCHED_TEST", "reason": "candidate breadth is ample in weak years, so breadth alone is not quality; may condition K only with proof/action feasibility."},
                {"family": "G_TRANSITION_VELOCITY_DIRECTION", "support": "EXPLORATORY_ONLY", "reason": "several pre-loss cap downgrades occurred, but no isolated predictive lead/false-positive test is available."},
            ],
            "dynamic_K_decision_time_effect": "UNKNOWN_UNTESTED",
            "oracle_upper_bound_policy": "No oracle result is treated as a live feature; ex-post code P&L ranks identify loss location only.",
        },
        "limitations": ["Replay event output omits all unselected candidates and exact incumbent-versus-queue replacement margins; stronger lawful challenger while held remains unknown.", "Execution-open price declines do not prove a prior-close PIT exit trigger or net counterfactual benefit.", "Gross per-code captured P&L is not realized trade P&L; cost is reconciled only at portfolio level.", "Exact Run1 D72 weak identity/lot exit is unavailable; zero K1 dynamic weak exits does not prove its hypothetical ineffectiveness.", "V4 and prior A10 annual reference is available only for selected years; prior A10 is not strict-total-action comparable.", "No W2 dynamic-K or G-interaction replay was run here."],
    }
    for year in YEARS:
        data = {}
        pnls = {}
        for k in K:
            root = REPLAYS / f"DSM_K{k}_CAPFIRST_V2"
            data[f"K{k}"] = annual(root, year)
            pnls[k] = code_pnl(root, year)
            gross = sum(pnls[k].values())
            assert abs(gross - data[f"K{k}"]["transaction_cost_ntd"] - data[f"K{k}"]["portfolio_pnl_ntd"]) < 1e-5
        k1 = data["K1"]
        gross_positive = sum(value for value in pnls[1].values() if value > 0)
        gross_negative = sum(value for value in pnls[1].values() if value < 0)
        root = REPLAYS / "DSM_K1_CAPFIRST_V2"
        g_states = {row["g_state_for_open"]: {"sessions": int(row["sessions"]),
                     "nav_change_ntd": float(row["g_state_nav_change_ntd"]),
                     "mean_gross_nav": float(row["mean_gross_nav"]),
                     "mean_allowed_cap": float(row["mean_allowed_cap"])}
                    for row in records(root / "g_state_attribution.csv") if row["year"] == str(year)}
        nav = {row["date"]: row for row in records(root / "nav" / f"{year}.csv")}
        decision_dates = {date: {"g_cap_for_open": float(nav[date]["g_cap_for_open"]),
                                 "gross_open_over_nav": float(nav[date]["gross_open"]) / float(nav[date]["opening_nav"]),
                                 "strong_opportunity_breadth": int(nav[date]["strong_opportunity_breadth"]),
                                 "desired_slot_count": int(nav[date]["desired_slot_count"]),
                                 "nav_close_ntd": float(nav[date]["nav_close"])}
                          for date in EVENT_DATES[year]}
        item = {
            "year": year, "role": "WEAK" if year in (2019, 2020, 2022) else "POSITIVE_CONTROL",
            "k1_exact_accounting_waterfall_ntd": {"gross_positive_code_price_pnl": gross_positive,
                 "gross_negative_code_price_pnl": gross_negative,
                 "transaction_cost": -k1["transaction_cost_ntd"],
                 "net_portfolio_pnl": k1["portfolio_pnl_ntd"]},
            "matched_fixed_policy_metrics": data,
            "fixed_v4_return": reference.get((year, "FIXED_V4")),
            "prior_a10_return_not_strict_action_comparable": reference.get((year, "PRIOR_A10_Q90_D10_ADV25")),
            "k1_bottom_gross_code_pnl_ntd": dict(sorted(pnls[1].items(), key=lambda kv: kv[1])[:6]),
            "k1_top_gross_code_pnl_ntd": dict(sorted(pnls[1].items(), key=lambda kv: kv[1], reverse=True)[:6]),
            "focused_code_gross_pnl_by_fixed_k_ntd": {code: {f"K{k}": pnls[k].get(code, 0.0) for k in K}
                                                  for code in FOCUS_CODES[year]},
            "g_state_contemporaneous_attribution": g_states,
            "decision_date_g_and_breadth_evidence": decision_dates,
            "k1_funded_event_evidence": event_evidence(root, year, FOCUS_CODES[year]),
            "causal_dimensions": dimension_matrix(year, data),
            "assessment": ASSESSMENTS[year],
        }
        assert k1["maximum_total_actions_per_day"] <= 10
        assert k1["cap_shortfall_sessions"] == 0
        output["year_matrix"].append(item)
    assert [row["year"] for row in output["year_matrix"]] == list(YEARS)
    OUT.write_text(json.dumps(output, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"WROTE {OUT} {OUT.stat().st_size} bytes; {len(output['year_matrix'])} years; all accounting/action/G self-checks pass")


if __name__ == "__main__":
    build()
