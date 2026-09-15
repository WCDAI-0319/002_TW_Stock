"""Frozen, outcome-independent JOB73R M50-A/B/C candidate generation only."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd


RESEARCH_OUTPUT_LABEL = (
    "RESEARCH_ONLY — PIT_PROXY_RESEARCH_ONLY — CA_CENSORED — "
    "OUTCOME_INDEPENDENT_CANDIDATE_STREAM"
)
SOURCE_PIT_STATUS = "PIT_PROXY_RESEARCH_ONLY"
REQUIRED_COLUMNS = {
    "date", "code", "industry_rs20", "stock_vs_ind20", "vol20", "ret60",
    "vol5_20", "ret20", "decision_time_only",
}
SUPPORTED_CHALLENGERS = {"M50-A", "M50-B", "M50-C"}
DISPATCH_FROZEN_SHAS = {
    "M50-A": "1c58851aad7cc1596e02e1b7e0390dde294cbf22eca2ab925fb9c91e4cc7959c",
    "M50-B": "56bad2aec2b24146f32f26941e602f6710b6f4f264baac9045ef954fd957df69",
    "M50-C": "fc408ac11c5167fe130839593cc704fef8aaaf0ccbb876778f2670ab03cde1b5",
}
PERCENTILE_FEATURES = ("industry_rs20", "stock_vs_ind20", "ret60", "ret20", "vol20")


def generate_frozen_challenger_candidates(
    snapshot: pd.DataFrame, frozen_manifest: dict[str, object]
) -> pd.DataFrame:
    """Generate one frozen challenger stream without labels or CA-censor state.

    The manifest supplies only immutable identity/provenance.  Formula dispatch
    is limited to the three JOB73R contracts; no caller-supplied formula,
    threshold, feature set, or cap is accepted.
    """
    challenger, protocol_id, protocol_sha256 = _validate_manifest(frozen_manifest)
    _validate_snapshot(snapshot)
    rows = snapshot.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    rows = rows.sort_values(["date", "code"], ignore_index=True)
    rows = _attach_history(rows)
    if challenger == "M50-B":
        rows = _attach_prior_quantiles(rows, {
            "industry_rs20": (0.50,), "stock_vs_ind20": (0.50,),
            "ret60": (0.50,), "ret20": (0.50,), "vol5_20": (0.50,),
        })
    elif challenger == "M50-C":
        rows = _attach_prior_quantiles(rows, {field: (0.25, 0.50, 0.75) for field in PERCENTILE_FEATURES})
    rows = _attach_prior_percentiles(rows)
    eligible = rows["_history_rows"].ge(252) & rows["_history_sessions"].ge(252)

    if challenger == "M50-A":
        selected = _m50_a(rows, eligible)
    elif challenger == "M50-B":
        selected = _m50_b(rows, eligible)
    else:
        selected = _m50_c(rows, eligible)

    if selected.empty:
        return _empty_output()
    selected["protocol_id"] = protocol_id
    selected["protocol_sha256"] = protocol_sha256
    selected["decision_time_only"] = True
    selected["source_pit_status"] = SOURCE_PIT_STATUS
    selected["research_output_label"] = RESEARCH_OUTPUT_LABEL
    return selected.loc[:, [
        "date", "code", "protocol_id", "protocol_sha256", "entry_tier",
        "candidate_score", "confirmation_count", "decision_time_only",
        "source_pit_status", "research_output_label",
    ]].reset_index(drop=True)


def _validate_manifest(manifest: dict[str, object]) -> tuple[str, str, str]:
    challenger = manifest.get("challenger")
    if challenger not in SUPPORTED_CHALLENGERS:
        raise ValueError("manifest challenger must be exactly one of M50-A, M50-B, or M50-C")
    protocol_id = manifest.get("protocol_id")
    canonical = manifest.get("canonical_configuration_json")
    declared = manifest.get("canonical_configuration_sha256", manifest.get("configuration_sha256"))
    if not isinstance(protocol_id, str) or not protocol_id or not isinstance(canonical, str) or not isinstance(declared, str):
        raise ValueError("frozen challenger manifest is missing its canonical identity")
    try:
        json.loads(canonical)
    except json.JSONDecodeError as error:
        raise ValueError("frozen challenger manifest configuration is not JSON") from error
    actual = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    if actual != declared:
        raise ValueError("manifest SHA does not match canonical configuration")
    if declared != DISPATCH_FROZEN_SHAS[challenger]:
        raise ValueError("manifest SHA is not the dispatch-frozen SHA for this challenger")
    return challenger, protocol_id, declared


def _validate_snapshot(snapshot: pd.DataFrame) -> None:
    missing = sorted(REQUIRED_COLUMNS - set(snapshot.columns))
    unexpected = sorted(set(snapshot.columns) - REQUIRED_COLUMNS)
    if missing or unexpected:
        raise ValueError(f"forbidden or unexpected snapshot columns; missing={missing}, unexpected={unexpected}")
    if not snapshot["decision_time_only"].fillna(False).astype(bool).all():
        raise ValueError("snapshot lacks decision-time attestation")
    dates = pd.to_datetime(snapshot["date"], errors="raise")
    if dates.dt.year.lt(2017).any() or dates.dt.year.gt(2025).any():
        raise ValueError("2026 and out-of-range snapshot rows are sealed from this protocol")
    for field in REQUIRED_COLUMNS - {"date", "code", "decision_time_only"}:
        if not np.isfinite(pd.to_numeric(snapshot[field], errors="raise")).all():
            raise ValueError(f"snapshot feature is not finite: {field}")


def _attach_prior_quantiles(
    rows: pd.DataFrame, quantiles_by_feature: dict[str, tuple[float, ...]]
) -> pd.DataFrame:
    result = rows.copy()
    first_on_date = ~result["date"].duplicated()
    for field, quantiles in quantiles_by_feature.items():
        for quantile in quantiles:
            label = {0.25: "p25", 0.50: "p50", 0.75: "p75"}[quantile]
            prior = result[field].expanding(min_periods=1).quantile(quantile).shift(1)
            result[f"_{field}_{label}"] = prior.where(first_on_date).ffill()
    return result


def _attach_history(rows: pd.DataFrame) -> pd.DataFrame:
    result = rows.copy()
    first_on_date = ~result["date"].duplicated()
    result["_history_rows"] = pd.Series(range(len(result)), index=result.index).where(first_on_date).ffill().fillna(0).astype(int)
    result["_history_sessions"] = pd.factorize(result["date"])[0]
    return result


def _attach_prior_percentiles(rows: pd.DataFrame) -> pd.DataFrame:
    """Attach empirical CDF ranks against rows from strictly earlier dates."""
    result = rows.copy()
    for feature in PERCENTILE_FEATURES:
        values = result[feature].to_numpy(dtype=float)
        universe = np.unique(values)
        tree = np.zeros(len(universe) + 1, dtype=np.int64)
        ranks = np.full(len(result), np.nan, dtype=float)
        prior_count = 0
        for _, positions in result.groupby("date", sort=False).indices.items():
            positions = np.asarray(positions, dtype=int)
            indexes = np.searchsorted(universe, values[positions], side="right")
            if prior_count:
                ranks[positions] = _fenwick_prefix_many(tree, indexes) / prior_count
            today_bins, today_counts = np.unique(
                np.searchsorted(universe, values[positions], side="left") + 1,
                return_counts=True,
            )
            _fenwick_add_many(tree, today_bins, today_counts)
            prior_count += len(positions)
        result[f"_p_{feature}"] = ranks
    return result


def _fenwick_prefix_many(tree: np.ndarray, indexes: np.ndarray) -> np.ndarray:
    """Return inclusive prefix counts for zero-to-length coordinate indexes."""
    pending = indexes.astype(np.int64, copy=True)
    result = np.zeros(len(pending), dtype=np.int64)
    while pending.any():
        active = pending > 0
        result[active] += tree[pending[active]]
        pending[active] -= pending[active] & -pending[active]
    return result


def _fenwick_add_many(tree: np.ndarray, indexes: np.ndarray, counts: np.ndarray) -> None:
    """Add a date's coordinate counts without exposing same-date values."""
    pending = indexes.astype(np.int64, copy=True)
    additions = counts.astype(np.int64, copy=True)
    limit = len(tree)
    while len(pending):
        np.add.at(tree, pending, additions)
        pending += pending & -pending
        active = pending < limit
        pending = pending[active]
        additions = additions[active]


def _m50_a(rows: pd.DataFrame, eligible: pd.Series) -> pd.DataFrame:
    selected = rows.loc[eligible, ["date", "code"]].copy()
    selected["candidate_score"] = (
        rows.loc[eligible, "_p_industry_rs20"] + rows.loc[eligible, "_p_stock_vs_ind20"]
        + rows.loc[eligible, "_p_ret60"] + rows.loc[eligible, "_p_ret20"] - rows.loc[eligible, "_p_vol20"]
    )
    selected["confirmation_count"] = pd.NA
    selected["_p_stock_vs_ind20"] = rows.loc[selected.index, "_p_stock_vs_ind20"]
    selected["entry_tier"] = "M50_A_COMPOSITE_RANK"
    return _cap(selected, ["candidate_score", "_p_stock_vs_ind20", "code"], [False, False, True])


def _m50_b(rows: pd.DataFrame, eligible: pd.Series) -> pd.DataFrame:
    base = rows["industry_rs20"].ge(rows["_industry_rs20_p50"])
    base &= rows["stock_vs_ind20"].ge(rows["_stock_vs_ind20_p50"])
    confirmations = (
        rows["ret60"].ge(rows["_ret60_p50"]).astype(int)
        + rows["ret20"].ge(rows["_ret20_p50"]).astype(int)
        + rows["vol5_20"].ge(rows["_vol5_20_p50"]).astype(int)
    )
    selected = rows.loc[eligible & base & confirmations.ge(2), ["date", "code"]].copy()
    selected["candidate_score"] = pd.NA
    selected["confirmation_count"] = confirmations.loc[selected.index].astype(int)
    selected["_p_stock_vs_ind20"] = rows.loc[selected.index, "_p_stock_vs_ind20"]
    selected["_p_industry_rs20"] = rows.loc[selected.index, "_p_industry_rs20"]
    selected["entry_tier"] = "M50_B_CONFIRMATION"
    return _cap(selected, ["confirmation_count", "_p_stock_vs_ind20", "_p_industry_rs20", "code"], [False, False, False, True])


def _m50_c(rows: pd.DataFrame, eligible: pd.Series) -> pd.DataFrame:
    condition = rows["industry_rs20"].ge(rows["_industry_rs20_p75"])
    condition &= rows["stock_vs_ind20"].ge(rows["_stock_vs_ind20_p75"])
    condition &= rows["ret60"].ge(rows["_ret60_p50"])
    condition &= rows["ret20"].ge(rows["_ret20_p50"])
    condition &= rows["vol20"].le(rows["_vol20_p25"])
    selected = rows.loc[eligible & condition, ["date", "code"]].copy()
    selected["candidate_score"] = (
        rows.loc[selected.index, "_p_industry_rs20"] + rows.loc[selected.index, "_p_stock_vs_ind20"]
        + rows.loc[selected.index, "_p_ret60"] + rows.loc[selected.index, "_p_ret20"] - rows.loc[selected.index, "_p_vol20"]
    )
    selected["confirmation_count"] = pd.NA
    selected["entry_tier"] = "M50_C_LOW_VOL_TREND"
    return _cap(selected, ["candidate_score", "code"], [False, True])


def _cap(selected: pd.DataFrame, ranking: list[str], ascending: list[bool]) -> pd.DataFrame:
    if selected.empty:
        return selected
    return selected.sort_values(["date", *ranking], ascending=[True, *ascending]).groupby("date", sort=False, group_keys=False).head(5)


def _empty_output() -> pd.DataFrame:
    return pd.DataFrame(columns=[
        "date", "code", "protocol_id", "protocol_sha256", "entry_tier",
        "candidate_score", "confirmation_count", "decision_time_only",
        "source_pit_status", "research_output_label",
    ])
