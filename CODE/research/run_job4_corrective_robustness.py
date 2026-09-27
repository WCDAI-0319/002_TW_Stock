"""Bounded parameter and cost diagnostics; never execution-action optimization."""
import argparse
import pandas as pd
from CODE.research.run_job4_corrective_research import load_inputs,replay
from CODE.research.run_job3_loser_dilution_three_stage import make_scores
from CODE.research.job4_corrective_policies import MarketIndex,fixed_lifecycle


def run(cases):
    base,fmb,original,g,labels,markets=load_inputs()
    index=None
    for name in cases:
        policy={};rows=fmb.copy()
        if name=='FMB_REFERENCE':
            pass
        elif name=='FMB_FRONT075':
            rows=make_scores(rows,front_factor=.75,middle_power=1.2,candidate_id=name)
        elif name in {'FMB_MIDDLE110','FMB_MIDDLE130'}:
            rows=make_scores(rows,front_factor=.5,middle_power=1.1 if name.endswith('110') else 1.3,candidate_id=name)
        else:
            # Explicit candidate tuple encoded below; no automatic optimizer.
            kind,ceiling,extension,threshold,cost,global_size=CASES[name]
            if extension is not None:
                if index is None:index=MarketIndex(markets)
                rows=fixed_lifecycle(base,rows,index,pd.Series(True,index=rows.index),extension)
            pct=pd.to_numeric(base.ret20_percentile)
            if kind=='RET20':rows['m_score']*=((1+threshold*(pct-.5))/(1+pct-.5))**1.2
            elif kind=='SELECT':rows=rows.loc[pct.ge(threshold)].copy()
            if ceiling is not None:policy.update(ceiling=ceiling,ceiling_states=None if global_size else {'YELLOW','ORANGE'})
            policy['cost']=cost
        replay('ROBUST_'+name,rows,g,markets,original,labels,diagnostics=True,**policy)


CASES={
    'SELECT070_GLOBAL':('SELECT',.01,None,.70,0,True),
    'SELECT070_NOCAP':('SELECT',None,None,.70,0,False),
    'SELECT070_CAP0075':('SELECT',.0075,None,.70,0,False),
    'SELECT070_CAP0125':('SELECT',.0125,None,.70,0,False),
    'SELECT070_COST5':('SELECT',.01,None,.70,5,False),
    'SELECT070_COST10':('SELECT',.01,None,.70,10,False),
    'SELECT070_COST25':('SELECT',.01,None,.70,25,False),
    'SELECT110_SEL065':('SELECT',.01,None,.65,0,False),
    'SELECT110_GLOBAL':('SELECT',.01,None,.75,0,True),
    'SELECT110_SEL070':('SELECT',.01,None,.70,0,False),
    'SELECT110_SEL080':('SELECT',.01,None,.80,0,False),
    'SELECT110_CAP0075':('SELECT',.0075,None,.75,0,False),
    'SELECT110_CAP0125':('SELECT',.0125,None,.75,0,False),
    'SELECT110_COST5':('SELECT',.01,None,.75,5,False),
    'SELECT110_COST10':('SELECT',.01,None,.75,10,False),
    'SELECT110_COST25':('SELECT',.01,None,.75,25,False),
}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--cases',nargs='+',required=True)
    args=p.parse_args()
    legal={'FMB_REFERENCE','FMB_FRONT075','FMB_MIDDLE110','FMB_MIDDLE130'}|set(CASES)
    if not set(args.cases)<=legal:p.error('Undeclared robustness case')
    run(args.cases)
