"""Historical Monster50 mother-set labels, isolated from deployable inputs."""

from __future__ import annotations

import pandas as pd


DEVELOPMENT_START = "2017-01-01"
DEVELOPMENT_END = "2025-12-31"
LABEL_COLUMNS = {
    "label_max_forward_return",
    "label_hit_50pct",
    "label_first_hit_session",
    "label_future_observation_count",
    "label_window_complete",
    "research_label_only",
}


def build_mother_labels(
    prices: pd.DataFrame,
    *,
    horizon_sessions: int = 20,
    threshold: float = 0.50,
) -> pd.DataFrame:
    """Create next-open-to-future-high research labels without retaining future prices."""
    _validate_inputs(prices, horizon_sessions, threshold)
    rows = prices.loc[:, ["date", "code", "open", "high"]].copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later prices are sealed from Monster50 research")
    if rows["date"].dt.year.lt(2017).any():
        raise ValueError("prices before 2017 are outside the Monster50 development window")

    rows["code"] = rows["code"].astype(str).str.zfill(4)
    rows["open"] = pd.to_numeric(rows["open"], errors="coerce")
    rows["high"] = pd.to_numeric(rows["high"], errors="coerce")
    rows = rows.dropna(subset=["date", "code", "open", "high"]).sort_values(["code", "date"])

    labels = []
    for code, block in rows.groupby("code", sort=False):
        block = block.reset_index(drop=True)
        for index in range(len(block)):
            future = block.iloc[index + 1 : index + 1 + horizon_sessions]
            if len(future) != horizon_sessions:
                continue
            entry_open = future.iloc[0]["open"]
            if entry_open <= 0 or future["high"].le(0).any():
                continue
            future_high = float(future["high"].max())
            first_hit = future[future["high"].ge(entry_open * (1.0 + threshold))]
            labels.append(
                {
                    "date": block.iloc[index]["date"],
                    "code": code,
                    "label_max_forward_return": future_high / float(entry_open) - 1.0,
                    "label_hit_50pct": not first_hit.empty,
                    "label_first_hit_session": int(first_hit.index[0] - index) if not first_hit.empty else None,
                    "label_future_observation_count": horizon_sessions,
                    "label_window_complete": True,
                    "research_label_only": True,
                }
            )

    return pd.DataFrame(labels, columns=["date", "code", *sorted(LABEL_COLUMNS - {"research_label_only"}), "research_label_only"])


def _validate_inputs(prices: pd.DataFrame, horizon_sessions: int, threshold: float) -> None:
    required = {"date", "code", "open", "high"}
    missing = sorted(required - set(prices.columns))
    if missing:
        raise ValueError(f"missing price columns: {missing}")
    if horizon_sessions <= 0:
        raise ValueError("horizon_sessions must be positive")
    if threshold <= 0:
        raise ValueError("threshold must be positive")
