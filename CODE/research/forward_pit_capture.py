"""Append-only prospective capture bootstrap for project-wide free source routes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen


PENDING = "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE"
UNRESOLVED = "NOT_ATTEMPTED_AUTHORITY_ENDPOINT_UNRESOLVED"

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
    except (HTTPError, URLError, TimeoutError, OSError) as error:
        return {
            **route,
            "capture_result": "ATTEMPT_FAILED_NETWORK_OR_HTTP",
            "retrieved_at": retrieved_at,
            "exact_blocker": f"Live request failed without retained payload: {error}",
        }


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
        if result["capture_result"] == "CAPTURED_FIRST_OBSERVATION_PENDING_REPEAT":
            row["product_or_endpoint"] = result["identity"]
            row["evidence_path"] = result["metadata_path"]
            row["automation_feasibility"] = "CAPTURED_PENDING_REPEAT"
            row["exact_blocker"] = "First immutable observation retained; additional distinct publication/session observations and revision checks remain required before certification."
        else:
            row["automation_feasibility"] = "BLOCKED_EXACT_ROUTE_UNRESOLVED"
            row["exact_blocker"] = result["exact_blocker"]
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
    parser.add_argument("--update-registry", action="store_true")
    parser.add_argument("--schedule-output", type=Path)
    args = parser.parse_args()
    results = run_registry(args.registry, args.capture_root, args.output)
    if args.update_registry:
        apply_bootstrap_results(args.registry, results)
    if args.schedule_output:
        write_next_observation_schedule(args.registry, args.output, args.schedule_output)


if __name__ == "__main__":
    main()
