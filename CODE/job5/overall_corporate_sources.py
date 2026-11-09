"""Join the official issuer filing clock to exchange events and TDCC stock delivery."""

import argparse
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from html import unescape
from pathlib import Path
import json
import re
from urllib.parse import urlencode
from urllib.request import Request, urlopen, build_opener, HTTPCookieProcessor

from CODE.job5.overall_baseline import FIRST, Market, cash_rate_agrees, roc
from CODE.job5.overall_market_sources import LOCAL
from CODE.job5.replay_v5_preopen_35bps import calendars, write


MOPS = "https://mopsov.twse.com.tw/mops/web/ajax_t108sb27"
TDCC = "https://www.tdcc.com.tw/portal/zh/smWeb/"
AGENT = {"User-Agent":"Mozilla/5.0"}
NEVER = "9999-12-31"


def table(raw):
    s = raw.decode("utf8")
    t = max(re.findall(r"<table\b.*?</table>",s,re.S|re.I),key=len)
    return [[unescape(re.sub(r"<[^>]+>","",x)).strip() for x in
             re.findall(r"<t[hd]\b[^>]*>(.*?)</t[hd]>",row,re.S|re.I)]
            for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>",t,re.S|re.I)]


def mops_get(item):
    y, v = item
    params = dict(firstin=1,TYPEK=v,co_id="",year=str(y-1911),month="",queryName="co_id",step=1)
    url = MOPS+"?"+urlencode(params)
    p = LOCAL/f"mops-{v}-{y}.html"
    if not p.is_file():
        with urlopen(Request(url,headers=AGENT),timeout=18) as q:
            raw = q.read()
        assert len(table(raw)) > 200, url
        p.write_bytes(raw)
    raw = p.read_bytes()
    return v,y,table(raw),{"url":url,"sha256":sha256(raw).hexdigest(),"path":p.name}


def tdcc_get(code):
    url = TDCC+"QryPS.aspx"
    p = LOCAL/f"tdcc-{code}.json"
    if p.is_file():
        return code
    client = build_opener(HTTPCookieProcessor())
    s = client.open(Request(url,headers=AGENT),timeout=12).read().decode()
    form = {k:v for k,v in re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"',s)
            if k.startswith("SYNCHRONIZER_")}
    form |= dict(method="submit",sqlMethod="stockNo",stockNo=code,stockName="",stockDate="")
    raw = client.open(Request(TDCC+"qryPS",data=urlencode(form).encode(),headers=AGENT|{"Referer":url}),timeout=12).read()
    rr = [r for r in table(raw) if r and r[0] == code]
    write(p, {"source":url,"raw_sha256":sha256(raw).hexdigest(),"rows":rr})
    return code


def dt(x):
    try:
        return roc(x)
    except (TypeError,ValueError):
        return None


def decimal(x):
    return Decimal(x.replace(",", "") or "0")


def dated(tdcc, ex):
    if not tdcc:
        return None
    x = date.fromisoformat(ex)
    candidates = {d for r in tdcc["rows"] if r[-1] == "無償配股" and (d:=dt(r[2])) and
                  0 < (date.fromisoformat(d)-x).days <= 125}
    return next(iter(candidates)) if len(candidates) == 1 else None


def compile_terms(market, filings, manual, *, first=FIRST):
    results = defaultdict(list)
    supplied = { (x["ex"],x["code"]):x for x in manual.get("joint",[]) }
    sources, rejected = {}, defaultdict(int)
    for v,y,records,source in filings:
        name = f"{v}-{y}"
        sources[name] = source | {"table_rows":len(records)}
        for r in records:
            if len(r) != 19 or not re.fullmatch(r"\d{4}",r[0]):
                continue
            code = r[0]
            known, pay, ex_stock, ex_cash = (dt(r[i]) for i in (16,11,6,10))
            if not known:
                continue
            try:
                cash, stock = decimal(r[7])+decimal(r[8]),decimal(r[4])+decimal(r[5])
                share_base = re.search(r"[\d.]+",r[18])
                stock = stock / Decimal(share_base.group()) if stock and share_base else stock
                offer = decimal(r[13])
            except (InvalidOperation,ZeroDivisionError):
                continue
            for ex in sorted({ex_stock,ex_cash}-{None}):
                if ex < first:
                    continue
                e = market.events[ex].get(code)
                if not e or known >= ex:
                    rejected["absent_exchange_match_or_late_filing"] += 1
                    continue
                c, s, o = cash if ex == ex_cash else Decimal(0),stock if ex == ex_stock else Decimal(0),offer if ex == ex_stock else Decimal(0)
                rec = {"source":name,"source_sha256":source["sha256"],"announcement_date":known,"announcement_time":r[17]}
                if c and not s and not o and e["kind"] in {"息","除息"} and e["cash_rate"] is not None and cash_rate_agrees(c,e["cash_rate"]) and pay and pay >= ex:
                    results[ex,code].append(("cash",rec | dict(symbol=code,ex_date=ex,payment_date=pay,
                        gross_cash_per_share=str(c),floor_to_whole_ntd=True)))
                elif s and not o and (not c or pay and pay >= ex):
                    p = LOCAL/f"tdcc-{code}.json"
                    t = json.loads(p.read_bytes()) if p.is_file() else None
                    credit = dated(t,ex)
                    if not credit:
                        rejected["no_unique_TDCC_free_delivery"] += 1
                        continue
                    if e["free_per_1000"] is not None:
                        exact = decimal(e["free_per_1000"])/1000
                        if abs(s-exact) > Decimal("0.000001"):
                            rejected["TPEx_stock_ratio_mismatch"] += 1
                            continue
                        rec["filing_nominal_stock_ratio"] = str(s)
                        s = exact
                    if e["cash_rate"] is not None and not cash_rate_agrees(c,e["cash_rate"]):
                        rejected["TPEx_cash_rate_mismatch"] += 1
                        continue
                    results[ex,code].append(("joint",rec | dict(code=code,ex=ex,terms_known=known,free_credit=credit,
                        free_evidence_known=credit,cash_pay=pay if c else NEVER,paid_credit=NEVER,
                        paid_evidence_known=NEVER,conversion=NEVER,window_start=NEVER,window_end=NEVER,
                        strike="0",subscribe_ratio="0",dividend=str(c),stock_ratio=str(s),
                        cum_close=e["cum_close"],reference=e["reference"],tdcc=t)))
                else:
                    rejected["requires_other_terms_or_exact_rate"] += 1
    accepted = {"cash":[],"joint":list(supplied.values())}
    for key, choices in sorted(results.items()):
        if key in supplied:
            continue
        unique = {tuple((k,str(v)) for k,v in sorted(r.items()) if k not in
                       ("source","source_sha256","announcement_date","announcement_time")) for _,r in choices}
        if len(unique) != 1:
            rejected["conflicting_filing_terms"] += 1
            continue
        typ, row = max(choices,key=lambda q:(q[1]["announcement_date"],q[1]["announcement_time"]))
        accepted[typ].append(row)
    return accepted | {"filings":sources,"rejected":dict(rejected),"reductions":manual.get("reductions",[])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--market", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--manual", type=Path)
    p.add_argument("--tdcc", nargs="*", default=[])
    args=p.parse_args()
    if args.tdcc:
        with ThreadPoolExecutor(max_workers=4) as pool:
            for code in pool.map(tdcc_get,args.tdcc):
                print("TDCC",code,flush=True)
    if args.market:
        dates, _ = calendars(Path.cwd())
        market = Market(Path.cwd(),json.loads(args.market.read_bytes()),dates)
        with ThreadPoolExecutor(max_workers=5) as pool:
            inputs = list(pool.map(mops_get,[(y,v) for y in range(2021,2026) for v in ("sii","otc")]))
        manual = json.loads(args.manual.read_bytes()) if args.manual else {}
        result = compile_terms(market,inputs,manual)
        print(write(args.out,result))
        print(len(result["cash"]), "cash;",len(result["joint"]), "joint;", result["rejected"])


if __name__ == "__main__":
    main()
