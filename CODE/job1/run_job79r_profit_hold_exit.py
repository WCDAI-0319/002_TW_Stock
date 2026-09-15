"""Materialize JOB79R frozen-tier independent trade ledgers."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.job1.job79r_profit_hold_exit import replay_m50_policy_grid
from CODE.job1.job79r_trade_ledger import decorate_independent_ledger, summarize_independent_ledger
from CODE.job1.run_job78r_tier_contract import _load_m50
from CODE.rapid20.d46_proxy_replay import replay_d46_candidate
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


OUT = ROOT / "DATA" / "derived" / "job1_profit_hold_exit" / "job79r_two_lane_20260915"
RAPID = ROOT / "DATA" / "derived" / "rapid20_job1" / "job77r_select_entry_20260915"
SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
RAPID_IDS = {
    "RADAR": "D93_8_PARENT_UNCAPPED",
    "CORE": "REFINE_S_R0.450_V2.500_D36_ON",
    "HIGH_PRECISION": "REFINE_W_V2.100_R0.750_D36_ON",
}
D46_POLICIES = (
    "D46-FAST-T30-10BD",
    "D46-MAX-T40-20BD",
    "D46-BAL-HIT30-TRAIL12-15BD",
)


def _market(year: int) -> pd.DataFrame:
    archive = SOURCE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
    return load_nested_yearly_market_csv(archive, year)


def _rapid_entries() -> dict[str, pd.DataFrame]:
    labels = pd.read_csv(RAPID / "selector_labeled_streams.csv.gz", dtype={"code": str}, parse_dates=["date"])
    return {
        tier: labels.loc[
            labels.selector.eq(selector) & labels.ca_admissible.astype(bool), ["date", "code"]
        ].assign(entry_tier=f"RAPID20_{tier}")
        for tier, selector in RAPID_IDS.items()
    }


def _m50_entries() -> dict[str, pd.DataFrame]:
    streams = _load_m50()
    return {
        tier: frame.loc[frame.ca_admissible, ["date", "code"]].assign(entry_tier=f"MONSTER50_{tier}")
        for tier, frame in streams.items()
    }


def _metrics(ledger: pd.DataFrame, lane: str, tier: str, policy_id: str) -> tuple[dict[str, object], pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    summary = summarize_independent_ledger(ledger)
    summary.update({"lane": lane, "tier": tier, "policy_id": policy_id})
    tails = ledger["realized_return"].quantile([0.01, 0.05, 0.10, 0.90, 0.95, 0.99]).rename_axis("quantile").reset_index(name="realized_return")
    tails["lane"], tails["tier"], tails["policy_id"] = lane, tier, policy_id
    yearly = ledger.groupby("signal_year", as_index=False).agg(
        trade_count=("code", "size"), mean_return=("realized_return", "mean"), profit_sum=("realized_return", "sum"),
        distinct_codes=("code", "nunique"),
    )
    yearly["lane"], yearly["tier"], yearly["policy_id"] = lane, tier, policy_id
    repeat = ledger.groupby("code", as_index=False).agg(trade_count=("signal_date", "size"), mean_return=("realized_return", "mean"))
    repeat["lane"], repeat["tier"], repeat["policy_id"] = lane, tier, policy_id
    return summary, tails, yearly, repeat


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    m50 = _m50_entries()
    rapid = _rapid_entries()
    ledgers: list[pd.DataFrame] = []
    for year in range(2017, 2026):
        market = _market(year)
        for tier, entries in m50.items():
            part = entries.loc[entries.date.dt.year.eq(year)]
            if not part.empty:
                replay = replay_m50_policy_grid(part, market)
                if not replay.empty:
                    replay["lane"], replay["tier"] = "MONSTER50", tier
                    for policy_id, policy_rows in replay.groupby("policy_id", sort=False):
                        ledgers.append(decorate_independent_ledger(policy_rows, market, policy_id=policy_id))
        for tier, entries in rapid.items():
            part = entries.loc[entries.date.dt.year.eq(year)]
            for policy in D46_POLICIES:
                if not part.empty:
                    replay = replay_d46_candidate(part, market, policy)
                    if not replay.empty:
                        replay["lane"], replay["tier"] = "RAPID20", tier
                        ledgers.append(decorate_independent_ledger(replay, market, policy_id=policy))
        print(json.dumps({"year": year, "completed": True}, ensure_ascii=True), flush=True)
    ledger = pd.concat(ledgers, ignore_index=True)
    ledger["signal_date"] = pd.to_datetime(ledger["signal_date"])
    ledger["entry_date"] = pd.to_datetime(ledger["entry_date"])
    ledger["exit_date"] = pd.to_datetime(ledger["exit_date"])
    ledger.to_csv(OUT / "independent_trade_ledger.csv.gz", index=False, compression="gzip")
    metrics, tails, yearly, repeat = [], [], [], []
    for (lane, tier, policy), block in ledger.groupby(["lane", "tier", "policy_id"], sort=True):
        summary, one_tail, one_yearly, one_repeat = _metrics(block, lane, tier, policy)
        metrics.append(summary); tails.append(one_tail); yearly.append(one_yearly); repeat.append(one_repeat)
    pd.DataFrame(metrics).to_csv(OUT / "trade_metrics.csv", index=False)
    pd.concat(tails, ignore_index=True).to_csv(OUT / "return_tails.csv", index=False)
    pd.concat(yearly, ignore_index=True).to_csv(OUT / "yearly_trade_metrics.csv", index=False)
    pd.concat(repeat, ignore_index=True).to_csv(OUT / "repeat_code_diagnostic.csv", index=False)
    pd.DataFrame([
        {"lane": "MONSTER50", "semantic_audit": "D42_D44_COMPATIBLE_WITH_EXPLICIT_EXECUTION_MAPPING", "mapping": "D20 B research tier uses legacy D42/D44 as a downstream replay only; no selector identity claim."},
        {"lane": "MONSTER50", "semantic_audit": "D69_D72_HISTORICAL_REFERENCE_ONLY", "mapping": "No exact frozen B-family mapping; excluded from policy grid."},
        {"lane": "RAPID20", "semantic_audit": "D46_DIRECT_COMPATIBLE", "mapping": "Fast, Max, and Balanced replayed across all frozen Rapid tiers."},
        {"lane": "RAPID20", "semantic_audit": "D58_D62_D63_D64_HISTORICAL_REFERENCE_ONLY", "mapping": "Repair branches retained as references and not substituted."},
    ]).to_csv(OUT / "semantic_compatibility_audit.csv", index=False)
    pd.DataFrame([
        {"artifact": "m50_candidates_and_labels", "path": "DATA/derived/monster50_job1/job76r_d20_inspired_refinement_20260915", "pit_status": "PIT_PROXY_RESEARCH_ONLY"},
        {"artifact": "rapid_selector_labels", "path": str(RAPID.relative_to(ROOT)), "pit_status": "PIT_PROXY_RESEARCH_ONLY"},
        {"artifact": "market", "path": str(SOURCE), "pit_status": "PIT_PROXY_RESEARCH_ONLY"},
    ]).to_csv(OUT / "source_manifest.csv", index=False)
    print(pd.DataFrame(metrics).to_json(orient="records"))


if __name__ == "__main__":
    main()
