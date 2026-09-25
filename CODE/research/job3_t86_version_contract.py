"""Observed-vintage T86 normalization and timing; no strategy consumers."""
from datetime import date, datetime, timedelta, timezone
import re
import gzip
import hashlib
import json
import os
from http.client import HTTPException
from pathlib import Path
from uuid import uuid4
from urllib.request import Request, urlopen

from CODE.research.capture_job3_t86_forward import source_url

TAIPEI = timezone(timedelta(hours=8))
FIELDS = ['Security Code'] + ['Total Buy', 'Total Sell', 'Difference'] * 3 + ['Dealers Difference'] + ['Total Buy', 'Total Sell', 'Difference'] * 2 + ['Total Difference']
GROUPS = [(1, 3, 'Foreign Investors include Mainland Area Investors (Foreign Dealers excluded)'), (4, 3, 'Foreign Dealers'), (7, 3, 'Securities Investment Trust Companies'), (10, 1, 'Dealers Difference'), (11, 3, 'Dealers (Proprietary)'), (14, 3, 'Dealers (Hedge)')]
LEGACY_FIELDS = ['Security Code', 'Foreign Dealers Total Buy', 'Foreign Dealers Total Sell', 'Foreign Dealers Difference', 'Securities Investment Trust Companies Total Buy', 'Securities Investment Trust Companies Total Sell', 'Securities Investment Trust Companies Difference', 'Dealers Difference'] + ['Total Buy', 'Total Sell', 'Difference'] * 2 + ['Total Difference']
LEGACY_GROUPS = [{'start':10,'span':1,'title':'Dealers Difference'}, {'start':11,'span':3,'title':'Dealers (Proprietary)'}, {'start':14,'span':3,'title':'Dealers (Hedge)'}, {'start':17,'span':1,'title':''}]


def validate_report_metadata(document, report_date):
    expected = date.fromisoformat(report_date).strftime('%Y%m%d')
    if not isinstance(document, dict) or document.get('stat') != 'OK' or document.get('date') != expected:
        raise ValueError('wrong date or unpopulated report')
    if document.get('hints') != '(Share)' or document.get('selectType') != 'ALL':
        raise ValueError('source units or scope mismatch')
    rows = document.get('data')
    if not isinstance(rows, list) or type(document.get('total')) is not int or document['total'] != len(rows):
        raise ValueError('reported total does not match complete table')


def normalize(document, report_date):
    """Exact known English schema, integer shares, all codes, no universe filter."""
    validate_report_metadata(document, report_date)
    if document.get('fields') != FIELDS:
        raise ValueError('unknown schema')
    raw_groups = document.get('groups')
    if not isinstance(raw_groups, list) or not all(isinstance(g, dict) for g in raw_groups):
        raise ValueError('malformed groups')
    groups = {(g.get('start'), g.get('span'), g.get('title')) for g in raw_groups}
    if not set(GROUPS) <= groups or not groups <= set(GROUPS) | {(0, 1, ''), (17, 1, '')} or len(groups) != len(raw_groups):
        raise ValueError('unknown group semantics')
    return normalize_rows(document.get('data'), 18, (1,4,7,11,14), (3,9,10,17), (13,16))


def normalize_rows(rows, width, buy_starts, nets, dealer_parts):
    if not isinstance(rows, list) or not rows:
        raise ValueError('empty data')
    result, seen = [], set()
    for row in rows:
        if not isinstance(row, list) or len(row) != width:
            raise ValueError('ragged row')
        if not isinstance(row[0], str):
            raise ValueError('security code must preserve source text and leading zeroes')
        code = row[0].strip()
        if not re.fullmatch(r'[0-9A-Za-z]+', code) or code in seen:
            raise ValueError('invalid or duplicate code')
        seen.add(code)
        values = []
        for item in row[1:]:
            text = str(item).strip()
            if not re.fullmatch(r'-?(?:\d+|\d{1,3}(?:,\d{3})+)', text):
                raise ValueError('not integer shares')
            values.append(int(text.replace(',', '')))
        v = [code] + values
        for start in buy_starts:
            if v[start] < 0 or v[start+1] < 0 or v[start] - v[start+1] != v[start+2]:
                raise ValueError('buy/sell/net mismatch')
        foreign, trust, dealer, total = (v[i] for i in nets)
        if dealer != sum(v[i] for i in dealer_parts) or total != foreign + trust + dealer:
            raise ValueError('institution total mismatch')
        result.append(dict(security_code=code, foreign_net=foreign, trust_net=trust, dealer_net=dealer, total_net=total))
    return sorted(result, key=lambda row: row['security_code'])


def normalize_historical(document, report_date):
    """Isolated reconstruction mapping; never merge legacy foreign meaning silently."""
    if not '2017-01-01' <= report_date <= '2025-12-31':
        raise ValueError('historical range must be 2017-2025')
    if isinstance(document, dict) and document.get('fields') == LEGACY_FIELDS:
        validate_report_metadata(document, report_date)
        # This exact malformed English group signature is independently reconciled
        # with the native Chinese 2017-01-03 labels. Never use it for forward use.
        if document.get('groups') != LEGACY_GROUPS:
            raise ValueError('unknown legacy groups')
        rows = normalize_rows(document.get('data'), 15, (1,4,8,11), (3,6,7,14), (10,13))
        for row in rows:
            row['foreign_net_native'] = row['foreign_net']
            row['foreign_net'] = None
        return rows, 'LEGACY_FOREIGN_UNSPLIT'
    rows = normalize(document, report_date)
    for row in rows:
        row['foreign_net_native'] = row['foreign_net']
    return rows, 'FOREIGN_EXCLUDING_FOREIGN_DEALERS'


def aware_time(value):
    result = datetime.fromisoformat(value)
    if result.utcoffset() is None:
        raise ValueError('timezone required')
    return result


def admissible_at(report_date, validated_at, decision_at):
    """A caller supplies its actual session cutoff; never infer trading days."""
    completed, cutoff = aware_time(validated_at), aware_time(decision_at)
    return cutoff >= completed and cutoff.astimezone(TAIPEI).date() > date.fromisoformat(report_date)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()


def retain(payload, report_date, root, started_at, completed_at, headers, *, clock=lambda: datetime.now(timezone.utc), target=None):
    """Retain raw first; acceptance follows durable bytes plus normalization."""
    started, completed = aware_time(started_at), aware_time(completed_at)
    if completed < started:
        raise ValueError('clock regressed')
    if target is None:
        target = Path(root) / report_date / uuid4().hex
        target.mkdir(parents=True, exist_ok=False)
    raw = target / 'payload.json.gz'
    compressed = gzip.compress(payload, mtime=0)
    with raw.open('xb') as handle:
        handle.write(compressed)
        handle.flush()
        os.fsync(handle.fileno())
    evidence = dict(report_date=report_date, source_url=source_url(report_date), started_at=started_at,
                    completed_at=completed_at, http_status=200, headers=headers, raw_path=raw.as_posix(),
                    raw_sha256=digest(payload), compressed_sha256=digest(compressed), payload_bytes=len(payload),
                    units='integer shares', state='QUARANTINED', row_count=0)
    try:
        document = json.loads(payload.decode('utf-8-sig'))
        rows = normalize(document, report_date)
        evidence.update(state='VALID', row_count=len(rows), normalized_sha256=digest(canonical(rows)),
                        schema_sha256=digest(canonical({'fields':document['fields'], 'groups':document['groups']})))
    except (ValueError, TypeError, KeyError) as exc:
        evidence['reason'] = str(exc)
    validated = clock()
    if validated.utcoffset() is None or validated < completed:
        evidence.update(state='QUARANTINED', reason='invalid validation clock')
    evidence['validated_at'] = validated.isoformat()
    with (target / 'receipt.json').open('x', encoding='utf-8') as handle:
        json.dump(evidence, handle, indent=2, sort_keys=True)
        handle.flush()
        os.fsync(handle.fileno())
    return evidence


def capture_version(report_date, root):
    start = datetime.now(timezone.utc).isoformat()
    target = Path(root) / report_date / uuid4().hex
    target.mkdir(parents=True, exist_ok=False)
    with (target / 'attempt.json').open('x', encoding='utf-8') as handle:
        json.dump(dict(report_date=report_date, source_url=source_url(report_date), started_at=start), handle)
        handle.flush()
        os.fsync(handle.fileno())
    request = Request(source_url(report_date), headers={'User-Agent':'TW-Stock-T86-source-audit/1.0'})
    try:
        with urlopen(request, timeout=30) as response:
            payload = response.read()
            complete = datetime.now(timezone.utc).isoformat()
            if response.status != 200:
                raise ValueError(f'HTTP {response.status}')
            headers = {key:response.headers.get(key) for key in ('Date','Content-Type','ETag','Last-Modified','Cache-Control','Age')}
    except (OSError, ValueError, HTTPException) as exc:
        complete = datetime.now(timezone.utc).isoformat()
        evidence = dict(report_date=report_date, source_url=source_url(report_date), started_at=start,
                        completed_at=complete, validated_at=complete, state='QUARANTINED',
                        row_count=0, reason=type(exc).__name__, http_status=getattr(exc, 'code', None))
        partial = getattr(exc, 'partial', b'')
        if partial:
            with (target / 'partial_body.bin').open('xb') as handle:
                handle.write(partial)
            evidence['partial_body_sha256'] = digest(partial)
        response_headers = getattr(exc, 'headers', {}) or {}
        evidence['headers'] = {key:response_headers.get(key) for key in ('Date','Location','Retry-After','Content-Type')}
        with (target / 'receipt.json').open('x', encoding='utf-8') as handle:
            json.dump(evidence, handle, indent=2, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        return evidence
    return retain(payload, report_date, root, start, complete, headers, target=target)


def replay(receipt):
    data = Path(receipt['raw_path']).read_bytes()
    if digest(data) != receipt['compressed_sha256']:
        raise ValueError('compressed hash mismatch')
    payload = gzip.decompress(data)
    if digest(payload) != receipt['raw_sha256']:
        raise ValueError('raw hash mismatch')
    document = json.loads(payload.decode('utf-8-sig'))
    result = normalize(document, receipt['report_date'])
    if len(result) != receipt['row_count'] or digest(canonical({'fields':document['fields'], 'groups':document['groups']})) != receipt['schema_sha256']:
        raise ValueError('schema or row count mismatch')
    if digest(canonical(result)) != receipt['normalized_sha256']:
        raise ValueError('normalization hash mismatch')
    return result


def select_version(receipts, decision_at):
    """One report date only; any observed revision/invalid recapture blocks new use."""
    cutoff = aware_time(decision_at)
    for r in receipts:
        if r['source_url'] != source_url(r['report_date']):
            raise ValueError('source mismatch')
        if not aware_time(r['started_at']) <= aware_time(r['completed_at']) <= aware_time(r['validated_at']):
            raise ValueError('receipt clock ordering')
    observed = [r for r in receipts if aware_time(r['validated_at']) <= cutoff]
    if len({r['report_date'] for r in observed}) > 1:
        raise ValueError('mixed report dates')
    valid = [r for r in observed if r['state'] == 'VALID']
    if not valid:
        return None
    selected = min(valid, key=lambda r:aware_time(r['validated_at']))
    observed = [r for r in observed if aware_time(r['validated_at']) >= aware_time(selected['validated_at'])]
    if any(r['state'] != 'VALID' for r in observed):
        return None
    if len({r['raw_sha256'] for r in observed}) != 1:
        return None
    if not admissible_at(selected['report_date'], selected['validated_at'], decision_at):
        return None
    replay(selected)
    return selected


def select_from_store(root, report_date, decision_at):
    """Production boundary: all receipts for the explicitly requested date, never fallback."""
    date.fromisoformat(report_date)
    versions = [p for p in (Path(root) / report_date).glob('*') if p.is_dir()]
    if any(not (p / 'receipt.json').is_file() for p in versions):
        raise ValueError('incomplete capture blocks selection')
    receipts = [json.loads((p / 'receipt.json').read_text(encoding='utf-8')) for p in sorted(versions)]
    if any(r['report_date'] != report_date for r in receipts):
        raise ValueError('store report date mismatch')
    return select_version(receipts, decision_at)
