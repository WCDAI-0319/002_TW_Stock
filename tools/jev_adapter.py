"""Environment-only TypeSafe Choice adapter; no dotenv loading or secret logging.

Contract verified against https://docs.typesafe.ai/api and /models on 2026-09-27.
Jev is advisory only; deterministic authority remains outside this adapter.
"""
from __future__ import annotations
import json
import math
import os
import re
import time
import urllib.error
import urllib.request
from typing import Mapping

ENDPOINT='https://api.typesafe.ai/v1/systemone'
MODEL='jev-1.13.0'


class JevUnavailable(RuntimeError):
    """Safe, non-secret failure class for checkpoint evidence."""


def _http(request):
    try:
        with urllib.request.urlopen(request,timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise JevUnavailable('HTTP_'+str(error.code)) from None
    except (urllib.error.URLError, TimeoutError, OSError):
        raise JevUnavailable('SERVICE_UNAVAILABLE') from None


def _check_minimized(value):
    if isinstance(value,dict):
        for key,item in value.items():
            if re.search(r'api[_-]?key|authorization|password|secret|credential',str(key),re.I):
                raise ValueError('sensitive input field')
            _check_minimized(item)
    elif isinstance(value,list):
        for item in value: _check_minimized(item)


class JevAdapter:
    def __init__(self,*,environment: Mapping[str,str]|None=None,transport=None):
        self.environment=os.environ if environment is None else environment
        self.transport=transport or _http

    def __call__(self,payload):
        key=self.environment.get('TYPESAFE_API_KEY') or self.environment.get('JEV_API_KEY')
        if not key: raise JevUnavailable('CREDENTIALS_UNAVAILABLE')
        scope=payload.get('input_scope',{})
        if not isinstance(scope,dict): raise ValueError('typed input_scope must be an object')
        choices=scope.get('choices')
        if not isinstance(choices,dict) or not 2<=len(choices)<=254:
            raise ValueError('named dynamic choices required')
        choices={**choices,'NEED_MORE_EVIDENCE':'Insufficient evidence to rank a lawful next action.'}
        state={k:payload[k] for k in ('checkpoint','decision_class','risk_level','input_scope','deterministic_facts') if k in payload}
        _check_minimized(state)
        question=scope.get('question','Which declared lawful advisory option best fits the compact evidence?')
        body={'model':MODEL,'state':state,'questions':{'decision':{'type':'choice',
              'instructions':{'question':question,'authority':'Typed bounded choice only. Caller must independently verify delegated class, preauthorization, deterministic guards and backup before acting. Never certify PIT, promote, cross Jobs, or delete unique evidence.'},
              'criteria':choices}}}
        encoded=json.dumps(body,ensure_ascii=False).encode('utf-8')
        if len(encoded)>24000: raise ValueError('minimized payload exceeds 24000 bytes')
        if key.encode('utf-8') in encoded: raise ValueError('sensitive value in input')
        request=urllib.request.Request(ENDPOINT,data=encoded,method='POST',
                    headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
        started=time.monotonic()
        response=self.transport(request)
        elapsed=round((time.monotonic()-started)*1000,2)
        try:
            answer=response['answers']['decision']; probs=answer['probabilities']
            confidence=answer['confidence']; choice=answer['choice']
            valid=(response['model']==MODEL and answer['type']=='choice' and choice in choices
                   and set(probs)==set(choices) and isinstance(confidence,(int,float))
                   and not isinstance(confidence,bool) and math.isfinite(confidence) and 0<=confidence<=1
                   and all(isinstance(p,(int,float)) and not isinstance(p,bool) and math.isfinite(p) and 0<=p<=1 for p in probs.values())
                   and math.isclose(sum(probs.values()),1.0,abs_tol=0.02)
                   and probs[choice]>=max(probs.values())-1e-8)
        except (KeyError,TypeError,ValueError):
            valid=False
        if not valid: raise ValueError('invalid typed choice schema')
        return {'result':{'choice':choice,'probabilities':probs,
                          'ranked_choices':sorted(probs,key=probs.get,reverse=True)},
                'confidence':confidence,'material_effect':False,
                'service_metadata':{'model':response['model'],'latency_ms':elapsed,
                                    'status':'SUCCESS','secrets_sent_in_payload':'NO',
                                    'authentication':'ENVIRONMENT_BEARER_HEADER_ONLY'}}


def resolve_adviser():
    if os.environ.get('TYPESAFE_API_KEY') or os.environ.get('JEV_API_KEY'):
        return JevAdapter()
    return None
