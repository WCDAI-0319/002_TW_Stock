"""Materialize the read-only JOB81R alpha-strength audit from frozen JOB76--JOB80 evidence."""

from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.job1.job81r_alpha_strength import alpha_metrics, canonical_cross_lane_rows, positive_universe_metrics, window_links
from CODE.job1.run_job78r_tier_contract import _load_m50
from CODE.monster50.d31_d36_research_protocol import apply_ca_censoring_to_frozen_paths


M50 = ROOT / "DATA" / "derived" / "monster50_job1" / "job76r_d20_inspired_refinement_20260915"
RAPID = ROOT / "DATA" / "derived" / "rapid20_job1" / "job77r_select_entry_20260915"
CA = ROOT / "DATA" / "derived" / "monster50_job1" / "ca_accounting_closure_20260910" / "event_terms_affected_paths_2017_2025.csv"
JOB78 = ROOT / "DATA" / "derived" / "job1_select_entry" / "job78r_tier_contract_20260915"
JOB80 = ROOT / "DATA" / "derived" / "job1_final" / "job80r_final_research_contract_20260915"
OUT = ROOT / "DATA" / "derived" / "job1_alpha_audit" / "job81r_alpha_strength_audit_20260916"

M50_SELECTORS = {"RADAR": "B_PARENT_REFERENCE", "CORE": "B_SOFT_W0.5_S3.50"}
RAPID_SELECTORS = {
    "RADAR": "D93_8_PARENT_UNCAPPED",
    "CORE": "REFINE_S_R0.450_V2.500_D36_ON",
    "HIGH_PRECISION": "REFINE_W_V2.100_R0.750_D36_ON",
}


def _sealed(frame: pd.DataFrame, date_col: str = "date") -> pd.DataFrame:
    result = frame.copy()
    result[date_col] = pd.to_datetime(result[date_col], errors="raise")
    if result[date_col].dt.year.gt(2025).any():
        raise ValueError("JOB81R source includes sealed 2026-or-later rows")
    result["code"] = result["code"].astype(str).str.zfill(4)
    return result


def _m50_mother() -> pd.DataFrame:
    labels = pd.read_csv(
        M50 / "selected_labels.csv.zip",
        dtype={"code": str},
        parse_dates=["date", "entry_date", "horizon_end"],
        usecols=["date", "code", "entry_date", "horizon_end", "label_hit_50pct", "label_window_complete"],
    )
    labels = _sealed(labels)
    labels = labels.loc[labels.label_window_complete.fillna(False).astype(bool)].copy()
    events = pd.read_csv(CA, dtype={"code": str}, parse_dates=["event_date"])
    paths = labels[["date", "code", "entry_date", "horizon_end"]].rename(columns={"date": "signal_date"})
    membership = labels[["date", "code"]].assign(entry_tier="MOTHER_EVALUABLE")
    admissible = apply_ca_censoring_to_frozen_paths(membership, paths, events)["admissible"]
    result = labels.merge(admissible[["date", "code"]], on=["date", "code"], how="inner", validate="one_to_one")
    return result.assign(positive=result.label_hit_50pct.fillna(False).astype(bool))[["date", "code", "positive"]]


def _m50_selected() -> dict[str, pd.DataFrame]:
    raw = _load_m50()
    result = {}
    for tier, frame in raw.items():
        clean = _sealed(frame)
        result[tier] = clean.loc[clean.ca_admissible.fillna(False).astype(bool), ["date", "code", "positive"]].copy()
    return result


def _rapid_frames() -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    universe = pd.read_csv(
        RAPID / "native_ca_positive_label_universe_2017_2025.csv.gz",
        dtype={"code": str},
        parse_dates=["date"],
    )
    universe = _sealed(universe)
    universe = universe.loc[universe.ca_quarantine_clean.fillna(False).astype(bool) & universe.native_label_eligible.fillna(False).astype(bool) & universe.label_hit_30pct_10bd.fillna(False).astype(bool)]
    positive_universe = universe[["date", "code"]].copy()
    streams = pd.read_csv(RAPID / "selector_labeled_streams.csv.gz", dtype={"code": str}, parse_dates=["date"])
    streams = _sealed(streams)
    selected = {}
    for tier, selector in RAPID_SELECTORS.items():
        rows = streams.loc[streams.selector.eq(selector) & streams.ca_admissible.fillna(False).astype(bool), ["date", "code", "positive"]].copy()
        if rows.empty:
            raise ValueError(f"frozen Rapid selector missing or empty: {selector}")
        selected[tier] = rows
    return positive_universe, selected


def _metric_row(lane: str, tier: str, selected: pd.DataFrame, denominator: pd.DataFrame, denominator_id: str, comparability: str) -> dict[str, object]:
    row = alpha_metrics(selected, denominator, comparison_id=f"{lane}_{tier}_VS_{denominator_id}")
    row.update({"lane": lane, "tier": tier, "denominator_id": denominator_id, "comparability": comparability})
    return row


def _yearly_rows(lane: str, tier: str, selected: pd.DataFrame, denominator: pd.DataFrame, denominator_id: str) -> list[dict[str, object]]:
    rows = []
    for year in sorted(set(denominator.date.dt.year)):
        base = denominator.loc[denominator.date.dt.year.eq(year)]
        chosen = selected.loc[selected.date.dt.year.eq(year)]
        metrics = _metric_row(lane, tier, chosen, base, denominator_id, "EXACT_SAME_NATIVE_LABEL_CA_EVALUABLE_UNIVERSE")
        metrics["year"] = int(year)
        rows.append(metrics)
    return rows


def _positive_universe_yearly_rows(selected: pd.DataFrame, positive_universe: pd.DataFrame) -> list[dict[str, object]]:
    rows = []
    for year in sorted(set(positive_universe.date.dt.year)):
        chosen = selected.loc[selected.date.dt.year.eq(year)]
        row = positive_universe_metrics(chosen, positive_universe_count=int(positive_universe.date.dt.year.eq(year).sum()), comparison_id="RAPID20_RADAR_VS_POSITIVE_UNIVERSE")
        row.update({"lane": "RAPID20", "tier": "RADAR", "denominator_id": "RAPID_POSITIVE_LABEL_UNIVERSE", "comparability": "POSITIVE_UNIVERSE_ONLY_GLOBAL_NEGATIVES_NOT_MATERIALIZED", "year": int(year)})
        rows.append(row)
    return rows


def _concentration(lane: str, tier: str, frame: pd.DataFrame) -> pd.DataFrame:
    hits = frame.loc[frame.positive].copy()
    if hits.empty:
        return pd.DataFrame(columns=["lane", "tier", "dimension", "value", "positive_count", "positive_share"])
    total = len(hits)
    by_code = hits.groupby("code", as_index=False).size().rename(columns={"size": "positive_count", "code": "value"})
    by_code["dimension"] = "code"
    by_year = hits.assign(value=hits.date.dt.year.astype(str)).groupby("value", as_index=False).size().rename(columns={"size": "positive_count"})
    by_year["dimension"] = "year"
    result = pd.concat([by_code, by_year], ignore_index=True)
    result["positive_share"] = result.positive_count / total
    result["lane"] = lane
    result["tier"] = tier
    return result[["lane", "tier", "dimension", "value", "positive_count", "positive_share"]].sort_values(["lane", "tier", "dimension", "positive_count", "value"], ascending=[True, True, True, False, True], ignore_index=True)


def _sessions() -> pd.DatetimeIndex:
    values = pd.DatetimeIndex([])
    for path in sorted((RAPID / "yearly").glob("sessions_*.csv")):
        values = values.union(pd.DatetimeIndex(pd.read_csv(path, parse_dates=["date"])["date"]))
    if not len(values):
        raise ValueError("Rapid frozen session calendar is empty")
    return values


def _cross_lane(m50: dict[str, pd.DataFrame], rapid: dict[str, pd.DataFrame]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Keep aggregate weighting canonical to JOB78; derive annual diagnostics from raw memberships."""
    canonical = canonical_cross_lane_rows(pd.read_csv(JOB78 / "cross_lane_resonance.csv"))
    raw_m50 = _load_m50()
    streams = _sealed(pd.read_csv(RAPID / "selector_labeled_streams.csv.gz", dtype={"code": str}, parse_dates=["date"]))
    raw_rapid = {
        tier: streams.loc[streams.selector.eq(selector), ["date", "code", "ca_admissible", "positive"]].copy()
        for tier, selector in RAPID_SELECTORS.items()
    }
    pairings = [
        ("M50_CORE_X_RAPID_RADAR", "CORE", "RADAR"),
        ("M50_CORE_X_RAPID_CORE", "CORE", "CORE"),
        ("M50_CORE_X_RAPID_HIGH_PRECISION", "CORE", "HIGH_PRECISION"),
        ("M50_RADAR_X_RAPID_HIGH_PRECISION", "RADAR", "HIGH_PRECISION"),
    ]
    yearly = []
    sessions = _sessions()
    for name, m_tier, r_tier in pairings:
        m_base = raw_m50[m_tier]
        r_base = raw_rapid[r_tier]
        for window in (0, 1, 3):
            links = window_links(m_base, r_base, sessions, window_sessions=window)
            for side, precision_col, standalone in (
                ("MONSTER50", "left_date", m_base.loc[m_base.ca_admissible, "positive"].mean()),
                ("RAPID20", "right_date", r_base.loc[r_base.ca_admissible, "positive"].mean()),
            ):
                raw = m_base if side == "MONSTER50" else r_base
                for year, subset in links.groupby(links.left_date.dt.year):
                    keys = subset[[precision_col, "code"]].rename(columns={precision_col: "date"}).drop_duplicates()
                    participating = keys.merge(raw[["date", "code", "ca_admissible", "positive"]], on=["date", "code"], how="left", validate="one_to_one")
                    admitted = participating.loc[participating.ca_admissible.fillna(False).astype(bool)]
                    year_precision = admitted.positive.mean() if len(admitted) else float("nan")
                    yearly.append({
                        "pairing": name, "window_sessions": window, "outcome_lane": side, "year": int(year),
                        "link_count": len(subset), "distinct_codes": subset.code.nunique(),
                        "co_signal_precision": year_precision, "standalone_precision": standalone,
                        "absolute_lift": year_precision - standalone,
                        "relative_lift": year_precision / standalone if standalone else float("nan"),
                        "comparability": "CONDITIONALLY_COMPARABLE_NATIVE_LABELS_REPORTED_SEPARATELY",
                    })
    return canonical, pd.DataFrame(yearly)


def _simple_baselines(metrics: pd.DataFrame) -> pd.DataFrame:
    m50_refs = pd.read_csv(M50 / "comparison_with_job74_references.csv")
    m50_refs = m50_refs.rename(columns={"hit_rate": "precision", "ca_admissible_count": "selected_count", "positive_count": "selected_positive_count"})
    m50_refs["lane"] = "MONSTER50"
    m50_refs["comparison_type"] = "EXISTING_JOB74_JOB76_REFERENCE"
    rapid = pd.read_csv(RAPID / "selector_comparison.csv")
    rapid = rapid.loc[rapid.selector.isin([*RAPID_SELECTORS.values(), "ARCHIVED_D32_D36_CLAUSE_REPLAY", "CURRENT_R20_R2_D32STYLE_V1_EXACT"])]
    rapid = rapid.rename(columns={"selector": "selector_id", "ca_admissible_candidate_count": "selected_count", "positive_count": "selected_positive_count"})
    rapid["lane"] = "RAPID20"
    rapid["comparison_type"] = "EXISTING_JOB77_ARCHIVED_CURRENT_REFERENCE"
    fields = ["lane", "comparison_type", "selector_id", "selected_count", "selected_positive_count", "precision", "date_code_recall", "source"]
    m50_refs["source"] = m50_refs.source.fillna("JOB76R comparison_with_job74_references")
    rapid["source"] = "JOB77R selector_comparison"
    return pd.concat([m50_refs.reindex(columns=fields), rapid.reindex(columns=fields)], ignore_index=True)


def _trade_context() -> pd.DataFrame:
    ledger = pd.read_csv(JOB80 / "retained_policy_trade_ledger.csv.gz", parse_dates=["signal_date", "entry_date", "exit_date"], dtype={"code": str})
    ledger = _sealed(ledger, "signal_date")
    return ledger.groupby(["lane", "tier", "selector_id", "policy_id"], as_index=False).agg(
        trade_count=("realized_return", "size"), mean_realized_return=("realized_return", "mean"),
        median_realized_return=("realized_return", "median"), win_rate=("realized_return", lambda x: (x > 0).mean()),
        mean_holding_sessions=("holding_sessions", "mean"), mean_mfe=("MFE", "mean"), mean_mae=("MAE", "mean"),
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    mother_m50 = _m50_mother()
    m50 = _m50_selected()
    rapid_positive_universe, rapid = _rapid_frames()
    metric_rows = [
        _metric_row("MONSTER50", "RADAR", m50["RADAR"], mother_m50, "M50_MOTHER_EVALUABLE", "EXACT_SAME_LABEL_CA_EVALUABLE_UNIVERSE"),
        _metric_row("MONSTER50", "CORE", m50["CORE"], m50["RADAR"], "M50_RADAR_PARENT", "EXACT_NESTED_PARENT_CA_LABEL_UNIVERSE"),
        {**positive_universe_metrics(rapid["RADAR"], positive_universe_count=len(rapid_positive_universe), comparison_id="RAPID20_RADAR_VS_POSITIVE_UNIVERSE"), "lane": "RAPID20", "tier": "RADAR", "denominator_id": "RAPID_POSITIVE_LABEL_UNIVERSE", "comparability": "POSITIVE_UNIVERSE_ONLY_GLOBAL_NEGATIVES_NOT_MATERIALIZED"},
        _metric_row("RAPID20", "CORE", rapid["CORE"], rapid["RADAR"], "RAPID_RADAR_PARENT", "EXACT_NESTED_PARENT_CA_LABEL_UNIVERSE"),
        _metric_row("RAPID20", "HIGH_PRECISION", rapid["HIGH_PRECISION"], rapid["CORE"], "RAPID_CORE_PARENT", "EXACT_NESTED_PARENT_CA_LABEL_UNIVERSE"),
    ]
    metrics = pd.DataFrame(metric_rows)
    yearly = pd.DataFrame(
        _yearly_rows("MONSTER50", "RADAR", m50["RADAR"], mother_m50, "M50_MOTHER_EVALUABLE")
        + _yearly_rows("MONSTER50", "CORE", m50["CORE"], m50["RADAR"], "M50_RADAR_PARENT")
        + _positive_universe_yearly_rows(rapid["RADAR"], rapid_positive_universe)
        + _yearly_rows("RAPID20", "CORE", rapid["CORE"], rapid["RADAR"], "RAPID_RADAR_PARENT")
        + _yearly_rows("RAPID20", "HIGH_PRECISION", rapid["HIGH_PRECISION"], rapid["CORE"], "RAPID_CORE_PARENT")
    )
    denominator_map = pd.DataFrame([
        {"denominator_id": "M50_MOTHER_EVALUABLE", "lane": "MONSTER50", "count": len(mother_m50), "positive_count": int(mother_m50.positive.sum()), "native_label": "+50%/20BD", "ca_rule": "JOB76 frozen CA admissibility", "comparability": "EXACT"},
        {"denominator_id": "M50_RADAR_PARENT", "lane": "MONSTER50", "count": len(m50["RADAR"]), "positive_count": int(m50["RADAR"].positive.sum()), "native_label": "+50%/20BD", "ca_rule": "JOB76 frozen CA admissibility", "comparability": "EXACT_NESTED_PARENT"},
        {"denominator_id": "RAPID_POSITIVE_LABEL_UNIVERSE", "lane": "RAPID20", "count": len(rapid_positive_universe), "positive_count": len(rapid_positive_universe), "native_label": "+30%/10BD", "ca_rule": "JOB77 CA-clean native positive universe", "comparability": "POSITIVE_ONLY_GLOBAL_NEGATIVES_NOT_MATERIALIZED"},
        {"denominator_id": "RAPID_RADAR_PARENT", "lane": "RAPID20", "count": len(rapid["RADAR"]), "positive_count": int(rapid["RADAR"].positive.sum()), "native_label": "+30%/10BD", "ca_rule": "JOB77 frozen CA admissibility", "comparability": "EXACT_NESTED_PARENT"},
        {"denominator_id": "RAPID_CORE_PARENT", "lane": "RAPID20", "count": len(rapid["CORE"]), "positive_count": int(rapid["CORE"].positive.sum()), "native_label": "+30%/10BD", "ca_rule": "JOB77 frozen CA admissibility", "comparability": "EXACT_NESTED_PARENT"},
    ])
    cross, cross_yearly = _cross_lane(m50, rapid)
    concentration = pd.concat([_concentration("MONSTER50", tier, frame) for tier, frame in m50.items()] + [_concentration("RAPID20", tier, frame) for tier, frame in rapid.items()], ignore_index=True)
    denominator_map.to_csv(OUT / "denominator_map.csv", index=False)
    metrics.to_csv(OUT / "alpha_strength_metrics.csv", index=False)
    yearly.to_csv(OUT / "yearly_alpha_stability.csv", index=False)
    _simple_baselines(metrics).to_csv(OUT / "simple_baseline_comparison.csv", index=False)
    cross.to_csv(OUT / "cross_lane_incremental_information.csv", index=False)
    cross_yearly.to_csv(OUT / "cross_lane_yearly_alpha_stability.csv", index=False)
    _trade_context().to_csv(OUT / "trade_return_context.csv", index=False)
    concentration.to_csv(OUT / "positive_concentration.csv", index=False)
    pd.DataFrame([
        {"artifact": "m50_frozen_membership_and_labels", "path": str(M50.relative_to(ROOT)), "role": "JOB76 frozen +50%/20BD M50 tiers"},
        {"artifact": "rapid_frozen_membership_and_native_universe", "path": str(RAPID.relative_to(ROOT)), "role": "JOB77 frozen +30%/10BD Rapid tiers"},
        {"artifact": "job78_resonance_reference", "path": str(JOB78.relative_to(ROOT)), "role": "cross-lane pairing and window authority"},
        {"artifact": "job80_retained_ledger", "path": str(JOB80.relative_to(ROOT)), "role": "descriptive realized-return context only"},
    ]).to_csv(OUT / "source_manifest.csv", index=False)
    print(metrics.to_string(index=False))
    print(cross.to_string(index=False))


if __name__ == "__main__":
    main()
