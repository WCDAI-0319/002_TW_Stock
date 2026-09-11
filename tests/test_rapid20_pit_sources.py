import hashlib
import json
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from CODE.rapid20.pit_sources import (
    RECOVERED_THRESHOLD_SHA256,
    apply_event_quarantine,
    build_0050_continuity,
    build_official_feature_panel,
    build_ordinary_lifecycle_universe,
    filter_ordinary_common_rows,
    frozen_threshold_table,
    generate_frozen_candidates,
    persist_raw_source,
    replay_hash,
)


class Rapid20PitSourceTests(unittest.TestCase):
    def test_filters_forbidden_instruments_without_using_monster50_membership(self):
        rows = pd.DataFrame(
            [
                {"code": "2330", "name": "TSMC", "market": "TWSE", "close": 100, "volume": 1},
                {"code": "0050", "name": "ETF", "market": "TWSE", "close": 100, "volume": 1},
                {"code": "1234", "name": "Preferred", "market": "TPEX", "close": 100, "volume": 1, "instrument_type": "preferred"},
            ]
        )
        result = filter_ordinary_common_rows(rows)
        self.assertEqual(["2330"], result["code"].tolist())

    def test_0050_event_reference_removes_raw_ex_dividend_gap(self):
        rows = pd.DataFrame(
            {"date": ["2020-01-01", "2020-01-02", "2020-01-03"], "close": [100.0, 90.0, 99.0]}
        )
        events = pd.DataFrame({"event_date": ["2020-01-02"], "reference_price": [90.0]})
        result = build_0050_continuity(rows, events)
        self.assertAlmostEqual(1.0, result.loc[1, "daily_factor"])
        self.assertAlmostEqual(1.1, result.loc[2, "continuity_close"])

    def test_persist_raw_source_keeps_bytes_hash_schema_units_and_dates(self):
        payload = b'{"stat":"OK","data":[["x"]]}'
        with tempfile.TemporaryDirectory() as temporary:
            manifest = persist_raw_source(
                root=Path(temporary),
                family="twse_market",
                market="TWSE",
                requested_date="2018-01-02",
                url="https://official.example/MI_INDEX?date=20180102",
                payload=payload,
                schema={"code": "string", "close": "TWD"},
                units={"volume": "shares", "price": "TWD"},
            )
            raw_path = Path(temporary) / manifest["raw_path"]
            self.assertEqual(payload, raw_path.read_bytes())
            self.assertEqual(hashlib.sha256(payload).hexdigest(), manifest["raw_sha256"])
            self.assertEqual("2018-01-02", manifest["data_date"])
            self.assertEqual({"volume": "shares", "price": "TWD"}, manifest["units"])
            aggregate = json.loads((Path(temporary) / "source_manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(1, len(aggregate["sources"]))

    def test_lifecycle_requires_present_common_row_and_closes_old_market_interval(self):
        daily = pd.DataFrame(
            [
                {"date": "2020-01-02", "code": "1234", "name": "Alpha", "market": "TPEX", "close": 10, "volume": 2},
                {"date": "2020-01-03", "code": "1234", "name": "Alpha", "market": "TWSE", "close": 11, "volume": 3},
                {"date": "2020-01-03", "code": "9999", "name": "ETF", "market": "TWSE", "close": 10, "volume": 1},
            ]
        )
        lifecycle = pd.DataFrame(
            [
                {"code": "1234", "market": "TPEX", "start_date": "2019-01-01", "end_date": "2020-01-02", "instrument_type": "ordinary_common"},
                {"code": "1234", "market": "TWSE", "start_date": "2020-01-03", "end_date": None, "instrument_type": "ordinary_common"},
            ]
        )
        result, audit = build_ordinary_lifecycle_universe(daily, lifecycle)
        self.assertEqual(["TPEX", "TWSE"], result["market"].tolist())
        self.assertEqual(1, audit["excluded_forbidden_instrument_count"])
        self.assertEqual(0, audit["duplicate_code_date_count"])

    def test_event_quarantine_marks_exactly_event_through_next_sixty_observed_sessions(self):
        dates = pd.bdate_range("2020-01-01", periods=63)
        rows = pd.DataFrame({"date": dates, "code": ["1234"] * len(dates), "close": [10.0] * len(dates), "volume": [1] * len(dates)})
        result = apply_event_quarantine(rows, pd.DataFrame({"event_date": [dates[1]], "code": ["1234"], "event_family": ["split"]}))
        self.assertTrue(result.loc[0, "ca_quarantine_clean"])
        self.assertFalse(result.loc[1:61, "ca_quarantine_clean"].any())
        self.assertTrue(result.loc[62, "ca_quarantine_clean"])

    def test_feature_panel_uses_continuity_benchmark_and_only_observed_history(self):
        dates = pd.bdate_range("2020-01-01", periods=82)
        stock = pd.DataFrame({"date": dates, "code": "1234", "market": "TWSE", "name": "Alpha", "close": range(100, 182), "volume": [100] * 82})
        benchmark = pd.DataFrame({"date": dates, "code": "0050", "market": "TWSE", "name": "0050", "close": [100.0] * 40 + [90.0] + [90.0] * 41, "volume": [100] * 82})
        panel = build_official_feature_panel(
            pd.concat([stock, benchmark], ignore_index=True),
            pd.DataFrame(columns=["event_date", "code", "event_family"]),
            pd.DataFrame({"event_date": [dates[40]], "reference_price": [90.0]}),
        )
        last = panel.loc[(panel["code"] == "1234") & (panel["date"] == dates[-1])].iloc[0]
        self.assertAlmostEqual(0.0, last["benchmark_ret20"])
        self.assertAlmostEqual(last["ret20"], last["rs20"])
        self.assertTrue(last["decision_time_only"])

    def test_recovered_thresholds_have_handoff_hash_and_reject_future_training(self):
        thresholds = frozen_threshold_table()
        self.assertEqual(RECOVERED_THRESHOLD_SHA256, thresholds.attrs["handoff_sha256"])
        features = pd.DataFrame(
            [{"date": "2018-01-02", "code": "1234", "ret60": 1.0, "ret10": 1.0, "vol20": 1.0, "vol5_20": 5.0, "rs20": 1.0, "pit_valid": True, "ca_quarantine_clean": True, "lane": "RAPID_ONLY_V2"}]
        )
        candidates = generate_frozen_candidates(features, thresholds)
        self.assertEqual(["1234"], candidates["code"].tolist())
        self.assertLess(candidates.loc[0, "training_end"], candidates.loc[0, "signal_date"])
        bad = thresholds.copy()
        bad.loc[bad["signal_year"].eq(2018), "training_end"] = "2018-01-02"
        with self.assertRaisesRegex(ValueError, "training_end"):
            generate_frozen_candidates(features, bad)

    def test_replay_hash_is_row_order_independent_but_value_sensitive(self):
        rows = pd.DataFrame([
            {"date": "2020-01-03", "code": "1234", "ret60": 0.4},
            {"date": "2020-01-02", "code": "1234", "ret60": 0.3},
        ])
        self.assertEqual(replay_hash(rows), replay_hash(rows.iloc[::-1]))
        changed = rows.copy()
        changed.loc[0, "ret60"] = 0.5
        self.assertNotEqual(replay_hash(rows), replay_hash(changed))


if __name__ == "__main__":
    unittest.main()
