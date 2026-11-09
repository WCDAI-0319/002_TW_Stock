"""Compile held-event incidence and matched route observations across the fixed window."""
from collections import defaultdict
from hashlib import sha256
import json
import re
from types import SimpleNamespace

from CODE.job5.causal_industry_extension import cash_terms
from CODE.job5.causal_industry_sources import ROOT
from CODE.job5.isolated_source_gate import check, digest, exact_pin
from CODE.job5.overall_baseline import disposition, event_rows, rows
from CODE.job5.overall_corporate_sources import compile_terms, table
from CODE.job5.overall_market_sources import inspect
from CODE.job5.replay_v5_preopen_35bps import read
from CODE.job5.run_2018_common_ledger_pilot import market_actions


TASK = ROOT / "RESULTS/JOB5-J50-BOUNDED-BASELINE-CONTINUITY-20261109"
REG = TASK / "EVIDENCE/preregistered-continuity.json"
REG_SHA = "fe65810293c9f7f2d8a1266cb2fb9f116e5377711381b6504db4236239fcadac"
OVERALL = ROOT / "RESULTS/JOB5-J50-OVERALL-BASELINE-COMPLETION-20261109/EVIDENCE/corporate-source-manifest.json"
RESUMPTION = ROOT / "RESULTS/JOB5-V5-T2-TRADING-RESUMPTION-COMMON-LEDGER-20261109/EVIDENCE/3219-resumption-sources.json"
RESUMPTION_SHA = "fb98aa7a8abc3e2bd86d341d3c1f7edcbfc63692ccd29c0f697d9b2dd04826f9"
LIQUIDITY = ROOT / "RESULTS/JOB5-V5-T2-REQUIRED-EXIT-COMMON-LEDGER-20261109/EVIDENCE/3219-tpex-liquidity.json"


def load_rights(runtime, old):
    check(exact_pin(REG, REG_SHA), "preregistered continuity changed")
    reg = read(REG)
    for name, source in reg["sources"].items():
        base = runtime if name in {"issuer_board_20180301", "tdcc_8436"} else old
        path = LIQUIDITY if name == "3219_liquidity" else base / source["file"]
        check(digest(path) == source["sha256"] or name == "3219_liquidity" and exact_pin(path, source["sha256"]),
              "rights or liquidity source drift: " + name)
    row = reg["stock_rule"]["8436"]
    found = [v for v in table((runtime/"tdcc-8436-response.html").read_bytes())
             if v and v[0] == "8436" and v[-1] == "\u7121\u511f\u914d\u80a1" and v[2].startswith("107")]
    check(len(found) == 1 and found[0][2] == "107\u5e7409\u670814\u65e5", "missing exact TDCC delivery")
    board = (runtime/"8436-20180301-board.html").read_text(encoding="utf-8")
    check("13,051,756" in board and "\u80a1\u7968\u9762\u984d\u4ee5\u73fe\u91d1\u6298\u4ed8" in board,
          "exact issuer fraction rule missing")
    return row | {"source_sha256": reg["sources"]["tdcc_8436"]["sha256"]}


def read_market(runtime, old, overall, dates):
    sources = {}
    for directory, names in (
        (old, ("route-extension", "route-2019-january", "route-2019-feb-jul")),
        (runtime, ("further-routes",)),
        (overall, ("market-all", "altered-final")),
    ):
        for name in names:
            refs = read(directory/(name+".json"))
            refs = refs["reports"] if name == "market-all" else refs
            for key, pin in refs.items():
                if any(part in key for part in ("-altered-", "-disposal-", "-events-")):
                    sources[key] = directory, pin
    sources["twse-events-2018"] = old, read(old/"rights-source-manifest.json")["twse-events-2018"]
    known, actual, events = defaultdict(set), defaultdict(set), defaultdict(dict)
    schedule = list(zip(dates, dates[1:]))
    checked, incidence = set(), defaultdict(set)
    for key, (directory, pin) in sources.items():
        if "sha256" not in pin:
            continue
        p = directory/(key+".json")
        raw = p.read_bytes()
        check(sha256(raw).hexdigest() == pin["sha256"] and inspect(raw, key) == pin["rows"], "market pin drift: "+key)
        data = json.loads(raw)
        otc = key.startswith("otc")
        if "-events-" in key:
            for day, code, term in event_rows(data, otc):
                check(code not in events[day], f"duplicate event: {day}/{code}")
                events[day][code] = term | {"source": key, "sha256": pin["sha256"]}
            incidence[key[-4:] if key[-4:].isdigit() else "2018"].add(key[:4])
        elif "-disposal-" in key:
            for code, announced, first, last in disposition(data, otc):
                for signal, day in schedule:
                    if first <= day <= last:
                        actual[day].add(code)
                        if announced <= signal:
                            known[day].add(code)
        else:
            day = key[-10:]
            checked.add((day, "TPEx" if otc else "TWSE"))
            for row in rows(data):
                code = row[0].strip()
                if re.fullmatch(r"\d{4}", code) and (not otc or
                    any(row[i].strip() in {"Y", "\uFF39"} for i in (2, 3, 4, 6))):
                    actual[day].add(code)
    check(exact_pin(RESUMPTION,RESUMPTION_SHA),"published 3219 route evidence drift")
    for signal,day in schedule:
        if (signal >= "2020-02-19" and "2020-02-20" <= day <= "2020-08-20" or
                signal >= "2020-08-20" and "2020-08-21" <= day < "2021-05-20"):
            known[day].add("3219")
            actual[day].add("3219")
    twse, _ = market_actions(ROOT)
    for day, codes in twse.groupby("event_date").code.agg(set).items():
        for code in codes:
            events[day].setdefault(code, {"venue": "TWSE", "kind": "LEGACY_INCIDENT_UNRESOLVED"})
    return known, actual, events, checked, incidence


def paid_terms(runtime, events, file, pin):
    path = runtime/file
    check(digest(path) == pin,
          "paid-right preregistration changed")
    term = read(path)
    for name, pin in term["sources"].items():
        check(digest(runtime/name) == pin["sha256"], "paid-right source changed")
    event = events[term["ex"]][term["issue"]]
    check(float(event["strike"]) == float(term["strike"]) and
          abs(float(event["subscription_per_1000"])/1000-float(term["ratio"])) < 1e-13 and
          term["terms_known"] < term["ex"] < term["start"] <= term["end"] < term["credit_close"],
          "paid-right quantity, strike or clock differs from authoritative record")
    return term


def import_saved_terms(runtime, saved, events, cash, joint):
    path = runtime/"remaining-rights-preregistration.json"
    check(digest(path) == "435d96923ea85d47938611161aae88115f87375467e86ef1b98c4a13162a11f4",
          "batch rights preregistration changed")
    reg = read(path)
    earlier = {}
    for name, pin in reg["pins"].items():
        p = ROOT/name
        check(exact_pin(p,pin), "published rights evidence drift")
        earlier.update(read(p))
    rows = saved["joint"]+[earlier["subscription"],earlier["free_stock"]]
    for row in rows:
        code, ex = row["code"], row["ex"]
        event = events[ex].get(code)
        terms_known = row.get("terms_known",row.get("announcement_date"))
        if not event or not event.get("sha256") or not terms_known or terms_known >= ex:
            continue
        free = float(row["stock_ratio"])
        pay = float(row["subscribe_ratio"])
        if bool(free) == bool(pay):
            continue
        result = {"ex":ex,"source_sha256":row.get("source_sha256",row.get("tpex_event_raw_sha256",event["sha256"]))}
        if free:
            credit = row["free_credit"]
            if not ex < credit < "9999-12-31" or row["free_evidence_known"] > credit:
                continue
            result.update(ratio=row["stock_ratio"],credit_close=credit)
        else:
            credit = row["conversion"]
            if not (ex < row["window_start"] <= row["window_end"] < credit < "9999-12-31"):
                continue
            if event["strike"] is None or float(event["strike"]) != float(row["strike"]):
                continue
            result.update(ratio=row["subscribe_ratio"],strike=row["strike"],credit_close=credit,
                          start=row["window_start"],end=row["window_end"])
        if float(row["dividend"]):
            if not ex <= row["cash_pay"] < "9999-12-31":
                continue
            cash[ex][code] = dict(symbol=code,ex_date=ex,payment_date=row["cash_pay"],
                                 gross_cash_per_share=row["dividend"],floor_to_whole_ntd=True)
        joint[ex][code] = result


def cash_and_stock(runtime, old, overall, events):
    cash, exchange = cash_terms(old)
    references = read(runtime/"further-mops.json")
    records = []
    for key, pin in references.items():
        market, year = key.split("-")
        raw = (runtime/pin["path"]).read_bytes()
        check(sha256(raw).hexdigest() == pin["sha256"], "new issuer filing changed")
        records.append((market, int(year), table(raw), pin))
    normal = compile_terms(SimpleNamespace(events=events), records, {}, first="2020-01-01")
    receipt = read(OVERALL)
    later = overall.parent/"job5-overall-prep/terms-complete-rights.json"
    check(digest(later) == receipt["terms_sha256"], "earlier validated terms changed")
    saved = read(later)
    for row in normal["cash"]+saved["cash"]:
        cash[row["ex_date"]][row["symbol"]] = row
    joint = defaultdict(dict)
    terms = load_rights(runtime, old)
    cash[terms["ex"]]["8436"] = dict(symbol="8436", ex_date=terms["ex"], payment_date=terms["cash_pay"],
                                     gross_cash_per_share=terms["cash_per_share"], floor_to_whole_ntd=True)
    joint[terms["ex"]]["8436"] = terms
    paid_pins = {
        "3707-paid-preregistration.json":"886ef6f409ce8669f4ccefd7aebd9d69a03395ed43510ab1ae7147b5ab63cbc0",
        "3707-2022-paid-preregistration.json":"9d9a6c805009b0b829ee965779ae71a61e5686ff7c9c2fa2fb8abddccc5cf377",
    }
    for name,pin in paid_pins.items():
        paid = paid_terms(runtime,events,name,pin)
        joint[paid["ex"]][paid["issue"]] = paid
    import_saved_terms(runtime,saved,events,cash,joint)
    for day, code in exchange:
        check(code in events[day], f"missing earlier incidence: {day}/{code}")
    return cash, joint


def precision_quotes(day, original):
    """Use the existing separately checked TPEx initial rows for 3219 only."""
    if day == "2019-05-13":
        line = next(row for row in read(LIQUIDITY)["initial_daily"] if row["date"] == day)["rows"][0]["row"]
        check(line[0] == "3219" and line[8] == "4,120", "initial 3219 official quote")
    elif day == "2021-05-20":
        line, = read(RESUMPTION)["exact_daily"][day]["rows"]
        check(line[0] == "3219" and line[8] == "426,348", "3219 ordinary resumption quote")
    else:
        return original
    original["3219"] = dict(close=float(line[2]), open=float(line[4]), high=float(line[5]), low=float(line[6]),
                            volume=int(line[8].replace(",", "")))
    return original
