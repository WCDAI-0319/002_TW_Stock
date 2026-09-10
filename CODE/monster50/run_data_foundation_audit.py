"""Rebuild the Monster50 feature-CA-safe research foundation without tuning."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.outcome_safe_incumbent import DEFAULT_PROTOCOL, generate_d31_style_candidates
from CODE.monster50.research_proxy_replay import (
    build_research_proxy_snapshot,
    filter_ordinary_equity_rows,
    replay_active_suppressed_research_proxy_trades,
)
from CODE.monster50.tuning_replay import compute_path_diagnostics
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


RUN_ONE_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
OLD_DIR = ROOT / "DATA" / "derived" / "monster50_job1" / "research_proxy_replay_20260910"
OUTPUT_DIR = ROOT / "DATA" / "derived" / "monster50_job1" / "data_foundation_audit_20260910"


def main() -> None:
    market = _load_market()
    events = _load_events()
    market = apply_post_event_quarantine(market, events, sessions=60)
    intervals = pd.read_csv(ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv", dtype={"code": str})
    snapshot = build_research_proxy_snapshot(market, intervals)
    candidates = generate_d31_style_candidates(snapshot, DEFAULT_PROTOCOL)
    trades, triggers = replay_active_suppressed_research_proxy_trades(candidates, market)
    diagnostics = compute_path_diagnostics(trades, market)
    trade_audit = _audit_trade_paths(diagnostics, events)
    label_audit = _audit_candidate_label_paths(candidates, market, events)

    old_candidates = pd.read_csv(OLD_DIR / "candidates_2017_2025.csv", parse_dates=["date"], dtype={"code": str})
    old_trades = pd.read_csv(
        OLD_DIR / "active_suppressed_trade_ledger_2017_2025.csv",
        parse_dates=["signal_date", "entry_date", "exit_date"], dtype={"code": str},
    )
    old_triggers = pd.read_csv(OLD_DIR / "trigger_signal_ledger_2017_2025.csv", parse_dates=["signal_date"], dtype={"code": str})
    ret60_rows = _ret60_survivorship(candidates, snapshot, market, events)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    candidates.to_csv(OUTPUT_DIR / "feature_ca_safe_candidates_2017_2025.csv", index=False)
    triggers.to_csv(OUTPUT_DIR / "feature_ca_safe_trigger_ledger_2017_2025.csv", index=False)
    trades.to_csv(OUTPUT_DIR / "feature_ca_safe_active_trade_ledger_2017_2025.csv", index=False)
    trade_audit.to_csv(OUTPUT_DIR / "trade_ca_path_audit_2017_2025.csv", index=False)
    label_audit.to_csv(OUTPUT_DIR / "label_ca_path_audit_2017_2025.csv", index=False)

    old_vs = pd.DataFrame([
        _metrics("PRE_CA_SAFE_DIAGNOSTIC", old_candidates, old_triggers, old_trades),
        _metrics("FEATURE_CA_SAFE", candidates, triggers, trades),
        *ret60_rows,
    ])
    old_vs.to_csv(OUTPUT_DIR / "old_vs_feature_ca_safe_metrics.csv", index=False)
    _yearly_metrics(old_trades, trades).to_csv(OUTPUT_DIR / "yearly_metrics.csv", index=False)
    _tier_mix(old_trades, trades).to_csv(OUTPUT_DIR / "tier_mix.csv", index=False)
    _exit_metrics(old_trades, trades).to_csv(OUTPUT_DIR / "exit_reason_metrics.csv", index=False)
    summary = _crossing_summary(trade_audit, label_audit)
    (OUTPUT_DIR / "ca_crossing_summary.json").write_text(json.dumps(summary, ensure_ascii=True, indent=2), encoding="utf-8")
    print(json.dumps({"candidates": len(candidates), "triggers": len(triggers), "trades": len(trades), **summary["counts"]}, ensure_ascii=True))


def _load_market() -> pd.DataFrame:
    frames = []
    for year in range(2017, 2026):
        archive = RUN_ONE_SOURCE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
        frames.append(load_nested_yearly_market_csv(archive, year))
    return filter_ordinary_equity_rows(pd.concat(frames, ignore_index=True))


def _load_events() -> pd.DataFrame:
    paths = sorted((ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right").glob("*/*_ex_right_events.csv"))
    return pd.concat([pd.read_csv(path, dtype={"code": str}) for path in paths], ignore_index=True)


def _events_by_code(events: pd.DataFrame) -> dict[str, pd.DataFrame]:
    prepared = events.copy()
    prepared["event_date"] = pd.to_datetime(prepared["event_date"], errors="raise")
    prepared["code"] = prepared["code"].astype(str).str.zfill(4)
    prepared["event_type"] = prepared.get("event_type", "EX_RIGHT_OR_EX_DIVIDEND")
    return {code: block.sort_values("event_date") for code, block in prepared.groupby("code", sort=False)}


def _audit_trade_paths(trades: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    event_map = _events_by_code(events)
    rows = []
    for trade in trades.itertuples(index=False):
        matches = event_map.get(str(trade.code).zfill(4), pd.DataFrame()).loc[lambda x: x.get("event_date", pd.Series(dtype="datetime64[ns]")).between(trade.entry_date, trade.exit_date, inclusive="both")] if str(trade.code).zfill(4) in event_map else pd.DataFrame()
        event_dates = matches["event_date"].dt.strftime("%Y-%m-%d").tolist() if not matches.empty else []
        entry_on = pd.Timestamp(trade.entry_date) in set(matches["event_date"]) if not matches.empty else False
        exit_on = pd.Timestamp(trade.exit_date) in set(matches["event_date"]) if not matches.empty else False
        rows.append({
            "signal_date": trade.signal_date, "code": str(trade.code).zfill(4), "entry_tier": trade.entry_tier,
            "entry_date": trade.entry_date, "exit_date": trade.exit_date, "exit_reason": trade.exit_reason,
            "realized_return": trade.realized_return, "mfe": trade.mfe,
            "ENTRY_ON_CA_DATE": entry_on, "MID_HOLD_CA_CROSS": bool(len(matches) and not entry_on and not exit_on),
            "EXIT_ON_CA_DATE": exit_on, "PATH_CA_CLEAN": not bool(len(matches)), "ca_event_count": int(len(matches)),
            "ca_event_dates": ";".join(event_dates), "event_type": ";".join(sorted(matches["event_type"].astype(str).unique())) if not matches.empty else "NONE",
        })
    result = pd.DataFrame(rows)
    result["year"] = pd.to_datetime(result["signal_date"]).dt.year
    result["realized_return_bucket"] = pd.cut(result["realized_return"], [-float("inf"), 0, .1, .2, .3, .5, float("inf")], labels=["LOSS", "0_10", "10_20", "20_30", "30_50", "50_PLUS"], right=False)
    result["mfe_bucket"] = pd.cut(result["mfe"], [-float("inf"), 0, .1, .2, .3, .5, float("inf")], labels=["LE0", "0_10", "10_20", "20_30", "30_50", "50_PLUS"], right=False)
    result["pnl_semantic"] = result["PATH_CA_CLEAN"].map({True: "PATH_CA_CLEAN_ONLY", False: "PATH_CA_CONVENTION_PENDING"})
    return result


def _audit_candidate_label_paths(candidates: pd.DataFrame, market: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    event_map = _events_by_code(events)
    markets = {code: block.sort_values("date").reset_index(drop=True) for code, block in market.groupby("code", sort=False)}
    rows = []
    for candidate in candidates.itertuples(index=False):
        block = markets[str(candidate.code).zfill(4)]
        position = block.index[block["date"].eq(candidate.date)]
        if not len(position) or position[0] + 20 >= len(block):
            continue
        entry_date, horizon_end = block.iloc[position[0] + 1]["date"], block.iloc[position[0] + 20]["date"]
        matches = event_map.get(str(candidate.code).zfill(4), pd.DataFrame())
        matches = matches.loc[matches["event_date"].between(entry_date, horizon_end, inclusive="both")] if not matches.empty else matches
        rows.append({"signal_date": candidate.date, "code": str(candidate.code).zfill(4), "label_entry_date": entry_date, "label_horizon_end_date": horizon_end, "label_horizon_sessions": 20, "LABEL_HORIZON_CA_CROSS": not matches.empty, "LABEL_PATH_CA_CLEAN": matches.empty, "ca_event_count": int(len(matches)), "ca_event_dates": ";".join(matches["event_date"].dt.strftime("%Y-%m-%d")) if not matches.empty else ""})
    return pd.DataFrame(rows)


def _metrics(name: str, candidates: pd.DataFrame, triggers: pd.DataFrame, trades: pd.DataFrame) -> dict[str, object]:
    returns = trades["realized_return"].astype(float)
    positive, negative = returns[returns.gt(0)], returns[returns.lt(0)]
    return {"stream": name, "candidate_count": len(candidates), "trigger_count": len(triggers), "executable_trade_count": len(trades), "mean_return": returns.mean(), "median_return": returns.median(), "win_rate": returns.gt(0).mean(), "profit_factor": positive.sum() / abs(negative.sum()) if len(negative) else None, "semantic": "PATH_CA_CONVENTION_PENDING" if name != "PRE_CA_SAFE_DIAGNOSTIC" else "PRE_CA_SAFE_DIAGNOSTIC"}


def _ret60_survivorship(
    candidates: pd.DataFrame,
    snapshot: pd.DataFrame,
    market: pd.DataFrame,
    events: pd.DataFrame,
) -> list[dict[str, object]]:
    features = candidates.merge(snapshot.loc[:, ["date", "code", "ret60"]], on=["date", "code"], validate="one_to_one")
    rows = []
    for quantile in (.2, .4, .6):
        cutoff = features.groupby("date")["ret60"].transform(lambda values: values.quantile(quantile))
        selected = features.loc[features["ret60"].ge(cutoff), candidates.columns]
        trades, triggers = replay_active_suppressed_research_proxy_trades(selected, market)
        rows.append(_metrics(f"FEATURE_CA_SAFE_RET60_Q{int(quantile * 100)}", selected, triggers, trades))
        audited = _audit_trade_paths(compute_path_diagnostics(trades, market), events)
        clean_keys = audited.loc[audited["PATH_CA_CLEAN"], ["signal_date", "code"]]
        clean_trades = trades.merge(clean_keys, on=["signal_date", "code"], how="inner", validate="one_to_one")
        rows.append(_metrics(f"PATH_CA_CLEAN_ONLY_RET60_Q{int(quantile * 100)}", selected, triggers, clean_trades))
    return rows


def _yearly_metrics(old: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for name, trades in (("PRE_CA_SAFE_DIAGNOSTIC", old), ("FEATURE_CA_SAFE", new)):
        for year, block in trades.assign(year=pd.to_datetime(trades["signal_date"]).dt.year).groupby("year"):
            rows.append({"stream": name, "year": year, "trades": len(block), "mean_return": block["realized_return"].mean(), "median_return": block["realized_return"].median(), "win_rate": block["realized_return"].gt(0).mean()})
    return pd.DataFrame(rows)


def _tier_mix(old: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    return pd.concat([frame.assign(stream=name).groupby(["stream", "entry_tier"]).size().rename("trades").reset_index() for name, frame in (("PRE_CA_SAFE_DIAGNOSTIC", old), ("FEATURE_CA_SAFE", new))], ignore_index=True)


def _exit_metrics(old: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    return pd.concat([frame.assign(stream=name).groupby(["stream", "exit_reason"]).agg(trades=("code", "size"), mean_return=("realized_return", "mean")).reset_index() for name, frame in (("PRE_CA_SAFE_DIAGNOSTIC", old), ("FEATURE_CA_SAFE", new))], ignore_index=True)


def _crossing_summary(trades: pd.DataFrame, labels: pd.DataFrame) -> dict[str, object]:
    crossed = trades.loc[~trades["PATH_CA_CLEAN"]]
    breakdowns = {}
    for column in ("year", "code", "event_type", "entry_tier", "exit_reason", "realized_return_bucket", "mfe_bucket"):
        breakdowns[column] = [{str(column): str(key), "trades": int(value)} for key, value in crossed.groupby(column, observed=True).size().items()]
    return {"status": "RESEARCH_PROXY_ONLY", "price_path_semantics": "PATH_CA_CONVENTION_PENDING", "counts": {"executable_trades": len(trades), "trades_with_ca_cross": int(len(crossed)), "entry_on_ca_date": int(trades["ENTRY_ON_CA_DATE"].sum()), "exit_on_ca_date": int(trades["EXIT_ON_CA_DATE"].sum()), "label_horizons": len(labels), "label_horizons_with_ca_cross": int(labels["LABEL_HORIZON_CA_CROSS"].sum())}, "trade_crossing_breakdowns": breakdowns}


if __name__ == "__main__":
    main()
