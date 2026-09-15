"""Fixed-policy M50 replay grid for Job79R independent-trade research."""

from __future__ import annotations

import pandas as pd

from CODE.monster50.research_proxy_replay import _d42_exit


M50_POLICIES = (
    "M50_TERMINAL_40BD",
    "M50_D44_PROOF_ONLY",
    "M50_D42_EXIT_ONLY",
    "M50_D42_D44_COMBINED",
)


def restore_m50_policy_ids(ledger: pd.DataFrame) -> pd.DataFrame:
    """Recover policy labels from the stable one-signal M50 grid emission order.

    This is intentionally limited to a legacy materialization where all M50
    grid rows were accidentally labelled ``M50_GRID``. It never changes a
    trade's prices, dates, or exit reason.
    """
    result = ledger.copy()
    keys = ["tier", "signal_date", "code", "entry_date"] if "tier" in result.columns else ["signal_date", "code", "entry_date"]
    for _, block in result.groupby(keys, sort=False, dropna=False):
        reasons = block["exit_reason"].astype(str).tolist()
        d44_failed = "D44_PROOF_FAILURE" in reasons
        d44_seen = d42_seen = 0
        for index, reason in zip(block.index, reasons):
            if reason == "TERMINAL_40BD":
                result.loc[index, "policy_id"] = "M50_TERMINAL_40BD"
            elif reason.startswith("D44_PROOF"):
                result.loc[index, "policy_id"] = "M50_D44_PROOF_ONLY" if d44_seen == 0 else "M50_D42_D44_COMBINED"
                d44_seen += 1
            else:
                result.loc[index, "policy_id"] = "M50_D42_EXIT_ONLY" if d44_failed or d42_seen == 0 else "M50_D42_D44_COMBINED"
                d42_seen += 1
    return result


def replay_m50_policy_grid(entries: pd.DataFrame, market_rows: pd.DataFrame) -> pd.DataFrame:
    """Replay every fixed M50 D42/D44 mapping, never suppressing overlap."""
    required_entries = {"date", "code", "entry_tier"}
    required_market = {"date", "code", "open", "high", "low", "close"}
    if missing := sorted(required_entries - set(entries.columns)):
        raise ValueError(f"entries missing columns: {missing}")
    if missing := sorted(required_market - set(market_rows.columns)):
        raise ValueError(f"market rows missing columns: {missing}")
    entries = entries.copy()
    entries["date"] = pd.to_datetime(entries["date"], errors="raise")
    if entries["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later entries are sealed from Job79R M50 replay")
    market = market_rows.copy()
    market["date"] = pd.to_datetime(market["date"], errors="raise")
    if market["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later market rows are sealed from Job79R M50 replay")
    entries["code"] = entries["code"].astype(str).str.zfill(4)
    market["code"] = market["code"].astype(str).str.zfill(4)
    for column in ("open", "high", "low", "close"):
        market[column] = pd.to_numeric(market[column], errors="raise")
    by_code = {code: block.sort_values("date").reset_index(drop=True) for code, block in market.groupby("code", sort=False)}
    records: list[dict[str, object]] = []
    for code, block_entries in entries.groupby("code", sort=False):
        market_block = by_code.get(code)
        if market_block is None:
            continue
        positions = pd.Series(market_block.index.to_numpy(), index=market_block["date"])
        for entry in block_entries.itertuples(index=False):
            position = positions.get(pd.Timestamp(entry.date))
            if position is None:
                continue
            path = market_block.iloc[int(position) + 1 :].reset_index(drop=True)
            if path.empty or float(path.iloc[0].open) <= 0:
                continue
            records.extend(_replay_one(entry, path))
    return pd.DataFrame(records, columns=[
        "signal_date", "code", "entry_tier", "entry_date", "entry_price", "exit_date", "exit_price",
        "holding_bd", "exit_reason", "realized_return", "policy_id", "evaluation_only", "independent_trade",
    ])


def _replay_one(entry: object, path: pd.DataFrame) -> list[dict[str, object]]:
    entry_price = float(path.iloc[0].open)
    outcomes: dict[str, tuple[pd.Series, str]] = {}
    if len(path) >= 41:
        outcomes["M50_TERMINAL_40BD"] = (path.iloc[40], "TERMINAL_40BD")
        d42 = _d42_if_executable(path, entry_price)
        if d42 is not None:
            outcomes["M50_D42_EXIT_ONLY"] = d42
    d44_failure = False
    if len(path) >= 12:
        proof_path = path.iloc[1:11]
        d44_failure = float(proof_path["high"].max()) / entry_price - 1.0 < 0.15 or float(proof_path["low"].min()) / entry_price - 1.0 <= -0.15
        if d44_failure:
            d44_exit = (path.iloc[11], "D44_PROOF_FAILURE")
            outcomes["M50_D44_PROOF_ONLY"] = d44_exit
            outcomes["M50_D42_D44_COMBINED"] = d44_exit
        elif len(path) >= 41:
            outcomes["M50_D44_PROOF_ONLY"] = (path.iloc[40], "D44_PROOF_PASS_TERMINAL_40BD")
            d42 = _d42_if_executable(path, entry_price)
            if d42 is not None:
                outcomes["M50_D42_D44_COMBINED"] = d42
    records = []
    for policy_id, (exit_row, reason) in outcomes.items():
        exit_price = float(exit_row.open)
        records.append(
            {
                "signal_date": pd.Timestamp(entry.date), "code": str(entry.code).zfill(4),
                "entry_tier": entry.entry_tier, "entry_date": path.iloc[0].date, "entry_price": entry_price,
                "exit_date": exit_row.date, "exit_price": exit_price, "holding_bd": int(exit_row.name),
                "exit_reason": reason, "realized_return": exit_price / entry_price - 1.0,
                "policy_id": policy_id, "evaluation_only": True, "independent_trade": True,
            }
        )
    return records


def _d42_if_executable(path: pd.DataFrame, entry_price: float) -> tuple[pd.Series, str] | None:
    """Return no D42 trade when the rule observes an exit but lacks its next open."""
    try:
        return _d42_exit(path, entry_price)
    except IndexError as exc:
        if "out-of-bounds" not in str(exc):
            raise
        return None
