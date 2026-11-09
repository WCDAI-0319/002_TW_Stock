"""Continue the four independently audited accounts through admitted full-period inputs."""

import argparse
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal, ROUND_DOWN
from pathlib import Path
import json
import re
import time

import pandas as pd

from CODE.job5.entitlement_control_ledger import (
    EntitlementBook, ROOT as PREFIX, listed_quotes, official_quotes, otc_quotes, startup,
)
from CODE.job5.overall_market_sources import FIRST, LAST, LISTED, LOCAL, inspect
from CODE.job5.passive_delivery_continuation import pack
from CODE.job5.replay_v5_4976_rights_continuation import require, session
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import frames, metrics, write
from CODE.job5.required_exit_continuation import read_exact, restore_progress
from CODE.job5.v5_preopen_execution import InputGap, money
from CODE.research.job4_rotation_metrics import _benchmark


ROOT = Path("RESULTS/JOB5-J50-OVERALL-BASELINE-COMPLETION-20261109/EVIDENCE")
PREFIX_LEDGER = Path("DATA/local/job5-entitlement-verified")
PREFIX_SUMMARY = "ffe66c2fa7acabf0db9b8aad7553c9d52e518cd45b0c35b2cee45b166d1a03c9"
PREFIX_POLICY = "0c05d05a52e0f28140f20fd6e8b51726d9c86fe3a861f78b3e9fb3ae0719ad4e"
PREFIX_TERMS = "ec6864abca71f2298e301d270f4d4adb82ace3b09d95155dbed3014715f8c67d"
BENCHMARK_HALT = {"2025-06-11","2025-06-12","2025-06-13","2025-06-16","2025-06-17"}
JOURNALS = ("daily", "tickets", "settlements", "rights", "delivery_events", "rights_journal",
            "exit_events", "intent_changes", "coverage", "subscription_events")
BALANCES = ("wallet", "joint", "bank", "claim", "stock_units", "stock_mark", "credited", "released",
            "exit_only", "exit_opened", "known", "pending", "dividends", "previous_facts",
            "previous_cap", "promotions", "marks", "mark_dates")


def roc(raw):
    y, m, d = map(int, re.findall(r"\d+", raw))
    return f"{1911+y if y < 1911 else y:04}-{m:02}-{d:02}"


def rows(j):
    return j.get("tables", [j])[0]["data"]


def event_rows(raw, otc):
    for r in rows(raw):
        code = r[1].strip()
        if not re.fullmatch(r"\d{4}", code):
            continue
        day = roc(r[0])
        if otc:
            kind = r[8].strip()
            cash, free, subscription = r[13], r[14], r[20]
            strike = r[16]
        else:
            kind = r[6].strip()
            cash, free, subscription, strike = (r[5], "0", "0", "0") if kind == "息" else (None,)*4
        yield day, code, dict(venue="TPEx" if otc else "TWSE", kind=kind, cum_close=r[3], reference=r[4],
                             cash_rate=cash, free_per_1000=free, subscription_per_1000=subscription, strike=strike)


def disposition(raw, otc):
    for r in rows(raw):
        if not re.fullmatch(r"\d{4}", r[2].strip()):
            continue
        term = re.findall(r"\d{3}/\d{2}/\d{2}", r[5 if otc else 6])
        if len(term) != 2:
            raise InputGap("DISPOSITION_PERIOD_UNPARSED:" + r[2])
        yield r[2].strip(), roc(r[1]), roc(term[0]), roc(term[1])


class Market:
    def __init__(self, repo, manifest, dates, altered=None):
        self.repo, self.manifest = repo, manifest
        self.events, self.special, self.witnesses = defaultdict(dict), defaultdict(set), {}
        self.years = set()
        self.reductions = []
        self.altered_manifest = altered
        self.altered_pins = json.loads(altered.read_bytes()) if altered and altered.is_file() else {}
        source = manifest["reports"]
        for year in range(2021, 2026):
            keys = [f"{venue}-events-{year}" for venue in ("otc", "twse")]
            keys += [f"{venue}-disposal-{year}-{m:02}" for venue in ("otc", "twse") for m in (1,4,7,10)]
            if any("sha256" not in source.get(k,{}) for k in keys):
                continue
            self.years.add(str(year))
            for key in keys:
                j = read_exact(repo/LOCAL/(key+".json"), source[key]["sha256"], "OFFICIAL_MARKET_HASH:"+key)
                if "-events-" in key:
                    for day, code, term in event_rows(j,key.startswith("otc")):
                        require(code not in self.events[day], "SAME_DAY_EVENT_COLLISION:"+day+":"+code)
                        self.events[day][code] = term | {"source":key, "sha256":source[key]["sha256"]}
                else:
                    for code, announcement, start, stop in disposition(j,key.startswith("otc")):
                        for signal, day in zip(dates, dates[1:]):
                            if announcement <= signal and start <= day <= stop:
                                self.special[day].add(code)

    def altered_routes(self, day):
        pins={}
        restricted=set()
        for venue in ("otc","twse"):
            k=f"{venue}-altered-{day}"
            p=self.repo/LOCAL/(k+".json")
            deadline=time.monotonic()+35
            while not p.is_file() and not self.altered_manifest.is_file() and time.monotonic()<deadline:
                time.sleep(.25)
            require(p.is_file(), "ALTERED_ROUTE_TABLE_MISSING:"+k)
            raw=p.read_bytes()
            inspect(raw,k)
            sha=digest(p)
            expect=self.altered_pins.get(k)
            require(not expect or expect.get("sha256")==sha, "ALTERED_ROUTE_TABLE_HASH:"+k)
            pins[k]=sha
            for row in rows(json.loads(raw)):
                c=row[0].strip()
                if not re.fullmatch(r"\d{4}",c):
                    continue
                if venue=="twse" or any(row[i].strip() in {"Y","Ｙ"} for i in (2,3,4,6)):
                    restricted.add(c)
        self.special[day].update(restricted)
        return pins

    def quotes(self, day):
        require(day[:4] in self.years, "YEAR_EVENT_OR_ROUTE_COVERAGE_MISSING:"+day[:4])
        key = "otc-daily-"+day
        rec = self.manifest["reports"].get(key,{})
        require("sha256" in rec, "OTC_DAILY_SOURCE_NOT_ADMITTED:"+day)
        file = self.repo/LISTED/("mi_index_"+day.replace("-","")+".html")
        require(file.is_file(), "LISTED_DAILY_SOURCE_NOT_ADMITTED:"+day)
        listed_sha = self.manifest["listed_archive"]["sha256_by_day"].get(day)
        require(listed_sha is not None, "LISTED_DAILY_HASH_NOT_PINNED:"+day)
        a = listed_quotes(file, listed_sha, benchmark_halted=day in BENCHMARK_HALT)
        b = otc_quotes(self.repo/LOCAL/(key+".json"), rec["sha256"])
        require(not a.keys() & b.keys(), "VENUE_CODE_COLLISION:"+day)
        self.witnesses[day] = {"listed":listed_sha,"otc":rec["sha256"],"counts":[len(a),len(b)]}
        if self.altered_manifest:
            self.witnesses[day]["altered"] = self.altered_routes(day)
        for event in self.reductions:
            if event["halt_from"] <= day <= event["halt_through"]:
                code=event["code"]
                require(not a.get(code) and not b.get(code), "PUBLISHED_HALT_TAPE_CONFLICT:"+code)
                a.setdefault(code,None)
        return a | b, set(b)


class OverallBook(EntitlementBook):
    def close(self, ready, frame, fees, checks, cash_actions):
        # 2641 finished in the immutable prefix. Later generic entitlements do not reuse its journal.
        super(EntitlementBook, self).close(ready, frame, fees, checks, cash_actions)
        self.daily[-1]["custody"] = deepcopy(self.credited)

        day = ready["day"]
        for code, term in self.joint_terms.items():
            paid = self.joint.get(code, {}).get("paid", 0)
            if paid and day == term.get("certificate_listing"):
                require(code not in self.credited, "CERTIFICATE_MUST_NOT_BE_ORDINARY_CUSTODY:"+code)
                self.rights_journal.append(dict(code=code,date=day,event="UNROUTABLE_CERTIFICATE_CUSTODY",
                                                shares=paid,ordinary_orderable=False))

    def delivery_lot(self, code, row):
        lot = super().delivery_lot(code,row)
        if "overall_term" in self.joint_terms.get(code, {}):
            lot["accepted"]["source_path"] = (ROOT/"corporate-source-manifest.json").as_posix()
        elif code in self.entitlement_sources and code != "2641":
            lot["accepted"]["source_path"] = (PREFIX/self.entitlement_sources[code][0]).as_posix()
        return lot

    def apply_reduction(self, rule, day, signal):
        code = rule["code"]
        lots = [x for x in self.wallet["lots"] if x["accepted"]["code"] == code]
        if not lots:
            return
        require(rule["known"] <= signal and code not in self.credited and
                not any(self.joint.get(code,{}).get(k) for k in ("free","paid")), "REDUCTION_OPEN_TERMS:"+code)
        ratio = Decimal(rule["share_ratio"])
        old = sum(x["quantity"] for x in lots)
        entitled = old*ratio
        whole, fraction = int(entitled),entitled%1
        remaining = whole
        allocations = []
        assigned = [(x, x["quantity"]*ratio) for x in lots]
        for x,q in assigned:
            x["quantity"] = int(q)
            remaining -= x["quantity"]
        for x,_ in sorted(assigned,key=lambda a:(-(a[1]%1),a[0]["lot_id"]))[:remaining]:
            x["quantity"] += 1
        for x,_ in assigned:
            x["cost_basis"] = float(Decimal(str(x["cost_basis"]))/ratio)
            allocations.append([x["lot_id"],x["quantity"]])
        self.wallet["lots"][:] = [x for x in self.wallet["lots"] if x["quantity"]]
        upper = Decimal(int(fraction*Decimal(rule["fraction_face"])))
        if upper:
            self.dividends["9999-12-31",code] = upper
        self.marks[code] = float(Decimal(str(self.marks[code]))/ratio)
        self.rights_journal.append(dict(code=code,date=day,event="CAPITAL_REDUCTION",old=old,new=whole,
            ratio=ratio,fraction=fraction,fraction_cash_upper=upper,bank_credit=0,allocations=allocations))

    def preopen(self, frame, signal, day):
        # An observed carrier bar cannot route an order if the official prior route/quote is missing.
        fresh = set(frame.loc[frame.observed_tradability_proxy, "code"])
        blocked = fresh - self.prior_tape.keys()
        blocked |= {c for c in fresh & self.prior_tape.keys() if not self.prior_tape[c]}
        if blocked:
            frame = frame.copy()
            frame.loc[frame.code.isin(blocked), "observed_tradability_proxy"] = False
        return super().preopen(frame,signal,day)


def restore_prefix(repo, market, evidence, prior_terms, prior):
    policy = read_exact(repo/PREFIX/"preregistered-entitlement-policy.json", PREFIX_POLICY, "PREFIX_POLICY", normalize=True)
    first = "2021-09-03"
    a, _ = official_quotes(repo, first, evidence["dates"][first])
    books, histories, inputs, dates, _ = startup(repo, policy, evidence, {first:a}, book_type=OverallBook)
    cursors = restore_progress(repo, books, inputs,
        {"paths":{k:v | {"gap":v["stop"]} for k,v in prior["paths"].items()}}, PREFIX_LEDGER)
    for name, book in books.items():
        histories[name] += book.daily
        require(len(histories[name]) == 1143 and cursors[name] == (first,FIRST), "PREFIX_1143_CLOCK")
        require(not book.joint["2641"]["paid"], "PREFIX_CERTIFICATE_NOT_CLOSED")
        for attr in JOURNALS:
            setattr(book,attr,[])
        book.prior_tape = a
        for term in prior_terms["free_stock"]:
            code=term["code"]
            book.joint_terms[code]=term | {"delivery_source_sha256": PREFIX_TERMS}
            book.entitlement_sources[code]=("late-august-september-held-terms.json", PREFIX_TERMS)
        for code in book.joint_terms:
            book.tape.setdefault(code,{})
            if a.get(code):
                book.tape[code][first]={"close":a[code]["close"]}
    return books, histories, inputs, dates, a


def cash_rate_agrees(filing, reported):
    reported=money(reported)
    value=money(filing)
    precision=Decimal(1).scaleb(reported.as_tuple().exponent)
    return abs(value-reported) <= precision/2 or value.quantize(precision,rounding=ROUND_DOWN)==reported


def check_cash(row, market):
    day, code = row["ex_date"], row["symbol"]
    exact = market.events[day].get(code)
    require(exact is not None and row["payment_date"] >= day, "CASH_TERMS_DATE:"+day+":"+code)
    require(exact["cash_rate"] is not None and cash_rate_agrees(row["gross_cash_per_share"],exact["cash_rate"]) and
            not money(exact["free_per_1000"]) and not money(exact["subscription_per_1000"]),
            "PURE_CASH_TERMS_CONFLICT:"+day+":"+code)


def run(repo, out, source_path, terms_path, terms_sha, prior_stage=None, altered=None):
    require(out.is_relative_to(repo/"DATA/local") and not out.exists(), "FRESH_IGNORED_OUTPUT_REQUIRED")
    src = json.loads(source_path.read_bytes())
    prior = read_exact(repo/PREFIX/"entitlement-summary.json", PREFIX_SUMMARY, "PREFIX_SUMMARY", normalize=True)
    ev = read_exact(repo/PREFIX/"august-source-matrix.json", prior["market_sha256"], "PREFIX_MARKET", normalize=True)
    prior_terms = read_exact(repo/PREFIX/"late-august-september-held-terms.json", PREFIX_TERMS, "PREFIX_TERMS", normalize=True)
    extra = read_exact(terms_path, terms_sha, "NEW_TERMS_HASH", normalize=True)
    books, histories, inputs, dates, before_tape = restore_prefix(repo, src, ev, prior_terms, prior)
    market = Market(repo, src, dates, altered)
    market.reductions = extra.get("reductions",[])
    cash = defaultdict(dict)
    for row in extra.get("cash", []):
        check_cash(row, market)
        cash[row["ex_date"]][row["symbol"]] = row
    dated_joint = {(t["ex"],t["code"]): t | {"delivery_source_sha256":terms_sha,"overall_term":True}
                   for t in extra.get("joint", [])}
    for book in books.values():
        for (day,code), rule in dated_joint.items():
            if day < FIRST and code in book.joint_terms:
                book.joint_terms[code]=rule
    stops = {}
    start = dict.fromkeys(books,FIRST)
    if prior_stage:
        loc, sha = Path(prior_stage[0]), prior_stage[1]
        require(loc.parts[:2] == ("DATA","local"), "STAGE_PATH")
        staged=read_exact(repo/loc/"overall-summary.json",sha,"STAGE_SUMMARY_HASH")
        cursors=restore_progress(repo,books,inputs,{"paths":{
            k:r | {"gap":r["stop"]} for k,r in staged["paths"].items()}},loc)
        if altered:
            require(all("altered" in w for w in staged["market_witnesses"].values()),
                    "PRIOR_STAGE_ROUTE_COVERAGE_MISSING")
        market.witnesses.update(staged["market_witnesses"])
        for k,(last,nxt) in cursors.items():
            old=read_exact(repo/loc/(k+".json"),staged["paths"][k]["ledger_sha256"],"STAGE_LEDGER_HASH")
            books[k].coverage = old["coverage"]
            for (day,code),rule in sorted(dated_joint.items()):
                if day <= last and code in books[k].joint:
                    books[k].joint_terms[code]=rule
                    books[k].tape.setdefault(code,{})
            if nxt is None:
                stops[k]=staged["paths"][k]["stop"]
            start[k]=nxt
    start_index=dates.index(min(d for d in start.values() if d))
    source = frames(repo, dates, first_index=start_index-1)
    _, previous = next(source)
    previous_day=dates[start_index-1]
    if previous_day >= FIRST:
        before_tape,_=market.quotes(previous_day)
    for day, frame in source:
        signal = previous.date.iloc[0].date().isoformat()
        if day > LAST:
            break
        market_gap = None
        try:
            quote, otc = market.quotes(day)
        except InputGap as exc:
            market_gap = str(exc)
        for name, book in books.items():
            if name in stops or day < start[name]:
                continue
            state = {k:deepcopy(getattr(book,k)) for k in BALANCES}
            sizes = {k:len(getattr(book,k)) for k in JOURNALS}
            opening = book.shares()
            try:
                require(not market_gap, market_gap)
                book.official, book.special, book.prior_tape = quote, market.special[day], before_tape
                for reduction in market.reductions:
                    if reduction["resumes"] == day:
                        book.apply_reduction(reduction,day,signal)
                require(previous.source_cutoff.eq("DATE_CLOSE").all() and
                        previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "PRIOR_CLOCK")
                held = opening.keys() | book.credited.keys()
                missing = held - quote.keys()
                require(not missing, "HELD_OFFICIAL_TAPE_MISSING:"+",".join(sorted(missing)))
                action = market.events[day]
                terms = cash[day].copy()
                for code in held & action.keys():
                    rule = dated_joint.get((day,code))
                    if rule:
                        active = book.joint.get(code,{})
                        require(not any(active.get(k) for k in ("free","paid")) and
                                code not in book.credited, "SECOND_JOINT_EVENT_OVERLAPS:"+code)
                        book.joint_terms[code]=rule
                        book.tape.setdefault(code,{})
                        terms[code]={"symbol":code}
                unknown = held & action.keys() - terms.keys()
                require(not unknown, "HELD_CORPORATE_ACTION_TERMS:"+",".join(sorted(unknown)))
                for code, rule in book.joint_terms.items():
                    if before_tape.get(code):
                        book.tape[code][signal]={"close":before_tape[code]["close"]}
                    if quote.get(code):
                        book.tape[code][day]={"close":quote[code]["close"]}
                    if book.joint.get(code,{}).get("elect") and rule["window_start"] == day:
                        require(rule.get("paid_credit") != "9999-12-31" or not rule.get("option_only"),
                                "SUBSCRIPTION_CUSTODY_AND_CONVERSION_TERMS:"+code)
                book.coverage.append(dict(date=day, listed=sorted(held-otc), otc=sorted(held&otc),
                                          disposed=sorted(held&book.special), action=sorted(held&action.keys()),
                                          no_trade=sorted(c for c in held if not quote[c])))
                book.release_to_wallet(signal,day)
                session(book, previous, frame, day, set(action), terms)
            except InputGap as exc:
                for key,value in state.items():
                    setattr(book,key,value)
                for key,size in sizes.items():
                    del getattr(book,key)[size:]
                hits = market.events[day]
                stops[name] = dict(date=day, field=str(exc), holdings=opening,
                                   events={c:hits[c] for c in opening.keys() & hits.keys()},
                                   last_buying_power="UNKNOWN")
        if len(stops) == len(books):
            break
        previous, before_tape = frame, quote
        if day.endswith(("03-31","06-30","09-30","12-30")):
            print("verified cursor",day,flush=True)
    if altered and altered.is_file():
        final_route = json.loads(altered.read_bytes())
        require(all(final_route[k].get("sha256")==sha for w in market.witnesses.values()
                    for k,sha in w.get("altered",{}).items()), "ALTERED_MANIFEST_READBACK_MISMATCH")
    out.mkdir(parents=True)
    common = min(len(b.daily) for b in books.values())
    benchmark = _benchmark(repo, dates)
    result = {"preserved":1143, "extension_common":common, "source_manifest_sha256":digest(source_path),
              "terms_sha256":terms_sha,"market_witnesses":market.witnesses,"paths":{}}
    if altered and altered.is_file():
        result["altered_manifest_sha256"]=digest(altered)
    elif altered:
        result["altered_manifest_status"]="CAPTURE_IN_PROGRESS_UNPUBLISHED_CHECKPOINT"
    for name, book in books.items():
        for file, sha in inputs[name].items():
            require(digest(repo/file) == sha, "SAVED_PREFIX_HASH:"+file)
        last = book.daily[-1] if book.daily else histories[name][-1]
        stop = stops.get(name, {"date":None, "field":"RESEARCH_WINDOW_END", "holdings":book.shares()})
        check = pack(book,last,stop["date"]) | dict(joint_rights=book.joint,exit_opened=book.exit_opened)
        fields = dict(checkpoint=check,daily=book.daily,tickets=book.tickets,settlements=book.settlements,
                      cash_rights=book.rights,deliveries=book.delivery_events,rights_journal=book.rights_journal,
                      exit_events=book.exit_events,coverage=book.coverage)
        result["paths"][name] = dict(last=last,stop=stop,new_sessions=len(book.daily),
            ledger_sha256=write(out/(name+".json"),fields),inputs_sha256=inputs[name],
            matched=metrics(histories[name]+book.daily[:common],benchmark),
            supported=metrics(histories[name]+book.daily,benchmark))
    print(write(out/"overall-summary.json",result))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--market", type=Path, required=True)
    parser.add_argument("--terms", type=Path, required=True)
    parser.add_argument("--terms-sha", required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--previous", nargs=2, metavar=("LOCATION","SHA256"))
    parser.add_argument("--altered",type=Path)
    args = parser.parse_args()
    try:
        run(Path.cwd(), args.out.resolve(), args.market, args.terms, args.terms_sha, args.previous, args.altered)
    except InputGap as exc:
        print("STOP",exc)
        raise SystemExit(2)
