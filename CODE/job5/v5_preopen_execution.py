"""Prior-close V5 research planning and a separate, funded integer execution stage."""

from bisect import bisect_right
from collections import defaultdict
from dataclasses import asdict
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
import math

import numpy as np
import pandas as pd

from CODE.job5.audit_2018_v5_funding import buying_power, money, post_due
from CODE.job5.execution import Order, observe_tickets, plan_tickets
from CODE.research.job4_rotation_execution import close_lots, derive_add_facts, new_wallet, wallet_value
from CODE.research.job4_rotation_feasible_band import guard_compatible_rebalance
from CODE.research.job4_rotation_replay import FEATURE_FIELDS, _prior, integrated_targets, score_observations


START = Decimal(1000000)
ZERO = Decimal(0)
CAPACITY = Decimal(".01")
LOT = 1000
TOL = Decimal(".00001")
PRIORITY = {"EXIT": 0, "G_REDUCTION": 1, "RISK_EXIT": 2, "REPLACEMENT": 3, "NEW_ENTRY": 4, "ADD": 4}


class InputGap(ValueError):
    """Required information is missing at a declared source boundary."""


def valid_price(value):
    return pd.notna(value) and math.isfinite(value) and value > 0


def limit_at_close(mark, side):
    """Frozen research price bounds using the equity tick table."""
    price = money(mark) * (Decimal("1.10") if side == "BUY" else Decimal(".90"))
    steps = ((10, ".01"), (50, ".05"), (100, ".10"), (500, ".50"), (1000, "1"))
    tick = next((Decimal(step) for upper, step in steps if price < upper), Decimal(5))
    rounding = ROUND_FLOOR if side == "BUY" else ROUND_CEILING
    return (price / tick).to_integral_value(rounding=rounding) * tick


def inventory(lots):
    result = defaultdict(int)
    for lot in lots:
        result[lot["accepted"]["code"]] += lot["quantity"]
    return dict(result)


def allocate_sale(lots, code, shares, released):
    """Exact released lots first; allocate other reductions pro rata with integer residues."""
    candidates = [lot for lot in lots if lot["accepted"]["code"] == code]
    if shares > sum(lot["quantity"] for lot in candidates):
        raise ValueError("sale exceeds actual shares")
    allocation = []
    for lot in candidates:
        if lot["lot_id"] in released and shares:
            amount = min(shares, lot["quantity"])
            lot["quantity"] -= amount
            shares -= amount
            allocation.append((lot["lot_id"], amount))
    if shares:
        total = sum(lot["quantity"] for lot in candidates)
        parts = [(lot, *divmod(shares * lot["quantity"], total)) for lot in candidates]
        extra = shares - sum(qty for _, qty, _ in parts)
        ranked = sorted(parts, key=lambda row: (-row[2], row[0]["lot_id"]))
        for i, (lot, qty, _) in enumerate(ranked):
            amount = qty + (i < extra)
            if amount:
                lot["quantity"] -= amount
                allocation.append((lot["lot_id"], amount))
    lots[:] = [lot for lot in lots if lot["quantity"]]
    return allocation


def fill_ticket(ticket, quote, used, upper, lower, *, capacity=CAPACITY):
    """Use the observed open for board lots and the observed close for odd-lot proxy fills."""
    if quote is None or not valid_price(quote["volume"]):
        return 0, None, "NO_OBSERVED_TRADE"
    price = quote["open"] if ticket.lot == "ROUND" else quote["close"]
    if not valid_price(price):
        return 0, None, "NO_OBSERVED_PRICE"
    price = money(price)
    if price < lower or price > upper:
        return 0, None, "OUTSIDE_PRIOR_CLOSE_PROXY_BOUNDS"
    adverse = upper if ticket.side == "BUY" else lower
    if price == adverse and all(valid_price(quote[k]) and money(quote[k]) == price
                               for k in ("open", "high", "low", "close")):
        return 0, None, "ADVERSE_ONE_PRICE_LOCK_PROXY"
    if (ticket.side == "BUY" and price > ticket.limit) or (ticket.side == "SELL" and price < ticket.limit):
        return 0, None, "LIMIT_NOT_MET"
    available = max(0, int(money(quote["volume"]) * capacity) - used)
    if ticket.lot == "ROUND":
        available = available // LOT * LOT
    shares = min(ticket.shares, available)
    return shares, price if shares else None, "VOLUME_CAP" if shares < ticket.shares else "FILLED"


class PreopenBook:
    def __init__(self, name, cell, records, events, bindings, calendar, policy):
        self.name = name
        self.cell, self.records, self.events, self.bindings = cell, records, events, bindings
        self.calendar, self.policy = calendar, policy
        self.bank = START
        self.pending, self.dividends = {}, {}
        self.rights = []
        self.wallet = new_wallet(float(START))
        self.marks, self.mark_dates, self.promotions, self.known = {}, {}, {}, {}
        self.previous_facts = self.previous_cap = None
        self.daily, self.tickets, self.settlements, self.intent_changes = [], [], [], []

    def shares(self):
        return inventory(self.wallet["lots"])

    def economic(self):
        return (self.bank + sum((r - p for r, p in self.pending.values()), ZERO)
                + sum(self.dividends.values(), ZERO))

    def mark(self, frame, day):
        for code, close in zip(frame.code, frame.close, strict=True):
            if valid_price(close):
                self.marks[code] = float(close)
                self.mark_dates[code] = day

    def initialize(self, frame, day):
        self.mark(frame, day)
        self.daily.append(self.snapshot(day, None, None, float(frame.G_deployable_cap.iloc[0]),
                                        START, ZERO, ZERO, {}))

    def settle(self, cutoff, phase, observed_on):
        for due in sorted(date for date in self.pending if date <= cutoff):
            credit, debit = self.pending[due]
            before = self.bank
            self.bank = post_due(self.pending, self.bank, due)
            self.settlements.append({"date": due, "observed_on": observed_on, "phase": phase,
                                     "receivable": credit, "payable": debit,
                                     "bank_before": before, "bank_after": self.bank})

    def pay_rights(self, cutoff, observed_on):
        for due, code in sorted(key for key in self.dividends if key[0] <= cutoff):
            amount = self.dividends.pop((due, code))
            self.bank += amount
            self.rights.append({"symbol": code, "date": due, "observed_on": observed_on,
                                "amount": amount, "kind": "DIVIDEND_PAYMENT"})

    def snapshot(self, day, signal, due, cap, power, reserved, fees, counts):
        qty = self.shares()
        marked = sum((money(self.marks[code]) * n for code, n in qty.items()), ZERO)
        nav = self.economic() + marked
        if nav <= ZERO:
            raise ValueError("nonpositive economic NAV")
        return {"date": day, "decision_date": signal, "due": due, "G_cap": cap,
                "bank": self.bank, "trade_receivable": sum((r for r, _ in self.pending.values()), ZERO),
                "trade_payable": sum((p for _, p in self.pending.values()), ZERO),
                "dividend_receivable": sum(self.dividends.values(), ZERO),
                "confirmed_preopen_buying_power": power, "reserved_buying_power": reserved,
                "fees": fees, "economic_cash": self.economic(), "nav": nav, "holdings": qty,
                "marked_holdings": marked, "stock_fraction": float(marked / nav),
                "stale_held_marks": {code: self.mark_dates[code] for code in qty if self.mark_dates[code] != day},
                "ticket_checks": counts}

    def released_lots(self, day):
        released = set()
        for lot in self.wallet["lots"]:
            lot_id = lot["lot_id"]
            linked = self.promotions.get(lot_id, lot["accepted"]["identity"])
            record = self.records.get(linked)
            if record and record["release_date"] <= pd.Timestamp(day):
                released.add(lot_id)
        return released

    def route(self, frame, signal, day, projected, cap, *, facts_only=False):
        state = wallet_value(projected, self.marks)
        held = defaultdict(list)
        for lot in projected["lots"]:
            held[lot["accepted"]["code"]].append(lot)
        f = frame[FEATURE_FIELDS].copy().reset_index(drop=True)
        missing = set(held) - set(f.code)
        if missing:
            placeholders = [dict(date=pd.Timestamp(signal), code=code, close=self.marks[code], open=np.nan,
                                 i_revenue_available=False, i_revenue_confirmed=False, research_feature_eligible=False,
                                 trend_valid=False, observed_tradability_proxy=False, main_entry_eligible=False,
                                 G_deployable_cap=cap, G_state="MISSING_OBSERVATION") for code in sorted(missing)]
            f = pd.concat([f, pd.DataFrame(placeholders).reindex(columns=f.columns)], ignore_index=True)
        quantities = state["quantities"]
        f["current_weight"] = f.code.map(quantities).fillna(0.) * f.code.map(self.marks).fillna(0.) / state["nav"]
        pools = {code: "MAIN" if any(lot["current_pool"] == "MAIN" for lot in lots) else "ACTIVATION"
                 for code, lots in held.items()}
        f["current_pool"] = f.code.map(pools).fillna("CASH_OR_UNHELD")
        f["legal"] = (f.research_feature_eligible & f.trend_valid) | f.current_pool.eq("MAIN")
        f["tradable"] = f.code.map(self.mark_dates).eq(signal) & f.observed_tradability_proxy
        source_tiers = f.tier_identity.copy()
        f["tier_identity"] = pd.Series(np.nan, index=f.index, dtype=object)
        accepted, choices = {}, {}
        for index in f.index[f.main_entry_eligible | f.current_weight.gt(0)]:
            code = f.at[index, "code"]
            options = []
            if f.at[index, "main_entry_eligible"]:
                identity = self.events.get((pd.Timestamp(signal), code, str(source_tiers.at[index])))
                if identity is None:
                    raise InputGap(f"MAIN flag lacks exact native decision/date/code/tier row: {code}")
                record = self.records[identity]
                source = record["metadata"]
                if record["release_date"] <= pd.Timestamp(day):
                    f.at[index, "main_entry_eligible"] = False
                else:
                    meta = self.known.get(identity, source | {"accepted_entry_date": day, "repeat_ordinal": 0})
                    options.append(meta)
                    choices[code] = meta
            for lot in held.get(code, ()):
                linked = self.promotions.get(lot["lot_id"])
                options.append(self.known[linked] if linked else lot["accepted"])
            if options:
                meta = max(options, key=lambda m: (_prior(m.get("native_tier", np.nan)), m["identity"]))
                accepted[code] = meta
                f.at[index, "tier_identity"] = meta.get("native_tier", np.nan)
        f["final_score"] = score_observations(f, i2=self.cell["i2"])
        f["repeat_multiplier"] = 1.
        f["final_rank"] = f.final_score.rank(method="min", ascending=False)
        facts = f[["code", "M_ret20", "i_revenue_confirmed", "final_rank", "main_entry_eligible"]].copy()
        if facts_only:
            return facts
        keys = ("concentration", "channel", "main", "activation", "hurdle")
        result = integrated_targets(f, cap=cap, **{key: self.cell[key] for key in keys})
        for row in result["targets"].loc[result["targets"].target_weight.gt(0)].itertuples():
            if row.code not in accepted:
                path, sha = self.bindings[int(signal[:4])]
                accepted[row.code] = {
                    "identity": f"ACTIVATION_BOOK_ROW::{sha}::{signal}::{row.code}", "code": row.code,
                    "signal_date": signal, "accepted_entry_date": day, "origin_pool": "ACTIVATION",
                    "entry_tier": "UNAVAILABLE_FULL_UNIVERSE_NATIVE_TIER", "repeat_key": row.code + "::ACTIVATION",
                    "repeat_ordinal": 0, "lifecycle_rule": "DAILY_ACTIVATION_QUALITY_AND_MAIN_RETURN",
                    "source_path": path, "source_sha256": sha,
                }
        return result, accepted, choices, facts

    def allocation_cap(self, cap):
        return cap

    def additional_sells(self, signal, day, fresh, excess, g_cap):
        return ()

    def buy_block_reason(self, code):
        return None

    def preopen_funding(self, day):
        before_open = (pd.Timestamp(day) - pd.Timedelta(days=1)).date().isoformat()
        prior_pending = self.pending.copy()
        prior_bank = post_due(prior_pending, self.bank, before_open)
        prior_bank += sum((amount for (due, _), amount in self.dividends.items() if due <= before_open), ZERO)
        due = self.calendar[bisect_right(self.calendar, day) + 1]
        power = buying_power(prior_bank, prior_pending, due, settled=self.name == "settled_cash")
        return before_open, due, prior_bank, power

    def preopen(self, frame, signal, day):
        """Build frozen intents using only the preceding frame and actual settled state."""
        before_open, due, prior_bank, power = self.preopen_funding(day)
        g_cap = float(frame.G_deployable_cap.iloc[0])
        cap = self.allocation_cap(g_cap)
        self.wallet["cash"] = float(self.economic())
        released = self.released_lots(day)
        fresh = {code: self.marks[code] for code, flag in zip(frame.code, frame.observed_tradability_proxy, strict=True)
                 if flag and self.mark_dates.get(code) == signal}
        preview_exit = close_lots(self.wallet, sorted(released), fresh, cost_bps=35.)
        projected = preview_exit["wallet"]
        routed, accepted, choices, facts = self.route(frame, signal, day, projected, cap)
        targets = derive_add_facts(routed["targets"], self.previous_facts, cap=cap,
                                   previous_cap=self.previous_cap, released_capital=0.)
        for index in targets.index[targets.delta.gt(1e-10)]:
            targets.at[index, "causal_facts"] = "PREOPEN_PRIOR_CLOSE_TARGET_DELTA"
        parameters = dict(band_policy=self.cell["g_band_policy"], cap=cap, decision_date=signal,
                          execution_date=day, next_session=day, accepted_identities=accepted,
                          cost_bps=35., no_trade_band_bps=self.cell["band"])
        try:
            try:
                preview = guard_compatible_rebalance(projected, targets, self.marks, **parameters)
            except ValueError as exc:
                if str(exc) != "actual simultaneous holdings exceed fifteen":
                    raise
                preview = guard_compatible_rebalance(projected, targets, self.marks,
                                                     **(parameters | {"no_trade_band_bps": 0.}))
                self.intent_changes.append({"date": day, "reason": "HOLDING_CAP_ROUTINE_BAND_FALLBACK"})
        except ValueError as exc:
            if "G infeasible" in str(exc) or str(exc) == "actual simultaneous holdings exceed fifteen":
                raise InputGap(f"prior-close execution guard: {exc}") from exc
            raise
        sells, buys, reasons, pools = defaultdict(int), {}, {}, {}
        for lot in self.wallet["lots"]:
            if lot["lot_id"] in released:
                code = lot["accepted"]["code"]
                sells[code] += lot["quantity"]
                reasons[code] = "EXIT"
        for action in preview["actions"]:
            code, reason = action["code"], action["reason"]
            if action["direction"] == "SELL":
                shares = math.ceil(abs(action["delta_quantity"]) - 1e-9) if reason == "G_REDUCTION" else math.floor(abs(action["delta_quantity"]) + 1e-9)
                sells[code] += shares
                reasons.setdefault(code, reason)
            elif sells.get(code, 0):
                self.intent_changes.append({"date": day, "symbol": code, "reason": "REENTRY_WITH_PENDING_EXIT"})
            else:
                buys[code] = math.floor(action["delta_quantity"] + 1e-9)
                reasons[code] = reason
        pools.update({row.code: row.target_pool for row in targets.itertuples()})
        before = wallet_value(self.wallet, self.marks)
        excess = max(0., before["stocks"] - cap * before["nav"])
        orders = []
        for code in sorted(sells, key=lambda k: (PRIORITY.get(reasons[k], 5), k)):
            count = min(self.shares()[code], sells[code])
            if not count:
                continue
            forced = reasons[code] == "G_REDUCTION" or excess > 1e-6
            if code in fresh:
                excess -= count * fresh[code]
            orders.append(Order(code, "SELL", count, limit_at_close(fresh[code], "SELL") if code in fresh else None,
                                LOT, forced=forced, preopen_block_reason=None if code in fresh else "STALE_PRIOR_CLOSE"))
        if excess > 1e-5 and not any(order.forced and order.preopen_block_reason for order in orders):
            self.intent_changes.append({"date": day, "reason": "INTEGER_G_RESIDUAL", "marked_excess": excess})
        for order in self.additional_sells(signal, day, fresh, excess, g_cap):
            orders.append(order)
            reasons[order.symbol] = "PASSIVE_CUSTODY_EXIT"
        for code in sorted(buys, key=lambda k: (PRIORITY.get(reasons[k], 5), k)):
            requested = buys[code]
            if not requested:
                continue
            limit = limit_at_close(fresh[code], "BUY")
            blocked = self.buy_block_reason(code)
            if blocked:
                orders.append(Order(code, "BUY", requested, limit, LOT, preopen_block_reason=blocked))
                continue
            current = plan_tickets(self.policy, orders, power)
            affordable = int((power - current.reserved_buying_power) // (limit + self.policy.fee(limit)))
            count = requested if current.required_g_tickets else min(requested, affordable)
            if count != requested:
                self.record_funding_clip(day, code, requested, count, limit,
                                         power - current.reserved_buying_power)
            if count:
                orders.append(Order(code, "BUY", count, limit, LOT))
        plan = plan_tickets(self.policy, orders, power)
        return dict(signal=signal, day=day, due=due, power=power, cap=g_cap, allocation_cap=cap, plan=plan,
                    accepted=accepted, released=released, choices=choices, facts=facts, reasons=reasons,
                    pools=pools, promotion_codes=routed["promotion_codes"], routing=routed["routing_phase"],
                    bank_before=prior_bank, before_open=before_open, prior_marks={order.symbol: fresh[order.symbol] for order in orders
                                                       if order.symbol in fresh})

    def record_funding_clip(self, day, code, requested, count, limit, cash_before_buy):
        self.intent_changes.append({"date": day, "symbol": code, "requested_shares": requested,
                                    "planned_shares": count, "limit": limit, "reason": "PREOPEN_BUYING_POWER"})

    def execute(self, ready, quotes, events, *, simulated_fill_capacity=CAPACITY):
        day, signal, due = (ready[key] for key in ("day", "signal", "due"))
        plan = ready["plan"]
        self.settle(ready["before_open"], "BEFORE_OPEN", day)
        self.pay_rights(ready["before_open"], day)
        if self.bank != ready["bank_before"]:
            raise ValueError("preopen bank projection differs from postings")
        economic = self.economic()
        total_fee, net_fill, buy_cash = ZERO, ZERO, ZERO
        filled, used = {}, defaultdict(int)
        for ticket, reason in plan.deferred:
            self.tickets.append(asdict(ticket) | {"date": day, "decision_date": signal, "filled": 0,
                                                 "status": "DEFERRED", "reason": reason})
        # Venue clock is primary. Within the venue, the frozen submission priority is unchanged.
        for i in sorted(range(len(plan.tickets)), key=lambda idx: (plan.tickets[idx].lot != "ROUND", idx)):
            ticket = plan.tickets[i]
            code = ticket.symbol
            mark = ready["prior_marks"][code]
            if code in events:
                count, price, reason = 0, None, "CORPORATE_ACTION_EXECUTION_BOUNDARY"
            elif ticket.side == "BUY" and code not in self.shares() and len(self.shares()) >= 15:
                count, price, reason = 0, None, "HOLDING_CAP_AFTER_UNFILLED_SELL"
            else:
                count, price, reason = fill_ticket(ticket, quotes.get(code), used[code],
                                                  limit_at_close(mark, "BUY"), limit_at_close(mark, "SELL"),
                                                  capacity=simulated_fill_capacity)
            filled[i] = count
            fee, allocations = ZERO, []
            if count:
                gross = count * price
                fee = self.policy.fee(gross)
                credit, debit = self.pending.get(due, (ZERO, ZERO))
                if ticket.side == "BUY":
                    meta = ready["accepted"][code]
                    self.known.setdefault(meta["identity"], meta)
                    self.wallet["fill_sequence"] += 1
                    lot_id = f"{meta['identity']}::{day}::{self.wallet['fill_sequence']}"
                    self.wallet["lots"].append({"lot_id": lot_id, "accepted": meta, "fill_date": day,
                        "quantity": count, "cost_basis": float(price), "current_pool": ready["pools"][code],
                        "lifecycle_state": "OPEN"})
                    allocations = [(lot_id, count)]
                    debit += gross + fee
                    buy_cash += gross + fee
                    net_fill -= gross + fee
                else:
                    allocations = allocate_sale(self.wallet["lots"], code, count, ready["released"])
                    credit += gross - fee
                    net_fill += gross - fee
                self.pending[due] = (credit, debit)
                used[code] += count
                total_fee += fee
            self.tickets.append(asdict(ticket) | {"date": day, "decision_date": signal, "prior_close": mark,
                "submitted_priority": i, "filled": count, "price": price, "fees": fee, "due": due if count else None,
                "status": "FILLED" if count == ticket.shares else "PARTIAL" if count else "UNFILLED",
                "reason": reason, "intent_reason": ready["reasons"][code], "lots": allocations})
        for lot in self.wallet["lots"]:
            code, lot_id = lot["accepted"]["code"], lot["lot_id"]
            pool = ready["pools"].get(code)
            if pool in {"MAIN", "ACTIVATION"} and lot_id not in ready["released"]:
                lot["current_pool"] = pool
            if code in ready["promotion_codes"] and lot["accepted"]["origin_pool"] == "ACTIVATION":
                meta = ready["choices"][code]
                self.known.setdefault(meta["identity"], meta)
                self.promotions.setdefault(lot_id, meta["identity"])
        if buy_cash > plan.reserved_buying_power or plan.reserved_buying_power > ready["power"]:
            raise ValueError(f"preopen funding reservation breached on {day}")
        self.settle(day, "CLOSE", day)
        if abs(self.economic() - economic - net_fill) > TOL:
            raise ValueError(f"cash and T+2 trade reconciliation failed on {day}")
        checks = observe_tickets(plan, filled)
        self.previous_facts, self.previous_cap = ready["facts"], ready.get("allocation_cap", ready["cap"])
        return total_fee, checks

    def close(self, ready, frame, fees, checks, cash_actions):
        day = ready["day"]
        economic_before = self.economic()
        total = ZERO
        held = self.shares()
        for action in cash_actions:
            code, pay = action["symbol"], action["payment_date"]
            shares = held.get(code, 0)
            if not shares:
                continue
            amount = shares * money(action["gross_cash_per_share"])
            if action.get("floor_to_whole_ntd"):
                amount = Decimal(int(amount))
            if (pay, code) in self.dividends:
                raise ValueError("duplicate dividend entitlement")
            self.dividends[pay, code] = amount
            total += amount
            self.rights.append({"symbol": code, "date": day, "payment_date": pay,
                                "shares": shares, "amount": amount, "kind": "EX_DATE_RECEIVABLE"})
        self.pay_rights(day, day)
        if abs(self.economic() - economic_before - total) > TOL:
            raise ValueError(f"dividend entitlement and cash payment did not reconcile on {day}")
        self.mark(frame, ready["day"])
        self.daily.append(self.snapshot(ready["day"], ready["signal"], ready["due"], ready["cap"],
                                        ready["power"], ready["plan"].reserved_buying_power, fees, checks) |
                          {"bank_preopen": ready["bank_before"], "routing_phase": ready["routing"]})
