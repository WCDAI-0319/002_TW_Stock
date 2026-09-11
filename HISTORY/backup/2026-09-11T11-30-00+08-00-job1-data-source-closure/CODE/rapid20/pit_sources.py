"""PIT-safe primitives for Rapid20 official-source certification."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

import pandas as pd


FORBIDDEN_NAME_MARKERS = ("ETF", "ETN", "WARRANT", "PREFERRED", "TDR", "FUND", "CB")
RECOVERED_THRESHOLD_SHA256 = "465cfb0d294c4571481be25f26e4638f1e26b289627a30db496aa85d3b2bf205"
FEATURE_COLUMNS = ("ret60", "ret10", "vol20", "vol5_20", "rs20")

_RECOVERED_THRESHOLDS = (
    (2018, 0.36477905511856096, 0.11320757865905762, 0.048567749653011555, 2.0386333107948307, 0.37784796357154893, "2017-01-03", "2017-12-31"),
    (2019, 0.32068967819213867, 0.11423850655555708, 0.051356258336454685, 2.0248446464538574, 0.3846159386634828, "2017-01-03", "2018-12-31"),
    (2020, 0.3297872543334961, 0.11191332340240479, 0.0492927560582757, 2.027970933914184, 0.36214978098869266, "2017-01-03", "2019-12-31"),
    (2021, 0.3862302005290985, 0.1297280192375183, 0.05356277246028185, 2.0395633578300476, 0.4037366956472397, "2017-01-03", "2020-12-31"),
    (2022, 0.4145640373229964, 0.13784985542297312, 0.05561681911349292, 2.0511594772338855, 0.44144685983657844, "2017-01-03", "2021-12-31"),
    (2023, 0.39215683937072754, 0.13409960269927979, 0.05514700207859252, 2.0474663853645314, 0.42862506866455075, "2017-01-03", "2022-12-31"),
    (2024, 0.39929330348968506, 0.13364052772521973, 0.05450301319360729, 2.0567120552062983, 0.42837557315826147, "2017-01-03", "2023-12-31"),
    (2025, 0.37881212681531895, 0.12918932437896727, 0.053888507149219505, 2.053958535194397, 0.41036108599090576, "2017-01-03", "2024-12-31"),
)


def filter_ordinary_common_rows(rows: pd.DataFrame) -> pd.DataFrame:
    required = {"code", "name", "market", "close", "volume"}
    if missing := sorted(required - set(rows.columns)):
        raise ValueError(f"market rows missing columns: {missing}")
    result = rows.copy()
    result["code"] = result["code"].astype(str).str.zfill(4)
    names = result["name"].astype(str).str.upper()
    types = result.get("instrument_type", pd.Series("ordinary_common", index=result.index)).fillna("ordinary_common").astype(str).str.lower()
    forbidden = names.str.contains("|".join(FORBIDDEN_NAME_MARKERS), regex=True) | ~types.isin({"ordinary_common", "common", ""})
    result["close"] = pd.to_numeric(result["close"], errors="coerce")
    result["volume"] = pd.to_numeric(result["volume"], errors="coerce")
    return result.loc[~forbidden & result["close"].gt(0) & result["volume"].ge(0)].reset_index(drop=True)


def build_0050_continuity(rows: pd.DataFrame, events: pd.DataFrame) -> pd.DataFrame:
    required_rows = {"date", "close"}
    required_events = {"event_date", "reference_price"}
    if missing := sorted(required_rows - set(rows.columns)):
        raise ValueError(f"0050 rows missing columns: {missing}")
    if missing := sorted(required_events - set(events.columns)):
        raise ValueError(f"0050 events missing columns: {missing}")
    result = rows.copy()
    result["date"] = pd.to_datetime(result["date"], errors="raise")
    result["close"] = pd.to_numeric(result["close"], errors="raise")
    result = result.sort_values("date").reset_index(drop=True)
    reference = events.copy()
    reference["event_date"] = pd.to_datetime(reference["event_date"], errors="raise")
    reference["reference_price"] = pd.to_numeric(reference["reference_price"], errors="raise")
    result = result.merge(reference[["event_date", "reference_price"]], left_on="date", right_on="event_date", how="left")
    prior_close = result["close"].shift(1)
    result["daily_factor"] = result["close"] / prior_close
    event_rows = result["reference_price"].notna()
    result.loc[event_rows, "daily_factor"] = result.loc[event_rows, "close"] / result.loc[event_rows, "reference_price"]
    result.loc[0, "daily_factor"] = 1.0
    result["continuity_close"] = result["daily_factor"].cumprod()
    result["benchmark_ret20"] = result["continuity_close"].pct_change(20, fill_method=None)
    return result.drop(columns=["event_date"])


def persist_raw_source(
    *, root: Path, family: str, market: str, requested_date: str, url: str,
    payload: bytes, schema: Mapping[str, str], units: Mapping[str, str],
    retrieved_at: str | None = None,
) -> dict[str, Any]:
    """Persist untouched official bytes with date, schema, units, and hash."""
    if not payload:
        raise ValueError("official source payload is empty")
    data_date = pd.Timestamp(requested_date).date().isoformat()
    safe_family = _safe_component(family)
    safe_market = _safe_component(market).upper()
    relative = Path("raw") / safe_family / safe_market / data_date[:4] / f"{data_date}.bin"
    raw_path = root / relative
    raw_path.parent.mkdir(parents=True, exist_ok=True)
    raw_path.write_bytes(payload)
    record: dict[str, Any] = {
        "family": safe_family, "market": safe_market, "data_date": data_date,
        "url": url, "raw_path": relative.as_posix(),
        "raw_sha256": hashlib.sha256(payload).hexdigest(), "raw_size_bytes": len(payload),
        "schema": dict(schema), "units": dict(units),
        "retrieved_at": retrieved_at or datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "hash_basis": "raw_official_response_bytes",
    }
    manifest_path = root / "source_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {"schema_version": 1, "sources": []}
    existing = [item for item in manifest.get("sources", []) if item.get("raw_path") != record["raw_path"]]
    manifest["sources"] = sorted(existing + [record], key=lambda item: (item["family"], item["market"], item["data_date"]))
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
    return record


def materialize_official_source(
    *, root: Path, family: str, market: str, requested_date: str, url: str,
    schema: Mapping[str, str], units: Mapping[str, str], fetch_bytes: Callable[[str], bytes],
) -> dict[str, Any]:
    """Fetch one official date and persist raw bytes before any parsing."""
    return persist_raw_source(root=root, family=family, market=market, requested_date=requested_date,
                              url=url, payload=fetch_bytes(url), schema=schema, units=units)


def build_ordinary_lifecycle_universe(daily_rows: pd.DataFrame, lifecycle: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Intersect official daily presence with independent dated ordinary-stock intervals."""
    _require(daily_rows, {"date", "code", "name", "market", "close", "volume"}, "daily rows")
    _require(lifecycle, {"code", "market", "start_date", "end_date", "instrument_type"}, "lifecycle")
    input_count = len(daily_rows)
    daily = filter_ordinary_common_rows(daily_rows)
    daily["date"] = pd.to_datetime(daily["date"], errors="raise").dt.normalize()
    life = lifecycle.copy()
    life["code"] = life["code"].astype(str).str.zfill(4)
    life["market"] = life["market"].astype(str).str.upper()
    life["start_date"] = pd.to_datetime(life["start_date"], errors="raise").dt.normalize()
    life["end_date"] = pd.to_datetime(life["end_date"], errors="coerce").dt.normalize()
    life = life.loc[life["instrument_type"].fillna("").astype(str).str.lower().isin({"ordinary_common", "common", ""})]
    merged = daily.merge(life, on=["code", "market"], how="inner")
    valid = merged["date"].ge(merged["start_date"]) & (merged["end_date"].isna() | merged["date"].le(merged["end_date"]))
    result = merged.loc[valid, daily.columns].sort_values(["date", "code", "market"]).reset_index(drop=True)
    duplicates = int(result.duplicated(["date", "code"], keep=False).sum())
    if duplicates:
        raise ValueError("lifecycle transfer leaves duplicate code/date market presence")
    return result, {
        "daily_input_count": input_count,
        "excluded_forbidden_instrument_count": input_count - len(daily),
        "lifecycle_valid_count": len(result),
        "duplicate_code_date_count": duplicates,
    }


def apply_event_quarantine(market_rows: pd.DataFrame, event_rows: pd.DataFrame, *, sessions: int = 60) -> pd.DataFrame:
    """Mark e through e+60 observations, not calendar days, as unsafe raw-price rows."""
    if sessions < 0:
        raise ValueError("quarantine sessions must be nonnegative")
    _require(market_rows, {"date", "code"}, "market rows")
    _require(event_rows, {"event_date", "code"}, "corporate-action rows")
    result = market_rows.copy()
    result["date"] = pd.to_datetime(result["date"], errors="raise").dt.normalize()
    result["code"] = result["code"].astype(str).str.zfill(4)
    result["ca_quarantine_clean"] = True
    events = event_rows[["event_date", "code"]].copy()
    events["event_date"] = pd.to_datetime(events["event_date"], errors="raise").dt.normalize()
    events["code"] = events["code"].astype(str).str.zfill(4)
    for code, indexes in result.groupby("code", sort=False).groups.items():
        ordered = result.loc[list(indexes)].sort_values("date").index.tolist()
        position = {result.at[index, "date"]: i for i, index in enumerate(ordered)}
        for event_date in events.loc[events["code"].eq(code), "event_date"].drop_duplicates():
            if event_date in position:
                start = position[event_date]
                result.loc[ordered[start : start + sessions + 1], "ca_quarantine_clean"] = False
    return result


def build_official_feature_panel(market_rows: pd.DataFrame, corporate_action_events: pd.DataFrame, benchmark_events: pd.DataFrame) -> pd.DataFrame:
    """Compute only decision-close Rapid20 features from official observed rows."""
    _require(market_rows, {"date", "code", "close", "volume"}, "official market rows")
    rows = market_rows.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise").dt.normalize()
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    rows["close"] = pd.to_numeric(rows["close"], errors="raise")
    rows["volume"] = pd.to_numeric(rows["volume"], errors="raise")
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later market rows are sealed")
    if rows.duplicated(["code", "date"]).any() or rows["close"].le(0).any() or rows["volume"].lt(0).any():
        raise ValueError("official rows require unique code/date, positive close, and nonnegative volume")
    rows = apply_event_quarantine(rows, corporate_action_events).sort_values(["code", "date"]).reset_index(drop=True)
    grouped = rows.groupby("code", sort=False)
    rows["ret60"] = grouped["close"].pct_change(60, fill_method=None)
    rows["ret10"] = grouped["close"].pct_change(10, fill_method=None)
    rows["ret20"] = grouped["close"].pct_change(20, fill_method=None)
    returns = grouped["close"].pct_change(fill_method=None)
    rows["vol20"] = returns.groupby(rows["code"], sort=False).transform(lambda item: item.rolling(20, min_periods=20).std())
    volume5 = grouped["volume"].transform(lambda item: item.rolling(5, min_periods=5).mean())
    volume20 = grouped["volume"].transform(lambda item: item.rolling(20, min_periods=20).mean())
    rows["vol5_20"] = volume5 / volume20.where(volume20.ne(0))
    benchmark_rows = rows.loc[rows["code"].eq("0050"), ["date", "close"]]
    if benchmark_rows.empty:
        raise ValueError("official market rows have no 0050 benchmark")
    benchmark = build_0050_continuity(benchmark_rows, benchmark_events)[["date", "benchmark_ret20"]]
    rows = rows.merge(benchmark, on="date", how="left")
    rows["rs20"] = rows["ret20"] - rows["benchmark_ret20"]
    rows["decision_time_only"] = True
    rows["pit_valid"] = rows["ca_quarantine_clean"] & rows[list(FEATURE_COLUMNS)].notna().all(axis=1)
    return rows


def frozen_threshold_table() -> pd.DataFrame:
    """Return the verbatim recovered 2018-2025 threshold authority."""
    result = pd.DataFrame(_RECOVERED_THRESHOLDS, columns=("signal_year", "ret60", "ret10", "vol20", "vol5_20", "rs20", "training_start", "training_end"))
    result["lane"] = "RAPID_ONLY_V2"
    result["method"] = "PIT_PRIOR_CALENDAR_YEARS"
    result["source_hash_ref"] = RECOVERED_THRESHOLD_SHA256
    result.attrs["handoff_sha256"] = RECOVERED_THRESHOLD_SHA256
    return result


def generate_frozen_candidates(feature_rows: pd.DataFrame, thresholds: pd.DataFrame | None = None) -> pd.DataFrame:
    """Apply only frozen thresholds and prove training_end precedes every signal."""
    _require(feature_rows, {"date", "code", *FEATURE_COLUMNS, "pit_valid", "ca_quarantine_clean", "lane"}, "feature rows")
    table = frozen_threshold_table() if thresholds is None else thresholds.copy()
    _require(table, {"signal_year", *FEATURE_COLUMNS, "training_start", "training_end"}, "threshold table")
    rows = feature_rows.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise").dt.normalize()
    rows["code"] = rows["code"].astype(str).str.zfill(4)
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later candidate generation is sealed")
    rows["signal_year"] = rows["date"].dt.year
    table["training_start"] = pd.to_datetime(table["training_start"], errors="raise").dt.normalize()
    table["training_end"] = pd.to_datetime(table["training_end"], errors="raise").dt.normalize()
    if table.duplicated("signal_year").any():
        raise ValueError("threshold table has duplicate signal years")
    joined = rows.merge(table, on="signal_year", suffixes=("", "_threshold"), how="inner")
    if not joined["training_end"].lt(joined["date"]).all():
        raise ValueError("training_end must be strictly before every signal_date")
    eligible = joined["pit_valid"].fillna(False).astype(bool) & joined["ca_quarantine_clean"].fillna(False).astype(bool) & joined["lane"].eq("RAPID_ONLY_V2")
    for feature in FEATURE_COLUMNS:
        eligible &= pd.to_numeric(joined[feature], errors="coerce").ge(pd.to_numeric(joined[f"{feature}_threshold"], errors="coerce"))
    result = joined.loc[eligible, ["date", "code", "training_start", "training_end", "lane"]].rename(columns={"date": "signal_date"}).copy()
    result["rule_id"] = "RAPID20-D93-8-GENERATED-SCANNER"
    return result.sort_values(["signal_date", "code"]).reset_index(drop=True)


def replay_hash(rows: pd.DataFrame) -> str:
    """Hash rows independent of their incoming order for deterministic replay."""
    stable = rows.copy().reindex(sorted(rows.columns), axis=1)
    stable = stable.sort_values(list(stable.columns), kind="mergesort", na_position="first").reset_index(drop=True)
    return hashlib.sha256(stable.to_csv(index=False, lineterminator="\n").encode("utf-8")).hexdigest()


def _require(rows: pd.DataFrame, required: set[str], label: str) -> None:
    if missing := sorted(required - set(rows.columns)):
        raise ValueError(f"{label} missing columns: {missing}")


def _safe_component(value: str) -> str:
    result = "".join(char if char.isalnum() or char in "_-" else "_" for char in str(value))
    if not result:
        raise ValueError("source family and market must not be empty")
    return result
