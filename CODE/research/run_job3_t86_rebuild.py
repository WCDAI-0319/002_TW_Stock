"""Bounded source-only T86 gate and historical acquisition; never strategy work."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import gzip
import io
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from threading import Lock, Event

from CODE.research.job3_t86_version_contract import capture_version, canonical, digest, replay, select_from_store, normalize_historical, aware_time, source_url

TASK = 'JOB3-T86-TIMING-REVISION-HISTORICAL-REBUILD-20260925'
OUT = Path('DATA/derived/job3_t86_rebuild_20260925')
RAW = Path('DATA/raw/job3_t86_rebuild_20260925')
CLEANED = Path('DATA/cleaned/job3_t86_rebuild_20260925')
CALENDAR = Path('DATA/derived/job2_block_c/d5_materialization_20260920/d5_source_provenance.csv')
CALENDAR_HASH = '6ba3ba4f0c7448eb341e79be23c1a88ffba3db346e4097345a240b6f58ebad2f'


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True).encode('utf-8') + b'\n')


def forward():
    root = RAW / 'forward'
    # Source certification only. Never emit the source's numeric values.
    for day in ('2026-09-24', '2026-09-25'):
        capture_version(day, root)
    receipts = [json.loads(p.read_text()) for p in sorted(root.glob('*/*/receipt.json'))]
    cutoff = datetime.now(timezone.utc).isoformat()
    accepted = select_from_store(root, '2026-09-24', cutoff)
    if accepted is None:
        raise ValueError('forward repeated date not admissible')
    if select_from_store(root, '2026-09-25', cutoff) is not None:
        raise ValueError('same-day guard failed')
    checks = []
    for receipt in receipts:
        if receipt['state'] == 'VALID':
            rows = replay(receipt)
            checks.append(dict(raw_sha256=receipt['raw_sha256'], normalized_sha256=digest(canonical(rows)), row_count=len(rows), replay_match=True))
    evidence = dict(task_id=TASK, forward_status='FORWARD_PIT_CERTIFIABLE', scope='OBSERVED_VERSION_ONLY',
                    certified_at=cutoff, uses_2026_strategy_outcomes=False, observations=receipts, replay=checks,
                    earliest_use='Actual completed durable capture and validation; cutoff must also be on a later Taipei calendar date than report date and belong to a caller-supplied real trading session.',
                    revision_rule='First valid observed version only; later changed raw hash or failed recapture blocks new decisions; old decisions remain pinned. Full report-date receipt inventory required.',
                    fixed_publication_time_proven=False, no_revision_warranty=False, historical_timing_proven=False,
                    source_contract='DATA/T86_OBSERVED_VERSION_CONTRACT.md',
                    documentation='DATA/derived/job3_t86_rebuild_20260925/official_documentation_findings.md')
    write_json(OUT / 'forward_gate.json', evidence)
    print(json.dumps({k:v for k,v in evidence.items() if k not in ('observations','replay')}), flush=True)


def calendar_dates():
    if digest(CALENDAR.read_bytes()) != CALENDAR_HASH:
        raise ValueError('calendar provenance hash changed')
    with CALENDAR.open(encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.DictReader(handle))
    dates = sorted({r['date'] for r in rows})
    if len(dates) != len(rows) or any(not '2017-01-01' <= d <= '2025-12-31' for d in dates):
        raise ValueError('calendar duplicate or out of range')
    if any(r['date'] != r['returned_date'] or not r['source_url'].startswith('https://www.twse.com.tw/') for r in rows):
        raise ValueError('calendar source/date mismatch')
    return dates


def historical(workers=1, retry_failed=False, request_interval=3.5):
    gate = json.loads((OUT / 'forward_gate.json').read_text())
    if gate['task_id'] != TASK or gate['forward_status'] != 'FORWARD_PIT_CERTIFIABLE':
        raise ValueError('forward gate not certified')
    dates = calendar_dates()
    root = RAW / 'historical'
    throttle = Lock()
    next_request = [0.0]
    circuit = Event()
    failures = [0]
    def acquire(day):
        existing = [json.loads(p.read_text()) for p in (root / day).glob('*/receipt.json')]
        valid = [r for r in existing if r['state'] == 'VALID']
        if valid:
            chosen = min(valid, key=lambda r:r['validated_at'])
            replay(chosen)
            return chosen
        populated = [r for r in existing if 'raw_path' in r]
        if populated:
            chosen = min(populated, key=lambda r:r['validated_at'])
            compressed = Path(chosen['raw_path']).read_bytes()
            if digest(compressed) != chosen['compressed_sha256'] or digest(gzip.decompress(compressed)) != chosen['raw_sha256']:
                raise ValueError('retained raw integrity failure')
            return chosen
        if len(existing) >= 2 and not retry_failed:
            return max(existing, key=lambda r:r['validated_at'])
        receipt = max(existing, key=lambda r:r['validated_at']) if existing else None
        for attempt in range(2):
            with throttle:
                if circuit.is_set():
                    return receipt or dict(report_date=day, state='NOT_ATTEMPTED_SERVICE_UNAVAILABLE', reason='Source circuit open after three transport failures', row_count=0)
                time.sleep(max(0, next_request[0] - time.monotonic()))
                next_request[0] = time.monotonic() + request_interval
            receipt = capture_version(day, root)
            with throttle:
                if receipt.get('http_status') in (None, 307, 308, 403, 429):
                    failures[0] += 1
                    if failures[0] >= 3:
                        circuit.set()
                else:
                    failures[0] = 0
            if receipt['state'] == 'VALID' or receipt.get('http_status') == 200:
                break
            time.sleep(2)
        time.sleep(0.4)
        return receipt
    manifest = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for index, receipt in enumerate(pool.map(acquire, dates), 1):
            manifest.append(receipt)
            if index % 50 == 0 or index == len(dates):
                write_json(OUT / 'historical_capture_manifest.json', dict(task_id=TASK, expected_dates=len(dates), processed=len(manifest), calendar_path=CALENDAR.as_posix(), calendar_sha256=CALENDAR_HASH, receipts=manifest))
                print(json.dumps(dict(processed=index, expected=len(dates), raw_retained=sum('raw_path' in r for r in manifest), capture_schema_valid=sum(r['state']=='VALID' for r in manifest), last_date=receipt['report_date'])), flush=True)
    validate_history(manifest, dates)


def reconstructed_earliest_use(day, dates):
    """Policy reconstruction assumption, not an observed publication timestamp."""
    if dates != sorted(set(dates)) or day not in dates:
        raise ValueError('unknown report session or invalid calendar')
    index = dates.index(day)
    if index + 1 < len(dates):
        following = dates[index + 1]
    elif day == '2025-12-31':
        # Official holidaySchedule identifies January 2 as the first 2026 session.
        following = '2026-01-02'
    else:
        raise ValueError('next trading session not established')
    return following + 'T09:00:00+08:00'


def validate_history(manifest, dates):
    if len(manifest) != len(dates) or sorted(r['report_date'] for r in manifest) != dates:
        raise ValueError('incomplete or duplicate-date manifest')
    assessment_path = OUT / 'historical_semantics_assessment.json'
    assessment = json.loads(assessment_path.read_text()) if assessment_path.exists() else {}
    approved = assessment.get('task_id') == TASK and assessment.get('historical_timing_and_semantics_verified') is True
    years = {str(y):dict(expected_dates=0, valid_dates=0, rows=0, foreign_net_na_rows=0, securities=set(), schema_hashes=set(), semantic_variants={}) for y in range(2017,2026)}
    for day in dates:
        years[day[:4]]['expected_dates'] += 1
    failures = []
    assessments = []
    for receipt in manifest:
        year = years[receipt['report_date'][:4]]
        try:
            if receipt['source_url'] != source_url(receipt['report_date']):
                raise ValueError('historical receipt source identity mismatch')
            if not aware_time(receipt['started_at']) <= aware_time(receipt['completed_at']) <= aware_time(receipt['validated_at']):
                raise ValueError('historical capture clock order invalid')
            compressed = Path(receipt['raw_path']).read_bytes()
            payload = gzip.decompress(compressed)
            if digest(compressed) != receipt['compressed_sha256'] or digest(payload) != receipt['raw_sha256']:
                raise ValueError('raw hash mismatch')
            rows, variant = normalize_historical(json.loads(payload.decode('utf-8-sig')), receipt['report_date'])
            repeated, repeated_variant = normalize_historical(json.loads(gzip.decompress(Path(receipt['raw_path']).read_bytes()).decode('utf-8-sig')), receipt['report_date'])
            normalized_hash = digest(canonical(rows))
            if normalized_hash != digest(canonical(repeated)) or variant != repeated_variant:
                raise ValueError('replay mismatch')
        except (ValueError, KeyError, OSError) as exc:
            failures.append(dict(date=receipt['report_date'], state=receipt['state'], reason=receipt.get('reason', str(exc))))
            continue
        earliest = reconstructed_earliest_use(receipt['report_date'], dates) if approved else None
        timing_basis = 'LOW_REVISION_NEXT_SESSION_RECONSTRUCTION_ASSUMPTION' if approved else 'UNVERIFIED'
        assessments.append(dict(date=receipt['report_date'], raw_sha256=receipt['raw_sha256'], normalized_sha256=normalized_hash, semantic_variant=variant, row_count=len(rows), replay_match=True, historical_available_at=None, reconstructed_earliest_use=earliest, timing_basis=timing_basis, acquired_validated_at=receipt['validated_at']))
        stream = io.StringIO(newline='')
        columns = ['report_date','security_code','foreign_net','foreign_net_native','trust_net','dealer_net','total_net','foreign_semantics','historical_available_at','reconstructed_earliest_use','timing_basis']
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator='\n')
        writer.writeheader()
        writer.writerows(dict(row, report_date=receipt['report_date'], foreign_semantics=variant, historical_available_at='', reconstructed_earliest_use=earliest or '', timing_basis=timing_basis) for row in rows)
        normalized_bytes = stream.getvalue().encode('utf-8')
        normalized_file = CLEANED / f"{receipt['report_date']}_{digest(normalized_bytes)[:16]}.csv.gz"
        normalized_file.parent.mkdir(parents=True, exist_ok=True)
        compressed_normalized = gzip.compress(normalized_bytes, mtime=0)
        if normalized_file.exists():
            if normalized_file.read_bytes() != compressed_normalized:
                raise ValueError('normalized artifact already exists with different bytes')
        else:
            with normalized_file.open('xb') as handle:
                handle.write(compressed_normalized)
        assessments[-1].update(normalized_path=normalized_file.as_posix(), normalized_csv_sha256=digest(normalized_bytes), normalized_gzip_sha256=digest(compressed_normalized))
        year['valid_dates'] += 1
        year['rows'] += len(rows)
        year['foreign_net_na_rows'] += sum(r['foreign_net'] is None for r in rows)
        year['securities'].update(r['security_code'] for r in rows)
        document = json.loads(payload.decode('utf-8-sig'))
        year['schema_hashes'].add(digest(canonical(dict(fields=document.get('fields'), groups=document.get('groups')))))
        year['semantic_variants'][variant] = year['semantic_variants'].get(variant, 0) + 1
    for year in years.values():
        year['unique_securities'] = len(year.pop('securities'))
        year['schema_hashes'] = sorted(year['schema_hashes'])
    status = 'HISTORICAL_VERIFIED_RECONSTRUCTION' if not failures and approved else 'HISTORICAL_FAIL'
    summary = dict(task_id=TASK, historical_status=status, years=years, gaps=failures,
                   attempted_dates=sum(r['state'] != 'NOT_ATTEMPTED_SERVICE_UNAVAILABLE' for r in manifest),
                   not_attempted_dates=sum(r['state'] == 'NOT_ATTEMPTED_SERVICE_UNAVAILABLE' for r in manifest),
                   expected_dates=len(dates), replay_valid_dates=sum(y['valid_dates'] for y in years.values()),
                   accepted_duplicate_keys=0, accepted_invalid_values=0,
                   historical_timing_rule='Reconstructed earliest use at next source-calendar session 09:00 Asia/Taipei under low-revision policy assumption; original publication remains unknown and actual acquisition clocks unchanged. No strategy use.' if approved else 'No backdating: validated_at is the present acquisition timestamp. Original-decision earliest-use remains NA; no strategy use.',
                   exact_blocker=None if status == 'HISTORICAL_VERIFIED_RECONSTRUCTION' else 'Explicit date gaps and/or unresolved source semantics; see gaps and historical_semantics_assessment.json. Missing historical live captures alone are not the blocker.',
                   security_coverage_scope='All security codes returned by T86 ALL, including non-common-stock instruments; counts are observed report coverage, not proof of a complete listing universe.',
                   outcome_filling=False, uses_2026_strategy_outcomes=False)
    write_json(OUT / 'historical_validation.json', summary)
    write_json(OUT / 'historical_normalization_manifest.json', dict(task_id=TASK, assessments=assessments))
    print(json.dumps({k:v for k,v in summary.items() if k != 'gaps'}), flush=True)


def inventory_after_outage():
    """Close acquisition inventory without pretending unrequested dates were fetched."""
    dates = calendar_dates()
    attempts = []
    manifest = []
    incomplete = []
    for day in dates:
        versions = list((RAW / 'historical' / day).glob('*'))
        receipts = []
        day_incomplete = []
        for version in versions:
            path = version / 'receipt.json'
            if not path.exists():
                incomplete.append(version.as_posix())
                day_incomplete.append(version.as_posix())
                continue
            receipts.append(json.loads(path.read_text()))
        attempts.extend(receipts)
        with_raw = [r for r in receipts if 'raw_path' in r]
        if day_incomplete:
            manifest.append(dict(report_date=day, state='INCOMPLETE_CAPTURE', row_count=0, reason='Unresolved incomplete attempt directories: ' + ', '.join(day_incomplete)))
        elif any(r.get('report_date') != day for r in receipts):
            manifest.append(dict(report_date=day, state='QUARANTINED_RECEIPT_IDENTITY', row_count=0, reason='Receipt report date differs from containing source-date directory'))
        elif len({r.get('raw_sha256') for r in with_raw}) > 1:
            manifest.append(dict(report_date=day, state='QUARANTINED_CONFLICTING_VINTAGES', row_count=0, reason='Multiple retained raw hashes for same source date; no implicit earliest/latest replacement'))
        elif with_raw:
            manifest.append(min(with_raw, key=lambda r:r['validated_at']))
        elif receipts:
            manifest.append(max(receipts, key=lambda r:r['validated_at']))
        else:
            manifest.append(dict(report_date=day, state='NOT_ATTEMPTED_SERVICE_UNAVAILABLE', row_count=0, reason='Global redirect outage confirmed on original route; official legacy route and prior successful control also failed; no bypass.'))
    write_json(OUT / 'historical_attempts.json', dict(task_id=TASK, retained_attempt_count=len(attempts), incomplete_version_directories=incomplete, attempts=attempts, limitation='Legacy pre-circuit-breaker process interruptions may have unrecorded in-flight HTTP operations; these are not reported as successful retrievals.'))
    write_json(OUT / 'historical_capture_manifest.json', dict(task_id=TASK, expected_dates=len(dates), processed=len(manifest), calendar_path=CALENDAR.as_posix(), calendar_sha256=CALENDAR_HASH, receipts=manifest))
    validate_history(manifest, dates)


def terminal_evidence():
    gate = json.loads((OUT/'forward_gate.json').read_text())
    root = RAW/'forward'
    cutoff = datetime.now(timezone.utc).isoformat()
    receipts = [json.loads(p.read_text()) for p in sorted(root.glob('*/*/receipt.json'))]
    historical_cutoff_replay = select_from_store(root, '2026-09-24', gate['certified_at']) is not None
    current_admission = select_from_store(root, '2026-09-24', cutoff) is not None
    if not historical_cutoff_replay:
        raise ValueError('forward certification cannot be replayed')
    write_json(OUT/'forward_observations.json', dict(observations=receipts, checked_at=cutoff, certification_cutoff_replay=historical_cutoff_replay, current_admission=current_admission))
    artifacts = []
    for directory in (RAW, CLEANED):
        for path in sorted(directory.rglob('*')):
            if path.is_file():
                data = path.read_bytes()
                artifacts.append(dict(path=path.as_posix(), bytes=len(data), sha256=digest(data)))
    write_json(OUT/'artifact_manifest.json', dict(task_id=TASK, storage='local ignored immutable task source/normalized artifacts; not included in a fresh Git clone', artifacts=artifacts))
    history = json.loads((OUT/'historical_validation.json').read_text())
    conclusion = 'T86_FORWARD_CERTIFIED__HISTORICAL_REBUILD_VERIFIED' if history['historical_status'] == 'HISTORICAL_VERIFIED_RECONSTRUCTION' else 'T86_FORWARD_CERTIFIED__HISTORICAL_REBUILD_FAILED'
    summary = dict(task_id=TASK, status='COMPLETE', terminal_conclusion=conclusion,
                   forward_status=gate['forward_status'], historical_status=history['historical_status'],
                   expected_dates=history['expected_dates'], attempted_dates=history['attempted_dates'],
                   normalized_dates=history['replay_valid_dates'], not_attempted_dates=history['not_attempted_dates'],
                   retained_artifact_files=len(artifacts), retained_bytes=sum(x['bytes'] for x in artifacts),
                   uses_2026_strategy_outcomes=False, current_admission=current_admission,
                   note='Completed bounded source task. Historical reconstruction is not retroactive PIT certification, model authorization, or a source availability guarantee.')
    write_json(OUT/'terminal_summary.json', summary)
    print(json.dumps(summary),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['forward','historical','validate','inventory-outage','terminal-evidence'])
    parser.add_argument('--retry-failed', action='store_true')
    args = parser.parse_args()
    if args.mode == 'forward': forward()
    elif args.mode == 'historical': historical(retry_failed=args.retry_failed)
    elif args.mode == 'inventory-outage': inventory_after_outage()
    elif args.mode == 'terminal-evidence': terminal_evidence()
    else:
        materialized = json.loads((OUT / 'historical_capture_manifest.json').read_text())
        validate_history(materialized['receipts'], calendar_dates())
