"""Materialize stateful Portfolio / Execution NAV research candidates.

The frozen equal-M/uncapped input replays exactly.  Authorized research inputs
may instead supply already-admissible decision-time allocation/sizing fractions
without changing trade identities or exits.  Fractional lots, zero costs, and
inherited PIT-proxy market data are explicit.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.job3_rescue_replacement_engine import choose_replacements


INITIAL_CAPITAL = 1_000_000.0
CAP_TOLERANCE = 1e-5
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def execution_cap_with_buffer(formal_g_cap: float, buffer_multiplier: float) -> float:
    if not 0 < buffer_multiplier <= 1:
        raise ValueError("buffer_multiplier must be in (0, 1]")
    return formal_g_cap * buffer_multiplier


def deployment_notionals(new: pd.DataFrame, *, entry_notional: float) -> np.ndarray:
    """Allocate a funded cohort by its already-admissible sizing fractions.

    Equal fractions intentionally replay the frozen equal-M/uncapped baseline
    exactly.  Counterfactual allocation and sizing inputs may change only these
    decision-time fractions; they cannot create capital or exceed the funded
    cohort notional.
    """
    if entry_notional < 0:
        raise ValueError("entry_notional must be non-negative")
    weights = new.sized_allocation_fraction.to_numpy(dtype=float)
    if len(weights) == 0:
        return weights
    if not np.isfinite(weights).all() or (weights <= 0).any():
        raise ValueError("sized allocation fractions must be finite and positive")
    return entry_notional * weights / weights.sum()


def bounded_add_on_notional(*, requested: float, current_code_notional: float, nav_open: float, per_code_ceiling: float) -> float:
    """Bound an add lot by cash/G residual caller and a no-leverage code ceiling."""
    if requested < 0 or current_code_notional < 0 or nav_open < 0 or not 0 < per_code_ceiling <= 1:
        raise ValueError("invalid add-on bounds")
    return max(0.0, min(requested, per_code_ceiling * nav_open - current_code_notional))


def forced_exit_at_first_tradable_open(lots: pd.DataFrame) -> tuple[pd.DataFrame, float]:
    """Liquidate only G=0 locked lots once a source-backed opening row returns."""
    forced = lots.loc[lots.locked_due_g0 & lots.tradable].copy()
    proceeds = float((forced.shares * forced.open_price).sum())
    return lots.drop(index=forced.index).copy(), proceeds


def locked_exposure_at_open(lots: pd.DataFrame) -> tuple[int, float]:
    """Return involuntary G=0 locked lots separately from ordinary cap shortfall."""
    if lots.empty:
        return 0, 0.0
    locked = lots.loc[lots.locked_due_g0.astype(bool)]
    return int(len(locked)), float((locked.shares * locked.open_price).sum())


def reduce_lots_to_cap(lots: pd.DataFrame, *, cap_value: float) -> tuple[pd.DataFrame, float]:
    """Pro-rata opening reduction; it never expands a lot or leaves excess gross."""
    if cap_value < 0:
        raise ValueError("cap_value must be non-negative")
    result = lots.copy()
    if result.empty:
        return result, 0.0
    gross = float((result.shares * result.open_price).sum())
    if gross <= cap_value + 1e-8:
        return result, 0.0
    factor = 0.0 if cap_value == 0 else cap_value / gross
    result["shares"] = result.shares * factor
    return result, gross - float((result.shares * result.open_price).sum())


def reduce_tradable_lots_to_cap(lots: pd.DataFrame, *, cap_value: float) -> tuple[pd.DataFrame, float, float]:
    """Reduce only tradable lots and expose any cap shortfall caused by suspension."""
    if lots.empty:
        return lots.copy(), 0.0, 0.0
    if "tradable" not in lots:
        raise ValueError("lots require a tradable flag")
    result = lots.copy()
    untradable = result.loc[~result.tradable]
    untradable_gross = float((untradable.shares * untradable.open_price).sum())
    tradable = result.loc[result.tradable]
    reduced, sold_value = reduce_lots_to_cap(tradable, cap_value=max(0.0, cap_value - untradable_gross))
    result.loc[reduced.index, "shares"] = reduced.shares
    gross_after = float((result.shares * result.open_price).sum())
    return result, sold_value, max(0.0, gross_after - cap_value)


def _archive_for_year(source: Path, year: int) -> Path:
    return source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")


def _load_trades(path: Path) -> pd.DataFrame:
    trades = pd.read_csv(path, parse_dates=["signal_date", "entry_date", "exit_date"])
    if "yearly_reset_eligibility_exit_date" in trades:
        trades["yearly_reset_eligibility_exit_date"] = pd.to_datetime(trades.yearly_reset_eligibility_exit_date, errors="raise")
    trades["code"] = trades.code.astype(str).str.zfill(4)
    if trades[["signal_date", "entry_date", "exit_date"]].stack().max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 trade input detected")
    required = {"m_score", "allocation_fraction", "sized_allocation_fraction"}
    missing = required.difference(trades.columns)
    if missing:
        raise ValueError(f"trade input missing allocation fields: {sorted(missing)}")
    if not np.isfinite(trades.m_score).all() or (trades.m_score <= 0).any():
        raise ValueError("m_score must be finite and positive")
    if not np.isfinite(trades.allocation_fraction).all() or (trades.allocation_fraction < 0).any():
        raise ValueError("allocation_fraction must be finite and non-negative")
    if not np.isfinite(trades.sized_allocation_fraction).all() or (trades.sized_allocation_fraction < 0).any():
        raise ValueError("sized_allocation_fraction must be finite and non-negative")
    if (trades.sized_allocation_fraction > trades.allocation_fraction + CAP_TOLERANCE).any():
        raise ValueError("sized allocation cannot exceed its allocation fraction")
    return trades.sort_values(["entry_date", "code", "exit_date"]).reset_index(drop=True)


def yearly_reset_trades_for_year(trades: pd.DataFrame, year: int) -> pd.DataFrame:
    """Keep annual eligibility fixed when an exit-only challenger changes exit timing."""
    eligibility_exit = pd.to_datetime(
        trades.get("yearly_reset_eligibility_exit_date", trades.exit_date), errors="raise"
    )
    return trades.loc[trades.entry_date.dt.year.eq(year) & eligibility_exit.dt.year.eq(year)].copy()


def _execution_caps(g_ledger_path: Path, sessions: pd.DatetimeIndex) -> tuple[dict[pd.Timestamp, float], dict[pd.Timestamp, float]]:
    g = pd.read_csv(g_ledger_path, usecols=["decision_date", "current_cap"])
    g["decision_date"] = pd.to_datetime(g.decision_date)
    decision_caps = g.set_index("decision_date").current_cap.to_dict()
    execution: dict[pd.Timestamp, float] = {}
    previous: pd.Timestamp | None = None
    for date in sessions:
        cap = 0.0 if previous is None else decision_caps.get(previous, 0.0)
        execution[date] = 0.0 if pd.isna(cap) else float(cap)
        previous = date
    direct = {date: (0.0 if pd.isna(cap) else float(cap)) for date, cap in decision_caps.items()}
    return execution, direct


def is_next_observable_session(observed_sessions: pd.DatetimeIndex, signal_date: pd.Timestamp, entry_date: pd.Timestamp) -> bool:
    """Match Job79R's code-specific next-observable-open execution semantics."""
    if len(observed_sessions) and signal_date < observed_sessions.min() and entry_date == observed_sessions.min():
        # YEARLY_RESET replays a calendar year independently.  A signal from
        # the preceding year's final session can therefore execute at this
        # year's first observable open without appearing in the local market
        # slice.  It is still the next observable open, not a same-day fill.
        return True
    positions = {date: index for index, date in enumerate(observed_sessions)}
    return positions.get(entry_date) == positions.get(signal_date, -2) + 1


def is_valid_frozen_exit_price(price: float, *, open_price: float, high: float, low: float, close: float) -> bool:
    """Accept a frozen open/close/target/trailing exit only when observable that day."""
    return bool(
        np.isclose(price, open_price)
        or np.isclose(price, close)
        or (low - 1e-8 <= price <= high + 1e-8)
    )


def resolve_exit_execution_price(frozen_price: float, *, open_price: float, high: float, low: float, close: float) -> tuple[float, str]:
    """Retain an observable frozen fill, otherwise use the observed gap open."""
    if is_valid_frozen_exit_price(frozen_price, open_price=open_price, high=high, low=low, close=close):
        return frozen_price, "FROZEN_PRICE_OBSERVED"
    if frozen_price < low:
        return open_price, "GAP_UP_TARGET_OPEN"
    if frozen_price > high:
        return open_price, "GAP_DOWN_STOP_OPEN"
    raise ValueError("unclassifiable frozen exit execution price")


def _assert_trade_timing(trades: pd.DataFrame, market: pd.DataFrame, direct_caps: dict[pd.Timestamp, float]) -> None:
    observed = {
        code: pd.DatetimeIndex(sorted(block.date.unique()))
        for code, block in market.groupby("code", sort=False)
    }
    timing_columns = ["code", "signal_date", "entry_date", "current_cap"]
    if "entry_delay_sessions" in trades:
        timing_columns.append("entry_delay_sessions")
    for row in trades[timing_columns].drop_duplicates().itertuples(index=False):
        schedule = observed.get(row.code, pd.DatetimeIndex([]))
        delay = int(getattr(row, "entry_delay_sessions", 0))
        if delay < 0:
            raise ValueError("negative entry delay")
        if delay == 0:
            timing_ok = is_next_observable_session(schedule, row.signal_date, row.entry_date)
        else:
            original = schedule.get_indexer([row.signal_date])[0]
            entry = schedule.get_indexer([row.entry_date])[0]
            timing_ok = original >= 0 and entry == original + 1 + delay
        if not timing_ok:
            raise ValueError(f"not-next-observable-open timing: {row.code} {row.signal_date.date()} -> {row.entry_date.date()}")
        if not np.isclose(float(row.current_cap), direct_caps.get(row.signal_date, 0.0)):
            raise ValueError(f"G cap mismatch for frozen signal date {row.signal_date.date()}")


def replay_year(trades: pd.DataFrame, market: pd.DataFrame, execution_caps: dict[pd.Timestamp, float], sessions: pd.DatetimeIndex, buffer_multiplier: float, add_orders: pd.DataFrame | None = None, per_code_ceiling: float = 0.10, replacement_margin: float | None = None) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, float | int]]:
    market = market.copy()
    market["date"] = pd.to_datetime(market.date)
    market["code"] = market.code.astype(str).str.zfill(4)
    market = market.dropna(subset=["open", "high", "low", "close"])
    entries = {date: block.copy() for date, block in trades.groupby("entry_date", sort=False)}
    add_by_date = {} if add_orders is None else {date: block.copy() for date, block in add_orders.groupby("entry_date", sort=False)}
    market_days = {date: block.set_index("code") for date, block in market.groupby("date", sort=True)}
    active = pd.DataFrame(columns=["lot_id", "code", "shares", "exit_date", "exit_price", "entry_date", "entry_price", "last_mark_price", "tradable", "locked_due_g0", "locked_since_date", "priority_score"])
    cash = INITIAL_CAPITAL
    nav_rows: list[dict[str, object]] = []
    lot_events: list[dict[str, object]] = []
    reductions: list[dict[str, object]] = []
    next_lot_id = 0
    for date in sessions:
        day = market_days.get(date)
        if day is None:
            day = pd.DataFrame(columns=["open", "close"])
        opening = day.open
        closing = day.close
        if not active.empty:
            exit_mask = active.exit_date.eq(date)
            exiting = active.loc[exit_mask].copy()
            if not exiting.empty:
                exit_open = opening.reindex(exiting.code).to_numpy(dtype=float)
                exit_high = day.high.reindex(exiting.code).to_numpy(dtype=float)
                exit_low = day.low.reindex(exiting.code).to_numpy(dtype=float)
                exit_close = closing.reindex(exiting.code).to_numpy(dtype=float)
                if np.isnan(exit_open).any() or np.isnan(exit_high).any() or np.isnan(exit_low).any() or np.isnan(exit_close).any():
                    raise ValueError(f"missing exit OHLC on {date.date()}")
                resolved = [
                    resolve_exit_execution_price(price, open_price=open_price, high=high, low=low, close=close)
                    for price, open_price, high, low, close in zip(exiting.exit_price.to_numpy(dtype=float), exit_open, exit_high, exit_low, exit_close, strict=True)
                ]
                execution_prices = np.array([item[0] for item in resolved], dtype=float)
                conventions = [item[1] for item in resolved]
                values = exiting.shares.to_numpy(dtype=float) * execution_prices
                cash += float(values.sum())
                lot_events.extend(
                    {
                        "date": date, "event_type": "FROZEN_EXIT", "lot_id": int(row.lot_id), "code": row.code,
                        "shares": float(row.shares), "price": float(execution_price), "frozen_exit_price": float(row.exit_price),
                        "exit_fill_convention": convention, "notional": float(value),
                    }
                    for row, value, execution_price, convention in zip(exiting.itertuples(index=False), values, execution_prices, conventions, strict=True)
                )
                active = active.loc[~exit_mask].copy()
        if active.empty:
            gross_before = 0.0
        else:
            observed_open = opening.reindex(active.code).to_numpy(dtype=float)
            active["tradable"] = ~np.isnan(observed_open)
            active["open_price"] = np.where(active.tradable, observed_open, active.last_mark_price.to_numpy(dtype=float))
            if active.open_price.isna().any():
                raise ValueError(f"missing prior mark for active lot on {date.date()}")
            gross_before = float((active.shares * active.open_price).sum())
        nav_open_pre = cash + gross_before
        cap = execution_cap_with_buffer(execution_caps.get(date, 0.0), buffer_multiplier)
        cap_value = cap * nav_open_pre
        if not active.empty and active.locked_due_g0.astype(bool).any():
            forced, forced_proceeds = forced_exit_at_first_tradable_open(active)
            forced_rows = active.loc[active.locked_due_g0.astype(bool) & active.tradable.astype(bool)]
            if not forced_rows.empty:
                cash += forced_proceeds
                lot_events.extend({"date": date, "event_type": "FIRST_TRADABLE_OPEN_FORCED_EXIT", "lot_id": int(row.lot_id), "code": row.code, "shares": float(row.shares), "price": float(row.open_price), "notional": float(row.shares * row.open_price), "locked_since_date": row.locked_since_date, "locked_duration_calendar_days": int((date - pd.Timestamp(row.locked_since_date)).days)} for row in forced_rows.itertuples(index=False))
                active = forced
        active, reduction_value, cap_shortfall = reduce_tradable_lots_to_cap(active, cap_value=cap_value)
        cash += reduction_value
        untradable_gross = 0.0 if active.empty else float((active.loc[~active.tradable, "shares"] * active.loc[~active.tradable, "open_price"]).sum())
        if cap == 0 and not active.empty:
            newly_locked = ~active.tradable.astype(bool) & ~active.locked_due_g0.astype(bool)
            if newly_locked.any():
                newly_locked_rows = active.loc[newly_locked].copy()
                active.loc[newly_locked, "locked_due_g0"] = True
                active.loc[newly_locked, "locked_since_date"] = date
                lot_events.extend(
                    {"date": date, "event_type": "G0_LOCKED_EXPOSURE", "lot_id": int(row.lot_id), "code": row.code, "shares": float(row.shares), "price": float(row.open_price), "notional": float(row.shares * row.open_price)}
                    for row in newly_locked_rows.itertuples(index=False)
                )
            cap_shortfall = 0.0
        locked_lot_count_open, locked_exposure_open = locked_exposure_at_open(active)
        if reduction_value > 1e-8 or cap_shortfall > 1e-8:
            reductions.append({"date": date, "g_cap": cap, "reduction_notional": reduction_value, "reduced_lot_count": int(active.tradable.sum()), "untradable_gross": untradable_gross, "cap_shortfall": cap_shortfall})
        gross_after_reduction = 0.0 if active.empty else float((active.shares * active.open_price).sum())
        new = entries.get(date, pd.DataFrame())
        replacement_notional = 0.0
        replacement_count = 0
        replacement_codes: set[str] = set()
        if replacement_margin is not None and cap > 0 and gross_after_reduction >= cap_value - 1e-8 and not active.empty and not new.empty:
            incoming = new.sort_values(["m_score", "code"], ascending=[False, True]).drop_duplicates("code", keep="first")
            holdings = active.loc[active.tradable & ~active.locked_due_g0.astype(bool)].groupby("code", as_index=False).priority_score.min()
            for pair in choose_replacements(incoming[["code", "m_score"]].rename(columns={"m_score": "priority_score"}), holdings, margin=replacement_margin).itertuples(index=False):
                outgoing = active.loc[active.code.eq(pair.outgoing_code)].copy()
                candidate = incoming.loc[incoming.code.eq(pair.incoming_code)].iloc[0]
                if outgoing.empty or pd.isna(opening.get(candidate.code)):
                    continue
                proceeds = float((outgoing.shares * outgoing.open_price).sum())
                cash += proceeds
                active = active.loc[~active.code.eq(pair.outgoing_code)].copy()
                gross_after_reduction -= proceeds
                lot_events.extend({"date": date, "event_type": "REPLACEMENT_EXIT", "lot_id": int(row.lot_id), "code": row.code, "shares": float(row.shares), "price": float(row.open_price), "notional": float(row.shares * row.open_price), "replacement_incoming_code": candidate.code} for row in outgoing.itertuples(index=False))
                residual = max(0.0, cap_value - gross_after_reduction)
                notional = min(cash, proceeds, residual, per_code_ceiling * nav_open_pre)
                if notional <= 1e-8:
                    continue
                price = float(opening.loc[candidate.code])
                created = pd.DataFrame([{"code": candidate.code, "exit_date": candidate.exit_date, "exit_price": candidate.exit_price, "entry_date": date, "entry_price": price, "entry_notional": notional, "shares": notional / price, "lot_id": next_lot_id, "last_mark_price": price, "open_price": price, "tradable": True, "locked_due_g0": False, "locked_since_date": pd.NaT, "priority_score": float(candidate.m_score)}])
                next_lot_id += 1
                active = pd.concat([active, created], ignore_index=True)
                cash -= notional; gross_after_reduction += notional; replacement_notional += notional; replacement_count += 1; replacement_codes.add(candidate.code)
                lot_events.append({"date": date, "event_type": "REPLACEMENT_ENTRY", "lot_id": int(created.lot_id.iloc[0]), "code": candidate.code, "shares": float(created.shares.iloc[0]), "price": price, "notional": notional, "replaced_code": pair.outgoing_code})
        if replacement_codes:
            new = new.loc[~new.code.isin(replacement_codes)].copy()
        add = add_by_date.get(date, pd.DataFrame())
        if not add.empty and cap > 0 and not active.empty:
            for order in add.itertuples(index=False):
                held = active.loc[active.code.eq(order.code)]
                if held.empty or pd.isna(opening.get(order.code)):
                    continue
                held_open = opening.reindex(held.code).to_numpy(dtype=float)
                held_prices = np.where(np.isnan(held_open), held.last_mark_price.to_numpy(dtype=float), held_open)
                code_notional = float((held.shares.to_numpy(dtype=float) * held_prices).sum())
                residual = max(0.0, cap_value - gross_after_reduction)
                requested = code_notional * float(order.add_fraction)
                notional = min(cash, residual, bounded_add_on_notional(requested=requested, current_code_notional=code_notional, nav_open=nav_open_pre, per_code_ceiling=per_code_ceiling))
                if notional <= 1e-8: continue
                price=float(opening.loc[order.code]); created=pd.DataFrame([{"code":order.code,"exit_date":order.exit_date,"exit_price":order.exit_price,"entry_date":date,"entry_price":price,"entry_notional":notional,"shares":notional/price,"lot_id":next_lot_id,"last_mark_price":price,"tradable":True,"locked_due_g0":False,"locked_since_date":pd.NaT,"priority_score":float(held.priority_score.min())}]); next_lot_id+=1
                active=pd.concat([active.drop(columns=["open_price"],errors="ignore"),created],ignore_index=True); cash-=notional; gross_after_reduction+=notional
                lot_events.append({"date":date,"event_type":"I_CONFIRMED_REPEAT_ADD","lot_id":int(created.lot_id.iloc[0]),"code":order.code,"shares":float(created.shares.iloc[0]),"price":price,"notional":notional})
        funded_count = 0
        entry_notional = 0.0
        if not new.empty and cap > 0:
            residual_capital = max(0.0, cap_value - gross_after_reduction)
            entry_notional = min(cash, residual_capital)
            if entry_notional > 1e-8:
                frozen_equal_uncapped = bool(
                    new.m_score.eq(1.0).all()
                    and np.allclose(new.sized_allocation_fraction, new.allocation_fraction)
                )
                deployable = new if frozen_equal_uncapped else new.loc[new.sized_allocation_fraction > 0].copy()
                if deployable.empty:
                    entry_notional = 0.0
                else:
                    entry_prices = opening.reindex(deployable.code).to_numpy(dtype=float)
                    if np.isnan(entry_prices).any() or not np.allclose(entry_prices, deployable.entry_price.to_numpy(dtype=float)):
                        raise ValueError(f"frozen entry-price mismatch on {date.date()}")
                    entry_notionals = (
                        np.full(len(deployable), entry_notional / len(deployable))
                        if frozen_equal_uncapped
                        else deployment_notionals(deployable, entry_notional=entry_notional)
                    )
                    created = deployable[["code", "exit_date", "exit_price", "entry_date", "entry_price"]].copy()
                    created["entry_notional"] = entry_notionals
                    created["shares"] = entry_notionals / entry_prices
                    created["lot_id"] = np.arange(next_lot_id, next_lot_id + len(created), dtype=int)
                    next_lot_id += len(created)
                    created["last_mark_price"] = created.entry_price
                    created["tradable"] = True
                    created["locked_due_g0"] = False
                    created["locked_since_date"] = pd.NaT
                    created["priority_score"] = deployable.m_score.to_numpy(dtype=float)
                    active = pd.concat([active.drop(columns=["open_price"], errors="ignore"), created], ignore_index=True)
                    cash -= entry_notional
                    funded_count = len(created)
                    lot_events.extend(
                        {
                            "date": date, "event_type": "FROZEN_ENTRY", "lot_id": int(row.lot_id), "code": row.code,
                            "shares": float(row.shares), "price": float(row.entry_price), "notional": float(row.entry_notional),
                        }
                        for row in created.itertuples(index=False)
                    )
        if active.empty:
            gross_close = 0.0
        else:
            close_prices = closing.reindex(active.code).to_numpy(dtype=float)
            active["last_mark_price"] = np.where(np.isnan(close_prices), active.last_mark_price.to_numpy(dtype=float), close_prices)
            if active.last_mark_price.isna().any():
                raise ValueError(f"missing prior close mark for active lot on {date.date()}")
            gross_close = float((active.shares.to_numpy(dtype=float) * active.last_mark_price.to_numpy(dtype=float)).sum())
        locked_lot_count_close = 0 if active.empty else int(active.locked_due_g0.astype(bool).sum())
        locked_exposure_close = 0.0 if active.empty else float((active.loc[active.locked_due_g0.astype(bool), "shares"] * active.loc[active.locked_due_g0.astype(bool), "last_mark_price"]).sum())
        nav_close = cash + gross_close
        gross_open = gross_after_reduction + entry_notional
        nav_rows.append(
            {
                "date": date, "g_cap_for_open": cap, "opening_nav": nav_open_pre, "cash_close": cash,
                "gross_open": gross_open, "gross_close": gross_close, "nav_close": nav_close,
                "funded_entry_count": funded_count, "entry_notional": entry_notional, "replacement_entry_count": replacement_count, "replacement_entry_notional": replacement_notional,
                "cap_reduction_notional": reduction_value, "untradable_gross_open": untradable_gross,
                "locked_lot_count_open": locked_lot_count_open, "locked_exposure_open": locked_exposure_open,
                "locked_lot_count_close": locked_lot_count_close, "locked_exposure_close": locked_exposure_close,
                "cap_shortfall": cap_shortfall, "open_cap_invariant": cap_shortfall <= CAP_TOLERANCE,
            }
        )
    nav = pd.DataFrame(nav_rows)
    nav["drawdown"] = nav.nav_close / nav.nav_close.cummax() - 1.0
    events = pd.DataFrame(lot_events)
    reduction_frame = pd.DataFrame(reductions)
    stats = {
        "starting_capital": INITIAL_CAPITAL,
        "year_end_value": float(nav.nav_close.iloc[-1]),
        "yearly_return": float(nav.nav_close.iloc[-1] / INITIAL_CAPITAL - 1.0),
        "mdd": float(nav.drawdown.min()),
        "mean_gross_utilization": float((nav.gross_close / nav.nav_close).mean()),
        "mean_idle_cash": float((nav.cash_close / nav.nav_close).mean()),
        "funded_entry_lots": int((events.event_type == "FROZEN_ENTRY").sum()) if not events.empty else 0,
        "frozen_exit_lots": int((events.event_type == "FROZEN_EXIT").sum()) if not events.empty else 0,
        "gap_price_adjusted_exit_lots": int((events.exit_fill_convention.isin(["GAP_UP_TARGET_OPEN", "GAP_DOWN_STOP_OPEN"])).sum()) if not events.empty and "exit_fill_convention" in events else 0,
        "entry_notional": float(nav.entry_notional.sum()),
        "exit_notional": float(events.loc[events.event_type.eq("FROZEN_EXIT"), "notional"].sum()) if not events.empty else 0.0,
        "cap_reduction_notional": float(nav.cap_reduction_notional.sum()),
        "maximum_cap_shortfall": float(nav.cap_shortfall.max()),
        "cap_shortfall_sessions": int((nav.cap_shortfall > CAP_TOLERANCE).sum()),
        "g0_locked_exposure_lots": int((events.event_type == "G0_LOCKED_EXPOSURE").sum()) if not events.empty else 0,
        "forced_exit_lots": int((events.event_type == "FIRST_TRADABLE_OPEN_FORCED_EXIT").sum()) if not events.empty else 0,
        "maximum_locked_exposure": float(nav.locked_exposure_open.max()),
        "locked_exposure_sessions": int((nav.locked_exposure_open > CAP_TOLERANCE).sum()),
        "maximum_locked_duration_calendar_days": int(events.loc[events.event_type.eq("FIRST_TRADABLE_OPEN_FORCED_EXIT"), "locked_duration_calendar_days"].max()) if not events.empty and (events.event_type == "FIRST_TRADABLE_OPEN_FORCED_EXIT").any() else 0,
        "replacement_entry_lots": int((events.event_type == "REPLACEMENT_ENTRY").sum()) if not events.empty else 0,
        "replacement_exit_lots": int((events.event_type == "REPLACEMENT_EXIT").sum()) if not events.empty else 0,
        "turnover_notional": float(nav.entry_notional.sum() + nav.replacement_entry_notional.sum() + (events.loc[events.event_type.isin(["FROZEN_EXIT", "REPLACEMENT_EXIT"]), "notional"].sum() if not events.empty else 0.0) + nav.cap_reduction_notional.sum()),
        "sessions": int(len(nav)),
        "all_open_cap_invariants_pass": bool(nav.open_cap_invariant.all()),
    }
    return nav, events, reduction_frame, stats


def run(trades_path: Path, g_ledger_path: Path, source: Path, output_dir: Path, buffer_multiplier: float = 1.0, add_orders_path: Path | None = None, per_code_ceiling: float = 0.10, replacement_margin: float | None = None) -> None:
    trades = _load_trades(trades_path)
    add_orders = None if add_orders_path is None else pd.read_csv(add_orders_path, parse_dates=["signal_date", "entry_date", "exit_date"], low_memory=False)
    if add_orders is not None:
        add_orders["code"] = add_orders.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    output_dir.mkdir(parents=True, exist_ok=True)
    all_nav: list[pd.DataFrame] = []
    all_events: list[pd.DataFrame] = []
    all_reductions: list[pd.DataFrame] = []
    annual: list[dict[str, float | int]] = []
    excluded_cross_year = int((trades.entry_date.dt.year.ne(trades.exit_date.dt.year)).sum())
    for year in range(2017, 2026):
        market = load_nested_yearly_market_csv(_archive_for_year(source, year), year)
        market["date"] = pd.to_datetime(market.date)
        sessions = pd.DatetimeIndex(sorted(market.date.unique()))
        execution_caps, direct_caps = _execution_caps(g_ledger_path, sessions)
        year_trades = yearly_reset_trades_for_year(trades, year)
        _assert_trade_timing(year_trades, market, direct_caps)
        relevant_codes = set(year_trades.code)
        market = market.loc[market.code.astype(str).str.zfill(4).isin(relevant_codes)].copy() if relevant_codes else market.iloc[0:0].copy()
        if year_trades.empty:
            dates = sessions
            nav = pd.DataFrame({"date": dates, "g_cap_for_open": [execution_caps[d] for d in dates]})
            nav["opening_nav"] = INITIAL_CAPITAL; nav["cash_close"] = INITIAL_CAPITAL
            nav["gross_open"] = 0.0; nav["gross_close"] = 0.0; nav["nav_close"] = INITIAL_CAPITAL
            nav["funded_entry_count"] = 0; nav["entry_notional"] = 0.0; nav["cap_reduction_notional"] = 0.0; nav["untradable_gross_open"] = 0.0; nav["locked_lot_count_open"] = 0; nav["locked_exposure_open"] = 0.0; nav["locked_lot_count_close"] = 0; nav["locked_exposure_close"] = 0.0; nav["cap_shortfall"] = 0.0
            nav["open_cap_invariant"] = True; nav["drawdown"] = 0.0
            events = pd.DataFrame(); reductions = pd.DataFrame()
            stats = {"starting_capital": INITIAL_CAPITAL, "year_end_value": INITIAL_CAPITAL, "yearly_return": 0.0, "mdd": 0.0, "mean_gross_utilization": 0.0, "mean_idle_cash": 1.0, "funded_entry_lots": 0, "frozen_exit_lots": 0, "gap_price_adjusted_exit_lots": 0, "entry_notional": 0.0, "exit_notional": 0.0, "cap_reduction_notional": 0.0, "maximum_cap_shortfall": 0.0, "cap_shortfall_sessions": 0, "g0_locked_exposure_lots": 0, "forced_exit_lots": 0, "maximum_locked_exposure": 0.0, "locked_exposure_sessions": 0, "maximum_locked_duration_calendar_days": 0, "replacement_entry_lots": 0, "replacement_exit_lots": 0, "turnover_notional": 0.0, "sessions": int(len(nav)), "all_open_cap_invariants_pass": True}
        else:
            year_add = None if add_orders is None else add_orders.loc[add_orders.entry_date.dt.year.eq(year)].copy()
            nav, events, reductions, stats = replay_year(year_trades, market, execution_caps, sessions, buffer_multiplier, year_add, per_code_ceiling, replacement_margin)
        nav["year"] = year
        if not events.empty:
            events["year"] = year
        if not reductions.empty:
            reductions["year"] = year
        all_nav.append(nav); all_events.append(events); all_reductions.append(reductions)
        annual.append({"year": year, **stats, "frozen_trade_identities_in_year": int(len(year_trades))})
    annual_frame = pd.DataFrame(annual)
    nav_frame = pd.concat(all_nav, ignore_index=True)
    events_frame = pd.concat([x for x in all_events if not x.empty], ignore_index=True) if any(not x.empty for x in all_events) else pd.DataFrame()
    reductions_frame = pd.concat([x for x in all_reductions if not x.empty], ignore_index=True) if any(not x.empty for x in all_reductions) else pd.DataFrame()
    annual_frame.to_csv(output_dir / "yearly_reset_portfolio_profit_sum.csv", index=False)
    nav_frame.to_csv(output_dir / "daily_mark_to_market_nav.csv.gz", index=False, compression="gzip")
    events_frame.to_csv(output_dir / "executed_lot_events.csv.gz", index=False, compression="gzip")
    reductions_frame.to_csv(output_dir / "cap_reduction_events.csv.gz", index=False, compression="gzip")
    manifest = {
        "basis": "TRUE_STATEFUL_DAILY_MARK_TO_MARKET_YEARLY_RESET_PORTFOLIO_NAV__FRACTIONAL_ZERO_COST_RESEARCH_EXECUTION",
        "status": "CANDIDATE_EVALUATED_NOT_LIFECYCLE_FREEZE",
        "uses_2026_outcomes": False,
        "composition_lock": "COMPOSITION_027",
        "g_outer_cap_candidate": "LIGHT_SWITCH_015",
        "allocation_candidate": "EQUAL_SCORE_BASELINE",
        "sizing_candidate": "UNCAPPED_EQUAL_M_BASELINE",
        "replacement_margin": replacement_margin,
        "execution_buffer_multiplier": buffer_multiplier,
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "trade_input_sha256": sha256(trades_path),
        "g_ledger_sha256": sha256(g_ledger_path),
        "market_archive_sha256": {str(_archive_for_year(source, year).name): sha256(_archive_for_year(source, year)) for year in (2017, 2022)},
        "excluded_cross_year_frozen_identities": excluded_cross_year,
        "all_open_cap_invariants_pass": bool(annual_frame.all_open_cap_invariants_pass.all()),
        "maximum_cap_shortfall": float(annual_frame.maximum_cap_shortfall.max()),
        "cap_shortfall_sessions": int(annual_frame.cap_shortfall_sessions.sum()),
        "gap_price_adjusted_exit_lots": int(annual_frame.gap_price_adjusted_exit_lots.sum()),
        "g0_locked_exposure_lots": int(annual_frame.g0_locked_exposure_lots.sum()),
        "forced_exit_lots": int(annual_frame.forced_exit_lots.sum()),
        "locked_exposure_sessions": int(annual_frame.locked_exposure_sessions.sum()),
        "maximum_locked_exposure": float(annual_frame.maximum_locked_exposure.max()),
        "maximum_locked_duration_calendar_days": int(annual_frame.maximum_locked_duration_calendar_days.max()),
        "mean_year_end_value": float(annual_frame.year_end_value.mean()),
        "profit_sum_ntd": float((annual_frame.year_end_value - INITIAL_CAPITAL).sum()),
    }
    (output_dir / "portfolio_nav_result.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--g-ledger", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--execution-buffer-multiplier", type=float, default=1.0)
    parser.add_argument("--add-orders", type=Path)
    parser.add_argument("--per-code-ceiling", type=float, default=0.10)
    parser.add_argument("--replacement-margin", type=float)
    args = parser.parse_args()
    run(args.trades, args.g_ledger, args.source, args.output_dir, args.execution_buffer_multiplier, args.add_orders, args.per_code_ceiling, args.replacement_margin)
