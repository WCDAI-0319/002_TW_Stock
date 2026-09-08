"""Fail-closed source gate for formal Monster50 scanner assembly."""

from __future__ import annotations


REQUIRED_CERTIFIED = (
    "historical_industry_membership",
    "semiconductor_type1_taxonomy",
    "industry_multiplier_ledger",
    "corporate_action_truth",
)
ALLOWED_REVENUE_STATUSES = {"PIT_AMBER", "PIT_CERTIFIED"}


def evaluate_prerequisites(source_statuses: dict[str, str]) -> dict[str, object]:
    """Return formal-scanner eligibility without substituting missing source truth."""
    blocking_requirements = [
        requirement
        for requirement in REQUIRED_CERTIFIED
        if source_statuses.get(requirement) != "PIT_CERTIFIED"
    ]
    if source_statuses.get("monthly_revenue_vintage") not in ALLOWED_REVENUE_STATUSES:
        blocking_requirements.append("monthly_revenue_vintage")

    status = "READY" if not blocking_requirements else "BLOCKED"
    return {
        "status": status,
        "formal_scanner": "ELIGIBLE" if status == "READY" else "BLOCKED",
        "blocking_requirements": blocking_requirements,
    }
