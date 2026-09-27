"""G-only reproduction/diagnostics before any downstream conditioned study."""
import hashlib
import json
from dataclasses import fields, replace
from pathlib import Path
import numpy as np
import pandas as pd
from CODE.tw_g.engine import GEngineControls
from CODE.tw_g.materialize import materialize_foundation

ROOT=Path('DATA/derived/job4_corrective_gcond_jev_20260927')
INC=Path('DATA/derived/job2_block_e/allocation_candidates_20260921_v3/light_switch_015_replay')
LOCK=Path('DATA/derived/job2_g_gate/job2_full_composition_20260919/G_COMPOSITION_STAGE_LOCK.json')
CONTROLS=Path('DATA/derived/job2_g_gate/job2_light_switch_20260919/light_switch_candidate_controls.csv')

def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def build():
    ROOT.mkdir(parents=True,exist_ok=True)
    incumbent=pd.read_csv(INC/'daily_g_ledger_2017_2025.csv')
    risks=pd.read_csv(INC/'sensor_risk_observations.csv',low_memory=False)
    certification=pd.read_csv(INC/'sensor_source_certification_matrix.csv')
    lock=json.loads(LOCK.read_text())
    weights=lock['selected_sensor_weights']
    certification['sensor_weight']=certification.sensor_id.map(weights).fillna(certification.sensor_weight)
    row=pd.read_csv(CONTROLS).set_index('candidate_id').loc['LIGHT_SWITCH_015']
    controls=GEngineControls(**{f.name:type(getattr(GEngineControls(),f.name))(row[f.name]) for f in fields(GEngineControls)})
    variants={'CURRENT_REBUILT':controls,'FALSE_BRAKE_YELLOW75':replace(controls,yellow_velocity=75.0),
              'EARLY_RISK_ORANGE90':replace(controls,orange_velocity=90.0)}
    comparisons=[]
    for name,control in variants.items():
        dest=ROOT/'g_closure'/name
        result=materialize_foundation(decision_dates=incumbent.decision_date.tolist(),fred_l1=pd.DataFrame(),
            additional_risks=risks,certification=certification,output_dir=dest,
            source_hashes={'incumbent_source_manifest':digest(INC/'source_manifest.json')},
            source_evidence_verified=True,pool_budgets=lock['selected_pool_budgets'],engine_controls=control,write_artifacts=False)
        g=result['daily_g_ledger_frame']
        pd.testing.assert_series_equal(g.decision_date,incumbent.decision_date,check_names=False)
        if not g.loc[g.g_state.eq('RED'),'current_cap'].eq(0).all():raise ValueError('RED_CAP_VIOLATION')
        different=int(g.g_state.fillna('NA').ne(incumbent.g_state.fillna('NA')).sum())
        capdiff=float((g.current_cap.fillna(0)-incumbent.current_cap.fillna(0)).abs().max())
        if name=='CURRENT_REBUILT' and (different or capdiff>1e-10):
            raise ValueError(f'CURRENT_G_REPRODUCTION_FAILED states={different} capdiff={capdiff}')
        g.to_csv(dest/'daily_g_ledger.csv',index=False)
        comparisons.append({'candidate':name,'changed_state_days':different,'max_cap_delta':capdiff,
                            'red_zero_cap':True,'source_delta':'NONE','control_delta':str({f.name:getattr(control,f.name) for f in fields(control) if getattr(control,f.name)!=getattr(controls,f.name)})})
        print('G_ENGINE_DONE '+name,flush=True)
    pd.DataFrame(comparisons).to_csv(ROOT/'g_engine_reproduction.csv',index=False)
    benchmark=pd.read_csv('DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_daily_2017_2025.csv')
    benchmark['date']=pd.to_datetime(benchmark.date)
    records=[]
    for name in variants:
        g=pd.read_csv(ROOT/'g_closure'/name/'daily_g_ledger.csv');g['date']=pd.to_datetime(g.decision_date)
        joined=benchmark.merge(g[['date','current_cap']],on='date',how='left',validate='one_to_one')
        for year,block in joined.groupby(joined.date.dt.year):
            prices=block.total_return_index.to_numpy();cap=block.current_cap.fillna(0).to_numpy()
            losses=[];forwards=[]
            for i in range(len(prices)-20):
                losses.append(np.min(prices[i+1:i+21])/prices[i]-1);forwards.append(prices[i+20]/prices[i]-1)
            cap=cap[:len(losses)];losses=np.array(losses);forwards=np.array(forwards)
            for threshold in (-.05,-.10):
                adverse=losses<=threshold;up=forwards>0
                records.append({'candidate':name,'year':int(year),'diagnostic_forward_sessions':20,
                    'diagnostic_drawdown_threshold':threshold,'adverse_observations':int(adverse.sum()),
                    'early_risk_detection_rate':float(np.mean(cap[adverse]<1)) if adverse.any() else None,
                    'mean_adverse_exposure':float(np.mean(cap[adverse])) if adverse.any() else None,
                    'false_brake_upside_weighted_mean':float(np.mean((1-cap[up])*forwards[up])) if up.any() else None,
                    'mean_cap':float(np.mean(cap)), 'audit_only_future_label_not_live_input':True})
    pd.DataFrame(records).to_csv(ROOT/'g_early_risk_false_brake_diagnostics.csv',index=False)
    pd.DataFrame([{'path':str(p).replace('\\','/'),'sha256':digest(p)} for p in
                 [LOCK,CONTROLS,INC/'daily_g_ledger_2017_2025.csv',INC/'sensor_risk_observations.csv',
                  INC/'sensor_source_certification_matrix.csv',INC/'source_manifest.json',Path('CODE/tw_g/engine.py'),Path('CODE/tw_g/materialize.py')]]).to_csv(ROOT/'g_closure_lineage.csv',index=False)

if __name__=='__main__':build()
