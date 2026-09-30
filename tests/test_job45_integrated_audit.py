import unittest
import tempfile
import hashlib
import json
from pathlib import Path

import pandas as pd

from CODE.research import audit_job45_integrated_reopen as audit
from CODE.research import build_job45_integrated_terminal_manifest as terminal


class IntegratedAuditTests(unittest.TestCase):
    def test_terminal_source_lineage_verifies_raw_sources_and_each_cell_pin(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "market.zip"
            source.write_bytes(b"market")
            pin = root / "fixed_v4_fingerprint.json"
            pin.write_text(json.dumps({"source_hashes": {
                str(source): hashlib.sha256(source.read_bytes()).hexdigest()
            }}), encoding="utf-8")
            replay = root / "replays" / "CELL"
            replay.mkdir(parents=True)
            (replay / "candidate_input_fingerprint.json").write_text(json.dumps({
                "fixed_v4_source_fingerprint_sha256": hashlib.sha256(pin.read_bytes()).hexdigest()
            }), encoding="utf-8")
            manifest = root / "SOURCE_MANIFEST.md"
            manifest.write_text("source index", encoding="utf-8")
            lineage = terminal.verify_source_lineage(pin, root / "replays", manifest)
            self.assertEqual(1, lineage["verified_cell_count"])
            self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),
                             lineage["raw_source_sha256"][str(source)])
            source.write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "SOURCE_HASH_MISMATCH"):
                terminal.verify_source_lineage(pin, root / "replays", manifest)

    def test_holding_capacity_counts_funded_names_not_soft_aspiration(self):
        days = pd.DataFrame({"candidate_id": ["A"] * 3,
                             "year": [2025] * 3,
                             "funded_holdings_count": [9, 11, 12]})
        capacity = audit.holding_capacity(days)
        self.assertEqual(12, capacity.max_funded_holdings.iloc[0])
        self.assertEqual(2, capacity.funded_sessions_over_ten.iloc[0])

    def test_activation_execution_counts_only_funded_activation_orders(self):
        events = pd.DataFrame({
            "date": ["2025-01-03", "2025-01-03", "2025-01-06"],
            "event_type": ["TARGET_INCREASE"] * 3,
            "target_increase_reason": ["NEW_ACTIVATION_ENTRY", "NEW_MAIN_ENTRY", "NEW_ACTIVATION_ENTRY"],
            "notional": [4.0, 5.0, 6.0],
        })
        result = audit.activation_execution(events)
        self.assertEqual(2, result["activation_order_count"])
        self.assertEqual(2, result["activation_funded_sessions"])
        self.assertEqual(10.0, result["activation_funded_notional"])

    def test_candidate_parity_requires_same_orders_targets_and_daily_nav(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("A", "B"):
                cell = root / "replays" / name
                (cell / "events").mkdir(parents=True)
                (cell / "nav").mkdir()
                pd.DataFrame({"year": [2025], "yearly_return": [0.1]}).to_csv(
                    cell / "yearly_metrics.csv", index=False)
                pd.DataFrame({"date": ["2025-01-02"], "code": ["0001"],
                              "event_type": ["TARGET_INCREASE"], "notional": [10.0],
                              "target_notional": [10.0]}).to_csv(
                    cell / "events" / "2025.csv.gz", index=False, compression="gzip")
                pd.DataFrame({"nav_close": [110.0]}).to_csv(
                    cell / "nav" / "2025.csv", index=False)
            self.assertTrue(audit.candidate_parity(root, "A", "B", years=(2025,))["pass"])
            pd.DataFrame({"nav_close": [109.0]}).to_csv(
                root / "replays" / "B" / "nav" / "2025.csv", index=False)
            self.assertFalse(audit.candidate_parity(root, "A", "B", years=(2025,))["pass"])

    def test_ranking_population_separates_main_activation_repeat_and_unavailable_addon(self):
        broad = pd.DataFrame({
            "signal_date": ["2025-01-02"] * 3,
            "code": ["0001", "0002", "0003"],
            "m_score": [3.0, 2.0, 1.0],
            "ignition_type": ["FIRST_IGNITION", "REPEAT_SAME_LANE_IGNITION", "FIRST_IGNITION"],
        }, index=[11, 12, 13])
        result = audit.ranking_population(broad, {11, 12})
        self.assertEqual(["NEW_MAIN_SIGNAL", "REPEAT_MAIN_CONFIRMATION", "ACTIVATION_CANDIDATE"],
                         result.population.tolist())
        self.assertEqual([1, 2, 3], result.all_pool_rank.tolist())
        self.assertFalse(result.addon_exact_identity_available.any())

    def test_pool_gate_counts_main_intervals_and_only_opens_after_exit(self):
        days = pd.to_datetime(["2025-01-03", "2025-01-06", "2025-01-07"])
        main = pd.DataFrame({"entry_date": [days[0]], "exit_date": [days[2]]})
        lower = pd.DataFrame({"entry_date": [days[0], days[2]]})
        gate = audit.pool_gate_coverage(main, lower, days)
        self.assertEqual([1, 1, 0], gate.main_active_count.tolist())
        self.assertEqual([1, 0, 1], gate.activation_entry_count.tolist())
        self.assertEqual([False, False, True], gate.strict_gate_candidate_day.tolist())

    def test_funded_holdings_count_uses_executed_share_actions(self):
        events = pd.DataFrame({
            "date": ["2025-01-03", "2025-01-03", "2025-01-06"],
            "code": ["0001", "0002", "0001"],
            "event_type": ["TARGET_INCREASE", "TARGET_INCREASE", "TARGET_DECREASE"],
            "research_share_quantity": [5.0, 5.0, 5.0],
        })
        counts = audit.funded_holdings_by_date(events, pd.to_datetime(["2025-01-03", "2025-01-06"]))
        self.assertEqual([2, 1], counts.funded_holdings_count.tolist())

    def test_summary_uses_initialized_2017_and_excludes_strongest_invested_year(self):
        years = pd.DataFrame({"year": [2017, 2018, 2019],
                              "yearly_return": [0.0, 0.5, -0.2],
                              "formal_0050_return": [0.1, 0.2, 0.0],
                              "mdd": [0.0, -0.1, -0.3],
                              "maximum_total_actions_per_day": [0, 2, 3],
                              "all_open_cap_invariants_pass": [True, True, True],
                              "cap_shortfall_sessions": [0, 0, 0]})
        result = audit.summarize_yearly(years)
        self.assertAlmostEqual(1.2, result["compounded_wealth"])
        self.assertEqual(2018, result["strongest_year"])
        self.assertAlmostEqual(0.8 ** 0.5 - 1.0, result["strongest_year_excluded_geometric"])
        self.assertEqual(3, result["maximum_total_actions_per_day"])
        self.assertAlmostEqual(1.2, result["matched_2018_forward_0050_wealth"])

    def test_event_comparator_detects_order_notional_drift(self):
        left = pd.DataFrame({"date": ["2025-01-03"], "code": ["0001"],
                             "event_type": ["TARGET_INCREASE"], "notional": [50.0]})
        right = left.copy()
        self.assertTrue(audit.events_equal(left, right))
        right.loc[0, "notional"] = 49.0
        self.assertFalse(audit.events_equal(left, right))

    def test_event_comparator_detects_missing_action_even_if_wealth_matches(self):
        left = pd.DataFrame({"date": ["2025-01-03"], "code": ["0001"],
                             "event_type": ["TARGET_INCREASE"], "notional": [50.0]})
        self.assertFalse(audit.events_equal(left, left.iloc[0:0]))
