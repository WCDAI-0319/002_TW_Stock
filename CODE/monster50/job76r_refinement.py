"""Decision-time D20-inspired industry ranking for JOB76R research only."""
from __future__ import annotations

import pandas as pd


def attach_d20_inspired_multiplier(rows: pd.DataFrame) -> pd.DataFrame:
    """Rank one industry per date by strength; ties break on ascending industry code."""
    required = {"date", "industry_code", "industry_rs20"}
    if required - set(rows.columns):
        raise ValueError("D20-inspired ranking requires date, industry_code, and industry_rs20")
    result = rows.copy()
    result["date"] = pd.to_datetime(result["date"], errors="raise")
    if result["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later rows are sealed from JOB76R research")
    result["industry_code"] = result["industry_code"].astype(str)
    industries = result[["date", "industry_code", "industry_rs20"]].drop_duplicates()
    counts = industries.groupby(["date", "industry_code"], as_index=False)["industry_rs20"].nunique()
    if counts["industry_rs20"].gt(1).any():
        raise ValueError("one industry must have one strength value per date")
    industries = industries.sort_values(["date", "industry_rs20", "industry_code"], ascending=[True, False, True])
    industries["d20_industry_rank"] = industries.groupby("date", sort=False).cumcount() + 1
    industries["d20_inspired_multiplier"] = (1.11 - industries["d20_industry_rank"] / 100).where(
        industries["d20_industry_rank"].le(10), 1.00
    )
    return result.merge(industries, on=["date", "industry_code", "industry_rs20"], how="left", validate="many_to_one")
