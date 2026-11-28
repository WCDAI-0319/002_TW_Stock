"""Decision audit for the research-only AAA recovery comparison.

Never constructs trading targets. A confirmed trigger on a non-vetoed session
needs the original eligibility window and a matched replay before acceptance.
"""
from __future__ import annotations

from bisect import bisect_right
import csv
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


try:
    NEW_YORK = ZoneInfo("America/New_York")
except ZoneInfoNotFoundError:
    NEW_YORK = None
TAIPEI = timezone(timedelta(hours=8), "Asia/Taipei")
START = date(2016, 11, 28)
END = date(2025, 12, 31)
R2_CAP = Decimal(".65")


@dataclass(frozen=True)
class Observation:
    value: Decimal
    available_at: datetime


@dataclass(frozen=True)
class Pair:
    days: tuple[date, date]
    ratios: tuple[Decimal | None, Decimal | None]
    signal: str
    blocked_by_known_value: bool


def new_york_at(day: date, wall_time: time) -> datetime:
    if NEW_YORK is not None:
        return datetime.combine(day, wall_time, NEW_YORK)
    # The U.S. rule is stable over the audited dates. This fallback covers
    # export midnight and market close on hosts without an IANA database.
    if not START <= day <= END + timedelta(days=1) or 1 <= wall_time.hour < 3:
        raise ValueError("IANA timezone required outside the audited clock")
    spring = date(day.year, 3, 8)
    autumn = date(day.year, 11, 1)
    spring += timedelta(days=(6 - spring.weekday()) % 7)
    autumn += timedelta(days=(6 - autumn.weekday()) % 7)
    daylight = ((spring, time(2)) <= (day, wall_time) < (autumn, time(2)))
    return datetime.combine(day, wall_time, timezone(timedelta(hours=-4 if daylight else -5)))


def us_close(day: date) -> datetime:
    """Normal close is also a conservative upper bound on early closes."""
    return new_york_at(day, time(16))


def taipei_preopen(day: date) -> datetime:
    if not START <= day <= END:
        raise ValueError("research data must end by 2025-12-31")
    return datetime.combine(day, time(8, 30), TAIPEI)


def load_public_csv(path: Path, series: str, *, first_release=False):
    """Read an ALFRED first-release extract or the current FRED daily CSV."""
    day_field = "period_start_date" if first_release else "observation_date"
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        rows = {}
        for row in reader:
            day = date.fromisoformat(row[day_field])
            if not START <= day <= END:
                raise ValueError(f"out-of-window {series} date {day}")
            value = row[series].strip()
            if value in {"", "."}:
                continue
            parsed = Decimal(value)
            if day in rows or not parsed.is_finite() or parsed <= 0:
                raise ValueError(f"invalid or duplicate {series} observation {day}")
            available_at = us_close(day)
            if first_release:
                release = date.fromisoformat(row["realtime_start_date"])
                if not day <= release <= END:
                    raise ValueError(f"invalid or out-of-window {series} release date {release}")
                # The archive proves only a New York release date. Conservatively
                # advance to the next New York midnight, with no assumed hour.
                available_at = new_york_at(release + timedelta(days=1), time())
            rows[day] = Observation(parsed, available_at)
    return rows


def pair_result(first: Decimal | None, second: Decimal | None) -> tuple[str, bool]:
    blocked = any(value is not None and value > 1 for value in (first, second))
    if first is None or second is None:
        return "UNKNOWN", blocked
    return ("FALSE" if blocked else "TRUE"), blocked


def observe_pair(days, closes, yields, cutoff=None) -> Pair:
    def ratio(day):
        close, rate = closes.get(day), yields.get(day)
        if close is None or rate is None:
            return None
        if cutoff is not None and max(close.available_at, rate.available_at) > cutoff:
            return None
        return close.value * rate.value / 4000

    first, second = days
    if first >= second:
        raise ValueError("expected increasing U.S. session pair")
    ratios = ratio(first), ratio(second)
    signal, blocked = pair_result(*ratios)
    return Pair((first, second), ratios, signal, blocked)


def asof_pair(sessions, closes, yields, cutoff, *, session_delay=0) -> Pair | None:
    """Look at consecutive exchange sessions, without bridging missing yield days."""
    if session_delay < 0:
        raise ValueError("publication delay must be nonnegative")
    end = bisect_right(sessions, cutoff) - session_delay
    if end < 2:
        return None
    days = tuple(moment.date() for moment in sessions[end - 2:end])
    return observe_pair(days, closes, yields, cutoff)


def compare_targets(state, cap, r2_marker, aaa_signal):
    """Return G0/G1/G2 route identity and the auditable decision reason."""
    if state == "RED":
        return "NATIVE", "NATIVE", "NATIVE", "HARD_RED"
    if state == "NA" or cap is None:
        return "NATIVE", "NATIVE", "NATIVE", "NATIVE_FAIL_CLOSED"
    native_r2 = cap == R2_CAP
    if native_r2 != (r2_marker is True):
        raise ValueError("native cap and R2 marker disagree")
    if native_r2:
        if aaa_signal == "TRUE":
            return "R2", "R2", "R2", "AAA_AND_R2_SAME_SESSION"
        return "R2", "NO_R2", "R2", "REPLACEMENT_DIFFERS"
    if aaa_signal == "TRUE":
        return "NATIVE", "CHECK_WINDOW", "CHECK_WINDOW", "AAA_WINDOW_UNVERIFIED"
    reason = "AAA_UNCONFIRMED" if aaa_signal == "UNKNOWN" else "NO_AAA_SIGNAL"
    return "NATIVE", "NATIVE", "NATIVE", reason
