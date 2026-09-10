import json
import unittest

import pandas as pd

from CODE.tw_g.sources import (
    build_round2_sensor_risks,
    parse_cbc_call_loan,
    parse_cbc_discount_rate,
    parse_cbc_usdtwd,
    parse_cboe_vix,
    parse_cboe_vix3m,
    parse_fred_series,
    parse_nasdaq_history,
    parse_twse_margin,
    parse_twse_monthly_market,
)


class Round2SourceTests(unittest.TestCase):
    def test_twse_monthly_market_parser_converts_roc_date_and_tai_ex_close(self):
        payload = json.dumps(
            {
                "stat": "OK",
                "fields": ["日期", "成交股數", "成交金額", "成交筆數", "發行量加權股價指數", "漲跌點數"],
                "data": [["109/01/02", "1", "2", "3", "12,100.48", "10.0"]],
            },
            ensure_ascii=False,
        ).encode()

        rows = parse_twse_monthly_market(payload, ["2020-01-02", "2020-01-03"])

        self.assertEqual("2020-01-02", rows.iloc[0]["observation_date"])
        self.assertEqual("2020-01-03T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(12100.48, rows.iloc[0]["raw_value"])

    def test_source_parser_normalizes_calendar_once_per_payload(self):
        class CountingCalendar(list):
            iterations = 0

            def __iter__(self):
                self.iterations += 1
                return super().__iter__()

        calendar = CountingCalendar(["2020-01-02", "2020-01-03", "2020-01-06"])
        payload = b"DATE,OPEN,HIGH,LOW,CLOSE\n01/02/2020,12,14,11,13\n01/03/2020,13,15,12,14\n"

        parse_cboe_vix(payload, calendar)

        self.assertEqual(1, calendar.iterations)

    def test_cbc_parser_selects_daily_rate_table_and_maps_next_session(self):
        payload = b"""
        <html><body><table><tr><th>Date</th><th>NTD/USD</th></tr>
        <tr><td>2020/1/2</td><td>29.98</td></tr></table></body></html>
        """

        rows = parse_cbc_usdtwd(payload, ["2020-01-02", "2020-01-03"])

        self.assertEqual("2020-01-02", rows.iloc[0]["observation_date"])
        self.assertEqual("2020-01-03T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(29.98, rows.iloc[0]["raw_value"])

    def test_cbc_call_loan_parser_maps_official_rate_to_next_session(self):
        payload = b"""
        <html><body><table><tr><th>Date</th><th>Rate</th></tr>
        <tr><td>2020/1/2</td><td>0.185</td></tr></table></body></html>
        """

        rows = parse_cbc_call_loan(payload, ["2020-01-02", "2020-01-03"])

        self.assertEqual("P2.6", rows.iloc[0]["sensor_id"])
        self.assertEqual("2020-01-03T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(0.185, rows.iloc[0]["raw_value"])

    def test_twse_margin_parser_uses_financing_amount_closing_balance(self):
        payload = json.dumps(
            {
                "stat": "OK",
                "tables": [
                    {
                        "fields": ["項目", "買進", "賣出", "現金(券)償還", "前日餘額", "今日餘額"],
                        "data": [
                            ["融資(交易單位)", "1", "2", "3", "4", "5"],
                            ["融資金額(仟元)", "1", "2", "3", "132,336,254", "132,283,582"],
                        ],
                    }
                ],
            },
            ensure_ascii=False,
        ).encode()

        rows = parse_twse_margin(payload, "2017-01-03", ["2017-01-03", "2017-01-04"])

        self.assertEqual("P2.5", rows.iloc[0]["sensor_id"])
        self.assertEqual("2017-01-04T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(132283582.0, rows.iloc[0]["raw_value"])

    def test_cboe_parser_preserves_close_and_uses_next_taiwan_session(self):
        payload = b"DATE,OPEN,HIGH,LOW,CLOSE\n01/02/2020,12,14,11,13.78\n"

        rows = parse_cboe_vix(payload, ["2020-01-02", "2020-01-03"])

        self.assertEqual("2020-01-02", rows.iloc[0]["observation_date"])
        self.assertEqual("2020-01-03T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(13.78, rows.iloc[0]["raw_value"])

    def test_vix3m_parser_and_term_structure_formula_are_exact(self):
        payload = b"DATE,OPEN,HIGH,LOW,CLOSE\n01/02/2020,16,17,15,16.5\n"
        rows = parse_cboe_vix3m(payload, ["2020-01-02", "2020-01-03"])

        self.assertEqual("P3.3_RAW", rows.iloc[0]["sensor_id"])
        self.assertEqual("VIX3M", rows.iloc[0]["series_id"])
        self.assertEqual("2020-01-03T09:00:00+08:00", rows.iloc[0]["available_at"])

    def test_discount_rate_expands_effective_rate_to_decision_dates(self):
        payload = b"""
        <table><tr><th>EFFECTIVE DATE OF CHANGE</th><th>DISCOUNT</th></tr>
        <tr><td>2016/7/1</td><td>1.375</td></tr>
        <tr><td>2020/3/20</td><td>1.125</td></tr></table>
        """
        rows = parse_cbc_discount_rate(payload, ["2020-03-20", "2020-03-23", "2020-03-24", "2020-03-25"])

        self.assertEqual(["2020-03-23", "2020-03-24"], rows["observation_date"].tolist())
        self.assertEqual([1.125, 1.125], rows["raw_value"].tolist())

    def test_nasdaq_parser_rejects_wrong_symbol_and_maps_next_session(self):
        payload = json.dumps(
            {
                "data": {
                    "symbol": "SOX",
                    "tradesTable": {
                        "rows": [{"date": "01/02/2020", "close": "1,850.22"}]
                    },
                }
            }
        ).encode()

        rows = parse_nasdaq_history(payload, "SOX", "P3.4", ["2020-01-02", "2020-01-03"])

        self.assertEqual("P3.4", rows.iloc[0]["sensor_id"])
        self.assertEqual("2020-01-03T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(1850.22, rows.iloc[0]["raw_value"])
        with self.assertRaisesRegex(ValueError, "symbol"):
            parse_nasdaq_history(payload, "COMP", "P3.5", ["2020-01-02", "2020-01-03"])

    def test_fred_parser_drops_missing_values_and_never_backdates_availability(self):
        payload = b"observation_date,DEXJPUS\n2020-01-02,108.55\n2020-01-03,.\n"

        rows = parse_fred_series(payload, "DEXJPUS", "P3.7", ["2020-01-02", "2020-01-03", "2020-01-06"])

        self.assertEqual(1, len(rows))
        self.assertEqual("2020-01-03T09:00:00+08:00", rows.iloc[0]["available_at"])

    def test_round2_formulas_keep_p4_3_exact_and_missing_sources_absent(self):
        dates = pd.bdate_range("2018-01-02", periods=280).strftime("%Y-%m-%d").tolist()
        base = pd.DataFrame(
            {
                "sensor_id": "P4.3",
                "observation_date": dates,
                "available_at": [f"{d}T09:00:00+08:00" for d in dates],
                "raw_value": [float(i) for i in range(280)],
                "series_id": "DFII10",
                "source_id": "FRED_GRAPH_CSV_PUBLIC",
                "source_path_or_url": "fixture://dfii10",
                "vintage": "public_final_daily",
            }
        )

        risks = build_round2_sensor_risks(base)

        final = risks.iloc[-1]
        self.assertAlmostEqual(84.875, final["value"])
        self.assertEqual("0.70_LEVEL_PCT_0.30_V20_PCT", final["formula_id"])
        self.assertNotIn("P3.2", set(risks["sensor_id"]))

    def test_interbank_liquidity_uses_frozen_median60_and_delta5_formula(self):
        dates = pd.bdate_range("2018-01-02", periods=350).strftime("%Y-%m-%d").tolist()
        base = pd.DataFrame(
            {
                "sensor_id": "P2.6",
                "observation_date": dates,
                "available_at": [f"{date}T09:00:00+08:00" for date in dates],
                "raw_value": [0.20 + 0.001 * index for index in range(350)],
                "series_id": "INTERBANK_OVERNIGHT_CALL_LOAN_RATE",
                "source_id": "CBC_INTERBANK_OVERNIGHT_CALL_LOAN_RATE",
                "source_path_or_url": "fixture://cbc-call-loan",
                "vintage": "public_final_daily",
            }
        )

        risks = build_round2_sensor_risks(base)

        self.assertEqual("0.60_RATE_MINUS_MEDIAN60_0.40_DELTA5", risks.iloc[-1]["formula_id"])
        self.assertEqual(40, len(risks))

    def test_realized_fed_tightening_uses_frozen_63_and_21_day_formula(self):
        dates = pd.bdate_range("2020-01-02", periods=330).strftime("%Y-%m-%d").tolist()
        base = pd.DataFrame(
            {
                "sensor_id": "P4.4a",
                "observation_date": dates,
                "available_at": [f"{date}T09:00:00+08:00" for date in dates],
                "raw_value": [float(index) for index in range(330)],
                "series_id": "DFEDTARU",
                "source_id": "FRED_DFEDTARU_BOARD_OF_GOVERNORS",
                "source_path_or_url": "fixture://dfedtaru",
                "vintage": "public_final_daily",
            }
        )

        risks = build_round2_sensor_risks(base)

        self.assertEqual(16, len(risks))
        self.assertEqual("0.70_DELTA63_0.30_DELTA21", risks.iloc[-1]["formula_id"])
        self.assertAlmostEqual(50.0, risks.iloc[-1]["value"])

    def test_vix_term_structure_uses_vix_over_vix3m(self):
        dates = pd.bdate_range("2018-01-02", periods=300).strftime("%Y-%m-%d").tolist()
        base = pd.DataFrame(
            {
                "sensor_id": "P3.3",
                "observation_date": dates,
                "available_at": [f"{date}T09:00:00+08:00" for date in dates],
                "raw_value": [10.0 + 0.01 * index for index in range(300)],
                "series_id": "VIX3M",
                "source_id": "CBOE_VIX3M_HISTORY_PUBLIC",
                "source_path_or_url": "fixture://vix3m",
                "vintage": "public_final_daily",
                "paired_raw_value": [9.0 + 0.01 * index for index in range(300)],
            }
        )
        risks = build_round2_sensor_risks(base)

        self.assertEqual("VIX_OVER_VIX3M", risks.iloc[-1]["formula_id"])


if __name__ == "__main__":
    unittest.main()
