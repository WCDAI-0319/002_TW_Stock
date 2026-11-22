"""Publish the admitted event subset, invariant G bounds, and observable open marks."""
from datetime import date
import json

import pandas as pd

from materialize_subset import (
    CUT, EVIDENCE, LOCAL, RAW, START, load_fixed, monthly, save_json, sha,
)
from capture_public import iso_date
from CODE.tw_g.materialize import SEMANTIC_FAIL_CLOSED_SENSOR_IDS

SLOTS_CLOCK = ["sensor_id","observation_date","released_at","available_at","valid_to",
               "value","lineage_kind","clock_evidence","clock_input_file","raw_artifact_sha256"]


def etf_month(month):
    path=RAW / f"0050-{month}.json"
    obj=json.loads(path.read_bytes())
    assert obj["stat"]=="OK" and "0050" in obj["title"]
    return {iso_date(row[0]):row for row in obj["data"] if iso_date(row[0])<=CUT}


def prices(dates):
    stock={**etf_month("202610"),**etf_month("202611")}
    idx,volume=monthly("ohlc"),monthly("volume")
    sequence=["2026-10-30",*dates]
    rows=[]
    prior=None
    for day in sequence:
        bar=idx[day][0]
        vol=volume[day][0]
        etf=stock[day]
        o,h,l,c=(float(x.replace(",","")) for x in bar[1:5])
        eopen,eh,el,ec=(float(x.replace(",","")) for x in etf[3:7])
        nstock=int(etf[1].replace(",",""))
        nindex=int(vol[1].replace(",",""))
        assert 0<min(o,h,l,c,eopen,eh,el,ec,nstock,nindex)
        assert l<=min(o,c)<=max(o,c)<=h and el<=min(eopen,ec)<=max(eopen,ec)<=eh
        assert c==float(vol[4].replace(",",""))
        if prior:
            rows.append(dict(date=day,taiex_open=o,taiex_high=h,taiex_low=l,taiex_close=c,
                  twse_shares=nindex,taiex_close_return=c/prior[0]-1,taiex_open_gap=o/prior[0]-1,
                  etf_0050_open=eopen,etf_0050_high=eh,etf_0050_low=el,etf_0050_close=ec,
                  etf_0050_volume=nstock,etf_0050_open_gap=eopen/prior[1]-1,
                  etf_0050_close_return=ec/prior[1]-1,
                  trade_ledger="PRICE_OBSERVATION_ONLY"))
        prior=(c,ec)
    return pd.DataFrame(rows)


def clock_panel(availability, dates, coverage, cert):
    admitted=availability.loc[availability["admitted"]].copy()
    observed=[]
    for day in dates:
        cutoff=pd.Timestamp(f"{day}T09:00:00+08:00")
        possible=admitted.loc[pd.to_datetime(admitted.available_at,utc=True).le(cutoff)
                            &pd.to_datetime(admitted.valid_to,utc=True).ge(cutoff)]
        visible=possible.sort_values(["available_at","observation_date"]).drop_duplicates("sensor_id",keep="last")
        assert not visible.sensor_id.isin(SEMANTIC_FAIL_CLOSED_SENSOR_IDS).any()
        for row in visible[SLOTS_CLOCK].to_dict("records"):
            observed.append(dict(decision=day,pool=row["sensor_id"].split(".")[0],**row))
    panel=pd.DataFrame(observed)
    by_slot=cert.set_index("sensor_id")["sensor_weight"]
    for day, group in panel.groupby("decision"):
        for pool, part in group.groupby("pool"):
            row=coverage.loc[coverage.decision.eq(day)].iloc[0]
            intended=coverage.attrs["budgets"][pool]
            assert abs(by_slot.loc[part.sensor_id].sum()/intended-
                       row[f"{pool.lower()}_valid_weight_coverage"]) < 1e-10
    return panel


def proof(row, seen, threshold, secondary, count):
    rows=[]
    for pool, group in seen.loc[seen.pool.isin(("P1","P2","P3"))].groupby("pool"):
        rank=group.sort_values(["value","sensor_id"],ascending=[False,True])
        extreme=rank.loc[rank.value.ge(threshold)]
        tail=rank.loc[rank.value.ge(secondary)]
        if len(extreme):
            rows.append((pool,"one_extreme",extreme.head(1)))
        elif len(tail)>=count:
            rows.append((pool,"tail_count",tail.head(count)))
    assert bool(rows)==bool(row["orange_route_c"])
    return [dict(pool=pool,trigger=case,observations=values[SLOTS_CLOCK].to_dict("records"))
            for pool, case, values in rows]


def gaps(cert,panel,dates):
    rows=[]
    for r in cert.itertuples(index=False):
        found=panel.loc[panel.sensor_id.eq(r.sensor_id)]
        seen=set(found["decision"])
        scope="original"
        if r.lineage_kind=="SIDECAR_ONLY":
            scope="sidecar_excluded"
        elif r.lineage_kind=="PROXY_ALLOWED":
            scope="proxy_excluded"
        elif r.lineage_kind=="REDESIGN_JOB2":
            scope="frozen_replacement"
        reasons={
            "P2.1":"FRED BAMLH0A0HYM2 timed out; missing original daily releases and vintage",
            "P2.2":"FRED BAA10Y timed out; missing original daily releases and vintage",
            "P2.4":"Fed October release confirmed; ALFRED first-release quarterly warmup missing",
            "P2.5":"All 213 2026 raw balances verified; 256 historical warmup dates unavailable",
            "P2.6":"CBC raw dates verified; daily first-publication bounds unsupported",
            "P2.7":"Missing FSC 2026 issue-date NPL panel",
            "P3.7":"FRED DEXJPUS timed out; Fed H.10 corroboration through Nov 13 with Nov 16 release",
            "P3.10":"Incomplete original JPY/US2Y component clocks and joined daily source panel",
            "P6.2":"MOF Oct release clock verified; Table 1 NTD first-release warmup not assembled",
            "P7.5":"P7R.1 exact MI_MARGN 2026 values present; same 256-date warmup gap",
        }
        rows.append(dict(pool=r.pool,sensor=r.sensor_id,intended_weight=r.sensor_weight,scope=scope,
                         frozen_series=r.actual_series_id,frozen_provider=r.actual_source_id,
                         validated_decisions=len(seen),
                         missing_decisions=" ".join(day for day in dates if day not in seen),
                         reason="bounded original" if len(seen)==len(dates) else reasons.get(r.sensor_id,
                             "unadmitted original contemporaneous payload, clock or warmup" if scope=="original"
                             else f"{scope} input absent from primary subset")))
    return pd.DataFrame(rows)


def main():
    _,_,cert,budgets,ctrl,_=load_fixed()
    results=LOCAL/"partial-engine"
    event=pd.read_csv(results/"g-signals.csv")
    dates=event.decision.tolist()
    assert len(dates)==15 and dates[0]==START and dates[-1]==CUT
    captured=pd.read_csv(LOCAL/"availability-audit.csv")
    event.attrs["budgets"]=budgets
    available=clock_panel(captured,dates,event,cert)
    available.to_csv(EVIDENCE/"event-sensor-clock.csv",index=False,lineterminator="\n")
    gaps(cert,available,dates).to_csv(EVIDENCE/"pool-source-gaps.csv",index=False,lineterminator="\n")
    raw=prices(dates)
    raw.to_csv(EVIDENCE/"twse-event-prices.csv",index=False,lineterminator="\n")
    trade_dates=pd.read_csv(LOCAL/"calendar.csv").date.tolist()
    values=raw.set_index("date")
    summaries=[]
    witnesses={}
    for row in event.to_dict("records"):
        day=row["decision"]
        trigger=proof(row,available.loc[available.decision.eq(day)],ctrl.orange_extreme_percentile,
                      ctrl.orange_secondary_percentile,ctrl.orange_secondary_count)
        next_day=row["next_exchange_open_date"]
        t2=trade_dates[trade_dates.index(next_day)+2]
        observed=next_day in dates
        if trigger:
            witnesses[day]=trigger
        summaries.append(dict(decision=day,decision_cutoff=f"{day}T09:00:00+08:00",
            partial_frozen_015=row["g_state_015"],partial_native_75=row["g_state"],
            partial_native_cap=row["native_cap"],partial_candidate_cap=row["candidate_cap"],
            partial_phase=row["phase"],
            full_original_015="UNKNOWN",full_yellow75="UNKNOWN",full_candidate_early_warning="UNKNOWN",
            full_native_cap_upper_bound=.5 if trigger else None,
            full_candidate_cap_upper_bound=.5 if trigger else None,
            original_orange_c_witness=bool(trigger),next_exchange_open=next_day,
            exchange_open_basis="OBSERVED_SESSION" if observed else "SCHEDULED_UNOBSERVED",
            next_0050_public_open=float(values.loc[next_day,"etf_0050_open"]) if observed else None,
            modeled_t2=t2,modeled_t2_basis="OBSERVED_SESSION" if t2 in dates else "SCHEDULED_UNOBSERVED",
            candidate_instrument_execution="UNKNOWN",
            **{f"p{i}_coverage":row[f"p{i}_valid_weight_coverage"] for i in range(1,8)}))
    pd.DataFrame(summaries).to_csv(EVIDENCE/"event-timeline.csv",index=False,lineterminator="\n")
    market=raw.set_index("date")
    record=dict(complete_seven_pool_classification="UNKNOWN",first_warning="UNKNOWN",
                first_sufficient_observed_orange_condition=next(iter(witnesses),None),
                orange_c_days=list(witnesses), exact_early_warning_days=0,
                separate_event_recovery="UNRESOLVED",
                warning_from_complete_coverage="UNKNOWN",venue_minutes="09:00 Asia/Taipei",
                fiscal_trade_assumptions=dict(stock_side_cost_bps=35,settlement="T+2",
                                             initial_positions="UNKNOWN",
                                             modeled_candidate_order_execution="UNKNOWN"),
                historical_engine_parity=json.loads((results/"inference-check.json").read_text())["historical_parity"],
                window_g_sessions=len(dates), eligible_clock_rows=len(available),
                original_ohlc_volume_sessions=213,
                weekly_index_close_return=float(market.loc[CUT,"taiex_close"]/market.loc["2026-11-13","taiex_close"]-1),
                thresholds=dict(extreme=ctrl.orange_extreme_percentile,tail=ctrl.orange_secondary_percentile,
                                required=ctrl.orange_secondary_count),
                ordinal_original_witnesses=witnesses,
                admitted_pool_coverage={f"P{i}":sorted(set(float(row[f"p{i}_coverage"]) for row in summaries))
                                        for i in range(1,8)})
    save_json(EVIDENCE/"event-bounds.json",record)
    all_inputs=[]
    for name in ("capture-index.json","margin-warmup-index.json","margin-warmup-alternate-index.json"):
        all_inputs.extend(json.loads((LOCAL/name).read_text(encoding="utf-8")))
    for r in all_inputs:
        if r["status"]==200:
            assert sha(RAW/r["file"])==r["sha256"],r["file"]
    margin=json.loads((LOCAL/"margin-coverage.json").read_text())
    era=[r for r in all_inputs if r["file"].startswith("margin-2026-") and r["status"]==200]
    unique={r["file"][7:17] for r in era}
    assert len(unique)==213
    save_json(EVIDENCE/"source-audit.json",dict(
        capture_index=all_inputs,admitted_supplement_sha256=sha(LOCAL/"admitted-supplement.csv"),
        prior_inputs=json.loads((results/"inference-check.json").read_text())["historical_input_pins"],
        historical_indicator_checks=json.loads((LOCAL/"overlap.json").read_text()),
        margin=margin,margin_2026_raw_days=len(unique),
        cbc_calendars=json.loads((LOCAL/"cbc-calendar.json").read_text()),
        cboe_calendars=json.loads((LOCAL/"cboe-calendar.json").read_text()),
        corroborated_not_admitted={
            "P2.4":{"released_at":"2026-11-02T14:00:00-05:00","next_tw_decision":"2026-11-03T09:00:00+08:00",
                "large_mid_net_tightening_pp":1.7,"small_net_tightening_pp":5.1,"mean_pp":3.4,
                "source_sha256":sha(RAW/"sloos-table-1-202610.pdf"),"source_scope":"Fed original survey; ALFRED first-release warmup missing"},
            "P3.7":{"released_at":"2026-11-16T16:15:00-05:00","last_publisher_observation":"2026-11-13",
                "last_publisher_jpy_per_usd":159.93,"reason":"US H.10 weekly clock; frozen FRED download unavailable"},
            "P6.2":{"published_taipei":"2026-11-09T16:00:00+08:00","earliest_frozen_clock":"2026-11-10T09:00:00+08:00","reason":"MOF Table 1 NTD warmup incomplete"}},
        full_seven_pool="UNKNOWN"))
    print("Event proof",record["first_sufficient_observed_orange_condition"],len(witnesses),record["admitted_pool_coverage"],flush=True)


if __name__=="__main__":
    main()
