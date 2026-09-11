"""Run the approved Job 1 TW-G historical daily materialization."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import zipfile
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from CODE.tw_g.calendar import load_legacy_taiwan_calendar
from CODE.tw_g.materialize import materialize_foundation, sha256_file
from CODE.tw_g.sources import (
    parse_cbc_call_loan,
    parse_cbc_discount_rate,
    parse_cbc_usdtwd,
    parse_cboe_vix,
    parse_cboe_vix3m,
    parse_fred_series,
    parse_nasdaq_history,
    parse_dgbas_cpi_ods,
    parse_dgbas_manpower_ods,
    parse_twse_monthly_market,
    parse_twse_taiex_ohlc,
    build_taiex_p1_risks,
)


TRUSTED_INPUT_SHA256 = {
    "fred_daily_l1_panel.csv": "a6e3f0a534b55fe8298c7339da5e0d6857f5d40f713332b94387ed3d5e21a1e2",
    "tw_g_source_certification_final.csv": "90645dda9b8e7908d69380580893d9151772ddf253b42c0ac55834874a46813e",
    "run_one_read_only/01_Raw_Market_2017_2021.zip": "1711dff8eed15fcc9493343d7cd0792ac856a3065d235746943bb57f020079ca",
    "run_one_read_only/02_Raw_Market_2022_2025.zip": "b4aaa9258bc351569c023f6ee896802c6000718cec7b79ef618116474f58277a",
}
ROUND2_TRUSTED_INPUT_SHA256 = {
    "cbc_usdtwd_2017.html": "cf8791e0d440da00d74db102b350aea2d1df9bafae58ab04e5b2044fc809ae11",
    "cbc_usdtwd_2018.html": "63a2d3636862bf87ecc74fc87039a2e34c7809f32c063616f639342808c3bf9a",
    "cbc_usdtwd_2019.html": "4c07f8436af85b5a5482bcb5b362bb098b2093187817fed6f70756a00c581b9e",
    "cbc_usdtwd_2020.html": "3aa4a8068388390f1e67306a718a187a5110ca4ac82679d6f24def3373605965",
    "cbc_usdtwd_2021.html": "1288ccf340229331dd7d2bdf1cd0ed98a56502292b78a49a58f7c7b41292584d",
    "cbc_usdtwd_2022.html": "b80344a69e1965767cabdd8d95123e6f9db0761f840151e883ea01a28300b5e2",
    "cbc_usdtwd_2023.html": "805f903609771024a43fe9b9ab6f65461a769273063280f3e26e40f3a0b51ceb",
    "cbc_usdtwd_2024.html": "455f6bd289f140477b1eb597816a227d54c80b54288d37fc1a0510c8f5657e92",
    "cbc_usdtwd_2025.html": "d6698eea3a2fef7332fae500760e5747b9de7d462b512dba8a005b505ec78351",
    "cboe_vix_history.csv": "f0ad5e46d3acaf713d419e2c4ac32f1c2f98d64779d1d07108cd8666cc99e1f7",
    "fred_dexjpus_2016_2025.csv": "fd2f10a7d7073ebbf6dc3a3532363ea1ee9f8ee6c7ce5abb7fe31b866d8747b2",
    "nasdaq_comp_2017_2025.json": "dde6cc98ef997e2f8d8b80d370aa3dc55184b836fd349d1c8628afc4ab6661c6",
    "nasdaq_sox_2017_2025.json": "a3892700b106a62d64f9cfb0d3167e515e284e1bc9687373386d1273ffeca9bb",
    "twse_fmtqik_2017_2025.zip": "cfc97014274eeb8b97570eb6c23145f50c10a30052995de12790a2afba282e4a",
}
ALL_POOLS_TRUSTED_INPUT_SHA256 = {
    "cbc_call_loan_pages": "2fea4d543dbdd92436fcfed8c8bf088908442006b93f2b12e8b36a52169f0025",
    "cboe_vix3m.csv": "9a99a8266db598e54b1b85f826e32af46c9aae589aeae2dde93fdbe3313f5f5b",
    "cbc_discount_pages": "7398af2486549cca1e438543c7e53aa06a1edd0fc32832ec4d45f9dce606dde2",
    "taiex_ohlc_months": "c2786b043bf43c65ae175c377439564321984686754059132b1ef3828381698e",
    "fred_dfedtaru.csv": "61857ad0e23c54a9a0250a64f1de035e0aa502934dfd4318326059478bb4e47d",
    "dgbas_cpi_release_package": "c79a3b4bddc2967069cb7402a2f8ee0df61e37846c9abd2a83cbb72aec4aa22c",
    "dgbas_manpower_release_package": "2789e5404c9b6bb6584c59d0000e030af97832deff9d7e7ef46840797f9738fe",
}


def source_hashes_verified(source_hashes: dict[str, str]) -> bool:
    return all(source_hashes.get(name) == expected for name, expected in TRUSTED_INPUT_SHA256.items())


def round2_source_hashes_verified(source_hashes: dict[str, str]) -> bool:
    return all(source_hashes.get(name) == expected for name, expected in ROUND2_TRUSTED_INPUT_SHA256.items())


def all_pools_source_hashes_verified(source_hashes: dict[str, str]) -> bool:
    return all(source_hashes.get(name) == expected for name, expected in ALL_POOLS_TRUSTED_INPUT_SHA256.items())


def _aggregate_hash(hashes: dict[str, str], names: list[str]) -> str:
    digest = hashlib.sha256()
    for name in sorted(names):
        digest.update(f"{name}:{hashes[name]}\n".encode("ascii"))
    return digest.hexdigest()


def _directory_hash(directory: Path) -> str:
    files = sorted(path for path in directory.iterdir() if path.is_file())
    digest = hashlib.sha256()
    for path in files:
        digest.update(f"{path.name}:{sha256_file(path)}\n".encode("ascii"))
    return digest.hexdigest()


def _paths_hash(paths: list[Path]) -> str:
    digest = hashlib.sha256()
    for path in sorted(paths):
        digest.update(f"{path.name}:{sha256_file(path)}\n".encode("ascii"))
    return digest.hexdigest()


def run(repo_root: Path, run_one_root: Path, output_dir: Path, *, verify_determinism: bool = True) -> dict[str, object]:
    evidence_root = repo_root / "DATA" / "evidence" / "tw_g_gpt_handoff_20260910" / "run_one"
    fred_path = evidence_root / "DATA" / "derived" / "DATA_PIT_CERTIFICATION_FINAL" / "fred_daily_l1_panel.csv"
    certification_path = (
        evidence_root / "DATA" / "derived" / "DATA_PIT_CERTIFICATION_FINAL" / "tw_g_source_certification_final.csv"
    )
    archives = [
        run_one_root / "HISTORY" / "legacy_sources" / "01_Raw_Market_2017_2021.zip",
        run_one_root / "HISTORY" / "legacy_sources" / "02_Raw_Market_2022_2025.zip",
    ]
    for path in [fred_path, certification_path, *archives]:
        if not path.is_file():
            raise FileNotFoundError(path)
    dates, calendar_hashes = load_legacy_taiwan_calendar(archives, range(2017, 2026))
    fred_l1 = pd.read_csv(fred_path, dtype={"sensor_id": "string", "series_id": "string"})
    certification = pd.read_csv(certification_path, dtype={"sensor_id": "string", "pool": "string"})
    round2_root = repo_root / "DATA" / "raw" / "tw_g" / "r2_20260910"
    all_pools_root = repo_root / "DATA" / "raw" / "tw_g" / "all_pools_20260910"
    round2_paths = {name: round2_root / name for name in ROUND2_TRUSTED_INPUT_SHA256}
    for path in round2_paths.values():
        if not path.is_file():
            raise FileNotFoundError(path)
    round2_hashes = {name: sha256_file(path) for name, path in round2_paths.items()}
    if not round2_source_hashes_verified(round2_hashes):
        raise ValueError("TW-G round 2 source evidence hash mismatch")
    call_loan_root = all_pools_root / "cbc_call_loan"
    if not call_loan_root.is_dir():
        raise FileNotFoundError(call_loan_root)
    correction_root = repo_root / "DATA" / "raw" / "tw_g" / "false_final_na_20260911"
    acquisition_parent = repo_root / "DATA" / "raw" / "tw_g" / "acquisition_breaker_20260911"
    final_g_handoff_path = repo_root / "HISTORY" / "ingress" / "JOB1-TWG-FINAL-G-CLOSURE-20260911-24" / "HANDOFF.md"
    acquisition_root = acquisition_parent / "taiex_ohlc"
    dfedtaru_path = acquisition_parent / "fred_dfedtaru.csv"
    dgbas_pages_root = acquisition_parent / "dgbas_release_pages"
    dgbas_cpi_root = acquisition_parent / "dgbas_release_attachments" / "cpi"
    dgbas_manpower_root = acquisition_parent / "dgbas_release_attachments" / "manpower"
    correction_paths = {
        "cboe_vix3m.csv": correction_root / "cboe_vix3m.csv",
        "cbc_discount_current.html": correction_root / "cbc_discount_current.html",
        "cbc_discount_2.html": correction_root / "cbc_discount_2.html",
        "cbc_discount_3.html": correction_root / "cbc_discount_3.html",
    }
    for path in [*correction_paths.values(), final_g_handoff_path]:
        if not path.is_file():
            raise FileNotFoundError(path)
    taiex_paths = sorted(acquisition_root.glob("*.csv"))
    if len(taiex_paths) != 108:
        raise ValueError(f"TAIEX OHLC acquisition expected 108 monthly files, got {len(taiex_paths)}")
    if not dfedtaru_path.is_file():
        raise FileNotFoundError(dfedtaru_path)
    dgbas_cpi_paths = sorted(dgbas_cpi_root.glob("*.ods"))
    if len(dgbas_cpi_paths) != 106:
        raise ValueError(f"DGBAS CPI acquisition expected 106 ODS attachments, got {len(dgbas_cpi_paths)}")
    dgbas_cpi_page_paths = [dgbas_pages_root / f"{path.stem}.html" for path in dgbas_cpi_paths]
    for path in dgbas_cpi_page_paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    dgbas_manpower_paths = sorted(dgbas_manpower_root.glob("*.ods"))
    if len(dgbas_manpower_paths) != 108:
        raise ValueError(f"DGBAS manpower acquisition expected 108 ODS attachments, got {len(dgbas_manpower_paths)}")
    dgbas_manpower_page_paths = [dgbas_pages_root / f"{path.stem}.html" for path in dgbas_manpower_paths]
    for path in dgbas_manpower_page_paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    correction_hashes = {name: sha256_file(path) for name, path in correction_paths.items()}
    taiex_hashes = {path.name: sha256_file(path) for path in taiex_paths}
    all_pools_hashes = {
        "cbc_call_loan_pages": _directory_hash(call_loan_root),
        "cboe_vix3m.csv": correction_hashes["cboe_vix3m.csv"],
        "cbc_discount_pages": _aggregate_hash(
            correction_hashes,
            ["cbc_discount_current.html", "cbc_discount_2.html", "cbc_discount_3.html"],
        ),
        "taiex_ohlc_months": _aggregate_hash(taiex_hashes, sorted(taiex_hashes)),
        "fred_dfedtaru.csv": sha256_file(dfedtaru_path),
        "dgbas_cpi_release_package": _paths_hash([*dgbas_cpi_paths, *dgbas_cpi_page_paths]),
        "dgbas_manpower_release_package": _paths_hash([*dgbas_manpower_paths, *dgbas_manpower_page_paths]),
    }
    if not all_pools_source_hashes_verified(all_pools_hashes):
        raise ValueError("TW-G all-pool source evidence hash mismatch")
    vix = parse_cboe_vix(round2_paths["cboe_vix_history.csv"].read_bytes(), dates)
    vix3m = parse_cboe_vix3m(correction_paths["cboe_vix3m.csv"].read_bytes(), dates)
    term = vix[["observation_date", "available_at", "raw_value"]].merge(
        vix3m[["observation_date", "raw_value"]], on="observation_date", suffixes=("_vix", "_vix3m")
    )
    term["raw_value"] = term["raw_value_vix"] / term["raw_value_vix3m"]
    term["sensor_id"] = "P3.3"
    term["series_id"] = "VIX_OVER_VIX3M"
    term["source_id"] = "CBOE_VIX_VIX3M_HISTORY_PUBLIC"
    term["source_path_or_url"] = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv"
    term["vintage"] = "public_final_daily"
    discount = parse_cbc_discount_rate(
        b"".join(correction_paths[name].read_bytes() for name in ["cbc_discount_current.html", "cbc_discount_2.html", "cbc_discount_3.html"]),
        dates,
    )
    taiex_ohlc = pd.concat([parse_twse_taiex_ohlc(path.read_bytes()) for path in taiex_paths], ignore_index=True)
    if taiex_ohlc["observation_date"].duplicated().any() or not (taiex_ohlc["high"] >= taiex_ohlc[["open", "close", "low"]].max(axis=1)).all() or not (taiex_ohlc["low"] <= taiex_ohlc[["open", "close", "high"]].min(axis=1)).all():
        raise ValueError("TAIEX OHLC integrity check failed")
    p1_risks = build_taiex_p1_risks(taiex_ohlc, dates)
    round2_frames = [
        vix,
        term[["sensor_id", "observation_date", "available_at", "raw_value", "series_id", "source_id", "source_path_or_url", "vintage"]],
        discount,
        parse_nasdaq_history(
            round2_paths["nasdaq_sox_2017_2025.json"].read_bytes(), "SOX", "P3.4", dates
        ),
        parse_nasdaq_history(
            round2_paths["nasdaq_comp_2017_2025.json"].read_bytes(), "COMP", "P3.5", dates
        ),
        parse_fred_series(
            round2_paths["fred_dexjpus_2016_2025.csv"].read_bytes(), "DEXJPUS", "P3.7", dates
        ),
        pd.concat(
            [
                parse_cbc_usdtwd(round2_paths[f"cbc_usdtwd_{year}.html"].read_bytes(), dates)
                for year in range(2017, 2026)
            ],
            ignore_index=True,
        ),
        pd.concat(
            [parse_cbc_call_loan(path.read_bytes(), dates) for path in sorted(call_loan_root.glob("*.html"))],
            ignore_index=True,
        ).drop_duplicates("observation_date", keep="first"),
        parse_fred_series(dfedtaru_path.read_bytes(), "DFEDTARU", "P4.4a", dates),
    ]
    dgbas_cpi_frames = []
    for attachment_path, page_path in zip(dgbas_cpi_paths, dgbas_cpi_page_paths, strict=True):
        page_text = page_path.read_text(encoding="utf-8")
        title_match = re.search(r"<title[^>]*>(.*?)</title>", page_text, re.IGNORECASE | re.DOTALL)
        release_match = re.search(r"PostDate[^0-9]*(20\d{2}-\d{2}-\d{2})", page_text)
        if title_match is None or release_match is None:
            raise ValueError(f"DGBAS CPI release metadata is missing for {page_path.name}")
        period_match = re.search(r"for\s+([A-Za-z]+)\s+(20\d{2})", title_match.group(1))
        if period_match is None:
            raise ValueError(f"DGBAS CPI release title lacks a month/year for {page_path.name}")
        observation_date = datetime.strptime(" ".join(period_match.groups()), "%B %Y").strftime("%Y-%m-01")
        dgbas_cpi_frames.append(
            parse_dgbas_cpi_ods(
                attachment_path.read_bytes(), observation_date, release_match.group(1), dates
            )
        )
    round2_frames.append(pd.concat(dgbas_cpi_frames, ignore_index=True))
    dgbas_manpower_frames = []
    for attachment_path, page_path in zip(dgbas_manpower_paths, dgbas_manpower_page_paths, strict=True):
        page_text = page_path.read_text(encoding="utf-8")
        title_match = re.search(r"<title[^>]*>(.*?)</title>", page_text, re.IGNORECASE | re.DOTALL)
        release_match = re.search(r"PostDate[^0-9]*(20\d{2}-\d{2}-\d{2})", page_text)
        if title_match is None or release_match is None:
            raise ValueError(f"DGBAS manpower release metadata is missing for {page_path.name}")
        period_match = re.search(r"in\s+([A-Za-z]+)\s+(20\d{2})", title_match.group(1))
        if period_match is None:
            raise ValueError(f"DGBAS manpower release title lacks a month/year for {page_path.name}")
        observation_date = datetime.strptime(" ".join(period_match.groups()), "%B %Y").strftime("%Y-%m-01")
        dgbas_manpower_frames.append(
            parse_dgbas_manpower_ods(
                attachment_path.read_bytes(), observation_date, release_match.group(1), dates
            )
        )
    round2_frames.append(pd.concat(dgbas_manpower_frames, ignore_index=True))
    with zipfile.ZipFile(round2_paths["twse_fmtqik_2017_2025.zip"]) as archive:
        fmtqik_frames = [
            parse_twse_monthly_market(archive.read(name), dates)
            for name in sorted(archive.namelist())
            if name.lower().endswith(".json")
        ]
    if len(fmtqik_frames) != 108:
        raise ValueError(f"TWSE FMTQIK archive expected 108 months, got {len(fmtqik_frames)}")
    round2_frames.append(pd.concat(fmtqik_frames, ignore_index=True))
    dfii10 = fred_l1[
        fred_l1["sensor_id"].eq("P4.3")
        & fred_l1["series_id"].eq("DFII10")
        & fred_l1["pit_status"].eq("PIT_CERTIFIED")
        & fred_l1["quality_status"].eq("OK")
    ].copy()
    dfii10 = dfii10.rename(columns={"value": "raw_value"})[
        [
            "sensor_id",
            "observation_date",
            "available_at",
            "raw_value",
            "series_id",
            "source_id",
            "source_path_or_url",
            "vintage",
        ]
    ]
    round2_frames.append(dfii10)
    round2_observations = pd.concat(round2_frames, ignore_index=True)
    source_hashes = {
        "fred_daily_l1_panel.csv": sha256_file(fred_path),
        "tw_g_source_certification_final.csv": sha256_file(certification_path),
        "final_g_contract_handoff": sha256_file(final_g_handoff_path),
        **{f"run_one_read_only/{name}": digest for name, digest in calendar_hashes.items()},
        **{f"round2/{name}": digest for name, digest in round2_hashes.items()},
        **{f"all_pools/{name}": digest for name, digest in all_pools_hashes.items()},
    }
    source_hashes.update(
        {
            "sensor:P3.1": round2_hashes["twse_fmtqik_2017_2025.zip"],
            "sensor:P3.2": round2_hashes["cboe_vix_history.csv"],
            "sensor:P3.3": _aggregate_hash(
                {"vix": round2_hashes["cboe_vix_history.csv"], "vix3m": all_pools_hashes["cboe_vix3m.csv"]},
                ["vix", "vix3m"],
            ),
            "sensor:P3.4": round2_hashes["nasdaq_sox_2017_2025.json"],
            "sensor:P3.5": round2_hashes["nasdaq_comp_2017_2025.json"],
            "sensor:P3.6": _aggregate_hash(
                round2_hashes, [f"cbc_usdtwd_{year}.html" for year in range(2017, 2026)]
            ),
            "sensor:P3.7": round2_hashes["fred_dexjpus_2016_2025.csv"],
            "sensor:P4.3": sha256_file(fred_path),
            "sensor:P2.6": all_pools_hashes["cbc_call_loan_pages"],
            "sensor:P4.4a": all_pools_hashes["fred_dfedtaru.csv"],
            "sensor:P4.7": all_pools_hashes["dgbas_cpi_release_package"],
            "sensor:P6.4": all_pools_hashes["dgbas_manpower_release_package"],
            "sensor:P4.6": all_pools_hashes["cbc_discount_pages"],
            **{f"sensor:{sensor_id}": all_pools_hashes["taiex_ohlc_months"] for sensor_id in ["P1.1", "P1.2", "P1.3", "P1.4", "P1.5", "P1.16"]},
        }
    )
    source_evidence_verified = source_hashes_verified(source_hashes)
    if not source_evidence_verified:
        raise ValueError("TW-G certified source evidence hash mismatch")
    files = materialize_foundation(
        decision_dates=dates,
        fred_l1=fred_l1,
        round2_observations=round2_observations,
        additional_risks=p1_risks,
        certification=certification,
        output_dir=output_dir,
        source_hashes=source_hashes,
        source_evidence_verified=source_evidence_verified,
    )
    manifest = json.loads(files["source_manifest"].read_text(encoding="utf-8"))
    deterministic = True
    if verify_determinism:
        with TemporaryDirectory() as temporary_directory:
            replay_files = materialize_foundation(
                decision_dates=dates,
                fred_l1=fred_l1,
                round2_observations=round2_observations,
                additional_risks=p1_risks,
                certification=certification,
                output_dir=Path(temporary_directory),
                source_hashes=source_hashes,
                source_evidence_verified=source_evidence_verified,
            )
            replay_manifest = json.loads(replay_files["source_manifest"].read_text(encoding="utf-8"))
            deterministic = manifest["output_frame_sha256"] == replay_manifest["output_frame_sha256"]
    replay_result = {
        "deterministic_replay_match": deterministic,
        "output_frame_sha256": manifest["output_frame_sha256"],
        "decision_rows": manifest["decision_rows"],
    }
    replay_path = output_dir / "deterministic_replay.json"
    replay_path.write_text(json.dumps(replay_result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if not deterministic:
        raise RuntimeError("TW-G deterministic replay hash mismatch")
    return {"files": {name: str(path) for name, path in files.items()}, **replay_result}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--run-one-root", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--skip-determinism-check", action="store_true")
    args = parser.parse_args()
    repo_root = args.repo_root.resolve()
    run_one_root = (args.run_one_root or (repo_root.parent / "飆股")).resolve()
    output_dir = args.output_dir or (
        repo_root / "DATA" / "derived" / "tw_g_job1" / "historical_daily_foundation_20260910"
    )
    result = run(repo_root, run_one_root, output_dir, verify_determinism=not args.skip_determinism_check)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
