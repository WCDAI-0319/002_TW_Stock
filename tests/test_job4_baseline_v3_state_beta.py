"""Regression guards for the bounded Job4 V3 research package."""
from __future__ import annotations

import json
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.run_job4_baseline_v3_state_beta import BENCH, PRIOR, ROOT, V3


class BaselineV3StateBetaTests(unittest.TestCase):
 def test_v3_adoption_reconciles_inherited_exact_replay(self):
    annual = pd.read_csv(PRIOR / "replays" / V3 / "yearly_metrics.csv")
    selected = annual.loc[annual.year.between(2018, 2025), "yearly_return"].to_numpy()
    geo = float(np.expm1(np.log1p(selected).mean()))
    candidates = pd.read_csv(ROOT / "alpha_beta_resolver_candidates.csv").set_index("candidate_id")
    assert np.isclose(geo, candidates.loc["V3_GLOBAL", "geometric_2018_2025"], atol=1e-12)
    assert np.isclose(geo, .278795, atol=1e-6)
    assert annual.all_open_cap_invariants_pass.astype(str).eq("True").all()


 def test_resolver_uses_signal_time_fields_and_same_wallet_engine(self):
    policy = json.loads((ROOT / "resolver_policy.json").read_text())
    assert policy["signal_rows_total"] == 150041
    assert 0 < policy["fallback_rows"] < policy["signal_rows_total"]
    assert "year" not in policy["decision_time_fields"]
    assert "future_pnl" not in policy["decision_time_fields"]
    assert policy["source_v3_scored_frame_sha256"] == "6bf3caa22ae225bc76bf31be71b33be87caa7ea050698351d9094eb5cdb75acc"
    annual = pd.read_csv(ROOT / "replays/V3_STATE_RESOLVER/yearly_metrics.csv")
    assert annual.year.tolist() == list(range(2017, 2026))
    assert annual.all_open_cap_invariants_pass.astype(str).eq("True").all()
    assert annual.cap_shortfall_sessions.sum() == 0


 def test_beta_cannot_be_promoted_from_evaluation_only_source(self):
    gate = json.loads((ROOT / "0050_execution_compatibility.json").read_text())
    assert gate["same_wallet_executable_status"] == "NOT_CERTIFIED"
    assert gate["daily_close_match"] is True
    assert gate["cash_dividend_events"] > 0
    assert gate["split_events"] == 1
    beta = pd.read_csv(ROOT / "beta_sleeve_annual.csv")
    assert set(beta.candidate_id) == {"V3_PLUS_BETA_GREEN", "V3_PLUS_BETA_GREEN_YELLOW", "V3_PLUS_BETA_NON_RED"}
    assert beta.status.eq("DIAGNOSTIC_UPPER_BOUND_ONLY").all()
    assert beta.g_cap_budget_breach_sessions.sum() == 0
    assert beta.year.max() == 2025
    registry = json.loads(Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json").read_text(encoding="utf-8"))
    question = next(q for q in registry["questions"] if q["question_id"] == "JOB4_BASELINE_V3_STATE_BETA_RESOLVER")
    assert question["rejection_taxonomy"] == {"RESIDUAL_0050_BETA_EXECUTABLE_CERTIFICATION": "REJECTED_INVALID"}


 def test_state_chronology_and_live_jev_two_stages(self):
    state = pd.read_csv(ROOT / "state_signature_matrix.csv")
    assert state.year.min() == 2017 and state.year.max() == 2025
    assert state.open_cap_invariant.astype(str).eq("True").all()
    assert state.loc[state.g_state_for_open.eq("RED"), "post_alpha_idle_inside_g_fraction"].eq(0).all()
    assert int(state["0050_halted"].astype(str).eq("True").sum()) == 5
    split_reopen = state.loc[state.date.eq("2025-06-19")].iloc[0]
    assert split_reopen.lag_0050_ret20 > 0
    contributions = pd.read_csv(ROOT / "state_contribution_attribution.csv")
    by_year = contributions.groupby(["candidate_id", "year"])[["sum_daily_log_return", "beta_proxy_log_component"]].sum()
    for year in range(2017, 2026):
        for scope in ("GREEN", "GREEN_YELLOW", "NON_RED"):
            proxy = by_year.loc[("V3_PLUS_BETA_" + scope, year)]
            alpha = by_year.loc[("V3_GLOBAL", year)]
            assert np.isclose(proxy.sum_daily_log_return-alpha.sum_daily_log_return,
                              proxy.beta_proxy_log_component, atol=1e-10)
    for file in ("jev_state_hypothesis_ranking.json", "jev_resolver_ranking.json"):
        response = json.loads((ROOT / file).read_text())
        assert response["status"] == "LIVE_TYPED_RESPONSE"
        assert response["advisory_only"] is True
    assert (BENCH / "0050_total_return_manifest.json").exists()


if __name__ == "__main__":
    unittest.main()
