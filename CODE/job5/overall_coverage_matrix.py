"""Package annual market, event, execution and control lineage without copying ledgers."""

import argparse
from pathlib import Path

from CODE.job5.audit_trading_resumption import read
from CODE.job5.overall_baseline import FIRST, PREFIX, ROOT, roc
from CODE.job5.overall_market_sources import jobs
from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import calendars, write


def build(args):
    repo=Path.cwd()
    dates,_=calendars(repo)
    summary=read(args.ledger/"overall-summary.json")
    market=read(args.market)
    terms=read(args.terms)
    audit=read(args.audit)
    altered=read(args.altered)
    assert digest(args.altered)==summary["altered_manifest_sha256"]
    formal=read(ROOT/"formal-control-coverage.json")
    market_receipts=market["reports"]
    annual={}
    assert len(summary["paths"])==4 and summary["preserved"]==1143
    for y in range(2017,2026):
        year=str(y)
        clock=[d for d in dates if d[:4]==year]
        required=[d for d in clock if d>=FIRST]
        listed=market["listed_archive"]["sha256_by_day"]
        daily={d:[listed.get(d),market_receipts.get("otc-daily-"+d,{}).get("sha256")] for d in required}
        batch={k:market_receipts[k] for k,_ in jobs(dates,full_tape=False) if year in k and k in market_receipts}
        missing=[d for d,shas in daily.items() if None in shas]
        statuses={d:[altered.get("twse-altered-"+d,{}).get("sha256"),
                     altered.get("otc-altered-"+d,{}).get("sha256")] for d in required}
        missing_status=[d for d,shas in statuses.items() if None in shas]
        annual[year]={
          "expected_session_count":len(clock),"first":clock[0],"last":clock[-1],
          "decision_retained_carrier":formal["annual"][year],
          "original_PIT_and_order_input":"UNKNOWN_NO_COMPLETE_ORIGINAL_AS_OF_DECISION_AND_FUNDED_TICKET_CHAIN",
          "ohlcv_incidence_and_special_routes":{"supplement_expected_sessions":len(required),
             "both_tape_admitted":len(required)-len(missing),"missing_sessions":missing,
             "tape_hashes_by_day":daily,"reports":batch,
             "altered_route_days":len(required)-len(missing_status),"altered_route_missing":missing_status,
             "altered_route_hashes_by_day":statuses},
          "corporate_action_terms":{"mops":{k:r for k,r in terms["filings"].items() if k.endswith(year)},
             "cash_prevalidated":sum(r["ex_date"].startswith(year) for r in terms["cash"]),
             "joint_terms_prevalidated":sum(r["ex"].startswith(year) for r in terms["joint"]),
             "admission":"Exchange incidence and ex rates with issuer filings; free stock requires TDCC; cash settlement timing modeled from public payment dates. Nonstandard events and broker routes independently bounded."},
          "gross_0050_index":{"sessions_including_evidenced_halt_carry":len(clock),
             "grade":"reproduced official-close and public ex-date gross return; non-executable"},
          "original_V5_held250_0050_dynamic_same_policy":"UNKNOWN",
          "V5_derived_35bps":{}}
        for name,ref in summary["paths"].items():
            last=ref["last"]["date"]
            annual[year]["V5_derived_35bps"][name]={
                "audited_prefix_sessions":sum(d< FIRST for d in clock),
                "audited_extension_sessions":sum(FIRST<=d<=last for d in clock),
                "uncovered_sessions":sum(d>last for d in clock),
                "grade":"retained-input executable assumptions, fixed model and published daily tape; no broker/actual queue claim"}
    joint=[]
    for row in terms["joint"]:
        x=row.copy()
        if "tdcc" in x:
            proof=x["tdcc"]
            x["tdcc"]=proof | {"rows":[r for r in proof["rows"] if roc(r[2]) in {x["free_credit"],x["paid_credit"]} or
                                      (x.get("certificate_listing") and roc(r[2])==x["certificate_listing"])]}
        joint.append(x)
    corp={"market_manifest_sha256":digest(args.market),"terms_sha256":digest(args.terms),
          "source_urls_and_hashes":terms["filings"],"unadmitted_filing_records":terms["rejected"],
          "sample_manual_entitlements":joint,"capital_reductions":terms["reductions"],
          "verified_cash_count":len(terms["cash"]),"verified_joint_count":len(terms["joint"])}
    for name in summary["paths"]:
        rows=read(args.ledger/(name+".json"))
        used={(r["date"],r["symbol"]) for r in rows["cash_rights"] if r["kind"]=="EX_DATE_RECEIVABLE"}
        corp.setdefault("used_cash_terms",{})[name]=[r for r in terms["cash"] if (r["ex_date"],r["symbol"]) in used]
    windows={
      "SPEC":dict(first="2017-01-03",last="2025-12-31",capital=1000000,clock="continuous 2194 sessions",friction_bps_per_side=35),
      "fresh_2018":dict(warmup="2017",first="2018-01-02",last="2025-12-31",capital=1000000,clock="empty restart; excludes 2017 carried lots/cash"),
      "old_historical":dict(first="2017-01-03",last="2025-12-31",capital=1000000,clock="saved continuous",friction_bps_per_side=10,grade="historical research")
    }
    decision=[
        {"priority":1,"dimension":"original inputs and funding","class":"HARD_SOURCE_AND_METHOD",
         "scope":"original V5 and held250; both time windows","evidence":"2017-12-29 original issued, suppressed or explicit-zero signal not retained. 2018 carried old lots and 2023/2025 missing membership cannot recreate contemporaneous decisions. Original held250 dynamic same-policy 35 bps not located.",
         "impact":"Funding, compounding, drawdown, annual wins and ranking UNKNOWN; can change decision."},
        {"priority":2,"dimension":"official tape versus retained carrier","class":"EVIDENCE_RECOVERED_NOT_AN_ORIGINAL_FEATURE_REPAIR",
         "scope":"2023-05-25/26 and 2025-02-06 and subsequent decisions","evidence":"Official prices reconcile isolated stale marks. Native ranks and historical repaired ranks remain different evidence grades.",
         "impact":"NAV mark deltas supported; exact omitted orders, performance and annual ranking UNKNOWN."},
        {"priority":3,"dimension":"actual execution and bank","class":"ROUTE_EVIDENCE_OR_METHOD",
         "scope":"all paths and controls","evidence":"Daily tape and public restrictions support a chronological scenario, not matching-engine queue, exact broker precollection, or individual credit clock.",
         "impact":"Turnover, funded entries and NAV path can change; no decision based on formal win."},
        {"priority":4,"dimension":"company actions","class":"BATCH_RECOVERED_WITH_BOUNDED_RESIDUALS",
         "scope":"2021-09-06 through 2025","evidence":"Market-wide incidence, issuer filing archive and dated actual-held TDCC delivery; unknown fraction cash has no buying power.",
         "impact":"See path-specific stop or uncertainty. Available account ledger and residual risk kept separate."},
        {"priority":5,"dimension":"0050 executable comparator","class":"NEW_ROUTE_EVIDENCE",
         "scope":"2017 SPEC opening; 2018 separate empty account","evidence":"2017 first-session odd-lot price and quantity independently captured; public ETF distribution and split calendar.",
         "impact":"Benchmark cash/NAV under stated assumptions is computable. Queue and original cross-strategy pairing remain unknown."},
    ]
    write(ROOT/"corporate-source-manifest.json",corp)
    print(write(ROOT/"coverage-matrix.json",{"evaluation_windows":windows,"annual":annual,
                "decision_impact":decision,"paths":summary["paths"],"audits":audit["paths"],
                "summary_sha256":digest(args.ledger/"overall-summary.json"),
                "prefix_summary_sha256":digest(PREFIX/"entitlement-summary.json",normalize=True),
                "independent_audit_sha256":digest(args.audit)}))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("ledger","market","altered","terms","audit"):
        p.add_argument("--"+name,type=Path,required=True)
    build(p.parse_args())
