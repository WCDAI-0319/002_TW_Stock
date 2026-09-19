"""Evaluate the user-selected JOB2A2 Candidate B G-release predicate."""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


POOL_BUDGETS = {"P1": 25.0, "P2": 15.0, "P3": 20.0, "P4": 12.0, "P5": 12.0, "P6": 8.0, "P7": 8.0}
REQUIRED_POOLS = tuple(POOL_BUDGETS)


def read_coverage(path: Path) -> dict[str, dict[str, float]]:
    by_date: dict[str, dict[str, float]] = defaultdict(dict)
    with path.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            pool = row["pool"]
            if pool not in POOL_BUDGETS:
                continue
            by_date[row["decision_date"]][pool] = float(row["valid_weight_coverage"])
    if not by_date:
        raise ValueError("coverage input has no recognized pool rows")
    return dict(by_date)


def row_evaluation(decision_date: str, coverage: dict[str, float]) -> dict[str, object]:
    missing = [pool for pool in REQUIRED_POOLS if pool not in coverage]
    global_coverage = sum(POOL_BUDGETS[pool] * coverage.get(pool, 0.0) for pool in REQUIRED_POOLS) / 100.0
    failures: list[str] = []
    if missing:
        failures.append("MISSING_POOL_DATA:" + ",".join(missing))
    if coverage.get("P1", 0.0) < 0.4:
        failures.append("P1_LT_40")
    for pool in ("P2", "P3", "P4"):
        if coverage.get(pool, 0.0) < 0.6:
            failures.append(f"{pool}_LT_60")
    if coverage.get("P6", 0.0) < 0.4:
        failures.append("P6_LT_40")
    if global_coverage < 0.4:
        failures.append("GLOBAL_LT_40")
    return {
        "decision_date": decision_date,
        **{f"{pool}_coverage": f"{coverage.get(pool, 0.0):.12g}" for pool in REQUIRED_POOLS},
        "global_coverage": f"{global_coverage:.12g}",
        "row_ready": "YES" if not failures else "NO",
        "row_failures": ";".join(failures),
    }


def longest_ready_run(rows: list[dict[str, object]]) -> int:
    longest = 0
    current = 0
    for row in rows:
        if row["row_ready"] == "YES":
            current += 1
            longest = max(longest, current)
        else:
            current = 0
    return longest


def year_evaluations(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    by_year: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in rows:
        by_year[str(row["decision_date"])[:4]].append(row)
    output: list[dict[str, object]] = []
    for year, year_rows in sorted(by_year.items()):
        row_count = len(year_rows)
        p5_40 = sum(float(row["P5_coverage"]) >= 0.4 for row in year_rows)
        p7_40 = sum(float(row["P7_coverage"]) >= 0.4 for row in year_rows)
        p5_ok = p5_40 / row_count >= 0.6
        p7_ok = p7_40 / row_count >= 0.6
        output.append(
            {
                "year": year,
                "decision_dates": row_count,
                "row_b_ready_count": sum(row["row_ready"] == "YES" for row in year_rows),
                "p5_40pct_rows": p5_40,
                "p7_40pct_rows": p7_40,
                "p5_breadth_pass": "YES" if p5_ok else "NO",
                "p7_breadth_pass": "YES" if p7_ok else "NO",
                "complete_year_release": "YES" if p5_ok and p7_ok else "NO",
            }
        )
    return output


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--coverage", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    rows = [row_evaluation(date, coverage) for date, coverage in sorted(read_coverage(args.coverage).items())]
    years = year_evaluations(rows)
    complete_year_blockers = [
        blocker
        for blocker, passed in (
            ("P5_YEAR_BREADTH", all(row["p5_breadth_pass"] == "YES" for row in years)),
            ("P7_YEAR_BREADTH", all(row["p7_breadth_pass"] == "YES" for row in years)),
        )
        if not passed
    ]
    interval_252_exists = longest_ready_run(rows) >= 252
    complete_year_release_exists = any(row["complete_year_release"] == "YES" for row in years)
    formal_release = interval_252_exists and complete_year_release_exists
    summary = {
        "predicate": "JOB2A2_CANDIDATE_B_BALANCED_ENGINE_ALIGNED",
        "decision_dates": len(rows),
        "row_ready_count": sum(row["row_ready"] == "YES" for row in rows),
        "longest_contiguous_row_ready": longest_ready_run(rows),
        "interval_252_exists": interval_252_exists,
        "complete_year_release_exists": complete_year_release_exists,
        "complete_year_blockers": complete_year_blockers,
        "formal_release": formal_release,
        "formal_release_reason": "RELEASED" if formal_release else "P5_P7_COMPLETE_YEAR_BREADTH_REQUIRED",
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.output_dir / "candidate_b_row_readiness.csv", rows)
    write_csv(args.output_dir / "candidate_b_year_readiness.csv", years)
    (args.output_dir / "candidate_b_readiness.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
