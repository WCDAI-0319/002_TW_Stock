"""JOB74R research-only episode diagnostics for the frozen Monster50 label."""

from __future__ import annotations

import hashlib
import json

import numpy as np
import pandas as pd

from CODE.monster50.research_challenger_generator import (
    _attach_history,
    _attach_prior_percentiles,
    _attach_prior_quantiles,
    _validate_snapshot,
)


def cluster_positive_episodes(
    labels: pd.DataFrame,
    *,
    sessions: pd.DatetimeIndex | pd.Series | list[object],
    merge_gap_sessions: int,
) -> pd.DataFrame:
    """Cluster positive date-code observations using a deterministic session-gap rule."""
    required = {"date", "code", "label_hit_50pct"}
    missing = sorted(required - set(labels.columns))
    if missing or merge_gap_sessions < 0:
        raise ValueError("episode labels or merge gap are invalid")
    session_dates = pd.DatetimeIndex(pd.to_datetime(sessions, errors="raise")).drop_duplicates().sort_values()
    session_position = {date: position for position, date in enumerate(session_dates)}
    positives = labels.loc[labels["label_hit_50pct"].astype(bool), ["date", "code"]].copy()
    positives["date"] = pd.to_datetime(positives["date"], errors="raise")
    positives["code"] = positives["code"].astype(str).str.zfill(4)
    if not positives["date"].isin(session_dates).all():
        raise ValueError("positive label date is absent from the supplied session calendar")
    records = []
    for code, rows in positives.sort_values(["code", "date"]).groupby("code", sort=False):
        dates = rows["date"].drop_duplicates().reset_index(drop=True)
        start = previous = dates.iloc[0] if len(dates) else None
        count = 1
        episode_number = 1
        for date in dates.iloc[1:]:
            missing_positive_sessions = session_position[date] - session_position[previous] - 1
            if missing_positive_sessions <= merge_gap_sessions:
                count += 1
            else:
                records.append({"episode_id": f"{code}:{episode_number}", "code": code, "episode_start": start, "episode_end": previous, "label_count": count})
                start, count = date, 1
                episode_number += 1
            previous = date
        if start is not None:
            records.append({"episode_id": f"{code}:{episode_number}", "code": code, "episode_start": start, "episode_end": previous, "label_count": count})
    return pd.DataFrame(records, columns=["episode_id", "code", "episode_start", "episode_end", "label_count"])


def generate_m50_b_uncapped(snapshot: pd.DataFrame) -> pd.DataFrame:
    """Apply the M50-B confirmation logic without the JOB73R experimental cap."""
    _validate_snapshot(snapshot)
    rows = snapshot.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    rows = _attach_history(rows.sort_values(["date", "code"], ignore_index=True))
    rows = _attach_prior_quantiles(rows, {
        "industry_rs20": (0.50,), "stock_vs_ind20": (0.50,), "ret60": (0.50,),
        "ret20": (0.50,), "vol5_20": (0.50,),
    })
    rows = _attach_prior_percentiles(rows)
    confirmation_count = (
        rows["ret60"].ge(rows["_ret60_p50"]).astype(int)
        + rows["ret20"].ge(rows["_ret20_p50"]).astype(int)
        + rows["vol5_20"].ge(rows["_vol5_20_p50"]).astype(int)
    )
    eligible = (
        rows["_history_rows"].ge(252) & rows["_history_sessions"].ge(252)
        & rows["industry_rs20"].ge(rows["_industry_rs20_p50"])
        & rows["stock_vs_ind20"].ge(rows["_stock_vs_ind20_p50"])
        & confirmation_count.ge(2)
    )
    result = rows.loc[eligible, ["date", "code"]].copy()
    result["confirmation_count"] = confirmation_count.loc[result.index].astype(int)
    result["decision_time_only"] = True
    return result.sort_values(["date", "code"], ignore_index=True)


HYBRID_CONFIGURATIONS = (
    {"selector_id": "M50_HYBRID_IND_P50_SCORE350", "min_industry_percentile": 0.50, "multiplied_confirmation_floor": 3.50},
    {"selector_id": "M50_HYBRID_IND_P60_SCORE400", "min_industry_percentile": 0.60, "multiplied_confirmation_floor": 4.00},
    {"selector_id": "M50_HYBRID_IND_P70_SCORE450", "min_industry_percentile": 0.70, "multiplied_confirmation_floor": 4.50},
    {"selector_id": "M50_HYBRID_IND_P80_SCORE500", "min_industry_percentile": 0.80, "multiplied_confirmation_floor": 5.00},
    {"selector_id": "M50_HYBRID_IND_P90_SCORE550", "min_industry_percentile": 0.90, "multiplied_confirmation_floor": 5.50},
)


def generate_industry_multiplier_hybrids(snapshot: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Freeze bounded, decision-time-only industry-multiplier variants before labels."""
    _validate_snapshot(snapshot)
    rows = snapshot.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    rows = _attach_history(rows.sort_values(["date", "code"], ignore_index=True))
    rows = _attach_prior_quantiles(rows, {
        "industry_rs20": (0.50,), "stock_vs_ind20": (0.50,), "ret60": (0.50,),
        "ret20": (0.50,), "vol5_20": (0.50,),
    })
    rows = _attach_prior_percentiles(rows)
    confirmations = (
        rows["ret60"].ge(rows["_ret60_p50"]).astype(int)
        + rows["ret20"].ge(rows["_ret20_p50"]).astype(int)
        + rows["vol5_20"].ge(rows["_vol5_20_p50"]).astype(int)
    )
    base = (
        rows["_history_rows"].ge(252) & rows["_history_sessions"].ge(252)
        & rows["industry_rs20"].ge(rows["_industry_rs20_p50"])
        & rows["stock_vs_ind20"].ge(rows["_stock_vs_ind20_p50"])
        & confirmations.ge(2)
    )
    records: list[dict[str, object]] = []
    selections: list[pd.DataFrame] = []
    for config in HYBRID_CONFIGURATIONS:
        config_json = json.dumps(config, sort_keys=True, separators=(",", ":"))
        config_sha256 = hashlib.sha256(config_json.encode("utf-8")).hexdigest()
        multiplier = 1.0 + rows["_p_industry_rs20"]
        score = confirmations * multiplier
        eligible = base & rows["_p_industry_rs20"].ge(config["min_industry_percentile"])
        eligible &= score.ge(config["multiplied_confirmation_floor"])
        selected = rows.loc[eligible, ["date", "code"]].copy()
        selected["selector_id"] = config["selector_id"]
        selected["entry_tier"] = "M50_B_INDUSTRY_MULTIPLIER"
        selected["confirmation_count"] = confirmations.loc[selected.index].astype(int)
        selected["industry_percentile"] = rows.loc[selected.index, "_p_industry_rs20"].astype(float)
        selected["multiplier_score"] = score.loc[selected.index].astype(float)
        selected["decision_time_only"] = True
        selections.append(selected)
        records.append({
            **config,
            "config_sha256": config_sha256,
            "formula": "M50_B confirmation_count * (1 + strictly_prior_industry_rs20_percentile)",
            "candidate_count_before_outcomes": int(len(selected)),
        })
    return pd.concat(selections, ignore_index=True), pd.DataFrame(records)


def label_selected_candidates(market: pd.DataFrame, candidates: pd.DataFrame) -> pd.DataFrame:
    """Materialize only requested frozen-label rows under the canonical 20-session rule."""
    required_market = {"date", "code", "open", "high"}
    required_candidates = {"date", "code"}
    if required_market - set(market.columns) or required_candidates - set(candidates.columns):
        raise ValueError("market or candidates lacks the frozen-label columns")
    prices = market.loc[:, ["date", "code", "open", "high"]].copy()
    prices["date"] = pd.to_datetime(prices["date"], errors="raise")
    if prices["date"].dt.year.gt(2025).any() or prices["date"].dt.year.lt(2017).any():
        raise ValueError("market must remain in the 2017-2025 sealed research period")
    prices["code"] = prices["code"].astype(str).str.zfill(4)
    prices["open"] = pd.to_numeric(prices["open"], errors="coerce")
    prices["high"] = pd.to_numeric(prices["high"], errors="coerce")
    prices = prices.dropna().sort_values(["code", "date"])
    selected = candidates.loc[:, ["date", "code"]].drop_duplicates().copy()
    selected["date"] = pd.to_datetime(selected["date"], errors="raise")
    selected["code"] = selected["code"].astype(str).str.zfill(4)
    records: list[dict[str, object]] = []
    for code, chosen in selected.groupby("code", sort=False):
        block = prices.loc[prices["code"].eq(code)].reset_index(drop=True)
        if block.empty:
            continue
        dates = pd.DatetimeIndex(block["date"])
        positions = dates.get_indexer(pd.DatetimeIndex(chosen["date"]))
        valid = (positions >= 0) & (positions + 20 < len(block))
        if not valid.any():
            continue
        signal_dates = pd.DatetimeIndex(chosen.loc[valid, "date"])
        valid_positions = positions[valid]
        offsets = np.arange(1, 21, dtype=int)
        future_high = block["high"].to_numpy(dtype=float)[valid_positions[:, None] + offsets]
        entry_open = block["open"].to_numpy(dtype=float)[valid_positions + 1]
        usable = (entry_open > 0) & (future_high > 0).all(axis=1)
        for row_index in np.flatnonzero(usable):
            highs = future_high[row_index]
            entry = entry_open[row_index]
            hits = highs >= entry * 1.50
            records.append({
                "date": signal_dates[row_index],
                "code": code,
                "entry_date": dates[valid_positions[row_index] + 1],
                "horizon_end": dates[valid_positions[row_index] + 20],
                "label_max_forward_return": float(highs.max() / entry - 1.0),
                "label_hit_50pct": bool(hits.any()),
                "label_first_hit_session": int(np.flatnonzero(hits)[0] + 1) if hits.any() else pd.NA,
                "label_future_observation_count": 20,
                "label_window_complete": True,
                "research_label_only": True,
            })
    return pd.DataFrame(records, columns=[
        "date", "code", "entry_date", "horizon_end", "label_max_forward_return", "label_hit_50pct",
        "label_first_hit_session", "label_future_observation_count", "label_window_complete", "research_label_only",
    ])


def label_positive_universe(market: pd.DataFrame) -> pd.DataFrame:
    """Return all complete 2017-2025 positive mother labels without retaining negatives."""
    required = {"date", "code", "open", "high"}
    if required - set(market.columns):
        raise ValueError("market lacks frozen-label columns")
    prices = market.loc[:, ["date", "code", "open", "high"]].copy()
    prices["date"] = pd.to_datetime(prices["date"], errors="raise")
    if prices["date"].dt.year.gt(2025).any() or prices["date"].dt.year.lt(2017).any():
        raise ValueError("market must remain in the 2017-2025 sealed research period")
    prices["code"] = prices["code"].astype(str).str.zfill(4)
    prices["open"] = pd.to_numeric(prices["open"], errors="coerce")
    prices["high"] = pd.to_numeric(prices["high"], errors="coerce")
    prices = prices.dropna().sort_values(["code", "date"])
    records: list[dict[str, object]] = []
    for code, block in prices.groupby("code", sort=False):
        block = block.reset_index(drop=True)
        positions = np.arange(max(len(block) - 20, 0), dtype=int)
        if not len(positions):
            continue
        offsets = np.arange(1, 21, dtype=int)
        future_high = block["high"].to_numpy(dtype=float)[positions[:, None] + offsets]
        entry_open = block["open"].to_numpy(dtype=float)[positions + 1]
        usable = (entry_open > 0) & (future_high > 0).all(axis=1)
        hits = future_high >= entry_open[:, None] * 1.50
        positive = usable & hits.any(axis=1)
        dates = pd.DatetimeIndex(block["date"])
        for row_index in np.flatnonzero(positive):
            records.append({
                "date": dates[positions[row_index]],
                "code": code,
                "entry_date": dates[positions[row_index] + 1],
                "horizon_end": dates[positions[row_index] + 20],
                "label_hit_50pct": True,
                "label_first_hit_session": int(np.flatnonzero(hits[row_index])[0] + 1),
            })
    return pd.DataFrame(records, columns=["date", "code", "entry_date", "horizon_end", "label_hit_50pct", "label_first_hit_session"])
