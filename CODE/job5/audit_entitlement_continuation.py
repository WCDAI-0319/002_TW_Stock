"""Audit the extended bank, positions, entitlements and official-tape fills separately."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from pathlib import Path

from CODE.job5.audit_trading_resumption import (
    D, ZERO, FRICTION, buying_power, index, pay, previous_ticket_trigger, read, settle,
)
from CODE.job5.entitlement_control_ledger import ROOT, SAVED, official_quotes
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import calendars, write


def check_path(location, name, receipt, cash, joint, quotes, dates):
    path = location / (name + ".json")
    assert digest(path) == receipt["ledger_sha256"]
    for file, sha in receipt["inputs_sha256"].items():
        assert digest(Path(file)) == sha, file
    ledger = read(path)
    opening = read(SAVED / (name + ".json"))["checkpoint"]
    shares = Counter()
    for lot in opening["wallet"]["lots"]:
        shares[lot["accepted"]["code"]] += lot["quantity"]
    marks = {c: D(str(v)) for c, v in opening["marks"].items()}
    pending = {d: tuple(map(D, p)) for d, p in opening["pending_trade"].items()}
    dividends = {(r["payment_date"], r["symbol"]): D(r["amount"]) for r in opening["dividends"]}
    bank = D(opening["bank"])
    base = D(opening["rights_4976"]["mark"]) + sum(
        D(opening["distribution_2049"][k]) for k in ("stock_mark", "fraction_cash_proxy"))
    paid_units = opening["joint_rights"]["2641"]["paid"]
    assert 763 <= paid_units <= 922 and not opening["custody"]
    remaining_paid = paid_units
    tickets = index(ledger["tickets"], "date")
    settle_log = index(ledger["settlements"], "observed_on")
    distributions = index((r for r in ledger["cash_rights"] if r["kind"] == "EX_DATE_RECEIVABLE"), "date")
    payments = index((r for r in ledger["cash_rights"] if r["kind"] == "DIVIDEND_PAYMENT"), "observed_on")
    joint_events = index(ledger["rights_journal"], "date")
    custody_log = index((e | {"date": e.get("date", e.get("credit_date"))}
                         for e in ledger["deliveries"]), "date")
    cert_log = {r["date"]: r for r in ledger["certificate"]}
    coverage = {r["date"]: r for r in ledger["coverage"]}
    totals = Counter()
    for row in ledger["daily"]:
        day = row["date"]
        due = dates[bisect_right(dates, day) + 1]
        assert due == row["due"]
        assert not any(r["event"] == "PAID_AT_ELECTION_PREOPEN" for r in joint_events[day])
        cert = cert_log[day]
        assert not any(cert[k] for k in ("certificate_submitted", "certificate_filled"))
        assert D(cert["certificate_cash"]) == D(cert["purchase_cash"]) == ZERO
        current = quotes[day]
        for event in custody_log[day]:
            code, qty = event["code"], event["shares"]
            if event["event"] == "CERTIFICATE_CONVERSION":
                assert code == "2641" and day == "2021-08-20" and qty == paid_units
                assert D(event["buying_power"]) == ZERO
                totals["converted"] += qty
            if event["event"] == "ORDER_ELIGIBLE_PREOPEN":
                assert event["credit_date"] < day and event["nav_before"] == event["nav_after"]
                shares[code] += qty
                if code == "2641":
                    assert day >= "2021-08-23" and qty == remaining_paid
                    remaining_paid -= qty
        original = shares.copy()
        bank = settle(pending, bank, (r for r in settle_log[day] if r["phase"] == "BEFORE_OPEN"))
        bank = pay(dividends, bank, (r for r in payments[day] if r["date"] < day))
        assert bank == D(row["bank_preopen"])
        power = buying_power(bank, pending, due, settled=name.endswith("settled_cash"))
        assert power == D(row["confirmed_preopen_buying_power"])
        submitted = sorted((t for t in tickets[day] if t["status"] != "DEFERRED"),
                           key=lambda t: t["submitted_priority"])
        assert [t["forced"] for t in submitted] == sorted((t["forced"] for t in submitted), reverse=True)
        assert not any(t["forced"] and t["reason"] == "TICKET_TARGET" for t in tickets[day])
        assert {t["symbol"] for t in submitted} == set(coverage[day]["ordered"])
        reserved = spent = fees = ZERO
        volume_used = Counter()
        passive = Counter()
        for t in submitted:
            code, qty = t["symbol"], t["filled"]
            if t["side"] == "BUY":
                reserved += t["shares"] * D(t["limit"]) * (1 + FRICTION)
            if not qty:
                assert t["due"] is None
                continue
            assert type(qty) is int and 0 < qty <= t["shares"]
            assert qty % 1000 == 0 if t["lot"] == "ROUND" else qty < 1000
            assert t["due"] == due and sum(q for _, q in t["lots"]) == qty
            px = current[code]["open" if t["lot"] == "ROUND" else "close"]
            assert px == D(t["price"])
            volume_used[code] += qty
            assert volume_used[code] <= current[code]["volume"] // 100
            gross, fee = px * qty, px * qty * FRICTION
            assert fee == D(t["fees"])
            fees += fee
            credit, debit = pending.get(due, (ZERO, ZERO))
            if t["side"] == "BUY":
                spent += gross + fee
                debit += gross + fee
                shares[code] += qty
            else:
                credit += gross - fee
                for lot, q in t["lots"]:
                    if lot.startswith(("CORPORATE_ACTION::", "JOINT_RIGHTS::")) and any(
                            e["code"] == code and e["event"] == "PASSIVE_SALE_FILL" for e in custody_log[day]):
                        passive[code] += q
                    else:
                        shares[code] -= q
                if code == "2641":
                    totals["2641_ordinary_sold"] += sum(q for lot, q in t["lots"] if lot.startswith("JOINT_RIGHTS::2641::") and "::paid::" in lot)
            pending[due] = credit, debit
            totals["filled_tickets"] += 1
        for event in custody_log[day]:
            if event["event"] == "PASSIVE_SALE_FILL":
                code, qty = event["code"], event["shares"]
                assert qty == passive[code] and due == event["due"]
                if code == "2641":
                    remaining_paid -= qty
        assert not any(n < 0 for n in shares.values())
        shares = +shares
        assert spent <= reserved == D(row["reserved_buying_power"]) <= power and fees == D(row["fees"])
        assert dict(shares) == row["holdings"]
        for code, q in current.items():
            if q:
                marks[code] = q["close"]
        marked = sum((marks[c] * n for c, n in shares.items()), ZERO)
        assert marked == D(row["marked_holdings"])
        assert remaining_paid == cert["pending_units"]
        assert D(cert["pending_mark"]) == current["2641"]["close"] * remaining_paid
        assert row["joint_rights"]["2641"]["paid"] == remaining_paid
        bank = settle(pending, bank, (r for r in settle_log[day] if r["phase"] == "CLOSE"))
        for e in distributions[day]:
            rule = cash[day, e["symbol"]]
            key = rule["payment_date"], e["symbol"]
            assert key not in dividends and e["payment_date"] == key[0] and e["shares"] == original[key[1]]
            dividends[key] = D(int(e["shares"] * D(rule["gross_cash_per_share"])))
            assert dividends[key] == D(e["amount"])
        for e in joint_events[day]:
            if e["event"] != "JOINT_ENTITLEMENT":
                continue
            t = joint[e["code"]]
            n = original[e["code"]]
            free = n * D(t["stock_ratio"])
            opt = n * D(t["subscribe_ratio"])
            amount = D(int(n * D(t["dividend"])))
            assert n == e["shares"] == sum(q for _, q in e["eligible_lots"])
            assert (int(free), free % 1, int(opt), opt % 1, amount) == (
                e["free_shares"], D(e["stock_fraction"]), e["subscription_units"],
                D(e["subscription_fraction"]), D(e["gross_cash"]))
            if amount:
                key = t["cash_pay"], e["code"]
                assert key not in dividends
                dividends[key] = amount
            totals["joint_entitlements"] += 1
        bank = pay(dividends, bank, (r for r in payments[day] if r["date"] == day))
        credit = sum((x[0] for x in pending.values()), ZERO)
        debit = sum((x[1] for x in pending.values()), ZERO)
        div = sum(dividends.values(), ZERO)
        assert (bank, credit, debit, div) == tuple(D(row[k]) for k in
               ("bank", "trade_receivable", "trade_payable", "dividend_receivable"))
        rights = base + sum((D(j[k]) for j in row["joint_rights"].values()
                             for k in ("free_mark", "paid_mark", "option_mark", "fraction_mark")), ZERO)
        economic = bank + credit - debit + div + rights
        assert economic == D(row["economic_cash"]) and economic + marked == D(row["nav"])
        totals["account_sessions"] += 1
    assert totals["converted"] in (0, paid_units) and totals["2641_ordinary_sold"] <= paid_units
    return dict(totals) | {"opening_2641_units": paid_units, "pending_2641_units": remaining_paid}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("location", type=Path)
    parser.add_argument("terms", type=Path)
    parser.add_argument("--receipt", type=Path, required=True)
    args = parser.parse_args()
    repo = Path.cwd()
    source = read(ROOT / "august-source-matrix.json")
    extra = read(args.terms)
    quotes = {day: official_quotes(repo, day, r)[0] for day, r in source["dates"].items()}
    cash = {(r["ex_date"], r["symbol"]): r for r in source["cash"] + extra["cash"]}
    joint = {t["code"]: t for t in [source["free_stock"], *extra["free_stock"]]}
    _, dates = calendars(repo)
    summary = args.location / "entitlement-summary.json"
    result = {"summary_sha256": digest(summary), "terms_sha256": digest(args.terms),
              "ticket_trigger": "NOT_MET", "prior_ticket_trigger": previous_ticket_trigger(), "paths": {}}
    for name, receipt in read(summary)["paths"].items():
        result["paths"][name] = check_path(args.location, name, receipt, cash, joint, quotes, dates)
    print(write(args.receipt, result))


if __name__ == "__main__":
    main()
