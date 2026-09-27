"""Prespecified complementary return/risk stacks after standalone controls."""
import argparse
import pandas as pd
from CODE.research.run_job4_corrective_research import ROOT,load_inputs,replay,checkpoint
from CODE.research.job4_corrective_policies import MarketIndex,fixed_lifecycle

SUITES={
    'RISK_ROUTING_A':[('RET20',1,1,0),('RET20',0,1,1)],
    'RISK_ROUTING_B':[('RET20',1,0,1),('RET20',1,1,1)],
    'SELECT_STACK':[('SELECT',1,1,0),('SELECT',1,0,1),('SELECT',1,1,1)]}

def run(suite):
    # Never begin combinations before the corresponding standalone evidence exists.
    required=['RET20_TILT150__GLOBAL','SELECT075__GLOBAL','SIZING001__YELLOW_ORANGE','FIXED10__GLOBAL']
    for name in required:
        if not (ROOT/'replays'/name/'portfolio_nav_result.json').exists():raise ValueError('STANDALONE_NOT_COMPLETE '+name)
    base,fmb,original,g,labels,markets=load_inputs()
    index=MarketIndex(markets);fixed=fixed_lifecycle(base,fmb,index,pd.Series(True,index=base.index),10)
    pct=pd.to_numeric(base.ret20_percentile);tilt=((1+1.5*(pct-.5))/(1+pct-.5))**1.2
    for kind,r,s,l in SUITES[suite]:
        rows=(fixed if l else fmb).copy()
        if r:
            if kind=='RET20':rows['m_score']*=tilt
            else:rows=rows.loc[pct.ge(.75)].copy()
        policy={'ceiling':.01,'ceiling_states':{'YELLOW','ORANGE'}} if s else {}
        name=f'COMPOSITE_{kind}_{r}{s}{l}'
        replay(name,rows,g,markets,original,labels,diagnostics=True,**policy)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--suite',choices=SUITES,required=True)
    run(p.parse_args().suite)
