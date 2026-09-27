"""Compact inherited causal evidence, no new root-cause discovery."""
import json
import pandas as pd
from CODE.research.run_job4_corrective_research import ROOT


def build():
    registry=json.loads(open('CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json',encoding='utf-8').read())
    definitions={
        'BENCHMARK_GAP_2019_2024_2025':('Capital dilution, not wholesale leader absence','Full-cohort replay and concentration power1.2','Matched routing on fixed hindsight labels'),
        'FRONT_MIDDLE_BACK_EFFECTS_AND_LIMITS':('Weak identities dilute selection, capital and holding time','FRONT .5 / MIDDLE 1.2 / BACK D62-F1-D1; full eight-cell cube','Inherit cube and test compatible additional components'),
        'RET20_ALLOCATION034_REVENUE_LIFECYCLE':('Observable strong-name capital share and winner hold coverage','ret20 / Allocation034 / revenue / winner extension','Corrected-carrier ablation and factorial; do not add old gains twice'),
        'G_CONDITIONED_MATCHED_GLOBAL_PRIORS':('State specialization may be confused with global alpha','Matched conditional and GLOBAL Select/Entry/Exit/Allocation','Corrected-carrier transfer; actual Profit-family study'),
        'G_PARTICIPATION_DOWNSIDE_TRADEOFF':('Exposure limits forego upside but protect downside','Bounded relaxation and no-G controls','Exact source/control closure before module conditioning'),
        'G_SOURCE_PIT_AND_SLOOS_WARMUP':('Raw-source existence is not valid risk coverage','Initial-release archives with warmup and next-session clock','Preserve source gaps; do not invent proxy semantics'),
        'FORMAL_0050_RESEARCH_BENCHMARK_AVAILABLE':('Earlier blanket unavailable statement was incorrect','Reproducible formal yearly-reset research reference','Reuse exact benchmark with source limitations')}
    rows=[]
    for q in registry['questions']:
        cause,counter,next_test=definitions[q['question_id']]
        rows.append({'question_id':q['question_id'],'cause':cause,'prior_countermeasure':counter,
            'measured_result':q['canonical_conclusion'],'still_unresolved':' | '.join(q['still_unknown']),
            'next_legal_test':next_test,'status':q['status'],'evidence_pointers':' | '.join(q['evidence_pointers']),
            'evidence_hashes':json.dumps(q['evidence_hashes'],sort_keys=True),
            'rejected_repairs_preserved':' | '.join(q['rejected_repairs'])})
    pd.DataFrame(rows).to_csv(ROOT/'prior_evidence_causal_baton.csv',index=False)
    print('BATON_WRITTEN',len(rows))

if __name__=='__main__':build()
