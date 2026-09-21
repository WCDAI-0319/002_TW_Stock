"""Public-seam tests for the Job3 formal 0050 total-return reconstruction."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pandas as pd
import pytest


MODULE = Path(__file__).parents[1] / "CODE" / "research" / "build_job3_revision_0050_total_return.py"


def load_module():
    spec = importlib.util.spec_from_file_location("job3_revision_0050_total_return", MODULE)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_daily_total_return_reinvests_official_cash_distribution_on_ex_date():
    module = load_module()
    prices = pd.DataFrame(
        {
            "date": pd.to_datetime(["2024-01-16", "2024-01-17"]),
            "close": [100.0, 97.0],
        }
    )
    distributions = pd.DataFrame({"ex_date": pd.to_datetime(["2024-01-17"]), "cash_dividend": [3.0]})

    result = module.build_total_return_series(prices, distributions, pd.DataFrame(columns=["effective_date", "split_ratio"]))

    assert result.loc[1, "daily_total_return_factor"] == pytest.approx(1.0)
    assert result.loc[1, "total_return_index"] == pytest.approx(1.0)


def test_daily_total_return_preserves_value_across_official_four_for_one_split():
    module = load_module()
    prices = pd.DataFrame(
        {
            "date": pd.to_datetime(["2025-06-10", "2025-06-18"]),
            "close": [188.65, 47.1625],
        }
    )
    splits = pd.DataFrame({"effective_date": pd.to_datetime(["2025-06-18"]), "split_ratio": [4.0]})

    result = module.build_total_return_series(prices, pd.DataFrame(columns=["ex_date", "cash_dividend"]), splits)

    assert result.loc[1, "daily_total_return_factor"] == pytest.approx(1.0)
    assert result.loc[1, "total_return_index"] == pytest.approx(1.0)
