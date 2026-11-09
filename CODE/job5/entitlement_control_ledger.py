"""Continue frozen four-path research accounts through evidenced entitlement transitions."""

import argparse
from collections import defaultdict
from copy import deepcopy
from html import unescape
import json
from pathlib import Path
import re

import pandas as pd

from CODE.job5.mixed_rights_continuation import MixedBook
from CODE.job5.passive_delivery_continuation import pack
from CODE.job5.replay_v5_4976_rights_continuation import require, session
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import frames, metrics, write
from CODE.job5.required_exit_continuation import RequiredExitBook, read_exact, restore_progress
from CODE.job5.trading_resumption_continuation import (
    ROOT as PRIOR, ResumptionBook, exact_quote, open_books, validated_policy,
)
from CODE.job5.v5_preopen_execution import InputGap, ZERO, money
from CODE.research.job4_rotation_metrics import _benchmark


ROOT = Path("RESULTS/JOB5-V5-T2-ENTITLEMENT-AND-CONTROL-LEDGER-20261109/EVIDENCE")
SOURCE = Path("DATA/local/job5-entitlement-meta")
SAVED = Path("DATA/local/job5-v5-t2-trading-resumption-cash-events")
POLICY_SHA = "0c05d05a52e0f28140f20fd6e8b51726d9c86fe3a861f78b3e9fb3ae0719ad4e"
CODE = "2641"


def otc_quotes(path, sha):
    payload = read_exact(path, sha, "TPEx_DAILY_SOURCE_HASH")
    tables = payload["tables"]
    assert tables and tables[0]["data"]
    out = {}
    for row in tables[0]["data"]:
        code = row[0].strip()
        if not re.fullmatch(r"[0-9]{4}", code):
            continue
        values = [x.replace(',', '').strip() for x in row]
        out[code] = exact_quote(values) if all(re.fullmatch(r'\d+(?:\.\d+)?', values[i]) for i in (2,4,5,6)) else None
    return out


def listed_quotes(path, sha, *, benchmark_halted=False):
    require(digest(path) == sha, "TWSE_DAILY_SOURCE_HASH")
    text = path.read_text(encoding="utf8")
    table = re.findall(r"<table\b[^>]*>(.*?)</table>", text, re.I | re.S)[-1]
    out = {}
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", table, re.I | re.S):
        vals = [unescape(re.sub(r"<[^>]+>", "", x)).strip() for x in
                re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.I | re.S)]
        if len(vals) < 9 or not re.fullmatch(r"[0-9]{4}", vals[0]):
            continue
        volume = int(vals[2].replace(",", ""))
        out[vals[0]] = dict(zip(("open","high","low","close","volume"),
                               [money(v.replace(',', '')) for v in vals[5:9]]+[volume], strict=True)) if volume and all(
                                   re.fullmatch(r'[\d,]+(?:\.\d+)?', v) for v in vals[5:9]) else None
    require(len(out) > 900 and ("0050" in out or benchmark_halted), "TWSE_DAILY_TABLE_SHAPE")
    return out


def official_quotes(repo, day, receipt):
    otc = otc_quotes(repo/SOURCE/(day+".json"), receipt["tpex"]["sha256"])
    listed = listed_quotes(repo/receipt["twse_path"], receipt["twse_sha256"])
    require(not (otc.keys() & listed.keys()), "VENUE_CODE_COLLISION")
    return otc | listed, otc.keys()


class EntitlementBook(ResumptionBook):
    def configure(self, evidence, quotes, source_sha):
        self.cert = evidence["certificate"]
        self.free = evidence["free_stock"]
        self.entitlement_sources = {c: ("august-source-matrix.json", source_sha) for c in (CODE, self.free["code"])}
        self.cert_state = "PAID_CLAIM"
        self.cert_events = []
        self.coverage = []
        self.joint_terms = self.joint_terms | {
            CODE: self.paid_terms, self.free["code"]: self.free | {"delivery_source_sha256": source_sha},
        }
        self.tape = self.tape | {c: {d: {"close": q[c]["close"]} for d, q in quotes.items() if q.get(c)}
                                 for c in (CODE, self.free["code"])}

    def preopen(self, frame, signal, day):
        if self.special:
            frame = frame.copy()
            frame.loc[frame.code.isin(self.special), "observed_tradability_proxy"] = False
        return RequiredExitBook.preopen(self, frame, signal, day)

    def validate_close(self, frame):
        return RequiredExitBook.validate_close(self, frame)

    def execute(self, ready, quotes, events):
        symbols = {t.symbol for t in ready["plan"].tickets}
        missing = symbols - self.official.keys()
        require(not missing, "ORDINARY_ORDER_OFFICIAL_ROUTE_MISSING:" + ",".join(sorted(missing)))
        require(not symbols & self.special, "SPECIAL_MATCHING_TICKET_ADMITTED")
        self.coverage[-1]["ordered"] = sorted(symbols)
        self.coverage[-1]["volume_basis_differences"] = sorted(
            c for c in symbols if self.official[c] and c in quotes and
            int(self.official[c]["volume"]) != int(quotes[c]["volume"]))
        return RequiredExitBook.execute(self, ready, self.official, events)

    def mark(self, frame, day):
        # The immutable feature book still supplies the decision inputs. Valuation uses dated venue closes.
        MixedBook.mark(self, frame.iloc[:0], day)
        for code, quote in self.official.items():
            if quote:
                self.marks[code], self.mark_dates[code] = float(quote["close"]), day

    def delivery_lot(self, code, row):
        lot = super().delivery_lot(code, row)
        if code in self.entitlement_sources:
            filename, sha = self.entitlement_sources[code]
            lot["accepted"].update(source_path=(ROOT/filename).as_posix(), source_sha256=sha)
        return lot

    def close(self, ready, frame, fees, checks, cash_actions):
        super().close(ready, frame, fees, checks, cash_actions)
        day = ready["day"]
        units = self.joint[CODE]["paid"]
        if units and day == self.cert["listing"]:
            self.cert_state = "CERTIFICATE_CUSTODY_ROUTE_UNKNOWN"
        if units and day == self.cert["conversion"]:
            require(self.cert_state == "CERTIFICATE_CUSTODY_ROUTE_UNKNOWN" and self.cert["ratio"] == 1,
                    "PAID_CERTIFICATE_TRANSITION_UNSUPPORTED")
            require(CODE not in self.credited, "PAID_CONVERSION_DUPLICATE_CUSTODY")
            self.credited[CODE] = dict(code=CODE, shares=units, credit_date=day, mark=self.joint[CODE]["paid_mark"],
                                       component="paid", kind="JOINT_CONVERTED_ORDINARY",
                                       timing="PUBLIC_CONVERSION_MODELED_AT_CLOSE", buying_power=ZERO)
            self.released.discard(CODE)
            self.exit_only.discard(CODE)
            self.cert_state = "ORDINARY_CUSTODY"
            self.delivery_events.append(self.credited[CODE] | {"date": day, "event": "CERTIFICATE_CONVERSION"})
        elif self.cert_state == "ORDINARY_CUSTODY" and not units:
            self.cert_state = "ORDINARY_RELEASED"
        self.cert_events.append(dict(date=day, state=self.cert_state, pending_units=units,
                                     underlying_close=self.official[CODE]["close"],
                                     pending_mark=self.joint[CODE]["paid_mark"], purchase_cash=ZERO,
                                     certificate_submitted=0, certificate_filled=0, certificate_cash=ZERO))
        self.daily[-1]["custody"] = deepcopy(self.credited)
        self.daily[-1]["paid_certificate_state"] = self.cert_state


def startup(repo, policy, evidence, quotes, *, book_type=EntitlementBook):
    previous, old_market = validated_policy(repo)
    books, histories, inputs, _, dates, events, _, _, _, _ = open_books(
        repo, previous, old_market, False, baseline_type=book_type)
    baseline = read_exact(repo/PRIOR/"trading-resumption-summary.json", policy["prefix_sha256"],
                          "ENTITLEMENT_PREFIX_HASH", normalize=True)
    updated = {"paths": {k: v | {"gap":v["stop"]} for k, v in baseline["paths"].items()}}
    restore_progress(repo, books, inputs, updated, SAVED)
    existing_terms = json.loads((repo/PRIOR/"held-events-supplement.json").read_bytes())["subscription"]
    for name, book in books.items():
        histories[name] += book.daily
        require(len(histories[name]) == 1118 and histories[name][-1]["date"] == "2021-07-30", "PREFIX_CLOCK")
        require(book.joint[CODE]["paid"] in {763,797,867,922} and not book.credited and not book.exit_opened,
                "ENTITLEMENT_OPENING_IDENTITY")
        for attr in ("daily","tickets","settlements","rights","delivery_events","rights_journal","exit_events"):
            setattr(book, attr, [])
        # Prior model treated the legacy date as provisional. New lifecycle uses the official event below.
        book.paid_terms = existing_terms | {"paid_credit":"9999-12-31","conversion":"9999-12-31",
                                            "delivery_source_sha256":policy["market_sha256"]}
        book.configure(evidence, quotes, policy["market_sha256"])
    return books, histories, inputs, dates, events


def add_cash(events, evidence, actions):
    cash = defaultdict(dict)
    for row in actions:
        day, code = row["ex_date"], row["symbol"]
        require(code in events[day], "CASH_EVENT_NOT_IN_OFFICIAL_INCIDENCE:"+code)
        cash[day][code] = row
    return cash


def run(repo, out, supplement=None):
    require(out.is_relative_to(repo/"DATA/local") and not out.exists(), "FRESH_IGNORED_OUTPUT_REQUIRED")
    policy = read_exact(repo/ROOT/"preregistered-entitlement-policy.json", POLICY_SHA, "ENTITLEMENT_POLICY_HASH",
                        normalize=True)
    evidence = read_exact(repo/ROOT/"august-source-matrix.json", policy["market_sha256"], "MARKET_MATRIX_HASH",
                          normalize=True)
    quotes, otc = {}, {}
    for day, record in evidence["dates"].items():
        quotes[day], otc[day] = official_quotes(repo, day, record)
    books, histories, inputs, dates, events = startup(repo, policy, evidence, quotes)
    for day, code, _ in evidence["otc_events"]:
        events.setdefault(day,set()).add(code)
    extra_actions = []
    disposition = evidence["tpex_dispositions"]["events"]
    starts = dict.fromkeys(books, policy["first"])
    if supplement:
        supplement_file = repo/ROOT/supplement[0]
        extra = read_exact(supplement_file, supplement[1], "SUPPLEMENT_HASH", normalize=True)
        if "prior_output" in extra:
            location = Path(extra["prior_output"])
            require(location.parts[:2] == ("DATA","local"), "SUPPLEMENT_PATH")
            stage = read_exact(repo/location/"entitlement-summary.json", extra["prior_summary_sha256"], "SUPPLEMENT_PREFIX_HASH")
            updated = {"paths":{k:v | {"gap":v["stop"]} for k,v in stage["paths"].items()}}
            cursors = restore_progress(repo, books, inputs, updated, location)
            starts = {k:b for k,(_,b) in cursors.items()}
            for name, book in books.items():
                saved = read_exact(repo/location/(name+".json"), stage["paths"][name]["ledger_sha256"], "SUPPLEMENT_LEDGER_HASH")
                book.cert_events, book.coverage = saved["certificate"], saved["coverage"]
                book.cert_state = saved["checkpoint"]["cert_state"]
        for book in books.values():
            for terms in extra.get("free_stock", []):
                code = terms["code"]
                book.joint_terms[code] = terms | {"delivery_source_sha256": supplement[1]}
                book.entitlement_sources[code] = tuple(supplement)
                book.tape[code] = {d: {"close": q[code]["close"]} for d, q in quotes.items() if q.get(code)}
        extra_actions = extra["cash"]
        disposition = disposition + extra.get("twse_dispositions", {}).get("events", [])
    cash = add_cash(events, evidence, evidence["cash"]+extra_actions)
    index = {d:i for i,d in enumerate(dates)}
    cursor = index[min(starts.values())]
    source = frames(repo, dates, first_index=cursor-1)
    _, previous = next(source)
    stops = {}
    for day, frame in source:
        signal = previous.date.iloc[0].date().isoformat()
        for name, book in books.items():
            if name in stops or day < starts[name]:
                continue
            before = {k:deepcopy(getattr(book,k)) for k in
                      ("wallet","joint","bank","claim","stock_units","stock_mark","credited","released","exit_only",
                       "exit_opened","known","cert_state","pending","dividends","previous_facts","previous_cap")}
            journals = ("daily","tickets","settlements","rights","rights_journal","delivery_events",
                        "exit_events","intent_changes","cert_events","coverage")
            sizes = {k:len(getattr(book,k)) for k in journals}
            try:
                require(day in quotes, "AUGUST_BATCH_OFFICIAL_TAPE_END")
                require(previous.source_cutoff.eq("DATE_CLOSE").all() and
                        previous.earliest_executable_date.eq(pd.Timestamp(day)).all(), "PRIOR_CLOCK")
                book.official = quotes[day]
                book.special = {r["symbol"] for r in disposition
                                if r["announced"] <= signal and r["start"] <= day <= r["end"]}
                held = book.shares().keys() | book.credited.keys()
                uncovered = held - book.official.keys()
                require(not uncovered, "HELD_OFFICIAL_TAPE_MISSING:"+",".join(sorted(uncovered)))
                actions = events.get(day,set())
                terms = cash[day].copy()
                for code, joint in book.joint_terms.items():
                    if day == joint["ex"] and code in held:
                        terms[code] = {"symbol":code}
                unknown = held & actions - terms.keys()
                require(not unknown, "HELD_CORPORATE_ACTION_TERMS:"+",".join(sorted(unknown)))
                book.coverage.append(dict(date=day, listed=sorted(held-otc[day]), otc=sorted(held&otc[day]),
                                          disposed=sorted(held & book.special),
                                          no_trade=sorted(c for c in held if not book.official[c]),
                                          action=sorted(held & actions)))
                book.release_to_wallet(signal, day)
                session(book, previous, frame, day, actions, terms)
            except InputGap as exc:
                for k,v in before.items():
                    setattr(book,k,v)
                for k,count in sizes.items():
                    del getattr(book,k)[count:]
                stops[name] = dict(date=day, field=str(exc), holdings=book.shares(),
                                   certificate=book.cert_state, unresolved_funding="UNKNOWN")
        if len(stops) == len(books):
            break
        previous = frame
    out.mkdir(parents=True)
    common = min(len(b.daily) for b in books.values())
    benchmark = _benchmark(repo, dates)
    results = dict(preserved_sessions=1118, common_extension_sessions=common, policy_sha256=POLICY_SHA,
                   market_sha256=policy["market_sha256"], paths={})
    for name, book in books.items():
        for file,sha in inputs[name].items():
            require(digest(repo/file)==sha, "PREFIX_CHANGED:"+file)
        last = book.daily[-1] if book.daily else histories[name][-1]
        stop = stops[name]
        checkpoint = pack(book,last,stop["date"]) | dict(joint_rights=book.joint,exit_opened=book.exit_opened,
                                                         cert_state=book.cert_state)
        ledger = dict(checkpoint=checkpoint,daily=book.daily,tickets=book.tickets,settlements=book.settlements,
                      cash_rights=book.rights,deliveries=book.delivery_events,rights_journal=book.rights_journal,
                      exit_events=book.exit_events,certificate=book.cert_events,coverage=book.coverage)
        results["paths"][name] = dict(ledger_sha256=write(out/(name+".json"),ledger),inputs_sha256=inputs[name],
                                      new_sessions=len(book.daily),last=last,stop=stop,
                                      matched=metrics(histories[name]+book.daily[:common],benchmark),
                                      supported=metrics(histories[name]+book.daily,benchmark))
    print(write(out/"entitlement-summary.json",results))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--supplement", nargs=2, metavar=("NAME","SHA256"))
    args = parser.parse_args()
    repo = Path.cwd()
    try:
        run(repo,(repo/args.out).resolve(),args.supplement)
    except InputGap as exc:
        print("STOP",exc)
        raise SystemExit(2)
