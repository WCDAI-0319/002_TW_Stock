import unittest

import pandas as pd

from CODE.monster50.ca_accounting import (
    CA_COMPLEX_EVENT_FAIL_CLOSED,
    CA_ECONOMIC_PATH_VALID,
    CA_NO_EVENT_PATH,
    CA_SOURCE_CONFLICT_FAIL_CLOSED,
    CA_SOURCE_MISSING_FAIL_CLOSED,
    account_economic_path,
    classify_event_terms,
    strict_entitled_events,
)


class Monster50CorporateActionAccountingTests(unittest.TestCase):
    @staticmethod
    def _market():
        return pd.DataFrame(
            [
                {"date": "2025-01-02", "open": 100, "high": 110, "low": 90, "close": 100},
                {"date": "2025-01-03", "open": 90, "high": 100, "low": 80, "close": 90},
                {"date": "2025-01-06", "open": 100, "high": 120, "low": 90, "close": 110},
            ]
        )

    def test_cash_dividend_increases_cash_before_ex_date_bars(self):
        result = account_economic_path(
            self._market(),
            "2025-01-02",
            "2025-01-06",
            [{"event_date": "2025-01-03", "cash_dividend_per_share": 10, "free_share_ratio": 0}],
        )
        self.assertEqual(result["path_state"], CA_ECONOMIC_PATH_VALID)
        self.assertAlmostEqual(result["economic_path"]["economic_close"].iloc[1], 100.0)
        self.assertAlmostEqual(result["realized_return"], 0.1)

    def test_free_stock_increases_shares(self):
        result = account_economic_path(
            self._market(), "2025-01-02", "2025-01-06", [{"event_date": "2025-01-03", "cash_dividend_per_share": 0, "free_share_ratio": 0.1}]
        )
        self.assertAlmostEqual(result["economic_path"]["economic_close"].iloc[1], 99.0)
        self.assertAlmostEqual(result["realized_return"], 0.1)

    def test_mixed_events_compound_cash_and_shares(self):
        result = account_economic_path(
            self._market(),
            "2025-01-02",
            "2025-01-06",
            [
                {"event_date": "2025-01-03", "cash_dividend_per_share": 10, "free_share_ratio": 0.1},
                {"event_date": "2025-01-06", "cash_dividend_per_share": 5, "free_share_ratio": 0},
            ],
        )
        self.assertAlmostEqual(result["economic_path"]["economic_close"].iloc[-1], 136.5)

    def test_entry_on_event_date_has_no_entitlement(self):
        events = [{"event_date": "2025-01-03", "cash_dividend_per_share": 10, "free_share_ratio": 0}]
        self.assertEqual(strict_entitled_events(events, "2025-01-03", "2025-01-06"), [])

    def test_exit_on_event_date_has_entitlement(self):
        events = [{"event_date": "2025-01-03", "cash_dividend_per_share": 10, "free_share_ratio": 0}]
        self.assertEqual(len(strict_entitled_events(events, "2025-01-02", "2025-01-03")), 1)

    def test_paid_rights_fail_closed(self):
        self.assertEqual(
            classify_event_terms({"event_date": "2025-01-03", "cash_subscription_ratio": 0.1}),
            CA_COMPLEX_EVENT_FAIL_CLOSED,
        )

    def test_missing_terms_fail_closed(self):
        self.assertEqual(classify_event_terms({"event_date": "2025-01-03"}), CA_SOURCE_MISSING_FAIL_CLOSED)

    def test_source_conflict_fails_closed(self):
        self.assertEqual(
            classify_event_terms({"event_date": "2025-01-03", "source_conflict": True}),
            CA_SOURCE_CONFLICT_FAIL_CLOSED,
        )

    def test_no_event_path_is_independently_pinned_to_raw_values(self):
        result = account_economic_path(self._market(), "2025-01-02", "2025-01-06", [])
        self.assertEqual(result["path_state"], CA_NO_EVENT_PATH)
        self.assertEqual(result["economic_path"]["economic_close"].tolist(), [100.0, 90.0, 110.0])
        self.assertAlmostEqual(result["realized_return"], 0.0)

    def test_2026_event_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "2017-2025"):
            account_economic_path(self._market(), "2025-01-02", "2025-01-06", [{"event_date": "2026-01-02"}])


if __name__ == "__main__":
    unittest.main()
