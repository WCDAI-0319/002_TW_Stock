"""One bounded TypeSafe Choice call. Environment credentials never enter evidence."""
from __future__ import annotations

import json
import math
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path

try:
    from tools.jev_credentials import resolve_credentials
except ModuleNotFoundError:
    from jev_credentials import resolve_credentials

ENDPOINT = 'https://api.typesafe.ai/v1/systemone'


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.URLError('REDIRECT_REJECTED')


def _http(request, timeout):
    opener = urllib.request.build_opener(_NoRedirect())
    with opener.open(request, timeout=timeout) as response:
        return json.load(response)


def _minimized(value):
    if isinstance(value, dict):
        for key, item in value.items():
            if re.search(r'api[_-]?key|authorization|password|secret|credential', str(key), re.I):
                raise ValueError('sensitive input field')
            _minimized(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            _minimized(item)


def _probability(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and 0 <= value <= 1)


def reject_credentials(value, *, environment=None):
    """Reject every configured key before transmission, logging or task persistence."""
    environment = os.environ if environment is None else environment
    keys = [environment[name] for name in ['TYPESAFE_API_KEY', 'JEV_API_KEY']
            if environment.get(name)]
    if isinstance(value, str):
        if any(key in value for key in keys):
            raise ValueError('sensitive value in input')
    elif isinstance(value, dict):
        for name, item in value.items():
            reject_credentials(str(name), environment=environment)
            reject_credentials(item, environment=environment)
    elif isinstance(value, (tuple, list)):
        for item in value:
            reject_credentials(item, environment=environment)


class JevAdapter:
    def __init__(self, *, model, environment=None, transport=None, timeout=15,
                 max_payload_bytes=24000, repo_root=None):
        self.model = model
        self.environment = environment
        self.repo_root = Path(__file__).resolve().parents[1] if repo_root is None else Path(repo_root)
        self.transport = _http if transport is None else transport
        self.timeout = timeout
        self.max_payload_bytes = max_payload_bytes

    def check_sensitive(self, value):
        reject_credentials(value, environment=self.environment)

    def choose(self, state, choices, question):
        """Return sanitized advice or a safe unavailable/invalid reason, without retry."""
        if (not isinstance(choices, dict) or not 2 <= len(choices) <= 255
                or not all(isinstance(k, str) and k and isinstance(v, str) for k, v in choices.items())
                or not isinstance(question, str) or not question.strip()):
            raise ValueError('named choices and question required')
        _minimized({'state': state, 'choices': choices})
        body = {'model': self.model, 'state': state, 'questions': {'runtime': {
            'type': 'choice',
            'instructions': {
                'question': question,
                'boundary': 'Select one declared runtime option from compact task evidence. '
                            'This is advice only; do not change task scope or permissions.'},
            'criteria': choices}}}
        reject_credentials(body, environment=self.environment)
        try:
            encoded = json.dumps(body, ensure_ascii=False, allow_nan=False).encode('utf-8')
        except (TypeError, ValueError):
            raise ValueError('input must be finite JSON') from None
        if len(encoded) > self.max_payload_bytes:
            raise ValueError('minimized payload too large')
        credential_source = 'process'
        credentials = self.environment
        if credentials is None:
            credentials, reason, credential_source = resolve_credentials(repo_root=self.repo_root)
            if reason:
                return {'status': 'unavailable', 'reason': reason}
        reject_credentials(body, environment=credentials)
        key = credentials.get('TYPESAFE_API_KEY') or credentials.get('JEV_API_KEY')
        if not key:
            return {'status': 'unavailable', 'reason': 'CREDENTIALS_UNAVAILABLE'}
        request = urllib.request.Request(ENDPOINT, data=encoded, method='POST', headers={
            'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'})
        started = time.monotonic()
        try:
            response = self.transport(request, self.timeout)
        except urllib.error.HTTPError as error:
            return {'status': 'unavailable', 'reason': 'HTTP_' + str(error.code)}
        except Exception:
            return {'status': 'unavailable', 'reason': 'SERVICE_UNAVAILABLE'}
        try:
            answer = response['answers']['runtime']
            probabilities = answer['probabilities']
            choice, confidence = answer['choice'], answer['confidence']
            usage = response['usage']
            valid = (response['model'] == self.model and answer['type'] == 'choice'
                     and choice in choices and isinstance(probabilities, dict)
                     and set(probabilities) == set(choices) and _probability(confidence)
                     and all(_probability(p) for p in probabilities.values())
                     and math.isclose(sum(probabilities.values()), 1, abs_tol=.00001)
                     and probabilities[choice] >= max(probabilities.values()) - 1e-10
                     and all(isinstance(usage[n], int) and not isinstance(usage[n], bool)
                             and usage[n] >= 0 for n in ['input_tokens', 'output_tokens']))
        except (KeyError, TypeError, ValueError, AttributeError):
            valid = False
        if not valid:
            return {'status': 'invalid', 'reason': 'INVALID_TYPED_RESPONSE'}
        return {'status': 'success', 'choice': choice, 'confidence': confidence,
                'credential_source': credential_source,
                'probabilities': dict(probabilities), 'model': self.model,
                'usage': {n: usage[n] for n in ['input_tokens', 'output_tokens']},
                'latency_ms': round((time.monotonic() - started) * 1000, 2)}
