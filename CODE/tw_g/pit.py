"""Decision-time joins and leakage guards for TW-G inputs."""

from __future__ import annotations

import hashlib
from typing import Iterable, Sequence

import pandas as pd


FORBIDDEN_INPUT_FRAGMENTS = (
    "realized_pnl",
    "pnl",
    "mfe",
    "mae",
    "future",
    "label",
    "branch_result",
    "accepted_trade",
    "calendar_year",
)


def reject_forbidden_input_columns(columns: Iterable[str]) -> None:
    for column in columns:
        normalized = str(column).strip().lower()
        if any(fragment in normalized for fragment in FORBIDDEN_INPUT_FRAGMENTS):
            raise ValueError(f"forbidden TW-G input column: {column}")


def asof_decision_panel(
    observations: pd.DataFrame,
    decision_dates: Sequence[str],
    *,
    decision_time: str = "09:00:00",
) -> pd.DataFrame:
    required = {"sensor_id", "available_at", "value"}
    missing = required - set(observations.columns)
    if missing:
        raise ValueError(f"observations missing columns: {sorted(missing)}")
    reject_forbidden_input_columns(observations.columns)
    decisions = pd.DataFrame({"decision_date": pd.to_datetime(list(decision_dates))})
    decisions["decision_at"] = pd.to_datetime(
        decisions["decision_date"].dt.strftime("%Y-%m-%d") + f"T{decision_time}+08:00",
        utc=True,
    )
    pieces: list[pd.DataFrame] = []
    for sensor_id, rows in observations.groupby("sensor_id", sort=True):
        source = rows.copy()
        source["available_at"] = pd.to_datetime(source["available_at"], utc=True)
        sort_columns = ["available_at"]
        if "observation_date" in source.columns:
            source["observation_date"] = pd.to_datetime(source["observation_date"], errors="coerce")
            sort_columns.append("observation_date")
        source = source.sort_values(sort_columns, kind="mergesort").drop_duplicates(
            "available_at", keep="last"
        )
        target = decisions.copy().sort_values("decision_at")
        joined = pd.merge_asof(
            target,
            source,
            left_on="decision_at",
            right_on="available_at",
            direction="backward",
            allow_exact_matches=True,
        )
        if "valid_to" in joined.columns:
            valid_to = pd.to_datetime(joined["valid_to"], utc=True, errors="coerce")
            joined.loc[valid_to.notna() & (joined["decision_at"] > valid_to), "value"] = pd.NA
        joined["sensor_id"] = sensor_id
        pieces.append(joined)
    if not pieces:
        return decisions.assign(sensor_id=pd.NA, value=pd.NA)
    return pd.concat(pieces, ignore_index=True).sort_values(["decision_date", "sensor_id"]).reset_index(drop=True)


def canonical_frame_sha256(frame: pd.DataFrame) -> str:
    columns = sorted(frame.columns)
    normalized = frame.loc[:, columns].copy()
    normalized = normalized.sort_values(columns, kind="mergesort", na_position="last").reset_index(drop=True)
    payload = normalized.to_csv(index=False, lineterminator="\n", na_rep="<NA>", float_format="%.12g")
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
