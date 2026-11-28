"""Rebuild the 002 AAA recovery evidence from local public macro extracts."""
from collections import Counter
import csv
from datetime import date, datetime, time
from decimal import Decimal
import gzip
from hashlib import sha1, sha256
from io import StringIO
import json
from pathlib import Path

from CODE.research.job4_rotation_replay import G_PATH
from CODE.tw_g.job5_aaa_recovery_signal import (
    END, TAIPEI, asof_pair, compare_targets, load_public_csv, observe_pair, taipei_preopen, us_close,
)

TASK = "JOB5-GIM-RECOVERY-SIGNAL-AAA-PK-20261129"
INPUT = "5b3ce522330d03ff338b24c4e914d922b69aacfb"
ROOT = Path(__file__).resolve().parents[3]
LOCAL = ROOT / "DATA/local/job5-aaa-recovery"
OUT = Path(__file__).resolve().parent
PRIOR = ROOT / "RESULTS/JOB5-J52-WIN-DRAWDOWN-HANDOFF-20261122/EVIDENCE/comparison.json"
LONGRUN = ROOT / "RESULTS/JOB5-ROADMAP-LONGRUN-SPEC-20261123/EVIDENCE"
G_FREEZE = ROOT / "RESULTS/JOB5-G-TWO-LEVEL-CRISIS-20261122/EVIDENCE/frozen.json"
BASIS = {"daaa": "DAAA", "ice": "BAMLC0A1CAAAEY"}
START = date(2017, 1, 1)


def read_json(path):
    return json.loads(path.read_bytes())


def hash256(path):
    return sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8", newline="\n")


def macro_sources():
    paths = {"sp500": LOCAL / "SP500.csv"}
    for basis, series in BASIS.items():
        paths[basis + "_current"] = LOCAL / (series + ".csv")
        paths[basis + "_initial"] = LOCAL / (series + "-initial.csv")
    feeds = {}
    for label, path in paths.items():
        is_initial = label.endswith("_initial")
        series = "SP500" if label == "sp500" else BASIS[label.split("_")[0]]
        feeds[label] = load_public_csv(path, series, first_release=is_initial)
    return feeds, {label: hash256(path) for label, path in paths.items()}


def scan(feed, closes):
    dates = sorted(closes)
    pairs = [observe_pair(pair, closes, feed) for pair in zip(dates, dates[1:]) if pair[1] >= START]
    observed = [(day, closes[day].value * feed[day].value / 4000)
                for day in dates if day >= START and day in feed]
    missing = [day.isoformat() for day in dates if day >= START and day not in feed]
    date_min, ratio_min = min(observed, key=lambda item: item[1])
    return dict(matched_close_observations=len(observed), missing_close_observations=len(missing),
                coverage_first=observed[0][0].isoformat(), coverage_last=observed[-1][0].isoformat(),
                missing_dates=missing, date_of_minimum=date_min.isoformat(), minimum_ratio=str(ratio_min),
                observed_ratios_at_or_below_one=sum(value <= 1 for _, value in observed),
                consecutive_us_pair_counts=dict(Counter(p.signal for p in pairs)),
                incomplete_pairs_excluded_by_other_known_day=sum(
                    p.signal == "UNKNOWN" and p.blocked_by_known_value for p in pairs),
                incomplete_pairs_still_logically_open=sum(
                    p.signal == "UNKNOWN" and not p.blocked_by_known_value for p in pairs),
                annual_matched=dict(Counter(str(day.year) for day, _ in observed)),
                us_first_release_lag_days=dict(sorted(Counter(
                    str((feed[day].available_at.date() - day).days - 1) for day, _ in observed).items())))


def revision_bound(closes):
    path = LOCAL / "DAAA-all-real-time.csv"
    observations = read_csv(path)
    values = {(date.fromisoformat(row["period_start_date"]), Decimal(row["DAAA"]))
              for row in observations if row["DAAA"] not in {"", "."}}
    joined = [(day, value * closes[day].value / 4000)
              for day, value in values if day >= START and day in closes]
    day, min_value = min(joined, key=lambda row: row[1])
    return dict(file_sha256=hash256(path), distinct_date_value_records=len(joined),
                source_date_count=len({day for day, _ in joined}),
                minimum_ratio=str(min_value), date_of_minimum=str(day),
                observations_at_or_below_one=sum(value <= 1 for _, value in joined))


def control():
    raw = (ROOT / G_PATH).read_bytes().replace(b"\r\n", b"\n")
    oid = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert oid == read_json(G_FREEZE)["source_g_git_blob"]
    g_rows = read_csv(ROOT / G_PATH)
    assert len(g_rows) == 2194
    dates = [date.fromisoformat(row["decision_date"]) for row in g_rows]
    assert dates == sorted(set(dates)) and dates[0] == date(2017, 1, 3) and dates[-1] == END
    handoff = read_json(PRIOR)["accounts"]
    benchmark = read_json(LONGRUN / "benchmark-comparison.json")
    risk_names = ("v5", "risk_cap_only", "fixed_on_check")
    accounts = {}
    for name in risk_names:
        record = handoff[name]
        path = ROOT / record["ledger"]
        assert hash256(path) == record["ledger_sha256"]
        with gzip.open(path, "rt", encoding="utf-8") as file:
            saved = json.load(file)
        ledger = saved["ledger"]
        assert [r["date"] for r in ledger] == [d.isoformat() for d in dates]
        assert ledger[0]["nav"] == 1_000_000 and len(saved["carries"]) == 8
        assert all(r["exact_wallet_state_preserved"] and r["cash_injections"] == 0
                   for r in saved["carries"])
        assert all(r["g_cap"] == float(g["current_cap"] or 0)
                   for r, g in zip(ledger[1:], g_rows[:-1], strict=True))
        assert all(a["execution_date"] > dates[0].isoformat() for a in saved["actions"])
        accounts[name] = dict(path=record["ledger"], sha256=record["ledger_sha256"],
                              exact_native_prior_close_cap_matches=len(dates) - 1,
                              full=record["full"], carried_2022_2025=record["verification"],
                              annual=benchmark["relative"][name]["modeled_cash_reinvestment"],
                              same_wallet_boundaries=len(saved["carries"]))
    bench = [r for r in read_csv(LONGRUN / "benchmark-daily.csv") if r["arm"] == "reinvest_1pct_ohlc"]
    assert [r["date"] for r in bench] == [d.isoformat() for d in dates]
    carried = [float(r["nav"]) for r in bench if r["date"] >= "2021-12-30"]
    peak = carried[0]
    mdd = 0
    for nav in carried:
        peak = max(nav, peak)
        mdd = min(mdd, nav / peak - 1)
    bench_summary = dict(full=benchmark["accounts"]["reinvest_1pct_ohlc"],
                         carries=dict(first_mark="2021-12-30", first_open="2022-01-03",
                                      start_nav=carried[0], terminal_nav=carried[-1],
                                      terminal_multiple=carried[-1] / carried[0], mdd=mdd,
                                      cagr=(carried[-1] / carried[0]) ** (1 / 4) - 1),
                         source="RESULTS/JOB5-ROADMAP-LONGRUN-SPEC-20261123/EVIDENCE/benchmark-daily.csv",
                         sha256_utf8_lf=sha256((LONGRUN / "benchmark-daily.csv").read_bytes()
                                              .replace(b"\r\n", b"\n")).hexdigest())
    return g_rows, dates, dict(g_git_blob=oid, accounts=accounts, benchmark_0050=bench_summary)


def audit_days(g_rows, days, feeds):
    closes = feeds["sp500"]
    sessions = [us_close(day) for day in sorted(closes)]
    research_feeds = {k: v for k, v in feeds.items() if k != "sp500"}
    clocks = [
        (label + f"_lag{lag}", tape, lag, False)
        for label, tape in research_feeds.items() for lag in (0, 1, 2)
    ]
    clocks.extend((label + "_previous_tw_close", tape, 0, True)
                  for label, tape in research_feeds.items() if label.endswith("_initial"))
    counters = {label: Counter() for label, _, _, _ in clocks}
    rows = []
    for i, day in enumerate(days):
        prior_day = days[i-1] if i else day
        g = g_rows[i-1] if i else None
        state = g["g_state"] if g else "INITIAL_CASH"
        r2 = {"False": False, "True": True, "": None}[g["recovery_wave_2"]] if g else None
        cap = Decimal(g["current_cap"]) if g and g["current_cap"] else None
        base = dict(execution_date=day.isoformat(), native_decision_date=prior_day.isoformat() if g else "",
                    native_g_state=state, native_r2_marker="UNKNOWN" if r2 is None else r2,
                    native_input_cap=str(cap) if cap is not None else "",
                    native_effective_g_input_cap=str(cap or Decimal(0)),
                    tw_preopen=taipei_preopen(day).isoformat())
        for label, tape, lag, previous_close in clocks:
            cutoff = (datetime.combine(prior_day, time(13, 30), TAIPEI) if previous_close
                      else taipei_preopen(day))
            observed = asof_pair(sessions, closes, tape, cutoff, session_delay=lag)
            us_pair = [d.isoformat() for d in observed.days] if observed else ["", ""]
            signal = observed.signal if observed else "UNKNOWN"
            known_blocks = observed.blocked_by_known_value if observed else False
            routes = (compare_targets(state, cap, r2, signal) if g
                      else ("INITIAL_CASH", "INITIAL_CASH", "INITIAL_CASH", "NO_OPEN_REPLAY"))
            counts = counters[label]
            if g:
                counts[signal] += 1
                counts[routes[3]] += 1
                counts["target_route_diff"] += len(set(routes[:3])) > 1
                counts["unknown_excluded_by_known_threshold"] += signal == "UNKNOWN" and known_blocks
            base.update({f"{label}_us1": us_pair[0], f"{label}_us2": us_pair[1],
                         f"{label}_signal": signal, f"{label}_partial_excludes": known_blocks,
                         f"{label}_g0": routes[0], f"{label}_g1": routes[1], f"{label}_g2": routes[2],
                         f"{label}_reason": routes[3]})
        rows.append(base)
    return rows, counters


def windows(rows):
    result = []
    for name, lo, hi in [
        ("2018_Q4", "2018-10-01", "2018-12-31"),
        ("COVID_2020", "2020-02-20", "2020-04-30"),
        ("2022_BEAR", "2022-01-03", "2022-10-31"),
        ("AUG_2024", "2024-07-29", "2024-08-23"),
        ("APR_2025", "2025-04-01", "2025-04-30"),
    ]:
        selected = [r for r in rows if lo <= r["execution_date"] <= hi]
        result.append(dict(label=name, first=lo, last=hi, opens=len(selected),
                           g_states=dict(Counter(r["native_g_state"] for r in selected)),
                           operative_r2=sum(r["native_input_cap"] == "0.65" for r in selected),
                           daaa_same_close=dict(Counter(r["daaa_current_lag0_signal"] for r in selected)),
                           ice_same_close=dict(Counter(r["ice_current_lag0_signal"] for r in selected))))
    return result


def main():
    feeds, macro_hashes = macro_sources()
    closes = feeds["sp500"]
    sources = {key: scan(feed, closes) for key, feed in feeds.items() if key != "sp500"}
    for key in sources:
        if key.endswith("_current"):
            sources[key].pop("us_first_release_lag_days")
    revision = revision_bound(closes)
    g, dates, controls = control()
    daily, scenarios = audit_days(g, dates, feeds)
    # This exact experiment has no intervenable day. Refuse reusing accounts
    # if replacement or early-trigger routes begin to differ in any scenario.
    assert all(c["TRUE"] == 0 and c["target_route_diff"] == 0 for c in scenarios.values())
    assert all(x["consecutive_us_pair_counts"].get("TRUE", 0) == 0 for x in sources.values())
    assert revision["observations_at_or_below_one"] == 0
    csv_buffer = StringIO(newline="")
    writer = csv.DictWriter(csv_buffer, fieldnames=list(daily[0]))
    writer.writeheader()
    writer.writerows(daily)
    path = OUT / "daily-decisions.csv.gz"
    path.write_bytes(gzip.compress(csv_buffer.getvalue().encode("utf-8"), mtime=0))
    archived = {}
    for name, value in read_json(LOCAL / "initial-provenance.json").items():
        if name == "DAAA":
            archived["daaa_initial"] = value
    archived["ice_initial"] = read_json(LOCAL / "ice-initial-provenance.json")[BASIS["ice"]]
    archived["daaa_real_time"] = read_json(LOCAL / "all-real-time-provenance.json")[BASIS["daaa"]]
    summary = dict(task=TASK, fixed_input=INPUT, cutoff=str(END), native_open_comparisons=len(daily)-1,
                   us_session_counts=dict(Counter(str(d.year) for d in closes if d >= START)),
                   current_vs_initial_revised={basis: sum(
                       feeds[basis+"_current"][d].value != feeds[basis+"_initial"][d].value
                       for d in closes.keys() & feeds[basis+"_current"].keys() & feeds[basis+"_initial"].keys()
                       if d >= START) for basis in BASIS},
                   source_hashes=macro_hashes, raw_archive_batches=archived, coverage=sources,
                   daaa_real_time_bound=revision, scenarios=scenarios,
                   original_marker_all_closes=dict(Counter(r["recovery_wave_2"] or "UNKNOWN" for r in g)),
                   original_marker_matched_opens=dict(Counter(r["recovery_wave_2"] or "UNKNOWN" for r in g[:-1])),
                   archived_g_caps=dict(Counter(r["current_cap"] or "UNKNOWN" for r in g)),
                   observed_r2_funded_opens=0, actual_aaa_signals=0, blocked_positive_aaa=0,
                   event_delay=None, event_open_exposure=None, increase_trade_notional=0,
                   forward_20_40=None, missed_upside=None, false_restart=None, subsequent_de_risk=None,
                   crisis_diagnostics=windows(daily), archive_controls=controls,
                   equivalence_scope="Observed and conservative no-trigger paths against the deployed archive.",
                   formal_recovery_disposition="INSUFFICIENT_EVIDENCE_ORIGINAL_RECOVERY_INPUT_NOT_MATERIALIZED",
                   ice_full_window_disposition="UNKNOWN_NO_LAWFUL_PRE_2023_11_28_PUBLIC_SERIES_ON_THIS_ROUTE",
                   daily_evidence_sha256=hash256(path))
    write_json(OUT / "comparison.json", summary)
    print("PASS", len(daily)-1, "prior-close/native decisions", len(scenarios), "clock/source scenarios",
          sum(c["target_route_diff"] for c in scenarios.values()), "target deltas")


if __name__ == "__main__":
    main()
