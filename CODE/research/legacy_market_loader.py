"""Read normalized market rows from the protected Run One nested archives."""

from __future__ import annotations

import io
from pathlib import Path
import zipfile

import pandas as pd


REQUIRED_COLUMNS = ["date", "code", "name", "volume", "open", "high", "low", "close"]


def load_nested_yearly_market_csv(outer_archive_path: Path, year: int) -> pd.DataFrame:
    """Load one annual market CSV without extracting or mutating its archive.

    This reader is intentionally limited to the known annual-member layout in
    Run One's legacy source package.  Its output is a research proxy and carries
    no source or PIT promotion by itself.
    """
    member_name = f"yearly_{year}.zip"
    with zipfile.ZipFile(outer_archive_path) as outer:
        outer_members = [entry for entry in outer.namelist() if entry.endswith(member_name)]
        if len(outer_members) != 1:
            raise ValueError(f"outer archive has no unique {year} annual member")
        inner_bytes = outer.read(outer_members[0])
    with zipfile.ZipFile(io.BytesIO(inner_bytes)) as inner:
        csv_name = f"yearly_{year}.csv"
        if csv_name not in inner.namelist():
            raise ValueError(f"annual archive has no {csv_name}")
        with inner.open(csv_name) as handle:
            rows = pd.read_csv(handle, dtype={"date": "string", "code": "string", "name": "string"})
    missing = [column for column in REQUIRED_COLUMNS if column not in rows.columns]
    if missing:
        raise ValueError(f"annual market CSV missing columns: {missing}")
    result = rows[REQUIRED_COLUMNS].copy()
    result["date"] = pd.to_datetime(result["date"].astype(str), format="%Y%m%d", errors="raise").dt.strftime("%Y-%m-%d")
    result["code"] = result["code"].astype(str).str.zfill(4)
    for column in ["volume", "open", "high", "low", "close"]:
        result[column] = pd.to_numeric(result[column].astype(str).str.replace(",", "", regex=False), errors="coerce")
    return result.dropna(subset=["date", "code", "close", "volume"]).reset_index(drop=True)
