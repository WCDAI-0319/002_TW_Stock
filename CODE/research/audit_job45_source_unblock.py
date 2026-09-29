"""Audit the fixed Job4.5 action ledger against the reopened source gate.

This is a diagnostic only.  It does not change the fixed V4 target, simulate
new fills, or treat full-session volume as a decision-time execution source.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
from pandas.errors import EmptyDataError


ROOT = Path("DATA/derived/job45_execution_20260929")
OUT = Path("DATA/derived/job45_execution_source_unblock_20260929")
EVENTS = ROOT / "replays/EXACT_COST10/events"


def read_events() -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for path in sorted(EVENTS.glob("*.csv.gz")):
        try:
            frame = pd.read_csv(path, dtype={"code": str})
        except EmptyDataError:
            continue
        if not frame.empty:
            frames.append(frame)
    if not frames:
        raise ValueError("FIXED_V4_ACTION_LEDGER_EMPTY")
    events = pd.concat(frames, ignore_index=True)
    events["date"] = pd.to_datetime(events["date"], errors="raise")
    if (events["price"] <= 0).any() or (events["notional"] < 0).any():
        raise ValueError("INVALID_PRICE_OR_NOTIONAL")
    return events


def execution_unit_coverage(events: pd.DataFrame) -> pd.DataFrame:
    work = events.copy()
    work["inferred_shares"] = work["notional"] / work["price"]
    rounded = np.rint(work["inferred_shares"])
    work["numerical_dust"] = (work["inferred_shares"] > 0) & (
        work["inferred_shares"] < 1e-6
    )
    work["integer_share_quantity"] = np.isclose(
        work["inferred_shares"], rounded, rtol=0.0, atol=1e-6
    ) & (rounded >= 1)
    work["fractional_share_quantity"] = ~work["integer_share_quantity"] & ~work["numerical_dust"]
    work["ordinary_lot_multiple"] = work["integer_share_quantity"] & (
        rounded >= 1000
    ) & (
        rounded.astype("int64") % 1000 == 0
    )
    work["integer_odd_lot_quantity"] = work["integer_share_quantity"] & (
        rounded >= 1
    ) & (rounded <= 999)
    work["year"] = work["date"].dt.year
    work["month"] = work["date"].dt.to_period("M").astype(str)

    rows: list[dict[str, object]] = []
    for label, group in [("ALL", work), *[(str(y), g) for y, g in work.groupby("year")]]:
        rows.append({
            "year": label,
            "first_action_date": group["date"].min().date().isoformat(),
            "last_action_date": group["date"].max().date().isoformat(),
            "action_count": int(len(group)),
            "unique_codes": int(group["code"].nunique()),
            "unique_months": int(group["month"].nunique()),
            "target_increase_actions": int((group["event_type"] == "TARGET_INCREASE").sum()),
            "target_decrease_actions": int((group["event_type"] == "TARGET_DECREASE").sum()),
            "fractional_inferred_share_actions": int(group["fractional_share_quantity"].sum()),
            "near_zero_numerical_dust_actions": int(group["numerical_dust"].sum()),
            "integer_inferred_share_actions": int(group["integer_share_quantity"].sum()),
            "ordinary_lot_multiple_actions": int(group["ordinary_lot_multiple"].sum()),
            "integer_odd_lot_quantity_actions": int(group["integer_odd_lot_quantity"].sum()),
            "inference_only": True,
        })
    return pd.DataFrame(rows)


def write_source_join_requirements(events: pd.DataFrame) -> None:
    required = events[["date", "event_type", "code", "price", "notional"]].copy()
    required.insert(0, "action_id", np.arange(1, len(required) + 1))
    required["date"] = required["date"].dt.date.astype(str)
    required["inferred_shares"] = required["notional"] / required["price"]
    rounded = np.rint(required["inferred_shares"])
    dust = (required["inferred_shares"] > 0) & (required["inferred_shares"] < 1e-6)
    integer = np.isclose(
        required["inferred_shares"], rounded, rtol=0.0, atol=1e-6
    ) & (rounded >= 1)
    required["share_quantity_status"] = np.where(
        dust,
        "NEAR_ZERO_NUMERICAL_DUST",
        np.where(
            integer,
            np.where(
                (rounded >= 1000) & (rounded % 1000 == 0),
                "ORDINARY_LOT_MULTIPLE",
                "INTEGER_NONSTANDARD_LOT",
            ),
            "FRACTIONAL_INFERRED_SHARES",
        ),
    )
    required["venue_as_of_trade_date"] = "UNRESOLVED_SOURCE_JOIN"
    required["intended_execution_window"] = "NEXT_OPEN_EXISTING_ENGINE"
    required["required_source_fields"] = (
        "venue|timestamp|auction_or_session|bid_ask_trade_price|quantity|unit|revision|available_at"
    )
    required.to_csv(OUT / "fixed_v4_source_join_requirements.csv.gz", index=False)


def source_candidates() -> pd.DataFrame:
    rows = [
        {
            "candidate_id": "RETAINED_REPO_BYTES",
            "market": "TWSE+TPEx",
            "source": "Repository inventory",
            "published_coverage": "Daily OHLCV proxy only",
            "execution_time_price_liquidity": False,
            "historical_2017_2025_fit": False,
            "access_class": "retained",
            "published_monthly_ntd": 0,
            "custom_order_or_quote": False,
            "decision": "REJECT_MISSING_INTRADAY_OR_ORDERBOOK_BYTES",
            "official_url": "N/A",
        },
        {
            "candidate_id": "TWSE_DSP_5_LEVEL",
            "market": "TWSE",
            "source": "TWSE five-level disclosure file",
            "published_coverage": "1992-01-01 through two months before present",
            "execution_time_price_liquidity": True,
            "historical_2017_2025_fit": True,
            "access_class": "paid_internal_use",
            "published_monthly_ntd": 5000,
            "custom_order_or_quote": True,
            "decision": "STOP_PURCHASE_NOT_AUTHORIZED",
            "official_url": "https://eshop.twse.com.tw/en/product/detail/000000006795e6940167a19cde9d0043",
        },
        {
            "candidate_id": "TWSE_MTH_OR_ORD",
            "market": "TWSE",
            "source": "TWSE transaction or order file",
            "published_coverage": "from 2006; only through one year before present",
            "execution_time_price_liquidity": True,
            "historical_2017_2025_fit": False,
            "access_class": "paid_internal_use",
            "published_monthly_ntd": 10000,
            "custom_order_or_quote": True,
            "decision": "REJECT_RECENT_TAIL_AND_STOP_PURCHASE_NOT_AUTHORIZED",
            "official_url": "https://eshop.twse.com.tw/en/product/detail/000000006795e6940167a19f47a10046",
        },
        {
            "candidate_id": "TPEX_STANDARD_DSP_ORD_MTH",
            "market": "TPEx",
            "source": "TPEx disclosure/order/transaction products",
            "published_coverage": "standard product pages begin 2022-11-01",
            "execution_time_price_liquidity": True,
            "historical_2017_2025_fit": False,
            "access_class": "paid_shop_account_and_agreement",
            "published_monthly_ntd": 5000,
            "custom_order_or_quote": True,
            "decision": "REJECT_2017_2022_GAP_AND_STOP_PURCHASE_NOT_AUTHORIZED",
            "official_url": "https://eshop.tpex.org.tw/zh/product/list/35",
        },
        {
            "candidate_id": "TPEX_CUSTOM_HISTORICAL",
            "market": "TPEx",
            "source": "TPEx custom historical execution-time files",
            "published_coverage": "exact pre-2022 coverage and price not published",
            "execution_time_price_liquidity": True,
            "historical_2017_2025_fit": False,
            "access_class": "custom_quote_shop_account_and_agreement",
            "published_monthly_ntd": np.nan,
            "custom_order_or_quote": True,
            "decision": "STOP_CUSTOM_QUOTE_OR_PURCHASE_NOT_AUTHORIZED",
            "official_url": "https://www.tpex.org.tw/zh-tw/service/data/overview.html",
        },
    ]
    return pd.DataFrame(rows)


def capability_record() -> dict[str, object]:
    markers = ("TWSE", "TPEX", "TEJ", "FINMIND", "FUGLE", "CMONEY")
    matched_names = [name for name in os.environ if any(marker in name.upper() for marker in markers)]
    return {
        "schema_version": 1,
        "relevant_credential_name_count": len(matched_names),
        "relevant_credential_present": bool(matched_names),
        "credential_values_inspected_or_recorded": False,
        "retained_intraday_or_orderbook_source_count": 0,
        "retained_source_inventory_method": "repository filename and source-manifest search",
        "note": "Capability inventory only; no credential value is persisted.",
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    events = read_events()
    coverage = execution_unit_coverage(events)
    coverage.to_csv(OUT / "fixed_v4_execution_unit_coverage.csv", index=False)
    write_source_join_requirements(events)
    source_candidates().to_csv(OUT / "source_candidate_matrix.csv", index=False)
    (OUT / "environment_capability.json").write_text(
        json.dumps(capability_record(), indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
