"""PIT industry intervals with dated market-lifecycle resolution."""

from __future__ import annotations

import pandas as pd


WINDOW_START = pd.Timestamp("2017-01-01")
WINDOW_END = pd.Timestamp("2025-12-31")


def materialize_industry_intervals(anchor, names, events, listings, tradable_presence, *, market_lifecycles=None, industry_seeds=None):
    """Build dated intervals without inferring a market from a bare code."""
    anchors = _standardize(anchor, {"market", "anchor_date", "code", "industry_code"})
    listing_rows = _standardize(listings, {"market", "code", "listing_date", "initial_industry_code"})
    event_rows = _standardize(events, {"market", "code", "old_industry", "new_industry", "effective_date", "evidence_grade"})
    presence = _standardize(tradable_presence, {"date", "code"})
    if presence.date.lt(WINDOW_START).any() or presence.date.gt(WINDOW_END).any():
        raise ValueError("industry materialization accepts only the sealed 2017-2025 window")
    name_rows = _standardize(names.rename(columns={"industry_name_2025": "industry_name"}), {"market", "industry_code", "industry_name"})
    lifecycles = _prepare_lifecycles(market_lifecycles, anchors, listing_rows)
    seeds = _prepare_seeds(industry_seeds)
    code_to_name = {(r.market, r.industry_code): _normalize_name(r.industry_name) for r in name_rows.itertuples(index=False)}
    name_to_code = {(r.market, _normalize_name(r.industry_name)): r.industry_code for r in name_rows.itertuples(index=False)}

    invalid_lifecycles = _invalid_lifecycle_codes(lifecycles)
    intervals, event_conflicts = [], set()
    for lifecycle in lifecycles.itertuples(index=False):
        if lifecycle.code in invalid_lifecycles:
            continue
        built, conflict = _build_lifecycle_intervals(lifecycle, anchors, listing_rows, event_rows, seeds, name_to_code, code_to_name)
        if conflict:
            event_conflicts.add(lifecycle.code)
        else:
            intervals.extend(built)

    result = pd.DataFrame(intervals, columns=["market", "code", "industry_code", "industry_name", "valid_from", "valid_to", "provenance"])
    missing_codes, missing_rows, unresolved_market_rows = _coverage_gaps(presence, lifecycles, result, invalid_lifecycles | event_conflicts)
    return result, {
        "missing_historical_tradable_security_date_industry": missing_rows,
        "unmapped_codes": sorted(missing_codes),
        "unresolved_market_rows": unresolved_market_rows,
        "lifecycle_conflict_codes": sorted(invalid_lifecycles),
        "event_chain_conflict_codes": sorted(event_conflicts),
        "interval_count": len(result),
    }


def _prepare_lifecycles(lifecycles, anchors, listings):
    if lifecycles is not None:
        rows = _standardize(lifecycles, {"market", "code", "valid_from", "valid_to"})
        return rows[(rows.valid_from <= WINDOW_END) & (rows.valid_to >= WINDOW_START)].copy()
    rows = [{"market": r.market, "code": r.code, "valid_from": max(WINDOW_START, r.listing_date), "valid_to": WINDOW_END} for r in listings.itertuples(index=False)]
    for r in anchors.itertuples(index=False):
        if not any(x["market"] == r.market and x["code"] == r.code for x in rows):
            rows.append({"market": r.market, "code": r.code, "valid_from": WINDOW_START, "valid_to": WINDOW_END})
    return pd.DataFrame(rows, columns=["market", "code", "valid_from", "valid_to"])


def _prepare_seeds(seeds):
    if seeds is None:
        return pd.DataFrame(columns=["market", "code", "seed_date", "industry_code"])
    return _standardize(seeds, {"market", "code", "seed_date", "industry_code"})


def _invalid_lifecycle_codes(lifecycles):
    invalid = set()
    for code, rows in lifecycles.groupby("code"):
        ordered = rows.sort_values(["valid_from", "valid_to"])
        if ordered.valid_from.gt(ordered.valid_to).any() or ordered.valid_from.iloc[1:].le(ordered.valid_to.iloc[:-1].to_numpy()).any():
            invalid.add(code)
    return invalid


def _build_lifecycle_intervals(lifecycle, anchors, listings, events, seeds, name_to_code, code_to_name):
    market, code, start, end = lifecycle.market, lifecycle.code, lifecycle.valid_from, lifecycle.valid_to
    rows = events[(events.market == market) & (events.code == code)].sort_values("effective_date")
    seed = seeds[(seeds.market == market) & (seeds.code == code) & (seeds.seed_date <= start)].sort_values("seed_date")
    listing = listings[(listings.market == market) & (listings.code == code) & (listings.listing_date <= start)].sort_values("listing_date")
    if not listing.empty and (seed.empty or listing.iloc[-1].listing_date >= seed.iloc[-1].seed_date):
        base_date, state, provenance = listing.iloc[-1].listing_date, _resolve_industry(listing.iloc[-1].initial_industry_code, market, name_to_code), "LISTING_INITIAL_INDUSTRY"
    elif not seed.empty:
        base_date, state, provenance = seed.iloc[-1].seed_date, seed.iloc[-1].industry_code, "OFFICIAL_2017_INDUSTRY_SEED"
    else:
        code_anchor = anchors[(anchors.market == market) & (anchors.code == code)]
        if code_anchor.empty:
            return [], False
        base_date, state, provenance = start, str(code_anchor.iloc[0].industry_code), "IMMUTABLE_2025_ANCHOR_REVERSED_EVENTS"
        for event in rows[rows.effective_date > start].sort_values("effective_date", ascending=False).itertuples(index=False):
            state = _resolve_industry(event.old_industry, market, name_to_code)
    if state is None:
        return [], False
    for event in rows[(rows.effective_date >= base_date) & (rows.effective_date < start)].itertuples(index=False):
        old, new = _resolve_industry(event.old_industry, market, name_to_code), _resolve_industry(event.new_industry, market, name_to_code)
        if old != state or new is None:
            return [], True
        state = new
    inside = rows[(rows.effective_date > start) & (rows.effective_date <= end)]
    if inside.effective_date.duplicated().any():
        return [], True
    boundaries, output = [start] + inside.effective_date.tolist(), []
    for index, valid_from in enumerate(boundaries):
        if index:
            event = inside[inside.effective_date == valid_from].iloc[0]
            old, new = _resolve_industry(event.old_industry, market, name_to_code), _resolve_industry(event.new_industry, market, name_to_code)
            if old != state or new is None:
                return [], True
            state, provenance = new, str(event.evidence_grade)
        valid_to = boundaries[index + 1] - pd.Timedelta(days=1) if index + 1 < len(boundaries) else end
        output.append({"market": market, "code": code, "industry_code": state, "industry_name": code_to_name.get((market, state), state), "valid_from": valid_from.strftime("%Y-%m-%d"), "valid_to": valid_to.strftime("%Y-%m-%d"), "provenance": provenance})
    return output, False


def _coverage_gaps(presence, lifecycles, intervals, bad_codes):
    resolved = _resolve_market_rows(presence, lifecycles)
    unresolved = resolved.market.isna() | resolved.code.isin(bad_codes)
    resolved["_uncovered"] = False
    if not intervals.empty:
        bounds = intervals.copy()
        bounds[["valid_from", "valid_to"]] = bounds[["valid_from", "valid_to"]].apply(pd.to_datetime, errors="raise")
        joined = pd.merge_asof(resolved.loc[~unresolved].sort_values(["date", "code"]), bounds.sort_values(["valid_from", "code", "market"]), left_on="date", right_on="valid_from", by=["code", "market"], direction="backward")
        missing_ids = joined.loc[joined.valid_to.isna() | joined.valid_to.lt(joined.date), "_presence_row_id"]
        resolved.loc[resolved._presence_row_id.isin(missing_ids), "_uncovered"] = True
    else:
        resolved["_uncovered"] = True
    missing = unresolved | resolved._uncovered
    return set(resolved.loc[missing, "code"]), int(missing.sum()), int(unresolved.sum())


def _resolve_market_rows(presence, lifecycles):
    rows = presence.copy().sort_values(["date", "code"])
    rows["_presence_row_id"] = range(len(rows))
    if lifecycles.empty:
        rows["market"] = pd.NA
        return rows
    starts = lifecycles.rename(columns={"valid_to": "lifecycle_valid_to"}).sort_values(["valid_from", "code"])
    matched = pd.merge_asof(rows, starts, left_on="date", right_on="valid_from", by="code", direction="backward")
    matched.loc[matched.lifecycle_valid_to.isna() | matched.lifecycle_valid_to.lt(matched.date), "market"] = pd.NA
    return matched


def _standardize(rows, required):
    missing = sorted(required - set(rows.columns))
    if missing:
        raise ValueError(f"missing industry input columns: {missing}")
    result = rows.copy()
    for column in {"code", "industry_code", "initial_industry_code", "old_industry", "new_industry"} & set(result.columns):
        result[column] = result[column].astype(str).str.strip().str.zfill(4) if column == "code" else result[column].astype(str).str.strip()
    for column in {"date", "anchor_date", "listing_date", "effective_date", "seed_date", "valid_from", "valid_to"} & set(result.columns):
        result[column] = pd.to_datetime(result[column], errors="raise")
    return result


def _resolve_industry(value, market, name_to_code):
    text = str(value).strip()
    return None if not text or text.lower() == "nan" else name_to_code.get((market, _normalize_name(text)), text)


def _normalize_name(value):
    text = str(value).strip()
    return {"其他業": "其他", "觀光事業": "觀光餐旅", "電子商務": "電子商務業"}.get(text, text)
