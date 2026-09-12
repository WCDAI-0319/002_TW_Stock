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
    parse_dgbas_earnings_html,
    parse_mof_exports_ods,
    parse_twse_margin,
    parse_twse_monthly_market,
    parse_twse_taiex_ohlc,
    parse_taifex_put_call_oi,
    parse_ofr_funding_fsi,
    parse_fsc_domestic_npl_release,
    parse_fsc_credit_card_delinquency_release,
    parse_fsc_credit_card_retail_sales_release,
    parse_ndc_nmi_outlook_release_xlsx,
    parse_ndc_pmi_orders_outlook_release_xlsx,
    parse_cbc_bounced_check_release,
    build_taiex_p1_risks,
    build_cross_asset_disorder_risks,
    build_us2y_minus_fed_target_risks,
    build_payroll_wage_risks,
    build_sloos_tightening_risks,
    build_us_inflation_reacceleration_risks,
    build_bounced_check_risks,
    build_credit_card_delinquency_risks,
    build_card_spend_nmi_outlook_risks,
    build_pmi_orders_outlook_risks,
    parse_alfred_initial_release_zip,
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


def historical_evidence_root(repo_root: Path) -> Path:
    """Return the archived, immutable Run One evidence package root."""
    return repo_root / "HISTORY" / "ingress" / "tw_g_gpt_handoff_20260910" / "run_one"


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


def load_twse_margin_cache(cache_root: Path, decision_dates: list[str]) -> pd.DataFrame:
    """Load only schema-valid official MI_MARGN cache objects in observation-date order."""
    paths = sorted(
        path
        for path in cache_root.glob("*.json")
        if re.fullmatch(r"\d{8}", path.stem)
    )
    frames = [
        parse_twse_margin(
            path.read_bytes(),
            f"{path.stem[:4]}-{path.stem[4:6]}-{path.stem[6:8]}",
            decision_dates,
        )
        for path in paths
    ]
    if not frames:
        return pd.DataFrame(
            columns=[
                "sensor_id",
                "observation_date",
                "available_at",
                "raw_value",
                "series_id",
                "source_id",
                "source_path_or_url",
                "vintage",
            ]
        )
    result = pd.concat(frames, ignore_index=True)
    if result["observation_date"].duplicated().any():
        raise ValueError("TWSE MI_MARGN cache has duplicate observation dates")
    return result.sort_values("observation_date", kind="mergesort").reset_index(drop=True)


def load_mof_exports_cache(
    attachment_root: Path, release_pages_root: Path, decision_dates: list[str]
) -> pd.DataFrame:
    """Load original MOF Table 1 objects with their release-page PIT timing."""
    frames: list[pd.DataFrame] = []
    normalized_dates = sorted({pd.Timestamp(value).strftime("%Y-%m-%d") for value in decision_dates})
    if not normalized_dates:
        return pd.DataFrame()
    for attachment_path in sorted(attachment_root.glob("*.ods")):
        metadata_path = attachment_path.with_suffix(".ods.metadata.json")
        if not metadata_path.is_file():
            raise FileNotFoundError(metadata_path)
        metadata = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
        if metadata.get("response_sha256") != sha256_file(attachment_path):
            raise ValueError(f"MOF Table 1 attachment hash mismatch: {attachment_path.name}")
        release_page = release_pages_root / str(metadata.get("release_page", ""))
        if not release_page.is_file():
            raise FileNotFoundError(release_page)
        page_text = release_page.read_text(encoding="utf-8", errors="strict")
        title_match = re.search(r"<title[^>]*>(.*?)</title>", page_text, re.IGNORECASE | re.DOTALL)
        release_match = re.search(r"Release date.{0,20}?(20\d{2}-\d{2}-\d{2})", page_text, re.IGNORECASE | re.DOTALL)
        if title_match is None or release_match is None:
            raise ValueError(f"MOF Table 1 release metadata is missing for {release_page.name}")
        period_match = re.search(
            r"\b([A-Za-z]{3,9})\.?\s+(20\d{2})\b", title_match.group(1), re.IGNORECASE
        )
        if period_match is None:
            raise ValueError(f"MOF Table 1 release title lacks a month/year for {release_page.name}")
        month_name, year = period_match.groups()
        observation_date = datetime.strptime(f"{month_name[:3]} {year}", "%b %Y").strftime("%Y-%m-01")
        if not (normalized_dates[0] <= observation_date <= normalized_dates[-1]):
            continue
        frames.append(
            parse_mof_exports_ods(
                attachment_path.read_bytes(), observation_date, release_match.group(1), decision_dates
            )
        )
    if not frames:
        return pd.DataFrame(
            columns=["sensor_id", "observation_date", "available_at", "raw_value", "series_id", "source_id", "source_path_or_url", "vintage"]
        )
    result = pd.concat(frames, ignore_index=True)
    if result["observation_date"].duplicated().any():
        raise ValueError("MOF Table 1 cache has duplicate release-month observations")
    return result.sort_values("observation_date", kind="mergesort").reset_index(drop=True)


def load_mof_normalized_panel(path: Path) -> pd.DataFrame:
    """Load the JOB45 as-released MOF Table-1 NTD panel with its PIT dates."""
    frame = pd.read_csv(path)
    required = {"observation_date", "release_date", "available_at", "raw_value_ntd_million"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"MOF normalized panel missing columns: {sorted(missing)}")
    frame = frame.rename(columns={"raw_value_ntd_million": "raw_value"}).copy()
    frame["observation_date"] = pd.to_datetime(frame["observation_date"], errors="coerce")
    frame["available_at"] = pd.to_datetime(frame["available_at"], errors="coerce")
    frame["raw_value"] = pd.to_numeric(frame["raw_value"], errors="coerce")
    frame = frame.dropna(subset=["observation_date", "available_at", "raw_value"])
    if frame["observation_date"].duplicated().any() or (frame["raw_value"] <= 0).any():
        raise ValueError("MOF normalized panel has duplicate dates or non-positive NTD exports")
    frame["sensor_id"] = "P6.2"
    frame["series_id"] = "MOF_TOTAL_EXPORTS_NTD_MILLION"
    frame["source_id"] = "MOF_EXPORTS_MONTHLY_OFFICIAL_TABLE1_NTD"
    frame["source_path_or_url"] = "https://www.mof.gov.tw/Eng/singlehtml/259?cntId=57876"
    frame["vintage"] = "official_release_table1_ntd_as_released"
    return frame[
        ["sensor_id", "observation_date", "available_at", "raw_value", "series_id", "source_id", "source_path_or_url", "vintage"]
    ].sort_values("observation_date", kind="mergesort").reset_index(drop=True)


def load_dgbas_earnings_cache(
    attachment_root: Path, release_pages_root: Path, decision_dates: list[str]
) -> pd.DataFrame:
    """Load the stable 2017-2023 DGBAS payroll/wage release representation.

    The 2024 release redesign changes both the published population and the
    headline fields.  It is deliberately excluded until a versioned contract
    defines how to bridge that discontinuity; no later field is backfilled.
    """
    frames: list[pd.DataFrame] = []
    for metadata_path in sorted(attachment_root.glob("*.pdf.metadata.json")):
        metadata = json.loads(metadata_path.read_text(encoding="utf-8-sig"))
        attachment_path = Path(str(metadata_path).removesuffix(".metadata.json"))
        if not attachment_path.is_file() or metadata.get("response_sha256") != sha256_file(attachment_path):
            raise ValueError(f"DGBAS earnings attachment hash mismatch: {metadata_path.name}")
        page_id = str(metadata.get("page_id", ""))
        page_path = release_pages_root / f"{page_id}.html"
        if not page_path.is_file():
            raise FileNotFoundError(page_path)
        title = str(metadata.get("title", ""))
        period_match = re.search(r"\b([A-Za-z]{3,9})\s+(20\d{2})\b", title)
        if period_match is None:
            raise ValueError(f"DGBAS earnings title lacks a month/year: {metadata_path.name}")
        month_name, year = period_match.groups()
        if int(year) > 2023:
            continue
        page_text = page_path.read_text(encoding="utf-8", errors="strict")
        release_match = re.search(r"PostDate[^0-9]*(20\d{2}-\d{2}-\d{2})", page_text)
        if release_match is None:
            raise ValueError(f"DGBAS earnings page lacks PostDate: {page_path.name}")
        observation_date = datetime.strptime(f"{month_name[:3]} {year}", "%b %Y").strftime("%Y-%m-01")
        try:
            frames.append(
                parse_dgbas_earnings_html(
                    page_text.encode("utf-8"), observation_date, release_match.group(1), decision_dates
                )
            )
        except ValueError as exc:
            if "lacks canonical payroll-employment or regular-earnings fields" not in str(exc):
                raise ValueError(f"DGBAS earnings parser rejected {page_path.name}: {exc}") from exc
    if not frames:
        return pd.DataFrame(
            columns=["sensor_id", "observation_date", "available_at", "raw_value", "series_id", "source_id", "source_path_or_url", "vintage"]
        )
    result = pd.concat(frames, ignore_index=True)
    if result.duplicated(["sensor_id", "observation_date"]).any():
        raise ValueError("DGBAS earnings cache has duplicate monthly component observations")
    return result.sort_values(["sensor_id", "observation_date"], kind="mergesort").reset_index(drop=True)


def run(repo_root: Path, run_one_root: Path, output_dir: Path, *, verify_determinism: bool = True) -> dict[str, object]:
    evidence_root = historical_evidence_root(repo_root)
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
    dgbas_earnings_root = acquisition_parent / "dgbas_release_attachments" / "earnings"
    margin_root = acquisition_parent / "twse_margin_json"
    sloos_root = repo_root / "DATA" / "raw" / "tw_g" / "job37_20260912" / "alfred"
    taifex_root = repo_root / "DATA" / "raw" / "tw_g" / "job37b_20260912" / "taifex"
    alfred_root = repo_root / "DATA" / "raw" / "tw_g" / "job37b_20260912" / "alfred"
    ofr_path = repo_root / "DATA" / "raw" / "tw_g" / "job37b_20260912" / "ofr" / "fsi.csv"
    fsc_npl_root = repo_root / "DATA" / "raw" / "tw_g" / "job37b_20260912" / "fsc" / "npl_release_html"
    fsc_credit_card_root = repo_root / "DATA" / "raw" / "tw_g" / "job37b_20260912" / "fsc" / "credit_card_release_html"
    ndc_nmi_root = repo_root / "DATA" / "raw" / "tw_g" / "job37b_20260912" / "ndc_nmi_release_xlsx"
    ndc_pmi_root = repo_root / "DATA" / "raw" / "tw_g" / "job37b_20260912" / "ndc_pmi_release_xlsx"
    cbc_bounced_checks_root = repo_root / "DATA" / "raw" / "tw_g" / "job37b_20260912" / "cbc_bounced_checks" / "release_pages"
    mof_exports_root = acquisition_parent / "mof_export_orders_table1"
    mof_release_pages_root = acquisition_parent / "mof_export_orders"
    job45_mof_root = repo_root / "DATA" / "raw" / "tw_g" / "job45_semantic_equivalent_20260913" / "p6_2_mof_external_trade"
    job45_mof_panel_path = job45_mof_root / "p6_2_normalized_ntd_million_2017_2025.csv"
    job45_mof_metadata_path = job45_mof_root / "p6_2_release_metadata_2017_2025.json"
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
    if not margin_root.is_dir():
        raise FileNotFoundError(margin_root)
    sloos_paths = {
        "DRTSCILM": sloos_root / "DRTSCILM_initial_release_2017_2025.zip",
        "DRTSCIS": sloos_root / "DRTSCIS_initial_release_2017_2025.zip",
    }
    for path in sloos_paths.values():
        if not path.is_file():
            raise FileNotFoundError(path)
    inflation_paths = {
        "PCEPILFE": alfred_root / "PCEPILFE_initial_release_all_vintages.zip",
        "CPILFESL": alfred_root / "CPILFESL_initial_release_all_vintages.zip",
    }
    for path in inflation_paths.values():
        if not path.is_file():
            raise FileNotFoundError(path)
    nfci_path = alfred_root / "NFCI_initial_release_2017_2025.zip"
    if not nfci_path.is_file():
        raise FileNotFoundError(nfci_path)
    if not ofr_path.is_file():
        raise FileNotFoundError(ofr_path)
    fsc_npl_paths = sorted(fsc_npl_root.glob("npl_release_20??????????.html"))
    if len(fsc_npl_paths) != 104:
        raise ValueError(f"FSC NPL acquisition expected 104 release pages, got {len(fsc_npl_paths)}")
    fsc_credit_card_paths = sorted(fsc_credit_card_root.glob("card_release_20??????????.html"))
    if len(fsc_credit_card_paths) != 121:
        raise ValueError(
            f"FSC credit-card acquisition expected 121 release pages, got {len(fsc_credit_card_paths)}"
        )
    ndc_nmi_paths = {
        "2018-01-02": ndc_nmi_root / "20180102_nmi_history_release.xlsx",
        "2020-01-02": ndc_nmi_root / "20200102_nmi_history_release.xlsx",
    }
    if not all(path.is_file() for path in ndc_nmi_paths.values()):
        raise FileNotFoundError("NDC NMI dated-release attachment acquisition is incomplete")
    ndc_pmi_paths = {
        "2018-01-02": ndc_pmi_root / "20180102_pmi_history_release.xlsx",
        "2020-01-02": ndc_pmi_root / "20200102_pmi_history_release.xlsx",
    }
    if not all(path.is_file() for path in ndc_pmi_paths.values()):
        raise FileNotFoundError("NDC PMI dated-release attachment acquisition is incomplete")
    cbc_bounced_check_paths = sorted(cbc_bounced_checks_root.glob("20??-??-??_*.html"))
    if len(cbc_bounced_check_paths) != 109:
        raise ValueError(f"CBC bounced-check acquisition expected 109 release pages, got {len(cbc_bounced_check_paths)}")
    taifex_paths = sorted(taifex_root.glob("taifex_put_call_oi_20????.csv"))
    if len(taifex_paths) != 108:
        raise ValueError(f"TAIFEX Put/Call OI acquisition expected 108 monthly exports, got {len(taifex_paths)}")
    if not mof_exports_root.is_dir() or not mof_release_pages_root.is_dir():
        raise FileNotFoundError("MOF Table 1 cache roots are missing")
    if not job45_mof_panel_path.is_file() or not job45_mof_metadata_path.is_file():
        raise FileNotFoundError("JOB45 MOF NTD normalized panel or provenance metadata is missing")
    job45_mof_page_paths = sorted((job45_mof_root / "release_pages").glob("*.html"))
    job45_mof_attachment_paths = sorted((job45_mof_root / "table1_attachments").glob("*.ods"))
    if len(job45_mof_page_paths) != 108 or len(job45_mof_attachment_paths) != 108:
        raise ValueError("JOB45 MOF Table 1 raw package must contain 108 release pages and 108 attachments")
    margin_paths = sorted(
        path
        for path in margin_root.glob("*.json")
        if re.fullmatch(r"\d{8}", path.stem)
    )
    if not margin_paths:
        raise ValueError("TWSE MI_MARGN acquisition has no schema-candidate cache objects")
    mof_export_paths = sorted(mof_exports_root.glob("*.ods"))
    mof_export_metadata_paths = [path.with_suffix(".ods.metadata.json") for path in mof_export_paths]
    for path in mof_export_metadata_paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    mof_export_page_paths = [
        mof_release_pages_root / str(json.loads(path.read_text(encoding="utf-8-sig")).get("release_page", ""))
        for path in mof_export_metadata_paths
    ]
    for path in mof_export_page_paths:
        if not path.is_file():
            raise FileNotFoundError(path)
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
    dgbas_earnings_paths = sorted(dgbas_earnings_root.glob("*.pdf"))
    if len(dgbas_earnings_paths) != 108:
        raise ValueError(f"DGBAS earnings acquisition expected 108 PDF attachments, got {len(dgbas_earnings_paths)}")
    dgbas_earnings_metadata_paths = [path.with_suffix(".pdf.metadata.json") for path in dgbas_earnings_paths]
    for path in dgbas_earnings_metadata_paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    dgbas_earnings_page_paths = [
        dgbas_pages_root / f"{json.loads(path.read_text(encoding='utf-8-sig')).get('page_id', '')}.html"
        for path in dgbas_earnings_metadata_paths
    ]
    for path in dgbas_earnings_page_paths:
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
    fsc_npl = pd.concat(
        [parse_fsc_domestic_npl_release(path.read_bytes(), dates) for path in fsc_npl_paths],
        ignore_index=True,
    )
    fsc_npl = (
        fsc_npl.sort_values(["available_at", "observation_date"], kind="mergesort")
        .drop_duplicates("observation_date", keep="first")
        .sort_values("observation_date", kind="mergesort")
        .reset_index(drop=True)
    )
    if (
        len(fsc_npl) != 97
        or fsc_npl["observation_date"].iat[0] != "2017-10-31"
        or fsc_npl["observation_date"].iat[-1] != "2025-10-31"
        or not fsc_npl["raw_value"].between(0.0, 1.0).all()
    ):
        raise ValueError("FSC NPL release panel integrity check failed")
    fsc_credit_card = pd.concat(
        [parse_fsc_credit_card_delinquency_release(path.read_bytes(), dates) for path in fsc_credit_card_paths],
        ignore_index=True,
    )
    if (
        len(fsc_credit_card) != 120
        or fsc_credit_card["observation_date"].iat[0] != "2015-11-30"
        or fsc_credit_card["observation_date"].iat[-1] != "2025-10-31"
        or fsc_credit_card["observation_date"].duplicated().any()
        or not fsc_credit_card["raw_value"].between(0.0, 1.0).all()
    ):
        raise ValueError("FSC credit-card release panel integrity check failed")
    fsc_credit_card_sales = pd.concat(
        [parse_fsc_credit_card_retail_sales_release(path.read_bytes(), dates) for path in fsc_credit_card_paths],
        ignore_index=True,
    )
    if (
        len(fsc_credit_card_sales) != 120
        or fsc_credit_card_sales["observation_date"].iat[0] != "2015-11-30"
        or fsc_credit_card_sales["observation_date"].iat[-1] != "2025-10-31"
        or fsc_credit_card_sales["observation_date"].duplicated().any()
        or not fsc_credit_card_sales["raw_value"].between(1.0, 1000.0).all()
    ):
        raise ValueError("FSC credit-card retail-sales panel integrity check failed")
    ndc_nmi = pd.concat(
        [
            parse_ndc_nmi_outlook_release_xlsx(path.read_bytes(), release_date=release_date, decision_dates=dates)
            for release_date, path in ndc_nmi_paths.items()
        ],
        ignore_index=True,
    )
    if (
        len(ndc_nmi) != 106
        or ndc_nmi["observation_date"].iat[0] != "2014-08-31"
        or ndc_nmi["observation_date"].iat[-1] != "2019-12-31"
        or not ndc_nmi["raw_value"].between(0.0, 100.0).all()
    ):
        raise ValueError("NDC NMI dated-release attachment panel integrity check failed")
    ndc_pmi = pd.concat(
        [
            parse_ndc_pmi_orders_outlook_release_xlsx(path.read_bytes(), release_date=release_date, decision_dates=dates)
            for release_date, path in ndc_pmi_paths.items()
        ],
        ignore_index=True,
    )
    if (
        len(ndc_pmi) != 312
        or set(ndc_pmi["sensor_id"]) != {"P5.4_ORDERS", "P5.4_OUTLOOK"}
        or ndc_pmi.groupby("sensor_id")["observation_date"].min().to_dict()
        != {"P5.4_ORDERS": "2012-07-31", "P5.4_OUTLOOK": "2012-07-31"}
        or ndc_pmi.groupby("sensor_id")["observation_date"].max().to_dict()
        != {"P5.4_ORDERS": "2019-12-31", "P5.4_OUTLOOK": "2019-12-31"}
        or not ndc_pmi["raw_value"].between(0.0, 100.0).all()
    ):
        raise ValueError("NDC PMI dated-release attachment panel integrity check failed")
    cbc_bounced_checks = pd.concat(
        [parse_cbc_bounced_check_release(path.read_bytes(), dates) for path in cbc_bounced_check_paths],
        ignore_index=True,
    )
    if (
        len(cbc_bounced_checks) != 216
        or set(cbc_bounced_checks["sensor_id"]) != {"P6.8_COUNT", "P6.8_AMOUNT"}
        or cbc_bounced_checks["observation_date"].min() != "2016-12-31"
        or cbc_bounced_checks["observation_date"].max() != "2025-11-30"
        or not cbc_bounced_checks["raw_value"].between(0.0, 1.0).all()
    ):
        raise ValueError("CBC bounced-check release panel integrity check failed")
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
        load_twse_margin_cache(margin_root, dates),
        load_mof_normalized_panel(job45_mof_panel_path),
        load_dgbas_earnings_cache(dgbas_earnings_root, dgbas_pages_root, dates),
        pd.concat(
            [parse_taifex_put_call_oi(path.read_bytes(), dates) for path in taifex_paths],
            ignore_index=True,
        ),
        parse_ofr_funding_fsi(ofr_path.read_bytes(), dates),
        fsc_npl,
        fsc_credit_card,
        fsc_credit_card_sales,
        ndc_nmi,
        ndc_pmi,
        cbc_bounced_checks,
    ]
    sloos_observations = pd.concat(
        [
            parse_alfred_initial_release_zip(
                path.read_bytes(),
                component_id=f"P2.4_{series_id}",
                series_id=series_id,
                decision_dates=dates,
            )
            for series_id, path in sloos_paths.items()
        ],
        ignore_index=True,
    )
    sloos_risks = build_sloos_tightening_risks(sloos_observations)
    inflation_observations = pd.concat(
        [
            parse_alfred_initial_release_zip(
                path.read_bytes(),
                component_id=f"P4.1_{series_id}",
                series_id=series_id,
                decision_dates=dates,
            )
            for series_id, path in inflation_paths.items()
        ],
        ignore_index=True,
    )
    inflation_risks = build_us_inflation_reacceleration_risks(inflation_observations)
    round2_frames.append(
        parse_alfred_initial_release_zip(
            nfci_path.read_bytes(),
            component_id="P4.8",
            series_id="NFCI",
            decision_dates=dates,
        )
    )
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
    cross_asset_fred = fred_l1[
        fred_l1["sensor_id"].eq("P4.2")
        & fred_l1["series_id"].eq("DGS2")
        & fred_l1["pit_status"].eq("PIT_CERTIFIED")
        & fred_l1["quality_status"].eq("OK")
    ].rename(columns={"value": "raw_value"})[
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
    cross_asset_inputs = pd.concat([round2_observations, cross_asset_fred], ignore_index=True)
    cross_asset_risks = build_cross_asset_disorder_risks(cross_asset_inputs)
    us2y_minus_fed_target_risks = build_us2y_minus_fed_target_risks(cross_asset_inputs)
    payroll_wage_risks = build_payroll_wage_risks(round2_observations)
    credit_card_delinquency_risks = build_credit_card_delinquency_risks(round2_observations)
    card_spend_nmi_outlook_risks = build_card_spend_nmi_outlook_risks(round2_observations)
    pmi_orders_outlook_risks = build_pmi_orders_outlook_risks(round2_observations)
    bounced_check_risks = build_bounced_check_risks(round2_observations)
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
            "job37/alfred/DRTSCILM_initial_release_2017_2025.zip": sha256_file(sloos_paths["DRTSCILM"]),
            "job37/alfred/DRTSCIS_initial_release_2017_2025.zip": sha256_file(sloos_paths["DRTSCIS"]),
            "job37b/taifex/put_call_oi_monthly_exports": _paths_hash(taifex_paths),
            "job37b/ofr/fsi.csv": sha256_file(ofr_path),
            "job37b/fsc/npl_release_html": _directory_hash(fsc_npl_root),
            "job37b/fsc/credit_card_release_html": _directory_hash(fsc_credit_card_root),
            "job37b/ndc_nmi_release_xlsx": _directory_hash(ndc_nmi_root),
            "job37b/ndc_pmi_release_xlsx": _directory_hash(ndc_pmi_root),
            "job37b/cbc_bounced_checks/release_pages": _directory_hash(cbc_bounced_checks_root),
            **{
                f"job37b/alfred/{series_id}_initial_release_all_vintages.zip": sha256_file(path)
                for series_id, path in inflation_paths.items()
            },
            "job37b/alfred/NFCI_initial_release_2017_2025.zip": sha256_file(nfci_path),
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
            "sensor:P2.4": _aggregate_hash(
                {
                    series_id: sha256_file(path)
                    for series_id, path in sloos_paths.items()
                },
                list(sloos_paths),
            ),
            "sensor:P4.1": _aggregate_hash(
                {series_id: sha256_file(path) for series_id, path in inflation_paths.items()},
                list(inflation_paths),
            ),
            "sensor:P4.8": sha256_file(nfci_path),
            "sensor:P3.9": _paths_hash(taifex_paths),
            "sensor:P2.3": sha256_file(ofr_path),
            "sensor:P2.7": _directory_hash(fsc_npl_root),
            "sensor:P6.7": _directory_hash(fsc_credit_card_root),
            "sensor:P6.6": _aggregate_hash(
                {
                    "fsc_credit_card": _directory_hash(fsc_credit_card_root),
                    "ndc_nmi": _directory_hash(ndc_nmi_root),
                },
                ["fsc_credit_card", "ndc_nmi"],
            ),
            "sensor:P5.4": _directory_hash(ndc_pmi_root),
            "sensor:P6.8": _directory_hash(cbc_bounced_checks_root),
            "sensor:P4.4a": all_pools_hashes["fred_dfedtaru.csv"],
            "sensor:P4.7": all_pools_hashes["dgbas_cpi_release_package"],
            "sensor:P6.4": all_pools_hashes["dgbas_manpower_release_package"],
            "sensor:P4.6": all_pools_hashes["cbc_discount_pages"],
            "sensor:P2.5": _paths_hash(margin_paths),
            "sensor:P6.2": _paths_hash([job45_mof_panel_path, job45_mof_metadata_path, *job45_mof_page_paths, *job45_mof_attachment_paths]),
            "sensor:P6.5": _paths_hash([*dgbas_earnings_paths, *dgbas_earnings_metadata_paths, *dgbas_earnings_page_paths, *dgbas_cpi_paths, *dgbas_cpi_page_paths]),
            "sensor:P3.10": _aggregate_hash(
                {
                    "sox": round2_hashes["nasdaq_sox_2017_2025.json"],
                    "comp": round2_hashes["nasdaq_comp_2017_2025.json"],
                    "usdtwd": _aggregate_hash(round2_hashes, [f"cbc_usdtwd_{year}.html" for year in range(2017, 2026)]),
                    "usdjpy": round2_hashes["fred_dexjpus_2016_2025.csv"],
                    "us2y": sha256_file(fred_path),
                },
                ["sox", "comp", "usdtwd", "usdjpy", "us2y"],
            ),
            "sensor:P4.4b": _aggregate_hash(
                {"us2y": sha256_file(fred_path), "target": all_pools_hashes["fred_dfedtaru.csv"]},
                ["us2y", "target"],
            ),
            **{f"sensor:{sensor_id}": all_pools_hashes["taiex_ohlc_months"] for sensor_id in ["P1.1", "P1.2", "P1.3", "P1.4", "P1.5", "P1.6", "P1.16"]},
        }
    )
    source_evidence_verified = source_hashes_verified(source_hashes)
    if not source_evidence_verified:
        raise ValueError("TW-G certified source evidence hash mismatch")
    files = materialize_foundation(
        decision_dates=dates,
        fred_l1=fred_l1,
        round2_observations=round2_observations,
        additional_risks=pd.concat([p1_risks, cross_asset_risks, us2y_minus_fed_target_risks, payroll_wage_risks, pmi_orders_outlook_risks, card_spend_nmi_outlook_risks, credit_card_delinquency_risks, bounced_check_risks, sloos_risks, inflation_risks], ignore_index=True),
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
                additional_risks=pd.concat([p1_risks, cross_asset_risks, us2y_minus_fed_target_risks, payroll_wage_risks, pmi_orders_outlook_risks, card_spend_nmi_outlook_risks, credit_card_delinquency_risks, bounced_check_risks, sloos_risks, inflation_risks], ignore_index=True),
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
