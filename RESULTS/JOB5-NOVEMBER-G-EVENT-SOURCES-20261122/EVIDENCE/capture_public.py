"""Capture only public official inputs for the bounded November event.

Raw source bytes stay in DATA/local. The recorded retrieval clock is provenance
for this capture; the dated publication rules are checked separately.
"""
from argparse import ArgumentParser
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[3]
LOCAL = ROOT / "DATA/local/job5-november-g-event"
RAW = LOCAL / "public-raw"
TWSE = "https://www.twse.com.tw"
CBC = "https://www.cbc.gov.tw"
CUT = "2026-11-20"


def iso_date(value):
    year, month, day = str(value).strip().split("/")
    return f"{int(year)+1911:04d}-{int(month):02d}-{int(day):02d}"


def capture(entry):
    name, url = entry
    target = RAW / name
    try:
        req = Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept":"*/*"})
        with urlopen(req, timeout=14) as reply:
            body = reply.read(3_000_001)
            if len(body) > 3_000_000:
                raise ValueError("capture exceeds expected payload size")
            target.write_bytes(body)
            return dict(file=name, url=url, final_url=reply.geturl(), status=reply.status,
                        sha256=sha256(body).hexdigest(), bytes=len(body),
                        retrieved_at=datetime.now(timezone.utc).isoformat())
    except (OSError, ValueError) as error:
        return dict(file=name, url=url, status="UNAVAILABLE",
                    error=type(error).__name__, transport_reason=str(error)[:120])



def supplemental(records):
    extra = [
        ("sloos-table-1-202610.pdf","https://www.federalreserve.gov/data/documents/sloos-202610-table-1.pdf"),
        ("sloos-chart-202610.html","https://www.federalreserve.gov/data/sloos/sloos-202610-chart-data.htm"),
        ("sloos-release-calendar.html","https://www.federalreserve.gov/data/releaseschedule.htm"),
        ("fed-yen-20261116.html","https://www.federalreserve.gov/releases/h10/20261116/"),
        ("fed-yen-20261109.html","https://www.federalreserve.gov/releases/h10/20261109/"),
        ("fed-yen-releases.html","https://www.federalreserve.gov/releases/h10/"),
        ("cbc-call-en.html","https://www.cbc.gov.tw/en/lp-696-2.html"),
        ("margin-clock-20261119.html",f"{TWSE}/exchangeReport/MI_MARGN?date=20261119&response=html&selectType=MS"),
    ]
    extra.extend((r["file"].removesuffix(".json")+"-alternate.json",r["url"].replace(
        "/rwd/zh/marginTrading/","/exchangeReport/")) for r in records
        if r["file"].startswith("margin-2026-") and r["status"]!=200)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(capture,extra))
    print("Further official responses",sum(r["status"]==200 for r in results),"/",len(results),flush=True)
    return records+results


def margin_warmup():
    import csv
    RAW.mkdir(parents=True, exist_ok=True)
    path = ROOT / ("DATA/derived/job2_block_e/allocation_candidates_20260921_v3/"
                   "light_switch_015_replay/daily_g_ledger_2017_2025.csv")
    with path.open(encoding="utf-8-sig", newline="") as file:
        days=[row["decision_date"] for row in csv.DictReader(file)
              if "2024-07-11"<=row["decision_date"]<"2026-01-01"]
    entries=[(f"margin-{day}-warm.json",f"{TWSE}/exchangeReport/MI_MARGN?date={day.replace('-','')}&selectType=MS&response=json")
             for day in days]
    with ThreadPoolExecutor(max_workers=4) as pool:
        result=[]
        for i,record in enumerate(pool.map(capture,entries),1):
            result.append(record)
            if i%80==0:
                print("MI_MARGN historical gap",i,"/",len(entries),flush=True)
    index=LOCAL/"margin-warmup-index.json"
    index.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("MI_MARGN historical gap acquired",sum(r["status"]==200 for r in result),"/",len(entries),flush=True)
    missing=[(r["file"].removesuffix("-warm.json")+"-warm-alt.json",
              r["url"].replace("/exchangeReport/","/rwd/zh/marginTrading/"))
             for r in result if r["status"]!=200]
    with ThreadPoolExecutor(max_workers=4) as pool:
        alternate=list(pool.map(capture,missing))
    (LOCAL/"margin-warmup-alternate-index.json").write_text(
        json.dumps(alternate,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")


def main():
    RAW.mkdir(parents=True,exist_ok=True)
    entries = []
    for month in range(1,12):
        label = f"2026{month:02d}"
        for key, end in (("ohlc","TAIEX/MI_5MINS_HIST"),("volume","afterTrading/FMTQIK")):
            entries.append((f"{key}-{label}.json", f"{TWSE}/rwd/zh/{end}?date={label}01&response=json"))
    entries += [
        ("0050-202611.json",f"{TWSE}/rwd/zh/afterTrading/STOCK_DAY?date=20261101&stockNo=0050&response=json"),
        ("0050-202610.json",f"{TWSE}/rwd/zh/afterTrading/STOCK_DAY?date=20261001&stockNo=0050&response=json"),
        ("ohlc-202610-crosscheck.html",f"{TWSE}/indicesReport/MI_5MINS_HIST?date=20261001&response=html"),
        ("holiday-115.html",f"{TWSE}/holidaySchedule/holidaySchedule?queryYear=91&response=html"),
        ("taiex-disclosure.pdf",f"{TWSE}/downloads/zh/products/indices/IndexS04.pdf"),
        ("twse-trading.html",f"{TWSE}/en/products/system/trading.html"),
        ("sloos-202610.pdf","https://www.federalreserve.gov/data/documents/sloos-202610.pdf"),
        ("vix-2026.csv","https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"),
        ("vix3m-2026.csv","https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv"),
        ("vix-clock.pdf","https://cdn.cboe.com/resources/indices/governance/Volatility_Index_Methodology_Cboe_Volatility_Index.pdf"),
        ("vix3m-clock.pdf","https://cdn.cboe.com/api/global/us_indices/governance/Volatility_Index_Methodology_Selected_SPX_Target_Expected_Volatility_Term_Indices.pdf"),
        ("sox-clock.pdf","https://indexes.nasdaq.com/docs/methodology_SOX.pdf"),
        ("comp-clock.pdf","https://indexes.nasdaq.com/docs/methodology_COMP.pdf"),
    ]
    for label in ("SOX","COMP"):
        entries.append((f"{label.lower()}-2026.json",f"https://api.nasdaq.com/api/quote/{label}/historical?assetclass=index&fromdate=2026-01-01&todate=2026-11-20&limit=250"))
    for page in range(1,5):
        entries.extend((f"cbc-{key}-{page}.html",f"{CBC}/tw/lp-{series}-1-{page}-60.html")
                       for key,series in (("call",641),("fx",645)))
    entries.append(("cbc-fx-year.html",f"{CBC}/tw/lp-645-1.html"))
    for series in ("BAMLH0A0HYM2","BAA10Y","DEXJPUS","DGS2","DFII10","T10Y2Y"):
        entries.append((f"fred-{series}.csv",f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}&cosd=2026-01-01&coed=2026-11-20"))
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(capture, entries))
    print("Monthly/sources",len(results),"captured",sum(x["status"]==200 for x in results),flush=True)
    dates = []
    for month in range(1,12):
        path = RAW / f"ohlc-2026{month:02d}.json"
        if not path.exists():
            continue
        data = json.loads(path.read_bytes())
        if data.get("stat") == "OK":
            dates.extend(iso_date(row[0]) for row in data["data"] if iso_date(row[0]) <= CUT)
    tc = [(f"margin-{d}.json",f"{TWSE}/rwd/zh/marginTrading/MI_MARGN?date={d.replace('-','')}&selectType=MS&response=json")
          for d in sorted(set(dates))]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for i,item in enumerate(pool.map(capture,tc),1):
            results.append(item)
            if i % 40 == 0:
                print("TWSE margin day captures",i,"/",len(tc),flush=True)
    results = supplemental(results)
    (LOCAL / "capture-index.json").write_text(json.dumps(results,ensure_ascii=False,indent=2)+"\n",
                                             encoding="utf-8",newline="\n")
    print("Capture count",len(results),"200",sum(x["status"]==200 for x in results),flush=True)


if __name__ == "__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--margin-warmup",action="store_true")
    if parser.parse_args().margin_warmup:
        margin_warmup()
    else:
        main()
