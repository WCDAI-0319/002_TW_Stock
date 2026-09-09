"""Conservative provenance assessment for read-only legacy OHLCV anchors."""

from __future__ import annotations


def assess_anchor_reconciliation(
    legacy_rows: dict[str, tuple[str, str, str, str, str]],
    official_rows: dict[str, tuple[str, str, str, str, str]],
) -> dict[str, object]:
    """Certify only a research proxy when all overlapping OHLCV rows are exact."""
    common = sorted(set(legacy_rows) & set(official_rows))
    exact = [code for code in common if legacy_rows[code] == official_rows[code]]
    mismatches = sorted(set(common) - set(exact))
    status = "PIT_PROXY_RESEARCH_ONLY" if common and not mismatches else "BLOCKED"
    return {
        "status": status,
        "common_count": len(common),
        "exact_match_count": len(exact),
        "mismatch_count": len(mismatches),
        "legacy_only_count": len(set(legacy_rows) - set(official_rows)),
        "official_only_count": len(set(official_rows) - set(legacy_rows)),
        "price_convention": "raw_prices_with_corporate_action_quarantine_required",
    }
