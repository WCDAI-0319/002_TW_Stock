"""Repair independently evidenced classification and quote gaps in the bounded proxy."""
from argparse import ArgumentParser
import csv
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.job5.bounded_market import ROOT, TASK
from CODE.job5.causal_industry_extension import R_TIERS, ranking
from CODE.job5.causal_industry_sources import (
    forward_membership, notice_rows, previous_calendar, raw_panel, rebuild, snapshots,
)
from CODE.job5.isolated_source_gate import KEY, check, digest, exact_pin
from CODE.job5.proxy_pair_sources import PRIOR, anchor_table, selection
from CODE.job5.replay_v5_preopen_35bps import read, write
from CODE.job5.run_2018_common_ledger_pilot import market_actions
from CODE.monster50.research_proxy_replay import filter_ordinary_equity_rows
from CODE.rapid20.pit_sources import FEATURE_COLUMNS, frozen_threshold_table
from CODE.rapid20.proxy_features import build_proxy_feature_rows
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


TAXONOMY = TASK/"EVIDENCE/tpex-2023-taxonomy.csv"
TAXONOMY_SHA = "8454d5cc00ec698d59474388af6de18c8d16e8b20a99edaa05a45f6f04d839d7"
PDF_SHA = "e6d06f630691157071b9d33ad92194a1f2e3fb1ad0d017cfb819650cf9631ec2"
GAP_START, GAP_END = "2023-07-03", "2023-08-09"
MISSING = {2023: "2023-05-25", 2025: "2025-02-06"}
SUSPENSION = ("2025-06-11", "2025-06-12", "2025-06-13", "2025-06-16", "2025-06-17")
BASELINE = "causal-source.json"


def verified_source(runtime, manifest, name):
    path = runtime/name
    pin = manifest[name]
    check(path.stat().st_size == pin["length"] and digest(path) == pin["sha256"], "supplement input changed: "+name)
    return path


def taxonomy(runtime, old, manifest, calendar):
    check(exact_pin(TAXONOMY, TAXONOMY_SHA), "official 56-row transcription changed")
    path = verified_source(runtime, manifest, "taxonomy-listed.pdf")
    check(digest(path) == PDF_SHA, "different taxonomy attachment")
    names = {"其他": "其他業", "半導體": "半導體業"}
    with TAXONOMY.open(encoding="utf-8") as f:
        rows = [dict(code=c, old=before, sector=names.get(after, after),
                     announced=pd.Timestamp("2023-05-23"), effective=pd.Timestamp(GAP_START),
                     source=path.name, sha256=PDF_SHA)
                for c, before, after in csv.reader(f)]
    check(len(rows) == len({r["code"] for r in rows}) == 56, "taxonomy attachment rows")
    transitions, _, unresolved = notice_rows(old)
    known = {"11200554281.html", "11202011201.html"}
    check({r["source"] for r in unresolved} == known, "unsupported other global notice")
    monthly, stamps = snapshots(old, calendar)
    before_days = calendar[calendar < GAP_START]
    earlier, _ = forward_membership(before_days, monthly, stamps, transitions, unresolved)
    full, status = forward_membership(calendar, monthly, stamps, transitions+rows, ())
    pd.testing.assert_frame_equal(earlier, full.loc[full.date.lt(GAP_START)].reset_index(drop=True))
    gap = full.loc[full.date.between(GAP_START,GAP_END)]
    check(gap.date.nunique() == 27 and len(gap) == 21843 and gap.grade.eq("NOTICE_FORWARD").sum() == 1485
          and not gap.grade.eq("CONFLICT").any() and not gap.code.eq("3073").any(),
          "taxonomy/clock/coverage mismatch")
    return full, status, dict(notice_rows=len(rows), changed_members=55, decision_days=27,
                              notice_stock_days=1485, rows=len(gap), annex_sha256=PDF_SHA,
                              membership_prefix_through=before_days[-1].date().isoformat())


def official_quotes(runtime, manifest, day):
    output = []
    for venue in ("twse", "tpex"):
        path = verified_source(runtime, manifest, f"rapid20-{venue}-{day}.json")
        data = read(path)
        check(str(data["date"]) == day.replace("-", ""), "official day identity")
        if venue == "twse":
            quoted, = [t["data"] for t in data["tables"] if len(t.get("fields", ())) == 16]
            fields = 8, 2
        else:
            quoted = data["tables"][0]["data"]
            fields = 2, 7
        for row in quoted:
            try:
                p, v = (float(row[i].strip().replace(",", "")) for i in fields)
            except ValueError:
                continue
            if p > 0 and v >= 0:
                output.append((day, row[0].strip(), p, int(v), venue))
    df = pd.DataFrame(output, columns=[*KEY, "close", "volume", "venue"])
    check(not df.duplicated(KEY).any(), "ambiguous official combined quote")
    return df


def repair_quotes(raw, runtime, manifest, year):
    day = MISSING[year]
    official = official_quotes(runtime, manifest, day)
    existing = raw.loc[raw.date.eq(day), KEY+["close","volume"]]
    shared = existing.merge(official, on=KEY, suffixes=("_prior", "_official"), validate="one_to_one")
    check(len(shared) == len(existing) and shared.venue.eq("tpex").all()
          and shared.close_prior.eq(shared.close_official).all()
          and shared.volume_prior.eq(shared.volume_official).all(), "retained TPEx quote alignment")
    new = official.loc[~official.code.isin(existing.code)]
    corrected = pd.concat([raw, new.drop(columns="venue")], ignore_index=True)
    return corrected, new, {"retained_tpex_rows":len(existing), "supplemented_by_venue":dict(new.venue.value_counts())}


def rapid(raw_root, runtime, manifest, rights):
    path = raw_root/"02_Raw_Market_2022_2025.zip"
    pins = read(PRIOR/"proxy-rebuild.json")["archive_sha256"]
    check(digest(path) == pins[path.name], "pinned raw market archive changed")
    tables = {"retained": frozen_threshold_table(), "recovery_anchor": anchor_table(raw_root/"00_Recovery_Anchor_CORE.zip")}
    chosen, added, audit = {k: [] for k in tables}, [], {}
    for year, day in MISSING.items():
        raw = load_nested_yearly_market_csv(path, year)[KEY+["close","volume"]]
        corrected, new, witness = repair_quotes(raw, runtime, manifest, year)
        added.append(new)
        previous = load_nested_yearly_market_csv(path, year-1)[KEY+["close","volume"]]
        warmup = previous.sort_values(["code","date"]).groupby("code",sort=False).tail(130)
        data = build_proxy_feature_rows(pd.concat([warmup,corrected],ignore_index=True),
                                        rights.loc[rights.event_date.le(f"{year}-12-31")])
        data = data.loc[data.date.dt.year.eq(year)].copy()
        data["pit_valid"] = np.isfinite(data[list(FEATURE_COLUMNS)]).all(axis=1)
        data["lane"] = "RAPID_ONLY_V2"
        mask = data.date.eq(pd.Timestamp(day))
        witness["feature_rows"] = int(mask.sum())
        witness["quarantine_clean"] = int((mask & data.ca_quarantine_clean).sum())
        check(witness["feature_rows"] > 1500, "insufficient repaired quote panel")
        for branch, threshold in tables.items():
            picked, ranked = selection(data,threshold)
            witness[branch+"_parent"] = sorted(picked.loc[picked.date.eq(pd.Timestamp(day)),"code"])
            ranked["tier"] = ranked.tier.map(R_TIERS)
            chosen[branch].append(ranked[KEY+["ret20","tier","lane"]])
        audit[day] = witness
    return {k: pd.concat(v, ignore_index=True) for k,v in chosen.items()}, pd.concat(added,ignore_index=True), audit


def repaired_ranking(runtime, raw_root):
    tiers = {name: pd.read_csv(runtime/("rapid-repaired-"+name+".csv.gz"),dtype={"date":str,"code":str})
             for name in ("retained","recovery_anchor")}
    return ranking(runtime,raw_root,rapid_overrides=tiers,ready_repairs=MISSING.values())


def differences(old, repaired):
    reports = {}
    for name in old:
        before, after = old[name][1], repaired[name][1]
        merged = before.merge(after, on=KEY, how="outer", suffixes=("_old","_new"), indicator=True)
        both = merged["_merge"].eq("both")
        changed = (~both | merged.tier_old.ne(merged.tier_new) |
                   merged.rank_old.sub(merged.rank_new).abs().gt(1e-15))
        selected = merged.loc[changed]
        check(not selected.date.lt(min(MISSING.values())).any(), "future supplement changed prior ranks")
        reports[name] = {
            "dates": {d: dict(old_only=int(f["_merge"].eq("left_only").sum()),
                              new_only=int(f["_merge"].eq("right_only").sum()),
                              shared_changed=int(f["_merge"].eq("both").sum())) for d, f in selected.groupby("date")},
            "changed_rows": len(selected), "first_affected_decision": selected.date.min()}
    return reports


def run(runtime, old, raw_root):
    manifest = read(runtime/"source-gap-inputs.json")
    verified_source(runtime, manifest, "rapid20-suspension-2025.pdf")
    calendar, _ = previous_calendar()
    membership, status, tpex = taxonomy(runtime, old, manifest, calendar)
    rights, _ = market_actions(ROOT)
    rapid_tiers, new, verified = rapid(raw_root, runtime, manifest, rights)
    supplemental = filter_ordinary_equity_rows(new[KEY+["close","volume"]])
    supplemental["date"] = pd.to_datetime(supplemental.date)
    raw = pd.concat([raw_panel(raw_root),supplemental],ignore_index=True)
    check(not raw.duplicated(KEY).any(), "supplement duplicates source panel")
    features, selected = rebuild(raw,membership,rights)
    selected = selected.merge(features[KEY+["ret20"]],on=KEY,validate="many_to_one")
    path = runtime/"causal-m50-selectors.csv.gz"
    selected.to_csv(path,index=False,compression={"method":"gzip","mtime":0})
    member_path = runtime/"causal-membership.csv.gz"
    membership.to_csv(member_path,index=False,compression={"method":"gzip","mtime":0})
    source = read(old/BASELINE)
    old_rows = {r[0]:r for r in source["daily"]}
    counts = features.groupby("date").agg(n=("code","size"), peers=("industry_code","nunique"))
    gap = [day.date().isoformat() for day in calendar if GAP_START <= day.date().isoformat() <= GAP_END]
    for day in gap:
        n, peers = map(int, counts.loc[pd.Timestamp(day)])
        check(n and peers > 1 and status[pd.Timestamp(day)] == "PUBLISHED_INDEX_COHORT", "repaired feature coverage")
        old_rows[day][1] = "EVALUATED_COHORT"
        old_rows[day][4:6] = [n,peers]
    source.update(candidate_sha256=digest(path), row_lineage_sha256=digest(member_path),
                  feature_rows=len(features), feature_sessions=len(counts), bounded_source_repair=True)
    write(runtime/BASELINE,source)
    for name, r in rapid_tiers.items():
        r.to_csv(runtime/("rapid-repaired-"+name+".csv.gz"),index=False,compression={"method":"gzip","mtime":0})
    original, _ = ranking(old,raw_root)
    repaired, ready = repaired_ranking(runtime, raw_root)
    check(len(set(gap) & ready) == 27 and not set(SUSPENSION) & ready, "fixed mixed-lane gate")
    report = dict(taxonomy=tpex, repairable_rapid=verified, suspension_status={d:"UNEVALUATED_BENCHMARK_SUSPENDED"
                  for d in SUSPENSION}, remaining_blocked_execution_preopens=["2025-06-12","2025-06-13",
                  "2025-06-16","2025-06-17","2025-06-18"], changed_ranks=differences(original,repaired),
                  candidate_sha256=digest(path), membership_sha256=digest(member_path),
                  inherited_grade="SOURCE_PROXY", cutoff="2025-12-31", uses_2026_outcomes=False)
    write(runtime/"source-repair-summary.json",report)
    print({k:{key:v for key,v in r.items() if key != "dates"} for k,r in report["changed_ranks"].items()})
    print(tpex,verified)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--runtime",type=Path,required=True)
    parser.add_argument("--old-runtime",type=Path,required=True)
    parser.add_argument("--raw-root",type=Path,required=True)
    args = parser.parse_args()
    check(args.runtime.resolve().is_relative_to(ROOT/"DATA/local"), "runtime outside DATA/local")
    run(args.runtime,args.old_runtime,args.raw_root)


if __name__ == "__main__":
    main()
