import datetime as dt
from decimal import Decimal
import unittest
from unittest.mock import patch

from CODE.tw_g.job5_aaa_recovery_signal import (
    TAIPEI, Observation, asof_pair, compare_targets, new_york_at, observe_pair,
    pair_result, taipei_preopen,
)


class AAARecoverySignalTests(unittest.TestCase):
    def test_inclusive_threshold_two_consecutive_sessions(self):
        self.assertEqual(pair_result(Decimal("1"), Decimal(".99")), ("TRUE", False))
        self.assertEqual(pair_result(Decimal("1.01"), Decimal(".99")), ("FALSE", True))
        self.assertEqual(pair_result(None, Decimal(".99")), ("UNKNOWN", False))
        self.assertEqual(pair_result(Decimal("1.01"), None), ("UNKNOWN", True))

    def test_weekend_us_holiday_and_delayed_release(self):
        thursday, friday, tuesday = [dt.date(2020, 9, day) for day in (3, 4, 8)]
        first, second = taipei_preopen(dt.date(2020, 9, 7)), taipei_preopen(dt.date(2020, 9, 8))
        closes = {day: Observation(Decimal("1000"), new_york_at(day, dt.time(16)))
                  for day in (thursday, friday, tuesday)}
        yields = {
            thursday: Observation(Decimal("4"), new_york_at(dt.date(2020, 9, 4), dt.time(12))),
            friday: Observation(Decimal("4"), new_york_at(dt.date(2020, 9, 7), dt.time(20))),
        }
        sessions = [ob.available_at for ob in closes.values()]
        missing = asof_pair(sessions, closes, yields, first)
        published = asof_pair(sessions, closes, yields, second)
        self.assertEqual((missing.days, missing.signal), ((thursday, friday), "UNKNOWN"))
        self.assertEqual((published.days, published.signal), ((thursday, friday), "TRUE"))

    def test_missing_middle_session_is_not_skipped(self):
        dates = [dt.date(2020, 6, day) for day in (1, 2, 3)]
        closes = {day: Observation(Decimal("1000"), new_york_at(day, dt.time(16)))
                  for day in dates}
        yields = {day: Observation(Decimal("3"), closes[day].available_at) for day in dates[::2]}
        for pair_days in zip(dates, dates[1:]):
            self.assertEqual(observe_pair(pair_days, closes, yields).signal, "UNKNOWN")

    def test_taipei_daylight_saving_and_sealed_window(self):
        for source in (None, "native"):
            target = "CODE.tw_g.job5_aaa_recovery_signal.NEW_YORK"
            if source is None:
                with patch(target, None):
                    self.assert_dst()
            else:
                self.assert_dst()
        with self.assertRaisesRegex(ValueError, "2025-12-31"):
            taipei_preopen(dt.date(2026, 1, 2))

    def assert_dst(self):
        jan = new_york_at(dt.date(2020, 1, 10), dt.time(16)).astimezone(TAIPEI)
        jul = new_york_at(dt.date(2020, 7, 10), dt.time(16)).astimezone(TAIPEI)
        self.assertEqual((jan.hour, jul.hour), (5, 4))

    def test_hard_red_and_unknown_do_not_authorize_refill(self):
        self.assertEqual(compare_targets("RED", Decimal("0"), None, "TRUE"),
                         ("NATIVE", "NATIVE", "NATIVE", "HARD_RED"))
        self.assertEqual(compare_targets("NA", None, None, "TRUE"),
                         ("NATIVE", "NATIVE", "NATIVE", "NATIVE_FAIL_CLOSED"))
        self.assertEqual(compare_targets("ORANGE", Decimal(".5"), None, "UNKNOWN"),
                         ("NATIVE", "NATIVE", "NATIVE", "AAA_UNCONFIRMED"))
        self.assertEqual(compare_targets("ORANGE", Decimal(".5"), False, "TRUE"),
                         ("NATIVE", "CHECK_WINDOW", "CHECK_WINDOW", "AAA_WINDOW_UNVERIFIED"))

    def test_operating_r2_can_be_removed_only_in_replacement_arm(self):
        self.assertEqual(compare_targets("ORANGE", Decimal(".65"), True, "FALSE"),
                         ("R2", "NO_R2", "R2", "REPLACEMENT_DIFFERS"))
        with self.assertRaisesRegex(ValueError, "R2 marker"):
            compare_targets("ORANGE", Decimal(".65"), None, "FALSE")
