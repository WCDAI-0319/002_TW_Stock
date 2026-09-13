"""Persist the pre-label external public-source discovery record for JOB56B."""
from __future__ import annotations

import json
from pathlib import Path

from CODE.tw_g.g5_broad_discovery import default_broad_slots, freeze_broad_slots

TASK_ID = "JOB56B-G5-BROAD-FREE-DISCOVERY-20260913"
ROUTES = {
    "credit_liquidity": ["https://www.cbc.gov.tw/en/cp-535-1059-E918E-2.html", "https://fred.stlouisfed.org/release?rid=221"],
    "positioning_leverage": ["https://wwwc.twse.com.tw/en/trading/margin/mi-margn.html", "https://www.twse.com.tw/en/trading/historical/twtasu.html"],
    "market_internals": ["https://www.twse.com.tw/en/trading/historical/bfiamu.html"],
    "global_transmission": ["https://www.chicagofed.org/research/data/cfnai/historical-data", "https://www.newyorkfed.org/newsevents/news/research/2022/20220518"],
    "macro_leading": ["https://www.ndc.gov.tw/en/nc_199_39711", "https://www.ndc.gov.tw/en/nc_203_40185", "https://www.cbc.gov.tw/en/lp-707-2.html"],
    "volatility_tail_risk": ["https://www.cboe.com/tradable-products/vix/vix-historical-data", "https://www.cboe.com/markets/us/futures/market-statistics/historical-data/futures/"],
}


def run(root: Path) -> dict:
    frozen = freeze_broad_slots(default_broad_slots())
    rows = []
    for slot in frozen["slots"]:
        family = slot["family"]
        rows.append({**slot, "access_class": "PUBLIC_FREE", "source_routes_checked": ROUTES[family], "search_status": "PROVISIONAL_SOURCE_ROUTE" if family in {"credit_liquidity", "positioning_leverage", "macro_leading", "volatility_tail_risk"} else "REJECT_OR_NEEDS_PIT", "terminal_reason": "no preserved 2017-2025 raw hash, dated vintage chain, causal available_at, and deterministic replay yet", "uses_2026": False})
    artifact = {"task_id": TASK_ID, "label_access_before_freeze": False, "external_discovery_executed": True, "slot_freeze": frozen, "rows": rows, "source_policy": "OFFICIAL_PREFERRED + VERIFIED_NON_OFFICIAL_FALLBACK"}
    path = root / "RESULTS/JOB56B_STAGE0_BROAD_DISCOVERY_FREEZE_20260913.json"
    path.write_text(json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return artifact


if __name__ == "__main__":
    print(json.dumps(run(Path(".")), sort_keys=True))
