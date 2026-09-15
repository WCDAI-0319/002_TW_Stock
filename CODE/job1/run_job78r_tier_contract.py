"""Materialize JOB78R's frozen tier contract and cross-lane diagnostic."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.job1.job78r_tier_contract import build_tier_contract, resonance_links, within_lane_incremental
from CODE.monster50.d31_d36_research_protocol import apply_ca_censoring_to_frozen_paths


M50 = ROOT / "DATA" / "derived" / "monster50_job1" / "job76r_d20_inspired_refinement_20260915"
RAPID = ROOT / "DATA" / "derived" / "rapid20_job1" / "job77r_select_entry_20260915"
CA = ROOT / "DATA" / "derived" / "monster50_job1" / "ca_accounting_closure_20260910" / "event_terms_affected_paths_2017_2025.csv"
OUT = ROOT / "DATA" / "derived" / "job1_select_entry" / "job78r_tier_contract_20260915"

M50_IDS = {"RADAR": "B_PARENT_REFERENCE", "CORE": "B_SOFT_W0.5_S3.50"}
RAPID_IDS = {
    "RADAR": "D93_8_PARENT_UNCAPPED",
    "CORE": "REFINE_S_R0.450_V2.500_D36_ON",
    "HIGH_PRECISION": "REFINE_W_V2.100_R0.750_D36_ON",
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    m50 = _load_m50()
    rapid = _load_rapid()
    contract = _decorate_contract(build_tier_contract(), m50, rapid)
    within = _within_lane(m50, rapid, contract)
    resonance, resonance_yearly, resonance_concentration = _resonance(m50, rapid)
    contract.to_csv(OUT / "two_lane_tier_contract.csv", index=False)
    within.to_csv(OUT / "within_lane_incremental_value.csv", index=False)
    resonance.to_csv(OUT / "cross_lane_resonance.csv", index=False)
    resonance_yearly.to_csv(OUT / "cross_lane_resonance_yearly.csv", index=False)
    resonance_concentration.to_csv(OUT / "cross_lane_resonance_concentration.csv", index=False)
    pd.DataFrame([
        {"artifact": "monster50_candidate_streams", "path": str(M50 / "candidate_streams.csv.zip"), "pit_status": "PIT_PROXY_RESEARCH_ONLY"},
        {"artifact": "rapid20_selector_streams", "path": str(RAPID / "selector_labeled_streams.csv.gz"), "pit_status": "PIT_PROXY_RESEARCH_ONLY"},
        {"artifact": "ca_event_terms", "path": str(CA), "pit_status": "PIT_PROXY_RESEARCH_ONLY"},
    ]).to_csv(OUT / "source_manifest.csv", index=False)
    print(contract[["lane", "tier", "selector_id", "role", "ca_admissible_count", "positive_count", "precision"]].to_string(index=False))
    print(resonance.to_string(index=False))


def _load_m50() -> dict[str, pd.DataFrame]:
    wanted = set(M50_IDS.values())
    chunks = []
    for chunk in pd.read_csv(M50 / "candidate_streams.csv.zip", dtype={"code": str}, parse_dates=["date"], chunksize=200_000):
        selected = chunk.loc[chunk.selector_id.isin(wanted)]
        if not selected.empty:
            chunks.append(selected)
    candidates = pd.concat(chunks, ignore_index=True)
    labels = pd.read_csv(M50 / "selected_labels.csv.zip", dtype={"code": str}, parse_dates=["date", "entry_date", "horizon_end"])
    events = pd.read_csv(CA, dtype={"code": str}, parse_dates=["event_date"])
    result: dict[str, pd.DataFrame] = {}
    for tier, selector_id in M50_IDS.items():
        rows = candidates.loc[candidates.selector_id.eq(selector_id)].drop_duplicates(["date", "code"])
        complete = rows.merge(labels, on=["date", "code"], how="inner", validate="one_to_one")
        paths = complete[["date", "code", "entry_date", "horizon_end"]].rename(columns={"date": "signal_date"})
        admissible = apply_ca_censoring_to_frozen_paths(complete[["date", "code", "entry_tier"]], paths, events)["admissible"]
        frame = rows[["date", "code"]].merge(admissible[["date", "code"]], on=["date", "code"], how="left", indicator=True)
        frame["ca_admissible"] = frame.pop("_merge").eq("both")
        frame = frame.merge(labels[["date", "code", "label_hit_50pct"]], on=["date", "code"], how="left", validate="one_to_one")
        frame["positive"] = frame.ca_admissible & frame.label_hit_50pct.fillna(False).astype(bool)
        result[tier] = frame.drop(columns=["label_hit_50pct"])
    return result


def _load_rapid() -> dict[str, pd.DataFrame]:
    labels = pd.read_csv(RAPID / "selector_labeled_streams.csv.gz", dtype={"code": str}, parse_dates=["date"])
    return {
        tier: labels.loc[labels.selector.eq(selector_id), ["date", "code", "ca_admissible", "positive"]].copy()
        for tier, selector_id in RAPID_IDS.items()
    }


def _decorate_contract(contract: pd.DataFrame, m50: dict[str, pd.DataFrame], rapid: dict[str, pd.DataFrame]) -> pd.DataFrame:
    m50_metrics = pd.read_csv(M50 / "configuration_metrics.csv").set_index("selector_id")
    m50_episodes = pd.read_csv(M50 / "episode_metrics.csv").query("merge_gap_sessions == 1").set_index("selector_id")
    rapid_metrics = pd.read_csv(RAPID / "selector_comparison.csv").set_index("selector")
    rows = []
    for item in contract.to_dict(orient="records"):
        if item["lane"] == "MONSTER50" and item["tier"] != "HIGH_PRECISION":
            selector = item["selector_id"]
            metric = m50_metrics.loc[selector]
            episode = m50_episodes.loc[selector]
            frame = m50[item["tier"]]
            values = _stream_values(frame)
            item.update({**values, "date_code_recall": metric.date_code_recall, "episode_definition": "gap_1_monster_episode", "episode_recall": episode.episode_recall, "positive_codes": metric.unique_positive_codes, "year_support": int(frame.loc[frame.positive, "date"].dt.year.nunique()), "concentration_caveat": "M50 research proxy; concentration retained in JOB76R positive_concentration.csv", "nested_in_parent": item["tier"] == "CORE"})
        elif item["lane"] == "RAPID20":
            selector = RAPID_IDS[item["tier"]]
            metric = rapid_metrics.loc[selector]
            frame = rapid[item["tier"]]
            values = _stream_values(frame)
            item.update({**values, "date_code_recall": metric.date_code_recall, "episode_definition": "gap_0_rapid_episode", "episode_recall": metric.episode_recall_gap0, "positive_codes": metric.unique_positive_codes, "year_support": metric.years_with_positive, "concentration_caveat": f"max positive-code share {float(metric.positive_code_share_max):.2%}", "nested_in_parent": item["tier"] != "RADAR"})
        else:
            item.update({"candidate_count": pd.NA, "ca_admissible_count": pd.NA, "positive_count": pd.NA, "precision": pd.NA, "date_code_recall": pd.NA, "episode_definition": "gap_1_monster_episode", "episode_recall": pd.NA, "positive_codes": pd.NA, "year_support": pd.NA, "concentration_caveat": "No uncapped reproducible semantic tier; capped diagnostic is not promoted.", "nested_in_parent": pd.NA})
        rows.append(item)
    return pd.DataFrame(rows)


def _stream_values(frame: pd.DataFrame) -> dict[str, object]:
    admissible = frame.loc[frame.ca_admissible]
    positive = frame.loc[frame.positive]
    return {"candidate_count": int(len(frame)), "ca_admissible_count": int(len(admissible)), "positive_count": int(len(positive)), "precision": len(positive) / len(admissible) if len(admissible) else pd.NA}


def _within_lane(m50: dict[str, pd.DataFrame], rapid: dict[str, pd.DataFrame], contract: pd.DataFrame) -> pd.DataFrame:
    rows = [within_lane_incremental("MONSTER50", "RADAR", m50["RADAR"], "CORE", m50["CORE"]), within_lane_incremental("RAPID20", "RADAR", rapid["RADAR"], "CORE", rapid["CORE"]), within_lane_incremental("RAPID20", "CORE", rapid["CORE"], "HIGH_PRECISION", rapid["HIGH_PRECISION"])]
    result = pd.DataFrame(rows)
    lookup = contract.set_index(["lane", "tier"])
    for index, row in result.iterrows():
        from_row = lookup.loc[(row.lane, row.from_tier)]
        to_row = lookup.loc[(row.lane, row.to_tier)]
        result.loc[index, "from_precision"] = from_row.precision
        result.loc[index, "to_precision"] = to_row.precision
        result.loc[index, "precision_gain"] = to_row.precision - from_row.precision
        result.loc[index, "from_episode_recall"] = from_row.episode_recall
        result.loc[index, "to_episode_recall"] = to_row.episode_recall
        result.loc[index, "episode_recall_change"] = to_row.episode_recall - from_row.episode_recall
    return result


def _resonance(m50: dict[str, pd.DataFrame], rapid: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    sessions = pd.DatetimeIndex([])
    for path in sorted((RAPID / "yearly").glob("sessions_*.csv")):
        sessions = sessions.union(pd.DatetimeIndex(pd.read_csv(path)["date"]))
    pairings = [("M50_CORE_X_RAPID_RADAR", "CORE", "RADAR"), ("M50_CORE_X_RAPID_CORE", "CORE", "CORE"), ("M50_CORE_X_RAPID_HIGH_PRECISION", "CORE", "HIGH_PRECISION"), ("M50_RADAR_X_RAPID_HIGH_PRECISION", "RADAR", "HIGH_PRECISION")]
    summaries, yearly, concentration = [], [], []
    for name, m50_tier, rapid_tier in pairings:
        for window in (0, 1, 3):
            links = resonance_links(m50[m50_tier], rapid[rapid_tier], sessions, window_sessions=window)
            m_keys = links[["left_date", "code"]].rename(columns={"left_date": "date"}).drop_duplicates()
            r_keys = links[["right_date", "code"]].rename(columns={"right_date": "date"}).drop_duplicates()
            m_part = m_keys.merge(m50[m50_tier], on=["date", "code"], how="left", validate="one_to_one")
            r_part = r_keys.merge(rapid[rapid_tier], on=["date", "code"], how="left", validate="one_to_one")
            m_adm = m_part.loc[m_part.ca_admissible]
            r_adm = r_part.loc[r_part.ca_admissible]
            summaries.append({"pairing": name, "window_sessions": window, "link_count": len(links), "m50_participating_candidates": len(m_part), "rapid_participating_candidates": len(r_part), "distinct_codes": links.code.nunique(), "m50_native_precision": m_adm.positive.mean() if len(m_adm) else pd.NA, "rapid_native_precision": r_adm.positive.mean() if len(r_adm) else pd.NA, "m50_standalone_precision": m50[m50_tier].loc[m50[m50_tier].ca_admissible, "positive"].mean(), "rapid_standalone_precision": rapid[rapid_tier].loc[rapid[rapid_tier].ca_admissible, "positive"].mean()})
            yearly.append(links.assign(pairing=name, window_sessions=window, year=links.left_date.dt.year).groupby(["pairing", "window_sessions", "year"], as_index=False).agg(link_count=("code", "size"), distinct_codes=("code", "nunique")))
            concentration.append(links.assign(pairing=name, window_sessions=window).groupby(["pairing", "window_sessions", "code"], as_index=False).size().rename(columns={"size": "link_count"}))
    return pd.DataFrame(summaries), pd.concat(yearly, ignore_index=True), pd.concat(concentration, ignore_index=True)


if __name__ == "__main__":
    main()
