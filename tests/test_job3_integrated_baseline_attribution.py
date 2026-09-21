import importlib.util
from pathlib import Path

import pandas as pd
import pytest


MODULE = Path(__file__).parents[1] / "CODE" / "research" / "build_job3_integrated_baseline_attribution.py"
REENTRY_MODULE = Path(__file__).parents[1] / "CODE" / "research" / "run_job3_reentry_confirmation.py"
COMPARISON_MODULE = Path(__file__).parents[1] / "CODE" / "research" / "build_job3_reentry_comparison.py"


def load_module():
    spec = importlib.util.spec_from_file_location("job3_attribution", MODULE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_reentry_module():
    spec = importlib.util.spec_from_file_location("job3_reentry", REENTRY_MODULE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_comparison_module():
    spec = importlib.util.spec_from_file_location("job3_reentry_comparison", COMPARISON_MODULE)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_price_return_proxy_is_explicitly_diagnostic_when_total_return_components_are_absent():
    module = load_module()
    benchmark = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-02", "2024-12-31"]),
            "close": [100.0, 110.0],
        }
    )

    result = module.yearly_benchmark_proxy(benchmark, years=[2024])

    assert result.loc[0, "price_return"] == pytest.approx(0.1)
    assert result.loc[0, "benchmark_status"] == "DIAGNOSTIC_PRICE_RETURN_PROXY"
    assert bool(result.loc[0, "formal_total_return_parity_available"]) is False


def test_module_contribution_uses_only_observed_frozen_ledger_columns():
    module = load_module()
    trades = pd.DataFrame(
        {
            "signal_date": pd.to_datetime(["2024-01-02", "2024-01-03"]),
            "lane": ["MONSTER50", "RAPID20"],
            "tier": ["CORE", "RADAR"],
            "realized_return": [0.1, -0.02],
        }
    )

    result = module.run_one_contribution(trades)

    assert result.set_index("lane").loc["MONSTER50", "trade_count"] == 1
    assert result.set_index("lane").loc["RAPID20", "profit_sum"] == -0.02


def test_build_reads_tw50_close_and_blocks_formal_total_return_parity(tmp_path):
    module = load_module()
    trades = tmp_path / "trades.csv.gz"
    pd.DataFrame({"signal_date": ["2024-01-02"], "lane": ["MONSTER50"], "tier": ["CORE"], "realized_return": [0.1]}).to_csv(trades, index=False, compression="gzip")
    yearly = tmp_path / "yearly.csv"
    pd.DataFrame({"year": [2024], "yearly_return": [0.1], "frozen_trade_identities_in_year": [1]}).to_csv(yearly, index=False)
    daily = tmp_path / "daily.csv.gz"
    pd.DataFrame({"date": ["2024-01-02"], "gross_open": [500_000.0], "opening_nav": [1_000_000.0]}).to_csv(daily, index=False, compression="gzip")
    d5 = tmp_path / "d5.csv"
    pd.DataFrame({"date": ["2024-01-02", "2024-12-31"], "tw50_close": [100.0, 110.0]}).to_csv(d5, index=False)
    g = tmp_path / "g.csv"
    pd.DataFrame({"decision_date": ["2024-01-02"], "state": ["GREEN"], "current_cap": [1.0]}).to_csv(g, index=False)

    manifest = module.build(frozen_trade_ledger=trades, yearly_nav=yearly, daily_nav=daily, d5_features=d5, daily_g=g, output_dir=tmp_path / "out")

    assert manifest["formal_0050_total_return_parity"].startswith("BLOCKED")
    annual = pd.read_csv(tmp_path / "out" / "job3_annual_strategy_vs_0050_price_proxy.csv")
    assert annual.loc[0, "benchmark_status"] == "DIAGNOSTIC_PRICE_RETURN_PROXY"
    assert annual.loc[0, "relative_comparison_status"] == "NOT_COMPARABLE_TO_0050_TOTAL_RETURN"
    assert pd.isna(annual.loc[0, "strategy_minus_price_return_proxy"])


def test_reentry_confirmation_delays_only_cap_raises_and_never_delays_a_cut():
    module = load_reentry_module()
    sessions = pd.to_datetime(["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"])
    desired = dict(zip(sessions, [0.5, 1.0, 1.0, 0.5], strict=True))

    applied = module.confirmed_reentry_caps(desired, sessions, confirmation_sessions=1)

    assert [applied[date] for date in sessions] == [0.5, 0.5, 1.0, 0.5]
    assert all(applied[date] <= desired[date] for date in sessions)


def test_reentry_comparison_retains_baseline_when_every_confirmation_loses_primary_wealth():
    module = load_comparison_module()
    candidates = pd.DataFrame(
        {
            "candidate_id": ["REENTRY_CONFIRM_0D", "REENTRY_CONFIRM_1D", "REENTRY_CONFIRM_2D"],
            "mean_year_end_value": [1_173_716.92, 1_148_846.04, 1_136_167.68],
            "profit_sum_ntd": [1_563_452.29, 1_339_614.40, 1_225_509.13],
            "worst_mdd": [-0.2638, -0.265, -0.27],
        }
    )

    assert module.select_reentry_winner(candidates) == "REENTRY_CONFIRM_0D"
