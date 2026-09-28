"""Research-only observed-volume participation audit for Job4.5 replay orders."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv
from CODE.research.run_job3_general_solution_gxm import DEFAULT_SOURCE
from CODE.research.run_job45_execution import CELLS, ROOT


def archive(year: int) -> Path:
    name = "01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip"
    return DEFAULT_SOURCE / name


def main() -> None:
    rows = []
    exceptions = []
    hashes = {}
    for year in range(2018, 2026):
        path = archive(year)
        if str(path) not in hashes:
            hashes[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        market = load_nested_yearly_market_csv(path, year)
        market["date"] = pd.to_datetime(market.date)
        market["code"] = market.code.astype(str).str.zfill(4)
        market = market[["date", "code", "volume", "open"]]
        if market.duplicated(["date", "code"]).any():
            raise ValueError("DUPLICATE_MARKET_DATE_CODE")
        for cell in CELLS:
            event_path = ROOT / "replays" / cell / "events" / f"{year}.csv.gz"
            if not event_path.exists():
                continue
            events = pd.read_csv(event_path, parse_dates=["date"], dtype={"code": str})
            events["code"] = events.code.astype(str).str.zfill(4)
            joined = events.merge(market, on=["date", "code"], how="left", validate="many_to_one")
            liquidity = joined.volume * joined.open
            valid = np.isfinite(liquidity) & liquidity.gt(0)
            participation = joined.loc[valid, "notional"] / liquidity.loc[valid]
            for index in participation.index[participation.gt(1.0)]:
                event = joined.loc[index]
                exceptions.append({
                    "candidate_id": cell,
                    "date": str(event.date.date()),
                    "code": event.code,
                    "event_type": event.event_type,
                    "order_notional_ntd": float(event.notional),
                    "observed_full_session_volume": float(event.volume),
                    "observed_full_session_open": float(event.open),
                    "full_session_volume_participation": float(participation.loc[index]),
                })
            rows.append({
                "candidate_id": cell,
                "year": year,
                "actions": len(events),
                "market_volume_rows_missing_or_zero": int((~valid).sum()),
                "volume_participation_p50": float(participation.quantile(0.50)) if len(participation) else None,
                "volume_participation_p95": float(participation.quantile(0.95)) if len(participation) else None,
                "volume_participation_p99": float(participation.quantile(0.99)) if len(participation) else None,
                "volume_participation_max": float(participation.max()) if len(participation) else None,
                "actions_over_1pct_daily_volume": int(participation.gt(0.01).sum()),
                "actions_over_5pct_daily_volume": int(participation.gt(0.05).sum()),
                "actions_over_100pct_daily_volume": int(participation.gt(1.0).sum()),
            })
    ROOT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(ROOT / "liquidity_participation_audit.csv", index=False)
    pd.DataFrame(exceptions).to_csv(ROOT / "liquidity_over_full_session_volume.csv", index=False)
    (ROOT / "liquidity_source_hashes.json").write_text(
        json.dumps({"source_class": "RUN_ONE_LEGACY_MARKET_RESEARCH_PROXY", "archives": hashes}, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
