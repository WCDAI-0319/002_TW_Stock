"""Reconstruct the bounded accounts' state from saved journal events, without placing old orders."""
from collections import Counter
from dataclasses import asdict, replace
from decimal import Decimal
import gzip
from hashlib import sha256
import json

from CODE.job5.causal_industry_extension import close_input, read_archive
from CODE.job5.causal_industry_sources import TASK as PRIOR_TASK
from CODE.job5.isolated_exit_clock import ExitClock, HeldClock
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.proxy_pair_replay import ARMS, MODELS
from CODE.job5.proxy_pair_sources import TASK as FIRST_TASK
from CODE.job5.v5_preopen_execution import PreopenBook, valid_price
from CODE.research.job4_rotation_execution import close_lots


D = Decimal
ZERO = D(0)
PAIR_END = {"confirmed_preopen": "2018-08-03", "settled_cash": "2019-05-10"}
ORIGINAL_SOURCE = "730246e0dcfb76bfbb57e4fa8512577aa1cd0c44"


def load_journals():
    """Read each published ledger by its raw and compressed digests."""
    out = PRIOR_TASK / "EVIDENCE"
    audit = json.loads((out / "paired-continuation-audit.json").read_bytes())
    first = read_archive()
    result = {}
    for arm in ARMS:
        for mode in MODELS:
            key = arm, mode
            receipt = audit["reconciliation"]["/".join(key)]
            path = out / receipt["ledger"]
            raw = gzip.decompress(path.read_bytes())
            check(digest(path) == receipt["gzip_sha256"] and sha256(raw).hexdigest() == receipt["raw_sha256"],
                  f"checkpoint archive drift: {key}")
            later = json.loads(raw)
            before = first[key]
            merged = {f: before[f] + later[f] for f in ("daily", "tickets", "rights", "held_clock")}
            check(len(before["daily"]) == 67 and len(merged["daily"]) == (143 if mode == "confirmed_preopen" else 328)
                  and merged["daily"][-1]["date"] == PAIR_END[mode], "checkpoint span")
            result[key] = merged | {"remaining_lots": later["remaining_lots"], "pending": later["pending"],
                                     "ledger_sha256": receipt["gzip_sha256"]}
    return audit, result


def by_date(tickets):
    result = {}
    for ticket in tickets:
        result.setdefault(ticket["date"], []).append(ticket)
    return result


def economic_cash(day):
    return D(day["bank"]) + D(day["trade_receivable"]) - D(day["trade_payable"]) + D(day["dividend_receivable"])


def apply_saved_fills(book, tickets, ready, day):
    """Use immutable filled lots, never the order or fill generator."""
    positions = {lot["lot_id"]: lot for lot in book.wallet["lots"]}
    sold = Counter()
    for ticket in tickets:
        if not ticket["filled"]:
            continue
        code = ticket["symbol"]
        allocations = ticket["lots"]
        check(sum(q for _, q in allocations) == ticket["filled"], "saved lot attribution")
        if ticket["side"] == "BUY":
            meta = ready["accepted"][code]
            book.known.setdefault(meta["identity"], meta)
            book.wallet["fill_sequence"] += 1
            identity, qty = allocations[0]
            check(len(allocations) == 1 and identity == f"{meta['identity']}::{day}::{book.wallet['fill_sequence']}",
                  f"saved fill identity changed: {day}/{code}")
            positions[identity] = dict(lot_id=identity, accepted=meta, fill_date=day, quantity=qty,
                                       cost_basis=float(ticket["price"]), current_pool=ready["pools"][code],
                                       lifecycle_state="OPEN")
            continue
        for identity, qty in allocations:
            lot = positions[identity]
            check(lot["accepted"]["code"] == code and qty <= lot["quantity"], "saved sale inventory")
            lot["quantity"] -= qty
            sold[identity] += qty
            if not lot["quantity"]:
                del positions[identity]
    book.wallet["lots"] = list(positions.values())
    for identity, lot in positions.items():
        code = lot["accepted"]["code"]
        pool = ready["pools"].get(code)
        if pool in {"MAIN", "ACTIVATION"} and identity not in ready["released"]:
            lot["current_pool"] = pool
        if code in ready["promotions"] and lot["accepted"]["origin_pool"] == "ACTIVATION":
            meta = ready["choices"][code]
            book.known.setdefault(meta["identity"], meta)
            book.promotions.setdefault(identity, meta["identity"])
    return sold


def recover_day(book, previous, day, tickets, signal_frame, market, chosen, digest_):
    """Rebuild only hidden lot metadata and route facts from immutable prior closes and fills."""
    signal, date = previous["date"], day["date"]
    book.wallet["cash"] = float(economic_cash(previous))
    check(day["decision_date"] == signal and book.shares() == previous["holdings"], "checkpoint prior state")
    book.attach_new_signals(date, signal, chosen, digest_)
    released = set(previous.get("candidate_exit_pending", ()))
    check(released == book.released_lots(date), f"restored release clock mismatch: {date}")
    prices = {c: book.marks[c] for c, flag in zip(signal_frame.code, signal_frame.observed_tradability_proxy, strict=True)
              if flag and book.mark_dates.get(c) == signal}
    projected = close_lots(book.wallet, sorted(released), prices, cost_bps=35.)["wallet"]
    cap = float(day["G_cap"])
    frame = close_input(signal_frame, chosen)
    result, accepted, choices, facts = PreopenBook.route(book, frame, signal, date, projected, cap)
    ready = {"accepted": accepted, "choices": choices, "released": released, "promotions": result["promotion_codes"],
             "pools": {row.code: row.target_pool for row in result["targets"].itertuples()}}
    sold = apply_saved_fills(book, tickets, ready, date)
    book.previous_facts, book.previous_cap = facts, cap
    book.mark(market, date)
    current = {}
    rows = market.set_index("code")
    for lot in book.wallet["lots"]:
        identity, code = lot["lot_id"], lot["accepted"]["code"]
        clock = book.exit_clocks.get(identity)
        clock = replace(clock, lot_shares=clock.lot_shares-sold[identity]) if clock else ExitClock(date, lot["quantity"])
        check(clock.lot_shares == lot["quantity"], "checkpoint lot quantity")
        observed = code in rows.index and bool(rows.at[code, "observed_tradability_proxy"])
        price = rows.at[code, "close"] if observed else None
        current[identity] = clock.close(day=date, close=D(str(price)) if valid_price(price) else None,
                                       comparable_basis=D(str(lot["cost_basis"])), observed=observed,
                                       halted=False, stale=not observed, required_g=bool(rows.G_state.eq("RED").all()))
    book.exit_clocks = current
    check(sorted(k for k, v in current.items() if v.pending_since) == day["candidate_exit_pending"],
          f"checkpoint Exit mismatch: {date}")
    check(book.shares() == day["holdings"], f"checkpoint holdings mismatch: {date}")


def recover(book, archive, market, winners, digest_):
    daily = archive["daily"]
    tickets = by_date(archive["tickets"])
    first_sha = sha256((FIRST_TASK / "EVIDENCE/proxy-prefix-select.csv").read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    book.mark(market[daily[0]["date"]], daily[0]["date"])
    for previous, day in zip(daily, daily[1:]):
        s, d = previous["date"], day["date"]
        recover_day(book, previous, day, tickets.get(d, ()), market[s], market[d], winners.get(s, {}),
                    first_sha if d <= "2018-04-17" else digest_)
    last = daily[-1]
    check(book.wallet["lots"] == archive["remaining_lots"], f"terminal lot/metadata parity: {book.arm}/{book.name}")
    book.bank = D(last["bank"])
    book.pending = {d: tuple(map(D, values)) for d, values in archive["pending"].items()}
    exact(sum(v[0] for v in book.pending.values()), last["trade_receivable"], "checkpoint receivable")
    exact(sum(v[1] for v in book.pending.values()), last["trade_payable"], "checkpoint payable")
    for item in archive["rights"]:
        if item["kind"] == "EX_DATE_RECEIVABLE":
            book.dividends[item["payment_date"], item["symbol"]] = D(item["amount"])
        elif item["kind"] == "DIVIDEND_PAYMENT":
            exact(book.dividends.pop((item["date"], item["symbol"])), item["amount"], "prior dividend posting")
    exact(sum(book.dividends.values()), last["dividend_receivable"], "checkpoint claims")
    book.wallet["cash"] = float(book.economic())
    marked = sum(D(str(book.marks[c])) * qty for c, qty in book.shares().items())
    exact(marked, last["marked_holdings"], "checkpoint marks")
    exact(book.economic() + marked, last["nav"], "checkpoint NAV")
    if book.arm == "held250-rule":
        entry = archive["held_clock"][-1]
        check(entry["day"] == last["date"] and entry["epoch"] + 2 == len(daily), "checkpoint held step")
        book.held_clock = HeldClock(entry["epoch"] + 1, entry["reset"])
    return {
        "ledger_sha256": archive["ledger_sha256"], "close": last["date"], "sessions": len(daily),
        "bank": book.bank, "pending": book.pending, "nav": last["nav"], "lots": len(book.wallet["lots"]),
        "sequence": book.wallet["fill_sequence"], "held_clock": asdict(book.held_clock),
        "live_promotions": {k: book.promotions[k] for k in book.exit_clocks if k in book.promotions},
        "exit_clocks": {k: asdict(v) for k, v in book.exit_clocks.items()},
        "previous_facts_sha256": sha256(book.previous_facts.to_csv(index=False).encode()).hexdigest(),
        "method": "Restore metadata from saved fills and dated route facts; no replay of old orders or portfolio",
    }
