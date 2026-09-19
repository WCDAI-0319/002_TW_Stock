"""Build the availability-only Candidate-B coverage input for P5/P7 redesign.

This module deliberately does not calculate pool risk, G state, trust, or a
formal ledger. It replaces only P5/P7 coverage with the documented candidate
valid intervals so the existing formal-readiness evaluator can assess shape.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path


P5_REVENUE_VALID_FROM = "2017-02-10"
P5_REVENUE_COVERAGE = 0.4  # 4.8 / 12.0
P7_MARGIN_VALID_FROM = "2018-04-24"
P7_MARGIN_VALID_TO = "2024-07-11"
P7_MARGIN_COVERAGE = 0.4  # 3.2 / 8.0
POOLS = tuple(f"P{number}" for number in range(1, 8))


def build_coverage_rows(ledger_path: Path) -> list[dict[str, str]]:
    """Return per-date coverage with only P5/P7 candidate substitutions."""
    with ledger_path.open(encoding="utf-8", newline="") as handle:
        ledger_rows = list(csv.DictReader(handle))
    if not ledger_rows:
        raise ValueError("daily ledger is empty")

    coverage_rows: list[dict[str, str]] = []
    for ledger_row in ledger_rows:
        decision_date = ledger_row["decision_date"]
        for pool in POOLS:
            if pool == "P5":
                coverage = P5_REVENUE_COVERAGE if decision_date >= P5_REVENUE_VALID_FROM else 0.0
            elif pool == "P7":
                coverage = (
                    P7_MARGIN_COVERAGE
                    if P7_MARGIN_VALID_FROM <= decision_date <= P7_MARGIN_VALID_TO
                    else 0.0
                )
            else:
                coverage = float(ledger_row[f"{pool.lower()}_valid_weight_coverage"])
            coverage_rows.append(
                {
                    "decision_date": decision_date,
                    "pool": pool,
                    "valid_weight_coverage": f"{coverage:.12g}",
                    "year": decision_date[:4],
                }
            )
    return coverage_rows


def write_coverage_rows(rows: list[dict[str, str]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["decision_date", "pool", "valid_weight_coverage", "year"])
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-ledger", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    write_coverage_rows(build_coverage_rows(arguments.daily_ledger), arguments.output)


if __name__ == "__main__":
    main()
