"""Build the forward-only TPEx index cohort and recompute Monster50 features."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from html import unescape
from io import BytesIO
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import pandas as pd

from CODE.job5.isolated_source_gate import KEY, M_SELECT, check, digest, exact_pin, monster_archive
from CODE.job5.proxy_pair_sources import PRIOR as ISOLATED, TASK as PREVIOUS
from CODE.job5.run_2018_common_ledger_pilot import market_actions
from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.research_proxy_replay import filter_ordinary_equity_rows
from CODE.monster50.run_job76r_d20_refinement import _candidates
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT/"RESULTS/JOB5-J50-CAUSAL-INDUSTRY-PAIRED-CONTROLS-20261109"
REG = TASK/"EVIDENCE/preregistration.json"
REG_SHA = "f62e277539566a6b959c64df95fb825080b330ded0639c434b9a6349bd984519"
BRANCH = "J50-OTC-ARCHIVAL-INDEX-CAUSAL-20261109"
XML = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
PACKAGE = ROOT/"DATA/derived/monster50_job1/industry_reconstruction_20260909"


def previous_calendar():
    import gzip
    old = json.loads(gzip.decompress((PREVIOUS/"EVIDENCE/full-window-source-coverage.json.gz").read_bytes()))
    isolated = json.loads((ISOLATED/"source-clock.json").read_bytes())
    return pd.DatetimeIndex([r[0] for r in isolated["coverage"]["rows"]]), old


def load_snapshot(raw, month):
    """Read actual worksheet cells; reuse the official vintage's modification clock."""
    with ZipFile(BytesIO(raw)) as x:
        shared = ["".join(t.text or "" for t in row.iter(XML+"t"))
                  for row in ET.fromstring(x.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(x.read("xl/worksheets/sheet1.xml"))
        props = ET.fromstring(x.read("docProps/core.xml"))
    last_modified, = [p.text for p in props if p.tag.endswith("}modified")]
    modified = pd.Timestamp(last_modified).tz_convert("Asia/Taipei").tz_localize(None)
    out = {}
    shown_month = None
    for row in sheet.iter(XML+"row"):
        fields = {}
        for cell in row:
            v = cell.find(XML+"v")
            if v is not None:
                col = re.match(r"[A-Z]+",cell.attrib["r"]).group()
                fields[col] = shared[int(v.text)] if cell.get("t")=="s" else v.text
        if row.attrib.get("r")=="2":
            nums = [int(v) for v in fields.values() if re.fullmatch(r"\d{5}",v)]
            if nums:
                shown_month = (pd.Timestamp("1899-12-30")+pd.Timedelta(days=nums[0])).to_period("M")
        code, sector = fields.get("B","").strip(), fields.get("A","").strip()
        if not re.fullmatch(r"(?!00)\d{4}",code):
            continue
        check(code not in out and bool(sector), f"invalid duplicate or blank sector: {month}/{code}")
        out[code] = sector
    check(shown_month is None or shown_month == month, f"worksheet month mismatch: {month}")
    check(bool(out), f"empty snapshot: {month}")
    return modified, shown_month, out


def read_notice_text(payload):
    try:
        decoded = payload.decode("utf-8-sig")
    except UnicodeError:
        decoded = payload.decode("cp950", errors="replace")
    cleaned = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>"," ",decoded,flags=re.I|re.S)
    return re.sub(r"\s+","",unescape(re.sub(r"<[^>]*>"," ",cleaned)))


def roc_date(text):
    yr,mo,day = (int(x) for x in re.findall(r"\d+",text))
    return pd.Timestamp(year=yr+1911 if yr<1900 else yr,month=mo,day=day)


def notice_rows(runtime):
    refs = json.loads((runtime/"notices.json").read_bytes())
    transitions, listings, audit = [], [], []
    for name, pin in sorted(refs.items()):
        if "sha256" not in pin or not pin["index"].startswith("otc-"):
            continue
        raw = (runtime/("notice-"+name)).read_bytes()
        check(sha256(raw).hexdigest()==pin["sha256"],f"notice changed {name}")
        text = read_notice_text(raw)
        announced = roc_date(pin["announcement_date"])
        stamp = re.search(r"發文日期[：:]中華民國(\d{3}年\d{1,2}月\d{1,2}日)",text)
        verified = bool(stamp and roc_date(stamp[1])==announced and pin["notice_id"] in text)
        if pin["index"].startswith("otc-listing"):
            starts = re.search(r"(?:上櫃)?股票開始買賣日期[：:](\d{3}年\d{1,2}月\d{1,2}日)",text)
            kind = re.search(r"上櫃股票類別[：:]([^。；]+)",text)
            code = re.search(r"上櫃股票代號及簡稱[：:][(（]一[)）]代號[：:](\d{4})",text)
            if verified and starts and kind and code:
                listings.append(dict(code=code[1],sector=kind[1],announced=announced,
                                     effective=roc_date(starts[1]),source=name,sha256=pin["sha256"]))
            continue
        if "證櫃監" not in pin["notice_id"] or not verified:
            continue
        match = re.search(r"自(\d{3}年\d{1,2}月\d{1,2}日)起實施",text)
        effective = roc_date(match[1]) if match else None
        explicit = re.findall(r"(?:股票|證券)代號[：:]?(\d{4})[)）]由「([^」]+)」(?:調整|改)為「([^」]+)」",text)
        if effective is not None:
            # These taxonomy notices have a separately identifiable global boundary.
            if name in ("10702002121.htm","11200554281.html","11202011201.html") and not explicit:
                audit.append(dict(source=name,sha256=pin["sha256"],announced=announced.date().isoformat(),
                                  effective=effective.date().isoformat(),status="GLOBAL_TRANSITION_UNPARSED"))
            for code,old,new in explicit:
                transitions.append(dict(code=code,old=old,sector=new,announced=announced,
                                        effective=effective,source=name,sha256=pin["sha256"]))
    appendix = runtime/"107020021211-2.xls"
    appendix_sha = "ac607c8c3465f4bd473ae2cc4cd88e74b2f0bc9f54b30af3e2a181dab7bb2df7"
    if appendix.is_file():
        check(digest(appendix)==appendix_sha,"March 2018 attachment changed")
        audit = [row for row in audit if row["source"]!="10702002121.htm"]
        for c, old in {"4965":"資訊服務業","5278":"文化創意業","5287":"資訊服務業","8044":"資訊服務業",
                       "8472":"資訊服務業","8477":"資訊服務業"}.items():
            transitions.append(dict(code=c,old=old,sector="電子商務業",announced=pd.Timestamp("2018-03-02"),
                                    effective=pd.Timestamp("2018-03-12"),source=appendix.name,sha256=appendix_sha,
                                    http_last_modified="2018-03-02T10:28:23Z"))
    return transitions,listings,audit


def sector_map():
    lookup = pd.read_csv(PACKAGE/"industry_code_name_map_2025.csv",dtype=str)
    direct = dict(lookup.loc[lookup.market.eq("TPEX"),["industry_name_2025","industry_code"]].itertuples(index=False,name=None))
    aliases = {"其他業":"其他","其他電子":"其他電子業","觀光事業":"觀光餐旅",
               "生技醫療":"生技醫療業","電子商務":"電子商務業","農業科技":"農業科技業",
               "文化創意":"文化創意業","金融保險":"金融業"}
    def code(name):
        if name in direct:
            return direct[name]
        alias = aliases.get(name)
        if alias in direct:
            return direct[alias]
        # Stable extra groups use a textual key. This does not supply a membership label.
        return "TPEx::"+(alias or name)
    return code


def snapshots(runtime, calendar):
    refs = json.loads((runtime/"monthly-snapshots.json").read_bytes())
    next_month = pd.PeriodIndex(calendar,freq="M")
    expected = {p:calendar[next_month==p][6] for p in next_month.unique()}
    monthly, stamps = {}, {}
    for name,pin in sorted(refs.items()):
        _,_,y,m = name.removesuffix(".xlsx").split("-")
        month = pd.Period(year=int(y),month=int(m),freq="M")
        if "sha256" not in pin:
            stamps[str(month)] = dict(file=name,status="MISSING_FILE",**pin)
            continue
        raw = (runtime/name).read_bytes()
        check(sha256(raw).hexdigest()==pin["sha256"], f"snapshot changed {name}")
        try:
            modified, shown, members = load_snapshot(raw,month)
        except (KeyError, ValueError, IndexError, ET.ParseError) as exc:
            stamps[str(month)] = dict(file=name,status="UNUSABLE_CONTENT",detail=str(exc),**pin)
            continue
        first, expiry = expected.get(month+1),expected.get(month+2,pd.Timestamp("2026-01-01"))
        status = "AVAILABLE"
        if first is None:
            status = "AFTER_WINDOW"
        elif not (month.start_time <= modified < expiry):
            status = "LATE_OR_UNPROVED_VINTAGE"
        available = max(first,modified.normalize()) if first is not None else None
        stamps[str(month)] = dict(file=name,status=status,modified_local=modified.isoformat(),
                                 shown_month=str(shown) if shown else None,
                                 policy_release=first.date().isoformat() if first is not None else None,
                                 available_at_close=available.date().isoformat() if available is not None else None,
                                 expiry=expiry.date().isoformat(),member_codes=len(members),**pin)
        if status=="AVAILABLE":
            monthly[month] = (available,expiry,members,modified)
    return monthly,stamps


def forward_membership(calendar, monthly, stamps, transitions, unresolved, stops=()):
    to_code = sector_map()
    events = sorted(transitions,key=lambda r:(max(r["announced"],r["effective"]),r["code"]))
    event_keys = Counter((r["code"],r["effective"]) for r in events)
    check(max(event_keys.values(),default=0)<=1,"duplicate dated sector events")
    rows, states = [], {}
    for day in calendar:
        this_month = day.to_period("M")
        candidates = [p for p in (this_month-2,this_month-1)
                      if p in monthly and monthly[p][0]<=day<monthly[p][1]]
        if not candidates:
            states[day] = "MISSING_OR_NOT_YET_AVAILABLE"
            continue
        month = max(candidates)
        available, expiry, labels, modified = monthly[month]
        meta = stamps[str(month)]
        overlapping = [r for r in unresolved if pd.Timestamp(r["effective"])<=day
                       and pd.Timestamp(r["effective"])>month.end_time.normalize()
                       and pd.Timestamp(r["announced"])<=day]
        if overlapping:
            states[day] = "UNRESOLVED_PUBLIC_SECTOR_TRANSITION"
            continue
        source_hash, source_file = meta["sha256"],meta["file"]
        current = {c:(sector,source_file,source_hash,"SNAPSHOT",None,None) for c,sector in labels.items()}
        for event in events:
            if (event["code"] not in current or event["effective"]<=month.end_time.normalize()
                    or max(event["announced"],event["effective"])>day):
                continue
            c = event["code"]
            old = current[c]
            if old[0] is None or to_code(old[0]) not in {to_code(event["old"]),to_code(event["sector"])}:
                current[c] = (None,event["source"],event["sha256"],"CONFLICT",event["announced"],event["effective"])
            else:
                current[c] = (event["sector"],event["source"],event["sha256"],"NOTICE_FORWARD",
                              event["announced"],event["effective"])
        for event in stops:
            if (event["code"] in current and event["effective"]>month.end_time.normalize()
                    and max(event["announced"],event["effective"])<=day):
                current[event["code"]] = (None,event["source"],event["sha256"],"TERMINATED",event["announced"],event["effective"])
        states[day] = "PUBLISHED_INDEX_COHORT"
        rows.extend((day,c,to_code(label) if label else None,label,str(month),available,source,sha,grade,a,e)
                    for c,(label,source,sha,grade,a,e) in current.items())
    return pd.DataFrame(rows,columns=["date","code","industry_code","industry_name","snapshot_month","snapshot_available",
                                      "source","sha256","grade","announcement_date","effective_date"]),states


def raw_panel(raw_root):
    pins = json.loads((ISOLATED/"proxy-rebuild.json").read_bytes())["archive_sha256"]
    inputs = [raw_root/n for n in ("01_Raw_Market_2017_2021.zip","02_Raw_Market_2022_2025.zip")]
    check(all(digest(p)==pins[p.name] for p in inputs),"market archive hash drift")
    frames = [filter_ordinary_equity_rows(load_nested_yearly_market_csv(inputs[int(y>=2022)],y))
              for y in range(2017,2026)]
    raw = pd.concat(frames,ignore_index=True)[["date","code","close","volume"]]
    raw["date"] = pd.to_datetime(raw.date)
    check(not raw.duplicated(KEY).any(),"market date/code duplicate")
    return raw


def rebuild(raw, membership, rights):
    # Price observation history can precede the first admitted classification.
    # No earlier sector is filled back or used to build peer statistics.
    codes = set(membership.code)
    price = raw.loc[raw.code.isin(codes)].sort_values(["code","date"]).reset_index(drop=True)
    price = apply_post_event_quarantine(price,rights,sessions=60)
    by = price.groupby("code",sort=False)
    price["ret20"] = by.close.pct_change(20,fill_method=None)
    price["ret60"] = by.close.pct_change(60,fill_method=None)
    dr = by.close.pct_change(fill_method=None)
    price["vol20"] = dr.groupby(price.code,sort=False).transform(lambda x:x.rolling(20,min_periods=20).std())
    v5 = by.volume.transform(lambda x:x.rolling(5,min_periods=5).mean())
    v20 = by.volume.transform(lambda x:x.rolling(20,min_periods=20).mean())
    price["vol5_20"] = v5/v20
    valid = np.isfinite(price[["ret20","ret60","vol20","vol5_20"]]).all(axis=1) & ~price.ca_quarantine60
    features = price.loc[valid,KEY+["ret20","ret60","vol20","vol5_20"]].merge(
        membership.loc[membership.industry_code.notna(),KEY+["industry_code"]],on=KEY,validate="one_to_one")
    features["market_ret20"] = features.groupby("date").ret20.transform("mean")
    features["peer_ret20"] = features.groupby(["date","industry_code"]).ret20.transform("mean")
    features["industry_rs20"] = features.peer_ret20-features.market_ret20
    features["stock_vs_ind20"] = features.ret20-features.peer_ret20
    selected, _ = _candidates(features)
    return features,selected.loc[selected.selector_id.isin(M_SELECT)].copy()


def verify_point_controls(runtime):
    pins=json.loads((runtime/"point-controls.json").read_bytes())
    codes={}
    for file, pin in pins.items():
        raw=(runtime/file).read_bytes()
        check(sha256(raw).hexdigest()==pin["sha256"],f"point control hash: {file}")
        item=json.loads(raw)
        _, day, category=file.removesuffix(".json").split("-")
        rows=item["tables"][0]["data"]
        check(str(item["date"])==day and len(rows)==pin["rows"],f"point control clock: {file}")
        ordinary=[r[0].strip() for r in rows if re.fullmatch(r"(?!00)\d{4}",r[0].strip())]
        check(len(ordinary)==len(set(ordinary)),f"duplicate point control code: {file}")
        codes[day,category]=set(ordinary)
    grouped=[v for (d,c),v in codes.items() if d=="20170410" and c!="EW"]
    whole=codes["20170410","EW"]
    check(set.union(*grouped)==whole and sum(map(len,grouped))==len(whole)==733,
          "historical sector partitions differ from same-day EW")
    targets={"4965","5278","5287","8044","8472","8477"}
    check("5278" in codes["20180309","32"] and codes["20180312","34"]==targets,
          "historical sector transition point controls")
    return {"date":"2017-04-10","matched_category_codes":len(whole),
            "sectors_queried":len(grouped),"2018-03-12_ecommerce":sorted(targets),
            "manifest_sha256":digest(runtime/"point-controls.json")}


def save_receipt(runtime, raw_root):
    check(exact_pin(REG,REG_SHA),"preregistration changed")
    calendar,previous = previous_calendar()
    point_controls=verify_point_controls(runtime)
    monthly,stamps = snapshots(runtime,calendar)
    events,listings,unresolved = notice_rows(runtime)
    compact = pd.read_csv(PACKAGE/"listing_initial_industry_2017_2025_compact.csv",dtype=str)
    listing_source = {(r["code"],r["effective"].date().isoformat()):r for r in listings}
    code_for = sector_map()
    listing_disposition = []
    for row in compact.itertuples(index=False):
        matched = listing_source.get((row.code,row.listing_date)) if row.market=="TPEX" else None
        verdict = ("PRIMARY_POSITIVE_MATCH" if code_for(matched["sector"])==code_for(row.initial_industry_name)
                   else "PRIMARY_CATEGORY_CONFLICT") if matched else "NO_UNDERLYING_DATED_CLASSIFICATION_VERIFIED"
        listing_disposition.append({"market":row.market,"code":row.code,"listing_date":row.listing_date,
                                    "compact_grade":row.source_status,"verdict":verdict,
                                    "source":matched["source"] if matched else None,
                                    "sha256":matched["sha256"] if matched else None})

    membership, states = forward_membership(calendar,monthly,stamps,events,unresolved)
    rights,_ = market_actions(ROOT)
    raw = raw_panel(raw_root)
    features, selected = rebuild(raw,membership,rights)
    # Re-evaluate a fixed independent prefix without any later snapshot, event or raw row.
    boundary = pd.Timestamp("2018-04-17")
    prior, early_states = forward_membership(calendar[calendar<=boundary],
                {p:v for p,v in monthly.items() if v[0]<=boundary},stamps,
                [e for e in events if e["announced"]<=boundary],
                [e for e in unresolved if pd.Timestamp(e["announced"])<=boundary])
    prefix, winners = rebuild(raw.loc[raw.date.le(boundary)],prior,rights.loc[rights.event_date.le("2018-04-17")])
    pd.testing.assert_frame_equal(membership.loc[membership.date.le(boundary)].reset_index(drop=True),prior)
    pd.testing.assert_frame_equal(features.loc[features.date.le(boundary)].reset_index(drop=True),prefix)
    pd.testing.assert_frame_equal(selected.loc[selected.date.le(boundary)].reset_index(drop=True),winners.reset_index(drop=True))
    check(all(states[k]==v for k,v in early_states.items()),"prefix source states changed")
    raw_n = raw.groupby("date").size()
    joined = raw[KEY].merge(membership.loc[membership.industry_code.notna(),KEY+["industry_code"]],
                            on=KEY,validate="one_to_one")
    raw_member = joined.groupby("date").size()
    counts = features.groupby("date").agg(feature_rows=("code","size"),peers=("industry_code","nunique"))
    feature_days = sorted(counts.index)
    eligible_at = feature_days[252] if len(feature_days)>252 else None
    mcount = selected.groupby(["date","selector_id"]).size()
    orig_radar,orig_core,_ = monster_archive()
    orig = {(d,s):frozenset(t.code) for s,frame in zip(M_SELECT,(orig_radar,orig_core),strict=True)
            for d,t in frame.groupby("date")}
    mine = {(d,s):frozenset(t.code) for (d,s),t in selected.groupby(["date","selector_id"])}
    mstatus={}
    daily=[]
    for day in calendar:
        n,groups = counts.loc[day].astype(int) if day in counts.index else (0,0)
        warm = eligible_at is not None and day<eligible_at
        grade = states[day]
        if grade=="PUBLISHED_INDEX_COHORT":
            grade = "MATH_WARMUP" if warm else "EVALUATED_COHORT" if n and groups>=2 else "INSUFFICIENT_PEERS"
        mstatus[day.date().isoformat()]=grade
        bounds = [[len(mine.get((day,s),())),len(orig.get((day,s),())),
                   len(mine.get((day,s),frozenset()) & orig.get((day,s),frozenset()))] for s in M_SELECT]
        if grade not in {"EVALUATED_COHORT","MATH_WARMUP"}:
            bounds=[[None,b[1],None] for b in bounds]
        daily.append([day.date().isoformat(),grade,int(raw_n.get(day,0)),int(raw_member.get(day,0)),int(n),int(groups),*bounds])
    fresh = selected.merge(features[KEY+["ret20"]],on=KEY,validate="many_to_one")
    fresh.to_csv(runtime/"causal-m50-selectors.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    membership.to_csv(runtime/"causal-membership.csv.gz",index=False,compression={"method":"gzip","mtime":0})
    audit = {"branch":BRANCH,"preregistration_sha256":REG_SHA,"snapshot_receipts":stamps,"point_controls":point_controls,
             "candidate_sha256":digest(runtime/"causal-m50-selectors.csv.gz"),
             "row_lineage_sha256":digest(runtime/"causal-membership.csv.gz"),
             "verified_forward_notices":events,"verified_listing_records":listings,"legacy_listing_disposition":listing_disposition,
             "unresolved_notice_boundaries":unresolved,"prefix_invariance_through":"2018-04-17",
             "first_feature_session":feature_days[0],"first_possible_rank_decision":eligible_at,
             "feature_rows":len(features),"feature_sessions":len(counts),"old_proxy_grade":"PROHIBITED_FOR_CAUSAL_DECISIONS",
             "columns":["date","M50_grade","raw_ordinary_rows","covered_ordinary_rows","feature_rows","peer_groups",
                        "Radar bounded/old/intersection","Core bounded/old/intersection"],"daily":daily,
             "membership_state_rows":dict(Counter(membership.grade)),
             "membership_conflict_dates":[pd.Timestamp(x).date().isoformat() for x in sorted(membership.loc[membership.grade.eq("CONFLICT"),"date"].unique())],
             "uses_2026_outcomes":False,"predecessor_scope":{"original_preopen":previous["original_first_preopen"],
                    "first_enabled_close":previous["first_evaluated_close"]}}
    (runtime/"causal-source.json").write_text(json.dumps(audit,ensure_ascii=False,sort_keys=True,separators=(",",":"),
                default=lambda o:o.date().isoformat() if isinstance(o,pd.Timestamp) else str(o))+"\n",encoding="utf8",newline="\n")
    print(len(membership),len(features),len(selected),str(eligible_at),Counter(mstatus.values()))
    print([x for x in daily if x[0] in {"2018-04-16","2018-04-17","2018-04-18","2018-04-19"}])


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--runtime",type=Path,required=True)
    p.add_argument("--raw-root",type=Path,required=True)
    a = p.parse_args()
    check(a.runtime.resolve().is_relative_to(ROOT/"DATA/local"),"runtime must be in DATA/local")
    save_receipt(a.runtime,a.raw_root)


if __name__=="__main__":
    main()
