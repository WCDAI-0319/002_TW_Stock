"""Pre-label 24-slot contract for JOB56B public-source discovery."""
from __future__ import annotations

import hashlib
import json
from collections import Counter

REQUIRED_FAMILIES = ("credit_liquidity", "positioning_leverage", "market_internals", "global_transmission", "macro_leading", "volatility_tail_risk")

SLOT_OBSERVABLES = {
    "credit_liquidity": ["CBC call-loan mix", "CBC M1B liquidity acceleration", "CBC financial conditions", "Chicago Fed NFCI credit conditions"],
    "positioning_leverage": ["TWSE short-sale ratio", "TWSE foreign ownership concentration", "TWSE margin flow imbalance", "TAIFEX institutional OI imbalance"],
    "market_internals": ["TWSE all-index dispersion", "TWSE index turnover participation", "TWSE new-high/new-low breadth", "TWSE limit-down breadth"],
    "global_transmission": ["CFNAI real-time activity", "US credit impulse", "USD/TWD external stress", "global supply-chain pressure"],
    "macro_leading": ["NDC leading index original release", "NDC PMI new orders", "CBC preliminary FX proceeds/payments", "MOEA industrial production original release"],
    "volatility_tail_risk": ["Cboe VVIX", "Cboe VIX futures curve/OI", "Cboe SKEW", "Cboe VIX9D tail volatility"],
}


def default_broad_slots() -> list[dict]:
    rows = []
    for family, observables in SLOT_OBSERVABLES.items():
        for index, observable in enumerate(observables, start=1):
            rows.append({"slot_id": f"B56B_{family.upper()}_{index:02d}", "family": family, "observable": observable, "thesis": "higher stress or deterioration raises future downside risk", "expected_risk_direction": 1, "uses_2026": False})
    return rows


def freeze_broad_slots(rows: list[dict]) -> dict:
    if len(rows) != 24 or any(row.get("uses_2026") for row in rows):
        raise ValueError("broad discovery requires 24 sealed slots")
    counts = Counter(row.get("family") for row in rows)
    if set(counts) != set(REQUIRED_FAMILIES) or any(counts[family] != 4 for family in REQUIRED_FAMILIES):
        raise ValueError("broad discovery requires four slots per family")
    if len({row.get("slot_id") for row in rows}) != 24:
        raise ValueError("slot IDs must be unique")
    canonical = sorted(rows, key=lambda row: row["slot_id"])
    return {"slot_count": 24, "family_counts": dict(counts), "slots": canonical, "sha256": hashlib.sha256(json.dumps(canonical, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}
