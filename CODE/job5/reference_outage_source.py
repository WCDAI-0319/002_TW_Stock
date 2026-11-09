"""Verify the same-observation 0050 split conversion and rebuild only affected decisions."""
from hashlib import sha256
import json
from zipfile import ZipFile

import numpy as np
import pandas as pd

from CODE.job5.bounded_market import TASK as PRIOR, ROOT
from CODE.job5.bounded_source_repair import MISSING, SUSPENSION, repair_quotes
from CODE.job5.causal_industry_extension import KEY, R_TIERS, ranking
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.proxy_pair_sources import PRIOR as RAW_PINS, anchor_table, selection
from CODE.job5.replay_v5_preopen_35bps import read
from CODE.job5.run_2018_common_ledger_pilot import market_actions
from CODE.rapid20.pit_sources import FEATURE_COLUMNS, frozen_threshold_table
from CODE.rapid20.proxy_features import build_proxy_feature_rows
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv

TASK = ROOT / "RESULTS/JOB5-J50-REFERENCE-OUTAGE-BASELINE-CONTINUITY-20261109"
EVIDENCE = TASK / "EVIDENCE"
REG = EVIDENCE / "preregistered-reference-outage.json"
CROSS_START, CROSS_END, SAME_UNIT = "2025-06-18", "2025-07-15", "2025-07-16"


def verify_reference(raw, reg):
    official = {}
    with ZipFile(EVIDENCE / "reference-source-receipts.zip") as archive:
        for name, pin in reg["source_sha256"].items():
            check(sha256(archive.read(name)).hexdigest() == pin, f"reference evidence changed: {name}")
        issuer = archive.read("issuer-split.html")
        check(all(x.encode() in issuer for x in ("188.65", "47.16", "11:35:21", "188.65/4=47.16")),
              "issuer's dated split terms changed")
        for month in (5, 6, 7):
            payload = json.loads(archive.read(f"0050-twse-{month:02}.json"))
            check(payload["stat"] == "OK" and "0050" in payload["title"], "wrong official instrument")
            for date, *values in payload["data"]:
                y, m, d = date.split("/")
                official[f"{int(y)+1911}-{m}-{d}"] = float(values[5].replace(",", ""))
    rows = raw.loc[raw.code.eq("0050")].sort_values("date").copy()
    rows["lag"] = rows.date.shift(20)
    crossing = rows.loc[rows.date.between(CROSS_START, CROSS_END)]
    affected = set(crossing.date)
    check(len(affected) == 20 and not rows.date.isin(SUSPENSION).any()
          and not set(SUSPENSION) & official.keys(), "unexpected reference clock")
    check(rows.loc[rows.date.eq(SAME_UNIT), "lag"].item() == CROSS_START
          and crossing.iloc[0].lag == "2025-05-13" and crossing.iloc[-1].lag == "2025-06-10",
          "unexpected observation lookback")
    endpoints = affected | set(crossing.lag) | {SAME_UNIT}
    prices = rows.set_index("date").close
    check(all(prices[d] == official[d] for d in endpoints), "archive/official close mismatch")
    return crossing[["date", "lag"]].to_dict("records")


def rebuild_sources(raw_root, runtime):
    reg = read(REG)
    old = PRIOR / "EVIDENCE"
    archive = raw_root / "02_Raw_Market_2022_2025.zip"
    pins = read(RAW_PINS / "proxy-rebuild.json")["archive_sha256"]
    check(digest(archive) == pins[archive.name], "archived 2025 tape changed")
    raw = load_nested_yearly_market_csv(archive, 2025)[KEY + ["close", "volume"]]
    endpoints = verify_reference(raw, reg)
    affected = {r["date"] for r in endpoints}
    manifest = read(runtime / "source-gap-inputs.json")
    quotes, _, _ = repair_quotes(raw, runtime, manifest, 2025)
    prev = load_nested_yearly_market_csv(archive, 2024)[KEY + ["close", "volume"]]
    warmup = prev.sort_values(["code", "date"]).groupby("code", sort=False).tail(130)
    raw_lookback = pd.concat([warmup, quotes], ignore_index=True)
    normalized = raw_lookback.copy()
    normalized.loc[normalized.code.eq("0050") & normalized.date.ge(CROSS_START), "close"] *= 4
    events, _ = market_actions(ROOT)
    events = events.loc[events.event_date.le("2025-12-31")]
    features = build_proxy_feature_rows(normalized, events)
    features = features.loc[features.date.dt.year.eq(2025)].copy()
    features["pit_valid"] = np.isfinite(features[list(FEATURE_COLUMNS)]).all(axis=1)
    features["lane"] = "RAPID_ONLY_V2"
    check(affected <= set(features.date.dt.strftime("%Y-%m-%d"))
          and not features.date.dt.strftime("%Y-%m-%d").isin(SUSPENSION).any(),
          "reference clock did not propagate through pinned recipe")
    thresholds = {"retained": frozen_threshold_table(),
                  "recovery_anchor": anchor_table(raw_root / "00_Recovery_Anchor_CORE.zip")}
    archived, overrides = {}, {}
    rapid_changes = {}
    for name, table in thresholds.items():
        before = pd.read_csv(old / f"rapid-repaired-{name}.csv.gz", dtype={"date": str, "code": str})
        _, new = selection(features, table)
        new["tier"] = new.tier.map(R_TIERS)
        new = new[KEY + ["ret20", "tier", "lane"]]
        same = lambda frame: frame.loc[frame.date.str.startswith("2025") & ~frame.date.isin(affected)].sort_values(
            KEY + ["tier"]).reset_index(drop=True)
        pd.testing.assert_frame_equal(same(before), same(new), rtol=0, atol=1e-15)
        archived[name] = before
        overrides[name] = pd.concat([before.loc[~before.date.isin(affected)], new.loc[new.date.isin(affected)]],
                                    ignore_index=True)
        rapid_changes[name] = dict(old_rows=int(before.date.isin(affected).sum()),
                                  new_rows=int(new.date.isin(affected).sum()))
    before, old_ready = ranking(runtime, raw_root, rapid_overrides=archived, ready_repairs=MISSING.values())
    after, ready = ranking(runtime, raw_root, rapid_overrides=overrides, ready_repairs=MISSING.values())
    check(ready == old_ready and affected <= ready and not ready.intersection(SUSPENSION),
          "paired source clock changed unexpectedly")
    winners = {}
    changes = {}
    for name, (_, selected) in after.items():
        a, b = before[name][1], selected
        pd.testing.assert_frame_equal(a.loc[~a.date.isin(affected)].reset_index(drop=True),
                                      b.loc[~b.date.isin(affected)].reset_index(drop=True))
        winners[name] = {day: dict(zip(t.code, t.tier, strict=True)) for day, t in selected.groupby("date")}
        changes[name] = {}
        for day in sorted(affected):
            keyed = lambda rows: {(r.code, r.tier): r.rank for r in rows.loc[rows.date.eq(day)].itertuples()}
            pre, post = keyed(a), keyed(b)
            changes[name][day] = dict(before=len(pre), after=len(post), added=sorted(post.keys()-pre.keys()),
                                      removed=sorted(pre.keys()-post.keys()),
                                      shared_rank_changes=sum(pre[k] != post[k] for k in pre.keys() & post.keys()))
    return winners, ready, dict(endpoint_dates=endpoints, rapid=rapid_changes, merged=changes,
                                source_pins=reg["source_sha256"], preregistration_sha256=sha256(REG.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                                archived_raw_sha256=digest(archive))
