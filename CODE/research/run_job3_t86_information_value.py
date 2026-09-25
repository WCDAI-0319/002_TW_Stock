"""Reproducible bounded T86 experiment. Run build, diagnose, nav, then summarize."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.job3_t86_information_value import (
    flow_features, join_available_features, priority_rows, separation_metrics,
    date_matched_difference,
    attribute_funding,
)
from CODE.research import run_job2_block_g_portfolio_nav as nav_engine

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'DATA/derived/job3_t86_information_value_20260925'
LARGE = ROOT / 'DATA/cleaned/job3_t86_information_value_20260925'
QUARANTINE = ROOT.parent / 'TW_Stock_JOB3_RESCUE_QUARANTINE_20260925'
PREFIX = 'DATA/derived/job3_rescue_20260924/'
SOURCE_MANIFEST = ROOT / 'DATA/derived/job3_t86_rebuild_20260925/historical_normalization_manifest.json'
G_LEDGER = ROOT / 'DATA/derived/job2_block_e/allocation_candidates_20260921_v3/light_switch_015_replay/daily_g_ledger_2017_2025.csv'
KEYS = ['signal_date', 'code', 'entry_date', 'exit_date', 'selector_id', 'policy_id']
PRIMARY = {'T86_PRIORITY_ONLY_V1': 1, 'RET20_X_T86_PRIORITY_V1': 0.5}
NEIGHBOURS = {'RET20_X_T86_WEAK': 0.25, 'RET20_X_T86_STRONG': 0.75}
DEALER = {'T86_DEALER_PERSISTENCE20_V1': 1, 'RET20_X_T86_DEALER_CENTER': .5}
DEALER_NEIGHBOURS = {'RET20_X_T86_DEALER_WEAK': .25, 'RET20_X_T86_DEALER_STRONG': .75}


def digest(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, default=str, allow_nan=False) + '\n', encoding='utf-8')


def quarantined(relative):
    manifest = pd.read_csv(QUARANTINE / 'MANIFEST.csv')
    record = manifest.loc[manifest.relative_path.str.replace('\\', '/').eq(PREFIX + relative)]
    if len(record) != 1:
        raise ValueError('quarantine input not uniquely manifested: ' + relative)
    path = QUARANTINE / (PREFIX + relative)
    if path.stat().st_size != int(record.iloc[0].size_bytes) or digest(path) != record.iloc[0].sha256:
        raise ValueError('quarantine input hash mismatch: ' + relative)
    return path


def read_carrier(name):
    return pd.read_csv(quarantined(name), dtype={'code': str}, low_memory=False,
                       parse_dates=['signal_date', 'entry_date', 'exit_date'])


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    LARGE.mkdir(parents=True, exist_ok=True)
    carrier = read_carrier('ret20_priority_only_v1.csv.gz')
    diagnostic = read_carrier('r2_ret20_conviction_score.csv.gz')
    codes = set(carrier.code) | set(diagnostic.code)
    manifest = json.loads(SOURCE_MANIFEST.read_text())['assessments']
    if len(manifest) != 2194 or any(not '2017-01-01' <= r['date'] <= '2025-12-31' for r in manifest):
        raise ValueError('source calendar outside approved envelope')
    blocks = []
    for index, item in enumerate(manifest):
        path = ROOT / item['normalized_path']
        if digest(path) != item['normalized_gzip_sha256']:
            raise ValueError('source hash mismatch: ' + str(path))
        rows = pd.read_csv(path, dtype={'security_code': str}, usecols=[
            'report_date', 'security_code', 'trust_net', 'dealer_net', 'foreign_net'])
        if not rows.report_date.eq(item['date']).all():
            raise ValueError('source date mismatch')
        if item['semantic_variant'] == 'LEGACY_FOREIGN_UNSPLIT' and rows.foreign_net.notna().any():
            raise ValueError('legacy foreign must remain NA')
        blocks.append(rows.loc[rows.security_code.isin(codes)])
        if index % 250 == 0:
            print(f'verified T86 {index + 1}/{len(manifest)}', flush=True)
    features = flow_features(pd.concat(blocks, ignore_index=True), pd.to_datetime([r['date'] for r in manifest]))
    features.to_csv(LARGE / 'source_features.csv.gz', index=False, compression={'method': 'gzip', 'compresslevel': 1})
    available = {r['date']: r['reconstructed_earliest_use'] for r in manifest}
    joined = join_available_features(carrier, features, available)
    joined.to_csv(LARGE / 'joined_carrier.csv.gz', index=False, compression={'method': 'gzip', 'compresslevel': 1})
    diagnostic = join_available_features(diagnostic, features, available)
    diagnostic.to_csv(LARGE / 'diagnostic_carrier.csv.gz', index=False, compression={'method': 'gzip', 'compresslevel': 1})
    # Compare exact identities, not row numbers or annual count approximations.
    reconciliation = diagnostic[KEYS].merge(carrier[KEYS], on=KEYS, how='outer', indicator=True, validate='one_to_one')
    reconciliation['year'] = pd.to_datetime(reconciliation.signal_date).dt.year
    reconciliation.groupby(['year', '_merge'], observed=True).size().rename('identities').reset_index().to_csv(OUT / 'cohort_reconciliation.csv', index=False)
    for candidate, weight in PRIMARY.items():
        scored = priority_rows(joined, t86_weight=weight, candidate_id=candidate)
        write_candidate(carrier, scored, candidate, weight)
    save_json(OUT / 'input_manifest.json', {
        'source_manifest': str(SOURCE_MANIFEST.relative_to(ROOT)), 'source_manifest_sha256': digest(SOURCE_MANIFEST),
        'verified_selected_source_files': len(manifest), 'source_rows_filtered_to_existing_codes': sum(len(b) for b in blocks),
        'existing_strategy_codes': len(codes), 'carrier_rows': len(carrier), 'diagnostic_rows': len(diagnostic),
        'carrier_sha256': digest(quarantined('ret20_priority_only_v1.csv.gz')),
        'diagnostic_sha256': digest(quarantined('r2_ret20_conviction_score.csv.gz')),
        'g_ledger': str(G_LEDGER.relative_to(ROOT)), 'g_sha256': digest(G_LEDGER),
        'predeclaration_sha256': digest(OUT / 'PREDECLARATION.md'),
        'source_trust': 'HISTORICAL_VERIFIED_RECONSTRUCTION', 'uses_2026_outcomes': False,
        'timing': 'previous report available by signal close under reconstructed next-session 09:00 assumption',
    })


def write_candidate(original, scored, candidate, weight, flow_column='trust_strength_20'):
    changed = {'conviction_multiplier', 'm_score', 'allocation_fraction', 'sized_allocation_fraction', 'allocation_candidate_id'}
    for column in original.columns.difference(list(changed)):
        before, after = original[column].reset_index(drop=True), scored[column].reset_index(drop=True)
        if column in ('signal_date', 'entry_date', 'exit_date'):
            before, after = pd.to_datetime(before), pd.to_datetime(after)
        pd.testing.assert_series_equal(before, after, check_dtype=False)
    path = LARGE / f'{candidate}.csv.gz'
    scored.to_csv(path, index=False, compression={'method': 'gzip', 'compresslevel': 1})
    save_json(OUT / f'{candidate}.json', {'candidate_id': candidate, 't86_weight': weight, 'flow_column': flow_column,
              'input_path': str(path.relative_to(ROOT)), 'sha256': digest(path), 'rows': len(scored),
              'unchanged_nonranking_columns': original.columns.difference(list(changed)).tolist(),
              'status': 'RESEARCH_ONLY_NOT_PROMOTED', 'uses_2026_outcomes': False})


def labels(frame):
    frame = frame.copy()
    frame['year'] = pd.to_datetime(frame.signal_date).dt.year
    ranks = frame.groupby('year').realized_return.rank(method='first', pct=True)
    frame['leader_decile'] = ranks.gt(0.9)
    frame['leader_quartile'] = ranks.gt(0.75)
    return frame


def diagnose(cohort='replay', flow_column='trust_strength_20'):
    filename = 'diagnostic_carrier.csv.gz' if cohort == 'full_r2' else 'joined_carrier.csv.gz'
    frame = pd.read_csv(LARGE / filename, dtype={'code': str}, low_memory=False)
    frame = labels(frame)
    center = priority_rows(frame, t86_weight=0.5, candidate_id='diagnostic', flow_column=flow_column)
    frame['T86'] = center.t86_percentile
    frame['COMBINED'] = center.priority_percentile
    frame['RET20'] = frame.ret20_percentile
    features = ['RET20', 'T86', 'COMBINED'] + [c for c in frame if '_strength_' in c or '_persistence_' in c or '_sum_' in c]
    annual, conditional, captures, concentrations, family_conditional, paired = [], [], [], [], [], []
    for year, rows in frame.groupby('year'):
        for name in features:
            annual.append({'year': year, 'feature': name, **separation_metrics(rows[name], rows.leader_decile)})
        common = rows.loc[rows.T86.notna()]
        for name in ('RET20', 'T86', 'COMBINED'):
            paired.append({'year': year, 'feature': name, 'common_source_coverage': len(common) / len(rows),
                           **separation_metrics(common[name], common.leader_decile)})
        bucket = np.minimum((rows.ret20_percentile * 10).astype(int), 9)
        for decile, block in rows.groupby(bucket):
            conditional.append({'year': year, 'ret20_bucket': int(decile), **separation_metrics(block.T86, block.leader_decile)})
            for name in features:
                if name not in ('RET20', 'COMBINED', 'T86'):
                    family_conditional.append({'year': year, 'ret20_bucket': int(decile), 'feature': name,
                                               **separation_metrics(block[name], block.leader_decile)})
        for name in ('RET20', 'T86', 'COMBINED'):
            percentiles = rows.groupby('signal_date')[name].rank(pct=True)
            for threshold, label in ((0.9, 'leader_decile'), (0.75, 'leader_quartile')):
                selected = percentiles.gt(threshold)
                leaders = rows[label]
                leader_dates = set(rows.loc[leaders, 'signal_date'])
                controls = ~leaders & rows.signal_date.isin(leader_dates)
                captures.append({'year': year, 'score': name, 'cohort': label, 'identities': len(rows),
                                 'leaders': int(leaders.sum()), 'selected': int(selected.sum()),
                                 'capture': float((selected & leaders).sum() / leaders.sum()),
                                 'enrichment': float(leaders[selected].mean() / leaders.mean()) if selected.any() else np.nan,
                                 'leader_mean_score': float(rows.loc[leaders, name].mean()),
                                 'equal_date_leader_minus_control': date_matched_difference(rows, name, label),
                                 'same_date_nonleader_mean_score': float(rows.loc[controls, name].mean())})
            selected_rows = rows.loc[percentiles.gt(0.9)]
            for dimension in ('lane', 'code'):
                counts = selected_rows[dimension].value_counts(normalize=True)
                for value, fraction in counts.items():
                    concentrations.append({'year': year, 'score': name, 'dimension': dimension, 'value': value, 'share': fraction})
    diagnostic_out = OUT if cohort == 'replay' else OUT / ('full_r2_cohort' if cohort == 'full_r2' else cohort)
    diagnostic_out.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(annual).to_csv(diagnostic_out / 'separability.csv', index=False)
    pd.DataFrame(captures).to_csv(diagnostic_out / 'rank_capture.csv', index=False)
    pd.DataFrame(concentrations).to_csv(diagnostic_out / 'concentration.csv', index=False)
    pd.DataFrame(family_conditional).to_csv(diagnostic_out / 'family_conditional.csv', index=False)
    pd.DataFrame(paired).to_csv(diagnostic_out / 'paired_source_coverage.csv', index=False)
    conditional = pd.DataFrame(conditional)
    conditional.to_csv(diagnostic_out / 'within_ret20_deciles.csv', index=False)
    valid = conditional.dropna(subset=['auc'])
    weighted = valid.assign(weighted=valid.auc * valid.eligible).groupby('year').agg({'weighted': 'sum', 'eligible': 'sum'})
    weighted['auc'] = weighted.weighted / weighted.eligible
    weighted.to_csv(diagnostic_out / 'conditional_yearly.csv')
    pooled = float((valid.auc * valid.eligible).sum() / valid.eligible.sum())
    gate = bool(weighted.auc.gt(0.5).sum() >= len(weighted) / 2 and pooled > 0.5)
    save_json(diagnostic_out / 'incremental_gate.json', {'passes_predeclared_exploratory_gate': gate,
        'conditional_weighted_auc': pooled, 'positive_years': int(weighted.auc.gt(.5).sum()),
        'years': len(weighted), 'industry_concentration': 'UNAVAILABLE_NO_POINT_IN_TIME_TAXONOMY_IN_FROZEN_CARRIER',
        'not_statistical_significance': True, 'overlapping_identities': True})
    if gate and cohort == 'replay':
        original = read_carrier('ret20_priority_only_v1.csv.gz')
        joined = pd.read_csv(LARGE / 'joined_carrier.csv.gz', dtype={'code': str}, low_memory=False)
        neighbour_metrics = []
        for candidate, weight in NEIGHBOURS.items():
            write_candidate(original, priority_rows(joined, t86_weight=weight, candidate_id=candidate), candidate, weight)
            scored = priority_rows(frame, t86_weight=weight, candidate_id=candidate)
            for year, rows in scored.groupby('year'):
                neighbour_metrics.append({'year': year, 'candidate': candidate,
                    **separation_metrics(rows.priority_percentile, rows.leader_decile)})
        pd.DataFrame(neighbour_metrics).to_csv(OUT / 'neighbour_separability.csv', index=False)
    print(cohort, json.dumps(json.loads((diagnostic_out / 'incremental_gate.json').read_text())), flush=True)


def dealer_followup():
    diagnose('dealer_followup', 'dealer_persistence_20')
    gate = json.loads((OUT / 'dealer_followup/incremental_gate.json').read_text())
    candidates = dict(DEALER)
    if gate['passes_predeclared_exploratory_gate']:
        candidates.update(DEALER_NEIGHBOURS)
    original = read_carrier('ret20_priority_only_v1.csv.gz')
    joined = pd.read_csv(LARGE / 'joined_carrier.csv.gz', dtype={'code': str}, low_memory=False)
    for candidate, weight in candidates.items():
        scored = priority_rows(joined, t86_weight=weight, candidate_id=candidate, flow_column='dealer_persistence_20')
        write_candidate(original, scored, candidate, weight, 'dealer_persistence_20')
    save_json(OUT / 'dealer_followup/candidates.json', candidates)


def nav(candidate):
    info = json.loads((OUT / f'{candidate}.json').read_text())
    path = ROOT / info['input_path']
    if digest(path) != info['sha256']:
        raise ValueError('candidate changed after declaration')
    if digest(G_LEDGER) != 'a59c744935c51e468dc5bbbbf786321d561857646495ff8397e0f627d8c0b20d':
        raise ValueError('G source changed')
    target = LARGE / candidate
    nav_engine.run(path, G_LEDGER, nav_engine.DEFAULT_SOURCE, target)
    # The unchanged legacy engine writes a static equal-M allocation label.
    # Retain that provenance, but expose the actual research input identity.
    result_path = target / 'portfolio_nav_result.json'
    result = json.loads(result_path.read_text())
    result['legacy_engine_allocation_label'] = result['allocation_candidate']
    result['allocation_candidate'] = candidate
    result['score_definition_manifest'] = str((OUT / f'{candidate}.json').relative_to(ROOT))
    save_json(result_path, result)
    for name in ('yearly_reset_portfolio_profit_sum.csv', 'portfolio_nav_result.json'):
        destination = OUT / candidate / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes((target / name).read_bytes())
    print(candidate + ' NAV complete', flush=True)


def summarize():
    """Causal annual comparison and exact lot attribution; labels diagnostic only."""
    registry_path = ROOT / (PREFIX + 'rescue_candidate_registry_20260925.csv')
    registry = pd.read_csv(registry_path)
    incumbent = registry.loc[registry.candidate_id.eq('RET20_PRIORITY_ONLY')].copy()
    frozen_path = ROOT / 'DATA/derived/job2_block_g/final_cross_candidate_review_20260921_v1/cross_candidate_yearly_reset_matrix.csv'
    frozen = pd.read_csv(frozen_path).query("candidate_id == 'OBSERVABLE_10D'").copy()
    if len(frozen) != 9:
        raise ValueError('frozen OBS10 annual reference missing')
    frozen['candidate_id'] = 'FROZEN_EQUAL_M'
    benchmark_path = ROOT / 'DATA/derived/job3_revision/0050_total_return_20260921/0050_total_return_yearly_reset_2017_2025.csv'
    benchmark = pd.read_csv(benchmark_path).set_index('year').total_return
    candidates = dict(PRIMARY)
    if json.loads((OUT / 'incremental_gate.json').read_text())['passes_predeclared_exploratory_gate']:
        candidates.update(NEIGHBOURS)
    if (OUT / 'dealer_followup/candidates.json').exists():
        candidates.update(json.loads((OUT / 'dealer_followup/candidates.json').read_text()))
    annual = [incumbent, frozen]
    conversions, controls, cap_audits = [], [], []
    for candidate in ['RET20_PRIORITY_ONLY'] + list(candidates):
        if candidate == 'RET20_PRIORITY_ONLY':
            rows = read_carrier('ret20_priority_only_v1.csv.gz')
            rows['priority_percentile'] = rows.ret20_percentile
            event_path = quarantined('ret20_priority_only_v1_current_input_nav/executed_lot_events.csv.gz')
            nav_path = quarantined('ret20_priority_only_v1_current_input_nav/daily_mark_to_market_nav.csv.gz')
        else:
            rows = pd.read_csv(LARGE / f'{candidate}.csv.gz', dtype={'code': str}, low_memory=False)
            event_path = LARGE / candidate / 'executed_lot_events.csv.gz'
            nav_path = LARGE / candidate / 'daily_mark_to_market_nav.csv.gz'
            stats = pd.read_csv(OUT / candidate / 'yearly_reset_portfolio_profit_sum.csv')
            stats['candidate_id'] = candidate
            annual.append(stats)
        events = pd.read_csv(event_path, dtype={'code': str}, low_memory=False)
        daily = pd.read_csv(nav_path)
        funded = attribute_funding(labels(rows), events, daily)
        funded[['identity_index'] + KEYS + ['year', 'leader_decile', 'leader_quartile', 'priority_percentile',
            'initial_funded_notional', 'initial_funded_fraction', 'initial_nav_fraction', 'funded']].to_csv(
                LARGE / f'{candidate}_funding.csv.gz', index=False, compression={'method': 'gzip', 'compresslevel': 1})
        for year in range(2017, 2026):
            block = funded.loc[funded.year.eq(year)]
            total = block.initial_funded_notional.sum()
            ranked = block.groupby('signal_date').priority_percentile.rank(pct=True)
            for label in ('leader_decile', 'leader_quartile'):
                leaders = block[label]
                leader_dates = set(block.loc[leaders, 'signal_date'])
                nonleaders = ~leaders & block.signal_date.isin(leader_dates)
                for cohort, mask in ((label, leaders), (label + '_same_date_controls', nonleaders)):
                    subset = block.loc[mask]
                    conversions.append({'candidate_id': candidate, 'year': year, 'cohort': cohort,
                        'identities': len(subset), 'funded_rate': subset.funded.mean(),
                        'funded_ge_1ntd_rate': subset.initial_funded_notional.ge(1.).mean(),
                        'funded_ge_100ntd_rate': subset.initial_funded_notional.ge(100.).mean(),
                        'funded_notional': subset.initial_funded_notional.sum(),
                        'funded_notional_share': subset.initial_funded_notional.sum() / total if total else np.nan,
                        'top_decile_rank_capture': ranked[mask].gt(.9).mean(),
                        'top_quartile_rank_capture': ranked[mask].gt(.75).mean(),
                        'mean_initial_funded_fraction': subset.initial_funded_fraction.mean(),
                        'median_initial_funded_fraction': subset.initial_funded_fraction.median(),
                        'mean_initial_nav_fraction': subset.initial_nav_fraction.mean(),
                        'median_initial_nav_fraction': subset.initial_nav_fraction.median()})
                controls.append({'candidate_id': candidate, 'year': year, 'cohort': label,
                    'equal_date_priority_difference': date_matched_difference(block, 'priority_percentile', label),
                    'equal_date_funding_rate_difference': date_matched_difference(block, 'funded', label),
                    'equal_date_initial_nav_fraction_difference': date_matched_difference(block, 'initial_nav_fraction', label)})
            day = daily.loc[daily.year.eq(year)]
            caps = day.g_cap_for_open * day.opening_nav
            cap_audits.append({'candidate_id': candidate, 'year': year,
                'minimum_cash': day.cash_close.min(), 'no_leverage_cash_pass': bool(day.cash_close.ge(-1e-5).all()),
                'maximum_total_open_exposure_fraction': (day.gross_open / day.opening_nav).max(),
                'maximum_voluntary_open_cap_excess': (day.gross_open - day.locked_exposure_open - caps).max(),
                'G_invariants_pass': bool(day.open_cap_invariant.all()),
                'no_add_or_replacement': not events.event_type.isin(['I_CONFIRMED_REPEAT_ADD', 'REPLACEMENT_ENTRY']).any(),
                'per_code_rule': 'FROZEN_UNCAPPED_EQUAL_M; inherited position_cap_fraction=current_cap; aggregate code bounded by total G except separately reported locked exposure',
                'hard_10pct_initial_cap': 'NOT_PRESENT_IN_FROZEN_ENGINE; 0.10 parameter applies only add/replacement, neither enabled'})
    result = pd.concat(annual, ignore_index=True)
    result['formal_0050_return'] = result.year.map(benchmark)
    reference = incumbent.set_index('year').yearly_return
    baseline = frozen.set_index('year').yearly_return
    result['formal_0050_excess_pp'] = 100 * (result.yearly_return - result.formal_0050_return)
    result['effect_vs_ret20_pp'] = 100 * (result.yearly_return - result.year.map(reference))
    result['effect_vs_frozen_pp'] = 100 * (result.yearly_return - result.year.map(baseline))
    result['frozen_gap_closure_fraction'] = (result.yearly_return - result.year.map(baseline)) / (result.formal_0050_return - result.year.map(baseline))
    result.to_csv(OUT / 'annual_comparison.csv', index=False)
    pd.DataFrame(conversions).to_csv(OUT / 'leader_conversion.csv', index=False)
    pd.DataFrame(controls).to_csv(OUT / 'matched_controls.csv', index=False)
    pd.DataFrame(cap_audits).to_csv(OUT / 'cap_audit.csv', index=False)
    save_json(OUT / 'comparison_references.json', {str(path.relative_to(ROOT)): digest(path) for path in (registry_path, frozen_path, benchmark_path)})
    records = []
    for path in sorted(LARGE.rglob('*')):
        if path.is_file():
            records.append({'path': str(path.relative_to(ROOT)), 'bytes': path.stat().st_size, 'sha256': digest(path),
                            'disposition': 'DURABLE_LOCAL_RESEARCH_EVIDENCE_NOT_CACHE'})
    pd.DataFrame(records).to_csv(OUT / 'local_artifact_manifest.csv', index=False)
    print(result[['candidate_id', 'year', 'yearly_return', 'effect_vs_ret20_pp']].to_string(index=False), flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['build', 'diagnose', 'dealer', 'nav', 'summarize'])
    parser.add_argument('--candidate', choices=list(PRIMARY) + list(NEIGHBOURS) + list(DEALER) + list(DEALER_NEIGHBOURS))
    args = parser.parse_args()
    if args.stage == 'build':
        build()
    elif args.stage == 'diagnose':
        diagnose()
        diagnose('full_r2')
    elif args.stage == 'nav':
        nav(args.candidate)
    elif args.stage == 'summarize':
        summarize()
    elif args.stage == 'dealer':
        dealer_followup()
