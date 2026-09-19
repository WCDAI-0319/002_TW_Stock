import csv
import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "CODE" / "research" / "evaluate_job2a4_formal_g_readiness.py"


class Job2A4FormalGReadinessTests(unittest.TestCase):
    def test_candidate_b_requires_every_row_and_p5_p7_year_breadth(self):
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            coverage = temporary_path / "coverage.csv"
            fields = ["decision_date", "pool", "valid_weight_coverage", "year"]
            rows = []
            row_one = {"P1": 0.5, "P2": 0.6, "P3": 0.6, "P4": 0.6, "P5": 0.0, "P6": 0.4, "P7": 0.0}
            row_two = {**row_one, "P2": 0.59}
            for decision_date, values in (("2022-01-03", row_one), ("2022-01-04", row_two)):
                rows.extend(
                    {"decision_date": decision_date, "pool": pool, "valid_weight_coverage": value, "year": "2022"}
                    for pool, value in values.items()
                )
            with coverage.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)

            output = temporary_path / "output"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--coverage", str(coverage), "--output-dir", str(output)],
                capture_output=True,
                text=True,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            summary = json.loads((output / "candidate_b_readiness.json").read_text(encoding="utf-8"))
            self.assertEqual(1, summary["row_ready_count"])
            self.assertEqual(1, summary["longest_contiguous_row_ready"])
            self.assertFalse(summary["interval_252_exists"])
            self.assertFalse(summary["complete_year_release_exists"])
            self.assertEqual(["P5_YEAR_BREADTH", "P7_YEAR_BREADTH"], summary["complete_year_blockers"])

    def test_candidate_b_releases_when_interval_and_complete_year_breadth_pass(self):
        with tempfile.TemporaryDirectory() as temporary:
            temporary_path = Path(temporary)
            coverage = temporary_path / "coverage.csv"
            fields = ["decision_date", "pool", "valid_weight_coverage", "year"]
            values = {"P1": 0.5, "P2": 0.6, "P3": 0.6, "P4": 0.6, "P5": 0.4, "P6": 0.4, "P7": 0.4}
            dates = []
            current = dt.date(2023, 1, 2)
            while len(dates) < 252:
                if current.weekday() < 5:
                    dates.append(current)
                current += dt.timedelta(days=1)
            rows = [
                {"decision_date": date.isoformat(), "pool": pool, "valid_weight_coverage": value, "year": "2023"}
                for date in dates
                for pool, value in values.items()
            ]
            with coverage.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)

            output = temporary_path / "output"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--coverage", str(coverage), "--output-dir", str(output)],
                capture_output=True,
                text=True,
            )

            self.assertEqual(0, result.returncode, result.stderr)
            summary = json.loads((output / "candidate_b_readiness.json").read_text(encoding="utf-8"))
            self.assertTrue(summary["interval_252_exists"])
            self.assertTrue(summary["complete_year_release_exists"])
            self.assertTrue(summary["formal_release"])
            self.assertEqual([], summary["complete_year_blockers"])


if __name__ == "__main__":
    unittest.main()
