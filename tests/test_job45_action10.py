import hashlib
import tempfile
import unittest
from pathlib import Path

import pandas as pd
from CODE.research import run_job4_target_weight_portfolio as portfolio
from CODE.research import run_job45_dynamic_state_machine as state_machine
from CODE.research import build_job45_dynamic_state_machine_package as terminal_package

from CODE.research.run_job4_target_weight_portfolio import (
    apply_residual_deterioration_exit,
    compress_daily_admissions,
    compute_code_targets,
    replay_year_target_weight,
    select_target_orders,
    suppress_weak_replacement_candidates,
)


class Job45Action10Tests(unittest.TestCase):
    def test_terminal_evidence_hash_normalizes_windows_newlines(self):
        normalized_hash = getattr(terminal_package, "sha_lf", None)
        self.assertTrue(callable(normalized_hash), "terminal normalized evidence hash is missing")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "evidence.csv"
            path.write_bytes(b"a\r\nb\r\n")
            expected = hashlib.sha256(b"a\nb\n").hexdigest()
            self.assertEqual(expected, normalized_hash(path))
            path.write_bytes(b"a\nb\n")
            self.assertEqual(expected, normalized_hash(path))

    def test_only_explicit_total_action_infeasibility_is_candidate_rejection(self):
        classify = getattr(state_machine, "classify_candidate_failure", None)
        self.assertTrue(callable(classify), "candidate rejection classifier is missing")
        self.assertEqual(
            "REJECTED_ACTION10_G_CONTRACTION",
            classify(ValueError("STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE: 12 for 10")),
        )
        self.assertIsNone(classify(ValueError("unrelated engine failure")))

    def test_partial_resume_allows_only_error_handling_wrapper_hash_change(self):
        compatible = getattr(state_machine, "resume_identity_compatible", None)
        self.assertTrue(callable(compatible), "partial resume identity check is missing")
        previous = {"candidate_id": "X", "engine_sha256": "same", "runner_replay_semantics_sha256": "old"}
        current = previous | {"runner_replay_semantics_sha256": "new"}
        self.assertTrue(compatible(previous, current))
        self.assertTrue(compatible(previous, current | {"candidate_family": "X"}))
        self.assertFalse(compatible(previous, current | {"candidate_family": "Y"}))
        self.assertTrue(compatible(previous, current | {"dynamic_risk_scale_slots": False}))
        self.assertFalse(compatible(previous, current | {"dynamic_risk_scale_slots": True}))
        self.assertFalse(compatible(previous, current | {"engine_sha256": "changed"}))

    def test_replay_costs_get_distinct_candidate_output_ids(self):
        output_id = getattr(state_machine, "replay_candidate_id", None)
        self.assertTrue(callable(output_id), "cost-separated replay identity is missing")
        self.assertEqual("DSM_K1", output_id("DSM_K1", 10.0))
        self.assertEqual("DSM_K1_COST05", output_id("DSM_K1", 5.0))
        self.assertEqual("DSM_K1_COST25", output_id("DSM_K1", 25.0))

    def test_declared_matched_causal_matrix_has_control_plus_six_interaction_families(self):
        matrix_fn = getattr(state_machine, "interaction_matrix", None)
        self.assertTrue(callable(matrix_fn), "matched seven-cell matrix is missing")
        matrix = matrix_fn()
        self.assertEqual(7, len(matrix))
        self.assertEqual(1, int(matrix.cell_id.eq("CONTROL").sum()))
        self.assertEqual(6, int(matrix.cell_id.ne("CONTROL").sum()))

    def test_integrated_replay_v2_preserves_the_same_candidate_architecture(self):
        catalog = state_machine.candidate_catalog().set_index("candidate_id")
        self.assertIn("DSM_K5_EXP12_INTEGRATED_R2", catalog.index)
        left = catalog.loc["DSM_K5_EXP12_INTEGRATED"]
        right = catalog.loc["DSM_K5_EXP12_INTEGRATED_R2"]
        fields = ["dynamic_base_slots", "dynamic_expansion_slots", "dynamic_allocation_power",
                  "weak_single_proof_sessions", "weak_repeat_proof_sessions",
                  "dynamic_replacement_margin", "dynamic_expansion_breadth"]
        self.assertEqual(left[fields].to_dict(), right[fields].to_dict())

    def test_optional_family_alias_falls_back_to_candidate_id_when_null(self):
        resolve = getattr(state_machine, "resolve_candidate_family", None)
        self.assertTrue(callable(resolve), "candidate family resolver is missing")
        self.assertEqual("DSM_K1", resolve({"candidate_id": "DSM_K1", "candidate_family_id": None}))
        self.assertEqual(
            "DSM_K5_EXP12_INTEGRATED",
            resolve({"candidate_id": "DSM_K5_EXP12_INTEGRATED_R2", "candidate_family_id": "DSM_K5_EXP12_INTEGRATED"}),
        )

    def test_output_identity_uses_unique_candidate_id_not_family_alias(self):
        output_id = getattr(state_machine, "replay_output_id", None)
        self.assertTrue(callable(output_id), "unique replay output identity resolver is missing")
        self.assertEqual(
            "DSM_K5_EXP12_INTEGRATED_R2",
            output_id({"candidate_id": "DSM_K5_EXP12_INTEGRATED_R2", "candidate_family_id": "DSM_K5_EXP12_INTEGRATED"}, 10.0),
        )

    def test_bounded_dynamic_strength_weighting_preserves_shared_g_cap(self):
        current = pd.DataFrame({"code": ["A", "B"], "current_notional": [0.0, 0.0], "tradable": [True, True]})
        scores = pd.DataFrame({"code": ["A", "B"], "score": [2.0, 1.0]})
        try:
            targets = compute_code_targets(current, scores, nav=1000.0, g_cap=0.6, allocation_power=1.25)
        except TypeError as exc:
            self.fail(f"bounded strength allocation is missing: {exc}")
        weights = targets.set_index("code").target_notional
        self.assertAlmostEqual(600.0, float(weights.sum()))
        self.assertGreater(float(weights["A"] / weights["B"]), 2.0)
        self.assertLess(float(weights["A"] / weights["B"]), 3.0)

    def transition_slots(self, *args, **kwargs):
        transition = getattr(portfolio, "dynamic_slot_transition", None)
        self.assertTrue(callable(transition), "dynamic slot state transition is missing")
        return transition(*args, **kwargs)

    def test_dynamic_slots_hold_rank_dropped_normal_names_and_admit_into_vacancy(self):
        valid = pd.DataFrame({"code": ["A", "B", "C"], "score": [1.0, 0.9, 0.8]})
        selected, transitions = self.transition_slots(
            valid,
            current_codes={"C"},
            holding_states={"C": "NORMAL"},
            desired_slots=2,
            replacement_margin=0.25,
        )
        self.assertEqual({"A", "C"}, set(selected.code))
        self.assertEqual("HOLD_RANK_HYSTERESIS", transitions["C"])

    def test_dynamic_slot_replacement_requires_margin_and_never_evicts_strong_hold(self):
        valid = pd.DataFrame({"code": ["HELD", "CHALLENGER", "STRONG"], "score": [1.0, 1.2, 0.8]})
        selected, _ = self.transition_slots(
            valid,
            current_codes={"HELD"},
            holding_states={"HELD": "NORMAL"},
            desired_slots=1,
            replacement_margin=0.25,
        )
        self.assertEqual({"HELD"}, set(selected.code))
        valid.loc[valid.code.eq("CHALLENGER"), "score"] = 1.3
        selected, transitions = self.transition_slots(
            valid,
            current_codes={"HELD", "STRONG"},
            holding_states={"HELD": "NORMAL", "STRONG": "STRONG"},
            desired_slots=1,
            replacement_margin=0.25,
        )
        self.assertEqual({"CHALLENGER", "STRONG"}, set(selected.code))
        self.assertEqual("HOLD_STRONG_PERSISTENCE", transitions["STRONG"])

    def test_dynamic_slots_release_weak_only_after_proof_window_fails(self):
        valid = pd.DataFrame({"code": ["WEAK", "NEW"], "score": [0.4, 0.3]})
        selected, transitions = self.transition_slots(
            valid,
            current_codes={"WEAK"},
            holding_states={"WEAK": "WEAK"},
            desired_slots=1,
            replacement_margin=0.25,
            weak_proof_passed_codes=set(),
        )
        self.assertEqual({"NEW"}, set(selected.code))
        self.assertEqual("EXIT_WEAK_PROOF_FAILED", transitions["WEAK"])

    def test_dynamic_replay_expands_only_from_confirmed_opportunity_breadth_and_splits_cash(self):
        sessions = pd.DatetimeIndex(pd.to_datetime(["2025-01-02", "2025-01-03"]))
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2, 3],
                "code": ["0001", "0002", "0003"],
                "signal_date": pd.to_datetime(["2025-01-01"] * 3),
                "entry_date": pd.to_datetime(["2025-01-02"] * 3),
                "exit_date": pd.to_datetime(["2025-01-10"] * 3),
                "exit_reason": ["TERMINAL_40BD"] * 3,
                "m_score": [1.0, 1.0, 1.0],
                "i_revenue_confirmed": [True, True, False],
                "tier_identity": ["RAPID20_CORE", "RAPID20_CORE", "RAPID20_RADAR"],
                "run_one_state": ["STRONG_IGNITION", "STRONG_IGNITION", "OTHER_UNMAPPED"],
                "ignition_type": ["NEW", "NEW", "NEW"],
                "prior_same_code_state_10_sessions": [0, 0, 0],
                "d72_weak_repeat_pressure": [False, False, False],
            }
        )
        market = pd.DataFrame(
            [
                {"date": date, "code": code, "open": 10.0, "close": 10.0, "volume": 1_000_000.0}
                for date in sessions
                for code in trades.code
            ]
        )
        nav, _events, _exposure, stats = replay_year_target_weight(
            trades,
            market,
            {date: 0.5 for date in sessions},
            sessions,
            strict_total_action_budget=10,
            dynamic_base_slots=1,
            dynamic_expansion_slots=2,
            dynamic_expansion_breadth=2,
        )

        self.assertEqual([2.0, 2.0], nav.desired_slot_count.tolist())
        self.assertEqual([2, 2], nav.strong_opportunity_breadth.tolist())
        self.assertAlmostEqual(0.5, stats["mean_g_required_cash"])
        self.assertAlmostEqual(0.0, stats["mean_opportunity_required_cash"])
        self.assertGreaterEqual(stats["mean_avoidable_idle_cash"], 0.0)
        self.assertEqual(2, stats["maximum_desired_slots"])

        risk_scaled, _events, _exposure, _risk_stats = replay_year_target_weight(
            trades,
            market,
            {date: 0.5 for date in sessions},
            sessions,
            strict_total_action_budget=10,
            dynamic_base_slots=4,
            dynamic_risk_scale_slots=True,
        )
        self.assertEqual([2.0, 2.0], risk_scaled.desired_slot_count.tolist())

    def test_run1_d69_weak_block_applies_to_new_entry_only(self):
        sessions = pd.DatetimeIndex(pd.to_datetime(["2025-01-02"]))
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2],
                "code": ["0001", "0002"],
                "signal_date": pd.to_datetime(["2025-01-01"] * 2),
                "entry_date": pd.to_datetime(["2025-01-02"] * 2),
                "exit_date": pd.to_datetime(["2025-01-10"] * 2),
                "exit_reason": ["TERMINAL_40BD"] * 2,
                "m_score": [1.0, 1.0],
                "run_one_state": ["WEAK_IGNITION", "OTHER_UNMAPPED"],
                "d69_block": [True, False],
                "i_revenue_confirmed": [False, False],
                "tier_identity": ["MONSTER50_CORE", "MONSTER50_CORE"],
                "ignition_type": ["NEW", "NEW"],
                "prior_same_code_state_10_sessions": [3, 0],
                "d72_weak_repeat_pressure": [True, False],
            }
        )
        market = pd.DataFrame(
            [{"date": date, "code": code, "open": 10.0, "close": 10.0, "volume": 1000.0}
             for date in sessions for code in trades.code]
        )
        _nav, events, _exposure, stats = replay_year_target_weight(
            trades, market, {sessions[0]: 0.5}, sessions,
            dynamic_base_slots=1, strict_total_action_budget=10,
        )
        self.assertEqual({"0002"}, set(events.loc[events.event_type.eq("TARGET_INCREASE"), "code"]))
        self.assertGreaterEqual(int(stats["admissions_suppressed"]), 1)

    def test_d69_never_blocks_strong_ignition_even_if_flagged_in_input(self):
        sessions = pd.DatetimeIndex(pd.to_datetime(["2025-01-02"]))
        trades = pd.DataFrame(
            {
                "trade_id": [1], "code": ["0001"],
                "signal_date": pd.to_datetime(["2025-01-01"]),
                "entry_date": pd.to_datetime(["2025-01-02"]),
                "exit_date": pd.to_datetime(["2025-01-10"]),
                "exit_reason": ["TERMINAL_40BD"], "m_score": [1.0],
                "run_one_state": ["STRONG_IGNITION"], "d69_block": [True],
                "i_revenue_confirmed": [True], "tier_identity": ["MONSTER50_CORE"],
                "ignition_type": ["REPEAT_SAME_LANE_IGNITION"],
                "prior_same_code_state_10_sessions": [3], "d72_weak_repeat_pressure": [False],
            }
        )
        market = pd.DataFrame(
            [{"date": date, "code": "0001", "open": 10.0, "close": 10.0, "volume": 1000.0}
             for date in sessions]
        )
        _nav, events, _exposure, _stats = replay_year_target_weight(
            trades, market, {sessions[0]: 0.5}, sessions,
            dynamic_base_slots=1, strict_total_action_budget=10,
        )
        self.assertFalse(events.empty, "STRONG_IGNITION should not be blocked by D69")

    def test_unmapped_radar_state_is_not_inferred_to_be_weak_ignition(self):
        sessions = pd.DatetimeIndex(pd.to_datetime(["2025-01-02", "2025-01-03"]))
        trades = pd.DataFrame(
            {
                "trade_id": [1], "code": ["0001"],
                "signal_date": pd.to_datetime(["2025-01-01"]),
                "entry_date": pd.to_datetime(["2025-01-02"]),
                "exit_date": pd.to_datetime(["2025-01-10"]),
                "exit_reason": ["TERMINAL_40BD"], "m_score": [1.0],
                "run_one_state": ["OTHER_UNMAPPED"], "d69_block": [False],
                "i_revenue_confirmed": [False], "tier_identity": ["MONSTER50_RADAR"],
                "ignition_type": ["NEW"], "prior_same_code_state_10_sessions": [0],
                "d72_weak_repeat_pressure": [False],
            }
        )
        market = pd.DataFrame([
            {"date": sessions[0], "code": "0001", "open": 10.0, "close": 10.0, "volume": 1000.0},
            {"date": sessions[1], "code": "0001", "open": 9.0, "close": 9.0, "volume": 1000.0},
        ])
        nav, events, _exposure, _stats = replay_year_target_weight(
            trades, market, {sessions[0]: 0.5, sessions[1]: 0.5}, sessions,
            dynamic_base_slots=1, strict_total_action_budget=10,
        )
        self.assertEqual(0, int(nav.state_weak_count.iloc[1]),
                         "an unmapped radar tier is unknown, not a Run1 weak-state label")

    def test_strict_total_action_budget_includes_mandatory_reductions(self):
        targets = pd.DataFrame({
            "code": [f"{i:04d}" for i in range(12)],
            "current_notional": [20.0] * 12,
            "target_notional": [0.0, 0.0] + [30.0] * 10,
            "delta_notional": [-20.0, -20.0] + [10.0] * 10,
            "tradable": [True] * 12,
            "valid": [True] * 12,
            "score": [1.0] * 12,
            "mandatory_exit": [True, True] + [False] * 10,
        })
        try:
            selected = select_target_orders(
                targets, nav=1000.0, strict_total_action_budget=10
            )
        except TypeError as exc:
            self.fail(f"strict total-action behavior is missing: {exc}")
        self.assertEqual(10, len(selected))
        self.assertEqual(2, int(selected.mandatory_exit.sum()))

    def test_strict_total_action_budget_rejects_too_many_mandatory_exits(self):
        targets = pd.DataFrame({
            "code": [f"{i:04d}" for i in range(11)],
            "current_notional": [20.0] * 11,
            "target_notional": [0.0] * 11,
            "delta_notional": [-20.0] * 11,
            "tradable": [True] * 11,
            "valid": [False] * 11,
            "score": [float("nan")] * 11,
            "mandatory_exit": [True] * 11,
        })
        try:
            select_target_orders(
                targets, nav=1000.0, strict_total_action_budget=10
            )
        except TypeError as exc:
            self.fail(f"strict total-action behavior is missing: {exc}")
        except ValueError as exc:
            self.assertIn("STRICT_TOTAL_ACTION_BUDGET_UNSATISFIABLE", str(exc))
        else:
            self.fail("eleven mandatory reductions must fail a ten-action contract")

    def test_pool_compression_keeps_existing_code_and_top_quartile_new_admissions(self):
        entries = pd.DataFrame(
            {
                "code": ["0001", "0002", "0003", "0004", "0005"],
                "score": [0.10, 0.20, 0.30, 0.40, 0.01],
            }
        )

        accepted, rejected = compress_daily_admissions(
            entries,
            existing_active_codes={"0005"},
            new_code_quantile=0.75,
        )

        self.assertEqual({"0004", "0005"}, set(accepted.code))
        self.assertEqual({"0001", "0002", "0003"}, set(rejected.code))

    def test_action10_budget_counts_routine_only_and_retains_mandatory_exits(self):
        targets = pd.DataFrame(
            {
                "code": [f"{index:04d}" for index in range(14)],
                "delta_notional": [-100.0] * 4 + [100.0] * 10,
                "target_notional": [0.0] * 4 + [100.0] * 10,
                "current_notional": [100.0] * 4 + [0.0] * 10,
                "tradable": [True] * 14,
                "valid": [False] * 4 + [True] * 10,
                "score": [0.1, 0.2, 0.3, 0.4] + [float(x) for x in range(10, 0, -1)],
                "score_change": [-1.0] * 4 + [1.0] * 10,
                "unrealized_return": [-0.1] * 4 + [0.0] * 10,
                "repeat_strengthening": [False] * 14,
                "newly_valid": [False] * 4 + [True] * 10,
                "mandatory_exit": [True, True, False, False] + [False] * 10,
                "early_exit": [False, False, True, True] + [False] * 10,
            }
        )

        selected = select_target_orders(
            targets,
            nav=10_000.0,
            routine_action_budget_total=10,
            priority_mode="CONVICTION",
        )

        self.assertEqual(12, len(selected))
        self.assertEqual(2, int(selected.mandatory_exit.sum()))
        self.assertLessEqual(int((~selected.mandatory_exit).sum()), 10)
        self.assertGreater(int((selected.delta_notional > 0).sum()), 0)

    def test_mandatory_full_exit_bypasses_discretionary_no_trade_band(self):
        targets = pd.DataFrame(
            {
                "code": ["0001"],
                "delta_notional": [-50.0],
                "target_notional": [0.0],
                "current_notional": [50.0],
                "tradable": [True],
                "valid": [False],
                "score": [float("nan")],
                "mandatory_exit": [True],
            }
        )

        selected = select_target_orders(
            targets,
            nav=10_000.0,
            no_trade_band_bps=100.0,
            routine_action_budget_total=1,
        )

        self.assertEqual(["0001"], selected.code.tolist())
        self.assertTrue(bool(selected.mandatory_exit.iloc[0]))

    def test_replacement_advantage_suppresses_weak_new_admission_at_cap(self):
        targets = pd.DataFrame(
            {
                "code": ["HELD", "WEAK", "STRONG"],
                "delta_notional": [-100.0, 100.0, 100.0],
                "target_notional": [900.0, 100.0, 100.0],
                "current_notional": [1_000.0, 0.0, 0.0],
                "tradable": [True, True, True],
                "valid": [True, True, True],
                "score": [1.0, 1.05, 1.25],
                "score_change": [-0.1, 1.05, 1.25],
                "unrealized_return": [0.0, 0.0, 0.0],
                "repeat_strengthening": [False, False, False],
                "newly_valid": [False, True, True],
                "mandatory_exit": [False, False, False],
                "early_exit": [False, False, False],
            }
        )

        selected = select_target_orders(
            targets,
            nav=10_000.0,
            routine_action_budget_total=10,
            priority_mode="CONVICTION",
            replacement_advantage_ratio=0.10,
            prior_at_cap=True,
        )

        self.assertNotIn("WEAK", set(selected.code))
        self.assertIn("STRONG", set(selected.code))

    def test_replacement_advantage_persistently_excludes_unheld_weak_challenger(self):
        current = pd.DataFrame(
            {
                "code": ["HELD", "WEAK", "STRONG"],
                "current_notional": [1_000.0, 0.0, 0.0],
            }
        )
        valid = pd.DataFrame(
            {
                "code": ["HELD", "WEAK", "STRONG"],
                "score": [1.0, 1.05, 1.30],
            }
        )

        filtered, suppressed = suppress_weak_replacement_candidates(
            valid,
            current,
            prior_at_cap=True,
            replacement_advantage_ratio=0.25,
        )

        self.assertEqual({"HELD", "STRONG"}, set(filtered.code))
        self.assertEqual({"WEAK"}, suppressed)

    def test_residual_deterioration_exit_zeroes_losing_held_target(self):
        targets = pd.DataFrame(
            {
                "code": ["DROP", "WIN", "STABLE"],
                "current_notional": [100.0, 100.0, 100.0],
                "target_notional": [100.0, 100.0, 100.0],
                "delta_notional": [0.0, 0.0, 0.0],
                "score": [0.70, 0.70, 0.90],
                "unrealized_return": [-0.05, 0.05, -0.05],
                "valid": [True, True, True],
            }
        )

        updated = apply_residual_deterioration_exit(
            targets,
            previous_scores={"DROP": 1.0, "WIN": 1.0, "STABLE": 1.0},
            score_drop_ratio=0.25,
        )

        self.assertTrue(bool(updated.loc[updated.code.eq("DROP"), "early_exit"].iloc[0]))
        self.assertEqual(0.0, float(updated.loc[updated.code.eq("DROP"), "target_notional"].iloc[0]))
        self.assertFalse(bool(updated.loc[updated.code.eq("WIN"), "early_exit"].iloc[0]))
        self.assertFalse(bool(updated.loc[updated.code.eq("STABLE"), "early_exit"].iloc[0]))

    def test_replay_enforces_total_routine_budget_and_labels_lifecycle_exceptions(self):
        sessions = pd.DatetimeIndex(pd.to_datetime(["2025-01-02", "2025-01-03"]))
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2, 3, 4],
                "code": ["0001", "0002", "0003", "0004"],
                "signal_date": pd.to_datetime(["2025-01-01"] * 4),
                "entry_date": pd.to_datetime(["2025-01-02"] * 4),
                "exit_date": pd.to_datetime(["2025-01-03"] * 4),
                "exit_reason": ["TERMINAL_40BD"] * 4,
                "m_score": [1.0, 2.0, 3.0, 4.0],
            }
        )
        market = pd.DataFrame(
            [
                {"date": date, "code": code, "open": 10.0, "close": 10.0, "volume": 1_000_000.0}
                for date in sessions
                for code in trades.code
            ]
        )

        _nav, events, _exposure, stats = replay_year_target_weight(
            trades,
            market,
            {date: 1.0 for date in sessions},
            sessions,
            routine_action_budget_total=2,
            entry_pool_quantile=0.50,
            priority_mode="CONVICTION",
        )

        self.assertEqual(2, int(stats["maximum_routine_actions_per_day"]))
        self.assertEqual(0, int(stats["routine_days_over_budget"]))
        self.assertEqual(2, int(stats["admissions_suppressed"]))
        mandatory = events.loc[events.mandatory_exception]
        self.assertEqual(2, len(mandatory))
        self.assertEqual({"INHERITED_LIFECYCLE_EXIT"}, set(mandatory.mandatory_reason))

    def test_same_day_reentry_can_never_bypass_budget_as_mandatory_exit(self):
        sessions = pd.DatetimeIndex(
            pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"])
        )
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2, 3],
                "code": ["0001", "0002", "0001"],
                "signal_date": pd.to_datetime(
                    ["2025-01-01", "2025-01-01", "2025-01-02"]
                ),
                "entry_date": pd.to_datetime(
                    ["2025-01-02", "2025-01-02", "2025-01-03"]
                ),
                "exit_date": pd.to_datetime(
                    ["2025-01-03", "2025-01-03", "2025-01-06"]
                ),
                "exit_reason": ["TERMINAL_40BD", "TERMINAL_40BD", "TERMINAL_40BD"],
                "m_score": [1.0, 1.0, 1.0],
            }
        )
        market = pd.DataFrame(
            [
                {
                    "date": date,
                    "code": code,
                    "open": 10.0,
                    "close": 10.0,
                    "volume": 1_000_000.0,
                }
                for date in sessions
                for code in ("0001", "0002")
            ]
        )

        _nav, events, _exposure, _stats = replay_year_target_weight(
            trades,
            market,
            {date: 1.0 for date in sessions},
            sessions,
            routine_action_budget_total=2,
        )

        reentry_increase = events.loc[
            events.date.eq(pd.Timestamp("2025-01-03"))
            & events.code.eq("0001")
            & events.event_type.eq("TARGET_INCREASE")
        ].iloc[0]
        self.assertTrue(bool(reentry_increase.routine_action))
        self.assertFalse(bool(reentry_increase.mandatory_exception))
        self.assertEqual("", reentry_increase.mandatory_reason)

    def test_untradable_lifecycle_exit_remains_mandatory_until_next_tradable_open(self):
        sessions = pd.DatetimeIndex(
            pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"])
        )
        trades = pd.DataFrame(
            {
                "trade_id": [1, 2, 3],
                "code": ["0001", "0002", "0003"],
                "signal_date": pd.to_datetime(
                    ["2025-01-01", "2025-01-01", "2025-01-03"]
                ),
                "entry_date": pd.to_datetime(
                    ["2025-01-02", "2025-01-02", "2025-01-06"]
                ),
                "exit_date": pd.to_datetime(
                    ["2025-01-03", "2025-01-03", "2025-01-06"]
                ),
                "exit_reason": ["TERMINAL_40BD", "TERMINAL_40BD", "TERMINAL_40BD"],
                "m_score": [1.0, 1.0, 2.0],
            }
        )
        market = pd.DataFrame(
            [
                {"date": pd.Timestamp("2025-01-02"), "code": code, "open": 10.0, "close": 10.0, "volume": 1_000_000.0}
                for code in ("0001", "0002")
            ]
            + [
                {"date": pd.Timestamp("2025-01-06"), "code": code, "open": 10.0, "close": 10.0, "volume": 1_000_000.0}
                for code in ("0001", "0002", "0003")
            ]
        )

        _nav, events, _exposure, _stats = replay_year_target_weight(
            trades,
            market,
            {date: 1.0 for date in sessions},
            sessions,
            routine_action_budget_total=2,
        )

        resumed = events.loc[events.date.eq(pd.Timestamp("2025-01-06"))]
        lifecycle = resumed.loc[
            resumed.code.isin(["0001", "0002"])
            & resumed.mandatory_reason.eq("INHERITED_LIFECYCLE_EXIT")
        ]
        self.assertEqual({"0001", "0002"}, set(lifecycle.code))
        self.assertTrue(lifecycle.event_type.eq("TARGET_DECREASE").all())
        new_entry = resumed.loc[
            resumed.code.eq("0003") & resumed.event_type.eq("TARGET_INCREASE")
        ].iloc[0]
        self.assertTrue(bool(new_entry.routine_action))


if __name__ == "__main__":
    unittest.main()
