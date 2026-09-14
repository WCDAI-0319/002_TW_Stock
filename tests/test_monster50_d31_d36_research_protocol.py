import unittest

import pandas as pd

from CODE.monster50.d31_d36_research_protocol import (
    RESEARCH_OUTPUT_LABEL,
    apply_ca_censoring_to_frozen_paths,
    generate_research_candidates,
    protocol_identity,
)


class Monster50D31D36ResearchProtocolTests(unittest.TestCase):
    @staticmethod
    def _row(date, code, value, *, vol20=None):
        return {
            "date": date,
            "code": code,
            "industry_rs20": value,
            "stock_vs_ind20": value,
            "vol20": value if vol20 is None else vol20,
            "ret60": value,
            "vol5_20": value,
            "ret20": value,
            "decision_time_only": True,
        }

    def test_uses_strictly_prior_thresholds_for_the_entire_signal_date(self):
        prior = [
            self._row("2018-01-02", code, value)
            for code, value in zip(("1101", "1102", "1103", "1104"), (0.1, 0.2, 0.3, 0.4))
        ]
        current = [
            self._row("2018-01-03", "2330", 0.9, vol20=0.1),
            self._row("2018-01-03", "2317", 0.8, vol20=0.1),
        ]

        candidates = generate_research_candidates(
            pd.DataFrame(prior + current),
            {"min_history_rows": 4, "min_history_sessions": 1},
        )

        self.assertEqual(["2317", "2330"], candidates["code"].tolist())
        self.assertEqual(["STRONG_RESEARCH", "STRONG_RESEARCH"], candidates["entry_tier"].tolist())

    def test_rejects_outcome_future_legacy_and_ca_censor_input_columns(self):
        base = pd.DataFrame([self._row("2018-01-02", "2330", 0.1)])

        for forbidden in ("label_hit_50pct", "future_high", "mfe", "accepted_trade_flag", "d20_score", "ca_censor_status"):
            with self.subTest(forbidden=forbidden):
                snapshot = base.assign(**{forbidden: True})
                with self.assertRaisesRegex(ValueError, "forbidden or unexpected"):
                    generate_research_candidates(snapshot, {})

    def test_rejects_2026_before_any_candidate_or_diagnostic_path(self):
        snapshot = pd.DataFrame([self._row("2026-01-02", "2330", 0.1)])

        with self.assertRaisesRegex(ValueError, "2026"):
            generate_research_candidates(snapshot, {})

    def test_replay_is_deterministic_and_retains_proxy_research_status(self):
        rows = [
            self._row("2018-01-02", code, value)
            for code, value in zip(("1101", "1102", "1103", "1104"), (0.1, 0.2, 0.3, 0.4))
        ] + [self._row("2018-01-03", "2330", 0.9, vol20=0.1)]
        protocol = {"min_history_rows": 4, "min_history_sessions": 1}

        first = generate_research_candidates(pd.DataFrame(rows), protocol)
        second = generate_research_candidates(pd.DataFrame(list(reversed(rows))), protocol)
        identity = protocol_identity({})

        pd.testing.assert_frame_equal(first, second)
        self.assertEqual("a1558bc14d73587958093d8c8e3c14e677b155c16867cd8f6e94ad1f35163b54", identity["protocol_sha256"])
        self.assertTrue(first["source_pit_status"].eq("PIT_PROXY_RESEARCH_ONLY").all())
        self.assertTrue(first["research_output_label"].eq(RESEARCH_OUTPUT_LABEL).all())

    def test_applies_missing_term_ca_censor_only_after_candidate_freeze(self):
        candidates = pd.DataFrame(
            [
                {"date": "2020-01-02", "code": "1101", "entry_tier": "STRONG_RESEARCH"},
                {"date": "2020-01-02", "code": "1102", "entry_tier": "WEAK_RESEARCH"},
            ]
        )
        paths = pd.DataFrame(
            [
                {"signal_date": "2020-01-02", "code": "1101", "entry_date": "2020-01-03", "horizon_end": "2020-01-31"},
                {"signal_date": "2020-01-02", "code": "1102", "entry_date": "2020-01-03", "horizon_end": "2020-01-31"},
            ]
        )
        missing_events = pd.DataFrame(
            [
                {"event_date": "2020-01-10", "code": "1101", "event_accounting_status": "CA_SOURCE_MISSING_FAIL_CLOSED"},
                {"event_date": "2020-01-03", "code": "1102", "event_accounting_status": "CA_SOURCE_MISSING_FAIL_CLOSED"},
            ]
        )

        result = apply_ca_censoring_to_frozen_paths(candidates, paths, missing_events)

        self.assertEqual(1, result["excluded_count"])
        self.assertEqual(1, result["admissible_count"])
        self.assertEqual(["1102"], result["admissible"]["code"].tolist())
        self.assertEqual(["1101"], result["excluded"]["code"].tolist())


if __name__ == "__main__":
    unittest.main()
