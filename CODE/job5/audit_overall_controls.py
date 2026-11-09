"""Reconcile annual source carriage and funding limitations for the original controls."""

import argparse
from decimal import Decimal as D
import json
from pathlib import Path

import pandas as pd

from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import calendars, write
from CODE.job5.entitlement_control_ledger import listed_quotes
from CODE.job5.overall_market_sources import LISTED


BOOK = Path("RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w12-source-dependency-bindings.json")
OLD = Path("DATA/local/job5-v5-35bps-dynamic-replay")
CARRIER_PINS = {
    BOOK:"498d4ddffd84684d695aa076b9adb3e8a54a2d9b727979eb19f69edfc557cc50",
    OLD/"legacy-replay.json":"e598e2c991203c6f4ebe7bf8386467bbb0bb5d733eb0e12365148647895c707e",
    OLD/"t2-settlement-shadow.json":"9ccf0683e2bcebc71649f692999699974c39c7597b26cadec1d692974ae1771b",
    LISTED/"mi_index_20230525.html":"115e13ab540c938bd479e7a6f649462656ec5c9de1d3174d9aa5680f10c45eef",
    LISTED/"mi_index_20250206.html":"c4235c3acc70297d791f458a593fdf438715d7e722032069da4ac9590cf49198",
}
DAYS=("2023-05-25","2025-02-06")


def scan(repo):
    for file, expected in CARRIER_PINS.items():
        assert digest(repo/file) == expected, file
    calendar,_ = calendars(repo)
    b = json.loads((repo/BOOK).read_bytes())
    legacy = json.loads((repo/OLD/"legacy-replay.json").read_bytes())
    shadow = json.loads((repo/OLD/"t2-settlement-shadow.json").read_bytes())
    assert [r["date"] for r in legacy["daily"]] == [r["date"] for r in shadow] == calendar
    for basis in ("confirmed_net","settled_cash"):
        assert sum(D(r["legacy_filled_buy_cash"]) - D(r[basis]) > D(".001") for r in shadow) == (
            659 if basis=="confirmed_net" else 1157)
    days, anomalies, venue = [], {}, {}
    yearly = {}
    for part in b["book_partitions"]:
        file = repo/part["path"]
        assert digest(file) == part["sha256"]
        q = pd.read_csv(file,usecols=["date","code","close","open","high","low","volume","main_entry_eligible"],
                        dtype={"code":str},low_memory=False)
        assert len(q)==int(part["rows"])
        n = q.groupby("date",sort=True).size()
        days.extend(n.index.tolist())
        low = n.lt(.8*(n.shift()+n.shift(-1))/2)
        anomalies.update({d:int(k) for d,k in n[low].items()})
        yr = str(part["year"])
        coverage = {}
        for basis in ("confirmed_net","settled_cash"):
            coverage[basis] = sum(r["date"].startswith(yr) and D(r["legacy_filled_buy_cash"])-D(r[basis])>D(".001")
                                  for r in shadow)
        yearly[yr]={"sessions":len(n),"rows":len(q),"positive_ohlcv":int(q[["open","high","low","close","volume"]].gt(0).all(axis=1).sum()),
                    "native_main_entry_eligible":int(q.main_entry_eligible.sum()),
                    "old_buy_cash_exceeds_shadow":coverage,"source":part["path"],"sha256":part["sha256"]}
        for d in DAYS:
            if not d.startswith(yr):
                continue
            pos = n.index.get_loc(d)
            prev,next_day = n.index[pos-1],n.index[pos+1]
            path=LISTED/("mi_index_"+d.replace("-","")+".html")
            official={c:v for c,v in listed_quotes(repo/path,CARRIER_PINS[path]).items() if v}
            now=set(q.loc[q.date.eq(d),"code"])
            both=set(q.loc[q.date.eq(prev),"code"])&set(q.loc[q.date.eq(next_day),"code"])
            old=q.loc[q.date.eq(prev)].set_index("code").close
            positions=next(r["positions"] for r in legacy["positions_by_date"] if r["date"]==d)
            changed=set(positions) & official.keys() & (set(old.index)-now)
            stale=sum((D(str(positions[c]))*D(str(old[c])) for c in changed),D(0))
            change=sum((D(str(positions[c]))*(official[c]["close"]-D(str(old[c]))) for c in changed),D(0))
            value=next(r["nav"] for r in legacy["daily"] if r["date"]==d)
            venue[d]={"retained_rows":len(now),"prior_rows":int(n[prev]),"following_rows":int(n[next_day]),
                      "missing_listed_positive":len(official.keys()-now),"missing_listed_both_neighbors":len((official.keys()-now)&both),
                      "stale_held_codes":sorted(changed),"stale_value":stale,"old_NAV":value,"static_NAV_change":change}
    assert days == calendar and set(anomalies)==set(DAYS) and len(legacy["actions"])==22256
    return {"grade":"ORIGINAL_IDENTITY_LEGACY_EXECUTION_AND_SHADOW_ONLY",
            "formal_same_policy_status":"UNKNOWN",
            "funding_gap_definition":"Old filled buy cash is a lower bound for preopen limit reservation. A day within the shadow power remains unverified.",
            "inputs_sha256":{f.as_posix():p for f,p in CARRIER_PINS.items()},
            "annual":yearly,"market_anomalies":venue,"legacy_actions":len(legacy["actions"]),
            "legacy_insufficient_days":{"confirmed":659,"settled":1157},
            "exact_shadow_witnesses":[r for r in shadow if r["date"] in {"2018-01-02","2023-05-25","2023-05-26","2023-05-29","2025-02-06"}]}


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    args=p.parse_args()
    print(write(args.out,scan(Path.cwd())))
