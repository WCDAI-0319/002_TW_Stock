"""Run JOB74R's frozen-label selector and episode benchmark."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.d31_d36_research_protocol import apply_ca_censoring_to_frozen_paths
from CODE.monster50.job74r_synthesis import (
    cluster_positive_episodes,
    label_positive_universe,
    label_selected_candidates,
)
from CODE.monster50.run_research_proxy import _load_market


OUT = ROOT / "DATA" / "derived" / "monster50_job1" / "job74r_m50_synthesis_20260915"
CA_EVENTS = ROOT / "DATA" / "derived" / "monster50_job1" / "ca_accounting_closure_20260910" / "event_terms_affected_paths_2017_2025.csv"
INTERVALS = ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv"


def _read_selector(path: Path, selector_id: str, tier: str) -> pd.DataFrame:
    rows = pd.read_csv(path, dtype={"code": str}, parse_dates=["date"])
    result = rows.loc[:, ["date", "code"]].drop_duplicates().copy()
    result["code"] = result["code"].astype(str).str.zfill(4)
    result["selector_id"] = selector_id
    result["entry_tier"] = tier
    return result


def _selectors() -> dict[str, pd.DataFrame]:
    selectors: dict[str, pd.DataFrame] = {}
    selectors["M50_B_UNCAPPED"] = _read_selector(OUT / "m50_b_uncapped_candidates_2017_2025.csv", "M50_B_UNCAPPED", "M50_B_CONFIRMATION")
    selectors["M50_B_CAPPED_REFERENCE"] = _read_selector(
        ROOT / "DATA" / "derived" / "monster50_job1" / "job73r_m50_b_20260914" / "candidates_2017_2025.csv",
        "M50_B_CAPPED_REFERENCE", "M50_B_CONFIRMATION_CAPPED",
    )
    hybrid = pd.read_csv(OUT / "hybrid_candidates_2017_2025.csv.zip", dtype={"code": str}, parse_dates=["date"])
    for selector_id, rows in hybrid.groupby("selector_id", sort=True):
        result = rows.loc[:, ["date", "code"]].drop_duplicates().copy()
        result["code"] = result["code"].astype(str).str.zfill(4)
        result["selector_id"] = selector_id
        result["entry_tier"] = "M50_B_INDUSTRY_MULTIPLIER"
        selectors[selector_id] = result
    selectors["D31D36_REBUILT_INDEPENDENT"] = _read_selector(
        ROOT / "DATA" / "derived" / "monster50_job1" / "d31_d36_research_protocol_20260914" / "candidates_2017_2025.csv",
        "D31D36_REBUILT_INDEPENDENT", "D31D36_REBUILT_INDEPENDENT",
    )
    selectors["RAPID20_CROSS_LABEL_ONLY"] = _read_selector(
        ROOT / "DATA" / "derived" / "JOB_1_RAPID20_RECOVERY" / "prior_year_entries_2018_2025.csv",
        "RAPID20_CROSS_LABEL_ONLY", "RAPID20_NATIVE_10D_PLUS30",
    )
    return selectors


def _ca_admissible(candidates: pd.DataFrame, labels: pd.DataFrame, events: pd.DataFrame) -> tuple[pd.DataFrame, int, int]:
    complete = candidates.merge(labels, on=["date", "code"], how="inner", validate="one_to_one")
    paths = complete.loc[:, ["date", "code", "entry_date", "horizon_end"]].rename(columns={"date": "signal_date"})
    frozen = complete.loc[:, ["date", "code", "entry_tier"]]
    censor = apply_ca_censoring_to_frozen_paths(frozen, paths, events)
    admissible = censor["admissible"].merge(
        labels,
        left_on=["date", "code"], right_on=["date", "code"], how="left", validate="one_to_one",
    )
    return admissible, int(len(complete)), int(censor["excluded_count"])


def _attach_industry(rows: pd.DataFrame, intervals: pd.DataFrame) -> pd.DataFrame:
    if rows.empty:
        return rows.assign(industry_code=pd.Series(dtype=str))
    mapping = intervals.copy()
    mapping["code"] = mapping["code"].astype(str).str.zfill(4)
    mapping["valid_from"] = pd.to_datetime(mapping["valid_from"], errors="raise")
    mapping["valid_to"] = pd.to_datetime(mapping["valid_to"], errors="raise")
    joined = rows.merge(mapping[["code", "industry_code", "valid_from", "valid_to"]], on="code", how="left")
    return joined.loc[joined["date"].between(joined["valid_from"], joined["valid_to"], inclusive="both")].copy()


def _concentration(selector_id: str, positives: pd.DataFrame, intervals: pd.DataFrame) -> list[pd.DataFrame]:
    if positives.empty:
        return []
    enriched = _attach_industry(positives, intervals)
    dimensions = {
        "code": enriched["code"].astype(str),
        "year": enriched["date"].dt.year.astype(str),
        "industry": enriched["industry_code"].astype(str),
    }
    total = len(enriched)
    return [
        pd.DataFrame({"selector_id": selector_id, "dimension": dimension, "value": values})
        .groupby(["selector_id", "dimension", "value"], as_index=False).size()
        .rename(columns={"size": "positive_count"})
        .assign(positive_share=lambda x: x["positive_count"] / total)
        for dimension, values in dimensions.items()
    ]


def _episode_metrics(selector_id: str, positives: pd.DataFrame, episode_maps: dict[int, pd.DataFrame]) -> tuple[list[dict[str, object]], list[pd.DataFrame]]:
    records: list[dict[str, object]] = []
    detail: list[pd.DataFrame] = []
    keys = positives.loc[:, ["date", "code"]].drop_duplicates()
    for gap, mapping in episode_maps.items():
        hit_members = mapping.merge(keys, on=["date", "code"], how="inner")
        hit_episodes = set(hit_members["episode_id"])
        episodes = mapping[["episode_id", "code", "episode_start", "episode_end", "label_count"]].drop_duplicates()
        records.append({
            "selector_id": selector_id,
            "merge_gap_sessions": gap,
            "global_episode_count": int(len(episodes)),
            "recalled_episode_count": int(len(hit_episodes)),
            "episode_recall": float(len(hit_episodes) / len(episodes)) if len(episodes) else 0.0,
            "positive_label_count_in_recalled_episodes": int(hit_members.shape[0]),
        })
        detail.append(hit_members.assign(selector_id=selector_id, merge_gap_sessions=gap))
    return records, detail


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    market = _load_market()
    selectors = _selectors()
    events = pd.read_csv(CA_EVENTS, dtype={"code": str}, parse_dates=["event_date"])
    intervals = pd.read_csv(INTERVALS, dtype={"code": str})

    # The frozen candidate streams and every hybrid configuration exist before this call.
    union = pd.concat([rows[["date", "code"]] for rows in selectors.values()], ignore_index=True).drop_duplicates()
    selected_labels = label_selected_candidates(market, union)
    global_positive = label_positive_universe(market)
    sessions = pd.DatetimeIndex(pd.to_datetime(market["date"], errors="raise").drop_duplicates().sort_values())

    global_candidates = global_positive[["date", "code"]].copy()
    global_candidates["entry_tier"] = "GLOBAL_LABEL_POSITIVE"
    global_admissible, _, global_censored = _ca_admissible(global_candidates, global_positive, events)
    global_admissible_keys = global_admissible[["date", "code"]].drop_duplicates()
    global_for_episodes = global_admissible[["date", "code", "label_hit_50pct"]].copy()
    episode_maps: dict[int, pd.DataFrame] = {}
    episode_tables: list[pd.DataFrame] = []
    for gap in (0, 1, 3):
        episodes = cluster_positive_episodes(global_for_episodes, sessions=sessions, merge_gap_sessions=gap)
        members = global_for_episodes.merge(episodes, on="code", how="inner")
        members = members.loc[members["date"].between(members["episode_start"], members["episode_end"], inclusive="both")]
        episode_maps[gap] = members[["date", "code", "episode_id", "episode_start", "episode_end", "label_count"]]
        episode_tables.append(episodes.assign(merge_gap_sessions=gap))

    selector_rows: list[dict[str, object]] = []
    concentrations: list[pd.DataFrame] = []
    episode_rows: list[dict[str, object]] = []
    episode_detail: list[pd.DataFrame] = []
    positive_keys: dict[str, pd.DataFrame] = {}
    for selector_id, candidates in selectors.items():
        admissible, complete_count, censored_count = _ca_admissible(candidates, selected_labels, events)
        positives = admissible.loc[admissible["label_hit_50pct"].astype(bool)].copy()
        positives = positives.merge(global_admissible_keys, on=["date", "code"], how="inner")
        positive_keys[selector_id] = positives[["date", "code"]].drop_duplicates()
        recall = len(positive_keys[selector_id]) / len(global_admissible_keys) if len(global_admissible_keys) else 0.0
        selector_rows.append({
            "selector_id": selector_id,
            "candidate_count": int(len(candidates)),
            "label_window_complete_count": complete_count,
            "incomplete_window_count": int(len(candidates) - complete_count),
            "ca_admissible_count": int(len(admissible)),
            "ca_censored_count": censored_count,
            "positive_count": int(len(positives)),
            "hit_rate": float(len(positives) / len(admissible)) if len(admissible) else 0.0,
            "date_code_recall_vs_ca_admissible_positive_universe": recall,
            "unique_code_count": int(candidates["code"].nunique()),
            "median_lead_sessions": float(positives["label_first_hit_session"].median()) if len(positives) else pd.NA,
        })
        concentrations.extend(_concentration(selector_id, positives, intervals))
        metrics, detail = _episode_metrics(selector_id, positives, episode_maps)
        episode_rows.extend(metrics)
        episode_detail.extend(detail)

    baseline = positive_keys["M50_B_UNCAPPED"]
    capped = positive_keys["M50_B_CAPPED_REFERENCE"]
    overlap_rows = []
    for selector_id, keys in positive_keys.items():
        overlap_rows.append({
            "selector_id": selector_id,
            "positive_count": int(len(keys)),
            "overlap_with_m50_b_uncapped": int(len(keys.merge(baseline, on=["date", "code"]))),
            "incremental_vs_m50_b_uncapped": int(len(keys.merge(baseline, on=["date", "code"], how="left", indicator=True).query("_merge == 'left_only'"))),
            "overlap_with_m50_b_capped": int(len(keys.merge(capped, on=["date", "code"]))),
            "incremental_vs_m50_b_capped": int(len(keys.merge(capped, on=["date", "code"], how="left", indicator=True).query("_merge == 'left_only'"))),
            "archived_d31d36_fine_tuned_comparator": "UNAVAILABLE: archival D24 candidate ledger is not checked in; rebuilt independent stream is separately reported",
        })

    summary = pd.DataFrame(selector_rows)
    episode_summary = pd.DataFrame(episode_rows)
    frontier_source = summary.loc[summary["selector_id"].str.startswith("M50_HYBRID_")].merge(
        episode_summary.loc[episode_summary["merge_gap_sessions"].eq(1), ["selector_id", "episode_recall"]], on="selector_id"
    )
    dominated = []
    for row in frontier_source.itertuples(index=False):
        others = frontier_source.loc[frontier_source["selector_id"].ne(row.selector_id)]
        is_dominated = ((others["hit_rate"] >= row.hit_rate) & (others["date_code_recall_vs_ca_admissible_positive_universe"] >= row.date_code_recall_vs_ca_admissible_positive_universe) & (others["episode_recall"] >= row.episode_recall) & (others["candidate_count"] <= row.candidate_count)).any()
        dominated.append(not bool(is_dominated))
    frontier = frontier_source.assign(on_pareto_frontier=dominated)

    selected_labels.to_csv(OUT / "selected_candidate_labels_2017_2025.csv", index=False)
    global_admissible.to_csv(OUT / "global_ca_admissible_positive_labels_2017_2025.csv", index=False)
    summary.to_csv(OUT / "selector_comparison.csv", index=False)
    pd.DataFrame(overlap_rows).to_csv(OUT / "selector_positive_overlap.csv", index=False)
    pd.concat(concentrations, ignore_index=True).to_csv(OUT / "selector_positive_concentration.csv", index=False)
    episode_summary.to_csv(OUT / "episode_selector_metrics.csv", index=False)
    pd.concat(episode_tables, ignore_index=True).to_csv(OUT / "global_positive_episodes.csv", index=False)
    pd.concat(episode_detail, ignore_index=True).to_csv(OUT / "episode_recalled_positive_members.csv", index=False)
    frontier.to_csv(OUT / "hybrid_multiobjective_frontier.csv", index=False)
    pd.DataFrame([{
        "global_positive_count_before_ca": len(global_positive),
        "global_positive_ca_admissible_count": len(global_admissible),
        "global_positive_ca_censored_count": global_censored,
        "candidate_union_count": len(union),
    }]).to_csv(OUT / "evaluation_manifest_counts.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
