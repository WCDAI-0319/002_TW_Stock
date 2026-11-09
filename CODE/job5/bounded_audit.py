"""Independently reconcile the new bounded account postings and custody lifecycle."""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal
import gzip
from pathlib import Path

import pandas as pd

from CODE.job5.bounded_checkpoint import load_journals
from CODE.job5.bounded_market import ROOT, cash_and_stock, precision_quotes, read_market
from CODE.job5.causal_industry_audit import reconcile
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.replay_v5_preopen_35bps import calendars, read, write
from CODE.research.job4_opportunity_book import load_book


D = Decimal
ZERO = D(0)


class ClaimsAudit:
    def __init__(self, result, joint, *, opening=None, outage=()):
        self.terms = joint
        self.outage = set(outage)
        opening = opening or {}
        self.free = {code: dict(units=row["units"], credit=row["credit"])
                     for code, row in opening.get("custody", {}).items()}
        self.options = {code: dict(units=row["units"], terms=row["term"], state=row["state"], value=D(row["value"]))
                        for code, row in opening.get("options", {}).items()}
        self.fraction = sum((D(value) for _, _, value in opening.get("fractions", ())), ZERO)
        self.stock_fractions = {(day, code): dict(units=D(row["fraction"]), credit=row["credit"], value=D(row["value"]))
                                for day, code, row in opening.get("stock_fractions", ())}
        self.events, self.elections = defaultdict(list), defaultdict(list)
        for event in result["deliveries"]:
            self.events[event["day"]].append(event)
        for row in result["elections"]:
            self.elections[row["day"]].append(row)

    def admitted(self, day, code):
        return code in self.terms[day]

    def before_open(self, day, signal, bank, shares, dues, dividends, marks, frame, restricted, cap):
        actual = self.elections.pop(day, [])
        events = []
        for code, r in sorted(self.options.items()):
            t = r["terms"]
            if r["state"] != "OPTION" or day < t["start"]:
                continue
            if day > t["end"]:
                r["state"] = "EXPIRED"
                events.append((code, "WINDOW_EXPIRED_UNELECTED"))
                continue
            if day in self.outage:
                continue
            if (code in restricted or code not in frame.index or
                    not bool(frame.at[code,"observed_tradability_proxy"])):
                events.append((code,"STALE_OR_RESTRICTED"))
                continue
            prior = D(str(frame.at[code,"close"]))
            exact(prior,marks[code],"election prior fresh mark")
            strike = D(t["strike"])
            cost = strike*r["units"]
            debt = sum((v[1] for v in dues.values()),ZERO)
            net_dues = sum((v[0]-v[1] for v in dues.values()),ZERO)
            ordinary = sum((marks[c]*qty for c,qty in (+shares).items()),ZERO)
            pending = sum((marks[c]*row["units"] for c,row in self.free.items()),ZERO)
            pending += sum((row["value"] for row in self.options.values()),ZERO)
            pending += sum((r["value"] for r in self.stock_fractions.values()),ZERO)
            nav = bank + net_dues + sum(dividends.values(),ZERO) + ordinary + pending + self.fraction
            room = D(str(cap))*nav - ordinary - pending
            result = ("NO_NET_PRIOR_CLOSE_SPREAD" if prior*(1-D(".0035")) <= strike else
                      "SETTLED_CASH_NET_OF_DEBITS" if bank-debt < cost else
                      "G_STOCK_HEADROOM" if room < cost else "ELECT")
            matching, = [a for a in actual if a["code"] == code]
            check(matching["signal"]==signal and matching["whole"]==r["units"], "election identity")
            exact(matching["cost"],cost,"subscription price and shares")
            exact(matching["settled_free"],bank-debt,"subscription settled funding")
            exact(matching["headroom"],room,"subscription G headroom")
            if result == "ELECT":
                bank -= cost
                r["state"] = "PAID"
                r["value"] = r["units"]*prior
            events.append((code,result))
        check(events == [(a["code"],a["result"]) for a in actual],"independent election decisions")
        return bank

    def after_close(self, day, shares, marks):
        expected = []
        actual = self.events.pop(day, [])
        for code, t in sorted(self.terms[day].items()):
            n = shares[code]
            if n <= 0:
                continue
            raw = n*D(t["ratio"])
            whole = int(raw)
            if "strike" in t:
                self.options[code] = {"units":whole,"terms":t,"state":"OPTION" if whole else "EXPIRED"}
                kind = "OPTION_RECOGNIZE"
            else:
                if whole:
                    self.free[code] = {"units":whole,"credit":t["credit_close"]}
                if "face" in t:
                    self.fraction += D(int((raw-whole)*D(t["face"])))
                elif raw>whole:
                    self.stock_fractions[day,code] = dict(units=raw-whole,credit=t["credit_close"],
                                                          value=(raw-whole)*marks[code])
                kind = "RECOGNIZE"
            expected.append((code,kind,whole))
            row, = [x for x in actual if x["kind"]==kind and x["code"]==code]
            exact(row["fraction"],raw-whole,"distribution fraction")
            check(row["shares"] == n,"distribution opening shares")
        for (_,code), r in self.stock_fractions.items():
            if day<=r["credit"]:
                r["value"] = r["units"]*marks[code]
        for code, r in sorted(self.options.copy().items()):
            term = r["terms"]
            if r["state"] == "OPTION":
                r["value"] = r["units"]*max(ZERO,marks[code]-D(term["strike"]))
            elif r["state"] == "PAID" and day < term["credit_close"]:
                r["value"] = r["units"]*marks[code]
            else:
                if r["state"] == "PAID":
                    self.free[code] = {"units":r["units"],"credit":term["credit_close"]}
                    expected.append((code,"PAID_ORDINARY_CONVERSION",r["units"]))
                del self.options[code]
        for code, r in sorted(self.free.copy().items()):
            if day < r["credit"] or not shares[code] and len(+shares)>=15:
                continue
            shares[code] += r["units"]
            expected.append((code,"RELEASE_AFTER_CLOSE",r["units"]))
            del self.free[code]
        check(expected == [(r["code"],r["kind"],r["whole"]) for r in actual],"independent custody bridge")
        stock = sum((marks[c]*r["units"] for c,r in self.free.items()),ZERO)
        return (stock + sum((r["value"] for r in self.options.values()),ZERO)
                + sum((r["value"] for r in self.stock_fractions.values()),ZERO)), self.fraction


def check_lots(result, opening):
    current = {r["lot_id"]:r["quantity"] for r in opening["remaining_lots"]}
    days = defaultdict(list)
    for t in result["tickets"]:
        if t["filled"]:
            days[t["date"]].append(t)
    releases = defaultdict(list)
    for row in result["deliveries"]:
        if row["kind"] == "RELEASE_AFTER_CLOSE":
            releases[row["day"]].append(row)
    for d in result["daily"]:
        day = d["date"]
        for row in days[day]:
            for lot, qty in row["lots"]:
                if row["side"] == "BUY":
                    check(lot not in current and qty>0,"duplicate executed buy lot")
                    current[lot] = qty
                else:
                    check(current[lot]>=qty>0,"sale exceeds specific lot")
                    current[lot] -= qty
                    if not current[lot]:
                        del current[lot]
        for delivery in releases[day]:
            lot = delivery["lot_id"]
            check(lot not in current and delivery["whole"]>0,"custody overlaps lot")
            current[lot] = delivery["whole"]
    check(current == {r["lot_id"]:r["quantity"] for r in result["checkpoint"]["wallet"]["lots"]},
          "remaining lot identity and size")


def check_required(result, archive, *, opening_required=(), outage=()):
    prior = archive["daily"][-1]
    residue = {code: prior["holdings"][code] for code in opening_required}
    outage = set(outage)
    journals, tickets = defaultdict(list),defaultdict(list)
    for row in result["residuals"]:
        journals[row["day"]].append(row)
    for ticket in result["tickets"]:
        tickets[ticket["date"]].append(ticket)
    for row in result["daily"]:
        date = row["date"]
        if row["routing_phase"] == "G_REQUIRED_EXIT_CARRY" or date in outage:
            expected = set(prior["holdings"]) if float(row["G_cap"]) == 0 else set(residue)
            receipt = {r["code"]:r for r in journals[date]}
            check(receipt.keys()==expected,"required names/continued exposure")
            check(not any(t["side"]=="BUY" for t in tickets[date]), "buy during required carry")
            residue = {}
            for code,r in receipt.items():
                check(r["shares"]==prior["holdings"][code] and r["remaining"]==row["holdings"].get(code,0),
                      "required opening/residual shares")
                if r["remaining"]:
                    residue[code] = r["remaining"]
        elif not residue:
            residue = {}
        else:
            raise ValueError("required residual disappeared from routing")
        # Newly credited ordinary shares can create additional required obligations.
        for release in result["deliveries"]:
            code = release["code"]
            if (release["day"]==date and release["kind"]=="RELEASE_AFTER_CLOSE" and
                    (row["routing_phase"]=="G_REQUIRED_EXIT_CARRY" or not row["G_cap"] or
                     date in outage and bool(receipt))):
                residue[code] = row["holdings"][code]
        prior = row
    return dict(required_sessions=len(journals),terminal_required=residue)


def run(runtime, old, overall, out, branch):
    x = read(runtime/f"continuity-{branch}-summary.json")
    _, archives = load_journals()
    dates, settle = calendars(ROOT)
    known, restricted, events, _, _ = read_market(runtime, old, overall, dates)
    cash, joint = cash_and_stock(runtime, old, overall, events)
    to = max(x["last_by_mode"].values())
    market = pd.concat([load_book(ROOT,y) for y in range(2018,int(to[:4])+1)],ignore_index=True)
    tape = {d.date().isoformat():f.set_index("code") for d,f in market.groupby("date")}
    for day in ("2019-05-13","2021-05-20"):
        if day in tape:
            for code, quote in precision_quotes(day,{}).items():
                for col,v in quote.items():
                    tape[day].at[code,col] = v
    audited = {}
    retained_file = runtime/"continuity-retained-summary.json"
    retained = read(retained_file) if branch!="retained" and retained_file.is_file() else x
    for label,row in x["accounts"].items():
        arm,mode = label.split("/")
        archive = archives[arm,mode]
        start = archive["daily"][-1]["date"]
        prior = dict(archive,pending_at_end=archive["pending"])
        file = runtime/row["ledger"]
        check(digest(file)==row["sha256"],"fresh continuation ledger changed")
        result = read(file)
        dates_in_delta = [a["date"] for a in result["daily"]]
        review = ClaimsAudit(result,joint)
        receipt = reconcile(result,prior,tape,settle,mode,known,restricted,
                            {day:set(events[day]) for day in dates_in_delta},cash,rights_audit=review)
        check(not review.events and not review.elections, "unprocessed custody journal")
        check_lots(result,archive)
        required = check_required(result,archive)
        canonical = retained["accounts"][label]
        archive_name = canonical["ledger"] if row["sha256"]==canonical["sha256"] else file.name
        compressed = out/(Path(archive_name).stem+".json.gz")
        compressed.write_bytes(gzip.compress(file.read_bytes(),mtime=0))
        audited[label] = dict(receipt, opening=start, ledger=compressed.name, raw_sha256=row["sha256"],
                               gzip_sha256=digest(compressed), **required)
        print(label,receipt["new_sessions"],receipt["last"],receipt["nav"],required,flush=True)
    name = "bounded-continuation-audit" + ("" if branch=="retained" else "-"+branch) + ".json"
    write(out/name,dict(x,reconciliation=audited))


def main():
    p=ArgumentParser(description=__doc__)
    for n in ("runtime","old-runtime","overall-runtime","out"):
        p.add_argument("--"+n,type=Path,required=True)
    p.add_argument("--branch",default="retained")
    a=p.parse_args()
    run(a.runtime,a.old_runtime,a.overall_runtime,a.out,a.branch)


if __name__ == "__main__":
    main()
