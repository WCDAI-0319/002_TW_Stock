"""Append-only prospective capture bootstrap for project-wide free source routes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen


PENDING = "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE"
CERTIFIABLE = "FORWARD_PIT_CERTIFIABLE"
UNRESOLVED = "NOT_ATTEMPTED_AUTHORITY_ENDPOINT_UNRESOLVED"
SUCCESS = "CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT"

ISOLATED_FIELDS = [
    "source_id", "provider", "route", "frequency", "required_fields_units",
    "publication_available_at", "attempted_at", "capture_outcome", "error_evidence",
    "partial_artifact", "raw_path", "metadata_path", "raw_sha256", "retrieved_at",
    "published_at", "available_at_rule", "http_status", "next_safe_retry_requirement",
]

PROSPECTIVE_FIELDS = [
    "source_id", "baseline", "provider", "route", "frequency", "job72_outcome",
    "attempted_at", "prior_observation_identity", "current_observation_identity",
    "error_evidence", "partial_artifact", "raw_path", "metadata_path", "raw_sha256",
    "retrieved_at", "published_at", "available_at_rule", "http_status",
    "next_evidence_requirement",
]

ROUTES = {
    "SRC_TWSE_LIVE_MARKET": {
        "url": "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL",
        "identity": "TWSE OpenAPI /v1/exchangeReport/STOCK_DAY_ALL",
        "available_at_rule": "Use only after the official close-data publication and the next executable session; publication timestamp remains pending evidence.",
    },
    "SRC_TWSE_CA_TERMS": {
        "url": "https://www.twse.com.tw/exchangeReport/TWT49U?response=json",
        "identity": "TWSE exchangeReport/TWT49U ex-right/ex-dividend calculation-result table",
        "available_at_rule": "Apply official event terms no earlier than the effective event date; publication timestamp remains pending evidence.",
    },
}


def resolve_route(source_id: str) -> dict[str, str]:
    route = ROUTES.get(source_id)
    if route is None:
        from CODE.research.exact_route_resolution import EXACT
        if source_id in EXACT:
            provider, identity, url, _fields, _frequency = EXACT[source_id]
            route = {
                "url": url,
                "identity": identity,
                "available_at_rule": "Conservative next Taiwan tradable session after prospective first-seen capture; source release time remains pending evidence.",
            }
    if route:
        return {"source_id": source_id, "capture_result": "ATTEMPTABLE", "exact_blocker": "", **route}
    return {
        "source_id": source_id,
        "capture_result": UNRESOLVED,
        "identity": "",
        "url": "",
        "available_at_rule": "PENDING_EVIDENCE",
        "exact_blocker": "The current project authority pointer does not identify a source-specific free provider/product/endpoint; no precise route is invented for a prospective capture.",
    }


def persist_observation(
    capture_root: Path,
    source_id: str,
    payload: bytes,
    retrieved_at: str,
    source_url: str,
    *,
    published_at: str | None,
    available_at_rule: str,
    http_status: int,
    content_type: str | None = None,
) -> dict[str, str]:
    """Write a content-addressed, append-only payload and provenance sidecar."""
    digest = hashlib.sha256(payload).hexdigest()
    stamp = retrieved_at.replace("-", "").replace(":", "").replace("+", "_")
    directory = capture_root / source_id / stamp
    suffix = 0
    while directory.exists():
        suffix += 1
        directory = capture_root / source_id / f"{stamp}_{suffix}"
    directory.mkdir(parents=True)
    raw_path = directory / "payload.raw"
    metadata_path = directory / "metadata.json"
    raw_path.write_bytes(payload)
    metadata = {
        "source_id": source_id,
        "source_url": source_url,
        "retrieved_at": retrieved_at,
        "published_at": published_at,
        "available_at_rule": available_at_rule,
        "http_status": http_status,
        "content_type": content_type,
        "payload_bytes": len(payload),
        "raw_sha256": digest,
        "capture_result": "CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT",
    }
    metadata_path.write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "source_id": source_id,
        "capture_result": metadata["capture_result"],
        "retrieved_at": retrieved_at,
        "published_at": published_at or "",
        "raw_sha256": digest,
        "raw_path": str(raw_path),
        "metadata_path": str(metadata_path),
        "http_status": str(http_status),
    }


def capture_source(source_id: str, capture_root: Path, timeout_seconds: int = 20) -> dict[str, str]:
    route = resolve_route(source_id)
    if route["capture_result"] != "ATTEMPTABLE":
        return route
    request = Request(route["url"], headers={"User-Agent": "TW-Stock-forward-PIT-bootstrap/1.0"})
    retrieved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        with urlopen(request, timeout=timeout_seconds) as response:
            payload = response.read()
            published_at = response.headers.get("Last-Modified")
            observation = persist_observation(
                capture_root, source_id, payload, retrieved_at, route["url"],
                published_at=published_at, available_at_rule=route["available_at_rule"],
                http_status=response.status, content_type=response.headers.get_content_type(),
            )
            return {**route, **observation}
    except HTTPError as error:
        return {
            **route,
            "capture_result": "ATTEMPT_FAILED_ROUTE_RESPONSE",
            "retrieved_at": retrieved_at,
            "http_status": str(error.code),
            "exact_blocker": f"Exact route returned HTTP {error.code}: {error}",
        }
    except (URLError, TimeoutError, OSError) as error:
        return {
            **route,
            "capture_result": "ATTEMPT_FAILED_NETWORK_OR_HTTP",
            "retrieved_at": retrieved_at,
            "exact_blocker": f"Live request failed without retained payload: {error}",
        }


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _atomic_write_rows(output_path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    """Replace a derived CSV only after a complete new copy is fsync'd beside it."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_name(f".{output_path.name}.tmp")
    with temporary.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
        handle.flush()
        os.fsync(handle.fileno())
    temporary.replace(output_path)


def _isolated_baseline(baseline_path: Path, expected_count: int) -> list[dict[str, str]]:
    with baseline_path.open(encoding="utf-8", newline="") as handle:
        rows = [
            row for row in csv.DictReader(handle)
            if row["resolution_status"] == "EXACT_FREE_ROUTE_RESOLVED_CAPTURE_PENDING"
        ]
    rows.sort(key=lambda row: row["source_id"])
    source_ids = [row["source_id"] for row in rows]
    if len(rows) != expected_count or len(set(source_ids)) != expected_count:
        raise ValueError(
            f"JOB71R baseline must contain exactly {expected_count} unique resolved source IDs; found {len(rows)} rows / {len(set(source_ids))} IDs"
        )
    return rows


def _read_isolated_results(output_path: Path) -> dict[str, dict[str, str]]:
    if not output_path.exists():
        return {}
    with output_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_source = {row["source_id"]: row for row in rows}
    if len(by_source) != len(rows):
        raise ValueError("JOB71R result matrix contains duplicate source IDs")
    return by_source


def _verified_success(row: dict[str, str]) -> bool:
    if row.get("capture_outcome", row.get("capture_result")) != SUCCESS:
        return False
    raw_path = Path(row.get("raw_path", ""))
    metadata_path = Path(row.get("metadata_path", ""))
    claimed_digest = row.get("raw_sha256", "")
    if not raw_path.is_file() or not metadata_path.is_file() or len(claimed_digest) != 64:
        return False
    actual_digest = hashlib.sha256(raw_path.read_bytes()).hexdigest()
    if actual_digest != claimed_digest:
        return False
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    return metadata.get("source_id") == row.get("source_id") and metadata.get("raw_sha256") == claimed_digest


def _partial_artifact_state(capture_root: Path, source_id: str) -> str:
    source_root = capture_root / source_id
    return "PRESENT_RETAINED" if source_root.exists() and any(source_root.rglob("*")) else "NONE"


def _failure_outcome(result: dict[str, str], error: Exception | None = None) -> str:
    if error is not None or result.get("capture_result") == "ATTEMPT_FAILED_NETWORK_OR_HTTP":
        return "CAPTURE_FAILED_TRANSIENT_NETWORK"
    if result.get("capture_result") == "ATTEMPT_FAILED_ROUTE_RESPONSE":
        return "CAPTURE_FAILED_ROUTE_RESPONSE"
    if result.get("capture_result") == "ATTEMPT_FAILED_SCHEMA_OR_FIELDS":
        return "CAPTURE_FAILED_SCHEMA_OR_FIELDS"
    if result.get("capture_result") == "ATTEMPT_FAILED_PUBLICATION_OR_TIMING_EVIDENCE":
        return "CAPTURE_FAILED_PUBLICATION_OR_TIMING_EVIDENCE"
    return "CAPTURE_FAILED_OTHER_EXACT"


def _isolated_result_row(
    baseline: dict[str, str], result: dict[str, str], capture_root: Path, error: Exception | None = None,
) -> dict[str, str]:
    success = result.get("capture_result") == SUCCESS and _verified_success({
        "source_id": baseline["source_id"], **result,
    })
    outcome = SUCCESS if success else _failure_outcome(result, error)
    evidence = "" if success else (str(error) if error is not None else result.get("exact_blocker", "Capture did not retain a verifiable first observation."))
    attempted_at = result.get("retrieved_at") or _utc_now()
    return {
        "source_id": baseline["source_id"],
        "provider": baseline["provider"],
        "route": baseline["exact_route_or_blocker"],
        "frequency": baseline["cadence"],
        "required_fields_units": baseline["required_fields_units"],
        "publication_available_at": baseline["publication_available_at"],
        "attempted_at": attempted_at,
        "capture_outcome": outcome,
        "error_evidence": evidence,
        "partial_artifact": "RETAINED_VERIFIED" if success else _partial_artifact_state(capture_root, baseline["source_id"]),
        "raw_path": result.get("raw_path", "") if success else "",
        "metadata_path": result.get("metadata_path", "") if success else "",
        "raw_sha256": result.get("raw_sha256", "") if success else "",
        "retrieved_at": result.get("retrieved_at", ""),
        "published_at": result.get("published_at", ""),
        "available_at_rule": result.get("available_at_rule", ""),
        "http_status": result.get("http_status", ""),
        "next_safe_retry_requirement": schedule_requirement(baseline["cadence"]) if success else "Retry only in a later source publication/session after preserving this result; a same-session retry is not a second observation.",
    }


def run_isolated_first_capture(
    baseline_path: Path,
    capture_root: Path,
    output_path: Path,
    *,
    expected_count: int = 23,
    timeout_seconds: int = 5,
    capture_fn: Callable[[str, Path, int], dict[str, str]] | None = None,
) -> list[dict[str, str]]:
    """Run independent durable capture transactions in deterministic source-id order."""
    baseline = _isolated_baseline(baseline_path, expected_count)
    existing = _read_isolated_results(output_path)
    baseline_ids = {row["source_id"] for row in baseline}
    if not set(existing).issubset(baseline_ids):
        raise ValueError("JOB71R result matrix has source IDs outside the frozen baseline")
    capture = capture_fn or capture_source
    for source in baseline:
        source_id = source["source_id"]
        prior = existing.get(source_id)
        if prior is not None and (prior.get("capture_outcome") != SUCCESS or _verified_success(prior)):
            continue
        try:
            result = capture(source_id, capture_root, timeout_seconds)
            row = _isolated_result_row(source, result, capture_root)
        except Exception as error:  # A single source failure is terminal evidence, not a batch abort.
            row = _isolated_result_row(source, {}, capture_root, error)
        existing[source_id] = row
        durable_rows = [existing[item["source_id"]] for item in baseline if item["source_id"] in existing]
        _atomic_write_rows(output_path, ISOLATED_FIELDS, durable_rows)
        print(f"{source_id}: {row['capture_outcome']}", flush=True)
    return [existing[source["source_id"]] for source in baseline]


def apply_isolated_first_capture_results(registry_path: Path, results: list[dict[str, str]]) -> None:
    """Advance only successful exact routes; failures retain their JOB70R contract."""
    with registry_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        rows = list(reader)
    by_source = {result["source_id"]: result for result in results}
    for row in rows:
        result = by_source.get(row["source_id"])
        if result is None:
            continue
        certified = row["forward_status"] == CERTIFIABLE
        if not certified:
            row["forward_status"] = PENDING
        if result["capture_outcome"] == SUCCESS:
            row["evidence_path"] = result["metadata_path"]
            if not certified:
                row["automation_feasibility"] = "CAPTURED_PENDING_REPEAT"
                row["exact_blocker"] = "First immutable observation retained; additional distinct publication/session observations are strengthening evidence. Require them for certification only when the source-specific contract cannot otherwise establish availability or revision behavior."
        else:
            if not certified:
                row["automation_feasibility"] = "ROUTE_RESOLVED_CAPTURE_PENDING"
                row["exact_blocker"] = f"Exact free route retained; JOB71R {result['capture_outcome']}: {result['error_evidence']}"
    _atomic_write_rows(registry_path, fields, rows)


def update_isolated_capture_schedule(
    registry_path: Path, schedule_path: Path, results: list[dict[str, str]],
) -> None:
    """Update only successful JOB71R rows; all blocked and failed schedules stay untouched."""
    with registry_path.open(encoding="utf-8", newline="") as handle:
        registry = {row["source_id"]: row for row in csv.DictReader(handle)}
    with schedule_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        rows = list(reader)
    successes = {row["source_id"]: row for row in results if row["capture_outcome"] == SUCCESS}
    for row in rows:
        result = successes.get(row["source_id"])
        if result is None:
            continue
        row["first_capture_status"] = SUCCESS
        row["evidence_required"] = schedule_requirement(row["frequency"])
        row["exact_blocker"] = registry[row["source_id"]]["exact_blocker"]
    _atomic_write_rows(schedule_path, fields, rows)


def _job71_baselines(
    initial_matrix_path: Path, expected_retry_count: int, expected_repeat_count: int,
) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    with initial_matrix_path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    retries = sorted(
        [row for row in rows if row["capture_outcome"] == "CAPTURE_FAILED_TRANSIENT_NETWORK"],
        key=lambda row: row["source_id"],
    )
    repeats = sorted(
        [row for row in rows if row["capture_outcome"] == SUCCESS],
        key=lambda row: row["source_id"],
    )
    source_ids = [row["source_id"] for row in retries + repeats]
    if (
        len(retries) != expected_retry_count
        or len(repeats) != expected_repeat_count
        or len(source_ids) != expected_retry_count + expected_repeat_count
        or len(set(source_ids)) != len(source_ids)
    ):
        raise ValueError(
            "JOB72R baseline must be exactly the expected unique JOB71R transient failures and successful first captures"
        )
    return retries, repeats


def _verify_retained_observation(source_id: str, row: dict[str, str]) -> bool:
    return _verified_success({"source_id": source_id, "capture_outcome": SUCCESS, **row})


def _observation_identity(row: dict[str, str]) -> str:
    published_at = row.get("published_at", "")
    digest = row.get("raw_sha256", "")
    if published_at:
        return f"published_at={published_at}; sha256={digest}"
    return f"published_at=NOT_EXPOSED; sha256={digest}"


def _not_due_row(row: dict[str, str]) -> dict[str, str]:
    identity = _observation_identity(row)
    requirement = (
        f"Eligibility only after a source-native {row['frequency']} publication/session/event/version "
        f"identity different from the retained JOB71R observation ({identity}); {schedule_requirement(row['frequency'])}"
    )
    return {
        "source_id": row["source_id"],
        "baseline": "B_REPEAT_DUE_GATE",
        "provider": row["provider"],
        "route": row["route"],
        "frequency": row["frequency"],
        "job72_outcome": "NOT_DUE_FOR_DISTINCT_REPEAT",
        "attempted_at": _utc_now(),
        "prior_observation_identity": identity,
        "current_observation_identity": "",
        "error_evidence": "No second source-native publication/session/event/version identity is available in the frozen JOB71R evidence; no re-fetch was performed.",
        "partial_artifact": "RETAINED_PRIOR_ONLY",
        "raw_path": "",
        "metadata_path": "",
        "raw_sha256": "",
        "retrieved_at": "",
        "published_at": "",
        "available_at_rule": row.get("available_at_rule", ""),
        "http_status": "",
        "next_evidence_requirement": requirement,
    }


def _retry_result_row(
    prior: dict[str, str], result: dict[str, str], capture_root: Path, error: Exception | None = None,
) -> dict[str, str]:
    source_id = prior["source_id"]
    success = result.get("capture_result") == SUCCESS and _verify_retained_observation(source_id, result)
    failure = _failure_outcome(result, error)
    outcome_map = {
        "CAPTURE_FAILED_TRANSIENT_NETWORK": "RETRY_FAILED_TRANSIENT_NETWORK",
        "CAPTURE_FAILED_ROUTE_RESPONSE": "RETRY_FAILED_ROUTE_RESPONSE",
        "CAPTURE_FAILED_SCHEMA_OR_FIELDS": "RETRY_FAILED_SCHEMA_OR_FIELDS",
    }
    outcome = "RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT" if success else outcome_map.get(failure, "RETRY_FAILED_ROUTE_RESPONSE")
    evidence = "" if success else (str(error) if error is not None else result.get("exact_blocker", "Retry did not retain a verifiable first observation."))
    return {
        "source_id": source_id,
        "baseline": "A_TRANSIENT_RETRY",
        "provider": prior["provider"],
        "route": prior["route"],
        "frequency": prior["frequency"],
        "job72_outcome": outcome,
        "attempted_at": result.get("retrieved_at") or _utc_now(),
        "prior_observation_identity": "NONE_RETRY_ALLOWED_AFTER_JOB71R_TRANSIENT_FAILURE",
        "current_observation_identity": _observation_identity(result) if success else "",
        "error_evidence": evidence,
        "partial_artifact": "RETAINED_VERIFIED" if success else _partial_artifact_state(capture_root, source_id),
        "raw_path": result.get("raw_path", "") if success else "",
        "metadata_path": result.get("metadata_path", "") if success else "",
        "raw_sha256": result.get("raw_sha256", "") if success else "",
        "retrieved_at": result.get("retrieved_at", ""),
        "published_at": result.get("published_at", ""),
        "available_at_rule": result.get("available_at_rule", prior.get("available_at_rule", "")),
        "http_status": result.get("http_status", ""),
        "next_evidence_requirement": schedule_requirement(prior["frequency"]) if success else "Retry only in a later source publication/session after this bounded retry; a same-session retry is not a distinct observation.",
    }


def _verified_job72_success(row: dict[str, str]) -> bool:
    return row.get("job72_outcome") == "RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT" and _verify_retained_observation(row["source_id"], row)


def run_prospective_evidence_accumulation(
    initial_matrix_path: Path,
    capture_root: Path,
    output_path: Path,
    *,
    expected_retry_count: int = 10,
    expected_repeat_count: int = 13,
    timeout_seconds: int = 5,
    capture_fn: Callable[[str, Path, int], dict[str, str]] | None = None,
) -> list[dict[str, str]]:
    """Retry prior transient failures, then durably record conservative no-refetch repeat gates."""
    retries, repeats = _job71_baselines(initial_matrix_path, expected_retry_count, expected_repeat_count)
    order = retries + repeats
    existing = _read_isolated_results(output_path)
    expected_ids = {row["source_id"] for row in order}
    if not set(existing).issubset(expected_ids):
        raise ValueError("JOB72R result matrix contains a source outside its frozen baseline")
    capture = capture_fn or capture_source
    for prior in retries:
        source_id = prior["source_id"]
        existing_row = existing.get(source_id)
        if existing_row is not None and (existing_row.get("job72_outcome") != "RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT" or _verified_job72_success(existing_row)):
            continue
        try:
            result = capture(source_id, capture_root, timeout_seconds)
            row = _retry_result_row(prior, result, capture_root)
        except Exception as error:  # Retain one terminal retry result and continue to the next route.
            row = _retry_result_row(prior, {}, capture_root, error)
        existing[source_id] = row
        _atomic_write_rows(output_path, PROSPECTIVE_FIELDS, [existing[item["source_id"]] for item in order if item["source_id"] in existing])
        print(f"{source_id}: {row['job72_outcome']}", flush=True)
    for prior in repeats:
        source_id = prior["source_id"]
        if source_id in existing:
            continue
        row = _not_due_row(prior)
        existing[source_id] = row
        _atomic_write_rows(output_path, PROSPECTIVE_FIELDS, [existing[item["source_id"]] for item in order if item["source_id"] in existing])
        print(f"{source_id}: {row['job72_outcome']}", flush=True)
    return [existing[row["source_id"]] for row in order]


def apply_prospective_evidence_results(
    registry_path: Path, schedule_path: Path, results: list[dict[str, str]],
) -> None:
    """Synchronize only captured retry evidence; record every touched source's next gate."""
    with registry_path.open(encoding="utf-8", newline="") as handle:
        registry_reader = csv.DictReader(handle)
        registry_fields = registry_reader.fieldnames or []
        registry_rows = list(registry_reader)
    by_source = {result["source_id"]: result for result in results}
    for row in registry_rows:
        result = by_source.get(row["source_id"])
        if result is None:
            continue
        if result["job72_outcome"] == "RETRY_CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT":
            row["evidence_path"] = result["metadata_path"]
            if row["forward_status"] != CERTIFIABLE:
                row["automation_feasibility"] = "CAPTURED_PENDING_REPEAT"
                row["forward_status"] = PENDING
                row["exact_blocker"] = "First immutable observation retained after JOB72R retry; additional distinct publication/session observations are strengthening evidence. Require them for certification only when the source-specific contract cannot otherwise establish availability or revision behavior."
        elif result["baseline"] == "A_TRANSIENT_RETRY":
            if row["forward_status"] != CERTIFIABLE:
                row["automation_feasibility"] = "ROUTE_RESOLVED_CAPTURE_PENDING"
                row["forward_status"] = PENDING
                row["exact_blocker"] = f"Exact free route retained; JOB72R {result['job72_outcome']}: {result['error_evidence']}"
    _atomic_write_rows(registry_path, registry_fields, registry_rows)
    with schedule_path.open(encoding="utf-8", newline="") as handle:
        schedule_reader = csv.DictReader(handle)
        schedule_fields = schedule_reader.fieldnames or []
        schedule_rows = list(schedule_reader)
    updated_registry = {row["source_id"]: row for row in registry_rows}
    for row in schedule_rows:
        result = by_source.get(row["source_id"])
        if result is None:
            continue
        row["first_capture_status"] = result["job72_outcome"]
        row["evidence_required"] = result["next_evidence_requirement"]
        row["exact_blocker"] = updated_registry[row["source_id"]]["exact_blocker"]
    _atomic_write_rows(schedule_path, schedule_fields, schedule_rows)


def run_registry(registry_path: Path, capture_root: Path, output_path: Path) -> list[dict[str, str]]:
    with registry_path.open(encoding="utf-8", newline="") as handle:
        source_ids = [row["source_id"] for row in csv.DictReader(handle) if row["automation_feasibility"] == "ROUTE_RESOLVED_CAPTURE_PENDING"]
    results = [capture_source(source_id, capture_root) for source_id in source_ids]
    fields = sorted({key for result in results for key in result})
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader(); writer.writerows(results)
    return results


def apply_bootstrap_results(registry_path: Path, results: list[dict[str, str]]) -> None:
    """Synchronize first-capture or exact-blocker facts without status promotion."""
    with registry_path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames or []
        rows = list(reader)
    by_source = {result["source_id"]: result for result in results}
    for row in rows:
        result = by_source[row["source_id"]]
        certified = row["forward_status"] == CERTIFIABLE
        if result["capture_result"] == "CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT":
            row["product_or_endpoint"] = result["identity"]
            row["evidence_path"] = result["metadata_path"]
            if not certified:
                row["automation_feasibility"] = "CAPTURED_PENDING_REPEAT"
                row["exact_blocker"] = "First immutable observation retained; additional distinct publication/session observations are strengthening evidence. Require them for certification only when the source-specific contract cannot otherwise establish availability or revision behavior."
        else:
            if not certified:
                row["automation_feasibility"] = "BLOCKED_EXACT_ROUTE_UNRESOLVED"
                row["exact_blocker"] = result["exact_blocker"]
        if row["forward_status"] != CERTIFIABLE:
            row["forward_status"] = PENDING
    with registry_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)


def schedule_requirement(frequency: str) -> str:
    requirements = {
        "DAILY": "Capture multiple distinct trading/publication sessions and retain at least one prior-observation re-fetch/revision check where meaningful.",
        "WEEKLY": "Capture distinct actual weekly publication cycles or source-native immutable versions.",
        "MONTHLY": "Capture distinct actual monthly publication cycles or source-native immutable versions.",
        "QUARTERLY": "Capture distinct actual quarterly publication cycles or source-native immutable versions.",
        "EVENT": "Capture multiple actual events, or retain an exact official publication/version contract plus live event observations; otherwise remain pending.",
        "MIXED": "Split by documented underlying cadence; do not treat MIXED itself as certification evidence.",
    }
    return requirements.get(frequency, "Document source cadence before certification evidence is assessed.")


def write_next_observation_schedule(registry_path: Path, bootstrap_path: Path, output_path: Path) -> None:
    with registry_path.open(encoding="utf-8", newline="") as handle:
        sources = list(csv.DictReader(handle))
    with bootstrap_path.open(encoding="utf-8", newline="") as handle:
        bootstrap = {row["source_id"]: row for row in csv.DictReader(handle)}
    rows = []
    for source in sources:
        result = bootstrap[source["source_id"]]
        rows.append({
            "source_id": source["source_id"],
            "frequency": source["frequency"],
            "first_capture_status": result["capture_result"],
            "evidence_required": schedule_requirement(source["frequency"]),
            "next_command": "python -m CODE.research.forward_pit_capture --registry DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv --capture-root DATA/raw/forward_pit --output DATA/derived/project_data_audit/forward_capture_bootstrap_20260914.csv --update-registry",
            "exact_blocker": source["exact_blocker"],
        })
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        fields = list(rows[0]) if rows else ["source_id", "frequency", "first_capture_status", "evidence_required", "next_command", "exact_blocker"]
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, required=True)
    parser.add_argument("--capture-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--isolated-baseline", type=Path)
    parser.add_argument("--prospective-initial-matrix", type=Path)
    parser.add_argument("--expected-retry-count", type=int, default=10)
    parser.add_argument("--expected-repeat-count", type=int, default=13)
    parser.add_argument("--expected-count", type=int, default=23)
    parser.add_argument("--timeout-seconds", type=int, default=5)
    parser.add_argument("--update-registry", action="store_true")
    parser.add_argument("--schedule-output", type=Path)
    args = parser.parse_args()
    if args.prospective_initial_matrix:
        results = run_prospective_evidence_accumulation(
            args.prospective_initial_matrix, args.capture_root, args.output,
            expected_retry_count=args.expected_retry_count,
            expected_repeat_count=args.expected_repeat_count,
            timeout_seconds=args.timeout_seconds,
        )
        if args.update_registry:
            if not args.schedule_output:
                parser.error("--schedule-output is required with --update-registry for prospective accumulation")
            apply_prospective_evidence_results(args.registry, args.schedule_output, results)
        return
    if args.isolated_baseline:
        results = run_isolated_first_capture(
            args.isolated_baseline, args.capture_root, args.output,
            expected_count=args.expected_count, timeout_seconds=args.timeout_seconds,
        )
        if args.update_registry:
            apply_isolated_first_capture_results(args.registry, results)
        if args.schedule_output:
            update_isolated_capture_schedule(args.registry, args.schedule_output, results)
        return
    results = run_registry(args.registry, args.capture_root, args.output)
    if args.update_registry:
        apply_bootstrap_results(args.registry, results)
    if args.schedule_output:
        write_next_observation_schedule(args.registry, args.output, args.schedule_output)


if __name__ == "__main__":
    main()
