"""Initial material routing comparisons; this protocol never proves exhaustion."""
from __future__ import annotations
import copy
from CODE.research.job4_rotation_cost_stress import make_protocol
from CODE.research.job4_rotation_replay import predeclared_cells
from CODE.research.job4_rotation_exit_clock import CLOCK
from CODE.research.job4_rotation_seed_refill import ADMISSION_POLICY

def routing_protocol(screen):
    preserved=make_protocol(screen)
    metrics=screen['metrics'];retained=preserved['selected_cells']
    if screen.get('uses_2026_outcomes',False) is not False:
        raise ValueError('2026 remains sealed')
    if any(1.+metrics[c]['annual'][year]<=0 for c in retained for year in ['2024','2025']):
        raise ValueError('positive same-wallet annual wealth factors required')
    cagr=sorted(retained,key=lambda c:(-metrics[c]['same_chain_cagr'],c))[0]
    capture=sorted(retained,key=lambda c:(-(1.+metrics[c]['annual']['2024'])*(1.+metrics[c]['annual']['2025']),c))[0]
    anchors=list(dict.fromkeys([cagr,capture]));original={c['identity']:c for c in predeclared_cells()}
    variants=[]
    def variant(label,main,activation='off',hurdle=0.,band=0.,seed=False):
        v=dict(label=label,main=main,activation=activation,hurdle=hurdle,band=band)
        if seed:v['admission_policy']=ADMISSION_POLICY
        variants.append(v)
    for a in ['m65','m70_i']:variant('LITERAL_REFILL_'+a.upper(),'refill',a)
    for a in ['off','m65','m70_i']:variant('SEED_REFILL_'+a.upper(),'fullmarket',a,seed=True)
    for h in [.1,.2,.35]:variant('H'+str(int(h*100)), 'hybrid' if h==.2 else 'fullmarket',hurdle=h)
    for a in ['m65','m70_i']:
        variant('FULL_'+a.upper(),'fullmarket',a)
        variant('HYBRID_'+a.upper(),'hybrid',a,hurdle=.2)
    for b in [10.,25.]:
        variant('FULL_B'+str(int(b)),'fullmarket',band=b)
        variant('HYBRID_B'+str(int(b)),'hybrid',hurdle=.2,band=b)
    for a in ['m65','m70_i']:variant('HYBRID_'+a.upper()+'_B25','hybrid',a,hurdle=.2,band=25.)
    cells=[]
    for anchor in anchors:
        for variant_ in variants:
            v=copy.deepcopy(variant_);label=v.pop('label')
            c={**original[anchor],**v,'identity':anchor+'::'+label+'_V2',
                'stage':'MAIN_ACTIVATION_HYSTERESIS_BAND','anchor':anchor,'native_exit_clock':CLOCK}
            cells.append(c)
    return dict(anchors=anchors,anchor_selection={
        'cagr_center':'Highest10bps co-primary same-chain CAGR/wealth among preserved serious cells.',
        'strong_capture_comparator':'Highest compounded2024-2025 return among the same preserved cells.',
        'scope':'Initial matched mechanism study, no Candidate-count ceiling; later cost/frontier evidence can extend material centers.'},
        cells=cells,cost_bps=10.,reference_baselines=anchors,original_baselines_reference_only=True,
        hysteresis_family=[0.,.1,.2,.35],band_family_bps=[0.,10.,25.],
        numeric_aliases_are_references=True,
        numeric_aliases={'FULLMARKET_H20':'Canonical HYBRID_H20 targets/order/NAV; routing phase label is metadata.'},
        inherited_repeat_hurdle='Preserve underlying channel: hurdle_only/all retains the original bounded actual-repeat priority addition.',
        literal_refill_off_disposition='CLOSED_BY_COLD_CASH_INVARIANT__NOT_CONCEPT_REJECTION',
        literal_refill_off_proof='From empty lots, no native lot can Exit; Main-present held-only admission has no held Main, and true-empty Activation-off admits none. Therefore the unchanged all-cash wallet is invariant. Seed/refill is a separately formed Candidate.',
        qualification='PIT_PROXY_RESEARCH_ONLY',native_exit_clock=CLOCK,
        candidate_adoption=False,exhaustion=False,uses_2026_outcomes=False)
