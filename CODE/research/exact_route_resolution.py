"""Materialize JOB70R's exact-free-route or precise-blocker matrix."""
from __future__ import annotations
import csv
from pathlib import Path

EXACT = {
"SRC_TWG_VIX": ("Cboe", "Cboe VIX historical CSV", "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv", "DATE,OPEN,HIGH,LOW,CLOSE; index points", "DAILY"),
"SRC_TWG_VIX_OVER_VIX3M": ("Cboe", "Cboe VIX3M historical CSV; composite formula contract still required", "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/VIX3M_History.csv", "DATE,OPEN,HIGH,LOW,CLOSE; index points", "DAILY"),
"SRC_TWG_SOX": ("FRED / Nasdaq Daily Index Data", "FRED NASDAQSOX public graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQSOX", "DATE,NASDAQSOX; index", "DAILY"),
"SRC_TWG_COMP": ("FRED / Nasdaq Daily Index Data", "FRED NASDAQCOM public graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQCOM", "DATE,NASDAQCOM; index", "DAILY"),
"SRC_TWG_BAMLH0A0HYM2": ("FRED / ICE BofA", "FRED BAMLH0A0HYM2 graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAMLH0A0HYM2", "DATE,BAMLH0A0HYM2; percent", "DAILY"),
"SRC_TWG_BAA10Y": ("FRED / Moody's", "FRED BAA10Y graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=BAA10Y", "DATE,BAA10Y; percent", "DAILY"),
"SRC_TWG_OFR_FSI_FUNDING": ("US OFR", "OFR Financial Stress Index Funding component CSV", "https://www.financialresearch.gov/financial-stress-index/data/fsi.csv", "Date,Funding; index", "DAILY"),
"SRC_TWG_MEAN_DRTSCILM_DRTSCIS": ("FRED / Federal Reserve", "FRED SLOOS DRTSCILM and DRTSCIS pair; mean formula", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DRTSCILM,DRTSCIS", "DATE,DRTSCILM,DRTSCIS; percent", "QUARTERLY"),
"SRC_TWG_DEXJPUS": ("FRED / Federal Reserve H.10", "FRED DEXJPUS graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DEXJPUS", "DATE,DEXJPUS; JPY per USD", "DAILY"),
"SRC_TWG_DGS2": ("FRED / Federal Reserve H.15", "FRED DGS2 graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS2", "DATE,DGS2; percent", "DAILY"),
"SRC_TWG_DFII10": ("FRED / Federal Reserve H.15", "FRED DFII10 graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFII10", "DATE,DFII10; percent", "DAILY"),
"SRC_TWG_DFEDTARU": ("FRED / Federal Reserve", "FRED DFEDTARU graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DFEDTARU", "DATE,DFEDTARU; percent", "DAILY"),
"SRC_TWG_T10Y2Y": ("FRED / Federal Reserve", "FRED T10Y2Y graph CSV", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=T10Y2Y", "DATE,T10Y2Y; percent", "DAILY"),
"SRC_TWG_NFCI": ("Chicago Fed", "Chicago Fed NFCI CSV", "https://api.data.chicagofed.org/NFCI/nfci-data-series-csv.csv", "Friday_of_Week,NFCI; index", "WEEKLY"),
"SRC_TWSE_DATED_UNIVERSE": ("TWSE", "TWSE OpenAPI listed-company data; TPEx lifecycle still needed", "https://openapi.twse.com.tw/v1/opendata/t187ap03_L", "company code,industry,listing date,issued shares", "DAILY"),
"SRC_TWSE_MONTHLY_REVENUE": ("TWSE / TPEx", "TWSE monthly revenue API plus TPEx counterpart", "https://openapi.twse.com.tw/v1/opendata/t187ap05_L", "company,month,revenue NTD,YoY", "MONTHLY"),
"SRC_TWG_TAIEX_OHLC": ("TWSE", "TWSE MI_5MINS_HIST OpenAPI", "https://openapi.twse.com.tw/v1/indicesReport/MI_5MINS_HIST", "Date,OpeningIndex,HighestIndex,LowestIndex,ClosingIndex; points", "DAILY"),
"SRC_TWG_TAIEX": ("TWSE", "TWSE MI_INDEX OpenAPI", "https://openapi.twse.com.tw/v1/exchangeReport/MI_INDEX", "date,index close/change; points", "DAILY"),
"SRC_TWG_TWSE_MARGIN_FINANCING_AMOUNT_KTWD": ("TWSE", "TWSE MI_MARGN OpenAPI", "https://openapi.twse.com.tw/v1/exchangeReport/MI_MARGN", "financing balances; thousand NTD", "DAILY"),
"SRC_TWG_TXO_PUT_CALL_OPEN_INTEREST_RATIO": ("TAIFEX", "TAIFEX put/call ratio table", "https://www.taifex.com.tw/cht/3/pcRatio", "TXO put/call OI ratio; percent", "DAILY"),
"SRC_TWG_CBC_DISCOUNT_RATE": ("Central Bank of Taiwan", "CBC discount-rate table", "https://www.cbc.gov.tw/en/lp-695-2.html", "effective date and policy rates; percent", "EVENT"),
"SRC_TWG_CBC_BOUNCED_CHECK_STRESS": ("Central Bank of Taiwan", "CBC dishonored-check release", "https://www.cbc.gov.tw/en/cp-448-191184-64706-2.html", "dishonored check count/value/ratio", "MONTHLY"),
"SRC_TWG_PMI_ORDERS_OUTLOOK_STRESS": ("NDC / CIER", "Taiwan PMI release archive", "https://www.ndc.gov.tw/news.aspx?n=831db5067d671449&sms=0a35f578d2bcf855", "new orders and future-six-month outlook diffusion indices; percent", "MONTHLY"),
}

def blocker(source_id: str) -> str:
    if source_id in {"SRC_TWG_GLOBAL_MACRO", "SRC_TWG_SOX_COMP_USDTWD_USDJPY_US2Y", "SRC_TWG_CORE_PCE_CORE_CPI_ACCELERATION", "SRC_TWG_P4_4bR_US2Y_MINUS_FED_TARGET_V1", "SRC_TWG_CARD_SPEND_NMI_OUTLOOK_STRESS"}: return "BLOCK_COMPOSITE_SEMANTICS: source-specific formula, alignment, missing-data and available-at contract is not frozen."
    if source_id.startswith(("SRC_TWG_P5_", "SRC_TWG_P6_", "SRC_TWG_P7_")): return "BLOCK_DERIVED_SEMANTICS: exact issuer universe, transformation, release-vintage and timing contract is not frozen."
    if source_id.startswith("SRC_TWG_DGBAS_"): return "BLOCK_EXACT_SERIES_DOWNLOAD_UNVERIFIED: official publisher is known but an exact stable table/release/vintage route is not established."
    return "BLOCK_EXACT_ROUTE_OR_SEMANTICS_UNVERIFIED: no source-specific public route meeting the current semantic/timing contract is established."

def main() -> None:
    root=Path(__file__).resolve().parents[2]; reg=root/'DATA/PROJECT_FORWARD_SOURCE_REGISTRY.csv'; dep=root/'DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv'; out=root/'DATA/derived/project_data_audit/exact_route_resolution_20260914.csv'
    with reg.open(encoding='utf-8',newline='') as f: rr=csv.DictReader(f); fields=rr.fieldnames; rows=list(rr)
    with dep.open(encoding='utf-8',newline='') as f: deps=list(csv.DictReader(f))
    matrix=[]
    for r in rows:
        if r['source_id'] in {'SRC_TWSE_LIVE_MARKET', 'SRC_TWSE_CA_TERMS'}: continue
        linked=[d for d in deps if r['source_id'] in d['forward_source_ids'].split(';')]
        if r['source_id'] in EXACT:
            p,n,u,req,freq=EXACT[r['source_id']]; r.update(provider=p,product_or_endpoint=f'{n} | {u}',required_fields=req,frequency=freq,publication_semantics='Provider feed has no per-observation availability proof; retain first-seen UTC and source headers.',revision_risk='Mutable current feed; compare retained snapshots for revisions.',raw_snapshot_capable='YES',acquisition_timestamp_capable='YES',published_timestamp_capable='PENDING_EVIDENCE',available_at_rule='Conservative next Taiwan tradable session after prospective first-seen capture; source release time must be evidenced.',schema_version_evidence='Documented endpoint/schema; validate retained header each capture.',missing_outage_rule='FAIL_CLOSED',automation_feasibility='ROUTE_RESOLVED_CAPTURE_PENDING',exact_blocker='Exact free route resolved; first live capture remains required and cannot certify on one observation.')
            status='EXACT_FREE_ROUTE_RESOLVED_CAPTURE_PENDING'; route=u
        else:
            b=blocker(r['source_id']); r.update(automation_feasibility='BLOCKED_PRECISE_ROUTE_OR_SEMANTICS',exact_blocker=b); status=b.split(':')[0]; route=''
        matrix.append({'source_id':r['source_id'],'resolution_status':status,'capture_result':'NOT_ATTEMPTED_PER_SOURCE_AFTER_BATCH_NETWORK_INTERRUPTION' if route else 'NOT_APPLICABLE_PRECISE_BLOCKER','provider':r['provider'],'exact_route_or_blocker':route or r['exact_blocker'],'required_fields_units':r['required_fields'],'cadence':r['frequency'],'publication_available_at':r['publication_semantics']+' '+r['available_at_rule'],'revision_schema_automation':r['revision_risk']+' '+r['schema_version_evidence']+' '+r['automation_feasibility'],'dependent_ids':';'.join(d['dependency_id'] for d in linked),'dependent_modules':';'.join(sorted({d['module'] for d in linked}))})
    with reg.open('w',encoding='utf-8',newline='') as f: w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
    with out.open('w',encoding='utf-8',newline='') as f: w=csv.DictWriter(f,fieldnames=list(matrix[0]));w.writeheader();w.writerows(matrix)
if __name__=='__main__': main()
