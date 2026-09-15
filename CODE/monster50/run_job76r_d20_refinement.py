"""Bounded JOB76R D20-inspired M50-B research benchmark."""
from __future__ import annotations
from pathlib import Path
import hashlib, json, sys
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.d31_d36_research_protocol import apply_ca_censoring_to_frozen_paths
from CODE.monster50.job74r_synthesis import cluster_positive_episodes, label_selected_candidates
from CODE.monster50.job76r_refinement import attach_d20_inspired_multiplier
from CODE.monster50.research_challenger_generator import _attach_history, _attach_prior_percentiles, _attach_prior_quantiles
from CODE.monster50.research_proxy_replay import build_research_proxy_snapshot
from CODE.monster50.run_research_proxy import _load_events, _load_market

OUT = ROOT / "DATA" / "derived" / "monster50_job1" / "job76r_d20_inspired_refinement_20260915"
J74 = ROOT / "DATA" / "derived" / "monster50_job1" / "job74r_m50_synthesis_20260915"
CA = ROOT / "DATA" / "derived" / "monster50_job1" / "ca_accounting_closure_20260910" / "event_terms_affected_paths_2017_2025.csv"
INTERVALS = ROOT / "DATA" / "derived" / "monster50_job1" / "industry_intervals_2017_2025.csv"

CONFIGS = tuple(
    [{"selector_id":"B_PARENT_REFERENCE","family":"A_PARENT","stock_weight":0.0,"score_floor":0.0,"rank_max":None,"industry_hard_gate":True}]
    + [{"selector_id":f"B_SOFT_W{w:g}_S{s:.2f}","family":"B_SOFT","stock_weight":w,"score_floor":s,"rank_max":None,"industry_hard_gate":True} for w in (0.5,1.0) for s in (2.5,3.0,3.5)]
    + [{"selector_id":f"B_RELAX_W{w:g}_S{s:.2f}","family":"C_RELAX","stock_weight":w,"score_floor":s,"rank_max":None,"industry_hard_gate":False} for w in (0.5,1.0) for s in (2.5,3.0,3.5)]
    + [{"selector_id":f"D20_TOP{rank}_CONFIRM","family":"D_TOP_REFERENCE","stock_weight":1.0,"score_floor":0.0,"rank_max":rank,"industry_hard_gate":False} for rank in (3,5,10)]
)

def _snapshot() -> pd.DataFrame:
    market = _load_market(); quarantined = apply_post_event_quarantine(market, _load_events(), sessions=60)
    intervals = pd.read_csv(INTERVALS, dtype={"code":str}); intervals["code"] = intervals["code"].str.zfill(4)
    intervals["valid_from"] = pd.to_datetime(intervals["valid_from"]); intervals["valid_to"] = pd.to_datetime(intervals["valid_to"])
    snap = build_research_proxy_snapshot(quarantined, intervals)
    snap["date"] = pd.to_datetime(snap["date"]); snap["code"] = snap["code"].astype(str).str.zfill(4)
    joined = snap.merge(intervals[["code","industry_code","valid_from","valid_to"]], on="code", how="left")
    return joined.loc[joined["date"].between(joined["valid_from"], joined["valid_to"], inclusive="both")].drop(columns=["valid_from","valid_to"])

def _candidates(snapshot: pd.DataFrame) -> tuple[pd.DataFrame,pd.DataFrame]:
    rows = snapshot.sort_values(["date","code"]).reset_index(drop=True)
    rows = _attach_history(rows)
    rows = _attach_prior_quantiles(rows,{"industry_rs20":(0.50,),"stock_vs_ind20":(0.50,),"ret60":(0.50,),"ret20":(0.50,),"vol5_20":(0.50,)})
    rows = _attach_prior_percentiles(rows); rows = attach_d20_inspired_multiplier(rows)
    confirm = rows["ret60"].ge(rows["_ret60_p50"]).astype(int)+rows["ret20"].ge(rows["_ret20_p50"]).astype(int)+rows["vol5_20"].ge(rows["_vol5_20_p50"]).astype(int)
    common = rows["_history_rows"].ge(252)&rows["_history_sessions"].ge(252)&rows["stock_vs_ind20"].ge(rows["_stock_vs_ind20_p50"])&confirm.ge(2)
    hard = rows["industry_rs20"].ge(rows["_industry_rs20_p50"])
    configs=[]; frames=[]
    for cfg in CONFIGS:
        config_json=json.dumps(cfg,sort_keys=True,separators=(",",":")); base=common & (hard if cfg["industry_hard_gate"] else True)
        raw_strength=confirm+cfg["stock_weight"]*rows["_p_stock_vs_ind20"]
        score=raw_strength*rows["d20_inspired_multiplier"]
        eligible=base
        if cfg["family"] in {"B_SOFT","C_RELAX"}: eligible &= score.ge(cfg["score_floor"])
        if cfg["rank_max"] is not None: eligible &= rows["d20_industry_rank"].le(cfg["rank_max"])
        selected=rows.loc[eligible,["date","code","industry_code"]].copy(); selected["selector_id"]=cfg["selector_id"]; selected["entry_tier"]="D20_INSPIRED_M50_B_RESEARCH"; selected["confirmation_count"]=confirm.loc[selected.index]; selected["d20_industry_rank"]=rows.loc[selected.index,"d20_industry_rank"]; selected["d20_inspired_multiplier"]=rows.loc[selected.index,"d20_inspired_multiplier"]; selected["b_strength_score"]=score.loc[selected.index]; selected["decision_time_only"]=True
        frames.append(selected); configs.append({**cfg,"config_sha256":hashlib.sha256(config_json.encode()).hexdigest(),"rank_tie_break":"industry_rs20 descending; industry_code ascending","formula":"(confirmation_count + stock_weight * strictly_prior_stock_vs_ind20_percentile) * D20-inspired multiplier","candidate_count_before_outcomes":len(selected)})
    return pd.concat(frames,ignore_index=True),pd.DataFrame(configs)

def _admissible(candidates:pd.DataFrame,labels:pd.DataFrame,events:pd.DataFrame)->pd.DataFrame:
    complete=candidates.merge(labels,on=["date","code"],how="inner",validate="one_to_one")
    paths=complete[["date","code","entry_date","horizon_end"]].rename(columns={"date":"signal_date"})
    result=apply_ca_censoring_to_frozen_paths(complete[["date","code","entry_tier"]],paths,events)
    return result["admissible"].merge(labels,on=["date","code"],how="left",validate="one_to_one"),len(complete),result["excluded_count"]

def main()->None:
    OUT.mkdir(parents=True,exist_ok=True); snap=_snapshot(); candidates,grid=_candidates(snap); grid.to_csv(OUT/"configuration_grid_pre_outcome.csv",index=False)
    candidates.to_csv(OUT/"candidate_streams.csv.zip",index=False,compression={"method":"zip","archive_name":"candidate_streams.csv"})
    market=_load_market(); union=candidates[["date","code"]].drop_duplicates(); labels=label_selected_candidates(market,union); events=pd.read_csv(CA,dtype={"code":str},parse_dates=["event_date"])
    global_pos=pd.read_csv(J74/"global_ca_admissible_positive_labels_2017_2025.csv",dtype={"code":str},parse_dates=["date"]); global_keys=global_pos[["date","code"]].drop_duplicates()
    sessions=pd.DatetimeIndex(pd.to_datetime(market["date"]).drop_duplicates().sort_values()); episode_maps={}
    for gap in (0,1,3):
        episodes=cluster_positive_episodes(global_pos[["date","code","label_hit_50pct"]],sessions=sessions,merge_gap_sessions=gap)
        episode_maps[gap]=global_pos.merge(episodes,on="code",how="inner").query("episode_start <= date <= episode_end")[["date","code","episode_id"]]
    rows=[]; epi=[]; yearly=[]; positives={}
    for sid,cand in candidates.groupby("selector_id",sort=True):
        cand=cand.drop_duplicates(["date","code"]); adm,complete,censored=_admissible(cand,labels,events); pos=adm.loc[adm.label_hit_50pct.astype(bool),["date","code","label_first_hit_session"]]; positives[sid]=pos[["date","code"]]
        rows.append({"selector_id":sid,"candidate_count":len(cand),"candidate_days":cand.date.nunique(),"label_complete_count":complete,"ca_admissible_count":len(adm),"ca_censored_count":censored,"positive_count":len(pos),"hit_rate":len(pos)/len(adm) if len(adm) else 0,"date_code_recall":len(pos.merge(global_keys,on=["date","code"]))/len(global_keys),"unique_positive_codes":pos.code.nunique(),"lead_p25":pos.label_first_hit_session.quantile(.25),"lead_p50":pos.label_first_hit_session.quantile(.5),"lead_p75":pos.label_first_hit_session.quantile(.75)})
        yearly.append(cand.assign(year=cand.date.dt.year).groupby("year").size().reset_index(name="candidate_count").assign(selector_id=sid))
        for gap,mapping in episode_maps.items():
            hit=mapping.merge(pos[["date","code"]],on=["date","code"]); epi.append({"selector_id":sid,"merge_gap_sessions":gap,"episode_recall":hit.episode_id.nunique()/mapping.episode_id.nunique(),"recalled_episode_count":hit.episode_id.nunique(),"global_episode_count":mapping.episode_id.nunique()})
    metrics=pd.DataFrame(rows); ep=pd.DataFrame(epi); one=metrics.merge(ep[ep.merge_gap_sessions.eq(1)][["selector_id","episode_recall"]],on="selector_id")
    frontier=[]
    for r in one.itertuples():
        other=one[one.selector_id.ne(r.selector_id)]; dom=((other.hit_rate>=r.hit_rate)&(other.episode_recall>=r.episode_recall)&(other.candidate_count<=r.candidate_count)).any(); frontier.append(not dom)
    metrics.to_csv(OUT/"configuration_metrics.csv",index=False); ep.to_csv(OUT/"episode_metrics.csv",index=False); pd.concat(yearly,ignore_index=True).to_csv(OUT/"yearly_candidate_density.csv",index=False); one.assign(on_pareto_frontier=frontier).to_csv(OUT/"multiobjective_frontier.csv",index=False)
    overlap=[]; parent=positives["B_PARENT_REFERENCE"]
    for sid,keys in positives.items(): overlap.append({"selector_id":sid,"positive_count":len(keys),"overlap_with_b_parent":len(keys.merge(parent,on=["date","code"])),"incremental_vs_b_parent":len(keys.merge(parent,on=["date","code"],how="left",indicator=True).query("_merge == 'left_only'"))})
    pd.DataFrame(overlap).to_csv(OUT/"positive_overlap_vs_b_parent.csv",index=False); labels.to_csv(OUT/"selected_labels.csv.zip",index=False,compression={"method":"zip","archive_name":"selected_labels.csv"}); print(metrics.to_string(index=False))
if __name__=="__main__": main()
