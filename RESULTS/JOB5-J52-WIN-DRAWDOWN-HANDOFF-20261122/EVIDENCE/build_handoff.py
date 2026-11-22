"""Reassemble the pinned 2017–2025 evidence. This script never simulates an order."""

import csv
import gzip
import hashlib
import json
from collections import Counter
from math import fsum, isclose
from pathlib import Path
from statistics import mean
from subprocess import check_output
import sys

ROOT = Path(__file__).resolve().parents[3]
OUTPUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from CODE.job5.exit_recovery_bound import episode_metrics
from CODE.job5.replay_v5_preopen_35bps import PREP, REFERENCE, calendars
from CODE.research.job4_rotation_metrics import _benchmark

SNAPSHOT = "08f92f94ff5ba938e5ab7e02f62d70ccf74de95d"
FIRST, LAST, SPLIT = "2017-01-03", "2025-12-31", "2022-01-01"
NATIVE = "JOB5-BALANCED-CAGR50-WIN60-20261119"
EXIT = "JOB5-HIGH-WIN-EXIT-GATE-20261120"
EXPOSURE = "JOB5-WIN-DRAWDOWN-ENTRY-EXPOSURE-20261121"
RANK = "JOB5-DRAWDOWN-ENTRY-RANKING-20261121"
CRISIS = "JOB5-G-TWO-LEVEL-CRISIS-20261122"
G_ACCEPT = "JOB5-G-FINAL-ACCEPTANCE-20261122"
ATTR = "JOB5-V5-BENCHMARK-GAP-ATTRIBUTION-20261120"
ARCH = "JOB5-J52-ARCHITECTURE-JEV-COMPLETION-REVIEW-20261109"

PREDECESSORS = {
    NATIVE: "fbcd205f", EXIT: "918c67dd", EXPOSURE: "c453bf07",
    RANK: "b72dc160", CRISIS: "8236318f", G_ACCEPT: "472a452b",
    ATTR: "e9882fcf", ARCH: "050e81bb",
}


def evidence(task, name):
    return f"RESULTS/{task}/EVIDENCE/{name}"


class Sources:
    def __init__(self):
        self.pins = {}

    def get(self, path, expected=None):
        raw = check_output(["git", "show", f"{SNAPSHOT}:{path}"], cwd=ROOT)
        sha = hashlib.sha256(raw).hexdigest()
        pin = {"sha256_git_bytes": sha, "bytes": len(raw)}
        if expected is not None and sha != expected:
            assert Path(path).suffix in (".csv", ".json", ".md"), (path, expected, sha)
            crlf = raw.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            assert hashlib.sha256(crlf).hexdigest() == expected, (path, expected, sha)
            pin["prior_sha256_windows_crlf"] = expected
        self.pins[path] = pin
        return raw

    def read(self, path, expected=None):
        raw = self.get(path, expected)
        return json.loads(gzip.decompress(raw) if path.endswith(".gz") else raw)

    def indexed(self, task, name):
        index = self.read(evidence(task, "artifact-index.json"))["files"]
        path = evidence(task, name)
        return self.read(path, index.get(path, index.get(name))["sha256"])


def same(left, right):
    assert isclose(float(left), float(right), abs_tol=1e-10, rel_tol=1e-12), (left, right)


def drawdown(rows):
    peak = trough = high = 0
    depth = 0.0
    for i, row in enumerate(rows):
        if row["nav"] > rows[high]["nav"]:
            high = i
        current = row["nav"] / rows[high]["nav"] - 1
        if current < depth:
            peak, trough, depth = high, i, current
    recovered = next((i for i in range(trough + 1, len(rows))
                      if rows[i]["nav"] >= rows[peak]["nav"]), None)
    tail = recovered if recovered is not None else len(rows) - 1
    return {
        "mdd": depth, "peak": rows[peak]["date"], "trough": rows[trough]["date"],
        "recovery": rows[recovered]["date"] if recovered is not None else None,
        "sessions_from_peak_to_trough": trough - peak,
        "sessions_from_trough_to_recovery_or_archive_end": tail - trough,
        "recovery_status": "RECOVERED" if recovered is not None else "RIGHT_CENSORED_AT_ARCHIVE_END",
    }


def nav_path(rows, years):
    multiple = rows[-1]["nav"] / rows[0]["nav"]
    return {**drawdown(rows), "cagr": multiple ** (1 / years) - 1,
            "terminal_multiple": multiple, "terminal_nav": rows[-1]["nav"]}


def annual(rows, market):
    outputs = {}
    start, market_start = rows[0]["nav"], market[0]["nav"]
    for i, row in enumerate(rows):
        if i + 1 < len(rows) and rows[i + 1]["date"][:4] == row["date"][:4]:
            continue
        v5 = row["nav"] / start - 1
        tr = market[i]["nav"] / market_start - 1
        outputs[row["date"][:4]] = dict(last=row["date"], return_fraction=v5,
                                      benchmark_fraction=tr, gap_pp=100 * (v5 - tr),
                                      strict_win=v5 > tr)
        start, market_start = row["nav"], market[i]["nav"]
    return outputs


def validate_closed(part):
    wins, completed, unknown = (part[name] for name in ("wins", "completed", "unknown"))
    assert wins + unknown + part["losses"] + part["ties"] == completed
    same(part["lower"], wins / completed)
    same(part["upper"], (wins + unknown) / completed)
    return {k: part[k] for k in ("lower", "upper", "wins", "completed", "unknown", "losses", "ties")}


def execution(data, rows, cutoff, maturity):
    buys = [order for order in data["orders"] if order["date"] >= cutoff]
    trades = [fill for fill in data["actions"] if fill["execution_date"] >= cutoff]
    implicit_exits = [fill for fill in trades if fill.get("direction") is None]
    assert all(fill["reason"] == "EXIT" and fill["quantity"] > 0
               and "realized_pnl" in fill for fill in implicit_exits)
    ticket_status = Counter(order["status"] for order in buys)
    sides = Counter(fill.get("direction") or "SELL" for fill in trades)
    assert set(sides) <= {"BUY", "SELL"}
    assert all(abs(fill["fees"] - fill["notional"] * .0035) < 1e-7 for fill in trades)
    assert sum(order["filled_qty"] > 0 for order in buys) == sides["BUY"]
    assert all(order["due"] == maturity[order["date"]] for order in buys)
    by_day = Counter(fill["execution_date"] for fill in trades)
    fees = fsum(fill["fees"] for fill in trades)
    same(fees, fsum(row["fees"] for row in rows))
    gross = fsum(fill["notional"] for fill in trades)
    return dict(
        recorded_buy_decisions=len(buys), recorded_buy_status=ticket_status,
        modeled_buy_fill_records=sides["BUY"], modeled_sell_fill_records=sides["SELL"],
        modeled_legacy_exit_lot_records=len(implicit_exits),
        modeled_sell_code_days=len({(fill["code"], fill["execution_date"])
                                    for fill in trades if fill.get("direction") != "BUY"}),
        execution_sessions=len(by_day), execution_session_fraction=len(by_day) / len(rows),
        max_combined_fill_records_per_session=max(by_day.values()),
        sell_submitted_without_fill="UNKNOWN", formal_all_submitted_tickets="UNKNOWN",
        gross_filled_ntd=gross, gross_filled_to_mean_nav=gross / mean(row["nav"] for row in rows),
        fees_ntd=fees, mean_stock_and_claim_fraction=mean(
            (row["stocks"] + float(row["stock_claim"])) / row["nav"] for row in rows),
        mean_confirmed_preopen_power_fraction=mean(
            float(row["funding"]["confirmed_power"]) / row["nav"] for row in rows),
    )


def specs(src, bridge):
    frontier = src.indexed(NATIVE, "frontier.json")
    early = src.indexed(EXIT, "comparison.json")
    exposure = src.indexed(EXPOSURE, "comparison.json")
    ranking = src.indexed(RANK, "comparison.json")
    g_path = src.read(evidence(CRISIS, "historical-comparison.json"))
    strict = src.read(evidence(CRISIS, "strict-comparison.json"))
    index_path = evidence(EXPOSURE, "artifact-index.json")
    archived = src.read(index_path)["files"]
    gate_path = evidence(EXIT, "artifact-index.json")
    early_index = src.read(gate_path)["files"]
    assert early["accounts"]["fixed_off"]["full"]["episodes"]["completed"] == 2173
    assert ranking["baseline_source_sha256"][evidence(EXPOSURE, "risk_cap_only-ledger.json.gz")] == g_path["source_pins"]["risk_cap_only-ledger.json.gz"]
    assert g_path["source_pins"]["fixed_on_check-ledger.json.gz"] == archived[evidence(EXPOSURE, "fixed_on_check-ledger.json.gz")]["sha256"]
    assert ranking["accounts"]["g_only"]["full"]["episodes"] == exposure["accounts"]["risk_cap_only"]["full"]["episodes"]
    native = frontier["native_reproduction"]
    source = bridge["source_accounts"]["v5"]
    assert native["reconstructed_from"] == Path(source["path"]).name.removesuffix("-ledger.json.gz")
    sources = [
        ("v5", "native_g", None, source["path"], source["sha256"], None),
        ("fixed_off", "native_g", "fixed_on_check", bridge["source_accounts"]["joint"]["path"],
         bridge["source_accounts"]["joint"]["sha256"], early["accounts"]["fixed_off"]),
    ]
    for arm, name in (("conditional", "conditional"), ("partial", "partial")):
        path = evidence(EXIT, name + "-ledger.json.gz")
        sources.append((arm, "native_g_early_exit", "fixed_on_check", path,
                        early_index[path]["sha256"], early["accounts"][arm]))
    for arm, family in (("fixed_on_check", "native_g_early_exit"), ("entry_only", "native_g_early_exit"),
                        ("risk_cap_only", "g_reduction_research"), ("joint", "g_reduction_research"),
                        ("matched_fixed_cap", "g_reduction_research")):
        path = evidence(EXPOSURE, arm + "-ledger.json.gz")
        sources.append((arm, family, None if arm == "fixed_on_check" else "fixed_on_check", path,
                        archived[path]["sha256"], exposure["accounts"][arm]))
    sources += [
        ("ranking", "g_reduction_research", "risk_cap_only", evidence(RANK, "ranking-ledger.json.gz"),
         ranking["ledger_sha256"], ranking["accounts"]["ranking"]),
        ("two_level_crisis", "g_replacement_rejected", "risk_cap_only", evidence(CRISIS, "two-level-ledger.json.gz"),
         g_path["ledger_sha256"], g_path["accounts"]["two_level_crisis"]),
    ]
    for arm in ("strict_red_only", "strict_two_level"):
        sources.append((arm, "g_replacement_rejected", None if arm == "strict_red_only" else "strict_red_only",
                        evidence(CRISIS, arm + "-ledger.json.gz"), strict["ledger_sha256"][arm], strict["accounts"][arm]))
    return sources, native


def main():
    src = Sources()
    attribution_index = src.indexed(ATTR, "data-index.json")
    assert attribution_index["uses_2026_outcomes"] is False
    for file, digest in attribution_index["benchmark_files"].items():
        src.get(file, digest)
    archive = src.indexed(ATTR, "annual-bridge.json")
    paired = src.indexed(ATTR, "paired-gap.json")
    source_jev = src.indexed(ARCH, "jev-review-receipt.json")
    assert source_jev["service_requests"] == 0 and source_jev["transport_status"] == "NOT_ATTEMPTED"
    arms, native = specs(src, attribution_index)

    authoritative_dates, settlement_days = calendars(ROOT)
    reference = src.read(REFERENCE.as_posix())
    calendar_ref, = [entry for entry in reference["artifacts"] if entry["path"].endswith("/daily.csv.gz")]
    src.get(calendar_ref["path"], calendar_ref["sha256"])
    src.get(Path(PREP).as_posix())
    maturity = dict(zip(settlement_days[:-2], settlement_days[2:], strict=True))
    account_rows = {}
    benchmark = None
    for arm, family, comparator, path, sha, summary in arms:
        data = src.read(path, sha)
        rows = data["ledger"]
        dates = [row["date"] for row in rows]
        assert len(rows) == 2194 and dates == authoritative_dates == sorted(set(dates)) and dates[0] == FIRST and dates[-1] == LAST
        assert rows[0]["nav"] == 1_000_000 and len(data["carries"]) == 8
        assert all(carry["exact_wallet_state_preserved"] and carry["cash_injections"] == 0 for carry in data["carries"])
        caps = [row["g_cap"] for row in rows]
        if benchmark is None:
            base_dates, base_caps = dates, caps
            frame = _benchmark(ROOT, dates)
            benchmark = [dict(date=d, nav=float(n)) for d, n in zip(dates, frame.normalized_nav, strict=True)]
            benchmark_end_year = annual(benchmark, benchmark)
            split = next(i for i, day in enumerate(dates) if day >= SPLIT)
            assert sum(frame.is_suspension_carry) == 5
        else:
            assert dates == base_dates
            if arm not in ("strict_red_only", "strict_two_level"):
                assert caps == base_caps, arm

        if summary is None:
            episodes = src.indexed(NATIVE, "weak_market_entry_top20-episodes.json.gz")
            early_stats = episode_metrics([ep for ep in episodes["closed"] if ep["first"] >= SPLIT])
            for k in ("wins", "losses", "ties", "unknown", "completed", "lower", "upper"):
                same(episode_metrics(episodes["closed"])[k], native["closed_holdings"][k])
            summary = {"full": {"path": native["performance"], "episodes": native["closed_holdings"]},
                       "verification": {"episodes": early_stats}, "terminal_open":len(episodes["open"]),
                       "boundary_carried":episode_metrics([ep for ep in episodes["closed"] if ep["first"] < SPLIT <= ep["last"]]),
                       "accounting":native["execution"]}

        assert summary["accounting"]["audit"] == "PASS"
        assert summary["accounting"]["maximum_held_names"] <= 15
        assert summary["accounting"]["cap_exceedance_at_open_days"] == 0
        record = dict(family=family, comparator=comparator, ledger=path, ledger_sha256=sha,
                      terminal_open=summary["terminal_open"],
                      cross_boundary=validate_closed(summary["boundary_carried"]),
                      annual=annual(rows, benchmark))
        for window, first, count, cutoff in (("full", 0, 9, FIRST), ("verification", split - 1, 4, SPLIT)):
            metrics = nav_path(rows[first:], count)
            archived = summary[window].get("path", {})
            for key in ("cagr", "mdd", "terminal_multiple"):
                if key in archived:
                    same(metrics[key], archived[key])
            win = validate_closed(summary[window]["episodes"])
            coverage = execution(data, rows[0 if window == "full" else split:], cutoff, maturity)
            period_annual = [a["strict_win"] for y, a in record["annual"].items() if window == "full" or y >= "2022"]
            record[window] = dict(**metrics, closed=win, execution=coverage,
                                  annual_wins=sum(period_annual), annual_years=len(period_annual))
        for y, old in summary["full"]["path"]["annual_or_partial"].items():
            same(old["return"], record["annual"][y]["return_fraction"])
            same(old["0050_return"], record["annual"][y]["benchmark_fraction"])
        a = record["full"]
        record["modeled_spec"] = {
            "cagr_gt_50": a["cagr"] > .50, "closed_win_lower_ge_60": a["closed"]["lower"] >= .60,
            "strict_annual_wins_9_of_9": a["annual_wins"] == 9,
            "beats_aligned_index_cagr_and_terminal": a["terminal_multiple"] > benchmark[-1]["nav"],
            "execution_matched_0050_account": "UNKNOWN",
        }
        record["annual_years_not_won"] = [y for y, a in record["annual"].items() if not a["strict_win"]]
        account_rows[arm] = record

    assert all(not (a["modeled_spec"]["cagr_gt_50"] and a["modeled_spec"]["closed_win_lower_ge_60"])
               for a in account_rows.values())
    assert all(row["comparator"] in account_rows or row["comparator"] is None
               for row in account_rows.values())
    assert not ranking_gate(src)
    v5, joint = archive["v5"]["2019"], archive["joint"]["2019"]
    for entry, arm in ((v5, "v5"), (joint, "fixed_off")):
        same(entry["strategy"], account_rows[arm]["annual"]["2019"]["return_fraction"])
        same(entry["benchmark"], benchmark_end_year["2019"]["return_fraction"])
        for effects in entry["effects"].values():
            same(fsum(effects.values()), entry["gap"])
    same(paired["2019"]["gap"], joint["strategy"] - v5["strategy"])

    bindings = {}
    for task, rev in PREDECESSORS.items():
        terminal = check_output(["git", "rev-parse", rev], cwd=ROOT, text=True).strip()
        path = f"RESULTS/{task}/TASK.md"
        content = check_output(["git", "show", f"{terminal}:{path}"], cwd=ROOT).decode()
        fields = dict(line.split(": ", 1) for line in content.split("\n\n", 1)[0].splitlines() if ": " in line)
        assert fields["status"] == "COMPLETE" and fields["writer_stopped"] == "true"
        bindings[task] = dict(terminal=terminal, source_sha=fields["completion_sha"], ci_run=fields["source_ci_run"])
    src.get("CENTRAL/SPEC.md")
    src.get(f"RESULTS/{G_ACCEPT}/REPORT.md")
    benchmark_summary = dict(full=nav_path(benchmark, 9), verification=nav_path(benchmark[split - 1:], 4),
                             annual={y: a["return_fraction"] for y, a in benchmark_end_year.items()},
                             identity="Aligned 0050 gross reinvested total-return index, five suspension carries.",
                             executable_same_terms_wallet="UNKNOWN")
    bundle = dict(snapshot=SNAPSHOT, sessions=len(benchmark), years=list(benchmark_end_year), split=dates[split],
                  uses_2026_outcomes=False, side_fee_bps=35, funding="Confirmed preopen T+2; study fills.",
                  prior_receipts=bindings, source_pins=src.pins, accounts=account_rows, benchmark=benchmark_summary,
                  attribution_2019=dict(v5=v5, combined=joint, paired=paired["2019"]),
                  prior_jev={k: source_jev[k] for k in ("state", "transport_status", "service_requests",
                  "outbound_data_sent", "fallback_disposition", "failure_class")})
    (OUTPUT / "comparison.json").write_text(json.dumps(bundle, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
                                           encoding="utf-8", newline="\n")
    with (OUTPUT / "annual-vs-0050.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["account", "year", "last", "return_fraction", "0050_return_fraction", "gap_pp", "strict_win"])
        for arm, record in account_rows.items():
            for year, row in record["annual"].items():
                writer.writerow([arm, year, row["last"], row["return_fraction"], row["benchmark_fraction"],
                                 row["gap_pp"], row["strict_win"]])
    print(f"Verified {len(arms)} archived accounts, {len(benchmark)} sessions and {len(src.pins)} source paths")


def ranking_gate(src):
    return src.indexed(RANK, "comparison.json")["gate"]["passes_both"]


if __name__ == "__main__":
    main()
