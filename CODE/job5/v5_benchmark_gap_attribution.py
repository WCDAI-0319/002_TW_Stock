"""Attribute the pinned V5 and joint account return gaps to the retained 0050 series."""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal
from hashlib import sha256
from math import fsum, isclose, log1p, prod
from pathlib import Path
from statistics import mean
import gzip
import json

TASK = Path("RESULTS/JOB5-V5-BENCHMARK-GAP-ATTRIBUTION-20261120")
FRONTIER = Path("RESULTS/JOB5-BALANCED-CAGR50-WIN60-20261119/EVIDENCE")
NAMES = {"v5": "weak_market_entry_top20", "joint": "entry_and_winner_add"}
YEARS = ("2019", "2020", "2022", "2024")
CASH_REFERENCE = Path("RESULTS/JOB5-35BPS-FOREIGN-FLOW-20261108/EVIDENCE/0050-2018-cash-benchmark.json")
EFFECTS = ("underexposure", "holding", "entry", "add", "exit", "g_reduction",
           "other_rebalance", "fees", "corporate", "unknown_close", "rounding")
EVENTS = {"RECOGNIZE", "PENDING_SOURCE_GAP", "OPTION_RECOGNIZE", "OPTION_PAID",
          "CAPITAL_CONVERSION_PREOPEN", "STOCK_RELEASE_CLOSE", "CERTIFICATE_CONVERT_CLOSE"}


def require_close(left, right, label, absolute=1e-6):
    if not isclose(left, right, rel_tol=1e-11, abs_tol=absolute):
        raise ValueError(f"{label}: {left} != {right}")


def trade_amount(action):
    """Use exact signed ticket quantity; inherited lot exits have no direction field."""
    delta = action["delta_quantity"] if "delta_quantity" in action else -action["quantity"]
    price = action["price"]
    gross = action["notional"]
    if price <= 0 or gross < 0:
        raise ValueError("invalid booked fill")
    require_close(abs(delta)*price, gross, "fill notional")
    require_close(gross*.0035, action["fees"], "fixed fill fee")
    return delta, price, gross


def reason(action, delta):
    if action["reason"] == "EXIT":
        return "exit"
    if action["reason"] == "G_REDUCTION":
        return "g_reduction"
    if delta > 0:
        return "entry" if action["reason"] == "NEW_ENTRY" else "add"
    return "other_rebalance"


def stock_terms(q0, p0, q1, p1, trades, close, corporate):
    fills = [trade_amount(trade) for trade in trades]
    observed = q1*p1 - q0*p0 - fsum(delta*price for delta,price,_ in fills)
    if corporate:
        return dict(carried=None, timing=None, corporate=observed, unobservable=0.)
    require_close(q0+fsum(delta for delta,_,_ in fills), q1, "ordinary quantity")
    if close is None or (q1 and not isclose(p1,close,rel_tol=0.,abs_tol=1e-8)):
        return dict(carried=None, timing=None, corporate=0., unobservable=observed)
    out = defaultdict(float)
    for trade,(delta,price,_) in zip(trades,fills,strict=True):
        out[reason(trade,delta)] += delta*(close-price)
    carried = q0*(close-p0)
    require_close(carried+fsum(out.values()),observed,"ordinary stock contribution")
    return dict(carried=carried,timing=dict(out),corporate=0.,unobservable=0.)


def link_weights(strategy, benchmark):
    p = prod(1+x for x in strategy)
    q = prod(1+x for x in benchmark)

    def log_factor(s,b):
        return log1p((s-b)/(1+b))/(s-b) if s != b else 1/(1+b)

    common = log_factor(p-1,q-1)
    p_before=q_before=1.
    p_after,q_after=p,q
    methods = {name:[] for name in ("carino","forward","reverse")}
    for s,b in zip(strategy,benchmark,strict=True):
        p_after /= 1+s
        q_after /= 1+b
        methods["carino"].append(log_factor(s,b)/common)
        methods["forward"].append(p_before*q_after)
        methods["reverse"].append(q_before*p_after)
        p_before *= 1+s
        q_before *= 1+b
    return methods


def link_effects(strategy, benchmark, daily):
    keys = set().union(*(row.keys() for row in daily))
    for s,b,row in zip(strategy,benchmark,daily,strict=True):
        require_close(fsum(row.values()),s-b,"daily excess return",absolute=1e-10)
    total = prod(1+s for s in strategy)-prod(1+b for b in benchmark)
    out = {}
    for name,weights in link_weights(strategy,benchmark).items():
        effects = {key:fsum(factor*row.get(key,0.) for factor,row in zip(weights,daily,strict=True))
                   for key in sorted(keys)}
        require_close(fsum(effects.values()),total,"linked annual excess return",absolute=1e-10)
        out[name] = effects
    return out


def indexed(rows, date_key):
    result = defaultdict(list)
    for row in rows:
        result[row[date_key]].append(row)
    return result


def event_code(row):
    return str(row["code"]) if "code" in row else row["key"].split("/")[1]


def validated_raw(root, label):
    directory = root/FRONTIER
    path = directory/f"{label}-ledger.json.gz"
    expected = json.loads((directory/"artifact-index.json").read_bytes())["files"][path.name]
    raw = path.read_bytes()
    if (sha256(raw).hexdigest(),len(raw)) != (expected["sha256"],expected["bytes"]):
        raise ValueError("account ledger drift")
    return json.loads(gzip.decompress(raw)),expected["sha256"]


def extract_quotes(root, bundles):
    from CODE.research.job4_opportunity_book import load_book

    requested = defaultdict(set)
    for bundle in bundles:
        for old,new in zip(bundle["positions"],bundle["positions"][1:]):
            day = new["date"]
            if day[:4] in YEARS:
                requested[day].update(old["positions"])
                requested[day].update(new["positions"])
        for key,date_field in (("actions","execution_date"),("orders","date")):
            for row in bundle[key]:
                if row[date_field][:4] in YEARS:
                    requested[row[date_field]].add(row["code"])
    result = {}
    for year in YEARS:
        frame = load_book(root,int(year))[["date","code","open","close"]]
        codes = set().union(*(found for day,found in requested.items() if day.startswith(year)))
        for row in frame.loc[frame.code.isin(codes)].itertuples(index=False):
            day = row.date.date().isoformat()
            if row.code in requested.get(day,()):
                result[day,row.code] = (float(row.open) if row.open>0 else None,
                                        float(row.close) if row.close>0 else None)
    return result


def prior_cash_and_claims(day):
    return float(day["economic_cash"]),float(day["cash_claim"])+float(day["stock_claim"])


def funding_diagnostic(day, orders, quotes, event_codes):
    from CODE.job5.audit_2018_v5_funding import buying_power

    info = defaultdict(float)
    statement = day["funding"]
    pending = {key: tuple(map(Decimal,value)) for key,value in statement["preopen_pending"].items()}
    computed_power = buying_power(Decimal(statement["bank_preopen"]),pending,statement["due"])
    require_close(float(computed_power),float(statement["confirmed_power"]),"recomputed T+2 buying power")
    available = float(day["funding"]["confirmed_power"])
    reserved = float(day["funding"]["reserved"])
    if reserved > available+1e-6 or reserved < 0 or available < 0:
        raise ValueError("funding reservation exceeds confirmed buying power")
    require_close(fsum(float(row["reserved"]) for row in orders),reserved,"order reserve")
    for row in orders:
        unfilled = row["planned_qty"]-row["filled_qty"]
        if unfilled < -1e-6:
            raise ValueError("funded quantity exceeds planned quantity")
        if row["status"] in ("CAPPED","SKIPPED") and unfilled > 0:
            signed_ntd = unfilled*row["price"]
            info["unfunded_buy_tickets"] += 1
            info["unfunded_gross"] += signed_ntd
            _,close = quotes.get((day["date"],row["code"]),(None,None))
            if close is None or row["code"] in event_codes:
                info["unpriced_unfunded_gross"] += signed_ntd
            else:
                info["priced_unfunded_gross"] += signed_ntd
                info["unfilled_paper_to_close"] += unfilled*(close-row["price"])
                info["unfilled_paper_fee"] += signed_ntd*.0035
    info.update(unreserved_power=available-reserved,bank_close=float(day["funding"]["bank_close"]),
                confirmed_power=available,reserved=reserved,receivable=float(day["funding"]["receivable"]),
                payable=float(day["funding"]["payable"]))
    return dict(info)


def reconcile_day(previous, current, old_positions, positions, trades, rights, orders, quotes, b):
    day = current["date"]
    nav = previous["nav"]
    by_code = indexed(trades,"code")
    ca = {event_code(row) for row in rights if row["kind"] in EVENTS}
    unresolved_rights = sorted(event_code(row) for row in rights if row["kind"] == "PENDING_SOURCE_GAP")
    old, new = old_positions["positions"], positions["positions"]
    p0, p1 = old_positions["marks"], positions["marks"]
    require_close(fsum(q*p0[c] for c,q in old.items()),previous["stocks"],"prior stock sum")
    require_close(fsum(q*p1[c] for c,q in new.items()),current["stocks"],"close stock sum")
    before_cash,before_claims = prior_cash_and_claims(previous)
    cash,claims = prior_cash_and_claims(current)
    require_close(previous["stocks"]+before_cash+before_claims,nav,"previous full NAV")
    require_close(current["stocks"]+cash+claims,current["nav"],"current full NAV")
    fees = fsum(row["fees"] for row in trades)
    require_close(fees,current["fees"],"recorded daily fees")
    net_purchase = fsum(trade_amount(r)[0]*r["price"] for r in trades)
    cash_right = float(current["corporate_payment"])-float(current["subscription_debit"])
    require_close(cash-before_cash,-net_purchase-fees+cash_right,"economic cash movement")
    fund = funding_diagnostic(current,orders,quotes,ca)
    require_close(fund["bank_close"]+fund["receivable"]-fund["payable"]+float(current["funding"]["rounding_total"]),
                  cash-float(current["corporate_payment"]),"bank and clearing cash before close payments")

    terms = dict.fromkeys(EFFECTS,0.)
    terms["underexposure"] = (previous["stocks"]/nav-1)*b
    cash_reference,claim_reference=-before_cash/nav*b,-before_claims/nav*b
    require_close(cash_reference+claim_reference,terms["underexposure"],"cash and claims benchmark reference")
    terms["fees"] = -fees/nav
    terms["corporate"] = (claims-before_claims+cash_right)/nav
    symbols = defaultdict(float)
    unknown_gross = 0.
    ca_codes = []
    unopened_gross = 0.
    old_to_open = 0.
    gap_codes = []
    for code in sorted(set(old)|set(new)|set(by_code)):
        opened,close = quotes.get((day,code),(None,None))
        old_value = old.get(code,0.)*p0.get(code,0.)
        expected = old_value*b/nav
        group = stock_terms(old.get(code,0.),p0.get(code,0.),new.get(code,0.),p1.get(code,0.),
                            by_code.get(code,()),close,code in ca)
        gross = fsum(r["notional"] for r in by_code.get(code,()))
        fee = fsum(r["fees"] for r in by_code.get(code,()))
        if group["carried"] is not None:
            active = group["carried"]/nav-expected
            terms["holding"] += active
            for side,difference in group["timing"].items():
                terms[side] += difference/nav
            symbols[code] += active+(fsum(group["timing"].values())-fee)/nav
            if opened is not None:
                old_to_open += old.get(code,0.)*(opened-p0.get(code,0.))
            else:
                unopened_gross += old_value
        elif code in ca:
            ca_codes.append(code)
            effect = group["corporate"]/nav-expected
            terms["corporate"] += effect
            symbols[code] += effect-fee/nav
        else:
            effect = group["unobservable"]/nav-expected
            terms["unknown_close"] += effect
            symbols[code] += effect-fee/nav
            unknown_gross += old_value+gross
            gap_codes.append(code)
    s = current["nav"]/nav-1
    terms["rounding"] = s-b-fsum(terms.values())
    require_close(terms["rounding"]*nav,0.,"unexplained daily NAV residual")
    cap = current["g_cap"]
    return dict(date=day,s=s,b=b,prior_nav=nav,close_nav=current["nav"],effects=terms,
                symbols=dict(symbols),prior_stock_fraction=previous["stocks"]/nav,
                prior_economic_cash_fraction=before_cash/nav,prior_claim_fraction=before_claims/nav,
                open_stock_fraction=current["open_stock_fraction"],g=cap,
                g_level_reference=(cap-1)*b,within_g_reference=terms["underexposure"]-(cap-1)*b,
                cash_reference=cash_reference,claims_reference=claim_reference,
                unknown_quote_codes=gap_codes,unknown_quote_gross_ntd=unknown_gross,ca_codes=ca_codes,
                unknown_rights_today=unresolved_rights,rights_cash_and_claim_change_ntd=claims-before_claims+cash_right,
                old_to_observed_open_ntd=old_to_open,old_stock_no_observed_open_ntd=unopened_gross,
                buy_gross=sum(row["notional"] for row in trades if row.get("direction")=="BUY"),
                sold_gross=sum(row["notional"] for row in trades if row.get("direction")!="BUY"),
                fees_ntd=fees,funding=fund)


def annual(rows):
    a,b=[r["s"] for r in rows],[r["b"] for r in rows]
    effects = link_effects(a,b,[r["effects"] for r in rows])
    weights = link_weights(a,b)["carino"]
    symbols,months, regimes = defaultdict(float),defaultdict(float),defaultdict(lambda:defaultdict(float))
    for row,weight in zip(rows,weights,strict=True):
        for code,value in row["symbols"].items():
            symbols[code] += weight*value
        months[row["date"][:7]] += weight*(row["s"]-row["b"])
        regime = regimes["G_full" if row["g"] >= 1 else "G_below_full"]
        cell = regimes["0050_up" if row["b"] >= 0 else "0050_down"]
        for group in (regime,cell):
            group["days"] += 1
            for effect,value in row["effects"].items():
                group[effect] += weight*value
    ordered=sorted(symbols.items(),key=lambda val:val[1])
    total_strategy,total_benchmark=prod(1+x for x in a)-1,prod(1+x for x in b)-1
    return dict(
        strategy=total_strategy,benchmark=total_benchmark,gap=total_strategy-total_benchmark,
        first=rows[0]["date"],last=rows[-1]["date"],days=len(rows),opening_nav=rows[0]["prior_nav"],
        ending_nav=rows[-1]["close_nav"],effects=effects,monthly_linked_gap=dict(months),
        regime_effects={key:dict(value) for key,value in regimes.items()},
        bottom_symbols=ordered[:5],top_symbols=list(reversed(ordered[-5:])),symbols=dict(symbols),
        g_decomposition={
            "g_level":fsum(w*r["g_level_reference"] for r,w in zip(rows,weights,strict=True)),
            "within_g_and_clock":fsum(w*r["within_g_reference"] for r,w in zip(rows,weights,strict=True)),
        },
        nonstock_decomposition={
            name:fsum(w*r[field] for r,w in zip(rows,weights,strict=True))
            for name,field in (("economic_cash","cash_reference"),("claims","claims_reference"))
        },
        excess_by_trade_group={key:effects["carino"][key] for key in
                               ("entry","add","exit","g_reduction","other_rebalance")},
        mean_open_exposure=mean(r["open_stock_fraction"] for r in rows),
        mean_prior_stock_exposure=mean(r["prior_stock_fraction"] for r in rows),
        mean_prior_economic_cash_fraction=mean(r["prior_economic_cash_fraction"] for r in rows),
        mean_prior_claim_fraction=mean(r["prior_claim_fraction"] for r in rows),
        mean_g=mean(r["g"] for r in rows),
        fee_ntd=fsum(r["fees_ntd"] for r in rows),
        buy_gross_ntd=fsum(r["buy_gross"] for r in rows),
        sale_gross_ntd=fsum(r["sold_gross"] for r in rows),
        mean_confirmed_power_fraction=mean(r["funding"]["confirmed_power"]/r["prior_nav"] for r in rows),
        mean_unreserved_power_fraction=mean(r["funding"]["unreserved_power"]/r["prior_nav"] for r in rows),
        funding_totals={key:fsum(r["funding"].get(key,0.) for r in rows) for key in (
            "unfunded_buy_tickets","unfunded_gross","priced_unfunded_gross","unpriced_unfunded_gross",
            "unfilled_paper_to_close","unfilled_paper_fee")},
        unknown_quote_gross_ntd=fsum(r["unknown_quote_gross_ntd"] for r in rows),
        unknown_quote_code_days=sum(len(r["unknown_quote_codes"]) for r in rows),
        unknown_rights_events=sum(len(r["unknown_rights_today"]) for r in rows),
        corporate_code_days=sum(len(r["ca_codes"]) for r in rows),
        residual_months={month:fsum(r["effects"]["unknown_close"]*w
                                  for r,w in zip(rows,weights,strict=True) if r["date"].startswith(month))
                         for month in sorted(months)},
        rights_cash_and_claim_change_ntd=fsum(r["rights_cash_and_claim_change_ntd"] for r in rows),
        nav_rounding_abs_max_ntd=max(abs(r["effects"]["rounding"]*r["prior_nav"]) for r in rows))



def compare_accounts(joint, base):
    paired={}
    for year in YEARS:
        a,b=joint[year],base[year]
        differences=[]
        for left,right in zip(a,b,strict=True):
            if (left["date"],left["g"],left["b"]) != (right["date"],right["g"],right["b"]):
                raise ValueError("joint and V5 calendar/G/reference drift")
            differences.append({key:left["effects"][key]-right["effects"][key] for key in EFFECTS})
        linked=link_effects([row["s"] for row in a],[row["s"] for row in b],differences)
        paired[year]=dict(linked=linked,gap=fsum(linked["carino"].values()),
                          mean_previous_exposure_delta=mean(x["prior_stock_fraction"]-y["prior_stock_fraction"]
                                                            for x,y in zip(a,b,strict=True)),
                          mean_after_open_stock_fraction_delta=mean(x["open_stock_fraction"]-y["open_stock_fraction"]
                                                           for x,y in zip(a,b,strict=True)))
    return paired

def account(bundle, benchmark, quotes):
    ledger=bundle["ledger"]
    marks=bundle["positions"]
    assert len(ledger)==len(marks)==2194 and len(bundle["carries"])==8
    assert all(r["cash_injections"]==0 for r in bundle["carries"])
    assert [r["date"] for r in ledger]==[r["date"] for r in marks]==list(benchmark)
    assert ledger[-1]["date"]=="2025-12-31" and ledger[0]["date"]=="2017-01-03"
    trades=indexed(bundle["actions"],"execution_date")
    rights=indexed(bundle["rights"],"date")
    orders=indexed(bundle["orders"],"date")
    output=defaultdict(list)
    for i,(a,d) in enumerate(zip(ledger,ledger[1:])):
        day=d["date"]
        if day[:4] not in YEARS:
            continue
        b=benchmark[day]/benchmark[a["date"]]-1
        try:
            row=reconcile_day(a,d,marks[i],marks[i+1],trades[day],rights[day],orders[day],quotes,b)
        except ValueError as error:
            raise ValueError(f"{day} ledger reconciliation failed: {error}") from error
        output[day[:4]].append(row)
    return dict(output)


def save(path,value):
    raw=(json.dumps(value,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+"\n").encode("utf8")
    if path.suffix==".gz":
        raw=gzip.compress(raw,mtime=0)
    path.write_bytes(raw)


def run(root, output):
    from CODE.research.job4_rotation_metrics import _benchmark, DAILY_BENCHMARK, SUSPENSIONS, TASK as BENCHMARK_TASK

    loaded={name:validated_raw(root,artifact) for name,artifact in NAMES.items()}
    benchmark_calendar=[row["date"] for row in loaded["v5"][0]["ledger"]]
    frame=_benchmark(root,benchmark_calendar)
    benchmark={row.date.date().isoformat():float(row.normalized_nav) for row in frame.itertuples()}
    quotes=extract_quotes(root,[v[0] for v in loaded.values()])
    daily={name:account(data,benchmark,quotes) for name,(data,_) in loaded.items()}
    result={name:{year:annual(rows) for year,rows in group.items()} for name,group in daily.items()}
    prior=json.loads((root/FRONTIER/"frontier.json").read_bytes())
    for name,years in result.items():
        account_name="native_reproduction" if name=="v5" else NAMES[name]
        for year,row in years.items():
            reference=prior[account_name]["performance"]["annual_or_partial"][year]
            require_close(row["strategy"],reference["return"],f"prior strategy {name} {year}")
            require_close(row["benchmark"],reference["0050_return"],f"prior benchmark {year}")
    cash_bytes = (root/CASH_REFERENCE).read_bytes().replace(b"\r\n",b"\n")
    cash_source = json.loads(cash_bytes)
    assert cash_source["status"]=="STANDALONE_BENCHMARK_MODEL_ONLY"
    assert cash_source["first_session"]=="2018-01-02" and cash_source["start_holdings"]==0
    assert cash_source["fee_bps_each_side"]==35 and not cash_source["uses_2026_outcomes"]
    cash_reference={year:cash_source["cash_dividend_account"]["annual"][year] for year in YEARS}
    for name,years in result.items():
        for year,row in years.items():
            row["basis_only_cash_benchmark_check"] = {
                "0050_standalone_cash_account_return":cash_reference[year],
                "simple_difference_not_matched":row["strategy"]-cash_reference[year],
                "gross_benchmark_break_even_nav_delta":-row["gap"]*row["opening_nav"],
            }
    output.mkdir(parents=True,exist_ok=True)
    save(output/"daily-bridge.json.gz",daily)
    save(output/"annual-bridge.json",result)
    save(output/"paired-gap.json",compare_accounts(daily["joint"],daily["v5"]))
    save(output/"data-index.json",dict(
        years=YEARS,uses_2026_outcomes=False,reference="Gross reinvested 0050 Total Return",
        source_accounts={name:dict(path=(FRONTIER/f"{NAMES[name]}-ledger.json.gz").as_posix(),sha256=pin)
                         for name,(_,pin) in loaded.items()},
        standalone_cash_source=dict(path=CASH_REFERENCE.as_posix(),sha256_utf8_lf=sha256(cash_bytes).hexdigest(),
                                    usage="basis sensitivity only, independently started in 2018"),
        benchmark_files={str(p):sha256((root/p).read_bytes()).hexdigest() for p in
                         (DAILY_BENCHMARK,SUSPENSIONS,f"RESULTS/{BENCHMARK_TASK}/w2-benchmark-calendar.json")},
        opportunity_book_index="DATA/derived/job4_capital_rotation_20261002/opportunity_book.csv.gz",
        opportunity_book_index_sha256=sha256((root/"DATA/derived/job4_capital_rotation_20261002/opportunity_book.csv.gz").read_bytes()).hexdigest(),
        source_quote_partitions="load_book enforces SHA, unique date/code and year bounds",
        computed={name:sha256((output/name).read_bytes()).hexdigest()
                  for name in ("daily-bridge.json.gz","annual-bridge.json","paired-gap.json")}))
    print(json.dumps({name:{year:{k:v[k] for k in ("gap","days","nav_rounding_abs_max_ntd")} for year,v in rows.items()}
                      for name,rows in result.items()},indent=2))


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path("DATA/local/job5-benchmark-gap"))
    args=parser.parse_args()
    run(Path.cwd(),args.output)
