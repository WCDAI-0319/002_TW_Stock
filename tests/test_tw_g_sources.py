import io
import json
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from CODE.tw_g.sources import (
    build_round2_sensor_risks,
    parse_cbc_call_loan,
    parse_cbc_discount_rate,
    parse_alfred_initial_release_zip,
    build_sloos_tightening_risks,
    parse_cbc_usdtwd,
    parse_cboe_vix,
    parse_cboe_vix3m,
    parse_fred_series,
    parse_nasdaq_history,
    parse_dgbas_cpi_ods,
    parse_dgbas_manpower_ods,
    parse_dgbas_earnings_html,
    parse_mof_exports_ods,
    parse_twse_margin,
    parse_twse_monthly_market,
    build_taiex_p1_risks,
    build_cross_asset_disorder_risks,
    build_us2y_minus_fed_target_risks,
    build_payroll_wage_risks,
)
from CODE.tw_g.run_historical_foundation import load_twse_margin_cache


class Round2SourceTests(unittest.TestCase):

    def test_alfred_initial_release_parser_uses_release_not_observation_date(self):
        payload = io.BytesIO()
        with zipfile.ZipFile(payload, "w") as archive:
            archive.writestr(
                "obs.,_initial_release_only.csv",
                "period_start_date,DRTSCILM,realtime_start_date\n2017-01-01,1.4,2017-02-06\n",
            )

        result = parse_alfred_initial_release_zip(
            payload.getvalue(),
            component_id="P2.4_DRTSCILM",
            series_id="DRTSCILM",
            decision_dates=["2017-02-06", "2017-02-07", "2017-02-08"],
        )

        self.assertEqual(result.loc[0, "observation_date"], "2017-01-01")
        self.assertEqual(result.loc[0, "raw_value"], 1.4)
        self.assertEqual(result.loc[0, "available_at"], "2017-02-07T09:00:00+08:00")
        self.assertEqual(result.loc[0, "vintage"], "alfred_initial_release")

    def test_sloos_risk_requires_both_first_release_components(self):
        rows = []
        for index, observation_date in enumerate(pd.date_range("2017-01-01", periods=16, freq="QS")):
            available_at = (observation_date + pd.Timedelta(days=35)).tz_localize("Asia/Taipei").isoformat()
            for component_id, series_id, raw_value in [
                ("P2.4_DRTSCILM", "DRTSCILM", float(index)),
                ("P2.4_DRTSCIS", "DRTSCIS", float(index + 2)),
            ]:
                rows.append(
                    {
                        "sensor_id": component_id,
                        "observation_date": observation_date.strftime("%Y-%m-%d"),
                        "available_at": available_at,
                        "raw_value": raw_value,
                        "series_id": series_id,
                        "source_id": "ALFRED_INITIAL_RELEASE",
                        "source_path_or_url": "https://alfred.stlouisfed.org/",
                        "vintage": "alfred_initial_release",
                    }
                )

        result = build_sloos_tightening_risks(pd.DataFrame(rows))
        self.assertEqual(len(result), 1)
        self.assertEqual(result.loc[0, "sensor_id"], "P2.4")
        self.assertEqual(result.loc[0, "raw_value"], 16.0)
        self.assertEqual(pd.Timestamp(result.loc[0, "available_at"]), pd.Timestamp(rows[-1]["available_at"]))
        self.assertTrue(build_sloos_tightening_risks(pd.DataFrame(rows[:-1])).empty)
    def test_us2y_minus_fed_target_uses_no_component_before_both_are_available(self):
        dates = pd.bdate_range("2019-01-02", periods=320)
        observations = pd.concat(
            [
                pd.DataFrame(
                    {
                        "sensor_id": sensor_id,
                        "observation_date": dates.strftime("%Y-%m-%d"),
                        "available_at": [f"{date.strftime('%Y-%m-%d')}T{hour:02d}:00:00+00:00" for date in dates],
                        "raw_value": [base + (index % modulus) for index in range(len(dates))],
                        "series_id": series_id,
                        "source_id": "OFFICIAL_FIXTURE",
                        "source_path_or_url": f"fixture://{series_id}",
                        "vintage": "fixture",
                    }
                )
                for sensor_id, series_id, base, modulus, hour in [
                    ("P4.2", "DGS2", 2.0, 11, 1),
                    ("P4.4a", "DFEDTARU", 1.0, 7, 5),
                ]
            ],
            ignore_index=True,
        )

        rows = build_us2y_minus_fed_target_risks(observations)
        last = rows.iloc[-1]

        self.assertEqual("P4.4b", last["sensor_id"])
        self.assertEqual("2020-03-24T05:00:00+00:00", last["available_at"])
        self.assertGreaterEqual(last["value"], 0.0)
        self.assertLessEqual(last["value"], 100.0)

    def test_cross_asset_disorder_waits_for_component_history_and_uses_latest_availability(self):
        dates = pd.bdate_range("2019-01-02", periods=600)
        observations = pd.concat(
            [
                pd.DataFrame(
                    {
                        "sensor_id": sensor_id,
                        "observation_date": dates.strftime("%Y-%m-%d"),
                        "available_at": [f"{date.strftime('%Y-%m-%d')}T{hour:02d}:00:00+00:00" for date in dates],
                        "raw_value": [base + (index % modulus) for index in range(len(dates))],
                        "series_id": sensor_id,
                        "source_id": "OFFICIAL_FIXTURE",
                        "source_path_or_url": f"fixture://{sensor_id}",
                        "vintage": "fixture",
                    }
                )
                for sensor_id, base, modulus, hour in [
                    ("P3.4", 100.0, 17, 1),
                    ("P3.5", 200.0, 13, 2),
                    ("P3.6", 30.0, 7, 3),
                    ("P3.7", 110.0, 11, 4),
                    ("P4.2", 2.0, 5, 5),
                ]
            ],
            ignore_index=True,
        )

        rows = build_cross_asset_disorder_risks(observations)
        last = rows.iloc[-1]

        self.assertEqual("P3.10", last["sensor_id"])
        self.assertEqual("2021-04-20T05:00:00+00:00", last["available_at"])
        self.assertGreaterEqual(last["raw_value"], 0.0)
        self.assertLessEqual(last["raw_value"], 100.0)
        self.assertIsNotNone(last["value"])

    def test_taiex_breakout_failure_uses_only_prior_highs_and_current_close(self):
        dates = pd.bdate_range("2020-01-02", periods=320)
        close = [100.0] * len(dates)
        close[300] = 110.0
        close[304] = 90.0
        ohlc = pd.DataFrame(
            {
                "observation_date": dates,
                "open": close,
                "high": close,
                "low": close,
                "close": close,
            }
        )

        rows = build_taiex_p1_risks(ohlc, dates.strftime("%Y-%m-%d").tolist())
        last = rows[(rows["sensor_id"] == "P1.6") & (rows["observation_date"] == dates[304].strftime("%Y-%m-%d"))].iloc[0]

        self.assertEqual(1.0, last["raw_value"])
        self.assertIsNotNone(last["value"])

    def test_margin_cache_loader_retains_official_raw_date_and_next_session_timing(self):
        payload = json.dumps(
            {
                "stat": "OK",
                "tables": [
                    {
                        "fields": ["項目", "買進", "賣出", "現金(券)償還", "前日餘額", "今日餘額"],
                        "data": [["融資金額(仟元)", "1", "2", "3", "100", "101"]],
                    }
                ],
            },
            ensure_ascii=False,
        ).encode("utf-8")
        with TemporaryDirectory() as directory:
            cache = Path(directory)
            (cache / "20200102.json").write_bytes(payload)

            rows = load_twse_margin_cache(cache, ["2020-01-02", "2020-01-03"])

        self.assertEqual(["2020-01-02"], rows["observation_date"].tolist())
        self.assertEqual(["2020-01-03T09:00:00+08:00"], rows["available_at"].tolist())
        self.assertEqual([101.0], rows["raw_value"].tolist())

    def test_dgbas_cpi_ods_uses_general_index_and_next_session_after_release(self):
        content = b'''<?xml version="1.0" encoding="UTF-8"?>
        <office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
          xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
          xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">
          <office:body><office:spreadsheet><table:table table:name="CPI">
            <table:table-row><table:table-cell><text:p>Groups</text:p></table:table-cell><table:table-cell><text:p>Weight</text:p></table:table-cell><table:table-cell><text:p>Index of March 2022</text:p></table:table-cell></table:table-row>
            <table:table-row><table:table-cell><text:p>General Index</text:p></table:table-cell><table:table-cell><text:p>1,000.00</text:p></table:table-cell><table:table-cell><text:p>106.33</text:p></table:table-cell></table:table-row>
          </table:table></office:spreadsheet></office:body>
        </office:document-content>'''
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("content.xml", content)

        rows = parse_dgbas_cpi_ods(
            buffer.getvalue(),
            "2022-03-01",
            "2022-04-08",
            ["2022-04-08", "2022-04-11"],
        )

        self.assertEqual("P4.7", rows.iloc[0]["sensor_id"])
        self.assertEqual("2022-03-01", rows.iloc[0]["observation_date"])
        self.assertEqual("2022-04-11T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(106.33, rows.iloc[0]["raw_value"])

    def test_dgbas_manpower_ods_uses_target_month_unemployment_rate(self):
        content = b'''<?xml version="1.0" encoding="UTF-8"?>
        <office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
          xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
          xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">
          <office:body><office:spreadsheet><table:table table:name="Manpower">
            <table:table-row><table:table-cell><text:p>Year &amp; month</text:p></table:table-cell><table:table-cell><text:p>Labor force participation rate</text:p></table:table-cell><table:table-cell><text:p>Unemployment rate</text:p></table:table-cell></table:table-row>
            <table:table-row><table:table-cell><text:p>FEB.</text:p></table:table-cell><table:table-cell><text:p>58.75</text:p></table:table-cell><table:table-cell><text:p>3.95</text:p></table:table-cell></table:table-row>
          </table:table></office:spreadsheet></office:body>
        </office:document-content>'''
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("content.xml", content)

        rows = parse_dgbas_manpower_ods(
            buffer.getvalue(),
            "2017-02-01",
            "2017-03-22",
            ["2017-03-22", "2017-03-23"],
        )

        self.assertEqual("P6.4", rows.iloc[0]["sensor_id"])
        self.assertEqual("2017-03-23T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(3.95, rows.iloc[0]["raw_value"])

    def test_mof_exports_ods_uses_current_month_total_exports_and_release_timing(self):
        content = b'''<?xml version="1.0" encoding="UTF-8"?>
        <office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
          xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
          xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0">
          <office:body><office:spreadsheet><table:table table:name="Table 1">
            <table:table-row><table:table-cell><text:p>Year &amp; Month</text:p></table:table-cell><table:table-cell><text:p>Total Exports</text:p></table:table-cell></table:table-row>
            <table:table-row><table:table-cell><text:p>Aug.</text:p></table:table-cell><table:table-cell><text:p>40,334.6</text:p></table:table-cell><table:table-cell><text:p>2.0</text:p></table:table-cell></table:table-row>
          </table:table></office:spreadsheet></office:body>
        </office:document-content>'''
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("content.xml", content)

        rows = parse_mof_exports_ods(
            buffer.getvalue(), "2022-08-01", "2022-09-23", ["2022-09-23", "2022-09-26"]
        )

        self.assertEqual("P6.2", rows.iloc[0]["sensor_id"])
        self.assertEqual("2022-08-01", rows.iloc[0]["observation_date"])
        self.assertEqual("2022-09-26T09:00:00+08:00", rows.iloc[0]["available_at"])
        self.assertAlmostEqual(40334.6, rows.iloc[0]["raw_value"])

    def test_dgbas_earnings_html_uses_payroll_employment_and_regular_earnings(self):
        payload = b'''<html><body><p>At the end of April, the total payroll employees was 7,517 thousand.
        The average regular earnings was NT$ 39,826 in April.</p></body></html>'''

        rows = parse_dgbas_earnings_html(
            payload, "2017-04-01", "2017-05-10", ["2017-05-10", "2017-05-11"]
        )

        self.assertEqual(["P6.5_EMPLOYMENT", "P6.5_WAGE"], rows["sensor_id"].tolist())
        self.assertEqual([7517.0, 39826.0], rows["raw_value"].tolist())
        self.assertTrue((rows["available_at"] == "2017-05-11T09:00:00+08:00").all())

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

    def test_cpi_spread_uses_frozen_three_month_annualized_minus_twelve_month_inflation(self):
        dates = pd.date_range("2020-01-01", periods=37, freq="MS").strftime("%Y-%m-%d").tolist()
        base = pd.DataFrame(
            {
                "sensor_id": "P4.7",
                "observation_date": dates,
                "available_at": [f"{date}T09:00:00+08:00" for date in dates],
                "raw_value": [100.0 + float(index) for index in range(37)],
                "series_id": "DGBAS_CPI_GENERAL_INDEX",
                "source_id": "DGBAS_CPI_RELEASE_OFFICIAL",
                "source_path_or_url": "fixture://dgbas-cpi",
                "vintage": "public_final_monthly",
            }
        )

        risks = build_round2_sensor_risks(base)

        self.assertEqual(2, len(risks))
        self.assertEqual("ANNUALIZED_3M_CPI_INFLATION_MINUS_12M_CPI_INFLATION", risks.iloc[-1]["formula_id"])
        self.assertAlmostEqual(136.0, risks.iloc[-1]["raw_value"])

    def test_unemployment_stress_uses_frozen_level_and_three_month_change_formula(self):
        dates = pd.date_range("2020-01-01", periods=27, freq="MS").strftime("%Y-%m-%d").tolist()
        base = pd.DataFrame(
            {
                "sensor_id": "P6.4",
                "observation_date": dates,
                "available_at": [f"{date}T09:00:00+08:00" for date in dates],
                "raw_value": [3.0 + 0.01 * index for index in range(27)],
                "series_id": "DGBAS_UNEMPLOYMENT_RATE",
                "source_id": "DGBAS_MANPOWER_RELEASE_OFFICIAL",
                "source_path_or_url": "fixture://dgbas-manpower",
                "vintage": "public_final_monthly",
            }
        )

        risks = build_round2_sensor_risks(base)

        self.assertEqual(1, len(risks))
        self.assertEqual("0.60_UNEMPLOYMENT_RATE_0.40_DELTA3M", risks.iloc[-1]["formula_id"])
        self.assertAlmostEqual(3.26, risks.iloc[-1]["raw_value"])

    def test_exports_stress_uses_frozen_yoy_and_one_month_yoy_delta_formula(self):
        dates = pd.date_range("2018-01-01", periods=38, freq="MS").strftime("%Y-%m-%d").tolist()
        base = pd.DataFrame(
            {
                "sensor_id": "P6.2",
                "observation_date": dates,
                "available_at": [f"{date}T09:00:00+08:00" for date in dates],
                "raw_value": [100.0 + float(index * index) for index in range(38)],
                "series_id": "MOF_TOTAL_EXPORTS_NTD_MILLION",
                "source_id": "MOF_EXPORTS_MONTHLY_OFFICIAL",
                "source_path_or_url": "fixture://mof-exports",
                "vintage": "public_final_monthly",
            }
        )

        risks = build_round2_sensor_risks(base)

        self.assertEqual("NEG_0.60_EXPORT_YOY_0.40_DELTA1M_EXPORT_YOY", risks.iloc[-1]["formula_id"])
        self.assertGreaterEqual(risks.iloc[-1]["value"], 0.0)
        self.assertLessEqual(risks.iloc[-1]["value"], 100.0)

    def test_payroll_wage_risk_uses_only_cpi_available_by_each_earnings_release(self):
        dates = pd.date_range("2018-01-01", periods=39, freq="MS")
        earnings = pd.concat(
            [
                pd.DataFrame(
                    {
                        "sensor_id": sensor_id,
                        "observation_date": dates.strftime("%Y-%m-%d"),
                        "available_at": [f"{date.strftime('%Y-%m-%d')}T10:00:00+08:00" for date in dates],
                        "raw_value": [base + index for index in range(len(dates))],
                        "series_id": sensor_id,
                        "source_id": "DGBAS_EARNINGS_RELEASE_OFFICIAL",
                        "source_path_or_url": "fixture://earnings",
                        "vintage": "public_final_monthly",
                    }
                )
                for sensor_id, base in [("P6.5_EMPLOYMENT", 7500.0), ("P6.5_WAGE", 40000.0)]
            ],
            ignore_index=True,
        )
        cpi = pd.DataFrame(
            {
                "sensor_id": "P4.7",
                "observation_date": dates.strftime("%Y-%m-%d"),
                "available_at": [f"{date.strftime('%Y-%m-%d')}T09:00:00+08:00" for date in dates],
                "raw_value": [100.0 + 0.2 * index for index in range(len(dates))],
                "series_id": "DGBAS_CPI_GENERAL_INDEX",
                "source_id": "DGBAS_CPI_RELEASE_OFFICIAL",
                "source_path_or_url": "fixture://cpi",
                "vintage": "public_final_monthly",
            }
        )

        risks = build_payroll_wage_risks(pd.concat([earnings, cpi], ignore_index=True))

        self.assertEqual("P6.5", risks.iloc[-1]["sensor_id"])
        self.assertEqual("NEG_0.50_EMPLOYMENT_YOY_0.50_NOMINAL_REGULAR_WAGE_YOY_MINUS_CPI_YOY_ASOF", risks.iloc[-1]["formula_id"])
        self.assertEqual("2021-03-01T02:00:00+00:00", risks.iloc[-1]["available_at"])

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
