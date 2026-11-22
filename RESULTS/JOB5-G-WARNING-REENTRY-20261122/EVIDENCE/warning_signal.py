"""Fixed seven-pool signal and staged stock-cap overlay."""
import csv
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SPLIT = "2021-12-31"
END = "2025-12-31"
KNOWN = {"GREEN", "YELLOW", "ORANGE", "RED"}
POOLS = tuple(f"P{i}" for i in range(1, 8))
CORE = set(POOLS[:3])
RULE = {
    "warning_min_velocity": 65.0,
    "warning_min_coverage": 0.6,
    "warning_min_pools": 2,
    "warning_factor": 0.90,
    "confirmed_factor": 0.80,
    "probe_factor": 0.95,
    "quiet_closes_before_refill": 2,
    "entry_fee_bps": 35,
    "match_closing_exposure_tolerance_pp": 0.5,
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def optional(value):
    import math
    if value is None or str(value).strip().upper() in ("", "NA", "NAN", "<NA>"):
        return None
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("nonfinite input")
    return number


def measure(row, previous):
    comparable, deteriorating = [], []
    for pool in POOLS[:6]:
        coverage = optional(row[f"{pool.lower()}_valid_weight_coverage"])
        before_cov = optional(previous.get(f"{pool.lower()}_valid_weight_coverage"))
        velocity = optional(row[f"{pool.lower()}_velocity_percentile"])
        risk = optional(row[f"{pool.lower()}_risk"])
        before = optional(previous.get(f"{pool.lower()}_risk"))
        if (None in (coverage, before_cov, velocity, risk, before)
                or min(coverage, before_cov) < RULE["warning_min_coverage"]):
            continue
        comparable.append(pool)
        if risk > before and velocity >= RULE["warning_min_velocity"]:
            deteriorating.append(pool)
    known = len(comparable) >= RULE["warning_min_pools"] and bool(CORE.intersection(comparable))
    warning = ((len(deteriorating) >= RULE["warning_min_pools"] and
                bool(CORE.intersection(deteriorating))) if known else None)
    return warning, comparable, deteriorating


def cap_of(row):
    return optional(row.get("current_cap")) if row.get("g_state") in KNOWN else None


def signals(rows):
    from CODE.job5.win_drawdown_entry_exposure import RiskState
    base = RiskState()
    previous = {}
    factor = 1.0
    quiet_count = 0
    for row in rows:
        day = row["decision_date"]
        cap = cap_of(row)
        prior_cap = cap_of(previous)
        cap_drop = cap is not None and prior_cap is not None and cap < prior_cap
        base_active = base.update(cap)
        warning, comparable, deteriorating = measure(row, previous)
        quiet = bool(warning is False and cap is not None and cap > 0
                     and prior_cap is not None and cap >= prior_cap)
        observable = warning is not None or factor < 1
        if cap is None:
            phase, quiet_count = "UNKNOWN_G", 0
        elif cap == 0:
            phase, quiet_count = "HARD_ZERO", 0
            if observable:
                factor = RULE["confirmed_factor"]
        elif base_active:
            phase, quiet_count = "CONFIRMED", 0
            if observable:
                factor = RULE["confirmed_factor"]
        elif warning is True:
            phase, quiet_count = "EARLY_WARNING", 0
            factor = min(factor, RULE["warning_factor"])
        else:
            quiet_count = quiet_count + 1 if quiet else 0
            if quiet_count >= RULE["quiet_closes_before_refill"] and factor < 1:
                ladder = (RULE["warning_factor"], RULE["probe_factor"], 1.0)
                factor = next(level for level in ladder if level > factor)
            phase = "NORMAL" if factor == 1 else "STAGED" if quiet else "WAIT"
        legacy_factor = RULE["confirmed_factor"] if base_active else 1.0
        candidate_factor = min(factor, legacy_factor)
        original = None if cap is None else cap * legacy_factor
        yield dict(decision=day, g_state=row.get("g_state", "NA"), native_cap=cap,
                   original_overlay_cap=original, candidate_cap=None if cap is None else cap * candidate_factor,
                   candidate_factor=candidate_factor, additional_factor=factor, phase=phase, confirmation=base_active or cap == 0,
                   observed_cap_drop=cap_drop, warning=warning, quiet=quiet,
                   participating=deteriorating, comparable=comparable, quiet_closes=quiet_count)
        previous = row


def load_archived(repo, through):
    from CODE.research.job4_rotation_replay import G_PATH
    from itertools import takewhile
    if through > END:
        raise ValueError("historical replay stops in 2025")
    with (repo / G_PATH).open(encoding="utf-8-sig", newline="") as file:
        return list(takewhile(lambda r: r["decision_date"] <= through, csv.DictReader(file)))
