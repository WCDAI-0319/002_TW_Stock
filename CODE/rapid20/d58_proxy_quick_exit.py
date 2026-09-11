"""Next-open, outcome-safe reconstruction of the D58 quick-proof concept."""
from __future__ import annotations
import pandas as pd

SPECS = {
    "D58-QE-05BD-NOIGNITE-NEXTOPEN": (5, .05, -.08),
    "D58-QE-10BD-MFE-LT10-NEXTOPEN": (10, .10, -.12),
}

def replay_d58_quick_exit(entries: pd.DataFrame, market_rows: pd.DataFrame, candidate_id: str) -> pd.DataFrame:
    """Apply a fixed proof-fast exit to every proxy trade, never by realized PnL."""
    if candidate_id not in SPECS:
        raise ValueError(f"unsupported D58 candidate: {candidate_id}")
    required_entries = {"date", "code", "entry_tier"}
    required_market = {"date", "code", "open", "high", "low", "close"}
    if missing := sorted(required_entries - set(entries.columns)):
        raise ValueError(f"entries missing columns: {missing}")
    if missing := sorted(required_market - set(market_rows.columns)):
        raise ValueError(f"market rows missing columns: {missing}")
    check_day, min_mfe, max_drawdown = SPECS[candidate_id]
    market = market_rows.copy()
    market["date"] = pd.to_datetime(market["date"], errors="raise")
    market["code"] = market["code"].astype(str).str.zfill(4)
    for col in ("open", "high", "low", "close"):
        market[col] = pd.to_numeric(market[col], errors="coerce")
    market = market.dropna(subset=["open", "high", "low", "close"]).sort_values(["code", "date"])
    if market.date.dt.year.gt(2025).any():
        raise ValueError("2026 and later market rows are sealed from D58 replay")
    groups = {code: rows.reset_index(drop=True) for code, rows in market.groupby("code", sort=False)}
    out = []
    for entry in entries.to_dict("records"):
        signal = pd.Timestamp(entry["date"])
        if signal.year > 2025:
            raise ValueError("2026 and later entries are sealed from D58 replay")
        rows = groups.get(str(entry["code"]).zfill(4))
        if rows is None: continue
        window = rows.loc[rows.date.gt(signal)].head(11).reset_index(drop=True)
        if len(window) < 11: continue
        price = float(window.loc[0, "open"])
        observed = window.iloc[:check_day]
        mfe = float(observed.high.max()) / price - 1
        mae = float(observed.low.min()) / price - 1
        if mfe < min_mfe or mae <= max_drawdown:
            i, exit_price, reason = check_day, float(window.loc[check_day, "open"]), f"d{check_day}_quick_failure_next_open"
        else:
            target = price * 1.30
            hits = window.iloc[:10].index[window.iloc[:10].high.ge(target)]
            if len(hits): i, exit_price, reason = int(hits[0]), target, "target_30pct"
            else: i, exit_price, reason = 9, float(window.loc[9, "close"]), "max_hold_10bd"
        out.append({"signal_date": signal.date().isoformat(), "entry_date": window.loc[0,"date"].date().isoformat(), "exit_date": window.loc[i,"date"].date().isoformat(), "code": str(entry["code"]).zfill(4), "entry_tier": entry["entry_tier"], "entry_price": price, "exit_price": exit_price, "holding_bd": i+1, "realized_return": exit_price/price-1, "exit_reason": reason, "candidate_id": candidate_id, "evaluation_only": True})
    return pd.DataFrame(out)
