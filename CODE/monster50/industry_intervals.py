"""PIT industry interval reconstruction from the approved Job 1 package."""

from __future__ import annotations

import pandas as pd


WINDOW_START = pd.Timestamp("2017-01-01")
WINDOW_END = pd.Timestamp("2025-12-31")


def materialize_industry_intervals(
    anchor: pd.DataFrame,
    names: pd.DataFrame,
    events: pd.DataFrame,
    listings: pd.DataFrame,
    tradable_presence: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, object]]:
    """Build dated intervals and report every unclassified tradable row.

    The function intentionally leaves a row unmapped when the authorized package
    lacks a unique market/code classification chain. It never uses a current
    category as a historical fallback.
    """
    anchors = _standardize(anchor, {"market", "anchor_date", "code", "industry_code"})
    listing_rows = _standardize(listings, {"market", "code", "listing_date", "initial_industry_code"})
    event_rows = _standardize(events, {"market", "code", "old_industry", "new_industry", "effective_date", "evidence_grade"})
    presence = _standardize(tradable_presence, {"date", "code"})
    name_input = names.rename(columns={"industry_name_2025": "industry_name"})
    name_rows = _standardize(name_input, {"market", "industry_code", "industry_name"})
    code_to_name = {(row.market, row.industry_code): _normalize_name(row.industry_name) for row in name_rows.itertuples(index=False)}
    name_to_code = {(row.market, _normalize_name(row.industry_name)): row.industry_code for row in name_rows.itertuples(index=False)}

    entities = set(zip(anchors.market, anchors.code)) | set(zip(listing_rows.market, listing_rows.code))
    by_code: dict[str, list[str]] = {}
    for market, code in entities:
        by_code.setdefault(code, []).append(market)

    intervals: list[dict[str, object]] = []
    for market, code in sorted(entities):
        code_anchor = anchors[(anchors.market == market) & (anchors.code == code)]
        code_listing = listing_rows[(listing_rows.market == market) & (listing_rows.code == code)].sort_values("listing_date")
        code_events = event_rows[(event_rows.market == market) & (event_rows.code == code)].sort_values("effective_date")
        start, state, provenance = _initial_state(code_anchor, code_listing, code_events, market, name_to_code)
        if state is None or start > WINDOW_END:
            continue
        boundaries = [start] + [date for date in code_events.effective_date if start < date <= WINDOW_END]
        for index, valid_from in enumerate(boundaries):
            if index:
                event = code_events[code_events.effective_date == valid_from].iloc[-1]
                state = _resolve_industry(event.new_industry, market, name_to_code)
                provenance = str(event.evidence_grade)
            valid_to = (boundaries[index + 1] - pd.Timedelta(days=1)) if index + 1 < len(boundaries) else WINDOW_END
            if state is None:
                continue
            intervals.append({
                "market": market,
                "code": code,
                "industry_code": state,
                "industry_name": code_to_name.get((market, state), state),
                "valid_from": valid_from.strftime("%Y-%m-%d"),
                "valid_to": valid_to.strftime("%Y-%m-%d"),
                "provenance": provenance,
            })

    result = pd.DataFrame(intervals, columns=["market", "code", "industry_code", "industry_name", "valid_from", "valid_to", "provenance"])
    missing_codes, missing_rows = _coverage_gaps(presence, result, by_code)
    return result, {
        "missing_historical_tradable_security_date_industry": missing_rows,
        "unmapped_codes": sorted(missing_codes),
        "interval_count": len(result),
    }


def _initial_state(anchor: pd.DataFrame, listings: pd.DataFrame, events: pd.DataFrame, market: str, name_to_code: dict[tuple[str, str], str]) -> tuple[pd.Timestamp, str | None, str]:
    if not listings.empty:
        listing = listings.iloc[0]
        start = max(WINDOW_START, listing.listing_date)
        state = _resolve_industry(listing.initial_industry_code, market, name_to_code)
        return start, state, "LISTING_INITIAL_INDUSTRY"
    if anchor.empty:
        return WINDOW_START, None, "MISSING_AUTHORIZED_CHAIN"
    state = str(anchor.iloc[0].industry_code)
    for event in events.sort_values("effective_date", ascending=False).itertuples(index=False):
        if event.effective_date > WINDOW_START:
            state = _resolve_industry(event.old_industry, market, name_to_code)
    return WINDOW_START, state, "IMMUTABLE_2025_ANCHOR_REVERSED_EVENTS"


def _coverage_gaps(presence: pd.DataFrame, intervals: pd.DataFrame, by_code: dict[str, list[str]]) -> tuple[set[str], int]:
    market_by_code = {code: markets[0] for code, markets in by_code.items() if len(markets) == 1}
    rows = presence.copy()
    rows["market"] = rows["code"].map(market_by_code)
    unmapped = rows["market"].isna()
    resolved = rows.loc[~unmapped, ["date", "code", "market"]].sort_values(["date", "code", "market"])
    bounds = intervals.copy()
    bounds["valid_from"] = pd.to_datetime(bounds["valid_from"], errors="raise")
    bounds["valid_to"] = pd.to_datetime(bounds["valid_to"], errors="raise")
    joined = pd.merge_asof(
        resolved,
        bounds.sort_values(["valid_from", "code", "market"]),
        left_on="date",
        right_on="valid_from",
        by=["code", "market"],
        direction="backward",
    )
    out_of_interval = joined["valid_to"].isna() | joined["valid_to"].lt(joined["date"])
    missing_codes = set(rows.loc[unmapped, "code"]) | set(joined.loc[out_of_interval, "code"])
    return missing_codes, int(unmapped.sum() + out_of_interval.sum())


def _standardize(rows: pd.DataFrame, required: set[str]) -> pd.DataFrame:
    missing = sorted(required - set(rows.columns))
    if missing:
        raise ValueError(f"missing industry input columns: {missing}")
    result = rows.copy()
    for column in {"code", "industry_code", "initial_industry_code", "old_industry", "new_industry"} & set(result.columns):
        result[column] = result[column].astype(str).str.strip().str.zfill(4) if column == "code" else result[column].astype(str).str.strip()
    for column in {"date", "anchor_date", "listing_date", "effective_date"} & set(result.columns):
        result[column] = pd.to_datetime(result[column], errors="raise")
    return result


def _resolve_industry(value: object, market: str, name_to_code: dict[tuple[str, str], str]) -> str | None:
    text = str(value).strip()
    if not text or text.lower() == "nan":
        return None
    return name_to_code.get((market, _normalize_name(text)), text)


def _normalize_name(value: object) -> str:
    aliases = {"其他業": "其他", "觀光事業": "觀光餐旅", "電子商務": "電子商務業"}
    text = str(value).strip()
    return aliases.get(text, text)
