from __future__ import annotations

import pandas as pd
import pytest

from CODE.research.build_job3_second_revision_root_cause import (
    _daily_g_execution,
    assert_sealed_2026,
    join_frozen_to_obs10,
)


def test_join_frozen_to_obs10_preserves_all_frozen_identities() -> None:
    frozen = pd.DataFrame({
        "lane": ["M", "M"], "tier": ["C", "C"], "selector_id": ["S", "S"],
        "signal_date": pd.to_datetime(["2025-01-02", "2025-01-03"]),
        "code": ["1", "2"], "entry_date": pd.to_datetime(["2025-01-03", "2025-01-06"]),
        "exit_date": pd.to_datetime(["2025-01-10", "2025-01-13"]),
    })
    obs10 = frozen.iloc[[0]].copy()

    actual = join_frozen_to_obs10(frozen, obs10)

    assert len(actual) == 2
    assert actual["eligible_obs10"].tolist() == [True, False]


def test_assert_sealed_2026_rejects_future_observation() -> None:
    with pytest.raises(ValueError, match="2026"):
        assert_sealed_2026(pd.DataFrame({"signal_date": pd.to_datetime(["2026-01-02"])}), "signal_date")


def test_g_execution_uses_prior_decision_state_for_open_cap() -> None:
    nav = pd.DataFrame({
        "date": pd.to_datetime(["2025-01-02", "2025-01-03"]), "year": [2025, 2025],
        "g_cap_for_open": [0.0, 0.5], "gross_open": [0.0, 50.0], "opening_nav": [100.0, 100.0], "gross_close": [0.0, 50.0], "nav_close": [100.0, 100.0],
        "cash_close": [100.0, 50.0], "entry_notional": [0.0, 50.0], "cap_reduction_notional": [0.0, 0.0],
        "locked_exposure_open": [0.0, 0.0],
    })
    g = pd.DataFrame({"decision_date": pd.to_datetime(["2025-01-02", "2025-01-03"]), "g_state": ["ORANGE", "GREEN"], "current_cap": [0.5, 1.0]})

    actual = _daily_g_execution(nav, g)

    row = actual.loc[actual.g_cap_for_open.eq(0.5)].iloc[0]
    assert row.g_state == "ORANGE"
