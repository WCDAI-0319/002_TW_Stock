"""Reproduce W1 DSM concentration diagnostics from fixed 2017-2025 replay outputs.

No sector taxonomy is joined: code is the only observable lawful grouping here.
"""

import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "DATA/derived/job45_dynamic_state_machine_20260929"
DEST = Path(__file__).resolve().parent
CANDIDATES = ("DSM_K1", "DSM_K3", "DSM_K5")
YEARS = (2021, 2024, 2025)
INITIAL = 1_000_000.0


def read_csv(path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(name, rows, fields):
    with (DEST / name).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def f(row, key):
    return float(row[key] or 0)


all_yearly = {}
all_code = {}
annual = []
curves = []
contrib = []
event_diag = []

for candidate in CANDIDATES:
    base = SOURCE / "replays" / candidate
    yearly = {int(row["year"]): row for row in read_csv(base / "yearly_metrics.csv")}
    all_yearly[candidate] = yearly
    code_rows = read_csv(base / "code_pnl_attribution.csv.gz")
    codes = defaultdict(dict)
    for row in code_rows:
        codes[int(row["year"])][row["code"]] = f(row, "captured_price_pnl_ntd")
    all_code[candidate] = codes
    for year, row in yearly.items():
        gross = sum(codes[year].values())
        assert abs(gross - f(row, "reconstructed_code_pnl_sum_ntd")) < 1e-6
        assert abs(gross - f(row, "transaction_cost_ntd") - f(row, "portfolio_pnl_ntd")) < 1e-6

    chain = 1.0
    for year in sorted(yearly):
        y = yearly[year]
        growth = 1 + f(y, "yearly_return")
        chain *= growth
        annual.append({
            "candidate_id": candidate, "year": year,
            "annual_return": f(y, "yearly_return"),
            "year_end_chain_wealth_x": chain,
            "mean_effective_holdings": y["mean_effective_holdings"],
            "mean_top_decile_score_capital_share": y["mean_top_decile_score_capital_share"],
            "gross_captured_code_pnl_ntd": f(y, "reconstructed_code_pnl_sum_ntd"),
            "portfolio_net_pnl_ntd": f(y, "portfolio_pnl_ntd"),
            "transaction_cost_ntd": f(y, "transaction_cost_ntd"),
            "code_reconciliation_ntd": f(y, "code_pnl_reconciliation_ntd"),
        })
        if year not in (2017, 2026):
            prior_chain = chain / growth
            for row in read_csv(base / "nav" / f"{year}.csv"):
                curves.append({"candidate_id": candidate, "date": row["date"],
                               "year": year, "chain_wealth_x": prior_chain * f(row, "nav_close") / INITIAL,
                               "yearly_nav_x": f(row, "nav_close") / INITIAL,
                               "drawdown": row["drawdown"]})

    for year in YEARS:
        y = yearly[year]
        pnl = codes[year]
        pos_total = sum(v for v in pnl.values() if v > 0)
        neg_total = sum(v for v in pnl.values() if v < 0)
        net_total = sum(pnl.values())
        ranked = sorted(pnl.items(), key=lambda kv: kv[1], reverse=True)
        for rank, (code, value) in enumerate(ranked, 1):
            contrib.append({"candidate_id": candidate, "year": year, "rank_descending": rank,
                            "code": code, "captured_price_pnl_ntd": value,
                            "pnl_pct_annual_start": value / f(y, "starting_capital"),
                            "share_positive_pnl": value / pos_total if value > 0 and pos_total else 0,
                            "share_net_gross_pnl": value / net_total if net_total else "",
                            "appears_in_2021_2024_2025": sum(code in codes[k] for k in YEARS),
                            "present_in_all_three_candidate_k": sum(code in all_code[k][year] for k in CANDIDATES) if len(all_code) == len(CANDIDATES) else ""})
        events = read_csv(base / "events" / f"{year}.csv.gz")
        by_code = defaultdict(list)
        for event in events:
            by_code[event["code"]].append(event)
        for code, code_events in sorted(by_code.items()):
            increases = [e for e in code_events if e["event_type"] == "TARGET_INCREASE"]
            decreases = [e for e in code_events if e["event_type"] == "TARGET_DECREASE"]
            event_diag.append({
                "candidate_id": candidate, "year": year, "code": code,
                "first_event_date": min(e["date"] for e in code_events),
                "last_event_date": max(e["date"] for e in code_events),
                "increase_actions": len(increases), "decrease_actions": len(decreases),
                "increase_notional_ntd": sum(f(e, "notional") for e in increases),
                "decrease_notional_ntd": sum(f(e, "notional") for e in decreases),
                "captured_price_pnl_ntd": pnl.get(code, 0),
                "note": "Events are target changes, not round-trip realized-PnL records.",
            })

# Populate cross-K presence once every K's code table is loaded.
for row in contrib:
    row["present_in_all_three_candidate_k"] = sum(row["code"] in all_code[k][row["year"]] for k in CANDIDATES)

summary = []
for candidate in CANDIDATES:
    yearly = all_yearly[candidate]
    years = sorted(yearly)
    factors = {year: 1 + f(yearly[year], "yearly_return") for year in years}
    full = math.prod(factors.values())
    strongest = max(years, key=lambda y: factors[y])
    excluded = full / factors[strongest]
    active_years = [y for y in years if y != 2017]
    ex_active = [y for y in active_years if y != strongest]
    summary.append({"candidate_id": candidate, "full_2017_2025_wealth_x": full,
                    "full_9yr_geometric": full ** (1 / 9) - 1,
                    "strongest_year": strongest, "strongest_year_return": factors[strongest] - 1,
                    "exclude_strongest_year_same_chain_wealth_x": excluded,
                    "exclude_strongest_year_8yr_geometric": excluded ** (1 / 8) - 1,
                    "exclude_2021_same_chain_wealth_x": full / factors[2021],
                    "exclude_2021_8yr_geometric": (full / factors[2021]) ** (1 / 8) - 1,
                    "active_2018_2025_wealth_x": math.prod(factors[y] for y in active_years),
                    "active_ex_strongest_7yr_geometric": math.prod(factors[y] for y in ex_active) ** (1 / 7) - 1})

concentration = []
for candidate in CANDIDATES:
    for year in YEARS:
        pnl = all_code[candidate][year]
        ranked_positive = sorted((v for v in pnl.values() if v > 0), reverse=True)
        positive = sum(ranked_positive)
        negative = sum(v for v in pnl.values() if v < 0)
        top_code = max(pnl, key=pnl.get)
        y = all_yearly[candidate][year]
        concentration.append({"candidate_id": candidate, "year": year,
                              "distinct_pnl_codes": len(pnl), "positive_pnl_codes": len(ranked_positive),
                              "negative_pnl_codes": sum(v < 0 for v in pnl.values()),
                              "positive_pnl_ntd": positive, "negative_pnl_ntd": negative,
                              "net_gross_price_pnl_ntd": sum(pnl.values()),
                              "top_code": top_code, "top_code_pnl_ntd": pnl[top_code],
                              "top_code_share_positive": pnl[top_code] / positive if positive else "",
                              "top_2_share_positive": sum(ranked_positive[:2]) / positive if positive else "",
                              "positive_pnl_hhi": sum((v / positive) ** 2 for v in ranked_positive) if positive else "",
                              "top_code_pnl_pct_annual_start": pnl[top_code] / f(y, "starting_capital"),
                              "annual_return": f(y, "yearly_return"),
                              "mean_effective_holdings": y["mean_effective_holdings"],
                              "top_decile_score_capital_share": y["mean_top_decile_score_capital_share"],
                              "gross_pnl_minus_net_pnl_ntd": sum(pnl.values()) - f(y, "portfolio_pnl_ntd")})

comparisons = []
for year in YEARS:
    leader = max(all_code["DSM_K1"][year], key=all_code["DSM_K1"][year].get)
    for other in ("DSM_K3", "DSM_K5"):
        a, b = all_code["DSM_K1"][year], all_code[other][year]
        all_symbols = set(a) | set(b)
        leader_delta = a.get(leader, 0) - b.get(leader, 0)
        gross_delta = sum(a.values()) - sum(b.values())
        comparisons.append({"year": year, "comparison": "DSM_K1_MINUS_" + other,
                            "K1_top_code": leader,
                            "K1_top_code_pnl_delta_ntd": leader_delta,
                            "all_code_gross_pnl_delta_ntd": gross_delta,
                            "top_code_share_of_gross_delta": leader_delta / gross_delta if gross_delta else "",
                            "other_code_gross_pnl_delta_ntd": gross_delta - leader_delta,
                            "common_code_count": len(set(a) & set(b)),
                            "K1_only_code_count": len(set(a) - set(b)),
                            "other_only_code_count": len(set(b) - set(a)),
                            "common_code_gross_pnl_delta_ntd": sum(a.get(c, 0) - b.get(c, 0) for c in set(a) & set(b)),
                            "unique_code_gross_pnl_delta_ntd": sum(a.get(c, 0) - b.get(c, 0) for c in all_symbols - (set(a) & set(b))),
                            "annual_return_delta_pp": 100 * (f(all_yearly["DSM_K1"][year], "yearly_return") - f(all_yearly[other][year], "yearly_return")),
                            "transaction_cost_delta_ntd": f(all_yearly["DSM_K1"][year], "transaction_cost_ntd") - f(all_yearly[other][year], "transaction_cost_ntd")})

write_csv("concentration_annual_curve.csv", annual, list(annual[0]))
write_csv("concentration_daily_curve.csv", curves, list(curves[0]))
write_csv("concentration_code_attribution.csv", contrib, list(contrib[0]))
write_csv("concentration_event_diagnostics.csv", event_diag, list(event_diag[0]))
write_csv("concentration_year_summary.csv", concentration, list(concentration[0]))
write_csv("concentration_cross_k_decomposition.csv", comparisons, list(comparisons[0]))
write_csv("concentration_same_chain_exclusion.csv", summary, list(summary[0]))

reference = [r for r in read_csv(SOURCE / "incumbent_year_comparison.csv") if r["candidate_id"] != "DSM_K1"]
write_csv("concentration_fixed_reference.csv", reference, list(reference[0]))
json_summary = {"source": str(SOURCE.relative_to(ROOT)), "years": "2017-2025 only",
                "candidate_coverage": list(CANDIDATES),
                "missing_K2_K4": "No K2/K4 replay in the fixed prior terminal; K1/K3/K5 is not a smooth capacity-response estimate.",
                "pnl_semantics": "code captured_price_pnl is gross annual close-mark price attribution; transaction costs and cash accounting remain portfolio-level. Events show target changes, not realized trade PnL.",
                "taxonomy": "No PIT industry taxonomy joined. Same-code recurrence is the only cluster proxy; no sector claim.",
                "reference_limitation": "Fixed V4 and prior A10 have year returns in incumbent_year_comparison.csv for 2019/2020/2021/2024/2025 only. Prior A10 fails this terminal's strict total-action comparability.",
                "summary": summary, "year_concentration": concentration,
                "cross_k_decomposition": comparisons}
(DEST / "concentration_diagnostics.json").write_text(json.dumps(json_summary, ensure_ascii=False, indent=2), encoding="utf-8")
