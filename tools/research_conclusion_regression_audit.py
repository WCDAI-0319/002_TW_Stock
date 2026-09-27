"""Fail-closed audit of typed durable conclusions and terminal inheritance.

The registry is the owner; terminal claims must use its structured vocabulary.
This does not pretend to infer arbitrary prose semantics. Independent review must
check prose against these same machine claims and their cited evidence.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

REGISTRY = 'CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json'
REQUIRED = {'question_id','scope','canonical_conclusion','status','evidence_pointers',
            'evidence_hashes','established_by_tasks','supersedes','still_unknown',
            'rejected_repairs','tested_paths','path_dispositions','allowed_reopen_conditions','last_verified_main_sha'}
CONDITIONS={'NEW_CONTRARY_EVIDENCE','ENGINE_CARRIER_STATE_OR_SOURCE_CHANGE_WITH_RECONCILIATION'}
REJECTION_CLASSES={'REJECTED_INVALID','REJECTED_LOCAL_TRADEOFF','REJECTED_DOMINATED','ACTIVE_SALVAGE_CANDIDATE'}
PROTECTED=('status','canonical_conclusion','rejected_repairs','scope','allowed_reopen_conditions',
           'tested_paths','path_dispositions','evidence_pointers','evidence_hashes','established_by_tasks')


def registry_digest(registry):
    return hashlib.sha256(json.dumps(registry,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def claim_digest(question):
    return registry_digest({k:question.get(k) for k in PROTECTED})


def evidence_errors(question, root):
    errors=[]
    qid=question.get('question_id','MISSING')
    pointers=question.get('evidence_pointers',[])
    hashes=question.get('evidence_hashes',{})
    if not pointers or set(pointers)!=set(hashes):
        return ['EVIDENCE_BINDING_MISSING:'+qid]
    for path in pointers:
        full=(root/path).resolve()
        if not full.is_relative_to(root.resolve()) or not full.is_file():
            errors.append('EVIDENCE_MISSING:'+qid+':'+path)
            continue
        raw=full.read_bytes()
        # Git autocrlf may change text bytes; normalized hash is explicitly declared.
        if question.get('hash_mode')=='UTF8_LF':
            raw=raw.replace(b'\r\n',b'\n')
        if hashlib.sha256(raw).hexdigest()!=hashes[path]:
            errors.append('EVIDENCE_HASH_MISMATCH:'+qid+':'+path)
    return errors


def allowed_revision(current, previous, root):
    change=current.get('reopen_record',{})
    condition=change.get('condition')
    new_evidence=change.get('evidence_pointers',[])
    if (change.get('previous_claim_sha256')!=claim_digest(previous) or
        change.get('replacement_claim_sha256')!=claim_digest(current) or
        not change.get('contrary_observation') or
        condition not in previous.get('allowed_reopen_conditions',[]) or
        not change.get('reason') or not new_evidence or
        not set(new_evidence).difference(previous.get('evidence_pointers',[])) or
        not set(change.get('evidence_hashes',{}).values()).difference(previous.get('evidence_hashes',{}).values())):
        return False
    review_path=change.get('review_artifact')
    if not isinstance(review_path,str): return False
    review_file=(root/review_path).resolve()
    if not review_file.is_relative_to(root.resolve()) or not review_file.is_file():return False
    raw=review_file.read_bytes().replace(b'\r\n',b'\n')
    if hashlib.sha256(raw).hexdigest()!=change.get('review_sha256'):return False
    try: review=json.loads(raw)
    except ValueError:return False
    if (review.get('disposition')!='ACCEPTED' or review.get('reviewer_role')!='INDEPENDENT_REVIEWER'
        or not review.get('rationale') or any(review.get(k)!=change.get(k) for k in
        ('previous_claim_sha256','replacement_claim_sha256','evidence_hashes'))):return False
    return not evidence_errors({'question_id':current['question_id'],
                                'evidence_pointers':new_evidence,
                                'evidence_hashes':change.get('evidence_hashes',{}),
                                'hash_mode':change.get('hash_mode')},root)


def audit(registry, root, *, previous=None, manifest=None, contract=None):
    errors=[]
    if registry.get('schema_version')!=1 or not isinstance(registry.get('questions'),list):
        return ['INVALID_REGISTRY_SCHEMA']
    questions=registry['questions']
    by_id={q.get('question_id'):q for q in questions}
    if len(by_id)!=len(questions): errors.append('DUPLICATE_QUESTION_ID')
    for q in questions:
        qid=q.get('question_id','MISSING')
        if REQUIRED-set(q):
            errors.append('MISSING_QUESTION_FIELDS:'+qid); continue
        if q['status'] not in {'KNOWN','SUPPORTED','FALSIFIED','OPEN'}:
            errors.append('INVALID_STATUS:'+qid)
        for key in ('scope','established_by_tasks','tested_paths','allowed_reopen_conditions'):
            if not isinstance(q[key],list) or not q[key] or not all(isinstance(x,str) and x for x in q[key]) or len(set(q[key]))!=len(q[key]):
                errors.append('INVALID_LIST:'+qid+':'+key)
        if not set(q['allowed_reopen_conditions']).issubset(CONDITIONS):
            errors.append('INVALID_REOPEN_CONDITIONS:'+qid)
        if not set(q['rejected_repairs']).issubset(q['tested_paths']):
            errors.append('REJECTED_PATH_NOT_REGISTERED:'+qid)
        taxonomy=q.get('rejection_taxonomy')
        if taxonomy is not None:
            if (not isinstance(taxonomy,dict) or set(taxonomy)!=set(q['rejected_repairs'])
                or any(value not in REJECTION_CLASSES for value in taxonomy.values())):
                errors.append('INVALID_REJECTION_TAXONOMY:'+qid)
        if set(q['path_dispositions'])!=set(q['tested_paths']) or any(v not in {'TESTED_SUPPORTED','TESTED_MIXED','REJECTED'} for v in q['path_dispositions'].values()):
            errors.append('INVALID_PATH_HISTORY:'+qid)
        if not re.fullmatch('[a-f0-9]{40}',q['last_verified_main_sha']):
            errors.append('INVALID_MAIN_SHA:'+qid)
        errors.extend(evidence_errors(q,root))
    for old in (previous or {}).get('questions',[]):
        qid=old['question_id']; new=by_id.get(qid)
        if new is None:
            errors.append('DELETED_DURABLE_QUESTION:'+qid); continue
        old_taxonomy=old.get('rejection_taxonomy',{})
        new_taxonomy=new.get('rejection_taxonomy',{})
        if any(new_taxonomy.get(path)!=classification for path,classification in old_taxonomy.items()):
            errors.append('REJECTION_TAXONOMY_REGRESSION:'+qid)
        changed=any(new.get(k)!=old.get(k) for k in PROTECTED)
        if changed and not allowed_revision(new,old,root):
            errors.append('UNSUPPORTED_CONCLUSION_CHANGE:'+qid)
    if manifest is not None:
        if contract is None or any(manifest.get(k)!=contract.get(k) or not manifest.get(k) for k in ('task_id','mainline_job','status')):
            errors.append('TERMINAL_CONTRACT_IDENTITY_MISMATCH')
        if manifest.get('registry_sha256')!=registry_digest(registry): errors.append('STALE_REGISTRY_BINDING')
        if (contract or {}).get('research_knowledge_required'):
            review=manifest.get('semantic_review',{})
            report=(contract or {}).get('terminal_evidence')
            valid_paths=all(isinstance(p,str) and bool(p.strip()) and not Path(p).is_absolute()
                and (root/p).resolve().is_relative_to(root.resolve())
                for p in (report,review.get('review_record_path')))
            valid_hashes=all(isinstance(v,str) and re.fullmatch('[a-f0-9]{64}',v)
                for v in (review.get('report_sha256'),review.get('review_record_sha256')))
            if not valid_paths or not valid_hashes or report==review.get('review_record_path'):
                errors.append('INVALID_SEMANTIC_REVIEW_BINDINGS')
            if not report or review.get('report_path')!=report:
                errors.append('SEMANTIC_REVIEW_REPORT_IDENTITY_MISMATCH')
            binding={'question_id':'SEMANTIC_REVIEW','hash_mode':'UTF8_LF',
                     'evidence_pointers':[p for p in (report,review.get('review_record_path')) if isinstance(p,str)],
                     'evidence_hashes':{k:v for k,v in ((report,review.get('report_sha256')),
                        (review.get('review_record_path'),review.get('review_record_sha256'))) if isinstance(k,str)}}
            errors.extend(evidence_errors(binding,root))
            try:
                record=json.loads((root/review['review_record_path']).read_text(encoding='utf-8'))
                reviewers=record.get('independent_reviewers')
                reviewers_valid=(isinstance(reviewers,list) and len(reviewers)>=2 and
                    all(isinstance(r,str) and r.strip() for r in reviewers) and len(set(reviewers))==len(reviewers))
                if (record.get('status')!='PASS' or record.get('unresolved_findings')!=[] or
                    record.get('task_id')!=contract['task_id'] or
                    record.get('report_sha256')!=review.get('report_sha256') or
                    record.get('registry_sha256')!=registry_digest(registry) or
                    not reviewers_valid):
                    errors.append('SEMANTIC_REVIEW_NOT_ACCEPTED')
            except (OSError,KeyError,TypeError,ValueError):errors.append('SEMANTIC_REVIEW_MISSING')
        claims=manifest.get('inherited_conclusions')
        if not isinstance(claims,list): return errors+['MISSING_INHERITANCE_BATON']
        inherited={q.get('question_id'):q for q in claims}
        if len(inherited)!=len(claims): errors.append('DUPLICATE_INHERITED_CONCLUSION')
        for qid,q in by_id.items():
            if manifest.get('mainline_job') not in q['scope']: continue
            claim=inherited.get(qid)
            if claim is None:
                errors.append('MISSING_INHERITED_CONCLUSION:'+qid); continue
            if any(claim.get(k)!=q[k] for k in ('status','canonical_conclusion')):
                errors.append('CONTRADICTORY_TERMINAL_CONCLUSION:'+qid)
        paths=manifest.get('path_claims')
        if not isinstance(paths,list): return errors+['MISSING_PATH_CLAIMS']
        seen=set()
        for claim in paths:
            qid=claim.get('question_id'); q=by_id.get(qid)
            if q is None:
                errors.append('UNKNOWN_PATH_QUESTION:'+str(qid)); continue
            pid=claim.get('path_id');pair=(qid,pid)
            if pair in seen: errors.append('DUPLICATE_PATH_CLAIM:'+str(pid))
            seen.add(pair)
            if pid not in q['tested_paths']: errors.append('UNKNOWN_PATH_ID:'+str(pid))
            if claim.get('status') not in {'FALSIFIED','REJECTED','REJECTED_IN_ORIGINAL_SCOPE','TESTED_SUPPORTED','TESTED_MIXED','REUSED','SUPERSEDED_WITH_EVIDENCE'}:
                errors.append('DENIED_TESTED_PATH:'+qid+':'+str(pid))
            historical=q['path_dispositions'].get(pid)
            compatible=({'REJECTED','FALSIFIED','REJECTED_IN_ORIGINAL_SCOPE'} if historical=='REJECTED' else {historical,'REUSED'})
            if claim.get('status') not in compatible:
                errors.append('UNRECONCILED_PATH_DISPOSITION:'+qid+':'+str(pid))
            if claim.get('path_id') in q['rejected_repairs'] and claim.get('status') not in {'FALSIFIED','REJECTED','REJECTED_IN_ORIGINAL_SCOPE'}:
                if not allowed_revision({**q,**claim},q,root):
                    errors.append('RESURRECTED_REJECTED_PATH:'+qid+':'+claim['path_id'])
        for qid,q in by_id.items():
            if (contract or manifest).get('mainline_job') in q['scope']:
                for pid in q['tested_paths']:
                    if (qid,pid) not in seen: errors.append('MISSING_APPLICABLE_PATH:'+qid+':'+pid)
    return errors


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,default=Path('.'))
    parser.add_argument('--manifest',type=Path)
    parser.add_argument('--base',default=os.environ.get('CI_AUDIT_BASE') or 'HEAD')
    args=parser.parse_args(); root=args.repo.resolve()
    try:
        registry=json.loads((root/REGISTRY).read_text(encoding='utf-8'))
        prior=subprocess.run(['git','show',args.base+':'+REGISTRY],cwd=root,text=True,capture_output=True)
        previous=json.loads(prior.stdout) if prior.returncode==0 else None
        # A shallow clone must not silently disable the previous-revision check.
        base_check=subprocess.run(['git','rev-parse','--verify',args.base],cwd=root,capture_output=True)
        if base_check.returncode: raise ValueError('BASE_REVISION_UNAVAILABLE')
        contract=json.loads((root/'CENTRAL/ACTIVE_JOB_CONTRACT.json').read_text(encoding='utf-8'))
        manifest_path=args.manifest
        if manifest_path is None and contract.get('status') in {'COMPLETE','BLOCKED','FAILED'}:
            relative=contract.get('terminal_manifest')
            if not relative: raise ValueError('TERMINAL_KNOWLEDGE_MANIFEST_MISSING')
            manifest_path=root/relative
        manifest=json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path else None
        violations=audit(registry,root,previous=previous,manifest=manifest,contract=contract)
    except (OSError,ValueError,KeyError,TypeError) as error:
        violations=[str(error)]
    print(json.dumps({'status':'FAIL' if violations else 'PASS','violations':violations}))
    return 2 if violations else 0


if __name__=='__main__':
    raise SystemExit(main())
