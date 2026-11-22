"""Rebuild the exact admitted subset and keep the full seven-pool result unknown."""
import csv
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZipFile
from zoneinfo import ZoneInfo

import pandas as pd

from capture_public import CUT, LOCAL, RAW, ROOT, iso_date

EVIDENCE = Path(__file__).resolve().parent
PREVIOUS = ROOT / "RESULTS/JOB5-G-WARNING-REENTRY-20261122/EVIDENCE"
sys.path[:0] = [str(PREVIOUS),str(ROOT)]
from infer_g import SUPPLEMENT_COLUMNS, load_fixed
from CODE.tw_g import sources
from CODE.tw_g.run_historical_foundation import load_twse_margin_cache
from CODE.research.materialize_job2_p5p7_risks import p7_margin_level_risks
from CODE.research.replay_job2_formal_g_candidate import prepare_candidate_rows

TWG = ROOT / "DATA/raw/tw_g"
R2 = TWG / "r2_20260910"
HA = TWG / "acquisition_breaker_20260911/taiex_ohlc"
START = "2026-11-02"
P1 = ("P1.1","P1.2","P1.3","P1.4","P1.5","P1.6","P1.16")


def save_json(path, data):
    path.write_text(json.dumps(data,allow_nan=False,ensure_ascii=False,indent=2)+"\n",
                    encoding="utf-8",newline="\n")


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def bound(day, clock, region):
    local = datetime.fromisoformat(f"{day}T{clock}").replace(tzinfo=ZoneInfo(region))
    return local.isoformat()


def unique_frames(frames):
    result = pd.concat(frames, ignore_index=True)
    if result.observation_date.duplicated().any():
        raise ValueError("unexpected repeated observation date")
    return result


def monthly(kind):
    collected = {}
    for month in range(1,12):
        path = RAW / f"{kind}-2026{month:02d}.json"
        payload = json.loads(path.read_bytes())
        assert payload["stat"]=="OK"
        for record in payload["data"]:
            day=iso_date(record[0])
            if day>CUT:
                continue
            assert day.startswith(f"2026-{month:02d}") and day not in collected
            collected[day]=(record, path)
    return dict(sorted(collected.items()))


def p1_input(ohlc, dates, expected):
    paths=sorted(HA.glob("*.csv"))
    assert len(paths)==108
    joined = unique_frames([sources.parse_twse_taiex_ohlc(path.read_bytes()) for path in paths])
    assert joined["observation_date"].dt.strftime("%Y-%m-%d").tolist()==expected
    o26=pd.DataFrame(
        [[pd.Timestamp(day),*(float(v.replace(",","")) for v in values[1:5])]
         for day,(values,_) in ohlc.items()],columns=["observation_date","open","high","low","close"])
    combined=unique_frames([joined,o26])
    assert (combined["high"]>=combined[["open","close","low"]].max(axis=1)).all()
    assert (combined["low"]<=combined[["open","close","high"]].min(axis=1)).all()
    return sources.build_taiex_p1_risks(combined,dates)


def p3_market(ohlc, volume, dates):
    for day, (bar,_) in ohlc.items():
        assert float(bar[4].replace(",",""))==float(volume[day][0][4].replace(",",""))
    with ZipFile(R2/"twse_fmtqik_2017_2025.zip") as z:
        base=[sources.parse_twse_monthly_market(z.read(n),dates) for n in sorted(z.namelist())]
    actual=[sources.parse_twse_monthly_market(path.read_bytes(),dates) for path in sorted({p for _,p in volume.values()})]
    return unique_frames(base+actual)


def from_cbc(prefix, dates, cert):
    table={}
    provenance={}
    for file in sorted(RAW.glob(f"cbc-{prefix}-[1-4].html")):
        parser=sources._TableParser()
        parser.feed(file.read_text(encoding="utf-8"))
        idx=next(t for t in parser.tables if t and t[0][-1]==("NTD/USD" if prefix=="fx" else "利率"))
        for line in idx[1:]:
            day=datetime.strptime(line[0],"%Y/%m/%d").date().isoformat()
            if day.startswith("2026") and day<=CUT:
                val=float(line[1].replace(",",""))
                assert table.get(day,val)==val
                table[day]=val
                provenance[day]=file
    row=pd.DataFrame(table.items(),columns=["observation_date","raw_value"])
    original=sources._finalize_source_rows(row,sensor_id=cert.name,series_id=cert.actual_series_id,
        source_id=cert.actual_source_id,source_url=f"https://www.cbc.gov.tw/tw/lp-{645 if prefix=='fx' else 641}-1.html",
        decision_dates=dates)
    return original,provenance


def p3_global(dates, cert):
    a = TWG/"false_final_na_20260911"
    va=sources.parse_cboe_vix((R2/"cboe_vix_history.csv").read_bytes(),dates)
    ma=sources.parse_cboe_vix3m((a/"cboe_vix3m.csv").read_bytes(),dates)
    vb=sources.parse_cboe_vix((RAW/"vix-2026.csv").read_bytes(),dates)
    mb=sources.parse_cboe_vix3m((RAW/"vix3m-2026.csv").read_bytes(),dates)
    v=unique_frames([va[va.observation_date<"2026"],vb[vb.observation_date.between("2026-01-01",CUT)]])
    m=unique_frames([ma[ma.observation_date<"2026"],mb[mb.observation_date.between("2026-01-01",CUT)]])
    vc=set(v.loc[v.observation_date.ge("2026"),"observation_date"])
    mc=set(m.loc[m.observation_date.ge("2026"),"observation_date"])
    save_json(LOCAL/"cboe-calendar.json",dict(vix=len(vc),vix3m=len(mc),vix_only=sorted(vc-mc),
                                              vix3m_only=sorted(mc-vc)))
    print("CBOE common",len(vc&mc),"difference",len(vc^mc),flush=True)
    pair=v.merge(m[["observation_date","raw_value"]],on="observation_date",suffixes=("","_term"),validate="one_to_one")
    term=pair.assign(raw_value=pair["raw_value"]/pair["raw_value_term"],
        sensor_id="P3.3",series_id=cert.loc["P3.3","actual_series_id"],
        source_id=cert.loc["P3.3","actual_source_id"],
        source_path_or_url="https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv")
    frames=[v,term]
    for symbol,slot in (("SOX","P3.4"),("COMP","P3.5")):
        a=sources.parse_nasdaq_history((R2/f"nasdaq_{symbol.lower()}_2017_2025.json").read_bytes(),symbol,slot,dates)
        b=sources.parse_nasdaq_history((RAW/f"{symbol.lower()}-2026.json").read_bytes(),symbol,slot,dates)
        frames.append(unique_frames([a[a.observation_date<"2026"],b[b.observation_date.between("2026-01-01",CUT)]]))
    return pd.concat(frames,ignore_index=True)


def historical_cbc(prefix, dates):
    if prefix=="fx":
        files=sorted(R2.glob("cbc_usdtwd_*.html"))
        function=sources.parse_cbc_usdtwd
    else:
        files=sorted((TWG/"all_pools_20260910/cbc_call_loan").glob("*.html"))
        function=sources.parse_cbc_call_loan
    pieces=[function(path.read_bytes(),dates) for path in files]
    return pd.concat(pieces,ignore_index=True).drop_duplicates("observation_date")


def financing(dates):
    root = TWG / "acquisition_breaker_20260911/twse_margin_json"
    archive = load_twse_margin_cache(root, dates)
    assert len(archive)==1784 and archive.observation_date.max()=="2024-07-10"
    provenance, new_rows = {}, []
    missing = []
    for day in (d for d in dates if "2024-07-11" <= d <= CUT):
        files=[RAW / f"margin-{day}{suffix}.json" for suffix in ("","-alternate","-warm","-warm-alt")]
        f=next((f for f in files if f.is_file()),None)
        if f is None:
            missing.append(day)
            continue
        payload=f.read_bytes()
        assert json.loads(payload)["date"]==day.replace("-","")
        new_rows.append(sources.parse_twse_margin(payload,day,dates))
        provenance[day]=f
    save_json(LOCAL/"margin-coverage.json",dict(archive=1784,extended=len(new_rows),
              missing=missing,missing_in_event=[d for d in missing if START<=d<=CUT]))
    if missing:
        print("MI_MARGN unresolved warmup dates",len(missing),flush=True)
        return None,None,provenance
    joined=unique_frames([archive,*new_rows])
    p7=prepare_candidate_rows([],p7_margin_level_risks(joined.to_dict("records")))[0]
    return joined,pd.DataFrame(p7),provenance


def overlap_check(computed, frozen):
    info={}
    for sensor,a in computed.groupby("sensor_id"):
        hard=frozen.loc[frozen.sensor_id.eq(sensor)&frozen.value.notna(),["observation_date","value"]]
        start,end=("2024-04-01","2024-07-10") if sensor in {"P2.5","P7.5"} else ("2025-10-01","2025-12-30")
        pairs=a.loc[a.observation_date.between(start,end)].merge(
            hard,on="observation_date",suffixes=("_run","_fixed"),validate="one_to_one")
        gaps=(pairs["value_run"]-pairs["value_fixed"]).abs()
        assert len(gaps)>=40, (sensor, len(gaps))
        info[sensor]={"overlap":len(gaps),"max_abs":float(gaps.max()),
                      "value_mismatches_over_0.1_pp":int(gaps.gt(.1).sum())}
    return info


def prepare():
    hist, frozen, certification, _, _, _=load_fixed()
    cert=certification.set_index("sensor_id")
    ohlc,volume=monthly("ohlc"),monthly("volume")
    assert list(ohlc)==list(volume)
    observed=list(ohlc)
    assert len(observed)==213 and observed[0]=="2026-01-02" and observed[-1]==CUT
    post=["2026-11-23","2026-11-24","2026-11-25"]
    dates=hist+observed+post
    # Under both providers' archived contracts, observing close on t can first
    # influence the next Taiwan decision day. Event execution is one open later.
    p1=p1_input(ohlc,dates,hist)
    fx,fx_source=from_cbc("fx",dates,cert.loc["P3.6"])
    call,call_source=from_cbc("call",dates,cert.loc["P2.6"])
    cbc_calendar={}
    for label, source_frame in (("fx",fx),("call",call)):
        missing=sorted(set(observed)-set(source_frame.observation_date))
        extra=sorted(set(source_frame.observation_date)-set(observed))
        cbc_calendar[label]=dict(missing_publisher_rows=missing,observations_on_twse_closed_dates=extra)
    save_json(LOCAL/"cbc-calendar.json",cbc_calendar)
    print("CBC calendar",cbc_calendar,flush=True)
    margin, p7, margin_source=financing(dates)
    extensions=pd.concat([margin,
        p3_market(ohlc,volume,dates),p3_global(dates,cert),
        historical_cbc("fx",dates),fx,historical_cbc("call",dates),call,
    ],ignore_index=True)
    stages=pd.concat([p1,p7,sources.build_round2_sensor_risks(extensions)],ignore_index=True)
    overlap=overlap_check(stages,frozen)
    expected={*P1,"P2.6",*(f"P3.{i}" for i in range(1,7))}
    if margin is not None:
        expected.update(("P2.5","P7.5"))
    assert set(overlap)==expected
    # No external 2026 observation whose release is after the terminal decision
    # enters the frozen interface. Per-day declared availability expires when
    # the following distinct observation should be used.
    active=stages.loc[stages.observation_date.ge("2026-01-01")].copy()
    active=active.loc[pd.to_datetime(active.available_at,utc=True).le(pd.Timestamp(f"{CUT}T09:00:00+08:00"))]
    date_index={day:i for i,day in enumerate(dates)}
    rows=[]
    for row in active.to_dict("records"):
        sensor,day=row["sensor_id"],row["observation_date"]
        eventday=row["available_at"][:10]
        expiry=f"{dates[date_index[eventday]+1]}T08:59:59+08:00"
        if sensor in P1 or sensor=="P3.1":
            source=(ohlc if sensor in P1 else volume)[day][1]
            released=bound(day,"23:59:59","Asia/Taipei")
            clock="TWSE_INTRADAY_INDEX_SAME_DAY_UPPER_BOUND"
        elif sensor=="P3.6":
            source=fx_source[day]
            released=bound(day,"17:00:00","Asia/Taipei")
            clock="CBC_DAILY_FX_PUBLISH_BY_17_TAIPEI"
        elif sensor in ("P2.5","P7.5"):
            source=margin_source[day]
            released=bound(day,"23:59:59","Asia/Taipei")
            clock="TWSE_ORIGINAL_MARGIN_SAME_EVENING_PRELIMINARY_COLUMN"
        elif sensor=="P2.6":
            source=call_source[day]
            released=bound(day,"23:59:59","Asia/Taipei")
            clock="CBC_DATED_OBSERVATION_RELEASE_BOUND_UNVERIFIED"
        else:
            stem={"P3.2":"vix-2026.csv","P3.3":"vix3m-2026.csv",
                  "P3.4":"sox-2026.json","P3.5":"comp-2026.json"}[sensor]
            source=RAW/stem
            cutoff="16:16:00" if sensor in ("P3.2","P3.3") else "17:16:00"
            released=bound(day,cutoff,"America/New_York")
            clock="CBOE_INTRADAY_AND_CLOSE_BOUND" if sensor in ("P3.2","P3.3") else "NASDAQ_OFFICIAL_CLOSE_BOUND"
        assert pd.Timestamp(released)<=pd.Timestamp(row["available_at"])
        primary=clock!="CBC_DATED_OBSERVATION_RELEASE_BOUND_UNVERIFIED"
        assert row["formula_id"]==cert.loc[sensor,"formula_id"]
        if primary and overlap[sensor]["value_mismatches_over_0.1_pp"]:
            primary=False
            clock+="_PRIOR_PARITY_GAP"
        rows.append(dict(**{k:v for k,v in row.items() if k in SUPPLEMENT_COLUMNS and k!="valid_to"},
            raw_artifact_sha256=sha(source),lineage_kind="FROZEN_REPLACEMENT" if sensor=="P7.5" else "ORIGINAL",released_at=released,
            valid_to=expiry,clock_evidence=clock,clock_input_file=source.name,admitted=primary))
    # Keep the last same-slot observation due on a common Taiwan session,
    # e.g. a US session while Taiwan was closed. The sensor rank sees all observations.
    ledger=pd.DataFrame(rows).sort_values(["sensor_id","available_at","observation_date"])
    ledger=ledger.drop_duplicates(["sensor_id","available_at"],keep="last")
    ledger.to_csv(LOCAL/"availability-audit.csv",index=False)
    admitted=ledger.loc[ledger.admitted,sorted(SUPPLEMENT_COLUMNS)]
    admitted.to_csv(LOCAL/"admitted-supplement.csv",index=False,lineterminator="\n")
    pd.DataFrame({"date":observed+post}).to_csv(LOCAL/"calendar.csv",index=False,lineterminator="\n")
    save_json(LOCAL/"overlap.json",overlap)
    print("admitted",admitted.groupby("sensor_id").size().to_dict(),flush=True)
    print("prior parity",overlap,flush=True)


if __name__=="__main__":
    prepare()
