import csv
import importlib.util
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "CODE" / "research" / "simulate_job2_p5p7_redesign_availability.py"


def load_module():
    specification = importlib.util.spec_from_file_location("p5p7_availability", SCRIPT)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


class Job2P5P7RedesignAvailabilityTests(unittest.TestCase):
    def test_replaces_only_authorized_p5_p7_coverage_inside_valid_intervals(self):
        module = load_module()
        fields = ["decision_date", *[f"p{pool}_valid_weight_coverage" for pool in range(1, 8)]]
        rows = [
            {"decision_date": "2017-02-09", **{f"p{pool}_valid_weight_coverage": "0.5" for pool in range(1, 8)}},
            {"decision_date": "2017-02-10", **{f"p{pool}_valid_weight_coverage": "0.5" for pool in range(1, 8)}},
            {"decision_date": "2018-04-24", **{f"p{pool}_valid_weight_coverage": "0.5" for pool in range(1, 8)}},
            {"decision_date": "2024-07-12", **{f"p{pool}_valid_weight_coverage": "0.5" for pool in range(1, 8)}},
        ]
        with tempfile.TemporaryDirectory() as temporary:
            ledger = Path(temporary) / "ledger.csv"
            with ledger.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)

            coverage = module.build_coverage_rows(ledger)

        by_date = {(row["decision_date"], row["pool"]): row["valid_weight_coverage"] for row in coverage}
        self.assertEqual("0.5", by_date[("2017-02-09", "P1")])
        self.assertEqual("0", by_date[("2017-02-09", "P5")])
        self.assertEqual("0", by_date[("2017-02-09", "P7")])
        self.assertEqual("0.4", by_date[("2017-02-10", "P5")])
        self.assertEqual("0", by_date[("2017-02-10", "P7")])
        self.assertEqual("0.4", by_date[("2018-04-24", "P7")])
        self.assertEqual("0", by_date[("2024-07-12", "P7")])


if __name__ == "__main__":
    unittest.main()
