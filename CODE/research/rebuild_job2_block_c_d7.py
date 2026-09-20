"""Rebuild the frozen Crash D7 state from a materialized D5 feature table."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path


REQUIRED = ("tw50_ret_1d", "tw50_ret_2d", "tw50_ret_3d", "tw50_vol20", "tw50_close_location", "advancer_ratio", "decliner_ratio", "up_volume_ratio", "down_volume_ratio")


def _float(value: str) -> float | None:
    return float(value) if value not in {"", None} else None


def _stage(value: float) -> str:
    if value < .45: return "NORMAL"
    if value < .55: return "LOCAL_SHOCK"
    if value < .65: return "BROAD_STRESS"
    if value < .75: return "EARLY_SYSTEMIC"
    if value < .85: return "CASCADE"
    return "CAPITULATION"


def rebuild_row(row: dict[str, str]) -> dict[str, str]:
    values = {field: _float(row[field]) for field in REQUIRED}
    missing = [field for field, value in values.items() if value is None]
    if missing:
        return {"date": row["date"], "crash_pressure": "", "recovery_pressure": "", "stage": "SOURCE_OR_WARMUP_MISSING", "candidate_permission": "0.00", "rcr": "", "recovery_confirmed": "False", "input_status": "MISSING:" + ";".join(missing)}
    ret1, ret2, ret3, vol = (values[name] for name in ("tw50_ret_1d", "tw50_ret_2d", "tw50_ret_3d", "tw50_vol20"))
    if vol <= 0:
        return {"date": row["date"], "crash_pressure": "", "recovery_pressure": "", "stage": "SOURCE_OR_WARMUP_MISSING", "candidate_permission": "0.00", "rcr": "", "recovery_confirmed": "False", "input_status": "MISSING:NONPOSITIVE_VOL20"}
    shock = min(max(max(-ret1 / vol, -ret2 / (math.sqrt(2) * vol), -ret3 / (math.sqrt(3) * vol), 0) / 3, 0), 1)
    recovery_impulse = min(max(max(ret1 / vol, 0) / 3, 0), 1)
    crash = min(max(.40 * shock + .30 * max(values["decliner_ratio"] - values["advancer_ratio"], 0) + .20 * values["down_volume_ratio"] + .10 * (1 - values["tw50_close_location"]), 0), 1)
    recovery = min(max(.35 * recovery_impulse + .25 * values["advancer_ratio"] + .20 * values["up_volume_ratio"] + .20 * values["tw50_close_location"], 0), 1)
    stage = _stage(crash)
    permission = {"NORMAL": 1.00, "LOCAL_SHOCK": 1.00, "BROAD_STRESS": 1.00, "EARLY_SYSTEMIC": .75, "CASCADE": .50, "CAPITULATION": .50}[stage]
    return {"date": row["date"], "crash_pressure": f"{crash:.12f}", "recovery_pressure": f"{recovery:.12f}", "stage": stage, "candidate_permission": f"{permission:.2f}", "rcr": "", "recovery_confirmed": "False", "input_status": "OK"}


def rebuild(input_path: Path, output_dir: Path) -> dict[str, object]:
    with input_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    rebuilt = [rebuild_row(row) for row in rows]
    output_dir.mkdir(parents=True, exist_ok=True)
    output = output_dir / "d7_stage_2017_2025.csv"
    fields = list(rebuilt[0])
    with output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(rebuilt)
    summary = {"input": input_path.as_posix(), "input_sha256": hashlib.sha256(input_path.read_bytes()).hexdigest(), "output_sha256": hashlib.sha256(output.read_bytes()).hexdigest(), "row_count": len(rebuilt), "stage_counts": dict(Counter(row["stage"] for row in rebuilt)), "formal_use": "PROHIBITED_PENDING_D5_SOURCE_PIT_GATE"}
    (output_dir / "d7_rebuild_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--input", type=Path, required=True); parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args(); print(json.dumps(rebuild(args.input, args.output_dir), indent=2))
