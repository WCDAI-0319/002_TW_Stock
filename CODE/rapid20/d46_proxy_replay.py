"""Downstream-only D46 Fast replay for quarantined Rapid20 proxy entries."""

from __future__ import annotations

import pandas as pd


def replay_d46_fast(entries: pd.DataFrame, market_rows: pd.DataFrame) -> pd.DataFrame:
    """Replay D46 Fast: next-open entry, +30% target or tenth-session close.

    Future prices appear only in the returned evaluation rows.  This routine
    never feeds a result back into entry selection or ranking.
    """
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
        next_rows = block.loc[block["date"].gt(signal_date)].head(10).reset_index(drop=True)
        if len(next_rows) < 10:
            continue
        entry_price = float(next_rows.loc[0, "open"])
        if entry_price <= 0:
            continue
        target_price = entry_price * 1.30
        target_hits = next_rows.index[next_rows["high"].ge(target_price)]
        if len(target_hits):
            exit_index = int(target_hits[0])
            exit_price = target_price
            exit_reason = "target_30pct"
        else:
            exit_index = 9
            exit_price = float(next_rows.loc[exit_index, "close"])
            exit_reason = "max_hold_10bd"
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
                "evaluation_only": True,
            }
        )
    return pd.DataFrame(output)
