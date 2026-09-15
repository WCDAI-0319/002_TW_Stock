"""Run JOB77R bounded, independent Rapid20 Select/Entry research."""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path
import sys
import gc

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.rapid20.job77r_select_entry import (
    build_native_labels,
    cluster_rapid_episodes,
    d36_exclusion_mask,
    episode_hits,
    evaluate_selector,
)
from CODE.rapid20.outcome_safe_entry import generate_d32_style_entries
from CODE.rapid20.pit_sources import generate_frozen_candidates
from CODE.rapid20.proxy_features import build_proxy_feature_rows


RUN_ONE_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
OUTPUT_DIR = ROOT / "DATA" / "derived" / "rapid20_job1" / "job77r_select_entry_20260915"

# This bounded table is persisted before native labels are constructed.  It
# intentionally changes only the D32-style technical clauses, never the D93-8
# generator or any downstream exit/portfolio field.
REFINEMENT_GRID = tuple(
    [{"configuration": f"S_R{ret60:.3f}_V{vol:.3f}", "family": "strong_clause", "strong_ret60": ret60, "strong_vol5_20": vol, "weak_vol5_20": 2.42846134, "weak_rs20": 0.59395282, "d36_exclusion": exclude}
     for ret60 in (0.45, 0.542767555, 0.63) for vol in (2.50, 3.03436986, 3.50) for exclude in (False, True)]
    + [{"configuration": f"W_V{vol:.3f}_R{rs:.3f}", "family": "weak_clause", "strong_ret60": 0.542767555, "strong_vol5_20": 3.03436986, "weak_vol5_20": vol, "weak_rs20": rs, "d36_exclusion": exclude}
       for vol in (2.10, 2.42846134, 2.70) for rs in (0.45, 0.59395282, 0.75) for exclude in (False, True)]
)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(REFINEMENT_GRID).to_csv(OUTPUT_DIR / "configuration_grid_pre_outcome.csv", index=False)
    yearly = OUTPUT_DIR / "yearly"
    required = [yearly / f"sessions_{year}.csv" for year in range(2017, 2026)] + [
        yearly / f"parent_{year}.csv.gz" for year in range(2018, 2026)
    ] + [yearly / f"parent_labels_{year}.csv.gz" for year in range(2018, 2026)] + [
        yearly / f"positive_universe_{year}.csv.gz" for year in range(2017, 2026)
    ]
    missing = [path.name for path in required if not path.exists()]
    if missing:
        raise FileNotFoundError(f"run isolated JOB77R yearly stages first: {missing}")
    parent_features = pd.concat([pd.read_csv(yearly / f"parent_{year}.csv.gz", parse_dates=["date"]) for year in range(2018, 2026)], ignore_index=True)
    parent_labels = pd.concat([pd.read_csv(yearly / f"parent_labels_{year}.csv.gz", parse_dates=["date"]) for year in range(2018, 2026)], ignore_index=True)
    universe = pd.concat([pd.read_csv(yearly / f"positive_universe_{year}.csv.gz", parse_dates=["date"]) for year in range(2017, 2026)], ignore_index=True).drop_duplicates(["date", "code"])
    for frame in (parent_features, parent_labels, universe):
        frame["code"] = frame["code"].astype(str).str.zfill(4)
    labels = pd.concat([parent_labels, universe], ignore_index=True).drop_duplicates(["date", "code"], keep="first")
    sessions = pd.DatetimeIndex([])
    for year in range(2017, 2026):
        sessions = sessions.union(pd.DatetimeIndex(pd.read_csv(yearly / f"sessions_{year}.csv")["date"]))
    # Labels were generated after the durable grid in a bounded yearly replay.
    episode_sets = {gap: cluster_rapid_episodes(universe, sessions, merge_gap_sessions=gap) for gap in (0, 1, 3)}
    selections = {
        "D93_8_PARENT_UNCAPPED": parent_features,
        "ARCHIVED_D32_D36_CLAUSE_REPLAY": _archived_clause_replay(parent_features),
        "CURRENT_R20_R2_D32STYLE_V1_EXACT": _current_rebuild(parent_features),
    }
    for config in REFINEMENT_GRID:
        selections[f"REFINE_{config['configuration']}_D36_{'ON' if config['d36_exclusion'] else 'OFF'}"] = _select_config(parent_features, config)
    metrics, labeled_streams = _evaluate_all(selections, labels, episode_sets)
    metrics = pd.DataFrame(metrics).sort_values(["precision", "episode_recall_gap0"], ascending=False, na_position="last").reset_index(drop=True)
    config_metrics = metrics.loc[metrics.selector.str.startswith("REFINE_")].copy()
    frontier = _frontier(config_metrics)
    detail_tables = _detail_tables(labeled_streams, labels, episode_sets)
    _persist(parent_features, labels, universe, selections, labeled_streams, metrics, config_metrics, frontier, detail_tables)
    summary = {
        "parent_candidates": int(len(parent_features)),
        "native_ca_positive_labels": int(len(universe)),
        "reference_metrics": metrics.loc[~metrics.selector.str.startswith("REFINE_")].to_dict(orient="records"),
        "frontier_rows": int(len(frontier)),
    }
    (OUTPUT_DIR / "run_summary.json").write_text(json.dumps(summary, ensure_ascii=True, indent=2, default=str) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=True, indent=2, default=str))


def _load_year(year: int) -> pd.DataFrame:
    archive = RUN_ONE_SOURCE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
    return load_nested_yearly_market_csv(archive, year)


def _next_head(year: int) -> pd.DataFrame:
    rows = _load_year(year)
    result = rows.sort_values(["code", "date"]).groupby("code", sort=False).head(10).copy()
    del rows
    return result


def _load_events() -> pd.DataFrame:
    paths = sorted((ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right").glob("*/*_ex_right_events.csv"))
    if not paths:
        raise FileNotFoundError("Rapid20 CA event reference files are unavailable")
    return pd.concat([pd.read_csv(path, dtype={"code": str}) for path in paths], ignore_index=True)


def _archived_clause_replay(parent: pd.DataFrame) -> pd.DataFrame:
    strong = parent.ret60.ge(0.542767555) & parent.vol5_20.ge(3.03436986)
    weak = parent.vol5_20.le(2.42846134) & parent.rs20.ge(0.59395282)
    result = parent.loc[(strong | weak) & ~d36_exclusion_mask(parent)].copy()
    result["entry_tier"] = "WEAK_IGNITION"
    result.loc[strong.loc[result.index], "entry_tier"] = "STRONG_IGNITION"
    return result


def _current_rebuild(parent: pd.DataFrame) -> pd.DataFrame:
    input_rows = parent[["date", "code", "ret60", "ret10", "vol20", "vol5_20", "rs20"]].copy()
    input_rows["decision_time_only"] = True
    result = generate_d32_style_entries(input_rows, {})
    result["date"] = pd.to_datetime(result["date"], errors="raise")
    return result


def _select_config(parent: pd.DataFrame, config: dict[str, object]) -> pd.DataFrame:
    strong = parent.ret60.ge(float(config["strong_ret60"])) & parent.vol5_20.ge(float(config["strong_vol5_20"]))
    weak = parent.vol5_20.le(float(config["weak_vol5_20"])) & parent.rs20.ge(float(config["weak_rs20"]))
    mask = strong | weak
    if bool(config["d36_exclusion"]):
        mask &= ~d36_exclusion_mask(parent)
    result = parent.loc[mask].copy()
    result["entry_tier"] = "WEAK_IGNITION"
    result.loc[strong.loc[result.index], "entry_tier"] = "STRONG_IGNITION"
    return result


def _evaluate_all(selections: dict[str, pd.DataFrame], labels: pd.DataFrame, episode_sets: dict[int, pd.DataFrame]) -> tuple[list[dict[str, object]], dict[str, pd.DataFrame]]:
    metrics: list[dict[str, object]] = []
    streams: dict[str, pd.DataFrame] = {}
    for name, selected in selections.items():
        metric, labeled = evaluate_selector(name, selected, labels, episode_sets[0])
        positive_keys = set(map(tuple, labeled.loc[labeled.positive, ["date", "code"]].itertuples(index=False, name=None)))
        for gap, episodes in episode_sets.items():
            hits = episode_hits(positive_keys, episodes)
            metric[f"episode_count_gap{gap}"] = int(len(episodes))
            metric[f"episodes_hit_gap{gap}"] = int(hits)
            metric[f"episode_recall_gap{gap}"] = float(hits / len(episodes)) if len(episodes) else float("nan")
            metric[f"duplicate_hit_multiplier_gap{gap}"] = float(metric["positive_count"] / hits) if hits else float("nan")
        metrics.append(metric)
        streams[name] = labeled
    return metrics, streams


def _frontier(metrics: pd.DataFrame) -> pd.DataFrame:
    required = metrics.loc[
        metrics.ca_admissible_candidate_count.ge(100)
        & metrics.positive_count.ge(10)
        & metrics.unique_positive_codes.ge(5)
        & metrics.years_with_positive.ge(3)
    ].copy()
    if required.empty:
        return required.assign(frontier=False)
    # A row is retained when no other row has at least as much precision and
    # episode coverage while using no more candidates and no greater positive-code concentration.
    retained = []
    for row in required.itertuples(index=False):
        dominated = required.loc[
            required.precision.ge(row.precision)
            & required.episode_recall_gap0.ge(row.episode_recall_gap0)
            & required.ca_admissible_candidate_count.le(row.ca_admissible_candidate_count)
            & required.positive_code_share_max.le(row.positive_code_share_max)
            & ((required.precision.gt(row.precision)) | (required.episode_recall_gap0.gt(row.episode_recall_gap0)) | (required.ca_admissible_candidate_count.lt(row.ca_admissible_candidate_count)) | (required.positive_code_share_max.lt(row.positive_code_share_max)))
        ]
        retained.append(dominated.empty)
    return required.loc[retained].assign(frontier=True).sort_values(["precision", "episode_recall_gap0"], ascending=False)


def _detail_tables(streams: dict[str, pd.DataFrame], labels: pd.DataFrame, episode_sets: dict[int, pd.DataFrame]) -> dict[str, pd.DataFrame]:
    yearly = []
    daily = []
    concentration = []
    episode_rows = []
    positive_sets: dict[str, set[tuple[object, object]]] = {}
    for name, frame in streams.items():
        admitted = frame.loc[frame.ca_admissible].copy()
        positive = frame.loc[frame.positive].copy()
        positive_sets[name] = set(map(tuple, positive[["date", "code"]].itertuples(index=False, name=None)))
        yearly.append(admitted.assign(selector=name, year=admitted.date.dt.year).groupby(["selector", "year"], as_index=False).agg(ca_admissible_candidates=("code", "size"), positives=("positive", "sum"), unique_codes=("code", "nunique")))
        daily.append(admitted.assign(selector=name).groupby(["selector", "date"], as_index=False).size().rename(columns={"size": "ca_admissible_candidates"}))
        concentration.append(positive.assign(selector=name).groupby(["selector", "code"], as_index=False).size().rename(columns={"size": "positive_count"}))
        for gap, episodes in episode_sets.items():
            hits = episode_hits(positive_sets[name], episodes)
            episode_rows.append({"selector": name, "merge_gap_sessions": gap, "global_episode_count": len(episodes), "episodes_hit": hits, "episode_recall": hits / len(episodes) if len(episodes) else float("nan"), "duplicate_hit_multiplier": len(positive) / hits if hits else float("nan")})
    overlap = []
    for left, right in combinations(streams, 2):
        shared = positive_sets[left] & positive_sets[right]
        overlap.append({"left_selector": left, "right_selector": right, "left_positive_count": len(positive_sets[left]), "right_positive_count": len(positive_sets[right]), "shared_positive_count": len(shared), "left_incremental_positive_count": len(positive_sets[left] - positive_sets[right]), "right_incremental_positive_count": len(positive_sets[right] - positive_sets[left])})
    return {
        "yearly_density": pd.concat(yearly, ignore_index=True),
        "candidate_day_distribution": pd.concat(daily, ignore_index=True),
        "positive_concentration": pd.concat(concentration, ignore_index=True),
        "episode_diagnostics": pd.DataFrame(episode_rows),
        "positive_overlap": pd.DataFrame(overlap),
    }


def _persist(parent: pd.DataFrame, labels: pd.DataFrame, universe: pd.DataFrame, selections: dict[str, pd.DataFrame], streams: dict[str, pd.DataFrame], metrics: pd.DataFrame, config_metrics: pd.DataFrame, frontier: pd.DataFrame, detail_tables: dict[str, pd.DataFrame]) -> None:
    parent.to_csv(OUTPUT_DIR / "d93_8_parent_candidates_uncapped.csv.gz", index=False, compression="gzip")
    universe.to_csv(OUTPUT_DIR / "native_ca_positive_label_universe_2017_2025.csv.gz", index=False, compression="gzip")
    labels.to_csv(OUTPUT_DIR / "native_label_evaluation_lookup.csv.gz", index=False, compression="gzip")
    selected_rows = []
    for name, frame in selections.items():
        selected_rows.append(frame.assign(selector=name)[["selector", "date", "code"]].drop_duplicates())
    pd.concat(selected_rows, ignore_index=True).to_csv(OUTPUT_DIR / "selector_candidate_streams.csv.gz", index=False, compression="gzip")
    labeled_rows = []
    for name, frame in streams.items():
        labeled_rows.append(frame.assign(selector=name)[["selector", "date", "code", "ca_admissible", "positive", "first30_session"]])
    pd.concat(labeled_rows, ignore_index=True).to_csv(OUTPUT_DIR / "selector_labeled_streams.csv.gz", index=False, compression="gzip")
    metrics.to_csv(OUTPUT_DIR / "selector_comparison.csv", index=False)
    config_metrics.to_csv(OUTPUT_DIR / "refinement_configuration_results.csv", index=False)
    frontier.to_csv(OUTPUT_DIR / "multiobjective_frontier.csv", index=False)
    for name, table in detail_tables.items():
        table.to_csv(OUTPUT_DIR / f"{name}.csv", index=False)


if __name__ == "__main__":
    main()
