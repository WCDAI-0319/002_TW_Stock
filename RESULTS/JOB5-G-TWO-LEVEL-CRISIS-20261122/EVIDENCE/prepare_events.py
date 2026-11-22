"""Prepare the two independently authorized ETF quote and signal-clock windows."""
from argparse import Namespace
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import json
import sys
from urllib.request import Request,urlopen

import pandas as pd

from replay_crisis import LOCAL, OUT, PREVIOUS, ROOT, read, source_sha

NOV = ROOT / "RESULTS/JOB5-NOVEMBER-G-EVENT-SOURCES-20261122/EVIDENCE"
UPSTREAM = ROOT / "DATA/local/job5-november-g-event"
WINDOWS = {
    "jul_aug":{"start":"2026-07-15","end":"2026-08-12","witness":"2026-07-30","trade":"2026-07-31","pre":"2026-07-14"},
    "november":{"start":"2026-11-02","end":"2026-11-20","witness":"2026-11-02","trade":"2026-11-03","pre":"2026-10-30"},
}
STOCK_URL="https://www.twse.com.tw/rwd/zh/afterTrading/STOCK_DAY"
DIVIDEND_URL="https://www.twse.com.tw/zh/ETFortune/dividendList"


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def capture_item(item):
    name,url=item
    with urlopen(Request(url,headers={"User-Agent":"Mozilla/5.0"}),timeout=16) as response:
        raw=response.read()
    target=LOCAL/name
    target.write_bytes(raw)
    return {"file":name,"url":url,"sha256":sha(target),"bytes":len(raw)}


def quote_sources():
    months=("202607","202608")
    assets=[(f"0050-{month}.json",f"{STOCK_URL}?date={month}01&stockNo=0050&response=json") for month in months]
    assets.append(("0050-releases.html",DIVIDEND_URL))
    with ThreadPoolExecutor(max_workers=3) as pool:
        return list(pool.map(capture_item,assets))


def signals():
    upstream=read(NOV/"source-audit.json")
    so=UPSTREAM/"admitted-supplement.csv"
    if sha(so)!=upstream["admitted_supplement_sha256"]:
        raise ValueError("prior admitted event source changed")
    calendar=UPSTREAM/"calendar.csv"
    previous=UPSTREAM/"partial-engine/g-signals.csv"
    official_nov=pd.read_csv(NOV/"event-timeline.csv")
    cached=pd.read_csv(previous)
    assert cached.decision.tolist()==official_nov.decision.tolist()
    assert cached.g_state_015.tolist()==official_nov.partial_frozen_015.tolist()
    assert cached.g_state.tolist()==official_nov.partial_native_75.tolist()
    assert cached.orange_route_c.tolist()==official_nov.original_orange_c_witness.tolist()

    import infer_g
    july=WINDOWS["jul_aug"]
    available=pd.read_csv(so)
    cutoff=pd.Timestamp(july["end"]+"T09:00:00+08:00")
    rows=available.loc[pd.to_datetime(available.available_at,utc=True).le(cutoff)]
    sliced=LOCAL/"july-supplement.csv"
    rows.to_csv(sliced,index=False,lineterminator="\n")
    infer_g.FIRST_EVENT=july["start"]
    infer_g.LAST_EVENT=july["end"]
    out=LOCAL/"july-engine"
    infer_g.run(Namespace(mode="event",supplement=sliced,calendar=calendar,out=out))
    j=pd.read_csv(out/"g-signals.csv")
    assert bool(j.loc[j.decision.eq(july["witness"]),"orange_route_c"].item())
    manifest=dict(
        november_source_path=str(NOV.relative_to(ROOT)/"source-audit.json").replace("\\","/"),
        november_timeline_sha256=sha(NOV/"event-timeline.csv"),
        admitted_supplement_sha256=sha(so),july_supplement_sha256=sha(sliced),
        frozen_infer_sha256=source_sha(PREVIOUS/"infer_g.py"),
        release_inputs=upstream["prior_inputs"],calendar_sha256=sha(calendar))
    (LOCAL/"event-clock-source.json").write_text(json.dumps(manifest,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print("Event dates",len(j),len(cached),flush=True)
    print(j.loc[j.orange_route_c,["decision","next_exchange_open_date"]].to_string(index=False),flush=True)


if __name__=="__main__":
    lock=read(OUT/"frozen.json")
    if lock["source_sha256"]!=source_sha(OUT/"replay_crisis.py"):
        raise ValueError("binary rules were not frozen")
    files=quote_sources()
    (LOCAL/"market-capture.json").write_text(json.dumps(files,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    signals()
