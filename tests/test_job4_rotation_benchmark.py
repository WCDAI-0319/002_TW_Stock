import unittest

import numpy as np
import pandas as pd

from CODE.research.job4_rotation_benchmark import align_benchmark


class BenchmarkCalendarTests(unittest.TestCase):
    def source(self):
        return pd.DataFrame({
            "date": ["2025-06-10", "2025-06-18", "2025-06-19"],
            "total_return_index": [2.0, 2.04, 2.03],
        })

    def refs(self):
        return pd.DataFrame({"date": ["2025-06-11", "2025-06-12"],
                             "source_quote_date": ["2025-06-10"] * 2})

    def test_explicit_suspension_preserves_quotes_endpoints_and_split_return(self):
        source = self.source()
        calendar = ["2025-06-10", "2025-06-11", "2025-06-12",
                    "2025-06-18", "2025-06-19"]
        actual = align_benchmark(source, calendar, self.refs())
        np.testing.assert_array_equal(actual.total_return_index, [2., 2., 2., 2.04, 2.03])
        np.testing.assert_array_equal(actual.is_suspension_carry, [False, True, True, False, False])
        self.assertEqual(actual.iloc[-1].normalized_nav, 2.03 / 2.)
        self.assertAlmostEqual(actual.iloc[3].continuous_factor, 1.02)
        self.assertEqual(actual.iloc[2].source_quote_date, pd.Timestamp("2025-06-10"))

    def test_unknown_missing_quote_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            align_benchmark(self.source(), ["2025-06-10", "2025-06-13", "2025-06-18", "2025-06-19"], self.refs().iloc[:0])

    def test_wrong_or_future_reference_fails(self):
        refs = self.refs()
        refs["source_quote_date"] = "2025-06-18"
        with self.assertRaisesRegex(ValueError, "preceding"):
            align_benchmark(self.source(), ["2025-06-10", "2025-06-11", "2025-06-12", "2025-06-18", "2025-06-19"], refs)

    def test_cannot_carry_before_first_quote(self):
        refs = pd.DataFrame({"date": ["2025-06-09"], "source_quote_date": ["2025-06-10"]})
        with self.assertRaisesRegex(ValueError, "preceding"):
            align_benchmark(self.source(), ["2025-06-09", "2025-06-10", "2025-06-18", "2025-06-19"], refs)

    def test_year_boundary_is_continuous(self):
        source = pd.DataFrame({"date": ["2018-12-28", "2019-01-02", "2019-01-03"],
                               "total_return_index": [100., 105., 110.]})
        empty = pd.DataFrame(columns=["date", "source_quote_date"])
        actual = align_benchmark(source, source.date, empty)
        np.testing.assert_allclose(actual.continuous_factor, [1., 1.05, 110. / 105.])
        np.testing.assert_allclose(actual.normalized_nav, [1., 1.05, 1.1])

    def test_invalid_dates_indices_and_duplicates_fail(self):
        empty = pd.DataFrame(columns=["date", "source_quote_date"])
        for invalid in [0., -1., np.nan, np.inf]:
            source = self.source()
            source.loc[1, "total_return_index"] = invalid
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                align_benchmark(source, source.date, empty)
        for dates in [["2026-01-02"], ["2025-06-10", "2025-06-10"], ["bad"]]:
            with self.subTest(dates=dates), self.assertRaises(ValueError):
                align_benchmark(self.source(), dates, empty)
        with self.assertRaises(ValueError):
            align_benchmark(pd.concat([self.source(), self.source().iloc[:1]]), self.source().date, empty)

    def test_reference_patch_must_exactly_match_missing_sessions(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            align_benchmark(self.source(), self.source().date, self.refs())
        duplicated = pd.concat([self.refs(), self.refs().iloc[:1]])
        with self.assertRaises(ValueError):
            align_benchmark(self.source(), ["2025-06-10", "2025-06-11", "2025-06-12", "2025-06-18", "2025-06-19"], duplicated)


if __name__ == "__main__":
    unittest.main()
