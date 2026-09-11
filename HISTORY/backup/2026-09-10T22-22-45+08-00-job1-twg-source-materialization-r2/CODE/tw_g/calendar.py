"""Read the historical Taiwan trading calendar from protected nested archives."""

from __future__ import annotations

import hashlib
import io
from pathlib import Path
from typing import Sequence
import zipfile

import pandas as pd


def load_legacy_taiwan_calendar(archive_paths: Sequence[Path], years: Sequence[int]) -> tuple[list[str], dict[str, str]]:
    dates: set[str] = set()
    hashes = {path.name: _sha256(path) for path in archive_paths}
    for year in years:
        member_suffix = f"yearly_{year}.zip"
        matches: list[tuple[Path, str]] = []
        for archive_path in archive_paths:
            with zipfile.ZipFile(archive_path) as outer:
                matches.extend((archive_path, name) for name in outer.namelist() if name.endswith(member_suffix))
        if len(matches) != 1:
            raise ValueError(f"no unique nested market archive for {year}: {matches}")
        archive_path, member_name = matches[0]
        with zipfile.ZipFile(archive_path) as outer:
            inner_bytes = outer.read(member_name)
        with zipfile.ZipFile(io.BytesIO(inner_bytes)) as annual:
            csv_name = f"yearly_{year}.csv"
            if csv_name not in annual.namelist():
                raise ValueError(f"annual archive has no {csv_name}")
            with annual.open(csv_name) as handle:
                rows = pd.read_csv(handle, usecols=["date"], dtype={"date": "string"})
        parsed = pd.to_datetime(rows["date"].astype(str), format="%Y%m%d", errors="raise")
        dates.update(parsed.dt.strftime("%Y-%m-%d"))
    ordered = sorted(dates)
    if any(date.startswith("2026") for date in ordered):
        raise ValueError("2026 dates are prohibited from the Job 1 historical calendar")
    return ordered, hashes


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()
