"""Generate the fixed 2018-2025 Rapid20 recovery comparison artifacts."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.rapid20.d46_proxy_replay import replay_d46_candidate
from CODE.rapid20.d62_proxy_failure_exit import apply_d62_failure_exit
from CODE.rapid20.d58_proxy_quick_exit import replay_d58_quick_exit
from CODE.rapid20.prior_year_entries import generate_prior_year_d32_entries
from CODE.rapid20.proxy_features import build_proxy_feature_rows


RUN_ONE_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
OUTPUT_DIR = ROOT / "DATA" / "derived" / "JOB_1_RAPID20_RECOVERY"
D46_CANDIDATES = (
    "D46-FAST-T30-10BD",
    "D46-MAX-T40-20BD",
    "D46-BAL-HIT30-TRAIL12-15BD",
)
D62_VARIANTS = (
    "D62-F1-D1-CLOSE-DOWN-NEXTOPEN",
    "D62-F2-D3-MFE4-NEXTOPEN",
    "D62-F3-D1-DOWN-OR-D3-MFE4-NEXTOPEN",
)


def main() -> None:
    market = _load_market()
    events = _load_events()
    features = build_proxy_feature_rows(market, events)
    entries = _build_entries(features)
    d46_trades = {candidate: replay_d46_candidate(entries, market, candidate) for candidate in D46_CANDIDATES}
    overlay_trades = {
        f"{candidate}+{variant}": apply_d62_failure_exit(trades, market, variant)
        for candidate, trades in d46_trades.items()
        for variant in D62_VARIANTS
    }
    d58_trades = {
        candidate: replay_d58_quick_exit(entries, market, candidate)
        for candidate in ("D58-QE-05BD-NOIGNITE-NEXTOPEN", "D58-QE-10BD-MFE-LT10-NEXTOPEN")
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    entries.to_csv(OUTPUT_DIR / "prior_year_entries_2018_2025.csv", index=False)
    for name, frame in {**d46_trades, **overlay_trades, **d58_trades}.items():
        frame.to_csv(OUTPUT_DIR / f"trades_{_slug(name)}.csv", index=False)
    metrics = pd.DataFrame(
        [_metrics(name, frame) for name, frame in {**d46_trades, **overlay_trades, **d58_trades}.items()]
    )
    metrics.to_csv(OUTPUT_DIR / "candidate_metrics.csv", index=False)
    print(json.dumps({"entries": len(entries), "metrics": metrics.to_dict(orient="records")}, ensure_ascii=True, indent=2))


def _load_market() -> pd.DataFrame:
    frames = []
    for year in range(2017, 2026):
        archive = RUN_ONE_SOURCE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
        frames.append(load_nested_yearly_market_csv(archive, year))
    return pd.concat(frames, ignore_index=True)


def _load_events() -> pd.DataFrame:
    paths = sorted((ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right").glob("*/*_ex_right_events.csv"))
    return pd.concat([pd.read_csv(path, dtype={"code": str}) for path in paths], ignore_index=True)


def _build_entries(features: pd.DataFrame) -> pd.DataFrame:
    entries = []
    years = pd.to_datetime(features["date"]).dt.year
    for year in range(2018, 2026):
        selected, _ = generate_prior_year_d32_entries(
            features.loc[years.eq(year - 1)],
            features.loc[years.eq(year)],
            training_end=f"{year - 1}-12-31",
        )
        entries.append(selected)
    return pd.concat(entries, ignore_index=True)


def _metrics(name: str, frame: pd.DataFrame) -> dict[str, object]:
    returns = frame["realized_return"].astype(float)
    years = pd.to_datetime(frame["signal_date"]).dt.year
    positive = returns[returns.gt(0)]
    negative = returns[returns.lt(0)]
    return {
        "configuration": name,
        "trades": len(frame),
        "active_months": int(pd.to_datetime(frame["signal_date"]).dt.to_period("M").nunique()),
        "avg_return": returns.mean(),
        "median_return": returns.median(),
        "win_rate": returns.gt(0).mean(),
        "loss_rate": returns.lt(0).mean(),
        "avg_winner": positive.mean(),
        "avg_loser": negative.mean(),
        "p05_return": returns.quantile(0.05),
        "p95_return": returns.quantile(0.95),
        "avg_holding_bd": frame["holding_bd"].astype(float).mean(),
        "sum_return": returns.sum(),
        "positive_sum": positive.sum(),
        "negative_sum": negative.sum(),
        "profit_factor": positive.sum() / abs(negative.sum()),
        "years_positive": int((returns.groupby(years).mean() > 0).sum()),
        "yearly_avg": json.dumps({str(year): round(float(value), 6) for year, value in returns.groupby(years).mean().items()}, sort_keys=True),
    }


def _slug(value: str) -> str:
    return value.replace("+", "__").replace("-", "_")


if __name__ == "__main__":
    main()
