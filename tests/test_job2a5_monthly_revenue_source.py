import tempfile
import unittest
from pathlib import Path


class Job2A5MonthlyRevenueSourceTests(unittest.TestCase):
    def test_parser_reads_mops_archive_table_and_normalizes_roc_month(self):
        from CODE.research.materialize_job2a5_monthly_revenue import parse_monthly_revenue_html

        payload = """
        <table><tr><th>資料年月</th><th>公司代號</th><th>公司名稱</th><th>營業收入-去年同月增減(%)</th></tr>
        <tr><td>10601</td><td>1101</td><td>台泥</td><td>5.2</td></tr></table>
        """.encode("big5")

        rows = parse_monthly_revenue_html(payload, "sii", "0")

        self.assertEqual(1, len(rows))
        self.assertEqual("2017-01", rows[0]["revenue_month"])
        self.assertEqual("1101", rows[0]["company_code"])
        self.assertEqual(5.2, rows[0]["revenue_yoy_pct"])

    def test_materializer_accepts_2017_legacy_directory_and_keeps_market_class_identity(self):
        from CODE.research.materialize_job2a5_monthly_revenue import materialize_monthly_revenue

        payload = (
            "<table><tr><th>資料年月</th><th>公司代號</th><th>公司名稱</th>"
            "<th>營業收入-去年同月增減(%)</th></tr>"
            "<tr><td>10601</td><td>1101</td><td>台泥</td><td>5.2</td></tr></table>"
        ).encode("big5")
        with tempfile.TemporaryDirectory() as directory:
            raw_root = Path(directory) / "raw"
            legacy = raw_root / "2017"
            legacy.mkdir(parents=True)
            for month in range(1, 13):
                for market in ("sii", "otc"):
                    for company_class in ("0", "1"):
                        (legacy / f"106_{month}_{market}_{company_class}.html").write_bytes(payload)

            rows, manifest = materialize_monthly_revenue(raw_root, 2017, 2017)

        self.assertEqual(48, len(rows))
        self.assertEqual(48, len(manifest))
        self.assertEqual(
            {("sii", "0", "1101"), ("sii", "1", "1101"), ("otc", "0", "1101"), ("otc", "1", "1101")},
            {(row["market"], row["company_class"], row["company_code"]) for row in rows},
        )


if __name__ == "__main__":
    unittest.main()
