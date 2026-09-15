"""Create JOB76R concentration and JOB74 reference comparison from frozen JOB76 outputs."""
from __future__ import annotations
from pathlib import Path
import sys, pandas as pd
ROOT=Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from CODE.monster50.d31_d36_research_protocol import apply_ca_censoring_to_frozen_paths
OUT=ROOT/'DATA'/'derived'/'monster50_job1'/'job76r_d20_inspired_refinement_20260915'; J74=ROOT/'DATA'/'derived'/'monster50_job1'/'job74r_m50_synthesis_20260915'; CA=ROOT/'DATA'/'derived'/'monster50_job1'/'ca_accounting_closure_20260910'/'event_terms_affected_paths_2017_2025.csv'
def main():
    cand=pd.read_csv(OUT/'candidate_streams.csv.zip',dtype={'code':str},parse_dates=['date']); labels=pd.read_csv(OUT/'selected_labels.csv.zip',dtype={'code':str},parse_dates=['date','entry_date','horizon_end']); events=pd.read_csv(CA,dtype={'code':str},parse_dates=['event_date']); groups=[]; positive_by_id={}
    for sid,rows in cand.groupby('selector_id',sort=True):
        rows=rows.drop_duplicates(['date','code']); complete=rows.merge(labels,on=['date','code'],how='inner',validate='one_to_one'); paths=complete[['date','code','entry_date','horizon_end']].rename(columns={'date':'signal_date'}); cens=apply_ca_censoring_to_frozen_paths(complete[['date','code','entry_tier']],paths,events)['admissible']; pos=cens.merge(labels,on=['date','code'],how='left').query('label_hit_50pct == True')
        pos_rows=rows.merge(pos[['date','code']],on=['date','code'])
        positive_by_id[sid]=pos[['date','code']].drop_duplicates()
        for dimension,values in {'code':pos.code.astype(str),'year':pos.date.dt.year.astype(str),'industry':pos_rows['industry_code'].astype(str)}.items():
            table=pd.DataFrame({'selector_id':sid,'dimension':dimension,'value':values}).groupby(['selector_id','dimension','value'],as_index=False).size().rename(columns={'size':'positive_count'}); table['positive_share']=table.positive_count/table.positive_count.sum(); groups.append(table)
    pd.concat(groups,ignore_index=True).to_csv(OUT/'positive_concentration.csv',index=False)
    def positive_reference(path, selector_id):
        ref=pd.read_csv(path,dtype={'code':str},parse_dates=['date']); ref=ref[['date','code']].drop_duplicates(); ref['entry_tier']='REFERENCE'; complete=ref.merge(labels,on=['date','code'],how='inner'); paths=complete[['date','code','entry_date','horizon_end']].rename(columns={'date':'signal_date'}); adm=apply_ca_censoring_to_frozen_paths(complete[['date','code','entry_tier']],paths,events)['admissible'].merge(labels,on=['date','code'],how='left'); return adm.query('label_hit_50pct == True')[['date','code']].drop_duplicates()
    refs={'M50_B_UNCAPPED':positive_by_id['B_PARENT_REFERENCE'],'M50_B_CAPPED_REFERENCE':positive_reference(ROOT/'DATA'/'derived'/'monster50_job1'/'job73r_m50_b_20260914'/'candidates_2017_2025.csv','cap'),'M50_HYBRID_IND_P80_SCORE500':None}
    overlap=[]
    for sid,keys in positive_by_id.items():
        for ref_id,ref_keys in refs.items():
            if ref_id=='M50_HYBRID_IND_P80_SCORE500':
                raw=pd.read_csv(J74/'hybrid_candidates_2017_2025.csv.zip',dtype={'code':str},parse_dates=['date']); raw=raw.loc[raw.selector_id.eq(ref_id)]; raw['entry_tier']='REFERENCE'; complete=raw[['date','code','entry_tier']].merge(labels,on=['date','code'],how='inner'); paths=complete[['date','code','entry_date','horizon_end']].rename(columns={'date':'signal_date'}); ref_keys=apply_ca_censoring_to_frozen_paths(complete[['date','code','entry_tier']],paths,events)['admissible'].merge(labels,on=['date','code']).query('label_hit_50pct == True')[['date','code']].drop_duplicates()
            joined=keys.merge(ref_keys,on=['date','code']); overlap.append({'selector_id':sid,'reference_selector_id':ref_id,'positive_count':len(keys),'overlap_positive_count':len(joined),'incremental_positive_count':len(keys)-len(joined)})
    pd.DataFrame(overlap).to_csv(OUT/'positive_overlap_vs_job74_references.csv',index=False)
    metrics=pd.read_csv(OUT/'configuration_metrics.csv'); episodes=pd.read_csv(OUT/'episode_metrics.csv').query('merge_gap_sessions == 1')[['selector_id','episode_recall']]; ours=metrics.merge(episodes,on='selector_id').assign(source='JOB76R')
    prior=pd.read_csv(J74/'selector_comparison.csv'); prior_epi=pd.read_csv(J74/'episode_selector_metrics.csv').query('merge_gap_sessions == 1')[['selector_id','episode_recall']]; prior=prior.merge(prior_epi,on='selector_id').rename(columns={'date_code_recall_vs_ca_admissible_positive_universe':'date_code_recall','unique_code_count':'unique_positive_codes','median_lead_sessions':'lead_p50','label_window_complete_count':'label_complete_count'}); prior=prior[['selector_id','candidate_count','ca_admissible_count','positive_count','hit_rate','date_code_recall','unique_positive_codes','lead_p50','episode_recall']].assign(source='JOB74R')
    pd.concat([prior,ours[['selector_id','candidate_count','ca_admissible_count','positive_count','hit_rate','date_code_recall','unique_positive_codes','lead_p50','episode_recall','source']]],ignore_index=True).to_csv(OUT/'comparison_with_job74_references.csv',index=False)
    metrics[metrics.selector_id.isin(['B_SOFT_W0.5_S3.00','B_SOFT_W0.5_S3.50','B_RELAX_W0.5_S3.50','B_RELAX_W0.5_S3.00'])].merge(episodes,on='selector_id').to_csv(OUT/'recommended_region_sensitivity.csv',index=False)
if __name__=='__main__': main()
