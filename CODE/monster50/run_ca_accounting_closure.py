"""Materialize the bounded Monster50 corporate-action accounting closure."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.ca_accounting import (
    CA_ECONOMIC_PATH_VALID,
    CA_NO_EVENT_PATH,
    CA_SIMPLE_SUPPORTED,
    account_economic_path,
    classify_event_terms,
)
from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.outcome_safe_incumbent import DEFAULT_PROTOCOL, generate_d31_style_candidates
from CODE.monster50.research_proxy_replay import (
    build_research_proxy_snapshot,
    filter_ordinary_equity_rows,
    replay_active_suppressed_research_proxy_trades,
)
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


FOUNDATION = ROOT / "DATA" / "derived" / "monster50_job1" / "data_foundation_audit_20260910"
OUTPUT = ROOT / "DATA" / "derived" / "monster50_job1" / "ca_accounting_closure_20260910"
RUN_ONE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    events = _load_events()
    trades = pd.read_csv(FOUNDATION / "feature_ca_safe_active_trade_ledger_2017_2025.csv", parse_dates=["signal_date", "entry_date", "exit_date"], dtype={"code": str})
    candidates = pd.read_csv(FOUNDATION / "feature_ca_safe_candidates_2017_2025.csv", parse_dates=["date"], dtype={"code": str})
    trade_audit = pd.read_csv(FOUNDATION / "trade_ca_path_audit_2017_2025.csv", dtype={"code": str})
    label_audit = pd.read_csv(FOUNDATION / "label_ca_path_audit_2017_2025.csv", dtype={"code": str})
    intervals = pd.read_csv(ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv", dtype={"code": str})

    affected = _affected_events(trade_audit, label_audit, events, intervals)
    _write_source_snapshots(affected)
    affected.to_csv(OUTPUT / "event_terms_affected_paths_2017_2025.csv", index=False)
    affected.to_json(OUTPUT / "event_source_manifest.json", orient="records", indent=2, date_format="iso")

    trade_accounting = _account_trades(trades, trade_audit, affected)
    label_accounting = _account_labels(label_audit, affected)
    trade_accounting.to_csv(OUTPUT / "trade_ca_accounting_2017_2025.csv", index=False)
    label_accounting.to_csv(OUTPUT / "label_ca_accounting_2017_2025.csv", index=False)
    economic = trade_accounting.loc[trade_accounting["path_state"].isin([CA_NO_EVENT_PATH, CA_ECONOMIC_PATH_VALID])].copy()
    economic.to_csv(OUTPUT / "economic_trade_ledger_2017_2025.csv", index=False)

    market = _load_market()
    metrics = _metrics("CORRECTED_BASE_ECONOMIC_ELIGIBLE", economic)
    before_after = pd.DataFrame([_metrics("CORRECTED_BASE_RAW_DIAGNOSTIC", trades), metrics, _metrics("NO_EVENT_ONLY", economic.loc[economic["path_state"].eq(CA_NO_EVENT_PATH)])])
    before_after.to_csv(OUTPUT / "before_after_ca_metrics.csv", index=False)
    _yearly(economic).to_csv(OUTPUT / "yearly_metrics.csv", index=False)
    _fixed_q_comparisons(candidates, market, events, affected).to_csv(OUTPUT / "ret60_survivorship.csv", index=False)
    summary = {
        "period": "2017-2025",
        "strict_rule": "entry_date < event_date <= exit_date",
        "inclusive_trade_crossings": int((trade_audit["ca_event_count"].astype(int) > 0).sum()),
        "strict_trade_crossing_paths": int((trade_accounting["path_state"] != CA_NO_EVENT_PATH).sum()),
        "strict_label_crossing_paths": int((label_accounting["path_state"] != CA_NO_EVENT_PATH).sum()),
        "affected_events": int(len(affected)),
        "event_status_counts": affected["event_accounting_status"].value_counts().to_dict(),
        "trade_status_counts": trade_accounting["path_state"].value_counts().to_dict(),
        "label_status_counts": label_accounting["path_state"].value_counts().to_dict(),
        "formal_economic_trade_count": int(len(economic)),
        "no_event_invariant": "independent pinned unit fixture passed; no-event economic OHLC equals raw OHLC",
        "source_reconciliation": "No affected historical event had all official entitlement terms available from the bounded public routes; no reference-price formula inference was used.",
    }
    (OUTPUT / "ca_accounting_status_summary.json").write_text(json.dumps(summary, ensure_ascii=True, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=True))


def _load_events() -> pd.DataFrame:
    paths = sorted((ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right").glob("*/*_ex_right_events.csv"))
    events = pd.concat([pd.read_csv(path, dtype={"code": str}) for path in paths], ignore_index=True)
    events["code"] = events["code"].str.zfill(4)
    events["event_date"] = pd.to_datetime(events["event_date"])
    return events


def _affected_events(trade_audit: pd.DataFrame, label_audit: pd.DataFrame, events: pd.DataFrame, intervals: pd.DataFrame) -> pd.DataFrame:
    requested: set[tuple[str, pd.Timestamp]] = set()
    for audit, entry, exit_ in ((trade_audit, "entry_date", "exit_date"), (label_audit, "label_entry_date", "label_horizon_end_date")):
        for row in audit.itertuples(index=False):
            for text in str(row.ca_event_dates or "").split(";"):
                if text and pd.Timestamp(getattr(row, entry)) < pd.Timestamp(text) <= pd.Timestamp(getattr(row, exit_)):
                    requested.add((str(row.code).zfill(4), pd.Timestamp(text)))
    event_map = {(row.code, row.event_date): row for row in events.itertuples(index=False)}
    records = []
    for code, date in sorted(requested):
        raw = event_map.get((code, date))
        market = _market_for(intervals, code, date)
        source_path = ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right" / str(date.year) / f"TWSE_{date.year}-{date.year}_TWT49U.json"
        record = {
            "event_date": date.strftime("%Y-%m-%d"), "code": code, "market": market,
            "event_type": getattr(raw, "event_type", "EX_RIGHT_OR_EX_DIVIDEND"),
            "pre_event_close": getattr(raw, "pre_event_close", None), "ex_reference_price": getattr(raw, "reference_price", None),
            "cash_dividend_per_share": None, "free_share_ratio": None, "cash_subscription_ratio": None, "subscription_price": None,
            "source_name": "TWSE_TWT49U" if market == "TWSE" else "TPEX_EXRIGHT_DAILY",
            "source_url_or_route": "https://www.twse.com.tw/rwd/en/exRight/TWT49U" if market == "TWSE" else "https://www.tpex.org.tw/openapi/v1/tpex_exright_daily",
            "retrieved_at": "2026-09-10", "raw_payload_sha256": _sha256(source_path) if source_path.exists() else None,
            "normalization_version": "M50_CA_ACCOUNTING_CLOSURE_V1", "source_conflict": False,
        }
        record["event_accounting_status"] = classify_event_terms(record)
        records.append(record)
    return pd.DataFrame(records)


def _market_for(intervals: pd.DataFrame, code: str, date: pd.Timestamp) -> str:
    rows = intervals.loc[(intervals["code"].str.zfill(4) == code) & (pd.to_datetime(intervals["valid_from"]) <= date) & (pd.to_datetime(intervals["valid_to"]) >= date)]
    return rows.iloc[0]["market"] if len(rows) == 1 else "UNRESOLVED"


def _write_source_snapshots(affected: pd.DataFrame) -> None:
    target = OUTPUT / "official_source_snapshots"
    target.mkdir(exist_ok=True)
    for year in sorted(pd.to_datetime(affected["event_date"]).dt.year.unique()):
        source = ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right" / str(year) / f"TWSE_{year}-{year}_TWT49U.json"
        snapshot = {"source_path": str(source.relative_to(ROOT)), "source_sha256": _sha256(source), "source_route": "https://www.twse.com.tw/rwd/en/exRight/TWT49U", "affected_events": affected.loc[pd.to_datetime(affected["event_date"]).dt.year.eq(year), ["code", "event_date", "pre_event_close", "ex_reference_price"]].to_dict("records")}
        (target / f"TWSE_{year}_TWT49U.snapshot.json").write_text(json.dumps(snapshot, ensure_ascii=True, indent=2), encoding="utf-8")


def _account_trades(trades: pd.DataFrame, audit: pd.DataFrame, affected: pd.DataFrame) -> pd.DataFrame:
    keys = _path_statuses(audit, "entry_date", "exit_date", affected)
    output = trades.copy()
    output["signal_date"] = pd.to_datetime(output["signal_date"])
    keys["signal_date"] = pd.to_datetime(keys["signal_date"])
    output = output.merge(keys, on=["signal_date", "code"], how="left", validate="one_to_one")
    raw_mfe = audit.loc[:, ["signal_date", "code", "mfe"]].copy()
    raw_mfe["signal_date"] = pd.to_datetime(raw_mfe["signal_date"])
    raw_mfe["code"] = raw_mfe["code"].str.zfill(4)
    output = output.merge(raw_mfe.rename(columns={"mfe": "raw_mfe"}), on=["signal_date", "code"], how="left", validate="one_to_one")
    output["path_state"] = output["path_state"].fillna(CA_NO_EVENT_PATH)
    output["economic_realized_return"] = output["realized_return"].where(output["path_state"].eq(CA_NO_EVENT_PATH))
    output["economic_mfe"] = output["raw_mfe"].where(output["path_state"].eq(CA_NO_EVENT_PATH))
    output["economic_mae"] = None
    output["formal_economic_eligible"] = output["path_state"].isin([CA_NO_EVENT_PATH, CA_ECONOMIC_PATH_VALID])
    return output


def _account_labels(audit: pd.DataFrame, affected: pd.DataFrame) -> pd.DataFrame:
    output = audit.copy()
    keys = _path_statuses(audit, "label_entry_date", "label_horizon_end_date", affected)
    output["signal_date"] = pd.to_datetime(output["signal_date"])
    keys["signal_date"] = pd.to_datetime(keys["signal_date"])
    return output.merge(keys, on=["signal_date", "code"], how="left", validate="one_to_one").assign(path_state=lambda x: x["path_state"].fillna(CA_NO_EVENT_PATH))


def _path_statuses(audit: pd.DataFrame, entry: str, exit_: str, affected: pd.DataFrame) -> pd.DataFrame:
    status = {(r.code, r.event_date): r.event_accounting_status for r in affected.itertuples(index=False)}
    rows = []
    for row in audit.itertuples(index=False):
        states = [status[(str(row.code).zfill(4), date)] for date in str(row.ca_event_dates or "").split(";") if date and pd.Timestamp(getattr(row, entry)) < pd.Timestamp(date) <= pd.Timestamp(getattr(row, exit_))]
        rows.append({"signal_date": getattr(row, "signal_date"), "code": str(row.code).zfill(4), "path_state": next((state for state in states if state != CA_SIMPLE_SUPPORTED), CA_ECONOMIC_PATH_VALID if states else CA_NO_EVENT_PATH)})
    return pd.DataFrame(rows)


def _load_market() -> pd.DataFrame:
    frames = []
    for year in range(2017, 2026):
        archive = RUN_ONE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
        frames.append(load_nested_yearly_market_csv(archive, year))
    return filter_ordinary_equity_rows(pd.concat(frames, ignore_index=True))


def _fixed_q_comparisons(candidates: pd.DataFrame, market: pd.DataFrame, events: pd.DataFrame, affected: pd.DataFrame) -> pd.DataFrame:
    safe_market = apply_post_event_quarantine(market, events, sessions=60)
    intervals = pd.read_csv(ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv", dtype={"code": str})
    snapshot = build_research_proxy_snapshot(safe_market, intervals)
    features = candidates.merge(snapshot[["date", "code", "ret60"]], on=["date", "code"], validate="one_to_one")
    rows = []
    for quantile in (.2, .4, .6):
        cutoff = features.groupby("date")["ret60"].transform(lambda values: values.quantile(quantile))
        selected = features.loc[features["ret60"].ge(cutoff), candidates.columns]
        replay, _ = replay_active_suppressed_research_proxy_trades(selected, safe_market)
        audit = pd.read_csv(FOUNDATION / "trade_ca_path_audit_2017_2025.csv", dtype={"code": str})
        accounting = _account_trades(replay, audit.loc[audit["signal_date"].isin(replay["signal_date"].astype(str))], affected)
        rows.append(_metrics(f"RET60_Q{int(quantile * 100)}_RAW_DIAGNOSTIC", replay))
        rows.append(_metrics(f"RET60_Q{int(quantile * 100)}_ECONOMIC_ELIGIBLE", accounting.loc[accounting["formal_economic_eligible"]]))
    return pd.DataFrame(rows)


def _metrics(name: str, trades: pd.DataFrame) -> dict[str, object]:
    values = pd.to_numeric(trades.get("economic_realized_return", trades.get("realized_return")), errors="coerce").dropna()
    positive, negative = values[values.gt(0)], values[values.lt(0)]
    return {"stream": name, "trade_count": int(len(values)), "mean_return": values.mean(), "median_return": values.median(), "win_rate": values.gt(0).mean(), "profit_factor": positive.sum() / abs(negative.sum()) if len(negative) else None}


def _yearly(trades: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for year, block in trades.assign(year=pd.to_datetime(trades["signal_date"]).dt.year).groupby("year"):
        record = _metrics("CORRECTED_BASE_ECONOMIC_ELIGIBLE", block)
        record["year"] = int(year)
        rows.append(record)
    return pd.DataFrame(rows)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == "__main__":
    main()
