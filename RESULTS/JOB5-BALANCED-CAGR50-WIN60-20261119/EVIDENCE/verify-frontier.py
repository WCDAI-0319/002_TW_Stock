"""Audit materialized balances and calculate net same-symbol holding episodes."""
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import date
from decimal import Decimal as D, getcontext
from hashlib import sha256
from math import isclose, log
from pathlib import Path
from statistics import median, mean
import argparse
import gzip
import json
import pandas as pd

from CODE.job5.balanced_strategy_frontier import ADD, ARCHIVE, CELLS, ENTRY, ENTRY_TOP20, JOINT, LOCAL, read
from CODE.job5.replay_v5_preopen_35bps import calendars, metrics, write
from CODE.research.job4_opportunity_book import load_book
from CODE.research.job4_rotation_metrics import _benchmark

getcontext().prec = 60
ZERO = D(0)
EPS = D("0.000001")
FEE = D(".0035")


def number(x):
    return D(str(x))


def group(rows, field):
    found = defaultdict(list)
    for row in rows:
        found[row[field]].append(row)
    return found


def opening_period(day):
    return "2017-2020" if day < "2021" else "2021-2025"


def episode_diagnostics(rows):
    groups = defaultdict(list)
    for row in rows:
        days = (date.fromisoformat(row["last"])-date.fromisoformat(row["first"])).days
        groups["held_0_to_7_calendar_days" if days<=7 else "held_8_plus_calendar_days"].append(row)
        groups["no_adds" if not row["add_count"] else "at_least_one_add"].append(row)
        groups["entry_"+row["opening_source"]].append(row)
    return {name:episode_stats(records) for name,records in groups.items()}


def episode_stats(rows, fee_change=ZERO):
    pnl = [r["net"]-fee_change*r["notional"] for r in rows]
    sign_known = [(r,x) for r,x in zip(rows,pnl,strict=True)
                  if not r["unknown"] or x>EPS and all(u in r["nonnegative_gaps"] for u in r["unknown"])]
    known = [x for r,x in sign_known if not r["unknown"]]
    n = len(rows)
    wins = sum(x>EPS for _,x in sign_known)
    losses = sum(x<-EPS for _,x in sign_known)
    stats = dict(completed=n,wins=wins,losses=losses,ties=len(sign_known)-wins-losses,
                 unknown=n-len(sign_known), lower=wins/n if n else None,
                 upper=(wins+n-len(sign_known))/n if n else None,
                 known_pnl_median_ntd=median(known) if known else None,
                 modeled_component_median_ntd=median(pnl) if pnl else None)
    totals = defaultdict(lambda:ZERO)
    for r,x in zip(rows,pnl,strict=True):
        if not r["unknown"]:
            totals[r["code"]] += x
    ordered = sorted(((code,x) for code,x in totals.items() if x>EPS), key=lambda y:(-y[1],y[0]))
    positive = sum((x for _,x in ordered), ZERO)
    stats.update(top_symbols=ordered[:3], known_closed_net_ntd=sum(known,ZERO),
                 top1_share_positive_symbols=float(ordered[0][1]/positive) if ordered else None,
                 top3_share_positive_symbols=float(sum((x for _,x in ordered[:3]),ZERO)/positive) if ordered else None,
                 known_closed_net_excluding_top1_ntd=sum(known,ZERO)-(ordered[0][1] if ordered else ZERO),
                 known_closed_net_excluding_top3_ntd=sum(known,ZERO)-sum((x for _,x in ordered[:3]),ZERO))
    return stats


class Episodes:
    def __init__(self):
        self.active = {}
        self.completed = []
        self.origin = {}
        self.option = {}
        self.paid = {}

    def open(self, day, code, qty, contribution, trade):
        row = self.active.get(code)
        if row is None:
            row = dict(code=code,first=day,last=None,quantity=ZERO,net=ZERO,notional=ZERO,
                       unknown=[],nonnegative_gaps=[],opening_source=trade,add_count=0,
                       corporate_stock_transfers=[])
            self.active[code] = row
        elif trade!="CORPORATE_STOCK":
            row["add_count"] += 1
        row["quantity"] += qty
        row["net"] -= contribution
        return row

    def trim(self, day, code, qty, proceeds):
        row = self.active[code]
        row["quantity"] -= qty
        row["net"] += proceeds
        assert row["quantity"]>=-EPS
        if abs(row["quantity"])<=D("1e-8"):
            row["quantity"] = ZERO
            row["last"] = day
            self.completed.append(self.active.pop(code))
        return row

    def observe_open(self, row):
        kind,day = row["kind"],row["date"]
        key = row.get("key")
        code = row["code"] if "code" in row else key.split("/")[1]
        if kind in ("RECOGNIZE","PENDING_SOURCE_GAP","OPTION_RECOGNIZE"):
            dest = self.active[code]
            if key:
                self.origin[key] = dest
            if kind=="OPTION_RECOGNIZE":
                self.option[code] = dest
            if kind=="PENDING_SOURCE_GAP":
                dest["unknown"].append(key)
        elif kind=="CAPITAL_CONVERSION_PREOPEN":
            dest = self.active[code]
            assert abs(dest["quantity"]-D(row["old_quantity"]))<=EPS
            self.trim(day,code,D(row["old_quantity"])-row["new_quantity"],ZERO)
        elif kind=="OPTION_PAID":
            dest = self.option[code]
            dest["net"] -= D(row["cost"])
            self.paid[code] = dest
        elif kind=="OPTION_EXPIRED":
            self.option.pop(code,None)

    def screen_nonnegative(self, claims):
        for key, claim in claims.items():
            if (key in self.origin and claim["reason"] in {"CAPITAL_FRACTION_CLOCK_UNVERIFIED",
                    "GROSS_REFUND_SPENDABILITY_UNVERIFIED","FRACTION_OR_UNADMITTED_CLOCK",
                    "CAPITAL_FRACTION_OR_REFUND"}):
                self.origin[key]["nonnegative_gaps"].append(key)

    def observe_close(self, row, marks):
        kind,day,key = (row[k] for k in ("kind","date","key"))
        code = key.split("/")[1]
        origin = self.paid.pop(code) if key.endswith("/PAID") else self.origin[key]
        if kind in ("CASH_CLOSE","FRACTION_CASH_CLOSE"):
            origin["net"] += D(row["cash"])
            return
        qty = D(row["whole"])
        destination = self.active.get(code)
        if origin is destination:
            origin["quantity"] += qty
            return
        # Corporate units crossing the ordinary zero boundary transfer at the
        # pinned model's observed close. Preserve the matching opposite entry.
        mark = marks.get(code)
        if mark is None:
            origin["unknown"].append(key+"/TRANSFER_MARK")
            contribution = ZERO
        else:
            contribution = qty*number(mark)
            origin["net"] += contribution
        new = self.open(day,code,qty,contribution,"CORPORATE_STOCK")
        if mark is None:
            new["unknown"].append(key+"/TRANSFER_MARK")
        event = dict(key=key,date=day,qty=qty,mark=mark,credit=contribution if mark is not None else None)
        origin["corporate_stock_transfers"].append(event)
        new["corporate_stock_transfers"].append(event)

    def trade(self, day, row):
        code = row["code"]
        gross,fee = number(row["notional"]),number(row["fees"])
        if row.get("direction")=="BUY":
            r = self.open(day,code,number(row["delta_quantity"]),gross+fee,row["reason"])
        else:
            qty = number(-row["delta_quantity"] if "delta_quantity" in row else row["quantity"])
            r = self.trim(day,code,qty,gross-fee)
        r["notional"] += gross

    def finalize(self, data):
        for code,dest in self.paid.items():
            dest["unknown"].append(code+"/PAID_NOT_RELEASED")
        for key,right in data["terminal_rights"].items():
            dest = self.paid.get(right["code"]) if key.endswith("/PAID") else self.origin.get(key)
            if dest is not None:
                dest["unknown"].append(key+"/OPEN_RIGHT")
        for code,r in data["terminal_options"].items():
            if r["paid"] or code in self.option:
                self.option[code]["unknown"].append(code+"/OPEN_OPTION")


def audit(data, dates, maturity, observed_release_marks=None):
    actions = group(data["actions"],"execution_date")
    rights = group(data["rights"],"date")
    orders = group(data["orders"],"date")
    postings = group(data["postings"],"date")
    expected_dates = [row["date"] for row in data["ledger"]]
    assert dates==expected_dates and len(dates)==2194
    periods = Episodes()
    cash=bank=D(1000000)
    pending = {}
    exposures, effective, turnover = [], [], []
    histories = []
    for record, pos in zip(data["ledger"],data["positions"],strict=True):
        day = record["date"]
        assert day==pos["date"]
        recognised = ("RECOGNIZE","PENDING_SOURCE_GAP","OPTION_RECOGNIZE",
                      "OPTION_PAID","OPTION_EXPIRED","CAPITAL_CONVERSION_PREOPEN")
        for event in rights[day]:
            if event["kind"] in recognised:
                periods.observe_open(event)
        totals = defaultdict(lambda:ZERO)
        for row in actions[day]:
            assert row["decision_date"]<day
            gross, fee = number(row["notional"]),number(row["fees"])
            assert abs(fee-gross*FEE)<EPS
            totals["gross"] += gross
            totals["fees"] += fee
            if row.get("direction")=="BUY":
                totals["buy"] += gross+fee
            else:
                totals["sell"] += gross-fee
            periods.trade(day,row)
        for event in rights[day]:
            kind = event["kind"]
            if kind in ("CASH_CLOSE","FRACTION_CASH_CLOSE","STOCK_RELEASE_CLOSE"):
                marks = (pos["marks"] if observed_release_marks is None else observed_release_marks[day])
                periods.observe_close(event,marks)
            if kind in ("CASH_CLOSE","FRACTION_CASH_CLOSE"):
                totals["corp"] += D(event["cash"])
            if kind=="OPTION_PAID":
                totals["spent"] += D(event["cost"])
        assert len(pos["positions"])<=15
        assert set(periods.active)==set(pos["positions"]), (day,set(periods.active)^set(pos["positions"]))
        assert all(abs(r["quantity"]-number(pos["positions"][code]))<EPS for code,r in periods.active.items()),day
        cash += totals["sell"]-totals["buy"]+totals["corp"]-totals["spent"]
        assert abs(cash-D(record["economic_cash"]))<EPS
        assert D(record["corporate_payment"])==totals["corp"] and D(record["subscription_debit"])==totals["spent"]
        assert abs(number(record["fees"])-totals["fees"])<EPS
        stock = sum((number(q)*number(pos["marks"][c]) for c,q in pos["positions"].items()), ZERO)
        assert abs(stock-number(record["stocks"]))<EPS
        assert abs(D(record["economic_cash"])+number(record["stocks"])+D(record["cash_claim"])+
                   D(record["stock_claim"])-number(record["nav"]))<EPS
        f = record["funding"]
        due = maturity[day]
        assert f["due"]==due
        earlier = [r for r in postings[day] if r["phase"]=="BEFORE_OPEN"]
        assert [r["due"] for r in earlier]==sorted(k for k in pending if k<day)
        for r in earlier:
            credit,debit = pending.pop(r["due"])
            assert bank==D(r["bank_before"]) and (credit,debit)==(D(r["receivable"]),D(r["payable"]))
            bank += credit-debit
            assert bank==D(r["bank_after"]) and bank>=0
        bank -= totals["spent"]
        assert bank==D(f["bank_preopen"])
        assert pending=={k:tuple(map(D,v)) for k,v in f["preopen_pending"].items()}
        future_bank = bank
        future_after_due = []
        for k in sorted(pending.keys()|{due}):
            credit,debit = pending.get(k,(ZERO,ZERO))
            future_bank += credit-debit
            if k>=due:
                future_after_due.append(future_bank)
        power = max(ZERO,min(future_after_due))
        assert power==D(f["confirmed_power"])
        remaining = power
        purchases=iter(row for row in actions[day] if row.get("direction")=="BUY")
        for row in orders[day]:
            assert row["due"]==due and D(row["before"])==remaining
            assert 0<=row["filled_qty"]<=row["planned_qty"]
            reserve=number(row["filled_gross"])+number(row["fee"])
            remaining-=reserve
            assert remaining>=0 and D(row["after"])==remaining and D(row["reserved"])==reserve
            if reserve:
                action=next(purchases)
                assert row["code"]==action["code"] and row["filled_qty"]==action["delta_quantity"]
        assert next(purchases,None) is None
        assert power-remaining==totals["buy"]==D(f["reserved"])
        assert totals["sell"]==D(f["sell_credit"])
        if totals["buy"] or totals["sell"]:
            credit,debit=pending.get(due,(ZERO,ZERO))
            pending[due]=credit+totals["sell"],debit+totals["buy"]
        closing=[r for r in postings[day] if r["phase"]=="CLOSE"]
        assert [r["due"] for r in closing]==([day] if day in pending else [])
        for r in closing:
            credit,debit=pending.pop(day)
            assert bank==D(r["bank_before"]) and (credit,debit)==(D(r["receivable"]),D(r["payable"]))
            bank+=credit-debit
            assert bank==D(r["bank_after"]) and bank>=0
        assert bank==D(f["bank_close"]) and pending=={k:tuple(map(D,v)) for k,v in f["closing_pending"].items()}
        bank+=totals["corp"]
        v=number(record["nav"])
        exposures.append(float((stock+D(record["stock_claim"]))/v))
        if stock:
            effective.append(float(stock**2/sum((number(q)*number(pos["marks"][c]))**2
                                                  for c,q in pos["positions"].items())))
        turnover.append(float(totals["gross"]/v))
        histories.append(totals["gross"])
    assert pending=={k:tuple(map(D,v)) for k,v in data["terminal_trade_buckets"].items()}
    periods.finalize(data)
    periods.screen_nonnegative(data["custody"]["pending"])
    return periods,dict(audit="PASS",terminal_bank=str(bank),trades=len(data["actions"]),
                        t2_orders=len(data["orders"]),settlements=len(data["postings"]),
                        average_stock_and_claim_fraction=mean(exposures),
                        average_effective_holding_count_invested=mean(effective),
                        annualized_one_way_turnover=sum(turnover)/18,
                        maximum_held_names=max(len(r["positions"]) for r in data["positions"]),
                        cap_exceedance_at_open_days=sum((r["open_stock_fraction"] or 0)>r["g_cap"]+1e-8
                                                       for r in data["ledger"])), histories


def baseline_match(data):
    source = ARCHIVE/"consolidated-ledger.json.gz"
    pin=read(ARCHIVE/"artifact-index.json")["files"][source.name]["sha256"]
    assert sha256(source.read_bytes()).hexdigest()==pin
    ref=json.loads(gzip.decompress(source.read_bytes()))
    max_nav=max(abs(a["nav"]-b["nav"]) for a,b in zip(data["ledger"],ref["ledger"]["t2"],strict=True))
    assert max_nav<1e-6,max_nav
    for a,b in zip(data["actions"],ref["actions"]["t2"],strict=True):
        assert a.keys()==b.keys()
        assert all(isclose(v,b[k],rel_tol=0,abs_tol=1e-6) if isinstance(v,float) else v==b[k]
                   for k,v in a.items()), (a,b)
    assert data["rights"]==ref["rights"]["t2"]
    assert data["orders"]==ref["orders"] and data["postings"]==ref["postings"]
    for a,b in zip(data["positions"],ref["positions"]["t2"],strict=True):
        assert a["date"]==b["date"] and a["positions"]==b["positions"]
    return dict(archived_ledger_sha256=pin,actions=len(data["actions"]),max_abs_nav_difference_ntd=max_nav,
                rights_orders_postings_positions_equal=True)


def study(root):
    dates,settle = calendars(Path.cwd())
    maturity = dict(zip(settle,settle[2:]))
    benchmark = _benchmark(Path.cwd(),dates)
    results = {}
    bundles = {}
    releases = defaultdict(set)
    for name in CELLS:
        path=root/name/"ledger.json.gz"
        shared_baseline=name==CELLS[0] and not path.is_file()
        if shared_baseline:
            path=root/ENTRY_TOP20/"ledger.json.gz"
        data = json.loads(gzip.decompress(path.read_bytes()))
        bundles[name] = path, shared_baseline, data
        for row in data["rights"]:
            if row["kind"]=="STOCK_RELEASE_CLOSE":
                releases[row["date"]].add(row["key"].split("/")[1])
    observed_release_marks = defaultdict(dict)
    for year in sorted({int(day[:4]) for day in releases}):
        book=load_book(Path.cwd(),year)
        dates_needed={day for day in releases if day.startswith(str(year))}
        selected=book.loc[book.date.isin(pd.to_datetime(sorted(dates_needed))) & book.close.gt(0),
                          ["date","code","close"]]
        for row in selected.itertuples(index=False):
            day=row.date.date().isoformat()
            if row.code in releases[day]:
                observed_release_marks[day][row.code]=row.close
    common_caps=None
    for name,(path,shared_baseline,data) in bundles.items():
        if shared_baseline:
            assert not data["policy_counts"] and not data["policy_records"]
        caps=[r["g_cap"] for r in data["ledger"]]
        if common_caps is None:
            common_caps=caps
        assert caps==common_caps
        periods,account,gross = audit(data,dates,maturity,observed_release_marks)
        performance=metrics(data["ledger"],benchmark)
        stats=episode_stats(periods.completed)
        windows={}
        for label in ("2017-2020","2021-2025"):
            selected=[r for r in periods.completed if opening_period(r["first"])==label]
            windows[label]=episode_stats(selected)
            start_year,end_year=label.split("-")
            mark=[r for r in data["ledger"] if r["date"][:4]<=end_year][-1]["nav"]
            base=[r for r in data["ledger"] if r["date"][:4]<start_year]
            windows[label]["continuous_nav_return"]=mark/(base[-1]["nav"] if base else 1e6)-1
        sensitivity={}
        for bps in (25,45):
            step=D(bps-35)/10000
            adjusted=deepcopy(data["ledger"])
            change=ZERO
            for row,amount in zip(adjusted,gross,strict=True):
                change+=step*amount
                row["nav"]-=float(change)
            sensitivity[str(bps)]=dict(pinned_orders=True,performance=metrics(adjusted,benchmark),
                                       episodes=episode_stats(periods.completed,step))
        wins_0050=sum(r["return"]>r["0050_return"] for r in performance["annual_or_partial"].values())
        years=performance["annual_or_partial"]
        strongest=max(years,key=lambda year:years[year]["return"])
        strongest_excluded=(performance["terminal_multiple"]/(1+years[strongest]["return"]))**(1/8)-1
        results[name]=dict(performance=performance,closed_holdings=stats,open_holdings=len(periods.active),
            subwindows=windows,execution=account,policy_counts=data["policy_counts"],
            observed_episode_strata=episode_diagnostics(periods.completed),
            strict_annual_wins_vs_return_index=wins_0050,sensitivity=sensitivity,
            modeled_dual_gate=performance["cagr"]>.50 and stats["lower"]>=.60,
            strongest_year=strongest, fixed_path_cagr_excluding_strongest_year=strongest_excluded,
            preopen_capacity_method="Native confirmed T+2, fractional research carrier; no order-size/market-volume queue model",
            archive_parity=baseline_match(data) if name==CELLS[0] else None,
            reconstructed_from=path.parent.name)
        (root/name).mkdir(exist_ok=True)
        write(root/name/"episodes.json",dict(closed=periods.completed,open=list(periods.active.values())))
    write(root/"frontier.json",results)
    a,b,c,d=(results[k] for k in (CELLS[0],ENTRY,ADD,JOINT))
    signs=(1,-1,-1,1)
    folded=dict(log_terminal_wealth_interaction=sum(
        s*log(row["performance"]["terminal_multiple"]) for s,row in zip(signs,(a,b,c,d),strict=True)),
        win_rate_lower_bound_interaction=sum(
        s*row["closed_holdings"]["lower"] for s,row in zip(signs,(a,b,c,d),strict=True)))
    write(root/"interaction.json",folded)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root",type=Path,default=LOCAL)
    study(parser.parse_args().root)
