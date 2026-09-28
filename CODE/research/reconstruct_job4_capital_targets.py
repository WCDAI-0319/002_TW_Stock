"""Read-only reconstruction of exact pre-order target weights from saved NAV.

Uses the same target function and the previous close's executed share inventory.
No outcome label enters targets, and this module never changes replay actions.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research.run_job2_block_g_portfolio_nav import INITIAL_CAPITAL, yearly_reset_trades_for_year
from CODE.research.run_job4_target_weight_portfolio import compute_code_targets
from CODE.research.run_job4_capital_priority import ROOT, load_carrier, priority_scores


def reconstruct_year(trades: pd.DataFrame, market: pd.DataFrame, nav: pd.DataFrame,
                     exposure: pd.DataFrame, g: pd.DataFrame) -> dict:
    nav = nav.copy()
    nav["date"] = pd.to_datetime(nav.date)
    exposure = exposure.copy()
    exposure["date"] = pd.to_datetime(exposure.date)
    exposure["code"] = exposure.code.astype(str).str.zfill(4)
    market = market.copy()
    market["date"] = pd.to_datetime(market.date)
    market["code"] = market.code.astype(str).str.zfill(4)
    year = int(nav.date.iloc[0].year)
    rows = yearly_reset_trades_for_year(trades, year).copy()
    rows["priority_identity"] = np.arange(len(rows))
    entries = {date: group for date, group in rows.groupby("entry_date", sort=False)}
    exits = {date: group for date, group in rows.groupby("exit_date", sort=False)}
    days = {date: group.set_index("code") for date, group in market.groupby("date", sort=False)}
    exp_days = {date: group for date, group in exposure.groupby("date", sort=False)}
    states = gxm._state_map(g, pd.DatetimeIndex(nav.date)).set_index("date")
    active: dict[str, dict[int, float]] = {}
    shares: dict[str, float] = {}
    last_mark: dict[str, float] = {}
    cash = float(INITIAL_CAPITAL)
    weights: list[float] = []
    max_open_error = 0.0
    max_close_error = 0.0
    max_target_cap_error = 0.0
    locked_days = 0
    for item in nav.itertuples(index=False):
        date = item.date
        for row in exits.get(date, pd.DataFrame()).itertuples(index=False):
            book = active.get(str(row.code).zfill(4))
            if book is not None:
                book.pop(row.priority_identity, None)
                if not book:
                    active.pop(str(row.code).zfill(4), None)
        for row in entries.get(date, pd.DataFrame()).itertuples(index=False):
            active.setdefault(str(row.code).zfill(4), {})[row.priority_identity] = float(row.m_score)
        day = days.get(date, pd.DataFrame(columns=["open", "close"]))
        opening = day.open if "open" in day else pd.Series(dtype=float)
        closing = day.close if "close" in day else pd.Series(dtype=float)
        current = []
        for code in sorted(set(shares) | set(active)):
            open_price = opening.get(code, np.nan)
            tradable = bool(np.isfinite(open_price) and open_price > 0)
            mark = float(open_price) if tradable else last_mark.get(code, np.nan)
            notional = shares.get(code, 0.0) * mark if np.isfinite(mark) else 0.0
            current.append((code, notional, tradable))
        current_frame = pd.DataFrame(current, columns=["code", "current_notional", "tradable"])
        expected_open = cash + float(current_frame.current_notional.sum())
        max_open_error = max(max_open_error, abs(expected_open - float(item.opening_nav)))
        if not np.isclose(expected_open, float(item.opening_nav), atol=1e-4, rtol=0):
            raise ValueError(f"PREORDER_OPEN_NAV_RECONCILIATION_FAILED {year} {date}")
        valid = pd.DataFrame([(code, max(book.values())) for code, book in active.items()], columns=["code", "score"])
        targets = compute_code_targets(current_frame, valid, nav=float(item.opening_nav), g_cap=float(item.g_cap_for_open))
        state = str(states.loc[date, "g_state_for_open"])
        ceiling = .01 if state in {"YELLOW", "ORANGE"} else 1.0
        movable = targets.tradable & ~targets.locked
        targets.loc[movable, "target_notional"] = targets.loc[movable, "target_notional"].clip(upper=float(item.opening_nav) * ceiling)
        locked = float(targets.loc[targets.locked, "target_notional"].sum())
        locked_days += int(locked > 0)
        allowed = float(item.g_cap_for_open) * float(item.opening_nav)
        target_sum = float(targets.target_notional.sum())
        max_target_cap_error = max(max_target_cap_error, max(0.0, target_sum - max(allowed, locked)))
        if target_sum > max(allowed, locked) + 1e-4:
            raise ValueError(f"PREORDER_TARGET_CAP_FAILED {year} {date}")
        if float(item.opening_nav) > 0:
            weights.extend((targets.loc[targets.target_notional.gt(0), "target_notional"] /
                            float(item.opening_nav)).astype(float).tolist())
        actual = exp_days.get(date)
        if actual is None:
            actual = pd.DataFrame(columns=["code", "notional"])
        close_sum = float(actual.notional.sum())
        max_close_error = max(max_close_error, abs(close_sum - float(item.gross_close)))
        if not np.isclose(close_sum, float(item.gross_close), atol=1e-4, rtol=0):
            raise ValueError(f"SAVED_CLOSE_EXPOSURE_RECONCILIATION_FAILED {year} {date}")
        next_shares = {}
        for row in actual.itertuples(index=False):
            code = str(row.code).zfill(4)
            close_price = closing.get(code, np.nan)
            mark = float(close_price) if np.isfinite(close_price) and close_price > 0 else last_mark.get(code, np.nan)
            if not np.isfinite(mark) or mark <= 0:
                raise ValueError(f"MISSING_EXECUTED_CLOSE_MARK {year} {date} {code}")
            next_shares[code] = float(row.notional) / mark
            last_mark[code] = mark
        shares = next_shares
        cash = float(item.cash_close)
    if not weights:
        raise ValueError("NO_POSITIVE_TARGETS")
    result = {"year": year, "positive_target_rows": len(weights),
              "target_weight_p50": float(np.quantile(weights, .50)),
              "target_weight_p90": float(np.quantile(weights, .90)),
              "target_weight_p95": float(np.quantile(weights, .95)),
              "target_weight_max": float(np.max(weights)),
              "max_open_nav_reconciliation_ntd": max_open_error,
              "max_close_exposure_reconciliation_ntd": max_close_error,
              "max_target_cap_error_ntd": max_target_cap_error,
              "locked_exposure_days": locked_days,
              "sessions": len(nav), "weights": weights}
    return result


def main() -> None:
    v3, select, yellow, original, labels, markets = load_carrier()
    choice = json.loads((ROOT / "interaction_choice.json").read_text())
    carriers = {"V3_GLOBAL": v3, "V3_SELECT075_REPLACEMENT": select}
    carriers.update({"TIER_" + mode + "_SIGNAL_PIT": priority_scores(select, tier_mode=mode, repeat_schedule=None)
                     for mode in ("I_ONLY", "TIER_ONLY", "I_X_TIER")})
    carriers.update({"REPEAT_" + schedule + "_SIGNAL_PIT": priority_scores(select, tier_mode=None, repeat_schedule=schedule)
                     for schedule in ("SECOND_ONLY_025", "DIMINISHING_050_025")})
    carriers[choice["candidate_id"]] = priority_scores(select, tier_mode=choice["tier_mode"], repeat_schedule=choice["repeat_schedule"])
    summary = []
    for name, rows in carriers.items():
        all_weights = []
        yearly = []
        for year in range(2018, 2026):
            dest = ROOT / "replays" / name
            nav = pd.read_csv(dest / "nav" / f"{year}.csv", parse_dates=["date"])
            exp = pd.read_csv(dest / "exposure" / f"{year}.csv.gz", dtype={"code": str}, parse_dates=["date"])
            result = reconstruct_year(rows, markets[year], nav, exp, yellow)
            all_weights.extend(result.pop("weights"))
            yearly.append(result)
            print("TARGET_YEAR_DONE " + name + " " + str(year), flush=True)
        item = {"candidate_id": name, "target_weight_p50": float(np.quantile(all_weights, .50)),
                "target_weight_p90": float(np.quantile(all_weights, .90)),
                "target_weight_p95": float(np.quantile(all_weights, .95)),
                "target_weight_max": float(np.max(all_weights)),
                "positive_target_rows": len(all_weights),
                "max_open_nav_reconciliation_ntd": max(row["max_open_nav_reconciliation_ntd"] for row in yearly),
                "max_close_exposure_reconciliation_ntd": max(row["max_close_exposure_reconciliation_ntd"] for row in yearly),
                "max_target_cap_error_ntd": max(row["max_target_cap_error_ntd"] for row in yearly),
                "locked_exposure_days": sum(row["locked_exposure_days"] for row in yearly)}
        summary.append(item)
        (ROOT / "replays" / name / "preorder_target_weight_audit.json").write_text(
            json.dumps({"task_id": "JOB4-V3-CAPITAL-PRIORITY-COVERAGE-CLOSURE-20260928", **item,
                        "by_year": yearly,
                        "method": "previous_close_executed_shares_plus_current_open_market_and_identical_compute_code_targets",
                        "not_replay_mutation": True}, indent=2) + "\n")
    summary_frame = pd.DataFrame(summary)
    summary_frame.to_csv(ROOT / "preorder_target_weight_comparison.csv", index=False)
    comparison_path = ROOT / "missing_mechanism_replay_comparison.csv"
    comparison = pd.read_csv(comparison_path)
    if set(comparison.candidate_id) != set(summary_frame.candidate_id):
        raise ValueError("TARGET_AUDIT_COMPARISON_IDENTITY_MISMATCH")
    target_columns = [column for column in summary_frame.columns if column != "candidate_id"]
    comparison = comparison.drop(columns=[column for column in target_columns if column in comparison.columns])
    comparison.merge(summary_frame, on="candidate_id", how="left", validate="one_to_one").to_csv(comparison_path, index=False)


if __name__ == "__main__":
    main()
