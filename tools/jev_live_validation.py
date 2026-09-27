"""Synthetic then minimized task-context live proof; never reads dotenv."""
import argparse
import hashlib
import json
import os
from pathlib import Path
from tools.jev_adapter import JevAdapter, JevUnavailable
from tools.jev_checkpoints import evaluate_checkpoint


def validate(task_id,root):
    record={'task_id':task_id,'secrets_sent':'NO','secret_scope':'No secrets in model state or evidence; environment credential used only for service authentication.',
            'api_contract':'https://docs.typesafe.ai/api','model_requested':'jev-1.13.0',
            'environment_presence':{n:bool(os.environ.get(n)) for n in ('TYPESAFE_API_KEY','JEV_API_KEY')}}
    adapter=JevAdapter()
    try:
        record['synthetic']=adapter({'checkpoint':'SYNTHETIC_VALIDATION','decision_class':'context_relevance',
            'risk_level':'LOW','input_scope':{'question':'Which color is named in the state?',
            'choices':{'BLUE':'Blue color','RED':'Red color'},'synthetic_fact':'The color is blue.'},'deterministic_facts':{}})
        if record['synthetic']['result']['choice']!='BLUE':
            raise ValueError('SYNTHETIC_SEMANTIC_MISMATCH')
        path='CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'
        digest=hashlib.sha256((root/path).read_bytes()).hexdigest()
        record['project_checkpoint']=evaluate_checkpoint(checkpoint='TASK_START_CONTEXT',
            input_scope={'question':'Which pointer should be examined first to prevent repeated diagnosis?',
                         'choices':{'KNOWLEDGE_REGISTRY':'Established conclusions and scoped evidence hashes',
                                    'COLD_ARCHIVE':'Unscoped historical archive'},'task':'bounded research correction'},
            evidence_hashes={path:digest},deterministic_facts={'knowledge_inheritance_required':True,'future_outcomes_sealed':True},adviser=adapter)
        if not record['project_checkpoint']['jev_invoked']: raise ValueError('PROJECT_CHECKPOINT_INVALID')
        record['status']='LIVE_VALIDATED'
        record['material_effect']='Prioritize the knowledge registry and exact evidence pointers before lawful research path selection.'
    except JevUnavailable as error:
        record['status']='JEV_CAPABILITY_BLOCKED'; record['failure_class']=str(error)
    except ValueError:
        record['status']='JEV_CAPABILITY_BLOCKED'; record['failure_class']='INVALID_TYPED_OR_SYNTHETIC_RESPONSE'
    return record


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--task-id',required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();r=validate(a.task_id,Path('.'));a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':r['status'],'failure_class':r.get('failure_class'),'path':str(a.output)}))
