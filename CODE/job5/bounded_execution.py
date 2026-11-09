"""Preserve required exit obligations and keep modeled corporate custody out of buying power."""
from collections import defaultdict
from dataclasses import asdict
from decimal import Decimal

from CODE.job5.execution import plan_tickets
from CODE.job5.isolated_source_gate import check
from CODE.job5.mixed_rights_continuation import decision as election_decision
from CODE.job5.proxy_pair_replay import ProxyBook
from CODE.job5.required_exit_continuation import required_order
from CODE.job5.v5_preopen_execution import InputGap, PreopenBook, valid_price


D = Decimal
ZERO = D(0)


class ContinuityBook(ProxyBook):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.required = {}
        self.deliveries = []
        self.custody = {}
        self.fractions = {}
        self.options = {}
        self.stock_fractions = {}
        self.elections = []
        self.residuals = []

    def stock_claim_value(self):
        free = sum((D(str(row["mark"])) * row["units"] for row in self.custody.values()), ZERO)
        return (free + sum((row["value"] for row in self.options.values()),ZERO)
                + sum((row["value"] for row in self.stock_fractions.values()),ZERO))

    def allocation_cap(self, cap):
        claim = self.stock_claim_value()
        if not claim:
            return cap
        ordinary = sum(D(str(self.marks[c])) * q for c, q in self.shares().items())
        available_base = self.economic() + ordinary
        total = available_base + claim + sum(self.fractions.values(), ZERO)
        return max(0., min(cap, float((D(str(cap))*total-claim)/available_base)))

    def prepare_elections(self, frame, signal, day):
        if not self.options:
            return
        observed = set(frame.loc[frame.observed_tradability_proxy,"code"])
        for code, row in sorted(self.options.items()):
            term = row["term"]
            if row["state"] != "OPTION" or day < term["start"]:
                continue
            if day > term["end"]:
                row.update(state="EXPIRED",value=ZERO)
                self.elections.append(dict(day=day,code=code,result="WINDOW_EXPIRED_UNELECTED"))
                continue
            if self.mark_dates.get(code) != signal or code not in observed or code in self.prior_route_blocks:
                self.elections.append(dict(day=day,code=code,result="STALE_OR_RESTRICTED"))
                continue
            spot = D(str(self.marks[code]))
            strike = D(term["strike"])
            cost = row["units"]*strike
            settled = self.bank - sum((v[1] for v in self.pending.values()), ZERO)
            ordinary = sum(D(str(self.marks[c]))*q for c,q in self.shares().items())
            stock_claim = self.stock_claim_value()
            nav = ordinary + self.economic() + stock_claim + sum(self.fractions.values(),ZERO)
            headroom = D(str(frame.G_deployable_cap.iloc[0]))*nav-ordinary-stock_claim
            result = election_decision(spot,strike,settled,headroom,cost)
            self.elections.append(dict(day=day,signal=signal,code=code,result=result,whole=row["units"],
                                       spot=spot,strike=strike,cost=cost,settled_free=settled,headroom=headroom))
            if result == "ELECT":
                self.bank -= cost
                row.update(state="PAID",value=row["units"]*spot)

    def preopen(self, frame, signal, day):
        self.prepare_elections(frame,signal,day)
        cap = float(frame.G_deployable_cap.iloc[0])
        red = cap == 0 and frame.G_state.eq("RED").all()
        inventory = self.shares()
        if red:
            for code in inventory:
                self.required.setdefault(code, day)
        if not self.required:
            return super().preopen(frame, signal, day)

        # The pending required exit carries with the original no-new-buy treatment.
        # A new cap does not erase the previous residual or grant a new buy.
        before_open, due, bank, power = self.preopen_funding(day)
        self.wallet["cash"] = float(self.economic())
        fresh = {c: self.marks[c] for c, flag in zip(frame.code, frame.observed_tradability_proxy, strict=True)
                 if flag and self.mark_dates.get(c) == signal and c not in self.prior_route_blocks}
        orders, reasons, intents = [], {}, {}
        for code, opened in sorted(self.required.items()):
            quantity = inventory[code]
            blocked = ("PREANNOUNCED_ROUTE_RESTRICTION" if code in self.prior_route_blocks
                       else "STALE_PRIOR_CLOSE" if code not in fresh else None)
            orders.append(required_order(code, quantity, fresh.get(code), blocked))
            reasons[code] = "G_REQUIRED_EXIT_CARRY"
            intents[code] = dict(shares=quantity, opened=opened, block=blocked, last_mark=self.marks[code],
                                 mark_date=self.mark_dates[code], eligible_prior_close=fresh.get(code))
        if self.arm == "held250-rule":
            self.held_preview = self.held_clock.preview([], feasibility_bypass=True), set(), True
        facts = PreopenBook.route(self, frame, signal, day, self.wallet, cap, facts_only=True)
        return dict(signal=signal, day=day, due=due, power=power, cap=cap,
                    plan=plan_tickets(self.policy, orders, power), accepted={}, released=self.released_lots(day),
                    choices={}, facts=facts, reasons=reasons, pools={}, promotion_codes=set(),
                    routing="G_REQUIRED_EXIT_CARRY", bank_before=bank, before_open=before_open,
                    prior_marks={c: fresh[c] for c in intents if c in fresh}, required_intent=intents)

    def validate_day(self, day, market, joint):
        for code in (self.custody.keys() | self.options.keys()) & joint.keys():
            raise InputGap(f"overlapping uncredited distributions: {day}/{code}")
        for code, term in joint.items():
            if code in self.shares() and not term["ex"] == day:
                raise InputGap(f"distribution date mismatch: {day}/{code}")

    def update_custody(self, ready, joint):
        day = ready["day"]
        for code, term in sorted(joint.items()):
            shares = self.shares().get(code, 0)
            if not shares:
                continue
            result = D(term["ratio"]) * shares
            whole, fraction = int(result), result - int(result)
            mark = self.marks.get(code)
            if not valid_price(mark):
                raise InputGap(f"stock distribution without an admissible mark: {day}/{code}")
            if "strike" in term:
                self.options[code] = dict(ex=day,term=term,units=whole,state="OPTION" if whole else "EXPIRED",
                                          value=whole*max(ZERO,D(str(mark))-D(term["strike"])))
                self.deliveries.append(dict(day=day,code=code,kind="OPTION_RECOGNIZE",
                                            shares=shares,whole=whole,fraction=fraction,mark=mark))
                continue
            claim = ZERO
            if "face" in term:
                claim = D(int(fraction * D(term["face"])))
                self.fractions[day,code] = claim
            elif fraction:
                self.stock_fractions[day,code] = dict(fraction=fraction,credit=term["credit_close"],value=fraction*D(str(mark)))
            if whole:
                self.custody[code] = dict(code=code, ex=day, credit=term["credit_close"], units=whole,
                                          source_sha256=term["source_sha256"], mark=mark)
            self.deliveries.append(dict(day=day, code=code, kind="RECOGNIZE", shares=shares,
                                        whole=whole, fraction=fraction, fraction_claim=claim, mark=mark))
        for (_,code), row in self.stock_fractions.items():
            if day <= row["credit"]:
                row["value"] = row["fraction"]*D(str(self.marks[code]))
        for code, option in sorted(self.options.copy().items()):
            term = option["term"]
            mark = D(str(self.marks[code]))
            if option["state"] == "OPTION":
                option["value"] = option["units"]*max(ZERO,mark-D(term["strike"]))
            elif option["state"] == "PAID":
                option["value"] = option["units"]*mark
                if day >= term["credit_close"]:
                    self.custody[code] = dict(code=code,ex=option["ex"],credit=term["credit_close"],
                                              units=option["units"],source_sha256=term["source_sha256"],mark=float(mark))
                    self.deliveries.append(dict(day=day,code=code,kind="PAID_ORDINARY_CONVERSION",
                                                whole=option["units"],mark=mark))
                    del self.options[code]
            else:
                del self.options[code]
        for code, row in sorted(self.custody.copy().items()):
            if valid_price(self.marks.get(code)):
                row["mark"] = self.marks[code]
            if day < row["credit"] or code not in self.shares() and len(self.shares()) >= 15:
                continue
            identity = f"CORPORATE_ACTION::FREE_STOCK::{row['ex']}::{row['credit']}::{code}"
            meta = dict(identity=identity, code=code, signal_date=row["ex"], accepted_entry_date=day,
                        origin_pool="ACTIVATION", entry_tier="UNAVAILABLE_FULL_UNIVERSE_NATIVE_TIER",
                        repeat_key=code+"::ACTIVATION", repeat_ordinal=0,
                        lifecycle_rule="J50-ISOLATED-CLOSE40-OBS20-V1", source_path="official-stock-distribution",
                        source_sha256=row["source_sha256"])
            lot_id = f"{identity}::{self.name}::{self.arm}"
            self.known[identity] = meta
            pool = "MAIN" if any(lot["accepted"]["code"] == code and lot["current_pool"] == "MAIN"
                                 for lot in self.wallet["lots"]) else "ACTIVATION"
            self.wallet["lots"].append(dict(lot_id=lot_id, accepted=meta, fill_date=day,
                                             quantity=row["units"], cost_basis=row["mark"],
                                             current_pool=pool, lifecycle_state="OPEN"))
            self.deliveries.append(dict(day=day, code=code, kind="RELEASE_AFTER_CLOSE",
                                        whole=row["units"], official_credit_close=row["credit"],
                                        lot_id=lot_id, mark=row["mark"]))
            del self.custody[code]
            # If there is already a required carry, delivered shares become subject to it.
            if self.required or ready["cap"] == 0:
                self.required.setdefault(code, day)

    def close(self, ready, frame, fees, checks, cash_actions):
        super().close(ready, frame, fees, checks, cash_actions)
        self.update_custody(ready, ready.get("joint", {}))
        last = self.daily[-1]
        stock_claim = self.stock_claim_value()
        fraction = sum(self.fractions.values(), ZERO)
        summary = self.snapshot(last["date"], last["decision_date"], last["due"], last["G_cap"],
                                last["confirmed_preopen_buying_power"], last["reserved_buying_power"], fees, checks)
        last.update(summary)
        last["nav"] += stock_claim + fraction
        last["stock_fraction"] = float((last["marked_holdings"]+stock_claim)/last["nav"])
        last.update(nonspendable_stock_claim=stock_claim, nonspendable_fraction_claim=fraction)
        if "required_intent" not in ready:
            return
        residual = self.shares()
        sold = defaultdict(int)
        for ticket in self.tickets[ready["first_ticket"]:]:
            if ticket["side"] == "SELL":
                sold[ticket["symbol"]] += ticket["filled"]
        for code, row in ready["required_intent"].items():
            remainder = row["shares"]-sold[code]
            delivered = sum(t["whole"] for t in self.deliveries if t["day"] == last["date"]
                            and t["kind"] == "RELEASE_AFTER_CLOSE" and t["code"] == code)
            check(remainder+delivered == residual.get(code, 0), "required carry share identity")
            self.residuals.append(row | dict(day=last["date"], code=code, filled=sold[code], remaining=remainder+delivered,
                                             marked=D(str(self.marks[code]))*(remainder+delivered)))
            if not remainder+delivered:
                del self.required[code]

    def finish_session(self, ready, frame, quotes, events, cash, joint, restricted):
        ready.update(joint=joint, first_ticket=len(self.tickets))
        self.finish(ready, frame, quotes, events, cash, restricted)

    def checkpoint(self):
        return {"wallet": self.wallet, "bank": self.bank, "pending": self.pending,
                "dividend": [(d, c, v) for (d, c), v in self.dividends.items()],
                "promotions": self.promotions, "known": self.known,
                "cap": self.previous_cap,
                "facts_csv": (self.previous_facts.to_csv(index=False, float_format="%.17g")
                              if self.previous_facts is not None else None),
                "marks": self.marks, "mark_dates": self.mark_dates, "required": self.required,
                "held_clock": asdict(self.held_clock),
                "exit_clocks": {k: asdict(v) for k, v in self.exit_clocks.items()},
                "custody": self.custody, "options": self.options,
                "stock_fractions": [(d,c,v) for (d,c),v in self.stock_fractions.items()], "fractions": [(d, c, v) for (d, c), v in self.fractions.items()]}
