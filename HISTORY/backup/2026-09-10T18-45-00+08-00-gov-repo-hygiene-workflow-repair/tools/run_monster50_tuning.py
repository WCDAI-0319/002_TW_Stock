"""Run bounded, outcome-safe Job 1 Monster50 tuning diagnostics."""

from __future__ import annotations

import json
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.research_proxy_replay import build_research_proxy_snapshot, filter_ordinary_equity_rows, replay_active_suppressed_research_proxy_trades
from CODE.monster50.tuning_replay import apply_early_failure_exit, compute_path_diagnostics
from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


RUN_ONE_SOURCE = Path(r"C:\Users\User\Desktop\OPEN_AI\飆股\HISTORY\legacy_sources")
BASE_DIR = ROOT / "DATA" / "derived" / "monster50_job1" / "research_proxy_replay_20260910"
OUTPUT_DIR = ROOT / "DATA" / "derived" / "monster50_job1" / "tuning_20260910"
FEATURES = ("industry_rs20", "stock_vs_ind20", "vol20", "ret60", "vol5_20", "ret20")
EARLY_EXIT_PROTOCOLS = (
    ("EARLY_D3_MFE0_DD5", 3, 0.00, -0.05),
    ("EARLY_D5_MFE3_DD8", 5, 0.03, -0.08),
    ("EARLY_D5_MFE5_DD10", 5, 0.05, -0.10),
)


def main() -> None:
    market = _load_market()
    events = _load_events()
    market = apply_post_event_quarantine(market, events, sessions=60)
    candidates = pd.read_csv(BASE_DIR / "candidates_2017_2025.csv", parse_dates=["date"], dtype={"code": str})
    baseline = pd.read_csv(BASE_DIR / "active_suppressed_trade_ledger_2017_2025.csv", parse_dates=["signal_date", "entry_date", "exit_date"], dtype={"code": str})
    candidates["candidate_rank"] = candidates.groupby("date").cumcount() + 1
    diagnostics = compute_path_diagnostics(baseline, market)
    snapshot = _load_snapshot(market)
    enriched = _attach_decision_features(diagnostics, candidates, snapshot)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    enriched.to_csv(OUTPUT_DIR / "baseline_path_diagnostics_2018_2025.csv", index=False)

    ledgers = {"BASELINE": baseline}
    for cap in (1, 2, 3):
        filtered = candidates.loc[candidates["candidate_rank"].le(cap)].drop(columns=["candidate_rank"])
        trades, _ = replay_active_suppressed_research_proxy_trades(filtered, market)
        ledgers[f"TOP{cap}_RANK"] = trades
    candidate_features = candidates.merge(
        snapshot.rename(columns={"date": "signal_date"}).loc[:, ["signal_date", "code", "ret60"]],
        left_on=["date", "code"], right_on=["signal_date", "code"], how="left", validate="one_to_one",
    ).drop(columns=["signal_date"])
    for quantile in (0.20, 0.40, 0.60):
        cutoffs = candidate_features.groupby("date")["ret60"].transform(lambda values: values.quantile(quantile))
        filtered = candidate_features.loc[candidate_features["ret60"].ge(cutoffs), candidates.columns].drop(columns=["candidate_rank"])
        trades, _ = replay_active_suppressed_research_proxy_trades(filtered, market)
        ledgers[f"RET60_Q{int(quantile * 100)}"] = trades
    for name, check_bd, min_mfe, max_drawdown in EARLY_EXIT_PROTOCOLS:
        ledgers[name] = apply_early_failure_exit(
            baseline, market, check_bd=check_bd, min_mfe=min_mfe, max_drawdown=max_drawdown
        )

    rows = [_summary(name, ledger, baseline) for name, ledger in ledgers.items()]
    metrics = pd.DataFrame(rows)
    metrics.to_csv(OUTPUT_DIR / "candidate_pareto_metrics.csv", index=False)
    for name, ledger in ledgers.items():
        if name != "BASELINE":
            ledger.to_csv(OUTPUT_DIR / f"{name.lower()}_trade_ledger_2018_2025.csv", index=False)

    _tier_performance(enriched).to_csv(OUTPUT_DIR / "entry_tier_performance.csv", index=False)
    _rank_quality(enriched).to_csv(OUTPUT_DIR / "rank_quality.csv", index=False)
    _feature_interactions(enriched).to_csv(OUTPUT_DIR / "feature_outcome_interactions.csv", index=False)
    _exit_matrix(enriched).to_csv(OUTPUT_DIR / "exit_mfe_outcome_matrix.csv", index=False)
    _weak_year_decomposition(enriched).to_csv(OUTPUT_DIR / "weak_year_decomposition.csv", index=False)
    _early_exit_impact(baseline, ledgers).to_csv(OUTPUT_DIR / "early_exit_impact.csv", index=False)
    (OUTPUT_DIR / "run_summary.json").write_text(
        json.dumps({"baseline_trades": len(baseline), "candidates": rows}, ensure_ascii=True, indent=2), encoding="utf-8"
    )
    print(json.dumps({"baseline_trades": len(baseline), "candidate_count": len(rows)}, ensure_ascii=True))


def _load_market() -> pd.DataFrame:
    frames = []
    for year in range(2017, 2026):
        archive = RUN_ONE_SOURCE / ("01_Raw_Market_2017_2021.zip" if year <= 2021 else "02_Raw_Market_2022_2025.zip")
        frames.append(load_nested_yearly_market_csv(archive, year))
    return filter_ordinary_equity_rows(pd.concat(frames, ignore_index=True))


def _load_events() -> pd.DataFrame:
    paths = sorted((ROOT / "DATA" / "raw" / "monster50_pit" / "TWSE" / "ex_right").glob("*/*_ex_right_events.csv"))
    return pd.concat([pd.read_csv(path, dtype={"code": str}) for path in paths], ignore_index=True)


def _load_snapshot(market: pd.DataFrame) -> pd.DataFrame:
    intervals = pd.read_csv(ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv", dtype={"code": str})
    return build_research_proxy_snapshot(market, intervals)


def _attach_decision_features(diagnostics: pd.DataFrame, candidates: pd.DataFrame, snapshot: pd.DataFrame) -> pd.DataFrame:
    keys = candidates.loc[:, ["date", "code", "candidate_rank"]].rename(columns={"date": "signal_date"})
    enriched = diagnostics.merge(keys, on=["signal_date", "code"], how="left", validate="one_to_one")
    features = snapshot.rename(columns={"date": "signal_date"})
    enriched = enriched.merge(features.loc[:, ["signal_date", "code", *FEATURES]], on=["signal_date", "code"], how="left", validate="one_to_one")
    if enriched[list(FEATURES)].isna().any().any() or enriched["candidate_rank"].isna().any():
        raise ValueError("executable trade lacks a decision-time feature or candidate rank")
    enriched["year"] = pd.to_datetime(enriched["signal_date"]).dt.year
    enriched["outcome_bucket"] = pd.cut(
        enriched["realized_return"],
        bins=[float("-inf"), 0.0, 0.10, 0.20, 0.30, 0.50, float("inf")],
        labels=["LOSER", "WIN_0_10", "WIN_10_20", "WIN_20_30", "WIN_30_50", "WIN_50_PLUS"],
        right=False,
    )
    return enriched


def _summary(name: str, trades: pd.DataFrame, baseline: pd.DataFrame) -> dict[str, object]:
    returns = trades["realized_return"].astype(float)
    positive = returns.loc[returns.gt(0)]
    negative = returns.loc[returns.lt(0)]
    years = pd.to_datetime(trades["signal_date"]).dt.year
    keys = set(zip(pd.to_datetime(trades["signal_date"]), trades["code"].astype(str)))
    baseline_keys = baseline.assign(signal_date=pd.to_datetime(baseline["signal_date"]), code=baseline["code"].astype(str))
    result = {
        "candidate": name,
        "trades": int(len(trades)),
        "avg_return": float(returns.mean()),
        "median_return": float(returns.median()),
        "win_rate": float(returns.gt(0).mean()),
        "profit_factor": float(positive.sum() / abs(negative.sum())) if len(negative) else None,
        "avg_winner": float(positive.mean()) if len(positive) else None,
        "avg_loser": float(negative.mean()) if len(negative) else None,
        "payoff_ratio": float(positive.mean() / abs(negative.mean())) if len(positive) and len(negative) else None,
        "positive_years": int((returns.groupby(years).mean() > 0).sum()),
        "worst_year_avg_return": float(returns.groupby(years).mean().min()),
        "leave_one_year_out_min_avg": float(_leave_one_year_out_min(returns, years)),
        "yearly_avg": json.dumps({str(year): round(float(value), 6) for year, value in returns.groupby(years).mean().items()}, sort_keys=True),
    }
    for threshold in (0.10, 0.20, 0.30, 0.50):
        label = f"share_ge_{int(threshold * 100)}"
        retained = baseline_keys.loc[baseline_keys["realized_return"].ge(threshold)]
        result[label] = float(returns.ge(threshold).mean())
        result[f"baseline_opportunity_retention_ge_{int(threshold * 100)}"] = (
            float(sum((date, code) in keys for date, code in zip(retained.signal_date, retained.code)) / len(retained))
            if len(retained) else None
        )
    return result


def _leave_one_year_out_min(returns: pd.Series, years: pd.Series) -> float:
    values = []
    for year in sorted(years.unique()):
        values.append(float(returns.loc[years.ne(year)].mean()))
    return min(values)


def _tier_performance(rows: pd.DataFrame) -> pd.DataFrame:
    return _group_metrics(rows, ["entry_tier", "year"])


def _rank_quality(rows: pd.DataFrame) -> pd.DataFrame:
    return _group_metrics(rows, ["candidate_rank", "year"])


def _group_metrics(rows: pd.DataFrame, groups: list[str]) -> pd.DataFrame:
    return rows.groupby(groups, observed=True).agg(
        trades=("code", "size"), avg_return=("realized_return", "mean"), median_return=("realized_return", "median"),
        win_rate=("realized_return", lambda values: (values > 0).mean()), mfe=("mfe", "mean"), mae=("mae", "mean"),
        giveback=("peak_to_exit_giveback", "mean"), share_ge_20=("realized_return", lambda values: (values >= 0.2).mean()),
        share_ge_50=("realized_return", lambda values: (values >= 0.5).mean()),
    ).reset_index()


def _feature_interactions(rows: pd.DataFrame) -> pd.DataFrame:
    outputs = []
    for feature in FEATURES:
        bucket = pd.qcut(rows[feature], q=3, labels=["LOW", "MID", "HIGH"], duplicates="drop")
        block = rows.assign(feature=feature, feature_bucket=bucket.astype(str)).groupby(
            ["feature", "outcome_bucket", "entry_tier", "candidate_rank", "feature_bucket", "year"], observed=True
        ).agg(trades=("code", "size"), avg_return=("realized_return", "mean"), avg_feature=(feature, "mean")).reset_index()
        outputs.append(block)
    return pd.concat(outputs, ignore_index=True)


def _exit_matrix(rows: pd.DataFrame) -> pd.DataFrame:
    mfe_bucket = pd.cut(rows["mfe"], [-float("inf"), 0.0, 0.1, 0.2, 0.3, 0.5, float("inf")], labels=["LE0", "0_10", "10_20", "20_30", "30_50", "50_PLUS"], right=False)
    return rows.assign(mfe_bucket=mfe_bucket).groupby(["exit_reason", "mfe_bucket", "outcome_bucket"], observed=True).agg(
        trades=("code", "size"), avg_return=("realized_return", "mean"), avg_giveback=("peak_to_exit_giveback", "mean"),
        capture_efficiency=("upside_capture_efficiency", "mean"),
    ).reset_index()


def _weak_year_decomposition(rows: pd.DataFrame) -> pd.DataFrame:
    return rows.groupby("year", observed=True).agg(
        trades=("code", "size"), avg_return=("realized_return", "mean"), win_rate=("realized_return", lambda values: (values > 0).mean()),
        mfe=("mfe", "mean"), mae=("mae", "mean"), mfe_d5=("mfe_d5", "mean"), mfe_d10=("mfe_d10", "mean"),
        giveback=("peak_to_exit_giveback", "mean"), proof_failure_rate=("exit_reason", lambda values: (values == "D44_PROOF_FAILURE").mean()),
        share_ge_20=("realized_return", lambda values: (values >= 0.2).mean()), share_ge_50=("realized_return", lambda values: (values >= 0.5).mean()),
    ).reset_index()


def _early_exit_impact(baseline: pd.DataFrame, ledgers: dict[str, pd.DataFrame]) -> pd.DataFrame:
    keys = ["signal_date", "code"]
    base = baseline.loc[:, [*keys, "realized_return", "exit_reason"]].rename(
        columns={"realized_return": "baseline_return", "exit_reason": "baseline_exit_reason"}
    )
    rows = []
    for name, trades in ledgers.items():
        if not name.startswith("EARLY_"):
            continue
        merged = base.merge(
            trades.loc[:, [*keys, "realized_return", "exit_reason"]].rename(
                columns={"realized_return": "tuned_return", "exit_reason": "tuned_exit_reason"}
            ),
            on=keys,
            validate="one_to_one",
        )
        changed = merged["tuned_exit_reason"].str.startswith("TUNE_EARLY_FAILURE")
        baseline_losers = merged["baseline_return"].lt(0)
        row = {
            "candidate": name,
            "early_exits": int(changed.sum()),
            "losers_exited_early": int((changed & baseline_losers).sum()),
            "avg_loser_return_improvement": float(
                (merged.loc[changed & baseline_losers, "tuned_return"] - merged.loc[changed & baseline_losers, "baseline_return"]).mean()
            ) if (changed & baseline_losers).any() else None,
        }
        for threshold in (0.20, 0.50):
            baseline_winners = merged["baseline_return"].ge(threshold)
            row[f"baseline_ge_{int(threshold * 100)}_prematurely_cut"] = int(
                (changed & baseline_winners & merged["tuned_return"].lt(threshold)).sum()
            )
            row[f"baseline_ge_{int(threshold * 100)}_realized_retention"] = float(
                (merged.loc[baseline_winners, "tuned_return"] >= threshold).mean()
            ) if baseline_winners.any() else None
        rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main()
