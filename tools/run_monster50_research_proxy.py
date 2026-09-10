"""Materialize the independent, research-only Monster50 proxy replay.

The generated artifacts are evidence of an outcome-safe implementation under
proxy inputs.  They are not formal scanner output and cannot change the
Monster50 prerequisite gate.
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.outcome_safe_incumbent import DEFAULT_PROTOCOL, generate_d31_style_candidates
from CODE.monster50.research_proxy_replay import (
    build_research_proxy_snapshot,
    filter_ordinary_equity_rows,
    replay_fixed_research_proxy_trades,
)
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


RUN_ONE_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
OUTPUT_DIR = ROOT / "DATA" / "derived" / "monster50_job1" / "research_proxy_replay_20260910"


def main() -> None:
    market = _load_market()
    events = _load_events()
    quarantined_market = apply_post_event_quarantine(market, events, sessions=60)
    intervals = pd.read_csv(ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv", dtype={"code": str})
    snapshot = build_research_proxy_snapshot(quarantined_market, intervals)
    candidates = generate_d31_style_candidates(snapshot, DEFAULT_PROTOCOL)
    trades = replay_fixed_research_proxy_trades(candidates, quarantined_market)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    candidates.to_csv(OUTPUT_DIR / "candidates_2017_2025.csv", index=False)
    trades.to_csv(OUTPUT_DIR / "independent_trade_ledger_2017_2025.csv", index=False)
    metrics = _metrics(trades)
    (OUTPUT_DIR / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=True, indent=2), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=True, indent=2))


def _load_market() -> pd.DataFrame:
    frames = []
    for year in range(2017, 2026):
        archive = RUN_ONE_SOURCE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
        frames.append(load_nested_yearly_market_csv(archive, year))
    return filter_ordinary_equity_rows(pd.concat(frames, ignore_index=True))


def _load_events() -> pd.DataFrame:
    paths = sorted((ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right").glob("*/*_ex_right_events.csv"))
    return pd.concat([pd.read_csv(path, dtype={"code": str}) for path in paths], ignore_index=True)


def _metrics(trades: pd.DataFrame) -> dict[str, object]:
    returns = trades["realized_return"].astype(float)
    years = pd.to_datetime(trades["signal_date"]).dt.year
    high_upside = {str(level): float((returns >= level).mean()) for level in (0.10, 0.20, 0.30, 0.50)}
    yearly = {
        str(year): {
            "trades": int(len(block)),
            "avg_return": float(block["realized_return"].mean()),
            "median_return": float(block["realized_return"].median()),
            "positive_rate": float((block["realized_return"] > 0).mean()),
        }
        for year, block in trades.assign(year=years).groupby("year")
    }
    positive = returns[returns > 0]
    negative = returns[returns < 0]
    return {
        "status": "RESEARCH_PROXY_ONLY",
        "source_pit_status": "PIT_PROXY_RESEARCH_ONLY",
        "candidate_protocol": {**DEFAULT_PROTOCOL, "rule_id": "M50-R2-D31STYLE-V1"},
        "trades": int(len(trades)),
        "avg_return": float(returns.mean()),
        "median_return": float(returns.median()),
        "profit_factor": float(positive.sum() / abs(negative.sum())) if len(negative) else None,
        "high_upside_capture": high_upside,
        "yearly": yearly,
        "exit_reason_counts": {str(key): int(value) for key, value in trades["exit_reason"].value_counts().items()},
        "concentration": {
            "max_code_trades": int(trades["code"].value_counts().max()),
            "max_signal_day_trades": int(trades["signal_date"].value_counts().max()),
        },
    }


if __name__ == "__main__":
    main()
