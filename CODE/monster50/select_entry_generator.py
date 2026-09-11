"""Fixed-rule, outcome-independent Monster50 candidate generation."""

from __future__ import annotations

import hashlib
import json

import pandas as pd


REQUIRED_SNAPSHOT_COLUMNS = {
    "date",
    "code",
    "ret10",
    "ret20",
    "vol20",
    "volume_ratio_5_20",
    "decision_time_only",
}
SUPPORTED_RULE_KEYS = {"rule_id", "min_ret20", "max_vol20", "min_volume_ratio_5_20"}


def generate_candidates(snapshot: pd.DataFrame, rule: dict[str, object]) -> pd.DataFrame:
    """Apply a declared fixed rule without ranking, labels, or parameter selection."""
    _validate_snapshot(snapshot)
    _validate_rule(rule)
    rows = snapshot.copy()
    rows["date"] = pd.to_datetime(rows["date"], errors="raise")
    if rows["date"].dt.year.gt(2025).any():
        raise ValueError("2026 and later snapshots are sealed from Monster50 candidates")

    selected = rows[
        rows["ret20"].ge(float(rule.get("min_ret20", float("-inf"))))
        & rows["vol20"].le(float(rule.get("max_vol20", float("inf"))))
        & rows["volume_ratio_5_20"].ge(float(rule.get("min_volume_ratio_5_20", float("-inf"))))
    ].copy()
    rule_sha256 = _rule_sha256(rule)
    return pd.DataFrame(
        {
            "date": selected["date"].tolist(),
            "code": selected["code"].astype(str).str.zfill(4).tolist(),
            "rule_id": str(rule["rule_id"]),
            "rule_sha256": rule_sha256,
            "decision_time_only": True,
        }
    ).sort_values(["date", "code"], ignore_index=True)


def _validate_snapshot(snapshot: pd.DataFrame) -> None:
    missing = sorted(REQUIRED_SNAPSHOT_COLUMNS - set(snapshot.columns))
    if missing:
        raise ValueError(f"missing snapshot columns: {missing}")
    if not snapshot["decision_time_only"].fillna(False).astype(bool).all():
        raise ValueError("snapshot lacks decision-time attestation")
    forbidden = sorted(column for column in snapshot.columns if column.lower().startswith(("label_", "d20_")))
    if forbidden:
        raise ValueError(f"future-derived or legacy snapshot columns are forbidden: {forbidden}")


def _validate_rule(rule: dict[str, object]) -> None:
    unknown = sorted(set(rule) - SUPPORTED_RULE_KEYS)
    if unknown:
        raise ValueError(f"unsupported rule keys: {unknown}")
    if not isinstance(rule.get("rule_id"), str) or not str(rule["rule_id"]).strip():
        raise ValueError("rule_id is required")
    for key in SUPPORTED_RULE_KEYS - {"rule_id"}:
        if key in rule:
            float(rule[key])


def _rule_sha256(rule: dict[str, object]) -> str:
    canonical = json.dumps(rule, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
