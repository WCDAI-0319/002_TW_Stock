"""Materialize the authorized P5R.1 and P7R.1 decision-time risk inputs.

The module consumes only retained source-derived inputs. It contains no
strategy labels, performance inputs, or G-state threshold logic.
"""

from __future__ import annotations

import argparse
import csv
from datetime import date
from pathlib import Path

from CODE.tw_g.engine import rolling_pit_percentile


def _release_date(revenue_month: str) -> date:
    year, month = (int(part) for part in revenue_month.split("-"))
    return date(year + 1, 1, 10) if month == 12 else date(year, month + 1, 10)


def p5_release_held_risks(
    decision_dates: list[str], monthly_rows: list[dict[str, str]]
) -> list[dict[str, object]]:
    """Hold each monthly deterioration breadth after M+1/10 close.

    The first decision date strictly after the release date is eligible. This
    avoids using a same-day after-close publication at that day's open.
    """
    releases = sorted(
        (
            _release_date(row["revenue_month"]),
            100.0 * (1.0 - float(row["positive_yoy_share"])),
            row["revenue_month"],
        )
        for row in monthly_rows
    )
    output: list[dict[str, object]] = []
    current: tuple[date, float, str] | None = None
    release_index = 0
    for decision_date in sorted(decision_dates):
        decision = date.fromisoformat(decision_date)
        while release_index < len(releases) and releases[release_index][0] < decision:
            current = releases[release_index]
            release_index += 1
        if current is not None:
            output.append(
                {
                    "decision_date": decision_date,
                    "sensor_id": "P5R.1",
                    "risk": current[1],
                    "source_period": current[2],
                    "available_at_rule": "M+1/10_AFTER_CLOSE_THEN_NEXT_TW_OPEN",
                }
            )
    return output


def p7_margin_level_risks(observations: list[dict[str, str]]) -> list[dict[str, object]]:
    """Convert retained MI_MARGN balance levels to an expanding PIT percentile."""
    ordered = sorted(observations, key=lambda row: row["available_at"])
    values: list[float] = []
    output: list[dict[str, object]] = []
    for observation in ordered:
        raw_value = float(observation["raw_value"])
        values.append(raw_value)
        percentile = rolling_pit_percentile(values, "daily")
        if percentile.percentile is not None:
            output.append(
                {
                    "decision_date": observation["available_at"][:10],
                    "sensor_id": "P7R.1",
                    "risk": percentile.percentile,
                    "source_period": observation["observation_date"] if "observation_date" in observation else observation["available_at"],
                    "available_at_rule": "NEXT_TW_TRADABLE_SESSION_AFTER_OBSERVATION",
                }
            )
    return output


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def _write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        raise ValueError(f"cannot write empty risk evidence: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--daily-ledger", type=Path, required=True)
    parser.add_argument("--p5-monthly", type=Path, required=True)
    parser.add_argument("--sensor-observations", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    dates = [row["decision_date"] for row in _read_csv(args.daily_ledger)]
    p5 = p5_release_held_risks(dates, _read_csv(args.p5_monthly))
    p2_5 = [row for row in _read_csv(args.sensor_observations) if row["sensor_id"] == "P2.5"]
    p7 = p7_margin_level_risks(p2_5)
    _write_csv(args.output_dir / "p5r1_risk_observations.csv", p5)
    _write_csv(args.output_dir / "p7r1_risk_observations.csv", p7)


if __name__ == "__main__":
    main()
