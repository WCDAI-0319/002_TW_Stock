"""Executable next-open reconstruction of the Run One D62 failure concept."""

from __future__ import annotations

import pandas as pd


_VARIANTS = {
    "D62-F1-D1-CLOSE-DOWN-NEXTOPEN": {"d1_down": True, "d3_mfe": None},
    "D62-F2-D3-MFE4-NEXTOPEN": {"d1_down": False, "d3_mfe": 0.04},
    "D62-F3-D1-DOWN-OR-D3-MFE4-NEXTOPEN": {"d1_down": True, "d3_mfe": 0.04},
}


def apply_d62_failure_exit(
    baseline_trades: pd.DataFrame,
    market_rows: pd.DataFrame,
    variant_id: str,
) -> pd.DataFrame:
    """Overlay a fixed D62 failure exit on already-selected evaluation trades.

    D62 historically used a same-close release on D1/D3 and only on a legacy
    Filler20 composite.  This reconstruction applies the independently
    observable price rule to the current proxy and releases no earlier than
    the following open. It remains an evaluation-only challenger.
    """
    if variant_id not in _VARIANTS:
        raise ValueError(f"unsupported D62 variant: {variant_id}")
    required_trades = {"entry_date", "exit_date", "code", "entry_price", "exit_price", "holding_bd", "realized_return"}
    required_market = {"date", "code", "open", "high", "close"}
    if missing := sorted(required_trades - set(baseline_trades.columns)):
        raise ValueError(f"baseline trades missing columns: {missing}")
    if missing := sorted(required_market - set(market_rows.columns)):
        raise ValueError(f"market rows missing columns: {missing}")

    market = market_rows.copy()
    market["date"] = pd.to_datetime(market["date"], errors="raise")
    market["code"] = market["code"].astype(str).str.zfill(4)
    for field in ("open", "high", "close"):
        market[field] = pd.to_numeric(market[field], errors="coerce")
    market = market.dropna(subset=["open", "high", "close"]).sort_values(["code", "date"])
    if market["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later market rows are sealed from D62 replay")
    by_code = {code: group.reset_index(drop=True) for code, group in market.groupby("code", sort=False)}

    output: list[dict[str, object]] = []
    for trade in baseline_trades.to_dict("records"):
        row = dict(trade)
        code = str(trade["code"]).zfill(4)
        entry_date = pd.Timestamp(trade["entry_date"])
        exit_date = pd.Timestamp(trade["exit_date"])
        if entry_date.year > 2025 or exit_date.year > 2025:
            raise ValueError("2026 and later trades are sealed from D62 replay")
        base_reason = str(trade.get("exit_reason", "base_exit"))
        row.update(
            {
                "base_exit_date": exit_date.date().isoformat(),
                "base_exit_price": float(trade["exit_price"]),
                "base_realized_return": float(trade["realized_return"]),
                "base_holding_bd": int(trade["holding_bd"]),
                "base_exit_reason": base_reason,
                "d62_variant_id": variant_id,
                "evaluation_only": True,
            }
        )
        block = by_code.get(code)
        if block is None:
            output.append(_keep_base(row))
            continue
        window = block.loc[block["date"].ge(entry_date)].head(4).reset_index(drop=True)
        release = _release_candidate(window, float(trade["entry_price"]), _VARIANTS[variant_id])
        if release is None:
            output.append(_keep_base(row))
            continue
        release_index, release_reason = release
        release_date = pd.Timestamp(window.loc[release_index, "date"])
        if release_date >= exit_date:
            output.append(_keep_base(row))
            continue
        release_price = float(window.loc[release_index, "open"])
        entry_price = float(trade["entry_price"])
        row.update(
            {
                "exit_date": release_date.date().isoformat(),
                "exit_price": release_price,
                "holding_bd": release_index + 1,
                "realized_return": release_price / entry_price - 1.0,
                "exit_reason": release_reason,
                "failure_exit_applied": True,
            }
        )
        output.append(row)
    return pd.DataFrame(output)


def _release_candidate(
    window: pd.DataFrame,
    entry_price: float,
    spec: dict[str, object],
) -> tuple[int, str] | None:
    if entry_price <= 0 or len(window) < 2:
        return None
    if bool(spec["d1_down"]) and float(window.loc[0, "close"]) < entry_price:
        return 1, "d1_close_down_next_open"
    threshold = spec["d3_mfe"]
    if threshold is not None and len(window) >= 4:
        mfe3 = float(window.iloc[:3]["high"].max()) / entry_price - 1.0
        if mfe3 < float(threshold):
            return 3, "d3_mfe_lt4_next_open"
    return None


def _keep_base(row: dict[str, object]) -> dict[str, object]:
    row["exit_reason"] = "base_exit"
    row["failure_exit_applied"] = False
    return row
