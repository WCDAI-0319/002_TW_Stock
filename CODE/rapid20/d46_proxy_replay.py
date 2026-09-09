"""Downstream-only D46 profit replays for quarantined Rapid20 proxy entries."""

from __future__ import annotations

import pandas as pd


_CANDIDATES = {
    "D46-FAST-T30-10BD": {"target": 0.30, "max_hold": 10},
    "D46-MAX-T40-20BD": {"target": 0.40, "max_hold": 20},
    "D46-BAL-HIT30-TRAIL12-15BD": {"max_hold": 15},
}


def replay_d46_fast(entries: pd.DataFrame, market_rows: pd.DataFrame) -> pd.DataFrame:
    """Replay D46 Fast: next-open entry, +30% target or tenth-session close.

    Future prices appear only in the returned evaluation rows.  This routine
    never feeds a result back into entry selection or ranking.
    """
    return replay_d46_candidate(entries, market_rows, "D46-FAST-T30-10BD")


def replay_d46_candidate(
    entries: pd.DataFrame,
    market_rows: pd.DataFrame,
    candidate_id: str,
) -> pd.DataFrame:
    """Replay one fixed historical D46 mechanic without selecting by outcome.

    The Balanced branch deliberately executes its D5 failure observation at the
    following open.  That is stricter than the historical same-close replay and
    keeps every decision executable after its input was observed.
    """
    if candidate_id not in _CANDIDATES:
        raise ValueError(f"unsupported D46 candidate: {candidate_id}")
    required_entries = {"date", "code", "entry_tier"}
    required_market = {"date", "code", "open", "high", "close"}
    if missing := sorted(required_entries - set(entries.columns)):
        raise ValueError(f"entries missing columns: {missing}")
    if missing := sorted(required_market - set(market_rows.columns)):
        raise ValueError(f"market rows missing columns: {missing}")
    rows = market_rows.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    for field in ("open", "high", "close"):
        rows[field] = pd.to_numeric(rows[field], errors="coerce")
    rows = rows.dropna(subset=["open", "high", "close"]).sort_values(["code", "date"])
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later market rows are sealed from D46 replay")
    by_code = {code: block.reset_index(drop=True) for code, block in rows.groupby("code", sort=False)}
    output: list[dict[str, object]] = []
    for entry in entries.to_dict("records"):
        code = str(entry["code"]).zfill(4)
        signal_date = pd.Timestamp(entry["date"])
        if signal_date.year > 2025:
            raise ValueError("2026 and later entries are sealed from D46 replay")
        block = by_code.get(code)
        if block is None:
            continue
        max_hold = int(_CANDIDATES[candidate_id]["max_hold"])
        next_rows = block.loc[block["date"].gt(signal_date)].head(max_hold).reset_index(drop=True)
        if len(next_rows) < max_hold:
            continue
        entry_price = float(next_rows.loc[0, "open"])
        if entry_price <= 0:
            continue
        if candidate_id == "D46-BAL-HIT30-TRAIL12-15BD":
            result = _replay_balanced(next_rows, entry_price)
        else:
            result = _replay_target(next_rows, entry_price, float(_CANDIDATES[candidate_id]["target"]))
        exit_index, exit_price, exit_reason = result
        output.append(
            {
                "signal_date": signal_date.date().isoformat(),
                "entry_date": next_rows.loc[0, "date"].date().isoformat(),
                "exit_date": next_rows.loc[exit_index, "date"].date().isoformat(),
                "code": code,
                "entry_tier": entry["entry_tier"],
                "entry_price": entry_price,
                "exit_price": exit_price,
                "holding_bd": exit_index + 1,
                "realized_return": exit_price / entry_price - 1.0,
                "exit_reason": exit_reason,
                "candidate_id": candidate_id,
                "evaluation_only": True,
            }
        )
    return pd.DataFrame(output)


def _replay_target(rows: pd.DataFrame, entry_price: float, target: float) -> tuple[int, float, str]:
    target_price = entry_price * (1.0 + target)
    target_hits = rows.index[rows["high"].ge(target_price)]
    if len(target_hits):
        return int(target_hits[0]), target_price, f"target_{int(target * 100)}pct"
    exit_index = len(rows) - 1
    return exit_index, float(rows.loc[exit_index, "close"]), f"max_hold_{len(rows)}bd"


def _replay_balanced(rows: pd.DataFrame, entry_price: float) -> tuple[int, float, str]:
    """Apply the fixed D46 balanced mechanics with next-open failure release."""
    first_five = rows.iloc[:5]
    mfe5 = float(first_five["high"].max()) / entry_price - 1.0
    mae5 = float(first_five["low"].min()) / entry_price - 1.0
    return5 = float(first_five.iloc[-1]["close"]) / entry_price - 1.0
    if mfe5 < 0.10 or mae5 <= -0.10 or return5 < 0:
        exit_index = 5
        return exit_index, float(rows.loc[exit_index, "open"]), "day5_failure_next_open"

    activated = False
    max_high = entry_price
    for index, row in rows.iterrows():
        max_high = max(max_high, float(row["high"]))
        if max_high >= entry_price * 1.30:
            activated = True
        if activated:
            trailing_stop = max_high * 0.88
            if float(row["low"]) <= trailing_stop:
                return int(index), trailing_stop, "trail_12pct"
    exit_index = len(rows) - 1
    return exit_index, float(rows.loc[exit_index, "close"]), "max_hold_15bd"
