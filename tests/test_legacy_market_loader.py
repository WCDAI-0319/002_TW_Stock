import io
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory

from CODE.research.legacy_market_loader import load_nested_yearly_market_csv


class LegacyMarketLoaderTests(unittest.TestCase):
    def test_loads_a_yearly_csv_from_a_read_only_nested_archive(self):
        with TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            inner = io.BytesIO()
            with zipfile.ZipFile(inner, "w") as archive:
                archive.writestr("yearly_2017.csv", "date,code,name,volume,open,high,low,close\n20170103,2330,TSMC,10,100,101,99,100\n")
            outer_path = root / "market.zip"
            with zipfile.ZipFile(outer_path, "w") as archive:
                archive.writestr("anchor/input/yearly_2017.zip", inner.getvalue())

            result = load_nested_yearly_market_csv(outer_path, 2017)

            self.assertEqual(["date", "code", "name", "volume", "open", "high", "low", "close"], result.columns.tolist())
            self.assertEqual("2017-01-03", result.loc[0, "date"])
            self.assertEqual("2330", result.loc[0, "code"])
            self.assertEqual(100.0, result.loc[0, "close"])

    def test_rejects_a_missing_year_member(self):
        with TemporaryDirectory() as temporary_directory:
            outer_path = Path(temporary_directory) / "market.zip"
            with zipfile.ZipFile(outer_path, "w") as archive:
                archive.writestr("anchor/input/yearly_2018.zip", b"placeholder")
            with self.assertRaisesRegex(ValueError, "2017"):
                load_nested_yearly_market_csv(outer_path, 2017)


if __name__ == "__main__":
    unittest.main()
