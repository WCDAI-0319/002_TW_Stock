"""Exact finite-cube contrasts; effects from different baselines are never added."""
import itertools
import math
import pandas as pd
from CODE.research.run_job4_corrective_research import ROOT
from CODE.research.summarize_job4_corrective import annuals


def decompose(cells):
    dimension=len(next(iter(cells))) if cells else 0
    if dimension not in (2,3):raise ValueError('TWO_OR_THREE_FACTORS_REQUIRED')
    masks=list(itertools.product((0,1),repeat=dimension))
    if set(cells)!=set(masks) or not all(math.isfinite(v) for v in cells.values()):raise ValueError('COMPLETE_FINITE_CUBE_REQUIRED')
    effects={}
    for target in masks:
        if sum(target)==0:continue
        effects[target]=sum((-1)**(sum(target)-sum(subset))*cells[subset]
            for subset in masks if all(s<=t for s,t in zip(subset,target)))
    if not math.isclose(sum(effects.values()),cells[(1,)*dimension]-cells[(0,)*dimension],abs_tol=1e-10):raise AssertionError('FACTORIAL_DOES_NOT_RECONCILE')
    return effects


def substack_contributions(effects,target):
    selected={mask:value for mask,value in effects.items() if all(m<=t for m,t in zip(mask,target))}
    return [sum(v/sum(m) for m,v in selected.items() if m[axis]) for axis in range(len(target))]


def cube_mappings():
    families={
        'INHERITED_FMB':{(0,0,0):'BASE',(1,0,0):'FRONT_ONLY',(0,1,0):'MIDDLE_ONLY',(0,0,1):'BACK_ONLY',
            (1,1,0):'FRONT_MIDDLE',(1,0,1):'FRONT_BACK',(0,1,1):'MIDDLE_BACK',(1,1,1):'FRONT_MIDDLE_BACK'},
        'ROUTING_FACTORS_WITH_FMB_FIXED':{(0,0,0):'FACTOR_R0_A0_I0',(1,0,0):'FACTOR_R1_A0_I0',
            (0,1,0):'FACTOR_R0_A1_I0',(0,0,1):'FACTOR_R0_A0_I1',(1,1,0):'ABLATE_REVENUE',
            (1,0,1):'ABLATE_ALLOCATION034',(0,1,1):'ABLATE_RET20',(1,1,1):'FRONT_MIDDLE_BACK'}}
    for kind,single in [('RET20','RET20_TILT150__GLOBAL'),('SELECT','SELECT075__GLOBAL')]:
        families[kind+'_SIZING_LIFECYCLE']={
            (0,0,0):'FRONT_MIDDLE_BACK',(1,0,0):single,
            (0,1,0):'SIZING001__YELLOW_ORANGE',(0,0,1):'FIXED10__GLOBAL',
            (1,1,0):f'COMPOSITE_{kind}_110',(1,0,1):f'COMPOSITE_{kind}_101',
            (0,1,1):'COMPOSITE_RET20_011',(1,1,1):f'COMPOSITE_{kind}_111'}
    families['SELECT070_SIZING']={(0,0):'FRONT_MIDDLE_BACK',(1,0):'ROBUST_SELECT070_NOCAP',
        (0,1):'SIZING001__YELLOW_ORANGE',(1,1):'ROBUST_SELECT110_SEL070'}
    return families


def build():
    annual=annuals().set_index(['candidate_id','year'])
    families=cube_mappings()
    axes={'INHERITED_FMB':['FRONT','MIDDLE','BACK'],
          'ROUTING_FACTORS_WITH_FMB_FIXED':['RET20','ALLOCATION034','REVENUE'],
          'RET20_SIZING_LIFECYCLE':['RET20_TILT150','YELLOW_ORANGE_CEILING001','FIXED10'],
          'SELECT_SIZING_LIFECYCLE':['SELECT075','YELLOW_ORANGE_CEILING001','FIXED10'],
          'SELECT070_SIZING':['SELECT070','YELLOW_ORANGE_CEILING001']}
    records=[];contributions=[]
    for family,mapping in families.items():
        origin=(0,)*len(axes[family]);endpoint=(1,)*len(axes[family])
        for year in range(2017,2026):
            cells={mask:float(annual.loc[(name,year),'yearly_return']) for mask,name in mapping.items()}
            effects=decompose(cells)
            for mask,effect in effects.items():
                records.append({'factorial_family':family,'year':year,'mask':''.join(map(str,mask)),
                    'order':sum(mask),'effect':effect,'effect_pp':100*effect,
                    'baseline':mapping[origin],'full_stack':mapping[endpoint],
                    'accounting':'Within this cube only; never sum across overlapping or differently based cubes'})
            for target in effects:
                selected={m:v for m,v in effects.items() if all(x<=y for x,y in zip(m,target))}
                main=sum(v for m,v in selected.items() if sum(m)==1)
                interaction=sum(v for m,v in selected.items() if sum(m)>1)
                for axis,shapley in enumerate(substack_contributions(effects,target)):
                    contributions.append({'factorial_family':family,'year':year,'target_mask':''.join(map(str,target)),
                        'target_candidate':mapping[target],'component_axis':axis,'component_name':axes[family][axis],
                        'shapley_contribution':shapley,'cumulative_delta':cells[target]-cells[origin],
                        'standalone_sum':main,'interaction_sum':interaction,
                        'reconciliation_error':sum(selected.values())-(cells[target]-cells[origin])})
    pd.DataFrame(records).to_csv(ROOT/'interaction_ablation_matrix.csv',index=False)
    pd.DataFrame(contributions).to_csv(ROOT/'composite_solution_decomposition.csv',index=False)
    print('FOUR_THREE_FACTOR_AND_ONE_TWO_FACTOR_CUBES_RECONCILED')

if __name__=='__main__':build()
