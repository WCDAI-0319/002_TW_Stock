"""Replay the retained V5 research inputs with preopen orders and two T+2 cash modes."""

import argparse
from collections import Counter
from decimal import Decimal
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.job5.audit_2018_v5_funding import SPEC
from CODE.job5.execution import ExecutionPolicy
from CODE.job5.prepare_2018_comparison_inputs import require
from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, REFERENCE, digest, read, verify_bindings
from CODE.job5.run_2018_common_ledger_pilot import PREP, build_calendar, market_actions
from CODE.job5.v5_preopen_execution import InputGap, PreopenBook, START
from CODE.research.job4_opportunity_book import load_book
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_metrics import _benchmark
from CODE.research.job4_rotation_replay import BINDING_PATH, FEATURE_FIELDS, G_PATH, verified_sources
from tools.job_authority import markdown_contract


OUT = Path("DATA/local/job5-v5-35bps-t2-preopen")
LEGACY = Path("DATA/local/job5-v5-35bps-dynamic-replay/legacy-replay.json")
LEGACY_SUMMARY = Path("RESULTS/JOB5-V5-35BPS-DYNAMIC-REPLAY-20261109/EVIDENCE/dynamic-replay-summary.json")
Q1 = "2017-03-31"
WITNESSES = {"2017-03-14", "2017-03-15", "2017-03-16", "2017-03-17"}
TERMS = Path("RESULTS/JOB5-V5-35BPS-T2-PREOPEN-REPLAY-20261109/EVIDENCE/admitted-cash-rights.json")
QUOTES = ["open", "high", "low", "close", "volume"]
MODELS = ("confirmed_preopen", "settled_cash")


def write(path, value):
    def encode(obj):
        if isinstance(obj, Decimal):
            return str(obj)
        if isinstance(obj, np.generic):
            return obj.item()
        raise TypeError(type(obj))
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=True,
                               allow_nan=False, default=encode) + "\n", encoding="utf8", newline="\n")
    return digest(path)


def calendars(repo):
    archive = read(repo / REFERENCE)
    ref, = [item for item in archive["artifacts"] if item["path"].endswith("/daily.csv.gz")]
    path = repo / ref["path"]
    require(digest(path) == ref["sha256"], "retained V5 calendar artifact differs")
    data = pd.read_csv(path, usecols=["cell", "cost_bps", "date"])
    dates = data.loc[data.cell.eq(IDENTITY) & data.cost_bps.eq(10), "date"].tolist()
    require(len(dates) == 2194 and dates[0] == "2017-01-03" and dates[-1] == "2025-12-31",
            "retained V5 session clock differs")
    return dates, build_calendar(dates, read(repo / PREP)["settlement_calendar"])


def frames(repo, dates, *, first_index=0):
    g = pd.read_csv(repo / G_PATH, usecols=["decision_date", "g_state", "current_cap"], dtype={"decision_date": str})
    require(g.decision_date.is_unique, "source G clock not unique")
    g = g.set_index("decision_date")
    seen = 0
    for year in range(2017, 2026):
        for date, frame in load_book(repo, year).groupby("date", sort=True):
            day = date.date().isoformat()
            if seen < first_index:
                seen += 1
                continue
            require(seen < len(dates) and day == dates[seen], f"retained trading calendar differs on {day}")
            if day not in g.index:
                raise InputGap(f"missing incumbent G record for {day}")
            source = g.loc[day]
            cap = 0. if pd.isna(source.current_cap) else float(source.current_cap)
            state = "MISSING" if pd.isna(source.g_state) else source.g_state
            require(frame.G_deployable_cap.eq(cap).all() and frame.G_state.fillna("MISSING").eq(state).all(),
                    f"incumbent G mismatch on {day}")
            seen += 1
            yield day, frame.reset_index(drop=True)
    require(seen == len(dates), "missing retained source sessions")


def metrics(rows, benchmark):
    values = pd.Series([float(row["nav"]) for row in rows])
    index = benchmark.iloc[:len(rows)].normalized_nav
    drawdown = (values / values.cummax() - 1).min()
    annual = {}
    prior, prior_index = float(START), 1.
    years = sorted({row["date"][:4] for row in rows})
    for year in years:
        end = max(i for i, row in enumerate(rows) if row["date"].startswith(year))
        date = rows[end]["date"]
        full_end = benchmark.loc[benchmark.date.dt.year.eq(int(year)), "date"].iloc[-1].date().isoformat()
        annual[year] = {"through": date, "complete_year": date == full_end,
                        "return": values.iloc[end] / prior - 1,
                        "0050_return": index.iloc[end] / prior_index - 1}
        prior, prior_index = values.iloc[end], index.iloc[end]
    complete_years = sum(item["complete_year"] for item in annual.values())
    multiple = values.iloc[-1] / float(START)
    return {"first": rows[0]["date"], "last": rows[-1]["date"], "days": len(rows),
            "terminal_wealth": values.iloc[-1], "terminal_multiple": multiple,
            "mdd": float(drawdown), "annual_or_partial": annual,
            "cagr": multiple ** (1 / complete_years) - 1 if complete_years and complete_years == len(years) else None,
            "0050_terminal_multiple": index.iloc[-1], "0050_mdd": float((index / index.cummax() - 1).min()),
            "0050_cagr": index.iloc[-1] ** (1 / complete_years) - 1 if complete_years and complete_years == len(years) else None}


def export(out, account, failure, benchmark):
    ledger = {"daily": account.daily, "tickets": account.tickets, "settlements": account.settlements,
              "intent_changes": account.intent_changes, "remaining_lots": account.wallet["lots"],
              "pending_at_end": account.pending, "rights": account.rights, "failure": failure}
    name = account.name + ".json"
    hash_value = write(out / name, ledger)
    counts = Counter(row["status"] for row in account.tickets)
    funding_changes = [row for row in account.intent_changes if row["reason"] == "PREOPEN_BUYING_POWER"]
    return {"ledger": name, "ledger_sha256": hash_value, "first_gap": failure,
            "metrics": metrics(account.daily, benchmark),
            "q1": metrics([row for row in account.daily if row["date"] <= Q1], benchmark),
            "ticket_counts": dict(counts), "settlement_postings": len(account.settlements),
            "buying_power_reduced_intents": sum(row["planned_shares"] > 0 for row in funding_changes),
            "buying_power_rejected_intents": sum(row["planned_shares"] == 0 for row in funding_changes),
            "fillable_required_G_above_target": sum(len(row["ticket_checks"].get("fillable_g_tickets_beyond_target", []))
                                                   for row in account.daily),
            "fees": sum(row["fees"] for row in account.daily),
            "witness_daily": [row for row in account.daily if row["date"] in WITNESSES],
            "witness_3362": [row for row in account.tickets if row["date"] in WITNESSES and row["symbol"] == "3362"],
            "witness_buying_power": [row for row in funding_changes if row["date"] in WITNESSES],
            "witness_settlements": [row for row in account.settlements if row["observed_on"] in WITNESSES],
            "end": account.daily[-1], "pending_at_end": account.pending, "rights": account.rights}


def run(repo, out):
    require(out.is_relative_to(repo / "DATA/local"), "research replay output must stay under DATA/local")
    prior = read(repo / LEGACY_SUMMARY)
    require(digest(repo / LEGACY) == prior["output_sha256"]["legacy-replay.json"], "preserved legacy replay differs")
    legacy = read(repo / LEGACY)["daily"]
    definition = read(repo / DEFINITION)
    require(not definition["uses_2026_outcomes"], "sealed data")
    case, = [item["cell"] for item in definition["protocol"]["cases"]
             if item["cell"]["identity"] == IDENTITY and item["cost_bps"] == 10]
    require(not case["repeat"], "this adapter is only for the fixed non-repeat V5 control")
    binding = read(repo / BINDING_PATH)
    hashes = verify_bindings(repo, definition["input_references"] + binding["source_bindings"] +
                            [item | {"hash_mode": "RAW_BYTES"} for item in binding["book_partitions"]])
    for path in (SPEC, PREP, DEFINITION, LEGACY_SUMMARY):
        hashes[str(Path(path).as_posix())] = digest(repo / path, normalize=True)
    records, events, bindings, _ = verified_sources(repo)
    records = causal_exit_records(records)
    dates, settlement = calendars(repo)
    benchmark = _benchmark(repo, dates)
    rights, rights_paths = market_actions(repo)
    hashes.update({p.relative_to(repo).as_posix(): digest(p, normalize=True) for p in rights_paths})
    rights = rights.groupby("event_date").code.agg(set).to_dict()
    terms = {}
    for row in read(repo / TERMS):
        ex, code = row["ex_date"], row["symbol"]
        require(code in rights.get(ex, set()) and ex < row["payment_date"] <= dates[-1],
                "admitted issuer terms do not match an observed ex-date and payment")
        bucket = terms.setdefault(ex, {})
        require(code not in bucket and Decimal(row["gross_cash_per_share"]) > 0, "invalid or duplicate cash terms")
        bucket[code] = row
    hashes[TERMS.as_posix()] = digest(repo / TERMS, normalize=True)
    policy = ExecutionPolicy.from_spec(markdown_contract(repo / SPEC, "project-governance"), "JOB5")
    require((policy.friction_bps_per_side, policy.settlement_sessions, policy.daily_ticket_target) == (35, 2, 15),
            "expected 35 bps, T+2 and 15-ticket SPEC")
    accounts = {name: PreopenBook(name, case, records, events, bindings, settlement, policy) for name in MODELS}
    stopped = {}
    previous = signal = None
    source_witnesses = []
    for count, (day, frame) in enumerate(frames(repo, dates), start=1):
        if previous is None:
            for account in accounts.values():
                account.initialize(frame, day)
        else:
            if not previous.source_cutoff.eq("DATE_CLOSE").all() or not previous.earliest_executable_date.eq(pd.Timestamp(day)).all():
                for name in accounts.keys() - stopped.keys():
                    stopped[name] = {"date": day, "decision_date": signal, "field": "RETAINED_INPUT_CLOCK"}
                break
            close_input = previous[FEATURE_FIELDS]
            frozen = {}
            for name, account in accounts.items():
                if name in stopped:
                    continue
                held_events = (set(account.shares()) & rights.get(day, set())) - terms.get(day, {}).keys()
                if held_events:
                    stopped[name] = {"date": day, "decision_date": signal, "field": "HELD_CORPORATE_ACTION_TERMS",
                                     "symbols": sorted(held_events),
                                     "positions": {code: account.shares()[code] for code in sorted(held_events)}}
                    continue
                try:
                    frozen[name] = account.preopen(close_input, signal, day)
                except InputGap as exc:
                    stopped[name] = {"date": day, "decision_date": signal, "field": str(exc)}
            if not frozen:
                break
            if day in WITNESSES:
                source = previous.loc[previous.code.eq("3362")].iloc[0]
                source_witnesses.append({"execution_date": day, "decision_date": signal,
                                         "3362_prior_close": source.close, "cutoff": source.source_cutoff,
                                         "revenue_available_date": source.revenue_available_at.date().isoformat()
                                         if pd.notna(source.revenue_available_at) else None,
                                         "next_executable_date": source.earliest_executable_date.date().isoformat()})
            # This is the first use of today's trading quotes. Frozen orders cannot be changed.
            quotes = frame.set_index("code")[QUOTES].to_dict("index")
            for name, ready in frozen.items():
                account = accounts[name]
                fees, checks = account.execute(ready, quotes, rights.get(day, set()))
                account.close(ready, frame, fees, checks, terms.get(day, {}).values())
        if count % 25 == 0 or day == Q1:
            print(f"{count} sessions through {day}; {len(accounts) - len(stopped)} active", flush=True)
        previous, signal = frame, day
    out.mkdir(parents=True, exist_ok=True)
    modes = {name: export(out, account, stopped.get(name), benchmark) for name, account in accounts.items()}
    common = min(len(account.daily) for account in accounts.values())
    common_metrics = {name: metrics(account.daily[:common], benchmark) for name, account in accounts.items()}
    common_metrics["legacy_35_bps"] = metrics(legacy[:common], benchmark)
    paired = list(zip(*(account.daily[:common] for account in accounts.values()), strict=True))
    divergence = next(({"date": a["date"], "confirmed_net": a, "settled_cash": b}
                       for a, b in paired if a["holdings"] != b["holdings"] or a["bank"] != b["bank"]
                       or a["reserved_buying_power"] != b["reserved_buying_power"]), None)
    funding_divergence = next(({"date": a["date"], "confirmed_net": a["confirmed_preopen_buying_power"],
                                "settled_cash": b["confirmed_preopen_buying_power"]}
                               for a, b in paired
                               if a["confirmed_preopen_buying_power"] != b["confirmed_preopen_buying_power"]), None)
    q1_count = sum(date <= Q1 for date in dates)
    result = {"uses_2026_outcomes": False, "source_sha256": hashes, "modes": modes,
              "common_interval": common_metrics,
              "legacy_q1": metrics(legacy[:q1_count], benchmark),
              "first_buying_power_divergence": funding_divergence,
              "first_funding_mode_divergence": divergence,
              "source_witnesses": source_witnesses, "legacy_witness": prior["t2"]["first_affected_order"],
              "legacy_shortfall_witness": prior["t2"]["lower_bound_failures"]["confirmed_net"]["first"],
              "formal_2018_opening": prior["formal_2018_start"],
              "formal_2023_break": prior["formal_paired_path_break"],
              "qualification": "V5_DERIVED_PRIOR_CLOSE_RETAINED_INPUT_RESEARCH_PROXY"}
    checksum = write(out / "preopen-replay-summary.json", result)
    print(json.dumps({"sha256": checksum, "common": common_metrics, "stopped": stopped}, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()
    repo = args.repo.resolve()
    run(repo, (repo / args.out).resolve())


if __name__ == "__main__":
    main()
