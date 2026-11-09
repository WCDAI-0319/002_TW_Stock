"""Capture dated official market reports without modifying the retained research sources."""

import argparse
from calendar import monthrange
from concurrent.futures import ThreadPoolExecutor, as_completed
from hashlib import sha256
import json
from pathlib import Path
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from CODE.job5.replay_v5_preopen_35bps import calendars, write


LOCAL = Path("DATA/local/job5-overall-market")
TPEX = "https://www.tpex.org.tw/www/zh-tw/"
TWSE = "https://www.twse.com.tw/rwd/zh/"
LISTED = Path("DATA/raw/job2_block_c_mi_index_full_2017_2025")
FIRST = "2021-09-06"
LAST = "2025-12-31"


def url(base, **params):
    return base + "?" + urlencode(params | {"response": "json"})


def jobs(dates, *, full_tape):
    for y in range(2021, 2026):
        first, last = f"{y}/01/01", f"{y}/12/31"
        yield f"otc-events-{y}", url(TPEX+"bulletin/exDailyQ", startDate=first, endDate=last)
        for m in range(1, 13, 3):
            a, b = f"{y}/{m:02}/01", f"{y}/{m+2:02}/{monthrange(y,m+2)[1]:02}"
            yield f"otc-disposal-{y}-{m:02}", url(TPEX+"bulletin/disposal", code="", startDate=a, endDate=b,
                                                     id="", order="date", type="all")
            yield f"twse-disposal-{y}-{m:02}", url(TWSE+"announcement/punish",
                startDate=a.replace("/", ""), endDate=b.replace("/", ""), stockNo="")
        yield f"twse-events-{y}", url(TWSE+"exRight/TWT49U", startDate=f"{y}0101", endDate=f"{y}1231")
    if full_tape:
        for d in dates:
            if FIRST <= d <= LAST:
                yield "otc-daily-"+d, url(TPEX+"afterTrading/dailyQuotes", date=d.replace("-", "/"))


def inspect(raw, key):
    j = json.loads(raw)
    assert str(j.get("stat", "")).lower() == "ok", str(j.get("stat", ""))[:80]
    rows = (j["tables"][0]["data"] if "tables" in j else j["data"])
    assert isinstance(rows, list)
    if "-altered-" in key:
        day = key[-10:].replace("-", "")
        assert str(j["date"]).replace("/", "").replace("-", "") == day and rows
    if "daily" in key:
        day = key[-10:].replace("-", "")
        assert str(j["date"]).replace("/", "").replace("-", "") == day and len(rows) > 650
    return len(rows)


def get(root, key, address):
    file = root/(key+".json")
    try:
        raw = file.read_bytes()
        count = inspect(raw, key)
        return key, dict(url=address, sha256=sha256(raw).hexdigest(), rows=count)
    except (OSError, ValueError, AssertionError, KeyError, IndexError):
        pass
    error = None
    for delay in (0, 1, 3):
        try:
            if delay:
                time.sleep(delay)
            with urlopen(Request(address, headers={"User-Agent":"Mozilla/5.0"}), timeout=14) as reply:
                raw = reply.read()
            count = inspect(raw, key)
            from threading import get_ident
            temp = file.with_suffix(f".{get_ident()}.part")
            temp.write_bytes(raw)
            temp.replace(file)
            return key, dict(url=address, sha256=sha256(raw).hexdigest(), rows=count)
        except (OSError, ValueError, AssertionError, KeyError, IndexError) as exc:
            error = type(exc).__name__ + ": " + str(exc)[:130]
    return key, dict(url=address, status="UNVERIFIED", reason=error)


def collect(repo, *, full_tape):
    root = repo / LOCAL
    root.mkdir(parents=True, exist_ok=True)
    dates, _ = calendars(repo)
    counts = {"expected":0, "missing":[], "sha256_by_day":{}}
    for d in dates:
        if FIRST <= d <= LAST:
            counts["expected"] += 1
            file = repo/LISTED/("mi_index_"+d.replace("-", "")+".html")
            if file.is_file():
                counts["sha256_by_day"][d] = sha256(file.read_bytes()).hexdigest()
            else:
                counts["missing"].append(d)
    results = {}
    with ThreadPoolExecutor(max_workers=6) as executor:
        pending = [executor.submit(get, root, key, address) for key,address in jobs(dates,full_tape=full_tape)]
        for i, future in enumerate(as_completed(pending),1):
            key, result = future.result()
            results[key] = result
            if i % 100 == 0:
                print(f"checked {i}/{len(pending)} reports", flush=True)
    print(write(root / ("market-all.json" if full_tape else "market-batch.json"),
                dict(listed_archive=counts, reports=results)))
    print(len(results), "reports;", sum("status" in r for r in results.values()), "unverified", flush=True)


def altered(repo, output_name):
    root=repo/LOCAL
    root.mkdir(parents=True,exist_ok=True)
    dates,_=calendars(repo)
    requests=[]
    for d in dates:
        if not FIRST <= d <= LAST:
            continue
        requests += [
            ("otc-altered-"+d,url(TPEX+"afterTrading/chtm",date=d.replace("-","/"),query="")),
            ("twse-altered-"+d,url("https://wwwc.twse.com.tw/exchangeReport/TWT85U",date=d.replace("-","")))]
    result={}
    with ThreadPoolExecutor(max_workers=8) as pool:
        pending=[pool.submit(get,root,key,address) for key,address in requests]
        for i,f in enumerate(as_completed(pending),1):
            key,value=f.result()
            result[key]=value
            if i % 200 == 0:
                print(f"checked {i}/{len(pending)} altered-route tables",flush=True)
    print(write(root/output_name,result))
    print("altered reports",len(result),"unverified",sum("status" in x for x in result.values()),flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full-tape", action="store_true")
    parser.add_argument("--altered",action="store_true")
    parser.add_argument("--altered-output",choices=("altered-manifest.json","altered-final.json"),default="altered-final.json")
    opts = parser.parse_args()
    if opts.altered:
        altered(Path.cwd(),opts.altered_output)
    else:
        collect(Path.cwd(), full_tape=opts.full_tape)
