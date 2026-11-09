"""Audit the fixed proxy source clock and both Rapid20 versions before any replay."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from CODE.job5.isolated_source_gate import (
    KEY, M_SELECT, R_SELECT, check, common_rank, digest, exact_pin, monster_archive, rapid_archive,
)
from CODE.job5.run_2018_common_ledger_pilot import market_actions
from CODE.rapid20.pit_sources import FEATURE_COLUMNS, frozen_threshold_table, generate_frozen_candidates
from CODE.rapid20.proxy_features import build_proxy_feature_rows
from CODE.rapid20.run_job77r_select_entry import OUTPUT_DIR, REFINEMENT_GRID, _select_config
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


ROOT = Path(__file__).resolve().parents[2]
TASK_ID = "JOB5-J50-SOURCE-PROXY-PAIRED-CONTROLS-20261109"
TASK = ROOT / "RESULTS" / TASK_ID
PREREG = TASK / "EVIDENCE/preregistered-pair.json"
PREREG_SHA = "33ab20d6417632bf31af5d45bea6d00c34cfac95c3a327f37838afa73662e28a"
PRIOR = ROOT / "RESULTS/JOB5-J50-ISOLATED-RESEARCH-CONTROLS-20261109/EVIDENCE"
ANCHOR_SHA = "465cfb0d294c4571481be25f26e4638f1e26b289627a30db496aa85d3b2bf205"
TIERS = dict(zip(R_SELECT, ("RAPID_RADAR", "RAPID_CORE", "RAPID_HIGH"), strict=True))


def anchor_table(path):
    with ZipFile(path) as archive:
        member, = [n for n in archive.namelist()
                   if n.endswith("/outputs_param_rebuild_v1/RAPID20_PIT_THRESHOLDS_PARAM_REBUILD_V1.csv")]
        raw = archive.read(member)
    check(len(raw) == 1322 and sha256(raw).hexdigest() == ANCHOR_SHA, "Rapid20 anchor authority changed")
    table = pd.read_csv(BytesIO(raw), float_precision="round_trip").rename(columns={"year": "signal_year"})
    check(table.pit_valid.eq(True).all(), "Rapid20 anchor metadata")
    return table


def m50_boundary(dates):
    prior = json.loads((PRIOR / "proxy-rebuild.json").read_bytes())["m50"]
    first = dates.index(prior["first_feature_session"]) + 252
    check(first < len(dates), "Monster50 start beyond calendar")
    decision = dates[first]
    intervals = pd.read_csv(ROOT / "DATA/derived/monster50_job1/industry_intervals_2017_2025.csv",
                            dtype=str)
    anchors = pd.read_csv(ROOT / "DATA/derived/monster50_job1/industry_reconstruction_20260909"
                          / "industry_anchor_2025_immutable_compact.csv", dtype=str)
    intervals = intervals.loc[intervals.valid_from.le(decision) & intervals.valid_to.ge(decision)]
    check(not intervals.code.duplicated().any(), "ambiguous industry date")
    future = intervals.loc[intervals.provenance.eq("IMMUTABLE_2025_ANCHOR_REVERSED_EVENTS")]
    joined = future.merge(anchors[["market", "code", "anchor_date"]], on=["market", "code"], validate="one_to_one")
    check(len(joined) == len(future) and joined.anchor_date.gt(decision).all(), "future anchor lineage")
    radar, core, _ = monster_archive()
    positives = {}
    for selector, frame in zip(M_SELECT, (radar, core), strict=True):
        selected = frame.loc[frame.date.eq(pd.Timestamp(decision)), "code"]
        positives[selector] = {"rows": len(selected), "directly_backfilled_rows": int(selected.isin(future.code).sum())}
    check(all(x["directly_backfilled_rows"] > 0 for x in positives.values()), "no directly affected key witness")
    return {"first_rank_eligible_decision": decision, "first_affected_preopen": dates[first + 1],
            "first_feature_close": prior["first_feature_session"],
            "warmup_prior_feature_sessions": 252, "active_industry_intervals": len(intervals),
            "direct_future_anchor_intervals": len(future), "anchor_date_counts": dict(Counter(joined.anchor_date)),
            "selected_at_boundary": positives,
            "impact": "Later anchor and reversal enter industry and market aggregates and earlier medians. "
                      "Removing directly tainted positives alone cannot repair either ranking."}


def selection(parent, table):
    picked = generate_frozen_candidates(parent, table).rename(columns={"signal_date": "date"})
    picked = picked[KEY].merge(parent[KEY + list(FEATURE_COLUMNS) + ["ret20"]], on=KEY, validate="one_to_one")
    out = [picked.assign(tier=TIERS[R_SELECT[0]])]
    for name in R_SELECT[1:]:
        config, = [c for c in REFINEMENT_GRID if c["d36_exclusion"]
                   and f"REFINE_{c['configuration']}_D36_ON" == name]
        out.append(_select_config(picked, config)[KEY + ["ret20"]].assign(tier=TIERS[name]))
    ranked = common_rank(pd.concat([x[KEY + ["ret20", "tier"]] for x in out], ignore_index=True)
                         .assign(lane="R20"))
    ranked["date"] = ranked.date.dt.strftime("%Y-%m-%d")
    return picked, ranked


def build(raw_root, out):
    check(exact_pin(PREREG, PREREG_SHA), "preregistration changed")
    retained, anchor = frozen_threshold_table(), anchor_table(raw_root / "00_Recovery_Anchor_CORE.zip")
    cols = ["signal_year", "training_start", "training_end", *FEATURE_COLUMNS]
    pd.testing.assert_frame_equal(retained.loc[retained.signal_year.lt(2025), cols],
                                  anchor.loc[anchor.signal_year.lt(2025), cols], check_exact=True)
    proxy_prior = json.loads((PRIOR / "proxy-rebuild.json").read_bytes())["archive_sha256"]
    files = [raw_root / f for f in ("01_Raw_Market_2017_2021.zip", "02_Raw_Market_2022_2025.zip")]
    check(all(digest(p) == proxy_prior[p.name] for p in files), "raw proxy archive hash drift")
    dates = [d for y in range(2017, 2026) for d in
             sorted(pd.read_csv(OUTPUT_DIR / "yearly" / f"sessions_{y}.csv", dtype=str).date)]
    check(len(dates) == len(set(dates)) == 2194, "source date window")
    boundary = m50_boundary(dates)
    expected, _ = rapid_archive()
    events, event_paths = market_actions(ROOT)
    rows, all_changes, early, universe_exclusions = [], [], [], []
    prior = None
    cutoff = boundary["first_rank_eligible_decision"]
    for year in range(2017, 2026):
        raw = load_nested_yearly_market_csv(files[int(year > 2021)], year)
        actual = sorted(raw.date.unique())
        check(actual == [d for d in dates if d.startswith(str(year))] and not raw.duplicated(KEY).any(),
              f"raw proxy day missing or nonunique: {year}")
        if prior is not None:
            features = build_proxy_feature_rows(pd.concat([prior, raw], ignore_index=True),
                                                events.loc[events.event_date.le(f"{year}-12-31")])
            f = features.loc[features.date.dt.year.eq(year)].copy()
            f["pit_valid"] = np.isfinite(f[list(FEATURE_COLUMNS)]).all(axis=1)
            f["lane"] = "RAPID_ONLY_V2"
            default, ranked = selection(f, retained)
            saved = expected[0].loc[expected[0].date.dt.year.eq(year), KEY]
            check(set(default[KEY].itertuples(index=False, name=None)) ==
                  set(saved.itertuples(index=False, name=None)), f"retained parent changed: {year}")
            other, other_rank = selection(f, anchor) if year == 2025 else (default, ranked)
            if year == 2025:
                a, b = (set(x[KEY].itertuples(index=False, name=None)) for x in (default, other))
                only = sorted(a-b)
                all_changes = [[d.date().isoformat(), c] for d, c in only]
                check(len(a) == 123 and len(b) == 112 and not b-a and len(only) == 11,
                      "2025 threshold divergence no longer matches retained provenance")
            counts = raw.groupby("date").size()
            f = f.assign(date=f.date.dt.strftime("%Y-%m-%d"))
            by = f.groupby("date").agg(feature_rows=("code","size"), finite=("pit_valid","sum"))
            clean = f.loc[f.pit_valid & f.ca_quarantine_clean].groupby("date").size()
            outputs = [x.groupby("date").size() for x in (ranked, other_rank, ranked.loc[ranked.select],
                                                         other_rank.loc[other_rank.select])]
            counts_r = [x.signal_date if "signal_date" in x else x.date for x in (default, other)]
            parents = [s.dt.strftime("%Y-%m-%d").value_counts() for s in counts_r]
            for d in actual:
                n, valid = (map(int, by.loc[d]) if d in by.index else (0, 0))
                accepted_inputs = int(clean.get(d, 0))
                p, q = [int(x.get(d, 0)) for x in parents]
                rows.append([d, int(counts[d]), n, valid, accepted_inputs, p, q,
                             *[int(x.get(d, 0)) for x in outputs],
                             "EVALUATED_POSITIVE" if p else "EVALUATED_PROXY_ZERO" if n else "MISSING_EVALUATION",
                             "MATH_WARMUP" if d < cutoff else "PROHIBITED_RETROSPECTIVE_MEMBERSHIP"])
            prefix = ranked.loc[ranked.date.lt(cutoff)].copy()
            ordinary = prefix.code.str.fullmatch(r"\d{4}") & ~prefix.code.str.startswith("00")
            universe_exclusions.extend(prefix.loc[~ordinary, ["date","code","tier"]].values.tolist())
            reranked = common_rank(prefix.loc[ordinary])
            early.append(reranked.loc[reranked.select, ["date","code","tier","rank"]])
        prior = raw.sort_values(["code","date"]).groupby("code", sort=False).tail(130)
        print(f"source evaluated {year}", flush=True)
    checked = pd.concat(early, ignore_index=True)
    checked.to_csv(out / "early_select.csv", index=False, lineterminator="\n")
    evidence = dict(preregistration_sha256=PREREG_SHA, archive_sha256=proxy_prior,
                    source_grade="SOURCE_PROXY/PIT_UNKNOWN", uses_2026_outcomes=False,
                    m50=boundary, rapid20_training_end_2018=str(retained.iloc[0].training_end),
                    original_first_preopen="UNKNOWN", opening_preopen="DISABLED_BY_RESEARCH_DESIGN",
                    first_evaluated_close=next(r[0] for r in rows if r[-2] != "MISSING_EVALUATION"),
                    eligible_order_stop_exclusive=boundary["first_affected_preopen"],
                    rapid20_2025_changed_retained_keys=all_changes, threshold_anchor_sha256=ANCHOR_SHA,
                    first_release_priority="UNKNOWN",
                    ordinary_pair_prefix_non_equity_tier_rows=universe_exclusions,
                    early_select_sha256=digest(out/"early_select.csv"),
                    scope_clarification_sha256=digest(TASK/"EVIDENCE/preregistration-scope-clarification.json"),
                    events={p.relative_to(ROOT).as_posix():digest(p) for p in event_paths},
                    columns=["decision_close","raw_proxy_rows","feature_rows","finite_feature_rows","clean_eligible_rows",
                             "retained_parent","anchor_parent","retained_tier_rows","anchor_tier_rows",
                             "retained_R20_Select075","anchor_R20_Select075","rapid20_grade","monster50_grade"],
                    rows=rows, sensitivity_scope="Entire Rapid20 evaluated proxy universe. Select counts are R20-only; "
                    "post-warmup combined M50/R20 ranks are inadmissible.")
    (out / "source.json").write_text(json.dumps(evidence,ensure_ascii=True,separators=(",",":"),sort_keys=True)+"\n",
                                     encoding="utf-8",newline="\n")
    return boundary


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--raw-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    check(args.out.resolve().is_relative_to(ROOT/"DATA/local"), "runtime output must stay in DATA/local")
    args.out.mkdir(parents=True, exist_ok=True)
    print(json.dumps(build(args.raw_root, args.out)))


if __name__ == "__main__":
    main()
