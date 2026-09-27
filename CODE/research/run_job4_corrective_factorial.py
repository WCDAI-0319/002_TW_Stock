"""Corrected-carrier standalone factor ablations, then a complete 2^3 cube."""
import itertools
import numpy as np
import pandas as pd
from CODE.research.run_job4_corrective_research import load_inputs,replay,checkpoint,ROOT
from CODE.research.run_job3_general_solution_gxm import im


def run():
    base,fmb,original,g,labels,markets=load_inputs()
    factors=[1+pd.to_numeric(base.ret20_percentile)-.5,
        base.tier_identity.map(im.ALLOCATION_034_WEIGHTS),
        pd.Series(np.where(base.i_revenue_confirmed,1.4,np.where(base.i_revenue_available,.5,1.)),index=base.index)]
    def cell(mask,name):
        rows=fmb.copy()
        for enabled,factor in zip(mask,factors):
            if not enabled: rows['m_score']/=factor**1.2
        return replay(name,rows,g,markets,original,labels,diagnostics=True)
    # Single removals are measured before combining removals. All components
    # already have supported historical standalone evidence in the causal baton.
    for mask,name in [((0,1,1),'ABLATE_RET20'),((1,0,1),'ABLATE_ALLOCATION034'),((1,1,0),'ABLATE_REVENUE')]:
        cell(mask,name)
    checkpoint('INTERACTION_REVIEW',{'FACTORIAL_ROUTING':'Separate ret20, tier allocation and revenue main effects and synergy',
        'LIFECYCLE_ROUTING':'Test surviving lifecycle and capital routing jointly'},
        {'single_removal_ablations_complete':True,'fmb_eight_cell_inherited':True,'g_baseline_locked':True})
    for mask in ((0,0,0),(1,0,0),(0,1,0),(0,0,1)):
        cell(mask,'FACTOR_R%d_A%d_I%d'%mask)
    print('ROUTING_FACTORIAL_REPLAYS_COMPLETE',flush=True)

if __name__=='__main__':run()
