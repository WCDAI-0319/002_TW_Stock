"""Build decision-time-only Block G liquidity eligibility candidate ledgers."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
WINDOWS = (5, 10, 20)


def has_continuous_observability(observed_sessions: pd.DatetimeIndex, global_sessions: pd.DatetimeIndex, decision_date: pd.Timestamp, window: int) -> bool:
    positions = {date: index for index, date in enumerate(global_sessions)}
    end = positions.get(decision_date)
    if end is None or end + 1 < window:
        return False
    required = set(global_sessions[end - window + 1 : end + 1])
    return required.issubset(set(observed_sessions))


def _archive(source: Path, year: int) -> Path:
    return source / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")


def _market_with_history(source: Path, year: int) -> pd.DataFrame:
    blocks = [load_nested_yearly_market_csv(_archive(source, year), year)]
    if year > 2017:
        blocks.insert(0, load_nested_yearly_market_csv(_archive(source, year - 1), year - 1))
    rows = pd.concat(blocks, ignore_index=True)
    rows["date"] = pd.to_datetime(rows.date)
    rows["code"] = rows.code.astype(str).str.zfill(4)
    return rows.loc[rows.volume.gt(0)].copy()


def candidate_masks(result: pd.DataFrame, *, only_candidate: str | None = None) -> list[tuple[str, pd.Series]]:
    candidates = [("NO_FILTER", pd.Series(True, index=result.index))]
    candidates.extend((f"OBSERVABLE_{window}D", result[f"eligible_obs_{window}d"].astype(bool)) for window in WINDOWS)
    if only_candidate is None:
        return candidates
    selected = [(candidate_id, eligible) for candidate_id, eligible in candidates if candidate_id == only_candidate]
    if not selected:
        raise ValueError(f"unknown candidate: {only_candidate}")
    return selected


def build(trades_path: Path, source: Path, output_dir: Path, only_candidate: str | None = None) -> None:
    trades = pd.read_csv(trades_path, parse_dates=["signal_date", "entry_date", "exit_date"])
    trades["code"] = trades.code.astype(str).str.zfill(4)
    if trades.signal_date.max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 input detected")
    result = trades.copy()
    for window in WINDOWS:
        result[f"eligible_obs_{window}d"] = False
    for year in range(2017, 2026):
        year_mask = result.signal_date.dt.year.eq(year)
        if not year_mask.any():
            continue
        market = _market_with_history(source, year)
        sessions = pd.DatetimeIndex(sorted(market.date.unique()))
        session_position = {date: index for index, date in enumerate(sessions)}
        observed = market[["code", "date"]].drop_duplicates().copy()
        observed["session_position"] = observed.date.map(session_position).astype(int)
        observed = observed.sort_values(["code", "session_position"])
        observed["new_run"] = observed.code.ne(observed.code.shift()) | observed.session_position.ne(observed.session_position.shift() + 1)
        observed["run_id"] = observed.new_run.cumsum()
        observed["consecutive_observed_sessions"] = observed.groupby("run_id").cumcount() + 1
        lookup = observed.rename(columns={"date": "signal_date"})[["code", "signal_date", "consecutive_observed_sessions"]]
        decision = result.loc[year_mask, ["code", "signal_date"]].merge(lookup, on=["code", "signal_date"], how="left")
        consecutive = decision.consecutive_observed_sessions.fillna(0).astype(int)
        for window in WINDOWS:
            result.loc[year_mask, f"eligible_obs_{window}d"] = consecutive.ge(window).to_numpy()
    output_dir.mkdir(parents=True, exist_ok=True)
    summary: list[dict[str, object]] = []
    for candidate_id, eligible in candidate_masks(result, only_candidate=only_candidate):
        candidate = result.loc[eligible].copy()
        candidate["liquidity_candidate_id"] = candidate_id
        candidate["liquidity_available_at"] = "SIGNAL_DATE_CLOSE__TRAILING_OBSERVED_POSITIVE_VOLUME_SESSIONS_ONLY"
        candidate.to_csv(output_dir / f"{candidate_id.lower()}_signal_ledger.csv.gz", index=False, compression="gzip")
        by_year = candidate.groupby(candidate.signal_date.dt.year).size().to_dict()
        summary.append({
            "candidate_id": candidate_id,
            "eligible_identities": int(len(candidate)),
            "excluded_identities": int(len(result) - len(candidate)),
            "excluded_by_year": {str(year): int((result.signal_date.dt.year.eq(year) & ~eligible).sum()) for year in range(2017, 2026)},
            "eligible_by_year": {str(year): int(by_year.get(year, 0)) for year in range(2017, 2026)},
            "available_at": "SIGNAL_DATE_CLOSE__TRAILING_OBSERVED_POSITIVE_VOLUME_SESSIONS_ONLY",
        })
    (output_dir / "liquidity_candidate_summary.json").write_text(json.dumps({
        "uses_2026_outcomes": False,
        "input_sha256": hashlib.sha256(trades_path.read_bytes()).hexdigest(),
        "candidates": summary,
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--trades", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--only-candidate", choices=("NO_FILTER", "OBSERVABLE_5D", "OBSERVABLE_10D", "OBSERVABLE_20D"))
    args = parser.parse_args()
    build(args.trades, args.source, args.output_dir, args.only_candidate)
