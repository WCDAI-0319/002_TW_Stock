"""Bounded Job3 G-participation and I/M-concentration research on the corrected target engine.

All feature inputs are observable by signal close for next-observable-open use.
The only future-derived values are labels in the separately written diagnostic
feature-separability table and hindsight leader audit, never in candidate scores.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from CODE.monster50.feature_snapshot import build_feature_snapshot
from CODE.research import run_job4_im_addreduce_lifecycle as im
from CODE.research.build_job4_target_weight_evidence import _active_code_days, label_leaders
from CODE.research.build_job3_rescue_conviction_v2 import WEIGHTS as CONVICTION_WEIGHTS
from CODE.research.build_job3_rescue_conviction_v2 import build_conviction_score_v2
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.run_job2_block_g_portfolio_nav import (
    INITIAL_CAPITAL,
    _archive_for_year,
    _assert_trade_timing,
    _execution_caps,
    yearly_reset_trades_for_year,
)
from CODE.research.run_job4_target_weight_portfolio import replay_year_target_weight


DEFAULT_TRADES = Path("DATA/derived/job4_im_addreduce_lifecycle_20260926/c_dynamic_trend20/candidate_trades.csv.gz")
DEFAULT_G = Path("DATA/derived/job2_block_e/allocation_candidates_20260921_v3/light_switch_015_replay/daily_g_ledger_2017_2025.csv")
DEFAULT_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
DEFAULT_OUTPUT = Path("DATA/derived/job3_general_solution_20260927")
BENCHMARK = Path("DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv")
CODE_PNL_REFERENCE = Path("DATA/derived/job4_im_addreduce_lifecycle_20260926/e_code_pnl_attribution.csv")
CURRENT_IM_FAMILY = "RET20_M_X_ALLOCATION034_M_X_REVENUE_I"
G_PROFILES = ("CURRENT", "RELAX_005", "RELAX_010", "NO_G_CAP_UPPER_BOUND")
POWER_PROFILES = {"CURRENT_IM": 1.0, "IM_POWER_WEAK_080": 0.8, "IM_POWER_STRONG_120": 1.2}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_markets(source: Path) -> dict[int, pd.DataFrame]:
    markets: dict[int, pd.DataFrame] = {}
    for year in range(2017, 2026):
        market = load_nested_yearly_market_csv(_archive_for_year(source, year), year)
        market["date"] = pd.to_datetime(market.date, errors="raise")
        if market.date.dt.year.gt(2025).any():
            raise ValueError("sealed 2026 market row detected")
        market["code"] = market.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
        markets[year] = market
    return markets


def technical_panel(markets: dict[int, pd.DataFrame]) -> pd.DataFrame:
    prices = pd.concat(markets.values(), ignore_index=True)
    base = build_feature_snapshot(prices)
    raw = prices.loc[:, ["date", "code", "close"]].copy()
    raw = raw.sort_values(["code", "date"])
    parts: list[pd.DataFrame] = []
    for _, block in raw.groupby("code", sort=False):
        close = pd.to_numeric(block.close, errors="coerce")
        daily = close.pct_change()
        path = daily.abs().rolling(20, min_periods=20).sum()
        direction = close.pct_change(20).abs()
        efficiency = direction.div(path.where(path.gt(0)))
        parts.append(pd.DataFrame({"date": block.date.values, "code": block.code.values,
                                   "trend_efficiency": efficiency.values}))
    trend = pd.concat(parts, ignore_index=True)
    return base.merge(trend, on=["date", "code"], how="left", validate="one_to_one")


def _auc_for_bottom(values: pd.Series, bottom: pd.Series) -> tuple[float, str]:
    mask = values.notna() & bottom.notna()
    x = values.loc[mask].astype(float)
    y = bottom.loc[mask].astype(bool)
    positives = int(y.sum())
    negatives = int((~y).sum())
    if positives == 0 or negatives == 0:
        return np.nan, "UNAVAILABLE"
    rank = x.rank(method="average")
    auc_high = (rank[y].sum() - positives * (positives + 1) / 2) / (positives * negatives)
    auc_low = 1.0 - auc_high
    if auc_low >= auc_high:
        return float(auc_low), "LOWER_VALUE_PREDICTS_BOTTOM_HALF"
    return float(auc_high), "HIGHER_VALUE_PREDICTS_BOTTOM_HALF"


def feature_separability(
    trades: pd.DataFrame, panel: pd.DataFrame, output_dir: Path
) -> pd.DataFrame:
    outcomes = pd.read_csv(CODE_PNL_REFERENCE, dtype={"code": str})
    outcomes["code"] = outcomes.code.astype(str).str.zfill(4)
    outcomes["year"] = outcomes.year.astype(int)
    rows = trades.copy()
    rows["signal_date"] = pd.to_datetime(rows.signal_date, errors="raise")
    rows["code"] = rows.code.astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(4)
    rows["year"] = rows.signal_date.dt.year
    # Recompute technical values from the certified close-only panel rather than
    # accidentally inheriting similarly named carrier fields through merge suffixes.
    rows = rows.drop(columns=["ret10", "ret20", "vol20", "volume_ratio_5_20"], errors="ignore")
    rows = rows.merge(panel, left_on=["signal_date", "code"], right_on=["date", "code"],
                      how="left", validate="many_to_one")
    rows["repeat_strength"] = pd.to_numeric(rows.prior_same_code_state_10_sessions, errors="coerce").fillna(0)
    rows["weak_repeat_flag"] = rows.d72_weak_repeat_pressure.fillna(False).astype(float)
    rows["warning_block_flag"] = rows.d69_block.fillna(False).astype(float)
    rows["revenue_confirmed_flag"] = rows.i_revenue_confirmed.fillna(False).astype(float)
    fields = ["ret20_percentile", "ret20", "ret10", "vol20", "volume_ratio_5_20",
              "trend_efficiency", "revenue_confirmed_flag", "repeat_strength",
              "weak_repeat_flag", "warning_block_flag"]
    rows["ret20_percentile"] = pd.to_numeric(rows.ret20_percentile, errors="coerce")
    for field in fields:
        rows[field] = pd.to_numeric(rows[field], errors="coerce")
    per_code = rows.groupby(["year", "code"], as_index=False)[fields].mean()
    per_code = per_code.merge(outcomes[["year", "code", "captured_price_pnl_ntd"]],
                              on=["year", "code"], how="inner", validate="one_to_one")
    records: list[dict[str, Any]] = []
    for year, block in per_code.groupby("year", sort=True):
        pnl = block.captured_price_pnl_ntd
        bottom = pnl.le(pnl.median())
        drag = float(pnl.loc[bottom].sum())
        for field in fields:
            values = block[field]
            auc, direction = _auc_for_bottom(values, bottom)
            valid = values.notna()
            bottom_valid = bottom & valid
            other_valid = (~bottom) & valid
            q25 = values.loc[valid].quantile(0.25) if valid.any() else np.nan
            bottom_in_low_q = float(bottom[valid & values.le(q25)].mean()) if valid.any() else np.nan
            records.append({
                "year": int(year), "feature": field, "codes": int(valid.sum()),
                "bottom_half_codes": int(bottom_valid.sum()), "separation_auc": auc,
                "best_direction": direction,
                "bottom_mean": float(values.loc[bottom_valid].mean()) if bottom_valid.any() else np.nan,
                "other_mean": float(values.loc[other_valid].mean()) if other_valid.any() else np.nan,
                "bottom_low_quartile_enrichment": bottom_in_low_q,
                "bottom_half_code_pnl_drag_ntd": drag,
                "outcome_label": "CAPTURED_PRICE_PNL_BOTTOM_HALF__DIAGNOSTIC_ONLY",
                "feature_timing": "SIGNAL_DATE_CLOSE_AVAILABLE_BEFORE_NEXT_OPEN",
            })
    result = pd.DataFrame(records)
    output_dir.mkdir(parents=True, exist_ok=True)
    result.to_csv(output_dir / "feature_separability_by_year.csv", index=False)
    per_code.to_csv(output_dir / "decision_time_features_by_code_year.csv.gz", index=False, compression="gzip")
    return result


def make_g_profile(base: pd.DataFrame, profile: str) -> pd.DataFrame:
    if profile not in G_PROFILES:
        raise ValueError(f"unknown G profile: {profile}")
    g = base.copy()
    original = pd.to_numeric(g.current_cap, errors="raise")
    state = g.g_state.astype(str).str.upper()
    if profile == "RELAX_005":
        g["current_cap"] = np.where(state.isin(["YELLOW", "ORANGE"]) & original.gt(0),
                                    np.minimum(1.0, original + 0.05), original)
    elif profile == "RELAX_010":
        g["current_cap"] = np.where(state.isin(["YELLOW", "ORANGE"]) & original.gt(0),
                                    np.minimum(1.0, original + 0.10), original)
    elif profile == "NO_G_CAP_UPPER_BOUND":
        g["current_cap"] = 1.0
    red = state.eq("RED")
    if profile in {"RELAX_005", "RELAX_010"} and (g.loc[red, "current_cap"] != 0).any():
        raise ValueError("bounded G relaxation must keep RED at zero")
    numeric_cap = pd.to_numeric(g.current_cap)
    if (numeric_cap.notna() & ~numeric_cap.between(0.0, 1.0)).any():
        raise ValueError("G cap profile outside [0, 1]")
    return g


def concentration_scores(
    base_scores: pd.DataFrame, *, candidate_id: str, power: float = 1.0,
    conviction_features: pd.DataFrame | None = None, low_conviction_factor: float | None = None,
) -> pd.DataFrame:
    if not 0.70 <= power <= 1.30:
        raise ValueError("score power must stay in the bounded [0.70, 1.30] neighborhood")
    rows = base_scores.copy()
    score = pd.to_numeric(rows.m_score, errors="raise").pow(power)
    if conviction_features is not None:
        clean_rows = rows.drop(columns=list(CONVICTION_WEIGHTS), errors="ignore")
        conv = build_conviction_score_v2(clean_rows, conviction_features, weights=CONVICTION_WEIGHTS)
        rows["conviction_score_v2"] = conv.conviction_score_v2.to_numpy()
        if low_conviction_factor is not None:
            if not 0.25 <= low_conviction_factor <= 0.75:
                raise ValueError("low-conviction factor must be bounded [0.25, 0.75]")
            pct = rows.groupby("signal_date").conviction_score_v2.rank(method="average", pct=True)
            score = score * np.where(pct <= 0.25, low_conviction_factor, 1.0)
        else:
            score = pd.to_numeric(conv.m_score, errors="raise")
    rows["m_score"] = score.astype(float)
    if (~np.isfinite(rows.m_score) | rows.m_score.le(0)).any():
        raise ValueError("candidate M score must be positive and finite")
    denominator = rows.groupby("signal_date").m_score.transform("sum")
    rows["allocation_fraction"] = rows.current_cap * rows.m_score / denominator
    rows["sized_allocation_fraction"] = rows.allocation_fraction
    rows["allocation_candidate_id"] = candidate_id
    rows["im_candidate_id"] = candidate_id
    return rows


def _price_pnl_by_code(
    events: pd.DataFrame, market: pd.DataFrame, sessions: pd.DatetimeIndex
) -> pd.DataFrame:
    if events.empty:
        return pd.DataFrame(columns=["code", "captured_price_pnl_ntd"])
    event_groups = {date: block for date, block in events.groupby("date", sort=False)}
    market_groups = {date: block.set_index("code") for date, block in market.groupby("date", sort=False)}
    shares: dict[str, float] = {}
    last_close: dict[str, float] = {}
    pnl: dict[str, float] = {}
    for date in sessions:
        day = market_groups.get(date, pd.DataFrame())
        orders: dict[str, float] = {}
        for row in event_groups.get(date, pd.DataFrame()).itertuples(index=False):
            code = str(row.code).zfill(4)
            if row.price and row.price > 0:
                direction = -1.0 if row.event_type == "TARGET_DECREASE" else 1.0
                orders[code] = orders.get(code, 0.0) + direction * float(row.notional) / float(row.price)
        codes = set(shares) | set(orders)
        for code in codes:
            prior = shares.get(code, 0.0)
            open_price = day.open.get(code, np.nan) if "open" in day else np.nan
            close_price = day.close.get(code, np.nan) if "close" in day else np.nan
            prev_close = last_close.get(code, np.nan)
            q_open = max(0.0, prior + orders.get(code, 0.0))
            if np.isfinite(open_price) and open_price > 0:
                if np.isfinite(prev_close) and prev_close > 0:
                    pnl[code] = pnl.get(code, 0.0) + prior * (float(open_price) - prev_close)
                mark_open = float(open_price)
                if np.isfinite(close_price) and close_price > 0:
                    pnl[code] = pnl.get(code, 0.0) + q_open * (float(close_price) - mark_open)
            else:
                if np.isfinite(close_price) and close_price > 0 and np.isfinite(prev_close) and prev_close > 0:
                    pnl[code] = pnl.get(code, 0.0) + q_open * (float(close_price) - prev_close)
            shares[code] = q_open
            if np.isfinite(close_price) and close_price > 0:
                last_close[code] = float(close_price)
        shares = {code: quantity for code, quantity in shares.items() if quantity > 1e-10}
    return pd.DataFrame([{"code": code, "captured_price_pnl_ntd": value} for code, value in pnl.items()])


def _exposure_metrics(exposure: pd.DataFrame) -> dict[str, float]:
    if exposure.empty:
        return {"mean_effective_holdings": np.nan, "mean_top_decile_score_capital_share": np.nan,
                "mean_top_quartile_score_capital_share": np.nan}
    effective: list[float] = []
    top10: list[float] = []
    top25: list[float] = []
    for _, day in exposure.groupby("date", sort=False):
        gross = pd.to_numeric(day.notional, errors="coerce").clip(lower=0).sum()
        if gross <= 0:
            continue
        weights = pd.to_numeric(day.notional, errors="coerce").clip(lower=0) / gross
        hhi = float(np.square(weights).sum())
        effective.append(1.0 / hhi if hhi > 0 else np.nan)
        scored = day.loc[day.valid.astype(bool) & pd.to_numeric(day.score, errors="coerce").notna()].copy()
        if scored.empty:
            top10.append(0.0)
            top25.append(0.0)
            continue
        score = pd.to_numeric(scored.score, errors="raise")
        w = pd.to_numeric(scored.notional, errors="coerce").clip(lower=0)
        top10.append(float(w.loc[score.ge(score.quantile(0.90))].sum() / gross))
        top25.append(float(w.loc[score.ge(score.quantile(0.75))].sum() / gross))
    return {"mean_effective_holdings": float(np.nanmean(effective)) if effective else np.nan,
            "mean_top_decile_score_capital_share": float(np.nanmean(top10)) if top10 else np.nan,
            "mean_top_quartile_score_capital_share": float(np.nanmean(top25)) if top25 else np.nan}


def _leader_metrics(
    labelled: pd.DataFrame, exposure: pd.DataFrame, sessions: pd.DatetimeIndex, year: int
) -> dict[str, float | int]:
    year_rows = labelled.loc[labelled.signal_date.dt.year.eq(year)]
    result: dict[str, float | int] = {}
    for label, name in (("leader_decile", "top_decile"), ("leader_quartile", "top_quartile")):
        selected = year_rows.loc[year_rows[label], ["code", "entry_date", "exit_date"]]
        codes = selected.code.nunique()
        active = _active_code_days(selected, sessions)
        active_pairs = pd.MultiIndex.from_frame(active[["date", "code"]]) if not active.empty else pd.MultiIndex.from_arrays([[], []])
        exp_pairs = pd.MultiIndex.from_frame(exposure[["date", "code"]]) if not exposure.empty else pd.MultiIndex.from_arrays([[], []])
        is_leader = exp_pairs.isin(active_pairs) if len(exp_pairs) else np.array([], dtype=bool)
        gross = float(exposure.notional.clip(lower=0).sum()) if not exposure.empty else 0.0
        leader_notional = float(exposure.loc[is_leader, "notional"].clip(lower=0).sum()) if not exposure.empty else 0.0
        exposed_codes = exposure.loc[is_leader & exposure.notional.gt(0), "code"].nunique() if not exposure.empty else 0
        result[f"{name}_codes_signaled"] = int(codes)
        result[f"{name}_codes_held_while_valid"] = int(exposed_codes)
        result[f"{name}_funded_rate"] = float(exposed_codes / codes) if codes else np.nan
        result[f"{name}_capital_day_share"] = float(leader_notional / gross) if gross else np.nan
    return result


def _state_map(g: pd.DataFrame, sessions: pd.DatetimeIndex) -> pd.DataFrame:
    indexed = g.assign(decision_date=pd.to_datetime(g.decision_date)).set_index("decision_date")
    previous: pd.Timestamp | None = None
    records = []
    for date in sessions:
        state = "YEAR_RESET_NO_PRIOR_SESSION" if previous is None else str(indexed.g_state.get(previous, "UNKNOWN"))
        cap = 0.0 if previous is None else float(indexed.current_cap.get(previous, 0.0))
        records.append({"date": date, "g_state_for_open": state, "g_cap_for_open": cap})
        previous = date
    return pd.DataFrame(records)


def replay_candidate(
    *, candidate_id: str, scored_trades: pd.DataFrame, g: pd.DataFrame,
    g_profile: str, markets: dict[int, pd.DataFrame], source: Path,
    original_g: pd.DataFrame, output_root: Path,
    diagnostic_labels: pd.DataFrame | None = None,
    transaction_cost_bps: float = 0.0,
    capture_exposure: bool = False,
    replay_function=None,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    candidate_dir = output_root / "replays" / candidate_id
    candidate_dir.mkdir(parents=True, exist_ok=True)
    g_dir = output_root / "generated_g_profiles"
    g_dir.mkdir(parents=True, exist_ok=True)
    g_path = g_dir / f"{g_profile.lower()}_g_ledger.csv"
    g.to_csv(g_path, index=False)
    cached_manifest = candidate_dir / "portfolio_nav_result.json"
    cached_metrics = candidate_dir / "yearly_metrics.csv"
    cached_state = candidate_dir / "g_state_attribution.csv"
    cached_pnl = candidate_dir / "code_pnl_attribution.csv.gz"
    cached_exposure = candidate_dir / "target_exposure_daily.csv.gz"
    cache_paths = [cached_manifest, cached_metrics, cached_state, cached_pnl]
    if capture_exposure:
        cache_paths.append(cached_exposure)
    # A policy/diagnostic injector has additional inputs unknown to this legacy
    # cache. Its caller must own explicit fingerprints; never silently reuse here.
    if replay_function is None and all(path.exists() for path in cache_paths):
        cached = json.loads(cached_manifest.read_text(encoding="utf-8"))
        if (cached.get("candidate_id") == candidate_id
                and cached.get("g_ledger_sha256") == sha256(g_path)
                and cached.get("candidate_trade_sha256") == sha256(DEFAULT_TRADES)
                and float(cached.get("transaction_cost_bps", 0.0)) == float(transaction_cost_bps)
                and cached.get("all_cap_invariants_pass") is True):
            print(f"REUSE_VALIDATED_REPLAY {candidate_id}", flush=True)
            return (pd.read_csv(cached_metrics), pd.read_csv(cached_state),
                    pd.read_csv(cached_pnl, compression="gzip"))
    trade_rows = scored_trades.copy()
    current_caps = g.assign(decision_date=pd.to_datetime(g.decision_date)).set_index("decision_date").current_cap
    signal_dates = pd.to_datetime(trade_rows.signal_date, errors="raise")
    trade_rows["current_cap"] = signal_dates.map(current_caps).fillna(0.0).to_numpy()
    denom = trade_rows.groupby("signal_date").m_score.transform("sum")
    trade_rows["allocation_fraction"] = trade_rows.current_cap * trade_rows.m_score / denom
    trade_rows["sized_allocation_fraction"] = trade_rows.allocation_fraction

    annual_rows: list[dict[str, Any]] = []
    state_rows: list[dict[str, Any]] = []
    pnl_rows: list[dict[str, Any]] = []
    exposure_frames: list[pd.DataFrame] = []
    if diagnostic_labels is None:
        labelled = label_leaders(trade_rows)
    else:
        labelled = diagnostic_labels.copy()
        for column in ("signal_date", "entry_date", "exit_date"):
            labelled[column] = pd.to_datetime(labelled[column], errors="raise")
    original_direct_caps = original_g.assign(decision_date=pd.to_datetime(original_g.decision_date)).set_index("decision_date").current_cap.to_dict()
    for year in range(2017, 2026):
        market = markets[year]
        sessions = pd.DatetimeIndex(sorted(market.date.unique()))
        execution_caps, _ = _execution_caps(g_path, sessions)
        year_trades = yearly_reset_trades_for_year(trade_rows, year)
        # Validate immutable timing against the source ledger's original cap while
        # preserving the candidate's deliberately altered cap for replay.
        timing_trades = year_trades.copy()
        timing_trades["current_cap"] = pd.to_datetime(timing_trades.signal_date).map(original_direct_caps).fillna(0.0)
        _assert_trade_timing(timing_trades, market, original_direct_caps)
        candidate_caps = signal_dates.map(current_caps).fillna(0.0)
        if not np.allclose(year_trades.current_cap.to_numpy(dtype=float), candidate_caps.loc[year_trades.index].to_numpy(dtype=float)):
            raise ValueError("candidate G cap application mismatch")
        relevant = set(year_trades.code.astype(str).str.zfill(4))
        year_market = market.loc[market.code.astype(str).str.zfill(4).isin(relevant)].copy()
        nav, events, exposure, stats = (replay_function or replay_year_target_weight)(
            year_trades, year_market, execution_caps, sessions,
            transaction_cost_bps=transaction_cost_bps,
        )
        nav["year"] = year
        exposure["year"] = year
        events["year"] = year
        exposure_metrics = _exposure_metrics(exposure)
        leader_metrics = _leader_metrics(labelled, exposure, sessions, year)
        if capture_exposure and not exposure.empty:
            captured = exposure.copy()
            captured["candidate_id"] = candidate_id
            captured["year"] = year
            exposure_frames.append(captured)
        state_daily = _state_map(g, sessions)
        nav = nav.merge(state_daily, on="date", how="left", validate="one_to_one")
        nav["daily_nav_change"] = nav.nav_close.diff().fillna(0.0)
        g_states = state_daily.groupby("g_state_for_open").agg(
            sessions=("date", "size"), mean_g_cap=("g_cap_for_open", "mean")
        ).reset_index()
        state_detail = nav.assign(
            gross_nav_ratio=pd.to_numeric(nav.gross_close).div(pd.to_numeric(nav.nav_close)),
            cap_for_state=state_daily.set_index("date").g_cap_for_open.reindex(nav.date).to_numpy(),
        ).groupby("g_state_for_open", as_index=False).agg(
            sessions=("date", "size"), mean_gross_nav=("gross_nav_ratio", "mean"),
            g_state_nav_change_ntd=("daily_nav_change", "sum"), mean_allowed_cap=("cap_for_state", "mean")
        )
        state_detail.insert(0, "candidate_id", candidate_id)
        state_detail.insert(1, "year", year)
        state_rows.extend(state_detail.to_dict("records"))
        pnl = _price_pnl_by_code(events, market, sessions)
        if not pnl.empty:
            pnl["year"] = year
            pnl["candidate_id"] = candidate_id
            pnl_rows.extend(pnl.to_dict("records"))
            pnl_sorted = pnl.sort_values("captured_price_pnl_ntd", kind="mergesort")
            bottom = pnl_sorted.head(len(pnl_sorted) // 2)
            bottom_drag = float(bottom.captured_price_pnl_ntd.sum())
            pnl_sum = float(pnl.captured_price_pnl_ntd.sum())
        else:
            bottom_drag, pnl_sum = 0.0, 0.0
        state_counts = dict(zip(g_states.g_state_for_open, g_states.sessions))
        annual_rows.append({
            "candidate_id": candidate_id, "year": year, **stats, **exposure_metrics, **leader_metrics,
            "bottom_half_code_pnl_drag_ntd": bottom_drag,
            "reconstructed_code_pnl_sum_ntd": pnl_sum,
            "portfolio_pnl_ntd": float(stats["year_end_value"] - INITIAL_CAPITAL),
            "code_pnl_reconciliation_ntd": pnl_sum - float(stats["year_end_value"] - INITIAL_CAPITAL),
            "gross_code_pnl_reconciliation_ntd": pnl_sum - float(stats["year_end_value"] - INITIAL_CAPITAL) - float(stats.get("transaction_cost_ntd", 0.0)),
            "g_open_sessions_green": int(state_counts.get("GREEN", 0)),
            "g_open_sessions_yellow": int(state_counts.get("YELLOW", 0)),
            "g_open_sessions_orange": int(state_counts.get("ORANGE", 0)),
            "g_open_sessions_red": int(state_counts.get("RED", 0)),
        })
        del nav, events, exposure, year_market, state_daily

    annual = pd.DataFrame(annual_rows)
    state = pd.DataFrame(state_rows)
    pnl = pd.DataFrame(pnl_rows)
    benchmark = pd.read_csv(BENCHMARK)
    benchmark["year"] = pd.to_numeric(benchmark.year, errors="raise").astype(int)
    annual = annual.merge(benchmark[["year", "total_return"]].rename(columns={"total_return": "formal_0050_return"}),
                          on="year", how="left", validate="one_to_one")
    annual["formal_0050_excess"] = annual.yearly_return - annual.formal_0050_return
    annual.to_csv(candidate_dir / "yearly_metrics.csv", index=False)
    state.to_csv(candidate_dir / "g_state_attribution.csv", index=False)
    pnl.to_csv(candidate_dir / "code_pnl_attribution.csv.gz", index=False, compression="gzip")
    if capture_exposure:
        exposures = pd.concat(exposure_frames, ignore_index=True) if exposure_frames else pd.DataFrame()
        exposures.to_csv(cached_exposure, index=False, compression="gzip")
    manifest = {
        "candidate_id": candidate_id, "g_profile": g_profile,
        "status": "RESEARCH_ONLY_NOT_FROZEN", "uses_2026_outcomes": False,
        "data_range": "2017-01-01/2025-12-31", "portfolio_basis": "YEARLY_RESET",
        "execution": "NEXT_OBSERVABLE_OPEN__FULL_COHORT_TARGET_WEIGHTS",
        "transaction_cost_bps": transaction_cost_bps,
        "all_cap_invariants_pass": bool(annual.all_open_cap_invariants_pass.all()),
        "maximum_cap_shortfall": float(annual.maximum_cap_shortfall.max()),
        "maximum_code_pnl_reconciliation_abs_ntd": float(annual.code_pnl_reconciliation_ntd.abs().max()),
        "g_ledger_sha256": sha256(g_path),
        "candidate_trade_sha256": sha256(DEFAULT_TRADES),
        "annual_metrics_path": str(candidate_dir / "yearly_metrics.csv"),
    }
    (candidate_dir / "portfolio_nav_result.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return annual, state, pnl


def make_score_candidates(
    trades: pd.DataFrame, panel: pd.DataFrame, separability: pd.DataFrame
) -> dict[str, pd.DataFrame]:
    base = im.build_im_scores(trades, family=CURRENT_IM_FAMILY, ret20_tilt=1.0)
    result = {"CURRENT_IM": concentration_scores(base, candidate_id="CURRENT_IM", power=1.0)}
    result["IM_POWER_WEAK_080"] = concentration_scores(base, candidate_id="IM_POWER_WEAK_080", power=0.8)
    result["IM_POWER_STRONG_120"] = concentration_scores(base, candidate_id="IM_POWER_STRONG_120", power=1.2)
    conviction = concentration_scores(base, candidate_id="CONVICTION_SCORE_V2_CURRENT_SOURCE", conviction_features=panel)
    result["CONVICTION_SCORE_V2_CURRENT_SOURCE"] = conviction
    aucs = separability.loc[separability.feature.isin(["ret20_percentile", "ret10", "vol20", "volume_ratio_5_20", "trend_efficiency"])]
    year_support = aucs.pivot(index="year", columns="feature", values="separation_auc")
    supported_years = int((year_support.ge(0.55).sum(axis=1) >= 2).sum())
    if supported_years >= 5 and "conviction_score_v2" in conviction:
        result["LOW_CONVICTION_DOWNWEIGHT_050"] = concentration_scores(
            base, candidate_id="LOW_CONVICTION_DOWNWEIGHT_050", conviction_features=panel,
            low_conviction_factor=0.5,
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trades", type=Path, default=DEFAULT_TRADES)
    parser.add_argument("--g-ledger", type=Path, default=DEFAULT_G)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--suite", choices=["G_AXIS", "IM_AXIS", "MATRIX", "LIFECYCLE", "ALL"], default="ALL")
    parser.add_argument("--selected-g", choices=G_PROFILES, default="RELAX_005")
    parser.add_argument("--selected-im", default="IM_POWER_STRONG_120")
    args = parser.parse_args()

    for required in (args.trades, args.g_ledger, args.source, BENCHMARK, CODE_PNL_REFERENCE):
        if not required.exists():
            raise FileNotFoundError(required)
    args.output_root.mkdir(parents=True, exist_ok=True)
    trades = pd.read_csv(args.trades, dtype={"code": str}, low_memory=False)
    if pd.to_datetime(trades.signal_date, errors="raise").dt.year.gt(2025).any():
        raise ValueError("sealed 2026 trade input detected")
    source_hashes = {
        "candidate_trade_sha256": sha256(args.trades),
        "g_ledger_sha256": sha256(args.g_ledger),
        "market_2017_2021_sha256": sha256(args.source / "01_Raw_Market_2017_2021.zip"),
        "market_2022_2025_sha256": sha256(args.source / "02_Raw_Market_2022_2025.zip"),
        "formal_0050_sha256": sha256(BENCHMARK),
        "code_pnl_reference_sha256": sha256(CODE_PNL_REFERENCE),
    }
    original_g = pd.read_csv(args.g_ledger)
    original_g["decision_date"] = pd.to_datetime(original_g.decision_date, errors="raise")
    if original_g.decision_date.dt.year.gt(2025).any():
        raise ValueError("sealed 2026 G row detected")
    markets = load_markets(args.source)
    panel = technical_panel(markets)
    sep_dir = args.output_root / "feature_separability"
    separability = feature_separability(trades, panel, sep_dir)
    separability["feature"] = separability.feature.astype(str)
    candidates = make_score_candidates(trades, panel, separability)
    candidate_summary_path = args.output_root / "candidate_summary.csv"
    annual_aggregate: list[pd.DataFrame] = []
    state_aggregate: list[pd.DataFrame] = []

    if args.suite in {"G_AXIS", "ALL"}:
        current_scores = candidates["CURRENT_IM"]
        for profile in G_PROFILES:
            profile_g = make_g_profile(original_g, profile)
            candidate_id = f"{profile}__CURRENT_IM"
            annual, state, _ = replay_candidate(
                candidate_id=candidate_id, scored_trades=current_scores, g=profile_g,
                g_profile=profile, markets=markets, source=args.source,
                original_g=original_g, output_root=args.output_root,
            )
            annual_aggregate.append(annual)
            state_aggregate.append(state)
            pd.concat(annual_aggregate, ignore_index=True).to_csv(args.output_root / "candidate_yearly_metrics.csv", index=False)
            pd.concat(state_aggregate, ignore_index=True).to_csv(args.output_root / "g_state_attribution.csv", index=False)

    if args.suite in {"IM_AXIS", "ALL"}:
        current_g = make_g_profile(original_g, args.selected_g)
        for name in ("IM_POWER_WEAK_080", "IM_POWER_STRONG_120", "CONVICTION_SCORE_V2_CURRENT_SOURCE", "LOW_CONVICTION_DOWNWEIGHT_050"):
            if name not in candidates:
                continue
            annual, state, _ = replay_candidate(
                candidate_id=f"{args.selected_g}__{name}", scored_trades=candidates[name], g=current_g,
                g_profile=args.selected_g, markets=markets, source=args.source,
                original_g=original_g, output_root=args.output_root,
            )
            annual_aggregate.append(annual)
            state_aggregate.append(state)
            pd.concat(annual_aggregate, ignore_index=True).to_csv(args.output_root / "candidate_yearly_metrics.csv", index=False)
            pd.concat(state_aggregate, ignore_index=True).to_csv(args.output_root / "g_state_attribution.csv", index=False)

    if args.suite in {"MATRIX", "ALL"}:
        if args.selected_im not in candidates:
            raise ValueError(f"selected I/M candidate not available: {args.selected_im}")
        selected_g = make_g_profile(original_g, args.selected_g)
        if args.selected_g != "CURRENT" or args.selected_im not in {"CURRENT_IM"}:
            annual, state, _ = replay_candidate(
                candidate_id=f"{args.selected_g}__{args.selected_im}", scored_trades=candidates[args.selected_im],
                g=selected_g, g_profile=args.selected_g, markets=markets, source=args.source,
                original_g=original_g, output_root=args.output_root,
            )
            annual_aggregate.append(annual)
            state_aggregate.append(state)
            pd.concat(annual_aggregate, ignore_index=True).to_csv(args.output_root / "candidate_yearly_metrics.csv", index=False)
            pd.concat(state_aggregate, ignore_index=True).to_csv(args.output_root / "g_state_attribution.csv", index=False)

    if args.suite == "LIFECYCLE":
        if args.selected_im not in candidates:
            raise ValueError(f"selected I/M candidate not available: {args.selected_im}")
        frozen = im.restore_frozen_lifecycle(trades)
        incumbent_eligibility = pd.to_datetime(trades.yearly_reset_eligibility_exit_date, errors="raise")
        lifecycle_rows = im.extend_winner_lifecycle_dynamic(
            frozen, pd.concat(markets.values(), ignore_index=True),
            max_extension_sessions=20, minimum_percentile=0.75,
            minimum_ret10=0.01, minimum_ret20=0.01,
        )
        lifecycle_rows["yearly_reset_eligibility_exit_date"] = incumbent_eligibility.to_numpy()
        selected_scores = candidates[args.selected_im].copy()
        selected_scores["exit_date"] = lifecycle_rows.exit_date.to_numpy()
        selected_g = make_g_profile(original_g, args.selected_g)
        annual, state, _ = replay_candidate(
            candidate_id=f"{args.selected_g}__{args.selected_im}__DYNAMIC_TREND20_STRICT_001",
            scored_trades=selected_scores, g=selected_g, g_profile=args.selected_g,
            markets=markets, source=args.source, original_g=original_g,
            output_root=args.output_root,
        )
        annual_aggregate.append(annual)
        state_aggregate.append(state)
        pd.concat(annual_aggregate, ignore_index=True).to_csv(args.output_root / "candidate_yearly_metrics.csv", index=False)
        pd.concat(state_aggregate, ignore_index=True).to_csv(args.output_root / "g_state_attribution.csv", index=False)

    (args.output_root / "input_manifest.json").write_text(json.dumps({
        "task_id": "JOB3-GENERAL-SOLUTION-GXM-CONCENTRATION-20260927",
        "status": "RESEARCH_EVIDENCE_NOT_FROZEN",
        "uses_2026_outcomes": False,
        "data_range": "2017-01-01/2025-12-31",
        "market_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "feature_timing": "SIGNAL_DATE_CLOSE__NEXT_OBSERVABLE_OPEN",
        "outcome_labels": "CODE_PNL_BOTTOM_HALF_AND_LEADER_RANKS_DIAGNOSTIC_ONLY",
        "g_profiles": list(G_PROFILES),
        "bounded_score_powers": sorted({0.8, 1.0, 1.2}),
        "sources": source_hashes,
    }, indent=2) + "\n", encoding="utf-8")
    if annual_aggregate:
        annuals = pd.concat(annual_aggregate, ignore_index=True)
        summary = annuals.groupby("candidate_id", as_index=False).agg(
            mean_return=("yearly_return", "mean"), mean_return_2018_2025=("yearly_return", lambda values: float(values.loc[annuals.loc[values.index, "year"].between(2018, 2025)].mean())),
            mean_excess_2018_2025=("formal_0050_excess", lambda values: float(values.loc[annuals.loc[values.index, "year"].between(2018, 2025)].mean())),
            worst_mdd=("mdd", "min"), mean_gross_utilization=("mean_gross_utilization", "mean"),
            mean_g_cap_utilization=("mean_g_cap_utilization", "mean"),
            maximum_cap_shortfall=("maximum_cap_shortfall", "max"),
            bottom_half_drag_sum_2018_2025=("bottom_half_code_pnl_drag_ntd", "sum"),
        )
        summary.to_csv(candidate_summary_path, index=False)


if __name__ == "__main__":
    main()
