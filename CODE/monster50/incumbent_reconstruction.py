"""Exact archival D31/D36 reconstruction, sealed as non-PIT diagnostic output."""

from __future__ import annotations

import pandas as pd


REQUIRED_COLUMNS = {
    "date",
    "code",
    "candidate_id",
    "industry_rs20",
    "stock_vs_ind20",
    "vol20",
    "ret60",
    "vol5_20",
    "ret20",
}
SUPPORTED_CANDIDATES = {"M50D23-0001", "M50D23-0006"}


def reconstruct_d31_d36_diagnostic(candidate_rows: pd.DataFrame) -> pd.DataFrame:
    """Reproduce fixed D31 clauses plus Monster50 D36 exclusions without promotion.

    D23 candidate identities were historically selected with future outcomes.  This
    function is intentionally restricted to archival diagnosis and is never a
    deployable candidate generator.
    """
    _validate_input(candidate_rows)
    rows = candidate_rows.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    # D31 only adopted these two D23 diagnostic pools; all other historical pools
    # remain outside the reconstructed incumbent.
    rows = rows.loc[rows["candidate_id"].isin(SUPPORTED_CANDIDATES)].copy()
    selected = _apply_d31(rows)
    selected = _dedupe_strong_first(selected)
    selected = selected.loc[~_d36_monster_exclusion(selected)].copy()
    return pd.DataFrame(
        {
            "date": selected["date"],
            "code": selected["code"].astype(str).str.zfill(4),
            "candidate_id": selected["candidate_id"],
            "entry_tier": selected["entry_tier"],
            "d31_status": "D31_RECONSTRUCTED_NON_PIT_DIAGNOSTIC_ONLY",
            "d36_status": "D36_EXCLUSION_APPLIED",
            "diagnostic_only": True,
            "eligible_for_deployment": False,
        }
    ).sort_values(["date", "code", "entry_tier"], ignore_index=True)


def _apply_d31(rows: pd.DataFrame) -> pd.DataFrame:
    d23_0001 = rows["candidate_id"].eq("M50D23-0001")
    d23_0006 = rows["candidate_id"].eq("M50D23-0006")
    strong_0001 = d23_0001 & rows["industry_rs20"].le(0.0959404266919) & rows["vol20"].le(0.0492100778763)
    weak_0001 = d23_0001 & rows["stock_vs_ind20"].le(0.851934897703) & rows["ret60"].le(1.11507936508)
    strong_0006 = d23_0006 & rows["industry_rs20"].le(0.103831121521) & rows["vol5_20"].ge(3.34539545426)
    weak_0006 = d23_0006 & rows["industry_rs20"].ge(0.00873596277146) & rows["ret20"].le(0.795691408487)

    blocks = []
    for tier, mask in (("STRONG_IGNITION", strong_0001 | strong_0006), ("WEAK_IGNITION", weak_0001 | weak_0006)):
        block = rows.loc[mask].copy()
        block["entry_tier"] = tier
        blocks.append(block)
    return pd.concat(blocks, ignore_index=True) if blocks else rows.iloc[0:0].assign(entry_tier=pd.Series(dtype=str))


def _d36_monster_exclusion(rows: pd.DataFrame) -> pd.Series:
    exclude_0001 = (
        rows["candidate_id"].eq("M50D23-0001")
        & rows["industry_rs20"].ge(0.110943047988)
        & rows["vol20"].le(0.0553190516271)
    )
    exclude_0006_a = (
        rows["candidate_id"].eq("M50D23-0006")
        & rows["stock_vs_ind20"].ge(0.873432522172)
        & rows["ret60"].le(1.01309189875)
    )
    exclude_0006_b = (
        rows["candidate_id"].eq("M50D23-0006")
        & rows["ret60"].le(0.856507936508)
        & rows["ret20"].ge(0.891455634079)
    )
    return exclude_0001 | exclude_0006_a | exclude_0006_b


def _dedupe_strong_first(rows: pd.DataFrame) -> pd.DataFrame:
    if rows.empty:
        return rows
    tier_rank = rows["entry_tier"].map({"STRONG_IGNITION": 0, "WEAK_IGNITION": 1}).fillna(9)
    return (
        rows.assign(_tier_rank=tier_rank)
        .sort_values(["date", "code", "_tier_rank", "candidate_id"])
        .drop_duplicates(["date", "code"], keep="first")
        .drop(columns=["_tier_rank"])
    )


def _validate_input(rows: pd.DataFrame) -> None:
    missing = sorted(REQUIRED_COLUMNS - set(rows.columns))
    if missing:
        raise ValueError(f"missing D31 reconstruction columns: {missing}")
    forbidden = sorted(column for column in rows.columns if column.lower().startswith(("label_", "mfe", "mae", "pnl", "nav")))
    if forbidden:
        raise ValueError(f"future-derived columns are forbidden: {forbidden}")
    dates = pd.to_datetime(rows["date"], errors="raise")
    if dates.dt.year.gt(2025).any():
        raise ValueError("2026 and later rows are sealed from D31/D36 reconstruction")
