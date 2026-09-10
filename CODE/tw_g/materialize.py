"""Materialize the fail-closed 2017-2025 TW-G daily foundation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Mapping, Sequence

import pandas as pd

from CODE.tw_g.engine import (
    DailyStateInput,
    POOL_BUDGETS,
    SensorRisk,
    TWGStateEngine,
    p1_acceleration_on,
    pool_snapshot,
    rolling_pit_percentile,
)
from CODE.tw_g.pit import asof_decision_panel, canonical_frame_sha256, reject_forbidden_input_columns
from CODE.tw_g.sources import build_round2_sensor_risks


SUPPORTED_FRED_FORMULAS = {
    "P2.1": "LEVEL_HIGHER_RISK",
    "P2.2": "LEVEL_HIGHER_RISK",
    "P4.2": "US2Y_LEVEL_V20_V5",
    "P4.5": "INVERSE_CURVE_LEVEL",
}
EXPECTED_FRED_SERIES = {
    "P2.1": "BAMLH0A0HYM2",
    "P2.2": "BAA10Y",
    "P4.2": "DGS2",
    "P4.5": "T10Y2Y",
}
SOURCE_UNITS = {
    "P3.1": "TAIEX index points",
    "P3.2": "VIX index points",
    "P3.4": "SOX index points",
    "P3.5": "Nasdaq Composite index points",
    "P3.6": "NTD per USD",
    "P3.7": "JPY per USD",
    "P4.3": "Percent",
}
ROUND2_ATTEMPT_BLOCKERS = {
    **{
        sensor_id: "TWSE daily route responds, but the complete survivorship-safe TWSE/TPEx membership and trading-presence chain is not closed."
        for sensor_id in [
            "P1.1", "P1.2", "P1.3", "P1.4", "P1.5", "P1.7", "P1.8", "P1.9",
            "P1.10", "P1.11", "P1.15", "P1.16",
        ]
    },
    "P2.5": "TWSE MI_MARGN daily route responds; full 2017-2025 raw acquisition was not completed in this round.",
    "P3.8": "TWSE T86 daily route responds and FMTQIK turnover is available; full same-scope daily numerator extraction remains incomplete.",
    "P4.1": "First-release Core CPI/Core PCE requires ALFRED vintages and exact release timestamps; current-history substitution is prohibited.",
    "P4.8": "NFCI route exists, but historical revision/vintage availability was not certified.",
    "P5.1": "Current monthly-revenue open data does not prove company-level historical release-time snapshots or a PIT universe.",
    "P5.5": "MOEA export-order history is reachable, but exact release-time archive extraction and formula closure remain incomplete.",
    "P6.1": "MOEA industrial-production history is reachable, but release-time historical extraction is incomplete.",
    "P6.2": "Official export history route class is identified, but release-time historical extraction is incomplete.",
    "P6.3": "MOEA retail-sales history is reachable, but release-time historical extraction is incomplete.",
    "P6.4": "Official unemployment releases are identified, but an exact historical release-time series was not materialized.",
    "P6.5": "Official payroll/wage releases are identified, but an exact historical release-time series was not materialized.",
    "P7.1": "TWSE BWIBBU_d responds, but individual P/E and P/B rows do not provide the frozen market aggregate without a same-date weighting denominator.",
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_fred_sensor_risks(fred_l1: pd.DataFrame) -> pd.DataFrame:
    required = {
        "available_at",
        "observation_date",
        "pit_status",
        "quality_status",
        "sensor_id",
        "series_id",
        "source_id",
        "source_path_or_url",
        "value",
        "vintage",
    }
    missing = required - set(fred_l1.columns)
    if missing:
        raise ValueError(f"FRED L1 panel missing columns: {sorted(missing)}")
    reject_forbidden_input_columns(fred_l1.columns)
    accepted = fred_l1[
        fred_l1["sensor_id"].isin(SUPPORTED_FRED_FORMULAS)
        & fred_l1["pit_status"].eq("PIT_CERTIFIED")
        & fred_l1["quality_status"].eq("OK")
        & fred_l1["source_id"].eq("FRED_GRAPH_CSV_PUBLIC")
        & fred_l1.apply(lambda row: EXPECTED_FRED_SERIES.get(str(row["sensor_id"])) == str(row["series_id"]), axis=1)
        & fred_l1["available_at"].notna()
        & fred_l1["vintage"].notna()
        & fred_l1["source_path_or_url"].notna()
    ].copy()
    accepted["raw_value"] = pd.to_numeric(accepted["value"], errors="coerce")
    accepted["available_at"] = pd.to_datetime(accepted["available_at"], utc=True)
    accepted = accepted.dropna(subset=["raw_value", "available_at"])

    output: list[dict[str, object]] = []
    for sensor_id, rows in accepted.groupby("sensor_id", sort=True):
        rows = rows.sort_values(["available_at", "observation_date"], kind="mergesort").reset_index(drop=True)
        raw_values = rows["raw_value"].astype(float).tolist()
        direction_values = [-value for value in raw_values] if sensor_id == "P4.5" else raw_values
        delta5_values: list[float | None] = []
        delta20_values: list[float | None] = []
        for index, raw_value in enumerate(raw_values):
            delta5_values.append(raw_value - raw_values[index - 5] if index >= 5 else None)
            delta20_values.append(raw_value - raw_values[index - 20] if index >= 20 else None)
            level = rolling_pit_percentile(direction_values[: index + 1], "daily")
            delta5 = rolling_pit_percentile(delta5_values[: index + 1], "daily")
            delta20 = rolling_pit_percentile(delta20_values[: index + 1], "daily")
            formula = SUPPORTED_FRED_FORMULAS[sensor_id]
            if formula == "US2Y_LEVEL_V20_V5":
                risk = (
                    0.50 * float(level.percentile)
                    + 0.35 * float(delta20.percentile)
                    + 0.15 * float(delta5.percentile)
                    if level.percentile is not None and delta5.percentile is not None and delta20.percentile is not None
                    else None
                )
            else:
                risk = level.percentile
            velocity = (
                0.70 * float(delta5.percentile) + 0.30 * float(delta20.percentile)
                if delta5.percentile is not None and delta20.percentile is not None
                else None
            )
            source = rows.iloc[index]
            output.append(
                {
                    "sensor_id": sensor_id,
                    "available_at": source["available_at"].isoformat(),
                    "observation_date": source["observation_date"],
                    "series_id": source["series_id"],
                    "source_id": source["source_id"],
                    "source_path_or_url": source["source_path_or_url"],
                    "vintage": source["vintage"],
                    "raw_value": raw_value,
                    "value": risk,
                    "sensor_velocity_percentile": velocity,
                    "percentile_mode": level.mode,
                }
            )
    return pd.DataFrame(output)


def materialize_foundation(
    *,
    decision_dates: Sequence[str],
    fred_l1: pd.DataFrame,
    round2_observations: pd.DataFrame | None = None,
    certification: pd.DataFrame,
    output_dir: Path,
    source_hashes: Mapping[str, str],
    source_evidence_verified: bool,
) -> dict[str, Path]:
    reject_forbidden_input_columns(fred_l1.columns)
    if round2_observations is not None:
        reject_forbidden_input_columns(round2_observations.columns)
    output_dir.mkdir(parents=True, exist_ok=True)
    dates = sorted({pd.Timestamp(date).strftime("%Y-%m-%d") for date in decision_dates})
    risk_frames: list[pd.DataFrame] = []
    if source_evidence_verified and not fred_l1.empty:
        risk_frames.append(build_fred_sensor_risks(fred_l1))
    if source_evidence_verified and round2_observations is not None and not round2_observations.empty:
        risk_frames.append(build_round2_sensor_risks(round2_observations))
    risk_observations = pd.concat(risk_frames, ignore_index=True) if risk_frames else pd.DataFrame()
    if dates and not risk_observations.empty:
        final_decision_at = pd.Timestamp(f"{dates[-1]}T09:00:00+08:00").tz_convert("UTC")
        available_at = pd.to_datetime(risk_observations["available_at"], utc=True)
        risk_observations = risk_observations[available_at <= final_decision_at].reset_index(drop=True)
    if risk_observations.empty:
        decision_panel = pd.DataFrame(columns=["decision_date", "sensor_id", "value"])
    else:
        decision_panel = asof_decision_panel(risk_observations, dates)
        decision_panel["decision_date"] = pd.to_datetime(decision_panel["decision_date"]).dt.strftime("%Y-%m-%d")

    sensor_contracts = certification.copy()
    sensor_contracts["sensor_weight"] = pd.to_numeric(sensor_contracts["sensor_weight"], errors="coerce")
    sensor_contracts = sensor_contracts.dropna(subset=["pool", "sensor_id", "sensor_weight"])
    by_pool = {
        pool_id: rows.sort_values("sensor_id").to_dict("records")
        for pool_id, rows in sensor_contracts.groupby("pool", sort=True)
    }
    panel_by_date = {
        date: rows.set_index("sensor_id").to_dict("index")
        for date, rows in decision_panel.groupby("decision_date", sort=True)
    }

    engine = TWGStateEngine()
    pool_risk_history: dict[str, list[float | None]] = {pool: [] for pool in POOL_BUDGETS}
    pool_delta5_history: dict[str, list[float | None]] = {pool: [] for pool in POOL_BUDGETS}
    pool_delta20_history: dict[str, list[float | None]] = {pool: [] for pool in POOL_BUDGETS}
    ledger_rows: list[dict[str, object]] = []
    pool_rows: list[dict[str, object]] = []
    last_sensor_available_at: dict[str, str] = {}

    for date in dates:
        date_sensor_rows = panel_by_date.get(date, {})
        pools = {}
        core_sensor_percentiles: dict[str, tuple[float, ...]] = {}
        effective_observation_pools: set[str] = set()
        for pool_id, budget in POOL_BUDGETS.items():
            sensors: list[SensorRisk] = []
            valid_sensor_risks: list[float] = []
            for contract in by_pool.get(pool_id, []):
                sensor_id = str(contract["sensor_id"])
                risk_row = date_sensor_rows.get(sensor_id, {})
                value = risk_row.get("value")
                risk = None if value is None or pd.isna(value) else float(value)
                sensors.append(SensorRisk(sensor_id, risk, float(contract["sensor_weight"])))
                if risk is not None:
                    valid_sensor_risks.append(risk)
                    available_at = str(risk_row.get("available_at", ""))
                    if available_at and last_sensor_available_at.get(sensor_id) != available_at:
                        effective_observation_pools.add(pool_id)
                    if available_at:
                        last_sensor_available_at[sensor_id] = available_at
            pools[pool_id] = pool_snapshot(sensors, budget)
            if pool_id in {"P1", "P2", "P3", "P4"}:
                core_sensor_percentiles[pool_id] = tuple(valid_sensor_risks)

        pool_velocities: dict[str, float | None] = {}
        pool_v5_percentiles: dict[str, float | None] = {}
        pool_accelerations: dict[str, bool] = {}
        for pool_id, current_pool in pools.items():
            history = pool_risk_history[pool_id]
            current_risk = current_pool.risk
            delta5 = current_risk - history[-5] if current_risk is not None and len(history) >= 5 and history[-5] is not None else None
            delta20 = current_risk - history[-20] if current_risk is not None and len(history) >= 20 and history[-20] is not None else None
            pool_delta5_history[pool_id].append(delta5)
            pool_delta20_history[pool_id].append(delta20)
            v5 = rolling_pit_percentile(pool_delta5_history[pool_id], "daily")
            v20 = rolling_pit_percentile(pool_delta20_history[pool_id], "daily")
            velocity = (
                0.70 * float(v5.percentile) + 0.30 * float(v20.percentile)
                if v5.percentile is not None and v20.percentile is not None
                else None
            )
            pool_velocities[pool_id] = velocity
            pool_v5_percentiles[pool_id] = v5.percentile
            prior_equivalent = None
            if len(history) >= 25 and history[-5] is not None and history[-25] is not None:
                prior_equivalent = (history[-5] - history[-25]) / 4.0
            pool_accelerations[pool_id] = bool(
                delta5 is not None
                and prior_equivalent is not None
                and pool_v5_percentiles[pool_id] is not None
                and p1_acceleration_on(delta5, prior_equivalent, float(pool_v5_percentiles[pool_id]))
            )
            history.append(current_risk)

        globally_ready = any(pool.risk is not None and pool.coverage >= 0.40 for pool in pools.values())
        state = engine.step(
            DailyStateInput(
                date=date,
                pools=pools,
                pool_velocity_percentiles=pool_velocities,
                pool_acceleration_on=pool_accelerations,
                core_sensor_percentiles=core_sensor_percentiles,
                effective_observation_pools=effective_observation_pools,
                global_pit_source_ready=globally_ready,
            )
        )
        ledger = {
            "decision_date": date,
            "g_state": state.g_state,
            "current_cap": state.current_cap,
            "stress_breadth": state.stress_breadth,
            "pressure": state.pressure,
            "orange_route_a": state.orange_route_a,
            "orange_route_b": state.orange_route_b,
            "orange_route_c": state.orange_route_c,
            "pressure_red": state.pressure_red,
            "cross_pool_fast_red_a": state.cross_pool_fast_red_a,
            "cross_pool_fast_red_b": state.cross_pool_fast_red_b,
            "single_pool_collapse_red": state.single_pool_collapse_red,
            "catastrophic_red": state.catastrophic_red,
            "single_pool_persistence_pending": state.single_pool_persistence_pending,
            "p1_p3_coupling": state.p1_p3_coupling,
            "p1_p3_strong_coupling": state.p1_p3_strong_coupling,
            "recovery_wave_1": None if pools["P1"].coverage < 0.40 else state.recovery_wave_1,
            "recovery_wave_2": None if pools["P1"].coverage < 0.40 else state.recovery_wave_2,
            "global_pit_source_ready": state.global_pit_source_ready,
        }
        for pool_id, pool in pools.items():
            prefix = pool_id.lower()
            ledger.update(
                {
                    f"{prefix}_risk": pool.risk,
                    f"{prefix}_state": pool.state,
                    f"{prefix}_valid_weight_coverage": pool.coverage,
                    f"{prefix}_coverage_factor": pool.coverage_factor,
                    f"{prefix}_confidence": pool.confidence,
                    f"{prefix}_velocity_percentile": pool_velocities[pool_id],
                    f"{prefix}_acceleration_on": pool_accelerations[pool_id] if pool_velocities[pool_id] is not None else None,
                }
            )
            pool_rows.append(
                {
                    "decision_date": date,
                    "pool": pool_id,
                    "pool_risk": pool.risk,
                    "pool_state": pool.state,
                    "valid_weight_coverage": pool.coverage,
                    "coverage_factor": pool.coverage_factor,
                    "confidence": pool.confidence,
                    "velocity_percentile": pool_velocities[pool_id],
                    "acceleration_on": pool_accelerations[pool_id] if pool_velocities[pool_id] is not None else None,
                }
            )
        ledger_rows.append(ledger)

    ledger_frame = pd.DataFrame(ledger_rows)
    pool_frame = pd.DataFrame(pool_rows)
    coverage_frame = pool_frame[
        ["decision_date", "pool", "valid_weight_coverage", "coverage_factor", "confidence"]
    ].copy()
    source_matrix = _source_certification_matrix(sensor_contracts, risk_observations, source_hashes)
    failure_ledger = _failure_ledger(source_matrix)
    coverage_frame["year"] = coverage_frame["decision_date"].str[:4].astype(int)
    coverage_summary = (
        coverage_frame.groupby(["year", "pool"], sort=True)
        .agg(
            decision_dates=("decision_date", "count"),
            mean_valid_weight_coverage=("valid_weight_coverage", "mean"),
            min_valid_weight_coverage=("valid_weight_coverage", "min"),
            max_valid_weight_coverage=("valid_weight_coverage", "max"),
            operational_date_count=("coverage_factor", lambda values: int((values > 0).sum())),
        )
        .reset_index()
    )
    files = {
        "daily_g_ledger": output_dir / "daily_g_ledger_2017_2025.csv",
        "sensor_risk_observations": output_dir / "sensor_risk_observations.csv",
        "sensor_source_certification_matrix": output_dir / "sensor_source_certification_matrix.csv",
        "date_pool_coverage": output_dir / "date_pool_coverage.csv",
        "pool_state_intermediate": output_dir / "pool_state_intermediate.csv",
        "failure_na_ledger": output_dir / "failure_na_ledger.csv",
        "coverage_summary": output_dir / "coverage_summary_by_pool_year.csv",
        "source_manifest": output_dir / "source_manifest.json",
    }
    _write_csv(ledger_frame, files["daily_g_ledger"])
    _write_csv(risk_observations, files["sensor_risk_observations"])
    _write_csv(source_matrix, files["sensor_source_certification_matrix"])
    _write_csv(coverage_frame, files["date_pool_coverage"])
    _write_csv(pool_frame, files["pool_state_intermediate"])
    _write_csv(failure_ledger, files["failure_na_ledger"])
    _write_csv(coverage_summary, files["coverage_summary"])
    manifest = {
        "contract": "MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md",
        "period": {"start": dates[0] if dates else None, "end": dates[-1] if dates else None},
        "decision_rows": len(ledger_frame),
        "source_hashes": dict(sorted(source_hashes.items())),
        "output_frame_sha256": {
            "daily_g_ledger_2017_2025.csv": canonical_frame_sha256(ledger_frame),
            "sensor_risk_observations.csv": canonical_frame_sha256(risk_observations),
            "sensor_source_certification_matrix.csv": canonical_frame_sha256(source_matrix),
            "date_pool_coverage.csv": canonical_frame_sha256(coverage_frame),
            "pool_state_intermediate.csv": canonical_frame_sha256(pool_frame),
            "failure_na_ledger.csv": canonical_frame_sha256(failure_ledger),
            "coverage_summary_by_pool_year.csv": canonical_frame_sha256(coverage_summary),
        },
        "alpha_or_future_inputs": [],
        "uses_2026_outcomes": False,
        "source_evidence_verified": source_evidence_verified,
        "materialized_sensor_lineage": _materialized_sensor_lineage(source_matrix, risk_observations),
    }
    files["source_manifest"].write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return files


def _materialized_sensor_lineage(source_matrix: pd.DataFrame, risks: pd.DataFrame) -> list[dict[str, object]]:
    lineage: list[dict[str, object]] = []
    materialized = source_matrix[source_matrix["actual_status"].eq("PIT_CERTIFIED_MATERIALIZED")]
    for _, row in materialized.sort_values("sensor_id", kind="mergesort").iterrows():
        sensor_id = str(row["sensor_id"])
        sensor_rows = risks[risks["sensor_id"].astype(str).eq(sensor_id)].copy()
        lineage.append(
            {
                "sensor_id": sensor_id,
                "provider_source_id": row["actual_source_id"],
                "series_id": row["actual_series_id"],
                "source_path_or_url": row["actual_source_path_or_url"],
                "raw_artifact_sha256": row["input_artifact_sha256"],
                "extract_sha256": canonical_frame_sha256(sensor_rows),
                "schema": row["schema_contract"],
                "units": row["units"],
                "valid_from_available_at": row["valid_from_available_at"],
                "valid_to_available_at": row["valid_to_available_at"],
                "available_at_rule": "next Taiwan tradable open after observation",
                "revision_vintage_notes": (
                    "Public final current-history DEXJPUS extract; not a preserved decision-time vintage. "
                    "Next-session timing is enforced and missing dates are not backfilled."
                    if sensor_id == "P3.7"
                    else (
                        "Decision-time certified preserved panel."
                        if str(row["actual_source_id"]) == "FRED_GRAPH_CSV_PUBLIC"
                        else "Official/public final daily history; no current-value backfill across missing dates."
                    )
                ),
                "formula_id": row["formula_id"],
            }
        )
    return lineage


def _source_certification_matrix(
    certification: pd.DataFrame,
    risks: pd.DataFrame,
    source_hashes: Mapping[str, str],
) -> pd.DataFrame:
    matrix = certification.copy()
    valid = risks.dropna(subset=["value"]) if not risks.empty else risks
    valid_intervals = {}
    metadata = {}
    if not valid.empty:
        valid_intervals = {
            sensor_id: (
                rows["available_at"].min(),
                rows["available_at"].max(),
            )
            for sensor_id, rows in valid.groupby("sensor_id", sort=True)
        }
        metadata = {
            sensor_id: rows.sort_values("available_at", kind="mergesort").iloc[-1]
            for sensor_id, rows in valid.groupby("sensor_id", sort=True)
        }
    statuses = []
    starts = []
    ends = []
    reasons = []
    actual_series_ids = []
    actual_source_ids = []
    actual_source_paths = []
    artifact_hashes = []
    units = []
    formula_ids = []
    schema_contracts = []
    for sensor_id in matrix["sensor_id"].astype(str):
        if sensor_id in valid_intervals:
            start, end = valid_intervals[sensor_id]
            sensor_metadata = metadata[sensor_id]
            statuses.append("PIT_CERTIFIED_MATERIALIZED")
            starts.append(pd.Timestamp(start).isoformat())
            ends.append(pd.Timestamp(end).isoformat())
            reasons.append("Accepted exact-source panel plus frozen deterministic transform.")
            actual_series_ids.append(sensor_metadata["series_id"])
            actual_source_ids.append(sensor_metadata["source_id"])
            actual_source_paths.append(sensor_metadata["source_path_or_url"])
            artifact_hashes.append(
                source_hashes.get(f"sensor:{sensor_id}", source_hashes.get("fred_daily_l1_panel.csv"))
            )
            units.append(SOURCE_UNITS.get(sensor_id, "Percent"))
            formula_ids.append(
                sensor_metadata.get("formula_id") or SUPPORTED_FRED_FORMULAS.get(sensor_id)
            )
            schema_contracts.append(
                "available_at,observation_date,sensor_id,series_id,raw_value,value,source_id,source_path_or_url,vintage"
            )
        else:
            statuses.append(
                "NA_ROUND2_ATTEMPT_BLOCKED"
                if sensor_id in ROUND2_ATTEMPT_BLOCKERS
                else "NA_SOURCE_OR_PIT_NOT_MATERIALIZED"
            )
            starts.append(None)
            ends.append(None)
            reasons.append(
                ROUND2_ATTEMPT_BLOCKERS.get(
                    sensor_id,
                    "No accepted date-level source joined for this execution; fail closed as NA.",
                )
            )
            actual_series_ids.append(None)
            actual_source_ids.append(None)
            actual_source_paths.append(None)
            artifact_hashes.append(None)
            units.append(None)
            formula_ids.append(None)
            schema_contracts.append(None)
    matrix["actual_status"] = statuses
    matrix["valid_from_available_at"] = starts
    matrix["valid_to_available_at"] = ends
    matrix["actual_reason"] = reasons
    matrix["actual_series_id"] = actual_series_ids
    matrix["actual_source_id"] = actual_source_ids
    matrix["actual_source_path_or_url"] = actual_source_paths
    matrix["input_artifact_sha256"] = artifact_hashes
    matrix["units"] = units
    matrix["formula_id"] = formula_ids
    matrix["schema_contract"] = schema_contracts
    return matrix.sort_values(["pool", "sensor_id"], kind="mergesort").reset_index(drop=True)


def _failure_ledger(source_matrix: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for record in source_matrix.to_dict("records"):
        status = record["actual_status"]
        if status == "PIT_CERTIFIED_MATERIALIZED":
            rows.append(
                {
                    "pool": record["pool"],
                    "sensor_id": record["sensor_id"],
                    "status": "NA_OUTSIDE_VALID_INTERVAL_OR_WARMUP",
                    "interval": f"before {record['valid_from_available_at']}",
                    "reason": "Frozen percentile minimum history and source valid interval are enforced.",
                }
            )
        else:
            rows.append(
                {
                    "pool": record["pool"],
                    "sensor_id": record["sensor_id"],
                    "status": status,
                    "interval": "2017-01-01/2025-12-31",
                    "reason": record["actual_reason"],
                }
            )
    return pd.DataFrame(rows).sort_values(["pool", "sensor_id"], kind="mergesort").reset_index(drop=True)


def _write_csv(frame: pd.DataFrame, path: Path) -> None:
    frame.to_csv(path, index=False, lineterminator="\n", na_rep="", float_format="%.12g")
