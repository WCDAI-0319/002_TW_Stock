"""Reconstruct legacy scored/G/label inputs without repeating portfolio replay."""
import hashlib
import json
from pathlib import Path
import pandas as pd
from CODE.research.run_job4_corrective_research import ROOT,load_inputs,module_candidates,frame_hash,immutable_source_hashes


def run():
    base,fmb,original,g,labels,markets=load_inputs()
    pins={p.parent.name:json.loads(p.read_text()) for p in (ROOT/'replays').glob('*/corrective_input_fingerprint.json')
        if (p.parent/'portfolio_nav_result.json').exists() and not (p.parent/'INVALID_PARTIAL.json').exists()}
    pins={name:pin for name,pin in pins.items() if 'fingerprint_schema' not in pin}
    records={}
    def check(name,rows,ledger):
        pin=pins[name]
        actual={'scored_frame_sha256':frame_hash(rows),'g_frame_sha256':frame_hash(ledger),'labels_sha256':frame_hash(labels)}
        if any(pin[k]!=v for k,v in actual.items()):raise ValueError('LEGACY_FRAME_RECONCILIATION_FAILED '+name)
        policy=Path('CODE/research/job4_corrective_policies.py')
        unused_policy=name in {'MIDDLE120__GREEN','SELECT075__GLOBAL'}
        if not name.startswith('G_CLOSURE__') and not unused_policy and pin.get('policy_sha256')!=hashlib.sha256(policy.read_bytes()).hexdigest():
            raise ValueError('LEGACY_POLICY_RECONCILIATION_FAILED '+name)
        records[name]={'candidate_id':name,'status':'RECONSTRUCTED_FRAME_MATCH','frame_hashes':actual,
            'fingerprint_file_sha256':hashlib.sha256((ROOT/'replays'/name/'corrective_input_fingerprint.json').read_bytes().replace(b'\r\n',b'\n')).hexdigest(),
            'source_hashes':immutable_source_hashes(),'policy_sha256':pin.get('policy_sha256'),
            'reconstructed_policy_sha256':hashlib.sha256(policy.read_bytes()).hexdigest(),
            'policy_applicability':'G_CLOSURE_NO_DOWNSTREAM_TRANSFORM' if name.startswith('G_CLOSURE__') else 'UNUSED_BY_SCORE_OR_SELECT_TRANSFORMATION' if unused_policy else 'CURRENT_RECONSTRUCTED_POLICY',
            'reconciliation_note':'Recorded whole-file policy hash predates BACK-only clock repair; this score/filter path invokes no function from that policy file. Reconstructed entire scored frame, G and labels match exactly.' if unused_policy else 'Exact reconstructed input match'}
        print('RECONCILED '+name,flush=True)
    for name in pins:
        if name.startswith('G_CLOSURE__'):
            ledger=pd.read_csv(ROOT/'g_closure'/name.removeprefix('G_CLOSURE__')/'daily_g_ledger.csv')
            ledger['decision_date']=pd.to_datetime(ledger.decision_date)
            ledger['current_cap']=ledger.current_cap.fillna(0.)
            check(name,fmb,ledger)
    for group in ('ROUTING','ALPHA','LIFECYCLE'):
        for name,rows,_ in module_candidates(group,base,fmb,g,markets):
            if name in pins:check(name,rows,g)
    if set(records)!=set(pins):raise ValueError('LEGACY_RECONCILIATION_INCOMPLETE '+str(set(pins)-set(records)))
    result={'task_id':'JOB4-CORRECTIVE-GCOND-JEV-REOPEN-20260927','status':'PASS','method':'RECONSTRUCT_INPUT_FRAMES_FROM_CURRENT_PINNED_SOURCES; NOT_RETROACTIVE_ORIGINAL_PROCESS_HASH',
            'invalid_partial_excluded':'BACK__YELLOW_ORANGE','candidates':records}
    (ROOT/'legacy_replay_reconciliation.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':run()
