"""Retired JOB68R seed builder retained only as historical implementation context."""

from __future__ import annotations

import csv
import hashlib
from pathlib import Path

from CODE.research.project_data_audit import DEPENDENCY_FIELDS, SOURCE_FIELDS, write_derived_matrices


ROOT = Path(__file__).resolve().parents[2]
G_MANIFEST = ROOT / "MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv"
OUTPUT = ROOT / "DATA"


def _source(source_id: str, provider: str, endpoint: str, frequency: str, evidence: str, blocker: str) -> dict[str, str]:
    return {
        "source_id": source_id, "provider": provider, "product_or_endpoint": endpoint,
        "access_class": "FREE_PUBLIC", "frequency": frequency, "required_fields": "see dependency record",
        "units": "see source contract", "coverage": "as documented by canonical authority",
        "publication_semantics": "prospective publication timing not yet observed under JOB68R capture",
        "revision_risk": "requires prospective observation", "raw_snapshot_capable": "YES",
        "acquisition_timestamp_capable": "YES", "published_timestamp_capable": "PENDING_EVIDENCE",
        "available_at_rule": "conservative source-specific next-decision use pending evidence",
        "schema_version_evidence": "canonical authority pointer", "missing_outage_rule": "FAIL_CLOSED",
        "automation_feasibility": "PENDING_EVIDENCE", "evidence_path": evidence,
        "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "exact_blocker": blocker,
    }


def _dependency(identifier: str, module: str, component: str, name: str, role: str, authority: str, sources: str, *, upstream: str = "", derived: bool = False, notes: str = "") -> dict[str, str]:
    return {
        "dependency_id": identifier, "module": module, "component": component, "name": name,
        "role": role, "is_derived": "YES" if derived else "NO", "upstream_dependency_ids": upstream,
        "current_authority_path": authority, "current_use_state": "CURRENT", "forward_source_ids": sources,
        "forward_status": "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE", "historical_status": "HISTORICAL_FAIL",
        "semantic_continuity_status": "FAIL", "operational_state": "BLOCKED",
        "notes": notes or "No frequency-appropriate free prospective evidence bundle is retained under the new project policy.",
    }


def _consumer_scopes(row: dict[str, str]) -> str:
    """Derive the GOV69 functional consumer scope from a fixed dependency role."""
    identifier = row["dependency_id"]
    module = row["module"]
    if identifier == "M50_HOLD_EXIT_STATE":
        return "Profit:Monster50;Exit:Monster50"
    if module == "Monster50":
        return "Select:Monster50;Entry:Monster50"
    if identifier == "R20_D46_EXIT":
        return "Profit:Rapid20;Exit:Rapid20"
    if module == "Rapid20":
        return "Select:Rapid20;Entry:Rapid20"
    if module == "TW_G":
        return "G / Market Safety:TW-G"
    if module == "Crash":
        return "Crash"
    if module == "Recovery":
        return "Recovery"
    if module == "Execution":
        return "Portfolio / Execution"
    if module == "Evaluation":
        return "EVALUATION_ONLY_EXCLUDED"
    raise ValueError(f"no functional consumer scope for {identifier}")


def main() -> None:
    raise RuntimeError(
        "RETIRED_ENTRYPOINT: this JOB68R seed builder can overwrite canonical "
        "source/PIT facts. Audit the existing DATA manifests through "
        "tools/run_project_data_audit.ps1; a separately authorized data "
        "transaction is required to rebuild canonical inventory."
    )

    sources: dict[str, dict[str, str]] = {}
    raw_sources = [
        ("SRC_TWSE_LIVE_MARKET", "TWSE", "live listed-market/0050 public route", "DAILY", "DATA/SOURCE_MANIFEST.md"),
        ("SRC_TWSE_CA_TERMS", "TWSE/MOPS", "corporate-action entitlement-term route", "EVENT", "MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md"),
        ("SRC_TWSE_DATED_UNIVERSE", "TWSE/TPEx", "dated listing/industry/lifecycle route", "DAILY", "DATA/SOURCE_MANIFEST.md"),
        ("SRC_TWSE_MONTHLY_REVENUE", "MOPS", "monthly revenue publication route", "MONTHLY", "DATA/DATA_CATALOG.md"),
        ("SRC_TWG_GLOBAL_MACRO", "official/free provider family", "TW-G macro/market source family", "MIXED", "MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md"),
    ]
    for source_id, provider, endpoint, frequency, evidence in raw_sources:
        sources[source_id] = _source(source_id, provider, endpoint, frequency, evidence, "Deterministic prospective reconstruction capability has not yet been reconciled for this source.")

    rows = [
        _dependency("M50_RAW_MARKET_BENCHMARK", "Monster50", "Universe_Select_Entry", "raw market and 0050 benchmark", "DECISION_TIME", "MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json", "SRC_TWSE_LIVE_MARKET"),
        _dependency("M50_DATED_INDUSTRY", "Monster50", "Universe_Select_Entry", "dated industry/lifecycle membership", "DECISION_TIME", "MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json", "SRC_TWSE_DATED_UNIVERSE"),
        _dependency("M50_CA_ACCOUNTING", "Monster50", "Execution_Accounting", "corporate action entitlement and price convention", "EXECUTION_ACCOUNTING", "MODEL/Monster50/MONSTER50_CA_PATH_CONVENTION.md", "SRC_TWSE_CA_TERMS"),
        _dependency("M50_D31_D36_GENERATOR", "Monster50", "Select_Entry", "fresh transparent D31/D36 generator", "DECISION_TIME", "MODEL/Monster50/MONSTER50_D31_D36_RESEARCH_PROTOCOL.md", "SRC_TWSE_LIVE_MARKET;SRC_TWSE_DATED_UNIVERSE", upstream="M50_RAW_MARKET_BENCHMARK;M50_DATED_INDUSTRY;M50_CA_ACCOUNTING", derived=True),
        _dependency("M50_HOLD_EXIT_STATE", "Monster50", "Profit_Exit", "observed position price state", "EXECUTION_ACCOUNTING", "MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json", "SRC_TWSE_LIVE_MARKET", upstream="M50_RAW_MARKET_BENCHMARK;M50_CA_ACCOUNTING", derived=True),
        _dependency("R20_RAW_MARKET_BENCHMARK", "Rapid20", "Generator", "raw OHLCV and 0050 continuity", "DECISION_TIME", "MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md", "SRC_TWSE_LIVE_MARKET"),
        _dependency("R20_LIFECYCLE_CA", "Rapid20", "Generator", "lifecycle and CA quarantine", "DECISION_TIME", "MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md", "SRC_TWSE_DATED_UNIVERSE;SRC_TWSE_CA_TERMS"),
        _dependency("R20_PRIOR_YEAR_THRESHOLDS", "Rapid20", "Generator", "strict-prior threshold stream", "DECISION_TIME", "MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md", "SRC_TWSE_LIVE_MARKET", upstream="R20_RAW_MARKET_BENCHMARK;R20_LIFECYCLE_CA", derived=True),
        _dependency("R20_D32_D36_ENTRY", "Rapid20", "Select_Entry", "outcome-safe entry reconstruction", "DECISION_TIME", "MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md", "SRC_TWSE_LIVE_MARKET", upstream="R20_PRIOR_YEAR_THRESHOLDS", derived=True),
        _dependency("R20_D46_EXIT", "Rapid20", "Profit_Exit", "observed exit path", "EXECUTION_ACCOUNTING", "MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md", "SRC_TWSE_LIVE_MARKET", upstream="R20_D32_D36_ENTRY", derived=True),
        _dependency("CRASH_D5_RAW", "Crash", "D5_Features", "0050 and market breadth inputs", "DECISION_TIME", "MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml", "SRC_TWSE_LIVE_MARKET;SRC_TWSE_DATED_UNIVERSE"),
        _dependency("CRASH_D7_STAGE", "Crash", "D7_Permission", "generated crash/recovery stage", "DECISION_TIME", "MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml", "SRC_TWSE_LIVE_MARKET", upstream="CRASH_D5_RAW", derived=True),
        _dependency("RECOVERY_D7_STATE", "Recovery", "Recovery_State", "D7 recovery confirmation", "DECISION_TIME", "MODEL/ARCHITECTURE.md", "SRC_TWSE_LIVE_MARKET", upstream="CRASH_D7_STAGE", derived=True),
        _dependency("EXECUTION_TRADING_CALENDAR", "Execution", "Execution", "tradable sessions and next-open execution", "EXECUTION_ACCOUNTING", "MODEL/ARCHITECTURE.md", "SRC_TWSE_LIVE_MARKET"),
        _dependency("EXECUTION_ACCOUNTING", "Execution", "Accounting", "fills and corporate-action accounting", "EXECUTION_ACCOUNTING", "MODEL/ARCHITECTURE.md", "SRC_TWSE_LIVE_MARKET;SRC_TWSE_CA_TERMS", upstream="EXECUTION_TRADING_CALENDAR;M50_CA_ACCOUNTING", derived=True),
        _dependency("EVALUATION_0050", "Evaluation", "Benchmark", "official benchmark comparison", "EVALUATION_ONLY", "MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml", "SRC_TWSE_LIVE_MARKET"),
    ]

    with G_MANIFEST.open(encoding="utf-8", newline="") as handle:
        g_rows = list(csv.DictReader(handle))
    for sensor in g_rows:
        series = sensor["current_series_id"].strip() or sensor["sensor_id"]
        source_id = "SRC_TWG_" + "".join(character if character.isalnum() else "_" for character in series)
        if source_id not in sources:
            sources[source_id] = _source(source_id, "TW-G documented source family", series, "MIXED", "MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv", "Deterministic prospective reconstruction capability has not yet been reconciled for this exact G sensor source.")
        rows.append(_dependency(
            "G_SENSOR_" + sensor["sensor_id"].replace(".", "_"), "TW_G", "G_SENSOR", sensor["original_semantics"], "DECISION_TIME",
            "MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv", source_id,
            notes=f"{sensor['sensor_id']} {sensor['lineage_kind']}/{sensor['source_pit_integrity']}; forward evidence must be established independently.",
        ))
    g_ids = ";".join(row["dependency_id"] for row in rows if row["module"] == "TW_G")
    rows.append(_dependency("TWG_STATE_ENGINE", "TW_G", "State_Engine", "pool risk, breadth, and G state", "DECISION_TIME", "MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md", "SRC_TWG_GLOBAL_MACRO", upstream=g_ids, derived=True))
    for row in rows:
        row["consumer_scopes"] = _consumer_scopes(row)

    _write(OUTPUT / "PROJECT_DATA_DEPENDENCY_MANIFEST.csv", DEPENDENCY_FIELDS, rows)
    _write(OUTPUT / "PROJECT_FORWARD_SOURCE_REGISTRY.csv", SOURCE_FIELDS, list(sources.values()))
    derived = OUTPUT / "derived" / "project_data_audit"
    write_derived_matrices(rows, sources, derived)
    evidence = OUTPUT / "derived" / "project_data_audit" / "inventory_evidence.md"
    pointers = [
        "MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml", "MODEL/ARCHITECTURE.md",
        "MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json", "MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md",
        "MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md", "MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv",
        "MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md",
    ]
    lines = ["# JOB68R Inventory Evidence", "", "| Authority path | SHA-256 | Dependency scope |", "| --- | --- | --- |"]
    for pointer in pointers:
        digest = hashlib.sha256((ROOT / pointer).read_bytes()).hexdigest()
        scope = "G69 sensors" if pointer.endswith("SENSOR_INTEGRITY_MANIFEST.csv") else "current dependency inventory"
        lines.append(f"| `{pointer}` | `{digest}` | {scope} |")
    evidence.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write(path: Path, fields: list[str], rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader(); writer.writerows(rows)


if __name__ == "__main__":
    main()
