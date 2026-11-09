"""Independently post incremental fills, bank transactions, rights and frozen risk limits."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from decimal import Decimal
import json
from pathlib import Path

from CODE.job5.audit_2018_v5_funding import buying_power
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import calendars, write
from CODE.job5.required_exit_continuation import MIXED_CARRIER
from CODE.job5.trading_resumption_continuation import PREVIOUS_LEDGER, ROOT


D = Decimal
ZERO = D(0)
FRICTION = D("0.0035")


def read(path):
    return json.loads(path.read_bytes())


def index(rows, key):
    buckets = defaultdict(list)
    for row in rows:
        buckets[row[key]].append(row)
    return buckets


def settle(pending, bank, entries):
    for entry in entries:
        assert bank == D(entry["bank_before"])
        credit, debit = pending.pop(entry["date"])
        assert (credit, debit) == (D(entry["receivable"]), D(entry["payable"]))
        bank += credit - debit
        assert bank == D(entry["bank_after"])
    return bank


def pay(dividends, bank, events):
    for row in events:
        amount = dividends.pop((row["date"], row["symbol"]))
        assert amount == D(row["amount"])
        bank += amount
    return bank


def audit_path(location, path_name, receipt, recovery, settlement_dates, execution_clock, terms):
    location_file = location / (path_name + ".json")
    assert digest(location_file) == receipt["ledger_sha256"]
    for path, sha in receipt["inputs_sha256"].items():
        assert digest(Path(path)) == sha, path
    opening = MIXED_CARRIER if recovery else PREVIOUS_LEDGER
    initial = read(opening / (path_name + ".json"))["checkpoint"]
    ledger = read(location_file)
    assert not ledger["deliveries"] and not initial["custody"]
    shares = Counter()
    for lot in initial["wallet"]["lots"]:
        shares[lot["accepted"]["code"]] += lot["quantity"]
    bank = D(initial["bank"])
    pending = {d: tuple(map(D, p)) for d, p in initial["pending_trade"].items()}
    dividends = {(r["payment_date"], r["symbol"]): D(r["amount"]) for r in initial["dividends"]}
    base_rights = D(initial["rights_4976"]["mark"]) + sum(
        (D(initial["distribution_2049"][key]) for key in ("stock_mark", "fraction_cash_proxy")), ZERO)
    tickets = index(ledger["tickets"], "date")
    settlements = index(ledger["settlements"], "observed_on")
    elections = index((r for r in ledger["rights_journal"] if r["event"] == "PAID_AT_ELECTION_PREOPEN"), "date")
    entitlements = index((r for r in ledger["cash_rights"] if r["kind"] == "EX_DATE_RECEIVABLE"), "date")
    cash_payments = index((r for r in ledger["cash_rights"] if r["kind"] == "DIVIDEND_PAYMENT"), "observed_on")
    exits = {row["date"]: row["symbols"] for row in ledger["exit_events"]}
    counts = Counter()
    for row in ledger["daily"]:
        day = row["date"]
        due = settlement_dates[bisect_right(settlement_dates, day) + 1]
        assert row["due"] == due
        original = dict(shares)
        bank -= sum((D(r["cash_debit"]) for r in elections[day]), ZERO)
        bank = settle(pending, bank, (r for r in settlements[day] if r["phase"] == "BEFORE_OPEN"))
        bank = pay(dividends, bank, (r for r in cash_payments[day] if r["date"] < day))
        assert bank == D(row["bank_preopen"])
        power = buying_power(bank, pending, due, settled=path_name.endswith("settled_cash"))
        assert power == D(row["confirmed_preopen_buying_power"])
        observed = [t for t in tickets[day] if t["status"] != "DEFERRED"]
        assert [t["forced"] for t in sorted(observed, key=lambda t: t["submitted_priority"])] == sorted(
            (t["forced"] for t in observed), reverse=True)
        counts["required_lost_to_target"] += sum(t["forced"] and t["status"] == "DEFERRED" and
                                                t["reason"] == "TICKET_TARGET" for t in tickets[day])
        reserved = paid = fee = ZERO
        for t in observed:
            if t["side"] == "BUY":
                reserved += t["shares"] * D(t["limit"]) * (1 + FRICTION)
            qty = t["filled"]
            if not qty:
                assert t["due"] is None
                continue
            counts["filled_tickets"] += 1
            assert qty <= t["shares"] and (t["lot"] != "ROUND" or qty % 1000 == 0)
            assert t["due"] == due and sum(q for _, q in t["lots"]) == qty
            gross = qty * D(t["price"])
            friction = gross * FRICTION
            assert friction == D(t["fees"])
            fee += friction
            credit, debit = pending.get(due, (ZERO, ZERO))
            if t["side"] == "BUY":
                paid += gross + friction
                debit += gross + friction
                shares[t["symbol"]] += qty
            else:
                credit += gross - friction
                shares[t["symbol"]] -= qty
            pending[due] = credit, debit
        assert paid <= reserved == D(row["reserved_buying_power"]) <= power and fee == D(row["fees"])
        assert row.get("recovery_headroom") is None or reserved <= D(row["recovery_headroom"])
        assert row["G_cap"] or not reserved
        for code, intent in exits.get(day, {}).items():
            assert original[code] == intent["required_shares"]
            assert intent["required_shares"] == intent["submitted_shares"] + intent["unsent_shares"]
            assert intent["submitted_shares"] == intent["filled_shares"] + intent["market_unfilled_shares"]
            assert original[code] - intent["filled_shares"] == intent["remaining_shares"] == shares[code]
            assert intent["required_age_sessions"] == execution_clock[day] - execution_clock[intent["opened"]] + 1
            assert D(intent["close_mark"]) * intent["remaining_shares"] == D(intent["close_residual_value"])
            if code == "3219" and "2020-08-21" <= day < "2021-05-20":
                assert not intent["submitted_shares"]
        shares = +shares
        assert dict(shares) == row["holdings"]
        bank = settle(pending, bank, (r for r in settlements[day] if r["phase"] == "CLOSE"))
        for entry in entitlements[day]:
            key = entry["payment_date"], entry["symbol"]
            rate = D(terms[(day, entry["symbol"])])
            assert entry["shares"] == original[entry["symbol"]] and key not in dividends
            dividends[key] = D(int(entry["shares"] * rate))
            assert dividends[key] == D(entry["amount"])
        bank = pay(dividends, bank, (r for r in cash_payments[day] if r["date"] == day))
        assert bank == D(row["bank"]) and sum(dividends.values(), ZERO) == D(row["dividend_receivable"])
        credit = sum((x[0] for x in pending.values()), ZERO)
        debit = sum((x[1] for x in pending.values()), ZERO)
        assert credit == D(row["trade_receivable"]) and debit == D(row["trade_payable"])
        rights = base_rights + sum((D(j[k]) for j in row["joint_rights"].values()
                                    for k in ("free_mark", "option_mark", "paid_mark", "fraction_mark")), ZERO)
        economic = bank + credit - debit + sum(dividends.values(), ZERO) + rights
        assert economic == D(row["economic_cash"]) and economic + D(row["marked_holdings"]) == D(row["nav"])
        counts["account_sessions"] += 1
    assert not counts["required_lost_to_target"]
    return dict(counts)


def previous_ticket_trigger():
    paths = {}
    for location in sorted(PREVIOUS_LEDGER.glob("*.json")):
        if location.stem == "required-exit-summary":
            continue
        ledger = read(location)
        forced = [t for t in ledger["tickets"] if t["forced"]]
        lost = [t for t in forced if t["status"] == "DEFERRED" and t["reason"] == "TICKET_TARGET"]
        preserved = [t for t in forced if t["filled"] and t["submitted_priority"] >= 15]
        assert not lost and all(t["date"] == "2019-05-13" for t in preserved)
        paths[location.stem] = dict(required_lost_to_target=len(lost), fillable_preserved_beyond_target=len(preserved),
                                    preserved_filled_shares=sum(t["filled"] for t in preserved),
                                    market_unfilled=sum(t["status"] == "UNFILLED" for t in forced),
                                    preopen_unsent=sum(t["status"] == "DEFERRED" for t in forced))
    assert len(paths) == 4
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("locations", nargs="+", type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    dates, settlement = calendars(Path.cwd())
    clock = {day: i for i, day in enumerate(dates)}
    terms = {(r["ex_date"], r["symbol"]): r["gross_cash_per_share"] for filename in (
        "held-events-supplement.json", "cash-event-batch.json") for r in read(ROOT / filename)["cash"]}
    result = {"ticket_trigger": "NOT_MET", "predecessor_ticket_audit": previous_ticket_trigger(), "audits": {}}
    for location in args.locations:
        summary = read(location / "resumption-summary.json")
        paths = result["audits"][location.name] = {}
        for name, receipt in summary["paths"].items():
            paths[name] = audit_path(location, name, receipt, summary["recovery_sensitivity"], settlement, clock, terms)
        print(location.name, sum(v["account_sessions"] for v in paths.values()), "account-sessions")
    if args.receipt:
        print(write(args.receipt, result))


if __name__ == "__main__":
    main()
