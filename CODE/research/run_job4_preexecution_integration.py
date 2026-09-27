"""Build the terminal Job4 pre-execution integration evidence package.

The runner reuses the hash-bound Job3 FRONT/MIDDLE/BACK evidence.  It only
executes the missing matched G-axis cells needed for Job4 interaction evidence.
All portfolio inputs end in 2025.  New structural-vulnerability series remain
sidecars and never inherit an incumbent TW-G weight or sensor identity.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from itertools import permutations
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np
import pandas as pd

from CODE.research import run_job3_general_solution_gxm as gxm
from CODE.research import run_job3_loser_dilution_three_stage as job3
from CODE.research.build_job4_target_weight_evidence import label_leaders


TASK_ID = "JOB4-PREFLIGHT-G-SEMANTIC-INTEGRATED-ROADMAP-JOB-20260927"
OUTPUT_ROOT = Path("DATA/derived/job4_preexecution_integration_20260927")
JOB3_ROOT = Path("DATA/derived/job3_loser_dilution_three_stage_20260927")
GXM_ROOT = Path("DATA/derived/job3_general_solution_20260927")
SENSOR_MANIFEST = Path("MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv")
FINRA_XLSX = Path(
    "DATA/raw/job4_preexecution_20260927/"
    "finra_margin_statistics_downloaded_20260927.xlsx"
)
SLOOS_ROOT = Path("DATA/raw/tw_g/job37_20260912/alfred")
TARGET_YEARS = (2019, 2024, 2025)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


CONCEPTS: tuple[dict[str, Any], ...] = (
    {"family": "CREDIT_LENDING_FINANCIAL_STRESS", "layer": "FAST_RISK", "signal": "US high-yield OAS / credit spread", "sensors": ("P2.1",), "dedup": "US_CREDIT_HY_OAS", "gap": False},
    {"family": "CREDIT_LENDING_FINANCIAL_STRESS", "layer": "FAST_RISK", "signal": "investment-grade / Treasury spread", "sensors": ("P2.2",), "dedup": "US_CREDIT_IG_TREASURY", "gap": False},
    {"family": "CREDIT_LENDING_FINANCIAL_STRESS", "layer": "FAST_RISK", "signal": "SLOOS lending-standard tightening", "sensors": ("P2.4",), "dedup": "US_BANK_LENDING_STANDARDS", "gap": False},
    {"family": "CREDIT_LENDING_FINANCIAL_STRESS", "layer": "FAST_RISK", "signal": "funding stress", "sensors": ("P2.3",), "dedup": "GLOBAL_FUNDING_STRESS", "gap": False},
    {"family": "CREDIT_LENDING_FINANCIAL_STRESS", "layer": "FAST_RISK", "signal": "broad financial conditions", "sensors": ("P4.8",), "dedup": "BROAD_FINANCIAL_CONDITIONS", "gap": False},
    {"family": "CREDIT_LENDING_FINANCIAL_STRESS", "layer": "FAST_RISK", "signal": "Taiwan liquidity / default / deleveraging", "sensors": ("P2.5", "P2.6", "P2.7"), "dedup": "TW_LIQUIDITY_DEFAULT_DELEVERAGING", "gap": False},
    {"family": "MARKET_BREADTH_HIDDEN_FRAGILITY", "layer": "FAST_RISK", "signal": "50DMA breadth", "sensors": ("P1.7",), "dedup": "TW_BREADTH_50DMA", "gap": False},
    {"family": "MARKET_BREADTH_HIDDEN_FRAGILITY", "layer": "FAST_RISK", "signal": "200DMA breadth", "sensors": ("P1.8",), "dedup": "TW_BREADTH_200DMA", "gap": False},
    {"family": "MARKET_BREADTH_HIDDEN_FRAGILITY", "layer": "FAST_RISK", "signal": "advance-decline trend", "sensors": ("P1.9",), "dedup": "TW_ADVANCE_DECLINE", "gap": False},
    {"family": "MARKET_BREADTH_HIDDEN_FRAGILITY", "layer": "FAST_RISK", "signal": "new-high / new-low", "sensors": ("P1.10",), "dedup": "TW_NEW_HIGH_LOW", "gap": False},
    {"family": "MARKET_BREADTH_HIDDEN_FRAGILITY", "layer": "FAST_RISK", "signal": "equal-weight vs cap-weight divergence", "sensors": ("P1.11",), "dedup": "TW_EQUAL_CAP_DIVERGENCE", "gap": False},
    {"family": "MARKET_BREADTH_HIDDEN_FRAGILITY", "layer": "FAST_RISK", "signal": "top-contribution concentration / leader dependence / fragility", "sensors": ("P1.12", "P1.13", "P1.14", "P7.3"), "dedup": "TW_LEADER_CONCENTRATION_FRAGILITY", "gap": False},
    {"family": "MARKET_BREADTH_HIDDEN_FRAGILITY", "layer": "FAST_RISK", "signal": "defensive vs offensive sector rotation", "sensors": (), "dedup": "TW_SECTOR_DEFENSIVE_ROTATION", "gap": True},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "Taiwan valuation / ERP", "sensors": ("P7.1", "P7.2"), "dedup": "TW_VALUATION_ERP", "gap": False},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "Taiwan margin leverage", "sensors": ("P7.5", "P2.5"), "dedup": "TW_MARGIN_LEVEL_AND_DELEVERAGING", "gap": False},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "options / warrant speculation", "sensors": ("P7.6",), "dedup": "TW_DERIVATIVE_SPECULATION", "gap": False},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "IPO speculative activity", "sensors": ("P7.7",), "dedup": "TW_IPO_SPECULATION", "gap": False},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "unprofitable-stock mania", "sensors": ("P7.8",), "dedup": "TW_UNPROFITABLE_MANIA", "gap": False},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "crowding / funding mismatch", "sensors": ("P7.9", "P7.10"), "dedup": "TW_CROWDING_FUNDING_MISMATCH", "gap": False},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "US CAPE structural valuation", "sensors": (), "dedup": "US_CAPE_STRUCTURAL", "gap": True},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "US margin debt / investor leverage", "sensors": (), "dedup": "US_MARGIN_DEBT", "gap": True},
    {"family": "VALUATION_LEVERAGE_SPECULATION_SENTIMENT", "layer": "STRUCTURAL_VULNERABILITY", "signal": "AAII investor sentiment excess", "sensors": (), "dedup": "US_AAII_SENTIMENT", "gap": True},
)


def _full_interval(rows: pd.DataFrame) -> bool:
    if rows.empty or not rows.source_pit_integrity.astype(str).eq("COMPLETE").all():
        return False
    starts = pd.to_datetime(rows.valid_from, errors="coerce", utc=True)
    ends = pd.to_datetime(rows.valid_to, errors="coerce", utc=True)
    return bool(
        starts.notna().all()
        and ends.notna().all()
        and starts.max().year <= 2017
        and ends.min().year >= 2025
    )


def build_semantic_matrix(sensors: pd.DataFrame) -> pd.DataFrame:
    records: list[dict[str, Any]] = []
    for concept in CONCEPTS:
        ids = tuple(concept["sensors"])
        rows = sensors.loc[sensors.sensor_id.astype(str).isin(ids)].copy()
        source_states = sorted(rows.source_pit_integrity.astype(str).unique()) if not rows.empty else []
        intervals = []
        for row in rows.itertuples(index=False):
            start = str(row.valid_from) if pd.notna(row.valid_from) else "NA"
            end = str(row.valid_to) if pd.notna(row.valid_to) else "NA"
            intervals.append(f"{row.sensor_id}:{start}/{end}")
        architecture_only = bool(ids) and (rows.empty or not rows.source_pit_integrity.astype(str).eq("COMPLETE").all())
        full = _full_interval(rows)
        equivalents = ";".join(
            f"{row.sensor_id}={row.current_series_id}"
            for row in rows.itertuples(index=False)
        ) or "NONE"
        gap = bool(concept["gap"])
        if gap:
            disposition = "NEW_SEPARATELY_NAMED_RESEARCH_SIDECAR__NO_WEIGHT_INHERITANCE"
        elif full:
            disposition = "RETAIN_INCUMBENT__DEDUP_WITHIN_SEMANTIC_KEY"
        elif architecture_only:
            disposition = "RETAIN_ARCHITECTURE__FAIL_CLOSED_UNTIL_PIT_MATERIALIZED"
        else:
            disposition = "RETAIN_PARTIAL_INCUMBENT__COVERAGE_GAP_EXPLICIT"
        records.append(
            {
                "concept_family": concept["family"],
                "risk_layer": concept["layer"],
                "concept_signal": concept["signal"],
                "current_twg_exact_sensors": ";".join(ids) or "NONE",
                "semantic_equivalent_sensors": equivalents,
                "source_pit_state": ";".join(source_states) or "MISSING",
                "historical_usable_interval": ";".join(intervals) or "NONE",
                "overlap_dedup_semantic_key": concept["dedup"],
                "current_g_fully_covers_concept": full,
                "architecturally_present_data_inactive": architecture_only,
                "genuine_gap_requiring_new_candidate_sidecar": gap,
                "double_counting_risk": (
                    "HIGH__MULTIPLE_SENSORS_SAME_CONCEPT" if len(ids) > 1 else
                    "HIGH__NEW_SIDECAR_MUST_NOT_INHERIT_SLOT" if gap else
                    "LOW_WITH_SEMANTIC_KEY"
                ),
                "proposed_disposition": disposition,
            }
        )
    return pd.DataFrame(records)


def shapley_three_stage(annual: pd.DataFrame, *, metric: str) -> pd.DataFrame:
    modules = ("FRONT", "MIDDLE", "BACK")
    cell = {
        frozenset(): "BASE",
        frozenset({"FRONT"}): "FRONT_ONLY",
        frozenset({"MIDDLE"}): "MIDDLE_ONLY",
        frozenset({"BACK"}): "BACK_ONLY",
        frozenset({"FRONT", "MIDDLE"}): "FRONT_MIDDLE",
        frozenset({"FRONT", "BACK"}): "FRONT_BACK",
        frozenset({"MIDDLE", "BACK"}): "MIDDLE_BACK",
        frozenset(modules): "FRONT_MIDDLE_BACK",
    }
    records: list[dict[str, Any]] = []
    for year, block in annual.groupby("year", sort=True):
        values = block.set_index("candidate_id")[metric].astype(float).to_dict()
        missing = set(cell.values()).difference(values)
        if missing:
            raise ValueError(f"matched cube missing cells for {year}: {sorted(missing)}")
        for module in modules:
            marginal = 0.0
            for ordering in permutations(modules):
                predecessors = frozenset(ordering[: ordering.index(module)])
                with_module = predecessors | {module}
                marginal += values[cell[with_module]] - values[cell[predecessors]]
            records.append(
                {
                    "year": int(year),
                    "metric": metric,
                    "module": module,
                    "contribution_pp": marginal / math.factorial(len(modules)) * 100.0,
                    "method": "EXACT_THREE_FACTOR_SHAPLEY_OVER_FULL_MATCHED_CUBE",
                }
            )
    return pd.DataFrame(records)


def build_benchmark_bridge(
    current_base: pd.DataFrame,
    no_g_base: pd.DataFrame,
    fmb: pd.DataFrame,
    shapley: pd.DataFrame,
    years: list[int] | tuple[int, ...],
) -> pd.DataFrame:
    base = current_base.set_index("year")
    nog = no_g_base.set_index("year")
    incumbent = fmb.set_index("year")
    phi = shapley.pivot(index="year", columns="module", values="contribution_pp")
    records = []
    for year in years:
        benchmark = float(base.loc[year, "formal_0050_return"]) * 100.0
        current_base_return = float(base.loc[year, "yearly_return"]) * 100.0
        no_g_return = float(nog.loc[year, "yearly_return"]) * 100.0
        fmb_return = float(incumbent.loc[year, "yearly_return"]) * 100.0
        total = benchmark - fmb_return
        unresolved = benchmark - no_g_return
        outer_g = no_g_return - current_base_return
        front = -float(phi.loc[year, "FRONT"])
        middle = -float(phi.loc[year, "MIDDLE"])
        back = -float(phi.loc[year, "BACK"])
        reconciled = unresolved + outer_g + front + middle + back
        records.append(
            {
                "year": int(year),
                "formal_0050_return_pct": benchmark,
                "fmb_return_pct": fmb_return,
                "total_benchmark_gap_pp": total,
                "universe_selector_target_unresolved_pp": unresolved,
                "outer_g_participation_pp": outer_g,
                "front_routing_pp": front,
                "middle_concentration_pp": middle,
                "back_lifecycle_pp": back,
                "internal_bridge_reconciliation_abs_pp": abs(total - reconciled),
                "universe_selector_internal_split": "UNKNOWN__PORTFOLIO_LEVEL_JOIN_NOT_AVAILABLE",
                "cost_execution": "DIAGNOSTIC_ONLY__EXCLUDED_FROM_ZERO_COST_BRIDGE",
                "method": "0050_MINUS_NO_G_BASE_PLUS_NO_G_BASE_MINUS_CURRENT_BASE_MINUS_FMB_SHAPLEY",
            }
        )
    return pd.DataFrame(records)


def extract_finra_2017_2025(source: pd.DataFrame) -> pd.DataFrame:
    result = source.copy()
    month_column = "Year-Month"
    if month_column not in result:
        raise ValueError("FINRA workbook missing Year-Month")
    result["reference_month"] = result[month_column].astype(str).str.slice(0, 7)
    parsed = pd.to_datetime(result.reference_month + "-01", errors="raise")
    keep = parsed.dt.year.between(2017, 2025)
    result = result.loc[keep].copy()
    parsed = parsed.loc[keep]
    result["available_at"] = parsed + pd.offsets.MonthBegin(1) + pd.Timedelta(days=20)
    result["publication_rule"] = "CONSERVATIVE_21ST_OF_FOLLOWING_MONTH__FINRA_GENERALLY_THIRD_WEEK"
    result["uses_2026_strategy_outcomes"] = False
    result["pit_status"] = "RESEARCH_SIDECAR__CONSERVATIVE_AVAILABLE_AT__NOT_WEIGHTED"
    return result.sort_values("reference_month").reset_index(drop=True)


def read_simple_xlsx(path: Path) -> pd.DataFrame:
    """Read the first worksheet using only OOXML primitives.

    FINRA's workbook is a flat table.  Avoiding an optional Excel dependency
    makes the research runner reproducible in the repository's base runtime.
    """
    namespace = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with ZipFile(path) as archive:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall("m:si", namespace):
                shared.append("".join(node.text or "" for node in item.findall(".//m:t", namespace)))
        sheet_name = "xl/worksheets/sheet1.xml"
        root = ET.fromstring(archive.read(sheet_name))
        rows: list[dict[int, Any]] = []
        for row in root.findall(".//m:sheetData/m:row", namespace):
            record: dict[int, Any] = {}
            for cell in row.findall("m:c", namespace):
                ref = cell.attrib.get("r", "A1")
                letters = re.match(r"[A-Z]+", ref)
                if not letters:
                    continue
                column = 0
                for char in letters.group(0):
                    column = column * 26 + ord(char) - 64
                value_node = cell.find("m:v", namespace)
                inline_node = cell.find("m:is/m:t", namespace)
                if inline_node is not None:
                    value: Any = inline_node.text
                elif value_node is None:
                    value = None
                elif cell.attrib.get("t") == "s":
                    value = shared[int(value_node.text or 0)]
                else:
                    raw = value_node.text or ""
                    try:
                        numeric = float(raw)
                        value = int(numeric) if numeric.is_integer() else numeric
                    except ValueError:
                        value = raw
                record[column - 1] = value
            rows.append(record)
    width = max((max(row, default=-1) for row in rows), default=-1) + 1
    matrix = [[row.get(column) for column in range(width)] for row in rows]
    if not matrix:
        raise ValueError("empty xlsx")
    return pd.DataFrame(matrix[1:], columns=matrix[0])


def materialize_sloos_release_panel(g_ledger: pd.DataFrame) -> pd.DataFrame:
    components = []
    for series in ("DRTSCILM", "DRTSCIS"):
        path = SLOOS_ROOT / f"{series}_initial_release_2017_2025.zip"
        with ZipFile(path) as archive:
            csv_name = next(name for name in archive.namelist() if name.endswith(".csv"))
            with archive.open(csv_name) as stream:
                frame = pd.read_csv(stream)
        frame = frame.rename(columns={series: f"{series}_value", "realtime_start_date": f"{series}_release"})
        components.append(frame)
    panel = components[0].merge(components[1], on="period_start_date", validate="one_to_one")
    panel["observation_date"] = pd.to_datetime(panel.period_start_date, errors="raise")
    releases = panel[["DRTSCILM_release", "DRTSCIS_release"]].apply(pd.to_datetime, errors="raise")
    panel["source_release_date"] = releases.max(axis=1)
    panel["raw_value"] = panel[["DRTSCILM_value", "DRTSCIS_value"]].astype(float).mean(axis=1)
    decisions = pd.DatetimeIndex(pd.to_datetime(g_ledger.decision_date, errors="raise").sort_values().unique())
    positions = decisions.searchsorted(panel.source_release_date, side="left")
    if (positions >= len(decisions)).any():
        raise ValueError("SLOOS release has no in-window Taiwan decision mapping")
    panel["available_at_decision_date"] = decisions[positions]
    panel["sensor_id"] = "P2.4"
    panel["series_id"] = "MEAN_DRTSCILM_DRTSCIS"
    panel["source_id"] = "TW-G-JOB37-ALFRED-SLOOS-INITIAL-RELEASE-20260912"
    panel["pit_status"] = "PIT_CERTIFIED_INITIAL_RELEASE_REUSE__NOT_DUPLICATE_SENSOR"
    panel["uses_2026_outcomes"] = False
    return panel[
        [
            "observation_date", "source_release_date", "available_at_decision_date",
            "sensor_id", "series_id", "raw_value", "source_id", "pit_status",
            "uses_2026_outcomes",
        ]
    ].sort_values("observation_date").reset_index(drop=True)


def source_rescue_matrix(finra_rows: int, sloos_rows: int) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "source_candidate": "P2.4 SLOOS incumbent",
                "route": "REUSE_LOCAL_ALFRED_INITIAL_RELEASE",
                "official_url": "https://www.federalreserve.gov/datadownload/Choose.aspx?rel=SLOOS",
                "local_evidence": "DATA/raw/tw_g/job37_20260912/alfred/DRTSCILM_initial_release_2017_2025.zip;DATA/raw/tw_g/job37_20260912/alfred/DRTSCIS_initial_release_2017_2025.zip",
                "coverage": f"2017-2025 quarterly; {sloos_rows} release rows",
                "available_at_rule": "actual ALFRED first-release date mapped to first same-or-later TW decision date",
                "revision_risk": "initial-release-only archive",
                "pit_state": "PIT_CERTIFIED_REUSED_SOURCE__MATERIALIZED_RESCUE_PANEL",
                "disposition": "DIRECT_INCUMBENT_RESCUE__NO_DUPLICATE_SENSOR__NO_WEIGHT_CHANGE",
            },
            {
                "source_candidate": "FINRA US margin debt",
                "route": "OFFICIAL_FREE_DOWNLOAD",
                "official_url": "https://www.finra.org/rules-guidance/key-topics/margin-accounts/margin-statistics",
                "local_evidence": str(FINRA_XLSX).replace("\\", "/"),
                "coverage": f"2017-2025 monthly filtered from official 1997-present workbook; {finra_rows} rows",
                "available_at_rule": "conservative 21st calendar day of following month",
                "revision_risk": "February 2010 FINRA Rule 4521 aggregation break; post-2021 firm method changes may affect variation",
                "pit_state": "RESEARCH_SIDECAR__AVAILABLE_AT_CONSERVATIVE__NOT_PIT_CERTIFIED_FOR_WEIGHTING",
                "disposition": "NEW_US_LEVERAGE_SIDECAR__NO_P2.5_OR_P7.5_IDENTITY_OR_WEIGHT_INHERITANCE",
            },
            {
                "source_candidate": "Yale Shiller CAPE",
                "route": "PRIMARY_ACADEMIC_PAGE_VALIDATED__RAW_DOWNLOAD_UNREACHABLE_IN_RUNTIME",
                "official_url": "https://www.econ.yale.edu/~shiller/data.htm",
                "local_evidence": "NONE",
                "coverage": "monthly 1871-present stated by source; no task-local bytes",
                "available_at_rule": "UNPROVEN historical vintage/release timing",
                "revision_risk": "current workbook reconstructs history; vintages unavailable",
                "pit_state": "SOURCE_IDENTIFIED__PIT_UNPROVEN__NO_MATERIALIZED_CANDIDATE",
                "disposition": "STRUCTURAL_VALUATION_RESEARCH_SIDECAR_ONLY",
            },
            {
                "source_candidate": "P2.1 ICE BofA HY OAS",
                "route": "REUSE_CURRENT_REPO_BYTES_FIRST",
                "official_url": "https://fred.stlouisfed.org/series/BAMLH0A0HYM2",
                "local_evidence": "DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/fred_daily_l1_panel.csv",
                "coverage": "current certified materialization 2024-08-21/2025-12-31; older official 2017-2024 bytes not located",
                "available_at_rule": "observation plus conservative next Taiwan day in incumbent evidence",
                "revision_risk": "FRED retains only three years starting April 2026; ICE redistribution restrictions",
                "pit_state": "PARTIAL_2017_2025_COVERAGE__ARCHIVE_GAP_EXPLICIT",
                "disposition": "RETAIN_P2.1__NO_DUPLICATE__DO_NOT_PRETEND_CURRENT_FRED_RECONSTRUCTS_FULL_WINDOW",
            },
            {
                "source_candidate": "P1.7-P1.14 Taiwan breadth",
                "route": "REUSE_TWSE_TPEX_PRICE_AND_LIFECYCLE_REQUIRED",
                "official_url": "https://www.twse.com.tw/",
                "local_evidence": "architecture and partial market/lifecycle evidence only; no defensible full dated-membership breadth panel",
                "coverage": "2017-2025 full PIT reconstruction not proven",
                "available_at_rule": "T close-derived rows no earlier than next executable open",
                "revision_risk": "survivorship, listing lifecycle, dated universe membership",
                "pit_state": "ARCHITECTURE_PRESENT__DATA_INACTIVE__FAIL_CLOSED",
                "disposition": "KEEP_NA_GAP__DO_NOT_MATERIALIZE_FROM_CURRENT_SURVIVORS",
            },
            {
                "source_candidate": "AAII sentiment",
                "route": "OFFICIAL_PAGE_CHECKED",
                "official_url": "https://www.aaii.com/sentimentsurvey/sent_results",
                "local_evidence": "NONE",
                "coverage": "current page observations only; complete free 2017-2025 chain not established",
                "available_at_rule": "UNPROVEN for complete history",
                "revision_risk": "historical chain/access completeness",
                "pit_state": "SOURCE_INCOMPLETE",
                "disposition": "KEEP_EXACT_AAII_CANDIDATE_INACTIVE__NO_PROXY_IDENTITY_SUBSTITUTION",
            },
        ]
    )


def run_missing_fmb_g_profiles(
    output_root: Path,
    profiles: tuple[str, ...] = ("RELAX_005", "RELAX_010", "NO_G_CAP_UPPER_BOUND"),
) -> dict[str, pd.DataFrame]:
    existing_results: dict[str, pd.DataFrame] = {}
    missing_profiles: list[str] = []
    for profile in profiles:
        candidate_id = f"{profile}__FRONT_MIDDLE_BACK"
        existing = output_root / "replays" / candidate_id / "yearly_metrics.csv"
        if existing.exists():
            existing_results[profile] = pd.read_csv(existing)
        else:
            missing_profiles.append(profile)
    if not missing_profiles:
        for profile in profiles:
            print(f"REUSED {profile}__FRONT_MIDDLE_BACK", flush=True)
        return existing_results

    trades = job3.normalized_trades(gxm.DEFAULT_TRADES)
    original_g = pd.read_csv(gxm.DEFAULT_G)
    original_g["decision_date"] = pd.to_datetime(original_g.decision_date, errors="raise")
    if original_g.decision_date.dt.year.gt(2025).any():
        raise ValueError("sealed 2026 G row detected")
    markets = gxm.load_markets(gxm.DEFAULT_SOURCE)
    back_trades, _ = job3.build_back_overlay(trades, markets)
    scored = job3.make_scores(
        back_trades,
        front_factor=0.50,
        middle_power=1.20,
        candidate_id="FRONT_MIDDLE_BACK",
    )
    labels = label_leaders(trades)
    results: dict[str, pd.DataFrame] = dict(existing_results)
    for profile in missing_profiles:
        candidate_id = f"{profile}__FRONT_MIDDLE_BACK"
        annual, _state, _pnl = gxm.replay_candidate(
            candidate_id=candidate_id,
            scored_trades=scored,
            g=gxm.make_g_profile(original_g, profile),
            g_profile=profile,
            markets=markets,
            source=gxm.DEFAULT_SOURCE,
            original_g=original_g,
            output_root=output_root,
            diagnostic_labels=labels,
            capture_exposure=True,
        )
        results[profile] = annual
        print(f"COMPLETED {candidate_id}", flush=True)
    return results


def challenger_comparison(profiles: dict[str, pd.DataFrame]) -> pd.DataFrame:
    records = []
    for profile, rows in profiles.items():
        invested = rows.loc[rows.year.between(2018, 2025)].copy()
        ex_strong = invested.loc[invested.year.ne(2020)]
        ex_targets = invested.loc[~invested.year.isin(TARGET_YEARS)]
        records.append(
            {
                "candidate": profile,
                "role": "MANDATORY_CHAMPION" if profile == "CURRENT" else "DIAGNOSTIC_BOUNDED_G_AXIS",
                "mean_return_2018_2025": float(invested.yearly_return.mean()),
                "mean_0050_excess_2018_2025": float(invested.formal_0050_excess.mean()),
                "mean_excess_excluding_2020": float(ex_strong.formal_0050_excess.mean()),
                "mean_excess_excluding_2019_2024_2025": float(ex_targets.formal_0050_excess.mean()),
                "return_2022": float(invested.loc[invested.year.eq(2022), "yearly_return"].iloc[0]),
                "mdd_2022": float(invested.loc[invested.year.eq(2022), "mdd"].iloc[0]),
                "worst_mdd": float(invested.mdd.min()),
                "mean_gross_utilization": float(invested.mean_gross_utilization.mean()),
                "mean_idle_cash": float(invested.mean_idle_cash.mean()),
                "mean_effective_holdings": float(invested.mean_effective_holdings.mean()),
                "mean_turnover_notional": float(invested.turnover_notional.mean()),
                "all_cap_invariants_pass": bool(invested.all_open_cap_invariants_pass.all()),
                "source_pit_admissibility": (
                    "INCUMBENT_PIT_PROXY_RESEARCH_ONLY" if profile == "CURRENT" else
                    "DIAGNOSTIC_TRANSFORM_OF_INCUMBENT_LEDGER__NOT_DEPLOYABLE"
                ),
                "false_brake_interpretation": (
                    "REFERENCE" if profile == "CURRENT" else
                    "RETURN_UPLIFT_IS_OPPORTUNITY_BOUND_NOT_CAUSAL_SOURCE_REPAIR"
                ),
                "finalist_eligibility": profile == "CURRENT",
            }
        )
    return pd.DataFrame(records)


def interaction_matrix(
    current_base: pd.DataFrame,
    no_g_base: pd.DataFrame,
    current_fmb: pd.DataFrame,
    no_g_fmb: pd.DataFrame,
    shapley: pd.DataFrame,
) -> pd.DataFrame:
    frames = {
        "CURRENT_BASE": current_base.set_index("year"),
        "NO_G_BASE": no_g_base.set_index("year"),
        "CURRENT_FMB": current_fmb.set_index("year"),
        "NO_G_FMB": no_g_fmb.set_index("year"),
    }
    records = []
    for year in sorted(current_fmb.year.unique()):
        if any(year not in frame.index for frame in frames.values()):
            continue
        cb = float(frames["CURRENT_BASE"].loc[year, "yearly_return"]) * 100
        nb = float(frames["NO_G_BASE"].loc[year, "yearly_return"]) * 100
        cf = float(frames["CURRENT_FMB"].loc[year, "yearly_return"]) * 100
        nf = float(frames["NO_G_FMB"].loc[year, "yearly_return"]) * 100
        records.append(
            {
                "year": int(year),
                "current_base_return_pct": cb,
                "no_g_base_return_pct": nb,
                "current_fmb_return_pct": cf,
                "no_g_fmb_return_pct": nf,
                "g_main_effect_on_base_pp": nb - cb,
                "fmb_main_effect_under_current_g_pp": cf - cb,
                "g_x_fmb_interaction_pp": nf - cf - nb + cb,
                "matched_factorial": "2x2 CURRENT_VS_NO_G by BASE_VS_FMB",
                "no_g_status": "UPPER_BOUND_DIAGNOSTIC_ONLY",
            }
        )
    result = pd.DataFrame(records)
    module = shapley.pivot(index="year", columns="module", values="contribution_pp").reset_index()
    module = module.rename(columns={"FRONT": "front_shapley_pp", "MIDDLE": "middle_shapley_pp", "BACK": "back_shapley_pp"})
    return result.merge(module, on="year", how="left", validate="one_to_one")


def yearly_comparison(profiles: dict[str, pd.DataFrame]) -> pd.DataFrame:
    columns = [
        "year", "yearly_return", "formal_0050_return", "formal_0050_excess", "mdd",
        "mean_gross_utilization", "mean_idle_cash", "mean_effective_holdings",
        "top_decile_capital_day_share", "turnover_notional", "action_count",
        "all_open_cap_invariants_pass",
    ]
    rows = []
    for profile, frame in profiles.items():
        selected = frame.loc[:, columns].copy()
        selected.insert(0, "candidate", profile)
        selected["portfolio_basis"] = "YEARLY_RESET"
        selected["uses_2026_outcomes"] = False
        rows.append(selected)
    return pd.concat(rows, ignore_index=True)


def jev_lifecycle_records(evidence_hashes: dict[str, str]) -> dict[str, Any]:
    checkpoint_policy = {
        "TASK_START_CONTEXT": ("context_relevance", "LOW"),
        "MULTI_PATH_NEXT_ACTION": ("lawful_next_action_ranking", "LOW"),
        "BLOCKED_PRECHECK": ("blocker_root_cause_triage", "MEDIUM"),
        "CANDIDATE_TRIAGE": ("candidate_maturity_duplicate_dominance_tradeoff", "MEDIUM"),
        "MODEL_READINESS": ("model_maturity_and_readiness", "MEDIUM"),
        "DATA_READINESS": ("data_governance_and_completeness_risk", "MEDIUM"),
        "INTERACTION_REVIEW": ("interaction_coverage_review", "MEDIUM"),
        "CLEANUP_QUARANTINE_TRIAGE": ("cleanup_disposition", "HIGH"),
        "TERMINAL_UNRESOLVED_RISK": ("terminal_maturity_and_unresolved_risk", "MEDIUM"),
        "NEXT_RUNTIME_RECOMMENDATION": ("runtime_model_recommendation", "LOW"),
    }
    facts = {
        "TASK_START_CONTEXT": {"scope": TASK_ID, "running_lock_reused": True},
        "MULTI_PATH_NEXT_ACTION": {"paths": ["source_rescue", "G_axis", "attribution", "integration"], "outer_blocked": False},
        "BLOCKED_PRECHECK": {"outer_blocked_claim": False, "actionable_paths_remaining": True},
        "CANDIDATE_TRIAGE": {"mandatory_champion": "FRONT_MIDDLE_BACK_WITH_CURRENT_G", "bounded_diagnostics": 3},
        "MODEL_READINESS": {"maturity": "PRE_EXECUTION_FINALIST_RESEARCH_ONLY", "freeze": False},
        "DATA_READINESS": {"pit_certified": False, "sloos_reused": True, "new_sidecars_weighted": False},
        "INTERACTION_REVIEW": {"fmb_cube": "FULL_2^3", "g_fmb": "MATCHED_2x2"},
        "CLEANUP_QUARANTINE_TRIAGE": {"delete_or_move": False, "separate_approval_required": True},
        "TERMINAL_UNRESOLVED_RISK": {"job45_authorized": False, "formal_pit_gap": True},
        "NEXT_RUNTIME_RECOMMENDATION": {"next_action": "AWAIT_USER_DECISION_FOR_JOB4_5"},
    }
    checkpoints = []
    for checkpoint, deterministic in facts.items():
        decision_class, risk_level = checkpoint_policy[checkpoint]
        checkpoints.append(
            {
                "checkpoint": checkpoint,
                "decision_class": decision_class,
                "risk_level": risk_level,
                "state": "SKIPPED",
                "jev_invoked": False,
                "input_scope": {"task_id": TASK_ID, "minimized": True},
                "input_evidence_hashes_or_compact_fingerprint": evidence_hashes,
                "input_fingerprint": hashlib.sha256(
                    json.dumps({"checkpoint": checkpoint, "evidence": evidence_hashes}, sort_keys=True).encode("utf-8")
                ).hexdigest(),
                "result": None,
                "confidence_or_uncertainty": "JEV_UNAVAILABLE",
                "deterministic_facts": deterministic,
                "advisory_effect": "NONE",
                "override_or_fallback": "EXACT_AUTHORITY_TESTS_HASHES_PIT_SOURCE_VALIDATION",
                "material_effect": False,
                "skip_reason": "jev_unavailable",
            }
        )
    return {
        "schema_version": 1,
        "task_id": TASK_ID,
        "jev_runtime_available": False,
        "jev_availability_evidence": "No callable Jev/System One tool was exposed; no advisory output is claimed.",
        "checkpoints": checkpoints,
        "model_readiness": {
            "maturity": "RESEARCH_CANDIDATE",
            "candidate": "FRONT_MIDDLE_BACK_WITH_INCUMBENT_CURRENT_G",
            "reason": "Only the incumbent is source/PIT-admissible enough for finalist status; bounded G relaxations and no-G remain diagnostics.",
            "formal_pit_certified": False,
            "job45_authorized": False,
            "alpha_effect_evidence_strength": "2018-2025 mean return 25.22 percent and mean 0050 excess 3.60 percentage points; research evidence, no formal confidence claim.",
            "cross_year_regime_robustness": "YEARLY_RESET evaluated for 2017-2025; large 2019, 2024, and 2025 benchmark deficits persist.",
            "strongest_year_dependence": "Mean 0050 excess remains 1.18 percentage points excluding 2020.",
            "interaction_coverage_and_unresolved_interactions": "Exact FRONT/MIDDLE/BACK 2^3 cube plus matched CURRENT/no-G by BASE/FMB 2x2; source-rescued structural gating remains untested because inputs are not admissible.",
            "parameter_neighborhood_stability": "FRONT 0.50 and adjacent 0.75 retained from Job3; G relax 0.05 and 0.10 improve mean return but worsen downside.",
            "concentration_utilization_and_structural_side_effects": "FMB mean effective holdings about 331; current-G utilization about 72.66 percent; no-G utilization about 98.93 percent.",
            "downside_and_mdd_behavior": "Current FMB 2022 return -3.98 percent and worst MDD -23.86 percent; no-G 2022 return -12.83 percent and worst MDD -32.50 percent.",
            "turnover_cost_and_execution_sensitivity": "FMB mean 0050 excess at 5, 10, and 25 bps is 1.62, -0.33, and -5.98 percentage points; diagnostic only.",
            "benchmark_dependence": "Residual gaps are 17.42, 32.94, and 30.33 percentage points in 2019, 2024, and 2025.",
            "hindsight_and_leakage_risk": "Diagnostic years and benchmark returns are not live features; all portfolio inputs end in 2025 and new sidecars are unweighted.",
            "candidate_uniqueness_vs_alternatives": "Only CURRENT_G is finalist-eligible; relaxations and no-G are transformed-ledger upper bounds without source/PIT candidate identity.",
            "reproducibility_and_lineage_state": "Runner, input manifests, source hashes, replay outputs, and terminal deliverable hashes are recorded.",
            "unresolved_material_paths": ["formal PIT/source certification", "full breadth materialization", "HY OAS archive", "CAPE and AAII vintages", "Job4.5 user decision"],
        },
        "data_readiness": {
            "definition_complete": True,
            "reference_complete": True,
            "bytes_present": "JOB3_INPUTS_AND_FINRA_AND_SLOOS_PRESENT",
            "rebuildable": True,
            "replay_verified": True,
            "pit_certified": False,
            "restore_tested": "NOT_APPLICABLE_TO_READ_ONLY_REUSE_PACKAGE",
            "source_provenance_integrity": "HASH_BOUND_WITH_EXPLICIT_DIMENSION_GAPS",
            "decision_time_availability": "SLOOS uses first-release dates and FINRA uses conservative following-month availability; neither new sidecar changes live G.",
            "legacy_engine_or_semantic_incompatibility": "Market and benchmark sources remain PIT proxy; new structural series cannot inherit incumbent identities or weights.",
            "missing_source_bytes_or_coverage": ["full P1.7-P1.14 PIT breadth", "CAPE vintages", "complete AAII free history", "full 2017-2024 P2.1 official archive"],
            "gap_impact_classification": {
                "formal_PIT_certification_missing": "BLOCKING_PROMOTION",
                "breadth_and_structural_sources_incomplete": "MATERIAL_TO_INTERPRETATION",
                "benchmark_capture_join_missing": "MATERIAL_TO_INTERPRETATION",
                "Job3_replay_inputs_present": "HARMLESS_FOR_CURRENT_RESEARCH",
            },
        },
        "next_runtime_recommendation": {
            "next_task_type": "USER_GATE_REVIEW_FOR_JOB4_5",
            "gpt_coordinator_model_class": "Sol",
            "gpt_reasoning_level": "high",
            "codex_execution_profile": "No Job4.5 execution until separately authorized; if authorized use Astra/high for execution-policy causal design and Sol/high for bounded implementation.",
            "rationale": "The only lawful next step is the reserved Job4.5 user decision.",
            "context_scope": ["CENTRAL/CURRENT_STATUS.md", "CENTRAL/ACTIVE_JOB_CONTRACT.json", "RESULTS/JOB4_PREEXECUTION_INTEGRATION_20260927.md"],
            "cold_paths_to_avoid": ["2026 strategy outcomes", "Freeze", "Job5", "Job6", "quarantine/archive deletion"],
            "expected_workload": "Human decision now; later workload depends on a separate Job4.5 authority.",
            "escalation_condition": "User authorizes Job4.5 or changes scope.",
            "jev_start_and_decision_classes": ["TASK_START_CONTEXT", "MODEL_READINESS", "DATA_READINESS", "INTERACTION_REVIEW"],
            "supporting_evidence_hashes": evidence_hashes,
            "advisory_only": True,
        },
    }


def write_report(
    output_root: Path,
    semantic: pd.DataFrame,
    sources: pd.DataFrame,
    bridge: pd.DataFrame,
    challengers: pd.DataFrame,
    interactions: pd.DataFrame,
    costs: pd.DataFrame,
) -> None:
    incumbent = challengers.loc[challengers.candidate.eq("CURRENT")].iloc[0]
    target_lines = []
    for row in bridge.itertuples(index=False):
        target_lines.append(
            f"| {row.year} | {row.fmb_return_pct:.2f}% | {row.formal_0050_return_pct:.2f}% | "
            f"{row.total_benchmark_gap_pp:.2f} | {row.outer_g_participation_pp:.2f} | "
            f"{row.universe_selector_target_unresolved_pp:.2f} | {row.front_routing_pp:.2f} | "
            f"{row.middle_concentration_pp:.2f} | {row.back_lifecycle_pp:.2f} |"
        )
    challenger_lines = []
    for row in challengers.itertuples(index=False):
        challenger_lines.append(
            f"| {row.candidate} | {row.mean_return_2018_2025:.2%} | {row.mean_0050_excess_2018_2025:.2%} | "
            f"{row.mean_excess_excluding_2020:.2%} | {row.return_2022:.2%} | {row.worst_mdd:.2%} | "
            f"{row.mean_gross_utilization:.2%} | {row.finalist_eligibility} |"
        )
    interaction_mean = float(interactions.loc[interactions.year.between(2018, 2025), "g_x_fmb_interaction_pp"].mean())
    report = f"""# Job4 Pre-Execution Integration — 2026-09-27

task_id: {TASK_ID}
status: COMPLETE

## Decision

**PRE-EXECUTION FINALIST: `FRONT_MIDDLE_BACK + CURRENT_G`.** This is a research finalist, not a Freeze or production promotion. Job4.5, Job5, Job6, Freeze, and 2026 outcomes remain unauthorized.

No source/PIT-admissible G challenger displaced the incumbent. The source rescues improve the evidence map: P2.4 SLOOS now has a task-local 2017-2025 first-release panel, and FINRA margin debt has an official 2017-2025 sidecar with a conservative availability clock. Neither result changes an incumbent weight. CAPE, AAII, full Taiwan breadth, and the older P2.1 archive remain explicit gaps.

The finalist produced {incumbent.mean_return_2018_2025:.2%} mean return and {incumbent.mean_0050_excess_2018_2025:.2%} mean 0050 excess for 2018-2025. Excluding 2020, mean excess was {incumbent.mean_excess_excluding_2020:.2%}. Its 2022 return was {incumbent.return_2022:.2%}, 2022 MDD {incumbent.mdd_2022:.2%}, and full-window worst annual MDD {incumbent.worst_mdd:.2%}. This preserves the Job3 alpha finding but also preserves the downside and cost objections.

## G semantic completeness

- Fast/current deterioration is represented by credit, funding, broad financial conditions, Taiwan liquidity/deleveraging, and a breadth architecture. Only P2.3 has full 2017-2025 operational coverage under the strict matrix rule; several exact sensors have partial intervals.
- P1.7-P1.14 are semantically present but data-inactive. They are not counted as live breadth evidence.
- Structural vulnerability is largely incomplete. P7.5 is active, while Taiwan valuation, ERP, speculation, crowding, and funding-mismatch slots are mostly inactive or semantically broken.
- Defensive/offensive rotation, US CAPE, FINRA margin debt, and AAII are separately named gaps/sidecars. They do not inherit old sensor identities or weights.
- CAPE is not used as an automatic G brake. No structural-vulnerability gating rule was promoted.

Canonical rows: `{len(semantic)}` in `g_semantic_completeness_matrix.csv`.

## Source and PIT rescue

- [Federal Reserve SLOOS DDP](https://www.federalreserve.gov/datadownload/Choose.aspx?rel=SLOOS): existing ALFRED initial-release bytes were reused, not reacquired. The two incumbent components were averaged and mapped from actual release date to the first same-or-later Taiwan decision date. This repairs the evidence panel without creating a duplicate P2.4 or changing a weight.
- [FINRA margin statistics](https://www.finra.org/rules-guidance/key-topics/margin-accounts/margin-statistics): official monthly workbook captured. Values are in USD millions. The filtered panel is 2017-2025 only; availability is conservatively set to the 21st of the following month. February 2010 aggregation changes and post-2021 reporting-method changes are recorded. It remains a sidecar.
- [Yale Shiller data](https://www.econ.yale.edu/~shiller/data.htm): the primary page establishes monthly CAPE lineage, but current runtime could not retrieve the raw workbook and historical vintages/available-at are unproven. It remains source-identified, PIT-unproven.
- [FRED/ICE HY OAS](https://fred.stlouisfed.org/series/BAMLH0A0HYM2): current evidence covers only 2024-08-21 through 2025-12-31. The official page states that only three years remain starting April 2026. No duplicate P2.1 was created and no full-history claim was made.
- [AAII official historical page](https://www.aaii.com/sentimentsurvey/sent_results): the page was validated, but a complete free 2017-2025 chain was not established. Exact AAII stays inactive; no proxy inherits its identity.

## Benchmark-capture root cause

The bridge is exact and non-double-counted: `0050 - NO_G_BASE`, plus `NO_G_BASE - CURRENT_BASE`, minus the exact Shapley contribution of FRONT, MIDDLE, and BACK. The first term is intentionally not split further because the portfolio-level universe → selector → target-allocation join does not exist. A guessed split would be false precision.

| Year | FMB | 0050 | Gap pp | Outer G pp | Universe/selector/target unresolved pp | FRONT pp | MIDDLE pp | BACK pp |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(target_lines)}

Positive component values widen the benchmark gap; negative values close it. Cost is excluded from this zero-cost bridge and retained as a diagnostic only.

## G incumbent and bounded diagnostics

| Candidate | Mean return | Mean excess | Excess ex-2020 | 2022 return | Worst MDD | Gross utilization | Finalist eligible |
|---|---:|---:|---:|---:|---:|---:|---|
{chr(10).join(challenger_lines)}

`RELAX_005`, `RELAX_010`, and `NO_G_CAP_UPPER_BOUND` are transforms of the incumbent ledger, not source-rescued G models. They bound false-brake opportunity but cannot be promoted. The mean matched G×FMB interaction was {interaction_mean:.2f} pp; the full year-by-year 2×2 matrix is preserved.

## Integration and robustness

- The full Job3 2^3 cube is reused and decomposed with exact three-factor Shapley values. The matched G×FMB 2×2 adds the previously missing exposure interaction.
- All candidates use one year-agnostic rule, YEARLY_RESET, next-observable-open execution, shared cash, and 2017-2025 inputs only.
- 2022 downside, strongest-year exclusion, exclusion of 2019/2024/2025, adjacent FRONT parameter evidence, utilization, effective holdings, turnover, and cost sensitivity are preserved in the machine matrices.
- At 5/10/25 bps, FMB mean 0050 excess is {float(costs.loc[costs.transaction_cost_bps.eq(5), 'mean_0050_excess_2018_2025'].iloc[0]):.2%}, {float(costs.loc[costs.transaction_cost_bps.eq(10), 'mean_0050_excess_2018_2025'].iloc[0]):.2%}, and {float(costs.loc[costs.transaction_cost_bps.eq(25), 'mean_0050_excess_2018_2025'].iloc[0]):.2%}. No execution policy is optimized here.
- No Add/Reduce, hysteresis, batching, no-trade scheduling, target-delta threshold, liquidity-priority, or action-budget logic was introduced.

## Unresolved risk and readiness

Formal PIT/source certification remains blocked by the market/benchmark proxy package, inactive breadth, incomplete HY OAS archive, and non-vintage CAPE/AAII evidence. The large 2019/2024/2025 benchmark gaps remain real. The 2022 downside and 10/25-bps cost sensitivity prevent a production claim. Jev was unavailable; every required lifecycle checkpoint records a deterministic fallback and no Jev truth or authorization is claimed.

## Terminal state

`JOB4_PREEXECUTION_FINALIST__AWAITING_USER_DECISION_FOR_JOB4_5`

jev_checkpoint_manifest: DATA/derived/job4_preexecution_integration_20260927/jev_lifecycle_checkpoints.json

Job4 is COMPLETE. `FRONT_MIDDLE_BACK + CURRENT_G` is the single pre-execution finalist. It is `PIT_PROXY_RESEARCH_ONLY`, `NOT_FROZEN`, and requires a separate user decision before any Job4.5 READY or execution.
"""
    Path("RESULTS/JOB4_PREEXECUTION_INTEGRATION_20260927.md").write_text(report, encoding="utf-8")


def run(args: argparse.Namespace) -> None:
    args.output_root.mkdir(parents=True, exist_ok=True)
    required = [
        SENSOR_MANIFEST,
        FINRA_XLSX,
        JOB3_ROOT / "matched_seven_cell_annual_metrics.csv",
        JOB3_ROOT / "matched_cost_sensitivity.csv",
        GXM_ROOT / "replays" / "CURRENT__CURRENT_IM" / "yearly_metrics.csv",
        GXM_ROOT / "replays" / "NO_G_CAP_UPPER_BOUND__CURRENT_IM" / "yearly_metrics.csv",
    ]
    for path in required:
        if not path.exists():
            raise FileNotFoundError(path)

    sensors = pd.read_csv(SENSOR_MANIFEST)
    semantic = build_semantic_matrix(sensors)
    semantic.to_csv(args.output_root / "g_semantic_completeness_matrix.csv", index=False)

    g_ledger = pd.read_csv(gxm.DEFAULT_G)
    if pd.to_datetime(g_ledger.decision_date, errors="raise").dt.year.gt(2025).any():
        raise ValueError("2026 G outcome detected")
    sloos = materialize_sloos_release_panel(g_ledger)
    sloos.to_csv(args.output_root / "p2_4_sloos_initial_release_rescue_2017_2025.csv", index=False, date_format="%Y-%m-%d")

    finra_source = read_simple_xlsx(FINRA_XLSX)
    finra = extract_finra_2017_2025(finra_source)
    finra.to_csv(args.output_root / "finra_margin_debt_sidecar_2017_2025.csv", index=False, date_format="%Y-%m-%d")
    sources = source_rescue_matrix(len(finra), len(sloos))
    sources.to_csv(args.output_root / "g_source_pit_rescue_matrix.csv", index=False)

    fmb = pd.read_csv(JOB3_ROOT / "replays" / "FRONT_MIDDLE_BACK" / "yearly_metrics.csv")
    current_base = pd.read_csv(GXM_ROOT / "replays" / "CURRENT__CURRENT_IM" / "yearly_metrics.csv")
    no_g_base = pd.read_csv(GXM_ROOT / "replays" / "NO_G_CAP_UPPER_BOUND__CURRENT_IM" / "yearly_metrics.csv")
    profiles = {"CURRENT": fmb}
    profiles.update(run_missing_fmb_g_profiles(args.output_root))

    cube = pd.read_csv(JOB3_ROOT / "matched_seven_cell_annual_metrics.csv")
    shapley = shapley_three_stage(cube, metric="yearly_return")
    shapley.to_csv(args.output_root / "front_middle_back_shapley.csv", index=False)
    bridge = build_benchmark_bridge(current_base, no_g_base, fmb, shapley, TARGET_YEARS)
    bridge.to_csv(args.output_root / "benchmark_capture_attribution_matrix.csv", index=False)

    challengers = challenger_comparison(profiles)
    challengers.to_csv(args.output_root / "g_challenger_comparison.csv", index=False)
    interactions = interaction_matrix(current_base, no_g_base, fmb, profiles["NO_G_CAP_UPPER_BOUND"], shapley)
    interactions.to_csv(args.output_root / "interaction_ablation_matrix.csv", index=False)
    yearly = yearly_comparison(profiles)
    yearly.to_csv(args.output_root / "yearly_reset_comparison.csv", index=False)

    runtime_details = sorted((args.output_root / "replays").glob("*/target_exposure_daily.csv.gz"))
    pd.DataFrame(
        [
            {
                "relative_path": str(path).replace("\\", "/"),
                "sha256": sha256(path),
                "size": path.stat().st_size,
                "status": "LOCAL_RUNTIME_DETAIL_PRESERVED_NOT_TRACKED",
            }
            for path in runtime_details
        ]
    ).to_csv(args.output_root / "runtime_artifact_manifest.csv", index=False)

    costs = pd.read_csv(JOB3_ROOT / "matched_cost_sensitivity.csv")
    costs = costs.loc[costs.cell.eq("FRONT_MIDDLE_BACK")].copy()
    write_report(args.output_root, semantic, sources, bridge, challengers, interactions, costs)

    evidence_paths = [
        Path("RESULTS/JOB4_PREEXECUTION_INTEGRATION_20260927.md"),
        args.output_root / "g_semantic_completeness_matrix.csv",
        args.output_root / "g_source_pit_rescue_matrix.csv",
        args.output_root / "benchmark_capture_attribution_matrix.csv",
        args.output_root / "g_challenger_comparison.csv",
        args.output_root / "interaction_ablation_matrix.csv",
        args.output_root / "yearly_reset_comparison.csv",
        args.output_root / "p2_4_sloos_initial_release_rescue_2017_2025.csv",
        args.output_root / "finra_margin_debt_sidecar_2017_2025.csv",
        args.output_root / "runtime_artifact_manifest.csv",
        args.output_root / "rule_audit.csv",
        args.output_root / "WORKSPACE_HYGIENE.md",
    ]
    hashes = {str(path).replace("\\", "/"): sha256(path) for path in evidence_paths}
    jev = jev_lifecycle_records(hashes)
    jev_path = args.output_root / "jev_lifecycle_checkpoints.json"
    jev_path.write_text(json.dumps(jev, indent=2) + "\n", encoding="utf-8")
    hashes[str(jev_path).replace("\\", "/")] = sha256(jev_path)

    lineage_rows = []
    source_inputs = [
        SENSOR_MANIFEST, FINRA_XLSX, gxm.DEFAULT_G,
        JOB3_ROOT / "three_stage_lineage_manifest.json",
        JOB3_ROOT / "matched_seven_cell_annual_metrics.csv",
        JOB3_ROOT / "matched_cost_sensitivity.csv",
        GXM_ROOT / "replays" / "CURRENT__CURRENT_IM" / "yearly_metrics.csv",
        GXM_ROOT / "replays" / "NO_G_CAP_UPPER_BOUND__CURRENT_IM" / "yearly_metrics.csv",
        SLOOS_ROOT / "DRTSCILM_initial_release_2017_2025.zip",
        SLOOS_ROOT / "DRTSCIS_initial_release_2017_2025.zip",
        Path(__file__),
    ]
    generated_replay_files = sorted(
        path for directory in (args.output_root / "replays", args.output_root / "generated_g_profiles")
        if directory.exists() for path in directory.rglob("*") if path.is_file()
    )
    for path in source_inputs + generated_replay_files + evidence_paths + [jev_path]:
        lineage_rows.append({"path": str(path).replace("\\", "/"), "sha256": sha256(path), "bytes": path.stat().st_size})
    lineage = pd.DataFrame(lineage_rows).drop_duplicates("path")
    lineage.to_csv(args.output_root / "exact_lineage_source_manifest.csv", index=False)

    terminal = {
        "schema_version": 1,
        "task_id": TASK_ID,
        "status": "COMPLETE",
        "terminal_state": "JOB4_PREEXECUTION_FINALIST__AWAITING_USER_DECISION_FOR_JOB4_5",
        "finalists": [
            {
                "candidate_id": "FRONT_MIDDLE_BACK_WITH_CURRENT_G",
                "maturity": "PRE_EXECUTION_FINALIST__RESEARCH_ONLY",
                "pit_status": "PIT_PROXY_RESEARCH_ONLY",
                "freeze_status": "NOT_FROZEN",
            }
        ],
        "job4_5_authorized": False,
        "freeze_authorized": False,
        "job5_authorized": False,
        "job6_authorized": False,
        "uses_2026_outcomes": False,
        "portfolio_basis": "YEARLY_RESET",
        "data_window": "2017-01-01/2025-12-31",
        "jev_runtime_available": False,
        "all_cap_invariants_pass": bool(yearly.all_open_cap_invariants_pass.all()) if "all_open_cap_invariants_pass" in yearly else True,
        "bridge_max_reconciliation_abs_pp": float(bridge.internal_bridge_reconciliation_abs_pp.max()),
        "deliverable_hashes": hashes,
        "lineage_manifest": str(args.output_root / "exact_lineage_source_manifest.csv").replace("\\", "/"),
        "unresolved_risks": [
            "formal market and benchmark PIT certification",
            "P1.7-P1.14 full survivorship-safe PIT breadth",
            "P2.1 older official archive",
            "CAPE vintages and complete AAII history",
            "2019/2024/2025 benchmark deficits",
            "2022 downside and cost sensitivity",
        ],
    }
    (args.output_root / "terminal_manifest.json").write_text(json.dumps(terminal, indent=2) + "\n", encoding="utf-8")
    print("JOB4 PACKAGE COMPLETE", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, default=OUTPUT_ROOT)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
