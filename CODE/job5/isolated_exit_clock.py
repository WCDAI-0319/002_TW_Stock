"""Exercise the preregistered isolated Exit and held250 clocks without a strategy replay."""
from argparse import ArgumentParser
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
import json
from pathlib import Path

from CODE.job5.audit_2018_v5_funding import funding_cases
from CODE.job5.execution import ExecutionPolicy, Order, plan_tickets
from CODE.job5.isolated_source_gate import PRE, PRE_SHA, check, exact_pin
from CODE.job5.v5_preopen_execution import PreopenBook, limit_at_close


D = Decimal
END = "2025-12-31"
ROUTINE = {"ADD", "RANK_DEMOTION_REDUCE"}


@dataclass(frozen=True)
class ExitClock:
    fill_day: str
    lot_shares: int
    valid_closes: int = 0
    last_close_session: str | None = None
    pending_since: str | None = None
    reason: str | None = None

    def close(self, *, day, close, comparable_basis, observed, halted, stale, required_g):
        date.fromisoformat(day)
        check(self.fill_day <= day <= END and
              (self.last_close_session is None or self.last_close_session < day), "invalid close sequence")
        check(self.lot_shares > 0, "clock for closed lot")
        valid = observed and not halted and not stale and close is not None and close.is_finite() and close > 0
        known_basis = comparable_basis is not None and comparable_basis.is_finite() and comparable_basis > 0
        count = self.valid_closes + int(valid)
        if required_g:
            return replace(self, last_close_session=day, valid_closes=count,
                           pending_since=self.pending_since or day, reason="G_REQUIRED")
        result = replace(self, last_close_session=day, valid_closes=count)
        if self.pending_since or not valid:
            return result
        if known_basis and close >= comparable_basis * D("1.4"):
            return replace(result, pending_since=day, reason="CLOSE40")
        if count >= 20:
            return replace(result, pending_since=day, reason="OBS20")
        return result

    def observe(self, **record):
        # An explicit projection: no accepted exits, high, future rights or labels.
        columns = ("day", "close", "comparable_basis", "observed", "halted", "stale", "required_g")
        return self.close(**{column: record[column] for column in columns})

    def eligible_shares(self, day, *, exchange_session, route_known):
        if (self.pending_since is None or not self.pending_since < day <= END
                or not exchange_session or not route_known):
            return 0
        return self.lot_shares

    def apply_fill(self, day, shares, *, exchange_session, route_known):
        allowed = self.eligible_shares(day, exchange_session=exchange_session, route_known=route_known)
        check(type(shares) is int and 0 <= shares <= allowed, "fill exceeds eligible held shares")
        return replace(self, lot_shares=self.lot_shares - shares)


@dataclass(frozen=True)
class HeldClock:
    epoch: int = 0
    reset: int | None = None

    def preview(self, rows, *, feasibility_bypass=False):
        """Rows: symbol, already-held quantity, tradable, reason, target minus prior-mark weight."""
        check(len({r[0] for r in rows}) == len(rows), "duplicate held route symbol")
        eligible = {symbol for symbol, qty, tradable, reason, _ in rows
                    if qty > 0 and tradable and reason in ROUTINE}
        gross = sum((abs(delta) for symbol, _, _, _, delta in rows if symbol in eligible), D(0)) * 10000
        age = 0 if self.reset is None else self.epoch - self.reset
        release = self.reset is None or gross >= 250 or age >= 5 or feasibility_bypass
        return self.epoch, eligible if release else set(), gross, age, release

    def commit(self, preview, fills, *, success):
        check(preview[0] == self.epoch, "stale held preview")
        if not success:
            return self
        reset = any(symbol in preview[1] and reason in ROUTINE and qty > 0 for symbol, reason, qty in fills)
        return HeldClock(self.epoch + 1, self.epoch if reset else self.reset)


def observe(clock, day, price="100", **overrides):
    row = dict(day=day, close=None if price is None else D(price), comparable_basis=D("100"),
               observed=True, halted=False, stale=False, required_g=False)
    return clock.observe(**(row | overrides))


def exit_witness():
    lot = ExitClock("2018-01-04", 2000)
    no_trigger = observe(lot, "2018-01-04", "139", high=D(200), label=True,
                         future_return=20, accepted_trade="FAKE_EXIT", later_execution=10,
                         censor_flag=True, future_right="future", future_outcome=True)
    check(no_trigger == observe(lot, "2018-01-04", "139"), "Exit used a forbidden field")
    clock = observe(no_trigger, "2018-01-05", "140")
    check(clock.reason == "CLOSE40" and clock.valid_closes == 2, "threshold clock")
    check(observe(lot, "2018-01-04", "140").reason == "CLOSE40", "fill-day close eligibility")
    check(clock.eligible_shares("2018-01-05", exchange_session=True, route_known=True) == 0 and
          clock.eligible_shares("2018-01-06", exchange_session=False, route_known=True) == 0,
          "same close or holiday route")
    for day, opts in [("2018-01-08", {"observed": False}), ("2018-01-09", {"stale": True}),
                      ("2018-01-10", {"halted": True})]:
        clock = observe(clock, day, "200", **opts)
    check(clock.valid_closes == 2 and clock.pending_since == "2018-01-05", "gap consumed a close or intent")
    basis = observe(lot, "2018-01-05", "200", comparable_basis=None)
    check(basis.pending_since is None, "unknown basis triggered price")
    g = observe(basis, "2018-01-08", None, observed=False, comparable_basis=None, required_g=True)
    check(g.reason == "G_REQUIRED" and g.pending_since == "2018-01-08" and
          g.eligible_shares("2018-01-09", exchange_session=True, route_known=False) == 0, "G or unresolved route")
    timed = ExitClock("2018-01-02", 100)
    import pandas as pd
    valid_days = pd.bdate_range("2018-01-02", periods=21).strftime("%Y-%m-%d").tolist()
    for i, day in enumerate(valid_days):
        timed = observe(timed, day, "99", halted=i == 1)
        check((timed.pending_since is None) == (i < 20), "20th observation clock")
    check(timed.valid_closes == 20 and timed.reason == "OBS20", "elapsed time clock")
    horizon = observe(ExitClock(END, 100), END, "140")
    check(horizon.eligible_shares("2026-01-02", exchange_session=True, route_known=True) == 0,
          "outside sealed horizon; route must not evaluate market data")
    return clock, {"same_session_or_holiday_eligible_shares": 0, "valid_observations_before_gap": 2,
                   "threshold_exact_at": "140", "unknown_basis_price_trigger": False,
                   "required_G_preserved": True, "observation_exit": timed.pending_since,
                   "horizon_exit_unliquidated": horizon.lot_shares, "forbidden_perturbation": "PASS"}


def funding_witness(clock, policy):
    calendar = ["2018-01-" + d for d in ("04", "05", "08", "09", "10", "11", "12", "15", "16", "17", "18")]
    b = PreopenBook("settled_cash", {}, {}, {}, {}, calendar, policy)
    b.bank = D(10000)
    code = "1234"
    b.wallet["lots"] = [{"lot_id": "isolated-fixture", "accepted": {"code": code, "origin_pool": "MAIN"},
                         "quantity": 2000, "current_pool": "MAIN"}]
    result = []
    for i, day in enumerate(calendar[2:9], start=2):
        before, due, prior_bank, power = b.preopen_funding(day)
        if i == 5:
            _, _, _, confirmed_before = confirmed(b, day)
            check(confirmed_before == D(10000), "same-day unexecuted sale counted")
        stale = i == 3
        sale = Order(code, "SELL", 2000, None if stale else limit_at_close(100, "SELL"), 1000,
                     preopen_block_reason="STALE_PRIOR_MARK" if stale else None)
        plan = plan_tickets(policy, [sale] if i <= 5 else [], power)
        ready = dict(signal=calendar[i-1], day=day, due=due, plan=plan, before_open=before,
                     bank_before=prior_bank, prior_marks={code: 100}, released={"isolated-fixture"},
                     pools={}, promotion_codes=set(), power=power, facts=None, cap=1., reasons={code: "EXIT"})
        quotes = {code: dict(open=100, high=101, low=99, close=100, volume=100000)} if i == 5 else {}
        action = {code} if i == 4 else set()
        fees, _ = b.execute(ready, quotes, action)
        remaining = b.shares()[code]
        fills = clock.lot_shares - remaining
        clock = clock.apply_fill(day, fills, exchange_session=True, route_known=not stale and not action)
        result.append({"day": day, "due": due, "preopen_settled": str(power), "bank_close": str(b.bank),
                       "shares": remaining, "filled_shares": fills, "fee": str(fees),
                       "pending_sale": str(sum((credit for credit, _ in b.pending.values()), D(0))),
                       "reason": b.tickets[-1]["reason"] if i <= 5 else None})
        if i == 6:
            _, _, _, confirmed_after = confirmed(b, day)
            check(confirmed_after == D(109650), "already executed eligible sale missing from shadow")
    check([r["reason"] for r in result[:4]] ==
          ["NO_OBSERVED_TRADE", "STALE_PRIOR_MARK", "CORPORATE_ACTION_EXECUTION_BOUNDARY", "VOLUME_CAP"],
          "unfilled or partial exit reasons")
    check([r["pending_sale"] for r in result[:6]] == ["0", "0", "0", "99650", "99650", "0"] and
          result[3]["due"] == "2018-01-15" and result[3]["fee"] == "350" and
          result[5]["preopen_settled"] == "10000" and result[6]["preopen_settled"] == "109650" and
          clock.lot_shares == 1000 and clock.pending_since == "2018-01-05", "partial settlement timing")
    return {"scenarios": result, "confirmed_before_fill": str(confirmed_before),
            "next_preopen_confirmed_after_fill": str(confirmed_after),
            "ticket_funding_cases": funding_cases(policy)}


def confirmed(book, day):
    previous = book.name
    try:
        book.name = "confirmed_preopen"
        return book.preopen_funding(day)
    finally:
        book.name = previous


def held_witness():
    def rows(weight):
        return [("A", 1000, True, "ADD", D(weight)), ("B", 0, True, "NEW_ENTRY", D(".4")),
                ("C", 1000, False, "RANK_DEMOTION_REDUCE", D(".3")),
                ("D", 1000, True, "G_REDUCTION", D(".3"))]
    clock = HeldClock(4, 0)
    check(not clock.preview(rows(".024999"))[4] and clock.preview(rows(".025"))[4]
          and not clock.preview(rows(".01"))[4] and clock.preview(rows(".01"), feasibility_bypass=True)[4],
          "gross, age or defensive bypass")
    small = clock.preview(rows(".01"))
    step = clock.commit(small, [("B", "NEW_ENTRY", 1000), ("D", "G_REDUCTION", 1000)], success=True)
    check(step == HeldClock(5, 0), "new/G reset")
    preview = step.preview(rows(".01"))
    check(preview[1] == {"A"} and preview[3] == 5 and preview[4], "age-five eligibility")
    check(step.commit(preview, [("A", "ADD", 100)], success=False) == step, "failed step mutated")
    advanced = step.commit(preview, [("A", "ADD", 0)], success=True)
    check(advanced == HeldClock(6, 0), "zero fill reset clock")
    try:
        advanced.commit(preview, [("A", "ADD", 100)], success=True)
    except ValueError as exc:
        check(str(exc) == "stale held preview", "wrong stale preview reason")
    else:
        raise ValueError("accepted stale held preview")
    final = advanced.commit(advanced.preview(rows(".01")), [("A", "ADD", 100)], success=True)
    check(final == HeldClock(7, 6), "partial routine fill did not reset")
    return {"249.99_bps_age4_released": False, "250_bps_released": True,
            "small_age5_released": True, "new_G_or_zero_fill_reset": False, "failure_mutates": False,
            "stale_preview_rejected": True, "partial_fill_reset_epoch": final.reset,
            "next_epoch": final.epoch, "full_dynamic_connector": "UNKNOWN"}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    check(exact_pin(PRE, PRE_SHA), "preregistration changed")
    rule = json.loads(PRE.read_bytes())["exit"]["identity"]
    check(rule == "J50-ISOLATED-CLOSE40-OBS20-V1", "Exit definition identity")
    clock, result = exit_witness()
    receipt = {"grade": "INDEPENDENT_RULE_FIXTURES_NO_PERFORMANCE", "identity": rule,
               "preregistration_sha256": PRE_SHA, "exit": result,
               "execution": funding_witness(clock, ExecutionPolicy(35, 15, 2)),
               "held250": held_witness(), "uses_2026_outcomes": False}
    args.out.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print("PASS: Exit, 35 bps partial execution, T+2 and held250 clocks")


if __name__ == "__main__":
    main()
