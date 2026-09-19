"""Materialize the fail-closed 2017-2025 TW-G daily foundation."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Mapping, Sequence

import pandas as pd

from CODE.tw_g.engine import (
    DailyStateInput,
    GEngineControls,
    POOL_BUDGETS,
    SensorRisk,
    TWGStateEngine,
    validate_pool_budgets,
    p1_acceleration_on,
    pool_snapshot,
    rolling_pit_percentile,
)
from CODE.tw_g.pit import asof_decision_panel, canonical_frame_sha256, reject_forbidden_input_columns
from CODE.tw_g.sources import build_round2_sensor_risks


SUPPORTED_FRED_FORMULAS = {
    "P2.1": "LEVEL_HIGHER_RISK",
    "P2.2": "LEVEL_HIGHER_RISK",
    "P4.2": "US2Y_LEVEL_V20_V5",
    "P4.5": "INVERSE_CURVE_LEVEL",
}
EXPECTED_FRED_SERIES = {
    "P2.1": "BAMLH0A0HYM2",
    "P2.2": "BAA10Y",
    "P4.2": "DGS2",
    "P4.5": "T10Y2Y",
}
SOURCE_UNITS = {
    "P3.1": "TAIEX index points",
    "P3.2": "VIX index points",
    "P3.4": "SOX index points",
    "P3.5": "Nasdaq Composite index points",
    "P3.6": "NTD per USD",
    "P4.7": "CPI index points",
    "P6.4": "Unemployment rate percent",
    "P3.7": "JPY per USD",
    "P4.3": "Percent",
    "P4.4a": "Percent",
    "P2.6": "Percent",
}
FINAL_G_CONTRACT_HANDOFF = "HISTORY/ingress/JOB1-TWG-FINAL-G-CLOSURE-20260911-24/HANDOFF.md"

# Retained series for these slots are evidence only.  They cannot feed an
# original tuned slot until its exact semantics are reproducibly recovered.
SEMANTIC_FAIL_CLOSED_SENSOR_IDS = frozenset(
    {
        "P3.9", "P4.4b", "P5.2", "P5.4", "P5.6", "P5.7",
        "P5.9", "P6.6", "P6.8", "P7.10",
    }
)
PROXY_ALLOWED_SENSOR_IDS = frozenset({"P2.3", "P6.7"})


def _contract(
    lineage_id: str,
    formula_id: str,
    source_id: str,
    source_path_or_url: str,
    reason: str,
    *,
    replacement: bool = False,
    lineage_kind: str | None = None,
) -> dict[str, str]:
    return {
        "lineage_id": lineage_id,
        "lineage_kind": lineage_kind or ("REPLACEMENT_V1" if replacement else "ORIGINAL"),
        "formula_id": formula_id,
        "source_id": source_id,
        "source_path_or_url": source_path_or_url,
        "reason": reason,
    }


# These are conceptual contracts, not evidence of a materialized observation.  A
# pending contract must therefore remain date-level NA until its exact PIT panel
# passes the normal source-certification path.
FINAL_G_SENSOR_CONTRACTS = {
    "P1.6": _contract("P1.6", "0.60_STRUCTURE_BREAK_0.40_BREAKOUT_FAILURE", "TWSE_MI_INDEX", "https://www.twse.com.tw/zh/trading/historical/mi-index.html", "TAIEX OHLC original formula is frozen; PIT panel remains pending."),
    "P1.7": _contract("P1.7", "ONE_MINUS_SHARE_CLOSE_ABOVE_MA50", "TWSE_MI_INDEX_TPEX_DAILY_QUOTES", "https://www.twse.com.tw/zh/trading/historical/mi-index.html", "PIT ordinary-equity breadth panel remains pending."),
    "P1.8": _contract("P1.8", "ONE_MINUS_SHARE_CLOSE_ABOVE_MA200", "TWSE_MI_INDEX_TPEX_DAILY_QUOTES", "https://www.tpex.org.tw/en-us/mainboard/trading/info/pricing.html", "PIT ordinary-equity breadth panel remains pending."),
    "P1.9": _contract("P1.9", "NEG_ROBUST_NORM_20D_ADVANCERS_MINUS_DECLINERS", "TWSE_MI_INDEX_TPEX_DAILY_QUOTES", "https://www.twse.com.tw/zh/trading/historical/mi-index.html", "PIT advance-decline panel remains pending."),
    "P1.10": _contract("P1.10", "NEG_LOG_NH52W_PLUS1_OVER_NL52W_PLUS1", "TWSE_MI_INDEX_TPEX_DAILY_QUOTES", "https://www.twse.com.tw/zh/trading/historical/mi-index.html", "PIT 52-week high/low panel remains pending."),
    "P1.11": _contract("P1.11", "NEG_EQUAL_WEIGHT_RETURN20_MINUS_TAIEX_RETURN20", "TWSE_MI_INDEX_TPEX_DAILY_QUOTES", "https://www.twse.com.tw/zh/trading/historical/mi-index.html", "PIT equal-weight ordinary-equity panel remains pending."),
    "P1.12": _contract("P1.12", "TOP10_ABS_PRIOR_MCAP_WEIGHTED_RETURN_CONTRIBUTION", "TWSE_MI_QFIIS_MI_INDEX", "https://www.twse.com.tw/en/trading/foreign/mi-qfiis.html", "PIT market-cap contribution panel remains pending."),
    "P1.13": _contract("P1.13", "ABS_TAIEX_RETURN20_MINUS_EX2330_PIT_MCAP_RETURN20", "TWSE_MI_QFIIS_MI_INDEX", "https://www.twse.com.tw/en/trading/foreign/mi-qfiis.html", "PIT market-cap basket panel remains pending."),
    "P1.14": _contract("P1.14", "ONE_MINUS_TOP10_PIT_MCAP_LEADERS_ABOVE_MA50_SHARE", "TWSE_MI_QFIIS_MI_INDEX", "https://www.twse.com.tw/en/trading/foreign/mi-qfiis.html", "PIT top-ten leader panel remains pending."),
    "P1.15": _contract("P1.15", "LIMIT_DOWN_BREADTH_WEIGHTED", "TWSE_MI_INDEX_TPEX_DAILY_QUOTES", "https://www.tpex.org.tw/en-us/mainboard/trading/info/pricing.html", "PIT daily return breadth panel remains pending."),
    "P2.3": _contract("P2.3R_OFR_FUNDING_STRESS_V1", "0.60_FUNDING_LEVEL_PCT_0.40_FUNDING_DELTA5_PCT", "OFR_FINANCIAL_STRESS_INDEX", "https://www.financialresearch.gov/financial-stress-index/", "Official OFR Funding-category download is the required PIT-safe replacement; panel remains pending.", replacement=True),
    "P2.4": _contract("P2.4", "MEAN_FIRST_RELEASE_DRTSCILM_DRTSCIS", "ALFRED_SLOOS", "https://alfred.stlouisfed.org/", "ALFRED first-release SLOOS extraction remains pending."),
    "P2.5": _contract("P2.5", "0.70_NEG_DELTA5_LOG_MARGIN_0.30_NEG_DELTA20_LOG_MARGIN", "TWSE_MI_MARGN", "https://www.twse.com.tw/zh/trading/historical/marginTrading.html", "Official cached MI_MARGN objects require resumable contiguous PIT-panel acquisition."),
    "P2.7": _contract("P2.7", "0.60_DELTA12M_NPL_0.40_DELTA3M_NPL", "FSC_DOMESTIC_BANK_NPL", "https://www.banking.gov.tw/", "Domestic-bank Financial Indicators release extraction remains pending."),
    "P3.8": _contract("P3.8", "0.70_NEG_SUM5_FOREIGN_FLOW_RATIO_0.30_NEG_SUM20_FOREIGN_FLOW_RATIO", "TWSE_T86", "https://www.twse.com.tw/zh/trading/foreign/t86.html", "Official T86 numerator plus matched-scope turnover panel remains pending."),
    "P3.9": _contract("P3.9R_TAIFEX_PUTCALL_OI_V1", "0.70_PCT_PUT_CALL_OI_0.30_PCT_DELTA5", "TAIFEX_PUT_CALL_RATIO", "https://www.taifex.com.tw/cht/3/pcRatio", "Official TAIFEX Put/Call OI replacement panel remains pending.", replacement=True),
    "P3.10": _contract("P3.10", "RMS_PCT_ABS_1D_SHOCK_SOX_COMP_USDTWD_USDJPY_US2Y", "MULTI_OFFICIAL_CROSS_ASSET", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2", "Frozen cross-asset component contract awaits PIT panel assembly."),
    "P4.1": _contract("P4.1", "0.60_CORE_PCE_ACCEL_0.40_CORE_CPI_ACCEL", "ALFRED_CORE_PCE_CORE_CPI", "https://alfred.stlouisfed.org/", "Earliest-vintage Core PCE/Core CPI panel remains pending."),
    "P4.4b": _contract("P4.4bR_US2Y_MINUS_FED_TARGET_V1", "0.70_PCT_DGS2_MINUS_DFEDTARU_0.30_PCT_DELTA20", "FRED_DGS2_DFEDTARU", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2,DFEDTARU", "Official Fed forward-expectation replacement panel remains pending.", replacement=True),
    "P4.8": _contract("P4.8", "NFCI_LEVEL", "ALFRED_NFCI", "https://alfred.stlouisfed.org/", "Earliest-vintage NFCI panel remains pending."),
    "P5.1": _contract("P5R.1_REPORTED_REVENUE_DETERIORATION_BREADTH", "100_NEGATIVE_REVENUE_YOY_ISSUER_BREADTH", "MOPS_MONTHLY_REVENUE_FOUR_LANE_ARCHIVE", "DATA/derived/job2_g_gate/job2a5_p5_p7_source_closure_20260919/p5_1_monthly_revenue_breadth_2017_2025.csv", "Job2-authorized P5 redesign; source eligibility is reconciled and deterministic risk replay is required.", lineage_kind="REDESIGN_JOB2"),
    "P5.2": _contract("P5.2R_ACTUAL_EPS_MOMENTUM_BREADTH_V1", "NEG_0.60_TTM_EPS_YOY_POSITIVE_0.40_TTM_EPS_ACCEL_POSITIVE", "MOPS_XBRL", "https://mops.twse.com.tw/", "PIT XBRL EPS-momentum replacement panel remains pending.", replacement=True),
    "P5.3": _contract("P5.3", "NEG_SHARE_OPERATING_MARGIN_Q_OVER_Q_MINUS_1", "MOPS_XBRL", "https://mops.twse.com.tw/", "PIT XBRL margin-breadth panel remains pending."),
    "P5.4": _contract("P5.4R_PMI_ORDERS_OUTLOOK_V1", "0.70_RISK_PCT_PMI_NEW_ORDERS_0.30_RISK_PCT_MANUFACTURING_OUTLOOK", "NDC_PMI", "https://index.ndc.gov.tw/n/zh_tw", "Official NDC PMI replacement panel remains pending.", replacement=True),
    "P5.5": _contract("P5.5", "NEG_0.60_EXPORT_ORDERS_YOY_0.40_DELTA1M_YOY", "MOEA_EXPORT_ORDERS", "https://www.moea.gov.tw/", "Original export-orders attachment extraction remains pending."),
    "P5.6": _contract("P5.6R_ELECTRONIC_EXPORT_ORDER_STRENGTH_V1", "NEG_0.70_ELECTRONIC_YOY_0.30_ELECTRONIC_MINUS_TOTAL_YOY", "MOEA_EXPORT_ORDERS", "https://www.moea.gov.tw/", "Official electronic export-orders replacement panel remains pending.", replacement=True),
    "P5.7": _contract("P5.7R_CAPEX_OVERBUILD_INTENSITY_V1", "PIT_MCAP_WEIGHTED_MAX_0_TTM_CAPEX_GROWTH_MINUS_TTM_REVENUE_GROWTH", "MOPS_XBRL", "https://mops.twse.com.tw/", "PIT XBRL capex-overbuild replacement panel remains pending.", replacement=True),
    "P5.8": _contract("P5.8", "PIT_MCAP_WEIGHTED_CAPEX_GROWTH_MINUS_FCF_OR_OCF_GROWTH", "MOPS_XBRL", "https://mops.twse.com.tw/", "PIT XBRL FCF/capex panel remains pending."),
    "P5.9": _contract("P5.9R_RECEIVABLES_STRESS_V1", "PIT_MCAP_WEIGHTED_0.60_AR_MINUS_REVENUE_GROWTH_0.40_DSO_CHANGE", "MOPS_XBRL", "https://mops.twse.com.tw/", "PIT XBRL receivables-stress replacement panel remains pending.", replacement=True),
    "P6.1": _contract("P6.1", "NEG_0.60_IP_YOY_0.40_DELTA1M_IP_YOY", "MOEA_INDUSTRIAL_PRODUCTION", "https://www.moea.gov.tw/Mns/dos/content/SubMenu.aspx?menu_id=15702", "Original industrial-production attachment extraction remains pending."),
    "P6.2": _contract("P6.2", "NEG_0.60_EXPORT_YOY_0.40_DELTA1M_EXPORT_YOY", "MOF_EXPORTS", "https://www.mof.gov.tw/", "Cached MOF release pages require original-table attachment completion."),
    "P6.3": _contract("P6.3", "NEG_0.70_RETAIL_YOY_0.30_DELTA1M_RETAIL_YOY", "MOEA_RETAIL_SALES", "https://service.moea.gov.tw/EE521/common/Common.aspx?code=E&no=3", "Original retail-sales attachment extraction remains pending."),
    "P6.5": _contract("P6.5", "NEG_0.50_EMPLOYMENT_YOY_0.50_NOMINAL_REGULAR_WAGE_YOY_MINUS_CPI_YOY_ASOF", "DGBAS_EARNINGS_RELEASE", "https://www.dgbas.gov.tw/", "Acquired DGBAS earnings releases require PIT table parsing."),
    "P6.6": _contract("P6.6R_CARD_SPEND_NMI_OUTLOOK_V1", "0.60_RISK_PCT_NEG_CARD_YOY_0.40_RISK_PCT_NEG_NMI_OUTLOOK", "FSC_CREDIT_CARD_NDC_NMI", "https://survey.banking.gov.tw/statis/webMain.aspx?funid=i08&kind=21&sys=210&type=1", "Official card-spend/NMI replacement panel remains pending.", replacement=True),
    "P6.7": _contract("P6.7R_CREDIT_CARD_DELINQUENCY_V1", "0.60_DELTA12M_DELINQUENCY_0.40_DELTA3M_DELINQUENCY", "FSC_CREDIT_CARD", "https://survey.banking.gov.tw/statis/webMain.aspx?funid=i08&kind=21&sys=210&type=1", "Official credit-card delinquency replacement panel remains pending.", replacement=True),
    "P6.8": _contract("P6.8R_BOUNCED_CHECK_STRESS_V1", "0.70_BOUNCED_CHECK_AMOUNT_RATIO_0.30_COUNT_RATIO", "CBC_BOUNCED_CHECKS", "https://www.cbc.gov.tw/", "Official CBC bounced-check replacement panel remains pending.", replacement=True),
    "P7.1": _contract("P7.1", "0.60_PCT_MARKET_PE_0.40_PCT_MARKET_PB", "TWSE_BWIBBU_TPEX_PE_PB", "https://www.twse.com.tw/zh/trading/historical/bwibbu-day.html", "PIT market-cap weighted valuation panel remains pending."),
    "P7.2": _contract("P7.2", "PCT_NEG_MARKET_EARNINGS_YIELD_MINUS_TW10Y_GOV_YIELD", "CBC_10Y_GOV_YIELD", "https://www.cbc.gov.tw/", "PIT earnings-yield and CBC yield panel remains pending."),
    "P7.3": _contract("P7.3", "TOP10_PIT_MCAP_SHARE", "TWSE_MI_QFIIS_TPEX_MARKET_VALUE", "https://www.twse.com.tw/en/trading/foreign/mi-qfiis.html", "PIT market-cap concentration panel remains pending."),
    "P7.4": _contract("P7.4", "PIT_INDUSTRY_MCAP_HHI", "TWSE_MI_QFIIS_TPEX_MARKET_VALUE", "https://www.tpex.org.tw/en-us/mainboard/trading/historical/market-value.html", "PIT industry-chain concentration panel remains pending."),
    "P7.5": _contract("P7R.1_MARGIN_FINANCING_LEVEL", "EXPANDING_PIT_PERCENTILE_MARGIN_FINANCING_BALANCE_LEVEL", "TWSE_MI_MARGN_OFFICIAL", "DATA/derived/tw_g_job1/historical_daily_foundation_twg3_20260913/sensor_risk_observations.csv", "Job2-authorized P7 redesign; source eligibility is inherited from certified MI_MARGN and a distinct level replay is required.", lineage_kind="REDESIGN_JOB2"),
    "P7.6": _contract("P7.6", "0.60_PCT_TXO_VOLUME_OVER_TX_VOLUME_0.40_PCT_WARRANT_VALUE_OVER_STOCK_VALUE", "TAIFEX_TWSE_MI_INDEX", "https://www.taifex.com.tw/", "Frozen formula is retained with recorded TXO/TX hedge-demand contamination; PIT panel remains pending."),
    "P7.7": _contract("P7.7", "0.50_PCT_FIRST_LISTINGS_60D_0.50_PCT_MEDIAN_FIRST20D_TURNOVER", "TWSE_TPEX_LISTING_MARKET_VALUE", "https://www.twse.com.tw/", "PIT first-listing and turnover panel remains pending."),
    "P7.8": _contract("P7.8", "HOT_UNPROFITABLE_STOCK_PIT_MCAP_SHARE", "MOPS_XBRL_TWSE_PRICES", "https://mops.twse.com.tw/", "PIT XBRL unprofitable-mania panel remains pending."),
    "P7.9": _contract("P7.9", "PIT_MCAP_WEIGHTED_FOREIGN_HELD_OVER_ISSUED_SHARES", "TWSE_MI_QFIIS", "https://www.twse.com.tw/en/trading/foreign/mi-qfiis.html", "PIT TWSE foreign-crowding panel remains pending."),
    "P7.10": _contract("P7.10R_CORPORATE_LIQUIDITY_GAP_V1", "PIT_MCAP_WEIGHTED_0.60_BALANCE_GAP_0.40_FCF_GAP", "MOPS_XBRL", "https://mops.twse.com.tw/", "PIT XBRL corporate-liquidity replacement panel remains pending.", replacement=True),
}


def permanent_conceptual_blanks(matrix: pd.DataFrame) -> list[str]:
    terminal = {"TRUE_FINAL_NA_SOURCE_UNAVAILABLE_OR_NOT_PIT_SAFE", "ACQUISITION_BLOCKED", "SOURCE_READY_FORMULA_OR_DEPENDENCY_BLOCKED", "FINAL_NA_FORMULA_OR_DENOMINATOR_NOT_FROZEN"}
    return sorted(
        matrix.loc[
            matrix["actual_status"].isin(terminal)
            | matrix["lineage_kind"].isna()
            | matrix["lineage_id"].isna(),
            "sensor_id",
        ].astype(str)
    )


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_fred_sensor_risks(fred_l1: pd.DataFrame) -> pd.DataFrame:
    required = {
        "available_at",
        "observation_date",
        "pit_status",
        "quality_status",
        "sensor_id",
        "series_id",
        "source_id",
        "source_path_or_url",
        "value",
        "vintage",
    }
    missing = required - set(fred_l1.columns)
    if missing:
        raise ValueError(f"FRED L1 panel missing columns: {sorted(missing)}")
    reject_forbidden_input_columns(fred_l1.columns)
    accepted = fred_l1[
        fred_l1["sensor_id"].isin(SUPPORTED_FRED_FORMULAS)
        & fred_l1["pit_status"].eq("PIT_CERTIFIED")
        & fred_l1["quality_status"].eq("OK")
        & fred_l1["source_id"].eq("FRED_GRAPH_CSV_PUBLIC")
        & fred_l1.apply(lambda row: EXPECTED_FRED_SERIES.get(str(row["sensor_id"])) == str(row["series_id"]), axis=1)
        & fred_l1["available_at"].notna()
        & fred_l1["vintage"].notna()
        & fred_l1["source_path_or_url"].notna()
    ].copy()
    accepted["raw_value"] = pd.to_numeric(accepted["value"], errors="coerce")
    accepted["available_at"] = pd.to_datetime(accepted["available_at"], utc=True)
    accepted = accepted.dropna(subset=["raw_value", "available_at"])

    output: list[dict[str, object]] = []
    for sensor_id, rows in accepted.groupby("sensor_id", sort=True):
        rows = rows.sort_values(["available_at", "observation_date"], kind="mergesort").reset_index(drop=True)
        raw_values = rows["raw_value"].astype(float).tolist()
        direction_values = [-value for value in raw_values] if sensor_id == "P4.5" else raw_values
        delta5_values: list[float | None] = []
        delta20_values: list[float | None] = []
        for index, raw_value in enumerate(raw_values):
            delta5_values.append(raw_value - raw_values[index - 5] if index >= 5 else None)
            delta20_values.append(raw_value - raw_values[index - 20] if index >= 20 else None)
            level = rolling_pit_percentile(direction_values[: index + 1], "daily")
            delta5 = rolling_pit_percentile(delta5_values[: index + 1], "daily")
            delta20 = rolling_pit_percentile(delta20_values[: index + 1], "daily")
            formula = SUPPORTED_FRED_FORMULAS[sensor_id]
            if formula == "US2Y_LEVEL_V20_V5":
                risk = (
                    0.50 * float(level.percentile)
                    + 0.35 * float(delta20.percentile)
                    + 0.15 * float(delta5.percentile)
                    if level.percentile is not None and delta5.percentile is not None and delta20.percentile is not None
                    else None
                )
            else:
                risk = level.percentile
            velocity = (
                0.70 * float(delta5.percentile) + 0.30 * float(delta20.percentile)
                if delta5.percentile is not None and delta20.percentile is not None
                else None
            )
            source = rows.iloc[index]
            output.append(
                {
                    "sensor_id": sensor_id,
                    "available_at": source["available_at"].isoformat(),
                    "observation_date": source["observation_date"],
                    "series_id": source["series_id"],
                    "source_id": source["source_id"],
                    "source_path_or_url": source["source_path_or_url"],
                    "vintage": source["vintage"],
                    "raw_value": raw_value,
                    "value": risk,
                    "sensor_velocity_percentile": velocity,
                    "percentile_mode": level.mode,
                }
            )
    return pd.DataFrame(output)


def materialize_foundation(
    *,
    decision_dates: Sequence[str],
    fred_l1: pd.DataFrame,
    round2_observations: pd.DataFrame | None = None,
    additional_risks: pd.DataFrame | None = None,
    certification: pd.DataFrame,
    output_dir: Path,
    source_hashes: Mapping[str, str],
    source_evidence_verified: bool,
    pool_budgets: Mapping[str, float] | None = None,
    engine_controls: GEngineControls | None = None,
    write_artifacts: bool = True,
) -> dict[str, Path | pd.DataFrame]:
    reject_forbidden_input_columns(fred_l1.columns)
    if round2_observations is not None:
        reject_forbidden_input_columns(round2_observations.columns)
    if additional_risks is not None:
        reject_forbidden_input_columns(additional_risks.columns)
    output_dir.mkdir(parents=True, exist_ok=True)
    dates = sorted({pd.Timestamp(date).strftime("%Y-%m-%d") for date in decision_dates})
    risk_frames: list[pd.DataFrame] = []
    if source_evidence_verified and not fred_l1.empty:
        risk_frames.append(build_fred_sensor_risks(fred_l1))
    if source_evidence_verified and round2_observations is not None and not round2_observations.empty:
        risk_frames.append(build_round2_sensor_risks(round2_observations))
    if source_evidence_verified and additional_risks is not None and not additional_risks.empty:
        risk_frames.append(additional_risks)
    risk_observations = pd.concat(risk_frames, ignore_index=True) if risk_frames else pd.DataFrame()
    if dates and not risk_observations.empty:
        final_decision_at = pd.Timestamp(f"{dates[-1]}T09:00:00+08:00").tz_convert("UTC")
        available_at = pd.to_datetime(risk_observations["available_at"], utc=True)
        risk_observations = risk_observations[available_at <= final_decision_at].reset_index(drop=True)
    if not risk_observations.empty:
        risk_observations = risk_observations[
            ~risk_observations["sensor_id"].astype(str).isin(SEMANTIC_FAIL_CLOSED_SENSOR_IDS)
        ].reset_index(drop=True)
    if risk_observations.empty:
        decision_panel = pd.DataFrame(columns=["decision_date", "sensor_id", "value"])
    else:
        decision_panel = asof_decision_panel(risk_observations, dates)
        decision_panel["decision_date"] = pd.to_datetime(decision_panel["decision_date"]).dt.strftime("%Y-%m-%d")

    sensor_contracts = certification.copy()
    sensor_contracts["sensor_weight"] = pd.to_numeric(sensor_contracts["sensor_weight"], errors="coerce")
    sensor_contracts = sensor_contracts.dropna(subset=["pool", "sensor_id", "sensor_weight"])
    by_pool = {
        pool_id: rows.sort_values("sensor_id").to_dict("records")
        for pool_id, rows in sensor_contracts.groupby("pool", sort=True)
    }
    panel_by_date = {
        date: rows.set_index("sensor_id").to_dict("index")
        for date, rows in decision_panel.groupby("decision_date", sort=True)
    }

    active_pool_budgets = validate_pool_budgets(pool_budgets or POOL_BUDGETS)
    active_engine_controls = engine_controls or GEngineControls()
    engine = TWGStateEngine(pool_budgets=active_pool_budgets, controls=active_engine_controls)
    pool_risk_history: dict[str, list[float | None]] = {pool: [] for pool in active_pool_budgets}
    pool_delta5_history: dict[str, list[float | None]] = {pool: [] for pool in active_pool_budgets}
    pool_delta20_history: dict[str, list[float | None]] = {pool: [] for pool in active_pool_budgets}
    ledger_rows: list[dict[str, object]] = []
    pool_rows: list[dict[str, object]] = []
    last_sensor_available_at: dict[str, str] = {}

    for date in dates:
        date_sensor_rows = panel_by_date.get(date, {})
        pools = {}
        core_sensor_percentiles: dict[str, tuple[float, ...]] = {}
        effective_observation_pools: set[str] = set()
        for pool_id, budget in active_pool_budgets.items():
            sensors: list[SensorRisk] = []
            valid_sensor_risks: list[float] = []
            for contract in by_pool.get(pool_id, []):
                sensor_id = str(contract["sensor_id"])
                risk_row = date_sensor_rows.get(sensor_id, {})
                value = risk_row.get("value")
                risk = None if value is None or pd.isna(value) else float(value)
                sensors.append(SensorRisk(sensor_id, risk, float(contract["sensor_weight"])))
                if risk is not None:
                    valid_sensor_risks.append(risk)
                    available_at = str(risk_row.get("available_at", ""))
                    if available_at and last_sensor_available_at.get(sensor_id) != available_at:
                        effective_observation_pools.add(pool_id)
                    if available_at:
                        last_sensor_available_at[sensor_id] = available_at
            pools[pool_id] = pool_snapshot(sensors, budget)
            if pool_id in {"P1", "P2", "P3", "P4"}:
                core_sensor_percentiles[pool_id] = tuple(valid_sensor_risks)

        pool_velocities: dict[str, float | None] = {}
        pool_v5_percentiles: dict[str, float | None] = {}
        pool_accelerations: dict[str, bool] = {}
        for pool_id, current_pool in pools.items():
            history = pool_risk_history[pool_id]
            current_risk = current_pool.risk
            delta5 = current_risk - history[-5] if current_risk is not None and len(history) >= 5 and history[-5] is not None else None
            delta20 = current_risk - history[-20] if current_risk is not None and len(history) >= 20 and history[-20] is not None else None
            pool_delta5_history[pool_id].append(delta5)
            pool_delta20_history[pool_id].append(delta20)
            v5 = rolling_pit_percentile(pool_delta5_history[pool_id], "daily")
            v20 = rolling_pit_percentile(pool_delta20_history[pool_id], "daily")
            velocity = (
                0.70 * float(v5.percentile) + 0.30 * float(v20.percentile)
                if v5.percentile is not None and v20.percentile is not None
                else None
            )
            pool_velocities[pool_id] = velocity
            pool_v5_percentiles[pool_id] = v5.percentile
            prior_equivalent = None
            if len(history) >= 25 and history[-5] is not None and history[-25] is not None:
                prior_equivalent = (history[-5] - history[-25]) / 4.0
            pool_accelerations[pool_id] = bool(
                delta5 is not None
                and prior_equivalent is not None
                and pool_v5_percentiles[pool_id] is not None
                and p1_acceleration_on(
                    delta5,
                    prior_equivalent,
                    float(pool_v5_percentiles[pool_id]),
                    velocity_threshold=active_engine_controls.p1_acceleration_velocity,
                    deterioration_ratio=active_engine_controls.p1_acceleration_ratio,
                )
            )
            history.append(current_risk)

        globally_ready = any(pool.risk is not None and pool.coverage >= 0.40 for pool in pools.values())
        state = engine.step(
            DailyStateInput(
                date=date,
                pools=pools,
                pool_velocity_percentiles=pool_velocities,
                pool_acceleration_on=pool_accelerations,
                core_sensor_percentiles=core_sensor_percentiles,
                effective_observation_pools=effective_observation_pools,
                global_pit_source_ready=globally_ready,
            )
        )
        ledger = {
            "decision_date": date,
            "g_state": state.g_state,
            "current_cap": state.current_cap,
            "stress_breadth": state.stress_breadth,
            "pressure": state.pressure,
            "orange_route_a": state.orange_route_a,
            "orange_route_b": state.orange_route_b,
            "orange_route_c": state.orange_route_c,
            "pressure_red": state.pressure_red,
            "cross_pool_fast_red_a": state.cross_pool_fast_red_a,
            "cross_pool_fast_red_b": state.cross_pool_fast_red_b,
            "single_pool_collapse_red": state.single_pool_collapse_red,
            "catastrophic_red": state.catastrophic_red,
            "single_pool_persistence_pending": state.single_pool_persistence_pending,
            "p1_p3_coupling": state.p1_p3_coupling,
            "p1_p3_strong_coupling": state.p1_p3_strong_coupling,
            "recovery_wave_1": None if pools["P1"].coverage < 0.40 else state.recovery_wave_1,
            "recovery_wave_2": None if pools["P1"].coverage < 0.40 else state.recovery_wave_2,
            "global_pit_source_ready": state.global_pit_source_ready,
        }
        for pool_id, pool in pools.items():
            prefix = pool_id.lower()
            ledger.update(
                {
                    f"{prefix}_risk": pool.risk,
                    f"{prefix}_state": pool.state,
                    f"{prefix}_valid_weight_coverage": pool.coverage,
                    f"{prefix}_coverage_factor": pool.coverage_factor,
                    f"{prefix}_confidence": pool.confidence,
                    f"{prefix}_velocity_percentile": pool_velocities[pool_id],
                    f"{prefix}_acceleration_on": pool_accelerations[pool_id] if pool_velocities[pool_id] is not None else None,
                }
            )
            pool_rows.append(
                {
                    "decision_date": date,
                    "pool": pool_id,
                    "pool_risk": pool.risk,
                    "pool_state": pool.state,
                    "valid_weight_coverage": pool.coverage,
                    "coverage_factor": pool.coverage_factor,
                    "confidence": pool.confidence,
                    "velocity_percentile": pool_velocities[pool_id],
                    "acceleration_on": pool_accelerations[pool_id] if pool_velocities[pool_id] is not None else None,
                }
            )
        ledger_rows.append(ledger)

    ledger_frame = pd.DataFrame(ledger_rows)
    pool_frame = pd.DataFrame(pool_rows)
    coverage_frame = pool_frame[
        ["decision_date", "pool", "valid_weight_coverage", "coverage_factor", "confidence"]
    ].copy()
    if not write_artifacts:
        return {
            "daily_g_ledger_frame": ledger_frame,
            "pool_state_frame": pool_frame,
            "coverage_frame": coverage_frame,
        }
    source_matrix = _source_certification_matrix(sensor_contracts, risk_observations, source_hashes)
    conceptual_blanks = permanent_conceptual_blanks(source_matrix)
    if conceptual_blanks:
        raise ValueError(f"TW-G conceptual contract blanks: {conceptual_blanks}")
    failure_ledger = _failure_ledger(source_matrix)
    coverage_frame["year"] = coverage_frame["decision_date"].str[:4].astype(int)
    coverage_summary = (
        coverage_frame.groupby(["year", "pool"], sort=True)
        .agg(
            decision_dates=("decision_date", "count"),
            mean_valid_weight_coverage=("valid_weight_coverage", "mean"),
            min_valid_weight_coverage=("valid_weight_coverage", "min"),
            max_valid_weight_coverage=("valid_weight_coverage", "max"),
            operational_date_count=("coverage_factor", lambda values: int((values > 0).sum())),
        )
        .reset_index()
    )
    files = {
        "daily_g_ledger": output_dir / "daily_g_ledger_2017_2025.csv",
        "sensor_risk_observations": output_dir / "sensor_risk_observations.csv",
        "sensor_source_certification_matrix": output_dir / "sensor_source_certification_matrix.csv",
        "date_pool_coverage": output_dir / "date_pool_coverage.csv",
        "pool_state_intermediate": output_dir / "pool_state_intermediate.csv",
        "failure_na_ledger": output_dir / "failure_na_ledger.csv",
        "coverage_summary": output_dir / "coverage_summary_by_pool_year.csv",
        "source_manifest": output_dir / "source_manifest.json",
    }
    _write_csv(ledger_frame, files["daily_g_ledger"])
    _write_csv(risk_observations, files["sensor_risk_observations"])
    _write_csv(source_matrix, files["sensor_source_certification_matrix"])
    _write_csv(coverage_frame, files["date_pool_coverage"])
    _write_csv(pool_frame, files["pool_state_intermediate"])
    _write_csv(failure_ledger, files["failure_na_ledger"])
    _write_csv(coverage_summary, files["coverage_summary"])
    manifest = {
        "contract": "MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md",
        "period": {"start": dates[0] if dates else None, "end": dates[-1] if dates else None},
        "decision_rows": len(ledger_frame),
        "source_hashes": dict(sorted(source_hashes.items())),
        "output_frame_sha256": {
            "daily_g_ledger_2017_2025.csv": canonical_frame_sha256(ledger_frame),
            "sensor_risk_observations.csv": canonical_frame_sha256(risk_observations),
            "sensor_source_certification_matrix.csv": canonical_frame_sha256(source_matrix),
            "date_pool_coverage.csv": canonical_frame_sha256(coverage_frame),
            "pool_state_intermediate.csv": canonical_frame_sha256(pool_frame),
            "failure_na_ledger.csv": canonical_frame_sha256(failure_ledger),
            "coverage_summary_by_pool_year.csv": canonical_frame_sha256(coverage_summary),
        },
        "alpha_or_future_inputs": [],
        "uses_2026_outcomes": False,
        "source_evidence_verified": source_evidence_verified,
        "conceptual_sensor_count": int(len(source_matrix)),
        "permanent_conceptual_blank_sensor_ids": conceptual_blanks,
        "contract_handoff": FINAL_G_CONTRACT_HANDOFF,
        "materialized_sensor_lineage": _materialized_sensor_lineage(source_matrix, risk_observations),
    }
    files["source_manifest"].write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return files


def _materialized_sensor_lineage(source_matrix: pd.DataFrame, risks: pd.DataFrame) -> list[dict[str, object]]:
    lineage: list[dict[str, object]] = []
    materialized = source_matrix[source_matrix["actual_status"].eq("PIT_CERTIFIED_MATERIALIZED")]
    for _, row in materialized.sort_values("sensor_id", kind="mergesort").iterrows():
        sensor_id = str(row["sensor_id"])
        sensor_rows = risks[risks["sensor_id"].astype(str).eq(sensor_id)].copy()
        lineage.append(
            {
                "sensor_id": sensor_id,
                "provider_source_id": row["actual_source_id"],
                "series_id": row["actual_series_id"],
                "source_path_or_url": row["actual_source_path_or_url"],
                "raw_artifact_sha256": row["input_artifact_sha256"],
                "extract_sha256": canonical_frame_sha256(sensor_rows),
                "schema": row["schema_contract"],
                "units": row["units"],
                "valid_from_available_at": row["valid_from_available_at"],
                "valid_to_available_at": row["valid_to_available_at"],
                "available_at_rule": "next Taiwan tradable open after observation",
                "revision_vintage_notes": (
                    "Public final current-history DEXJPUS extract; not a preserved decision-time vintage. "
                    "Next-session timing is enforced and missing dates are not backfilled."
                    if sensor_id == "P3.7"
                    else (
                        "Decision-time certified preserved panel."
                        if str(row["actual_source_id"]) == "FRED_GRAPH_CSV_PUBLIC"
                        else "Official/public final daily history; no current-value backfill across missing dates."
                    )
                ),
                "formula_id": row["formula_id"],
            }
        )
    return lineage


def _source_certification_matrix(
    certification: pd.DataFrame,
    risks: pd.DataFrame,
    source_hashes: Mapping[str, str],
) -> pd.DataFrame:
    matrix = certification.copy()
    valid = risks.dropna(subset=["value"]) if not risks.empty else risks
    valid_intervals = {}
    metadata = {}
    if not valid.empty:
        valid_intervals = {
            sensor_id: (
                rows["available_at"].min(),
                rows["available_at"].max(),
            )
            for sensor_id, rows in valid.groupby("sensor_id", sort=True)
        }
        metadata = {
            sensor_id: rows.sort_values("available_at", kind="mergesort").iloc[-1]
            for sensor_id, rows in valid.groupby("sensor_id", sort=True)
        }
    statuses = []
    starts = []
    ends = []
    reasons = []
    actual_series_ids = []
    actual_source_ids = []
    actual_source_paths = []
    artifact_hashes = []
    units = []
    formula_ids = []
    schema_contracts = []
    lineage_kinds = []
    lineage_ids = []
    contract_evidence_hashes = []
    gap_classifications = []
    for sensor_id in matrix["sensor_id"].astype(str):
        contract = FINAL_G_SENSOR_CONTRACTS.get(sensor_id)
        if sensor_id in SEMANTIC_FAIL_CLOSED_SENSOR_IDS:
            contract = contract or _contract(
                sensor_id,
                "PRESERVED_ORIGINAL_CONTRACT",
                "PRESERVED_SOURCE_PATH",
                FINAL_G_CONTRACT_HANDOFF,
                "Preserved original contract awaits its exact PIT panel; no value is inferred.",
            )
            statuses.append("SEMANTIC_FAIL_CLOSED_NA")
            starts.append(None)
            ends.append(None)
            reasons.append(
                "Current series is retained only as sidecar evidence; the original tuned slot is fail-closed pending reproducible original semantics."
            )
            actual_series_ids.append(contract["lineage_id"])
            actual_source_ids.append(contract["source_id"])
            actual_source_paths.append(contract["source_path_or_url"])
            artifact_hashes.append(None)
            units.append(None)
            formula_ids.append(contract["formula_id"])
            schema_contracts.append("SEMANTIC_FAIL_CLOSED_NO_DATE_LEVEL_VALUES")
            lineage_kinds.append("ORIGINAL" if sensor_id == "P1.6" else "SIDECAR_ONLY")
            lineage_ids.append(sensor_id)
            contract_evidence_hashes.append(source_hashes.get("final_g_contract_handoff"))
            gap_classifications.append("ACQUISITION_OR_MATERIALIZATION_GAP")
        elif sensor_id in valid_intervals:
            start, end = valid_intervals[sensor_id]
            sensor_metadata = metadata[sensor_id]
            statuses.append("PIT_CERTIFIED_MATERIALIZED")
            starts.append(pd.Timestamp(start).isoformat())
            ends.append(pd.Timestamp(end).isoformat())
            reasons.append("Accepted exact-source panel plus frozen deterministic transform.")
            actual_series_ids.append(sensor_metadata["series_id"])
            actual_source_ids.append(sensor_metadata["source_id"])
            actual_source_paths.append(sensor_metadata["source_path_or_url"])
            artifact_hashes.append(
                source_hashes.get(f"sensor:{sensor_id}", source_hashes.get("fred_daily_l1_panel.csv"))
            )
            units.append(SOURCE_UNITS.get(sensor_id, "Percent"))
            formula_ids.append(
                sensor_metadata.get("formula_id") or SUPPORTED_FRED_FORMULAS.get(sensor_id)
            )
            schema_contracts.append(
                "available_at,observation_date,sensor_id,series_id,raw_value,value,source_id,source_path_or_url,vintage"
            )
            lineage_kinds.append(
                "PROXY_ALLOWED"
                if sensor_id in PROXY_ALLOWED_SENSOR_IDS
                else (contract["lineage_kind"] if contract else "ORIGINAL")
            )
            lineage_ids.append(contract["lineage_id"] if contract else sensor_id)
            contract_evidence_hashes.append(
                source_hashes.get("final_g_contract_handoff") if contract else None
            )
            gap_classifications.append("NONE")
        else:
            contract = contract or _contract(
                sensor_id,
                "PRESERVED_ORIGINAL_CONTRACT",
                "PRESERVED_SOURCE_PATH",
                FINAL_G_CONTRACT_HANDOFF,
                "Preserved original contract awaits its exact PIT panel; no value is inferred.",
            )
            status = (
                "REPLACEMENT_V1_CONTRACT_PENDING_ACQUISITION"
                if contract["lineage_kind"] == "REPLACEMENT_V1"
                else "EXECUTABLE_ORIGINAL_CONTRACT_PENDING_ACQUISITION"
            )
            statuses.append(status)
            starts.append(None)
            ends.append(None)
            reasons.append(contract["reason"])
            actual_series_ids.append(contract["lineage_id"])
            actual_source_ids.append(contract["source_id"])
            actual_source_paths.append(contract["source_path_or_url"])
            artifact_hashes.append(None)
            units.append(None)
            formula_ids.append(contract["formula_id"])
            schema_contracts.append("CONTRACT_ONLY_NO_DATE_LEVEL_VALUES")
            lineage_kinds.append(
                "PROXY_ALLOWED"
                if sensor_id in PROXY_ALLOWED_SENSOR_IDS
                else contract["lineage_kind"]
            )
            lineage_ids.append(contract["lineage_id"])
            contract_evidence_hashes.append(source_hashes.get("final_g_contract_handoff"))
            gap_classifications.append("ACQUISITION_OR_MATERIALIZATION_GAP")
    matrix["actual_status"] = statuses
    matrix["valid_from_available_at"] = starts
    matrix["valid_to_available_at"] = ends
    matrix["actual_reason"] = reasons
    matrix["actual_series_id"] = actual_series_ids
    matrix["actual_source_id"] = actual_source_ids
    matrix["actual_source_path_or_url"] = actual_source_paths
    matrix["input_artifact_sha256"] = artifact_hashes
    matrix["units"] = units
    matrix["formula_id"] = formula_ids
    matrix["schema_contract"] = schema_contracts
    matrix["lineage_kind"] = lineage_kinds
    matrix["lineage_id"] = lineage_ids
    matrix["contract_evidence_sha256"] = contract_evidence_hashes
    matrix["gap_classification"] = gap_classifications
    return matrix.sort_values(["pool", "sensor_id"], kind="mergesort").reset_index(drop=True)


def _failure_ledger(source_matrix: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for record in source_matrix.to_dict("records"):
        status = record["actual_status"]
        if status == "PIT_CERTIFIED_MATERIALIZED":
            rows.append(
                {
                    "pool": record["pool"],
                    "sensor_id": record["sensor_id"],
                    "status": "NA_OUTSIDE_VALID_INTERVAL_OR_WARMUP",
                    "interval": f"before {record['valid_from_available_at']}",
                    "reason": "Frozen percentile minimum history and source valid interval are enforced.",
                }
            )
        else:
            rows.append(
                {
                    "pool": record["pool"],
                    "sensor_id": record["sensor_id"],
                    "status": status,
                    "interval": "date-level NA until exact PIT panel is materialized",
                    "reason": record["actual_reason"],
                }
            )
    return pd.DataFrame(rows).sort_values(["pool", "sensor_id"], kind="mergesort").reset_index(drop=True)


def _write_csv(frame: pd.DataFrame, path: Path) -> None:
    frame.to_csv(path, index=False, lineterminator="\n", na_rep="", float_format="%.12g")
