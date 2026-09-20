"""Recover only reproducible D79 state from Run One generator evidence.

The D31/D32 labels are explicitly retained as non-formal research evidence.
This module preserves that boundary and leaves the D72 closed-loss state unknown
when the frozen Job1 ledger does not provide D65 base-route cashflows.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


RAPID_STRONG_SELECTOR = "REFINE_S_R0.450_V2.500_D36_ON"
RAPID_WEAK_SELECTOR = "REFINE_W_V2.100_R0.750_D36_ON"
RAPID_SELECTOR_STREAM_ALIAS = {"W_V2.100_R0.750_D36_ON": RAPID_WEAK_SELECTOR}
M50_TIER_MAP = {
    "STRONG_RESEARCH": "STRONG_IGNITION",
    "STRONG_BROAD": "STRONG_IGNITION",
    "STRONG_CORE": "STRONG_IGNITION",
    "WEAK_RESEARCH": "WEAK_IGNITION",
    "WEAK_BROAD": "WEAK_IGNITION",
    "WEAK_CORE": "WEAK_IGNITION",
}


def _normalized(frame: pd.DataFrame) -> pd.DataFrame:
    out = frame.copy()
    for column in ["signal_date", "entry_date", "exit_date", "date"]:
        if column in out:
            out[column] = pd.to_datetime(out[column], errors="raise")
    if "code" in out:
        out["code"] = out["code"].astype(str).str.zfill(4)
    return out


def _rapid_high_alias_complete(frozen: pd.DataFrame, rapid_stream: pd.DataFrame) -> bool:
    """Allow the historical High selector alias only as a complete set mapping."""
    frozen_high = frozen[
        frozen.lane.eq("RAPID20")
        & frozen.selector_id.eq("W_V2.100_R0.750_D36_ON")
    ][["signal_date", "code"]].drop_duplicates()
    stream_high = rapid_stream[
        rapid_stream.selector.eq(RAPID_WEAK_SELECTOR)
    ][["date", "code"]].drop_duplicates()
    if frozen_high.empty:
        return False
    frozen_keys = set(map(tuple, frozen_high.to_numpy()))
    stream_keys = set(map(tuple, stream_high.to_numpy()))
    return frozen_keys.issubset(stream_keys)


def recover_states(frozen: pd.DataFrame, d31_candidates: pd.DataFrame, rapid_stream: pd.DataFrame) -> pd.DataFrame:
    """Return a state panel without inventing labels or post-hoc memory fields."""
    frozen = _normalized(frozen)
    d31_candidates = _normalized(d31_candidates)
    rapid_stream = _normalized(rapid_stream)
    if frozen.signal_date.dt.year.gt(2025).any():
        raise ValueError("2026 strategy outcomes are sealed")
    out = frozen.copy().reset_index(names="frozen_row")
    out["entry_tier"] = pd.NA
    out["entry_strength"] = pd.NA
    out["state_resolution"] = "UNRESOLVED"
    out["state_source"] = ""

    # D31 reconstruction is usable only when its own source records attest
    # decision-time construction.  Its label remains NON_FORMAL.
    d31 = d31_candidates.copy()
    if "decision_time_only" in d31:
        d31 = d31[d31["decision_time_only"].astype(bool)].copy()
    d31["recovered_tier"] = d31["entry_tier"].map(M50_TIER_MAP)
    d31 = d31.dropna(subset=["recovered_tier"]).sort_values("recovered_tier")
    d31 = d31.drop_duplicates(["date", "code"], keep="first")
    m50 = out.lane.eq("MONSTER50")
    out = out.merge(
        d31[["date", "code", "recovered_tier"]],
        left_on=["signal_date", "code"],
        right_on=["date", "code"],
        how="left",
        validate="many_to_one",
    )
    m50_recovered = m50 & out.recovered_tier.notna()
    out.loc[m50_recovered, "entry_tier"] = out.loc[m50_recovered, "recovered_tier"]
    out.loc[m50_recovered, "state_source"] = "RUN_ONE_D31_D36_GENERATOR_RECOVERY"

    # A D32 selector label is accepted only when the selector/date/code is
    # present in its durable stream.  Radar has no D32 strength label.
    rapid_keys = rapid_stream[["selector", "date", "code"]].drop_duplicates()
    out["stream_selector"] = out["selector_id"]
    if _rapid_high_alias_complete(frozen, rapid_stream):
        out["stream_selector"] = out["stream_selector"].replace(RAPID_SELECTOR_STREAM_ALIAS)
    out = out.merge(
        rapid_keys.assign(rapid_stream_confirmed=True),
        left_on=["stream_selector", "signal_date", "code"],
        right_on=["selector", "date", "code"],
        how="left",
        validate="many_to_one",
    )
    rapid_strong = out.lane.eq("RAPID20") & out.rapid_stream_confirmed.fillna(False) & out.selector_id.eq(RAPID_STRONG_SELECTOR)
    rapid_weak = out.lane.eq("RAPID20") & out.rapid_stream_confirmed.fillna(False) & out.stream_selector.eq(RAPID_WEAK_SELECTOR)
    out.loc[rapid_strong, "entry_tier"] = "STRONG_IGNITION"
    out.loc[rapid_weak, "entry_tier"] = "WEAK_IGNITION"
    out.loc[rapid_strong | rapid_weak, "state_source"] = "RUN_ONE_D32_D36_SELECTOR_GENERATOR_RECOVERY"

    resolved = out.entry_tier.notna()
    out.loc[resolved, "entry_strength"] = out.loc[resolved, "entry_tier"].str.contains("STRONG", na=False).map({True: "strong", False: "weak"})
    out.loc[resolved, "state_resolution"] = "RECOVERED_NON_FORMAL"
    out["prior_same_key_count_10d"] = _prior_same_key_count(out)
    # Exact D72 requires D65 base-overlay returns/exit dates.  The frozen
    # retained-policy ledger has a different replay contract, so fail closed.
    out["prior_closed_code_losses_60d"] = pd.Series(pd.NA, index=out.index, dtype="Int64")
    out["available_at"] = out.signal_date.dt.strftime("%Y-%m-%d") + "_AFTER_CLOSE_FOR_T_PLUS_1"
    out["pit_status"] = "PIT_UNVERIFIED"
    out["allocation_evaluable"] = False
    return out.drop(columns=[column for column in ["date_x", "recovered_tier", "selector", "date_y", "rapid_stream_confirmed", "stream_selector"] if column in out], errors="ignore").sort_values("frozen_row").reset_index(drop=True)


def _prior_same_key_count(rows: pd.DataFrame) -> pd.Series:
    counts = pd.Series(pd.NA, index=rows.index, dtype="Int64")
    memory: dict[tuple[str, str, str], list[pd.Timestamp]] = {}
    eligible = rows.lane.eq("MONSTER50") & rows.entry_tier.isin(["WEAK_IGNITION", "BALANCED_ADDON"])
    for index, row in rows.sort_values(["entry_date", "code", "frozen_row"]).iterrows():
        if not eligible.loc[index]:
            continue
        key = (str(row.code).zfill(4), str(row.lane), str(row.entry_tier))
        prior = [date for date in memory.get(key, []) if 0 <= (row.entry_date - date).days <= 10]
        counts.loc[index] = len(prior)
        memory.setdefault(key, []).append(row.entry_date)
    return counts


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def run(frozen_path: Path, d31_path: Path, rapid_path: Path, output_dir: Path) -> dict[str, object]:
    frozen = pd.read_csv(frozen_path, dtype={"code": str}, low_memory=False)
    d31 = pd.read_csv(d31_path, dtype={"code": str}, low_memory=False)
    rapid = pd.read_csv(rapid_path, dtype={"code": str}, low_memory=False)
    panel = recover_states(frozen, d31, rapid)
    output_dir.mkdir(parents=True, exist_ok=True)
    panel.to_csv(output_dir / "d79_generator_recovered_signal_state.csv.gz", index=False, compression="gzip")
    recovered = panel.state_resolution.eq("RECOVERED_NON_FORMAL")
    summary = {
        "basis": "RUN_ONE_ARCHIVE_GENERATOR_RECOVERY__NON_FORMAL__NOT_PIT_CERTIFICATION__NOT_PORTFOLIO_NAV",
        "uses_2026_outcomes": False,
        "frozen_identity_count": int(len(panel)),
        "recovered_state_count": int(recovered.sum()),
        "unresolved_state_count": int((~recovered).sum()),
        "exact_d72_closed_loss_recovered": False,
        "allocation_evaluable": False,
        "source_sha256": {
            "frozen_job1": _sha256(frozen_path),
            "d31_generator_output": _sha256(d31_path),
            "rapid_generator_stream": _sha256(rapid_path),
        },
    }
    (output_dir / "d79_generator_recovery_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--frozen", type=Path, required=True)
    parser.add_argument("--d31", type=Path, required=True)
    parser.add_argument("--rapid", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.frozen, args.d31, args.rapid, args.output_dir), indent=2))
