"""Rebuild raw-proxy candidate lineage, never labels, execution or portfolio results."""
from argparse import ArgumentParser
import json
from pathlib import Path

import pandas as pd

from CODE.job5.isolated_source_gate import (
    KEY, M_SELECT, PRE, PRE_SHA, R_SELECT, check, common_rank, digest, keys, monster_archive, rapid_archive,
)
from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.research_proxy_replay import build_research_proxy_snapshot, filter_ordinary_equity_rows
from CODE.monster50.run_job76r_d20_refinement import INTERVALS, _candidates, _load_events
from CODE.rapid20.pit_sources import FEATURE_COLUMNS, generate_frozen_candidates
from CODE.rapid20.proxy_features import build_proxy_feature_rows
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


def summarize(generated, saved):
    actual, old = keys(generated), keys(saved)
    return {"raw_proxy_reconstructed": len(actual), "archived": len(old),
            "both": len(actual & old), "raw_proxy_only": len(actual - old),
            "archived_only": len(old - actual)}


def rebuild(raw_root):
    check(exact_pin(PRE, PRE_SHA), "preregistration changed")
    archives = [raw_root / f for f in ("01_Raw_Market_2017_2021.zip", "02_Raw_Market_2022_2025.zip")]
    archive_hashes = {f.name: digest(f) for f in archives}
    events = _load_events()
    # Both generators use the same annual archive layout; each keeps its own universe filter.
    ordinary, rapid_parent, rapid_features, prior = [], [], {}, None
    for year in range(2017, 2026):
        raw = load_nested_yearly_market_csv(archives[int(year > 2021)], year)
        ordinary.append(filter_ordinary_equity_rows(raw)[["date", "code", "open", "high", "low", "close", "volume"]])
        if prior is not None:
            features = build_proxy_feature_rows(pd.concat([prior, raw], ignore_index=True), events)
            annual = features.loc[features.date.dt.year.eq(year)].copy()
            annual["pit_valid"] = annual[list(FEATURE_COLUMNS)].notna().all(axis=1)
            annual["lane"] = "RAPID_ONLY_V2"
            parent = generate_frozen_candidates(annual).rename(columns={"signal_date": "date"})
            rapid_parent.append(parent[KEY].merge(annual[KEY + ["ret20"]], on=KEY, validate="one_to_one"))
            rapid_features[str(year)] = {"feature_rows": len(annual), "selected": len(parent)}
        prior = raw.sort_values(["code", "date"]).groupby("code", sort=False).tail(130)
        print(f"reconstructed raw proxy {year}", flush=True)
    del raw, prior, features, annual
    r_generated = pd.concat(rapid_parent, ignore_index=True)
    r_saved, _ = rapid_archive()
    r_counts = summarize(r_generated, r_saved[0])
    r_join = r_generated.merge(r_saved[0][KEY + ["ret20"]], on=KEY, suffixes=("", "_retained"),
                              validate="one_to_one")
    r_counts["ret20_overlap_max_absolute_delta"] = float((r_join.ret20-r_join.ret20_retained).abs().max())

    intervals = pd.read_csv(INTERVALS, dtype={"code": str}, parse_dates=["valid_from", "valid_to"])
    intervals["code"] = intervals.code.str.zfill(4)
    market = pd.concat(ordinary, ignore_index=True)
    del ordinary
    snapshot = build_research_proxy_snapshot(apply_post_event_quarantine(market, events, sessions=60), intervals)
    del market
    joined = snapshot.merge(intervals[["code", "industry_code", "valid_from", "valid_to"]], on="code", how="left")
    joined = joined.loc[joined.date.between(joined.valid_from, joined.valid_to, inclusive="both")]
    m_features = dict(feature_rows=len(joined), feature_sessions=int(joined.date.nunique()),
                      first_feature_session=str(joined.date.min().date()))
    check(len(snapshot) == len(joined), "Monster50 join differs from pinned source pipeline")
    generated, _ = _candidates(joined.drop(columns=["valid_from", "valid_to"]))
    del joined
    generated = generated.loc[generated.selector_id.isin(M_SELECT)].copy()
    m_radar, m_core, _ = monster_archive()
    selected = [generated.loc[generated.selector_id.eq(s)] for s in M_SELECT]
    m_counts = {s: summarize(a, b) for s, a, b in zip(M_SELECT, selected, [m_radar, m_core], strict=True)}
    # Rank only the recovered RET20 for rows jointly present in the appropriate proxy selectors.
    # Do not interpret this positive-only panel as the admissible comparison.
    rank_frames = []
    for name, archived, recovered in zip(M_SELECT, [m_radar, m_core], selected, strict=True):
        shared = archived[KEY].merge(recovered[KEY], on=KEY, validate="one_to_one")
        linked = shared.merge(snapshot[KEY + ["ret20"]], on=KEY, validate="one_to_one")
        m_counts[name]["shared_ret20_rows"] = int(linked.ret20.notna().sum())
        rank_frames.append(linked.assign(lane="M50", tier=name))
    for name, archived in zip(R_SELECT, r_saved, strict=True):
        shared = archived[KEY].merge(r_generated, on=KEY, validate="one_to_one")
        rank_frames.append(shared.assign(lane="R20", tier=name))
    ranked = common_rank(pd.concat(rank_frames, ignore_index=True))
    return {"grade": "RAW_PROXY_RECONSTRUCTION_NOT_AS_OF_ADMISSION", "archive_sha256": archive_hashes,
            "event_rows": len(events), "m50": m_features | {"selectors": m_counts},
            "r20": r_counts | {"annual": rapid_features},
            "rank_diagnostic": {"rows": len(ranked), "sessions": int(ranked.date.nunique()),
                                "passes_select_075": int(ranked.select.sum()),
                                "scope": "positive shared proxy keys; no as-of certification or generated orders"},
            "preregistration_sha256": PRE_SHA, "portfolio_replay": False, "uses_2026_outcomes": False}


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--raw-root", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args()
    evidence = rebuild(args.raw_root)
    args.out.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({key: evidence[key] for key in ("m50", "r20", "rank_diagnostic")}))


if __name__ == "__main__":
    main()
