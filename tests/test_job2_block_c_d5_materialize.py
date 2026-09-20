import unittest

from CODE.research.materialize_job2_block_c_d5 import parse_mi_index_html


HTML = """<html><body>
<table><tr><th>漲跌證券數合計</th></tr><tr><th>類型</th><th>整體市場</th><th>股票</th></tr>
<tr><td>上漲(漲停)</td><td>10</td><td>4(1)</td></tr><tr><td>下跌(跌停)</td><td>9</td><td>3(1)</td></tr><tr><td>持平</td><td>2</td><td>1</td></tr></table>
<table><tr><th>每日收盤行情</th></tr><tr><th>證券代號</th><th>證券名稱</th><th>成交股數</th><th>成交筆數</th><th>成交金額</th><th>開盤價</th><th>最高價</th><th>最低價</th><th>收盤價</th><th>漲跌(+/-)</th><th>漲跌價差</th></tr>
<tr><td>0050</td><td>元大台灣50</td><td>100</td><td>1</td><td>1000</td><td>10</td><td>12</td><td>9</td><td>11</td><td>+</td><td>1</td></tr>
<tr><td>2330</td><td>台積電</td><td>200</td><td>1</td><td>2000</td><td>20</td><td>22</td><td>19</td><td>21</td><td>-</td><td>1</td></tr>
<tr><td>9999</td><td>平盤</td><td>50</td><td>1</td><td>500</td><td>5</td><td>5</td><td>5</td><td>5</td><td>=</td><td>0</td></tr></table></body></html>""".encode()


class D5MaterializerTests(unittest.TestCase):
    def test_extracts_official_ohlc_breadth_and_directional_volume(self):
        row = parse_mi_index_html(HTML, "2017-01-03")
        self.assertEqual(11.0, row["tw50_close"])
        self.assertEqual((4, 3, 1), (row["advancers"], row["decliners"], row["unchanged"]))
        self.assertEqual(100.0, row["up_volume"])
        self.assertEqual(200.0, row["down_volume"])
        self.assertEqual(350.0, row["total_valid_volume"])

    def test_preserves_an_official_no_0050_day_as_an_explicit_gap(self):
        row = parse_mi_index_html(HTML.replace(b"<td>0050</td>", b"<td>9998</td>"), "2025-06-11")
        self.assertIsNone(row["tw50_close"])
        self.assertEqual("SOURCE_GAP_0050_UNAVAILABLE", row["tw50_status"])


if __name__ == "__main__":
    unittest.main()
