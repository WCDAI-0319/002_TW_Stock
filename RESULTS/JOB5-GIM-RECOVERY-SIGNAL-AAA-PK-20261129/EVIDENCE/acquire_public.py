"""Acquire bounded public source files into the ignored local research path."""
from concurrent.futures import ThreadPoolExecutor
import csv
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from urllib.parse import urlencode
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[3]
LOCAL = ROOT / "DATA/local/job5-aaa-recovery"
WARMUP = "2016-11-28"
ICE_START = "2023-11-28"
END = "2025-12-31"
DAAA = "DAAA"
ICE = "BAMLC0A1CAAAEY"


def download(url, *, data=None):
    args = ["curl.exe", "--fail", "--silent", "--show-error", "--location", "--max-time", "40"]
    if data is not None:
        args += ["-H", "Content-Type: application/x-www-form-urlencoded", "--data-binary", "@-"]
    return subprocess.run([*args, url], input=data, capture_output=True, check=True).stdout


def vintage_dates(url, start):
    html = download(url)
    selector = re.search(rb'<select id="form_selected_vintage_dates".*?</select>', html, re.S)
    if selector is None:
        raise ValueError("ALFRED Vintage date form missing")
    dates = [value.decode("ascii") for value in re.findall(rb'<option value="(\d{4}-\d\d-\d\d)"', selector.group())]
    return sorted({value for value in dates if start <= value <= END})


def pull_batch(series, start, url, mode, dates):
    form = {"form[units]": "lin", "form[obs_start_date]": start, "form[obs_end_date]": END,
            "form[file_type]": str(mode), "form[file_format]": "csv", "form[download_data]": ""}
    fields = list(form.items())
    if series == ICE:
        fields.append(("form[entered_vintage_dates]", " ".join(dates)))
    else:
        fields.extend(("form[selected_vintage_dates][]", value) for value in dates)
    archive = download(url, data=urlencode(fields).encode())
    with ZipFile(BytesIO(archive)) as payload:
        name, = [name for name in payload.namelist() if name.endswith(".csv")]
        reader = csv.DictReader(payload.read(name).decode("utf-8-sig").splitlines())
        expected = ["period_start_date", series, "realtime_start_date"]
        if mode == 1:
            expected.append("realtime_end_date")
        if reader.fieldnames != expected:
            raise ValueError(f"unexpected {series} observation header")
        records = list(reader)
    for row in records:
        if not start <= row["period_start_date"] <= END:
            raise ValueError("observation outside authorized dates")
        if mode == 4 and row["realtime_start_date"] not in dates:
            raise ValueError("unexpected first release date")
    label = "initial" if mode == 4 else "all-real-time"
    target = LOCAL / f"{series}-{label}-{dates[0]}-{dates[-1]}.zip"
    target.write_bytes(archive)
    receipt = dict(first=dates[0], last=dates[-1], vintage_dates=len(dates),
                   rows=len(records), sha256=sha256(archive).hexdigest(), file=target.name)
    return records, receipt


def pull_archive(series, mode):
    start = ICE_START if series == ICE else WARMUP
    url = "https://alfred.stlouisfed.org/series/downloaddata?seid=" + series
    dates = vintage_dates(url, start)
    size = 35 if series == ICE else 300
    groups = [dates[pos:pos+size] for pos in range(0, len(dates), size)]
    with ThreadPoolExecutor(max_workers=3) as pool:
        payloads = list(pool.map(lambda group: pull_batch(series, start, url, mode, group), groups))
    distinct = {tuple(row.items()) for rows, _ in payloads for row in rows}
    merged = [dict(row) for row in sorted(distinct)]
    if not merged:
        raise ValueError(f"no archive rows for {series}")
    if mode == 4 and len({row["period_start_date"] for row in merged}) != len(merged):
        raise ValueError("competing initial values")
    label = "initial" if mode == 4 else "all-real-time"
    with (LOCAL / f"{series}-{label}.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(merged[0]))
        writer.writeheader()
        writer.writerows(merged)
    return [receipt for _, receipt in payloads]


def main():
    LOCAL.mkdir(exist_ok=True, parents=True)
    for series in ("SP500", DAAA, ICE):
        params = urlencode(dict(id=series, cosd=WARMUP, coed=END))
        content = download("https://fred.stlouisfed.org/graph/fredgraph.csv?" + params)
        if content.splitlines()[0].decode("utf-8-sig") != f"observation_date,{series}":
            raise ValueError(f"unexpected {series} format")
        (LOCAL / f"{series}.csv").write_bytes(content)
    for series, mode, name in ((DAAA, 4, "initial-provenance"), (ICE, 4, "ice-initial-provenance"),
                               (DAAA, 1, "all-real-time-provenance")):
        summary = {series: pull_archive(series, mode)}
        (LOCAL / f"{name}.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
        print(series, mode, len(summary[series]), "batches")


if __name__ == "__main__":
    main()
