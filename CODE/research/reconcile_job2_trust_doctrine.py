"""Apply the Job2 source-specific forward-PIT reconciliation doctrine.

This module evaluates source evidence only.  It never uses strategy outcomes,
does not define a sensor economic construct, and does not construct G states.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TrustVerdict:
    forward_status: str
    historical_status: str
    basis: str


def assess_forward_chain(
    *,
    source_identity: bool,
    deterministic_replay: bool,
    immutable_provenance: bool,
    conservative_available_at: bool,
    schema_and_units: bool,
    fail_closed_revision_and_missing: bool,
    historical_continuity: bool,
    source_specific_stricter_reason: str | None,
) -> TrustVerdict:
    """Fail closed unless one complete, source-specific chain is evidenced.

    Repeated future captures strengthen confidence but are not a generic gate.
    A documented unresolved source-specific risk remains a hard stop.
    """
    if source_specific_stricter_reason:
        return TrustVerdict(
            "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
            "HISTORICAL_FAIL",
            "SOURCE_SPECIFIC_GAP",
        )
    complete = all(
        (
            source_identity,
            deterministic_replay,
            immutable_provenance,
            conservative_available_at,
            schema_and_units,
            fail_closed_revision_and_missing,
            historical_continuity,
        )
    )
    if complete:
        return TrustVerdict(
            "FORWARD_PIT_CERTIFIABLE",
            "HISTORICAL_VERIFIED_RECONSTRUCTION",
            "ONE_COMPLETE_CHAIN_SUFFICIENT",
        )
    return TrustVerdict(
        "FORWARD_PIT_CAPABLE_PENDING_EVIDENCE",
        "HISTORICAL_FAIL",
        "INCOMPLETE_CHAIN",
    )
