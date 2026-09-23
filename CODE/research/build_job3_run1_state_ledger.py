"""Recover the decision-time Run One state needed by R4/R5 without inventing labels."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


KEY = ["lane", "tier", "selector_id", "signal_date", "code", "entry_date", "exit_date"]
RECOVERED_STATES = {"STRONG_IGNITION", "WEAK_IGNITION", "BALANCED_ADDON"}


def _normalise(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.copy()
    for column in ("signal_date", "entry_date", "exit_date"):
        result[column] = pd.to_datetime(result[column], errors="raise")
    result["code"] = result.code.astype(str).str.zfill(4)
    return result


def _prior_state_counts(rows: pd.DataFrame, sessions: pd.DatetimeIndex) -> pd.Series:
    positions = {date: position for position, date in enumerate(sessions)}
    counts = pd.Series(0, index=rows.index, dtype="int64")
    eligible = rows.lane.eq("MONSTER50") & rows.run_one_state.isin(["WEAK_IGNITION", "BALANCED_ADDON"])
    for _, group in rows.loc[eligible].sort_values(["code", "run_one_state", "signal_date"]).groupby(["code", "run_one_state"], sort=False):
        prior_positions: list[int] = []
        for index, row in group.iterrows():
            position = positions.get(row.signal_date)
            if position is None:
                raise ValueError(f"signal date absent from G decision calendar: {row.signal_date.date()}")
            prior_positions = [value for value in prior_positions if 0 < position - value <= 10]
            counts.loc[index] = len(prior_positions)
            prior_positions.append(position)
    return counts


def attach_run_one_states(base: pd.DataFrame, recovered_states: pd.DataFrame, sessions: pd.DatetimeIndex) -> pd.DataFrame:
    """Attach exact recovered state, leaving every unsupported identity explicitly unmapped."""
    base = _normalise(base).reset_index(names="_carrier_row")
    recovered = _normalise(recovered_states)
    state_columns = KEY + [column for column in ("entry_tier", "state_source") if column in recovered]
    recovered = recovered[state_columns].drop_duplicates(KEY, keep="first")
    output = base.merge(recovered, on=KEY, how="left", validate="one_to_one")
    output["run_one_state"] = "OTHER_UNMAPPED"
    supported = output.lane.eq("MONSTER50") & output.entry_tier.isin(RECOVERED_STATES)
    output.loc[supported, "run_one_state"] = output.loc[supported, "entry_tier"]
    output["run_one_state_source"] = output.get("state_source", pd.Series(pd.NA, index=output.index)).fillna("NO_RECOVERED_CURRENT_STATE")
    output["state_available_at"] = output.signal_date.dt.strftime("%Y-%m-%d") + "_AFTER_CLOSE_FOR_T_PLUS_1"
    output["prior_same_code_state_10_sessions"] = _prior_state_counts(output, sessions)
    output["d69_block"] = (
        (output.run_one_state.eq("WEAK_IGNITION") & output.prior_same_code_state_10_sessions.ge(3))
        | (output.run_one_state.eq("BALANCED_ADDON") & output.prior_same_code_state_10_sessions.ge(2))
    )
    output["d72_weak_repeat_pressure"] = output.run_one_state.eq("WEAK_IGNITION") & output.prior_same_code_state_10_sessions.ge(1)
    return output.sort_values("_carrier_row").drop(columns=["_carrier_row"])


def apply_d69_permission(rows: pd.DataFrame) -> pd.DataFrame:
    """Remove only the explicit D69 weak/addon repeated-entry blocks."""
    if "d69_block" not in rows:
        raise ValueError("state ledger missing d69_block")
    return rows.loc[~rows.d69_block.astype(bool)].copy()


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run(base_path: Path, states_path: Path, g_ledger_path: Path, output_path: Path, summary_path: Path, d69_permitted_output: Path | None = None) -> dict[str, object]:
    base = pd.read_csv(base_path, low_memory=False)
    states = pd.read_csv(states_path, low_memory=False)
    g = pd.read_csv(g_ledger_path, usecols=["decision_date"])
    sessions = pd.DatetimeIndex(pd.to_datetime(g.decision_date, errors="raise").sort_values().unique())
    output = attach_run_one_states(base, states, sessions)
    if output[["signal_date", "entry_date", "exit_date"]].stack().max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 input detected")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False, compression="gzip")
    if d69_permitted_output is not None:
        d69_permitted_output.parent.mkdir(parents=True, exist_ok=True)
        apply_d69_permission(output).to_csv(d69_permitted_output, index=False, compression="gzip")
    state_counts = output.run_one_state.value_counts().to_dict()
    result = {
        "basis": "JOB3_R4_R5_RUN_ONE_STATE_RECOVERY__DECISION_TIME_ONLY__NON_FORMAL__NOT_PIT_CERTIFICATION__NOT_PERFORMANCE",
        "uses_2026_outcomes": False,
        "carrier_identities": int(len(output)),
        "state_counts": {str(key): int(value) for key, value in state_counts.items()},
        "d69_blocked": int(output.d69_block.sum()),
        "d72_weak_repeat_pressure": int(output.d72_weak_repeat_pressure.sum()),
        "source_sha256": {"carrier": _sha256(base_path), "recovered_state": _sha256(states_path), "g_ledger": _sha256(g_ledger_path)},
    }
    summary_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", type=Path, required=True)
    parser.add_argument("--states", type=Path, required=True)
    parser.add_argument("--g-ledger", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--summary", type=Path, required=True)
    parser.add_argument("--d69-permitted-output", type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.base, args.states, args.g_ledger, args.output, args.summary, args.d69_permitted_output), indent=2))
