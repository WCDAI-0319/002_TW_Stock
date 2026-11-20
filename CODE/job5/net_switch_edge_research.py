"""Frozen five-session switch-edge research on the retained native V5 carrier."""
from argparse import ArgumentParser
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from decimal import localcontext
from hashlib import sha256
from itertools import combinations
from math import fsum, isfinite
from pathlib import Path
from unittest.mock import patch
import gzip
import json

from CODE.job5 import balanced_strategy_frontier as frontier

TASK = Path("RESULTS/JOB5-NET-SWITCH-EDGE-20261120")
LOCAL = Path("DATA/local/job5-net-switch")
EDGE = "net_edge"
CONTROL = "native_rank_quota"
RETURN_CUTOFF = "2021-12-31"
FIRST_TEST = "2022-01-01"
RANK_CUTS = (.75, .85, .90, .95, .98)
HORIZON = 5
MIN_LABEL_DAYS = 40
PRIOR_ROWS = 500
MAX_PAIR_COUNT = 2
MAX_PAIR_WEIGHT = .15
SAME_BUDGET_TOLERANCE = .0025  # NAV fraction, 25 basis points.
ONE_SIDE_COST = .0035
EPS = 1e-10
BOOK_INDEX = Path("DATA/derived/job4_capital_rotation_20261002/opportunity_book.csv.gz")


@dataclass(frozen=True)
class Pair:
    incoming: str
    outgoing: str
    weight: float
    edge: float
    rank: int


def expected_edge(new, unchanged):
    return new-unchanged-2*ONE_SIDE_COST


class SignalBook:
    def __init__(self, values):
        self.walk = values["walk_forward"]
        self.lock = values["locked"]

    def expected(self, signal, rank, confirmed):
        if rank is None or not isfinite(rank) or not 0 <= rank <= 1:
            return None
        model = self.walk.get(signal) if signal < FIRST_TEST else self.lock
        if model is None:
            return None
        if model["available_through"] > signal:
            raise ValueError("mature-label clock exceeds the signal date")
        key = f"{bisect_right(RANK_CUTS,rank)}:{int(bool(confirmed))}"
        return model["means"].get(key)


def choose_swaps(pairs, budget):
    """Positive expected NTD edge and an original-rank quota on the same state."""
    feasible = [subset for length in range(1,min(len(pairs),MAX_PAIR_COUNT)+1)
                for subset in combinations(pairs,length)
                if fsum(p.weight for p in subset) <= budget+EPS]
    allowed = [s for s in feasible if all(p.edge > 0 for p in s)]
    if not allowed:
        return set(),set()

    def rank(s):
        return tuple(sorted(p.rank for p in s))

    winner = min(allowed,key=lambda s:(-fsum(p.edge*p.weight for p in s),rank(s)))
    quota = fsum(p.weight for p in winner)
    matched = [s for s in feasible if len(s)==len(winner)
               and abs(fsum(p.weight for p in s)-quota) <= SAME_BUDGET_TOLERANCE+EPS]
    original = min(matched,key=lambda s:(rank(s),abs(fsum(p.weight for p in s)-quota)))
    return {p.incoming for p in winner},{p.incoming for p in original}


def switch_targets(target_weights, pairs, selected):
    adjustments = {}
    for pair in pairs:
        if pair.incoming not in selected:
            if target_weights[pair.outgoing] != 0 or target_weights[pair.incoming] != pair.weight:
                raise ValueError("switch target cannot preserve the native displacement budget")
            adjustments[pair.outgoing] = pair.weight
            adjustments[pair.incoming] = 0.
    adjusted_total = fsum(adjustments.get(code,weight) for code,weight in target_weights.items())
    if abs(adjusted_total-fsum(target_weights.values())) > EPS:
        raise ValueError("switch policy changed intended total G exposure")
    if sum(adjustments.get(code,weight)>EPS for code,weight in target_weights.items()) != sum(
            weight>EPS for weight in target_weights.values()):
        raise ValueError("switch policy changed intended holding count")
    return adjustments


def read_zip(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def save(path, value):
    raw=(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf8")
    path.write_bytes(gzip.compress(raw,mtime=0) if path.suffix==".gz" else raw)


def label_data(repo, dates):
    import numpy as np
    import pandas as pd

    from CODE.research.job4_opportunity_book import load_book

    columns=["date","code","open","ret20_percentile","i_revenue_confirmed",
             "research_feature_eligible","ca_quarantine_clean"]
    frame=pd.concat([load_book(repo,year)[columns] for year in range(2017,2022)],ignore_index=True)
    frame=frame.sort_values(["code","date"],ignore_index=True)
    position={pd.Timestamp(day):i for i,day in enumerate(dates) if day<=RETURN_CUTOFF}
    frame["session"]=frame.date.map(position)
    grouped=frame.groupby("code",sort=False)
    first=grouped.open.shift(-1)
    last=grouped.open.shift(-(HORIZON+1))
    end=grouped.date.shift(-(HORIZON+1))
    same_clock=(grouped.session.shift(-1)==frame.session+1) & (
        grouped.session.shift(-(HORIZON+1))==frame.session+HORIZON+1)
    fit=frame.research_feature_eligible.eq(True)&frame.ca_quarantine_clean.eq(True)&(
        grouped.ca_quarantine_clean.shift(-(HORIZON+1)).eq(True))
    fit &= same_clock & first.gt(0) & last.gt(0) & frame.ret20_percentile.between(0,1)
    returns=(last[fit]/first[fit]-1).clip(-.25,.25)
    table=pd.DataFrame(dict(
        maturity=end[fit].dt.strftime("%Y-%m-%d"),code=frame.loc[fit,"code"],
        rank=np.searchsorted(RANK_CUTS,frame.loc[fit,"ret20_percentile"],side="right"),
        confirmed=frame.loc[fit,"i_revenue_confirmed"].eq(True).astype(int),
        wrapped_return=returns,
    ))
    # Reconcile known effective-date events on the holding interval as each label matures.
    # Event lookup never enters forecast decisions.
    events,capital,*_=frontier.source_inputs(repo)
    last_dates=sorted(position,key=position.get)
    first_index={day.date().isoformat():i for i,day in enumerate(last_dates)}
    excluded=set()
    for day in sorted(set(events)|set(capital)):
        if day not in first_index:
            continue
        ix=first_index[day]
        codes=set(events.get(day,{}))
        codes.update(str(row["code"]) for row in capital.get(day,()))
        for maturity in last_dates[ix:ix+HORIZON+1]:
            excluded.update((maturity.date().isoformat(),code) for code in codes)
    if excluded:
        table=table.loc[~pd.MultiIndex.from_frame(table[["maturity","code"]]).isin(excluded)]
    return table.groupby(["maturity","rank","confirmed"],sort=True).wrapped_return.agg(["size","sum"]).reset_index()


def freeze(repo):
    from CODE.job5.replay_v5_preopen_35bps import calendars

    dates,_=calendars(repo)
    samples=label_data(repo,dates)
    batches=defaultdict(list)
    for row in samples.itertuples(index=False):
        batches[row.maturity].append((f"{row.rank}:{row.confirmed}",int(row.size),float(row.sum)))
    counts,tallies=Counter(),defaultdict(float)
    snapshots={}
    mature_days=0
    last_date=None
    for day in dates:
        if day > RETURN_CUTOFF:
            break
        if day in batches:
            mature_days+=1
            last_date=day
            for key,count,total in batches[day]:
                counts[key]+=count
                tallies[key]+=total
        if mature_days<MIN_LABEL_DAYS:
            continue
        overall=fsum(tallies.values())/sum(counts.values())
        snapshots[day]=dict(available_through=last_date,mature_days=mature_days,count=sum(counts.values()),
                            counts=dict(counts),pooled_expected=overall,
                            means={key:(tallies[key]+PRIOR_ROWS*overall)/(counts[key]+PRIOR_ROWS)
                                   for key in (f"{b}:{i}" for b in range(len(RANK_CUTS)+1) for i in (0,1))})
    if not snapshots:
        raise ValueError("no matured calibration support")
    latest=snapshots[max(snapshots)]
    out=repo/LOCAL
    out.mkdir(parents=True,exist_ok=True)
    result=dict(
        cutoff=RETURN_CUTOFF,uses_2026_outcomes=False,
        labels="next-session open to fifth subsequent session open, exact calendar, capped +/-25%",
        snapshot_method="expanding matured labels 2017–2021 and one fixed snapshot for 2022–2025",
        features="prior-date Ret20 rank bin x confirmed published revenue",
        rank_cuts=RANK_CUTS,min_label_days=MIN_LABEL_DAYS,prior_rows=PRIOR_ROWS,
        one_side_rate=ONE_SIDE_COST,horizon=HORIZON,max_pairs=MAX_PAIR_COUNT,max_pair_weight=MAX_PAIR_WEIGHT,
        paired_weight_tolerance=SAME_BUDGET_TOLERANCE,
        quota="fixed 2 pairs and 15% NAV gross ceiling, reduced by confirmed T+2 capacity after native priority demand",
        control="same-state edge-derived pair count and nominal range, then native-rank priority among feasible subsets",
        source_sha=sha(Path(__file__)),opportunity_book_index_sha=sha(repo/BOOK_INDEX),
        locked=latest,walk_forward=snapshots)
    save(out/"frozen-model.json",result)
    print("Frozen",len(snapshots),latest["count"],latest["available_through"],latest["means"],flush=True)


def score_priority(row):
    score=float(row.original_quality_score)
    return -score if isfinite(score) else float("inf")


def switch_policy(model, bands):
    from CODE.research.job4_rotation_execution import wallet_value

    class SwitchPolicy(frontier.ExecutionPolicy):
        def preview(self,chain,ranks,native,funding,wallet,targets,prices,parameters):
            day=parameters["execution_date"].date().isoformat()
            signal=parameters["decision_date"].date().isoformat()
            value=wallet_value(wallet,prices)
            nav,held=value["nav"],value["quantities"]
            rows={str(r.code):r for r in targets.itertuples(index=False)}
            target={code:float(r.target_weight) for code,r in rows.items()}
            existing={c:q*prices[c]/nav for c,q in held.items()}
            incoming=sorted((c for c,r in rows.items() if c not in held and r.tradable
                             and r.reason=="NEW_ENTRY" and target[c]>EPS),
                            key=lambda c:(score_priority(rows[c]),c))
            natural_slots=max(0,sum(w>EPS for w in target.values())-len(held))
            natural_weight=max(0.,fsum(target.values())-fsum(existing.values()))
            eligible_out={c for c,r in rows.items() if c in held and r.tradable
                          and r.reason=="REPLACEMENT" and target[c]==0.}
            memo=dict(counts=Counter(),pairs=[],opening_nav=nav)
            fills_needed=max(natural_slots,bands.get(signal,0))
            # Use the larger of free target breadth or the reserved native cash route.
            ranked_swaps=[]
            for ordinal,c in enumerate(incoming):
                if ordinal < fills_needed:
                    memo["counts"]["ordinary_vacancy_new_entry"]+=1
                    natural_weight=max(0.,natural_weight-target[c])
                elif natural_weight>EPS:
                    memo["counts"]["exposure_increase_new_cash"]+=1
                    natural_weight=max(0.,natural_weight-target[c])
                else:
                    ranked_swaps.append((ordinal,c))
            paired=[]
            for ordinal,c in ranked_swaps:
                viable=[v for v in eligible_out if existing[v]>=target[c]]
                if not viable:
                    memo["counts"]["unpaired_native_new_entry"]+=1
                    continue
                # Latest decision data as retained by the unmodified V5 opportunity book.
                new=model.expected(signal,ranks.get(c),rows[c].i_revenue_confirmed)
                if new is None:
                    memo["counts"]["estimate_unknown_new_entry"]+=1
                    continue
                possible=[]
                for code in viable:
                    old=model.expected(signal,ranks.get(code),rows[code].i_revenue_confirmed)
                    if old is not None:
                        possible.append((code,old))
                if not possible:
                    memo["counts"]["estimate_unknown_old_holding"]+=1
                    continue
                old,old_mean=min(possible,key=lambda z:(existing[z[0]],-score_priority(rows[z[0]]),z[0]))
                eligible_out.remove(old)
                paired.append(Pair(c,old,target[c],expected_edge(new,old_mean),ordinal))
            paired_codes={p.incoming for p in paired}
            unmoved_demand=fsum(max(0.,target[c]-existing.get(c,0.)) for c,r in rows.items()
                                if c not in paired_codes and r.tradable)
            buying=float(funding.remaining)/(nav*(1+ONE_SIDE_COST))
            budget=min(MAX_PAIR_WEIGHT,max(0.,buying-unmoved_demand))
            edge,control=choose_swaps(paired,budget)
            selected=edge if self.label==EDGE else control
            changes=switch_targets(target,paired,selected)
            memo.update(pairs=[dict(asdict(p),approved=p.incoming in selected,
                                   edge_choice=p.incoming in edge,rank_choice=p.incoming in control)
                               for p in paired],budget=budget,non_switch_buy_demand_weight=unmoved_demand,
                        confirmed_buying_budget_weight=buying,signal=signal,date=day)
            if changes:
                memo["counts"]["days_target_changed"]+=1
            return changes,memo

        def execute(self,chain,ranks,native,funding,wallet,targets,prices,**parameters):
            try:
                return super().execute(chain,ranks,native,funding,wallet,targets,prices,**parameters)
            except ValueError as error:
                if str(error)!=frontier.CAPACITY_CONFLICT or not parameters["no_trade_band_bps"]:
                    raise
                result,receipt=super().execute(chain,ranks,native,funding,wallet,targets,prices,
                                               **{**parameters,"no_trade_band_bps":0.})
                receipt[1]["counts"]["zero_band_capacity_fallback"]+=1
                return result,receipt

        def commit(self,day,receipt,actions):
            changes,memo=receipt
            self.counts.update(memo["counts"])
            if not memo["pairs"] and not memo["counts"].get("zero_band_capacity_fallback"):
                return
            buys=defaultdict(float); sells=defaultdict(float)
            for row in actions:
                if row.get("direction")=="BUY":
                    buys[row["code"]]+=row["notional"]
                else:
                    sells[row["code"]]+=row["notional"]
            for item in memo["pairs"]:
                item["actual_buy_ntd"]=buys[item["incoming"]]
                item["actual_sale_ntd"]=sells[item["outgoing"]]
                item["matched_actual_ntd"]=min(item["actual_buy_ntd"],item["actual_sale_ntd"])
            self.records.append(memo)
    return SwitchPolicy


def replay(repo, names):
    locked=json.loads((repo/LOCAL/"frozen-model.json").read_bytes())
    if locked["source_sha"] != sha(Path(__file__)) or locked["opportunity_book_index_sha"]!=sha(repo/BOOK_INDEX):
        raise ValueError("frozen research source digest drift")
    model=SignalBook(locked)
    policy=switch_policy(model,{})
    # Retain exactly the existing native feature extraction on the preceding frame.
    rank_cells={**frontier.ENTRY_CUTS, **{label:None for label in names}}
    with patch.object(frontier,"ExecutionPolicy",policy), patch.object(frontier,"ENTRY_CUTS",rank_cells), \
            patch.object(frontier,"LOCAL",repo/LOCAL):
        frontier.run(repo,names)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("phase",choices=("freeze","replay"))
    parser.add_argument("arms",nargs="*",choices=(EDGE,CONTROL),default=None)
    args=parser.parse_args()
    with localcontext() as ctx:
        ctx.prec=60
        if args.phase=="freeze":
            freeze(Path.cwd())
        else:
            replay(Path.cwd(),args.arms or [EDGE,CONTROL])


if __name__ == "__main__":
    main()
