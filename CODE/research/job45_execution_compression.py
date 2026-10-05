"""Decision-time routine execution policies over the unchanged native V5 chain.

Original proposals pass the existing pure quantity validator before compression.
Native Exit runs in the original chain, before this seam. A zero-band G fallback
disables compression. Policy history commits once after the entire step succeeds.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math

from CODE.research import job4_rotation_replay as replay
from CODE.research.job4_rotation_execution import rebalance_wallet as native_rebalance, wallet_value
from CODE.research.job4_rotation_feasible_band import FeasibleBandChain

ROUTINE = {'ADD', 'RANK_DEMOTION_REDUCE'}
PROTECTED = {'EXIT', 'G_REDUCTION'}
OPTIONS = {'name', 'minimum_delta_bps', 'cooldown_sessions', 'routine_persistence',
           'minimum_rank_improvement', 'admission_persistence', 'replacement_persistence', 'unchanged_target'}


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=True, allow_nan=False).encode()).hexdigest()


class CompressionPolicy:
    def __init__(self, config):
        if not isinstance(config, dict) or not config.get('name') or set(config) - OPTIONS:
            raise ValueError('unknown routine compression policy')
        for key, value in config.items():
            if key == 'name': continue
            if key == 'unchanged_target':
                if not isinstance(value, bool): raise ValueError('boolean unchanged-target option required')
            elif isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError('positive finite compression parameter required')
            elif key != 'minimum_delta_bps' and int(value) != value:
                raise ValueError('integer session/rank parameter required')
        self.config = copy.deepcopy(config)
        self.session = 0
        self.intent_history = {}
        self.admission_history = {}
        self.last_order = {}
        self.last_buy_rank = {}
        self.last_signature = None
        self.last_replacement = None
        self.replacement_run = 0

    def rebalance(self, wallet, targets, prices, **parameters):
        # This call validates the original wallet, source clock, accepted identity,
        # prices, targets and G envelope. It never mutates the input wallet.
        original = native_rebalance(wallet, targets, prices, **parameters)
        actual = wallet_value(wallet, prices)
        nav = actual['nav']
        quantities = actual['quantities']
        weights = {code: q * prices[code] / nav for code, q in quantities.items()}
        rows = {str(row.code): row for row in targets.itertuples(index=False)}
        ranks = {}
        if self.config.get('minimum_rank_improvement') and parameters['no_trade_band_bps'] > 0:
            if 'original_quality_score' not in targets:
                raise ValueError('frozen original quality scores required for rank policy')
            scored = []
            for code, row in rows.items():
                score = float(row.original_quality_score)
                if not math.isfinite(score): raise ValueError('finite frozen quality score required')
                scored.append((code, score))
            ranks = {code: i + 1 for i, (code, _) in enumerate(sorted(scored, key=lambda p: (-p[1], p[0])))}
        elif 'original_quality_score' in targets:
            scored = [(code, float(row.original_quality_score)) for code, row in rows.items()
                      if math.isfinite(float(row.original_quality_score))]
            ranks = {code: i + 1 for i, (code, _) in enumerate(sorted(scored, key=lambda p: (-p[1], p[0])))}

        signature_input = {'weights': sorted((code, float(row.target_weight)) for code, row in rows.items()),
                           'cap': float(parameters['cap']),
                           'pools': sorted((code, str(getattr(row, 'target_pool', 'MAIN'))) for code, row in rows.items()),
                           'tradable': sorted((code, bool(getattr(row, 'tradable', True))) for code, row in rows.items()),
                           'accepted': sorted((str(code), fingerprint(meta)) for code, meta in parameters['accepted_identities'].items())}
        signature = fingerprint(signature_input)
        intents = {}; admissions = {}
        for code, row in rows.items():
            delta = float(row.target_weight) - weights.get(code, 0.)
            direction = 1 if delta > 1e-12 else -1 if delta < -1e-12 else 0
            prior = self.intent_history.get(code, (None, 0))
            intents[code] = (direction, prior[1] + 1 if prior[0] == direction else 1)
            if float(row.target_weight) > 1e-12 and quantities.get(code, 0.) <= 0:
                prior = self.admission_history.get(code, 0)
                admissions[code] = prior + 1
        incoming = sorted(admissions)
        outgoing = sorted(code for code, row in rows.items() if str(getattr(row, 'reason', '')) == 'REPLACEMENT'
                          and quantities.get(code, 0.) > 0 and float(row.target_weight) < weights[code] - 1e-12)
        replacement = (tuple(outgoing), tuple(incoming)) if outgoing and incoming else None
        replacement_run = self.replacement_run + 1 if replacement and replacement == self.last_replacement else 1 if replacement else 0
        adjusted = targets.copy(deep=True)
        suppress = set(); bypass = None
        effective_band = float(parameters['no_trade_band_bps'])
        unchanged = signature == self.last_signature
        if effective_band == 0:
            bypass = 'NATIVE_ZERO_BAND_FALLBACK'
        else:
            effective_band = max(effective_band, float(self.config.get('minimum_delta_bps', effective_band)))
            for code, row in rows.items():
                reason = str(getattr(row, 'reason', ''))
                if reason in PROTECTED or not bool(getattr(row, 'tradable', True)): continue
                if reason in ROUTINE and quantities.get(code, 0.) > 0:
                    if (code in self.last_order and self.session - self.last_order[code] < self.config.get('cooldown_sessions', 0)):
                        suppress.add(code)
                    if intents[code][1] < self.config.get('routine_persistence', 0): suppress.add(code)
                    if (reason == 'ADD' and intents[code][0] > 0 and code in self.last_buy_rank
                            and self.config.get('minimum_rank_improvement')
                            and self.last_buy_rank[code] - ranks[code] < self.config['minimum_rank_improvement']):
                        suppress.add(code)
                if code in admissions and admissions[code] < self.config.get('admission_persistence', 0): suppress.add(code)
            freeze_vector = bool(self.config.get('unchanged_target') and unchanged)
            if replacement and replacement_run < self.config.get('replacement_persistence', 0): freeze_vector = True
            if freeze_vector:
                if set(quantities) - set(rows):
                    bypass = 'CURRENT_HOLDING_NOT_IN_TARGET_VECTOR'
                else:
                    suppress.update(code for code, row in rows.items()
                                    if str(getattr(row, 'reason', '')) not in PROTECTED and bool(getattr(row, 'tradable', True)))
            for code in suppress:
                adjusted.loc[adjusted.code.astype(str).eq(code), 'target_weight'] = weights.get(code, 0.)
            positive = adjusted.loc[adjusted.target_weight.gt(1e-12), 'code'].astype(str)
            if adjusted.target_weight.sum() > parameters['cap'] + 1e-10 or positive.nunique() > 15:
                bypass = 'G_OR_HOLDING_FEASIBILITY'
            if bypass:
                adjusted = targets.copy(deep=True); suppress.clear()
                effective_band = float(parameters['no_trade_band_bps'])

        changed = not adjusted.equals(targets) or effective_band != parameters['no_trade_band_bps']
        result = native_rebalance(wallet, adjusted, prices, **{**parameters, 'no_trade_band_bps': effective_band}) if changed else original
        adjustments = []
        for code, row in rows.items():
            adjusted_weight = float(adjusted.loc[adjusted.code.astype(str).eq(code), 'target_weight'].iloc[0])
            adjustments.append({'code': code, 'target_weight': float(row.target_weight),
                                'executed_target_weight': adjusted_weight,
                                'current_weight': weights.get(code, 0.), 'quality_rank': ranks.get(code),
                                'intent_direction': intents[code][0], 'intent_run': intents[code][1],
                                'admission_run': admissions.get(code, 0), 'reason': str(getattr(row, 'reason', '')),
                                'prior_actual_order_session': self.last_order.get(code),
                                'accepted_identity': parameters['accepted_identities'].get(code, {}).get('identity')})
        diagnostic = {'decision_date': str(parameters['decision_date']), 'execution_date': str(parameters['execution_date']),
                      'session': self.session, 'cap': float(parameters['cap']), 'nav': nav,
                      'policy': self.config['name'], 'target_signature': signature,
                      'target_signature_unchanged': unchanged, 'target_vector_json': json.dumps(adjustments, separators=(',', ':')),
                      'effective_band_bps': effective_band, 'compression_bypass': bypass,
                      'routine_target_rows_suppressed': len(suppress),
                      'suppressed_delta_notional': sum(abs(float(rows[code].target_weight) - weights.get(code, 0.)) * nav for code in suppress),
                      'original_proposal_actions': original['action_count'], 'final_seam_actions': result['action_count'],
                      'original_proposal_validation_only': True, 'mandatory_events_preserved': True}
        pending = {'session': self.session, 'intents': intents, 'admissions': admissions, 'ranks': ranks,
                   'signature': signature, 'replacement': replacement, 'replacement_run': replacement_run,
                   'actual_actions': copy.deepcopy(result['actions']), 'diagnostic': diagnostic}
        return result, pending

    def commit(self, pending):
        if pending['session'] != self.session: raise ValueError('policy preview belongs to another successful-step epoch')
        self.intent_history = copy.deepcopy(pending['intents'])
        self.admission_history = copy.deepcopy(pending['admissions'])
        self.last_signature = pending['signature']
        self.last_replacement = pending['replacement']
        self.replacement_run = pending['replacement_run']
        for action in pending['actual_actions']:
            if action['reason'] in PROTECTED: continue
            code = str(action['code']); self.last_order[code] = self.session
            if action['direction'] == 'BUY' and code in pending['ranks']:
                self.last_buy_rank[code] = pending['ranks'][code]
        self.session += 1


class CompressionChain:
    """Composition retains the exact parent's identity inside every alpha guard."""
    def __init__(self, cell, records, events, bindings, **kwargs):
        self.cell = copy.deepcopy(cell)
        parent = copy.deepcopy(cell['parent_cell'])
        self.core = FeasibleBandChain(parent, records, events, bindings, **kwargs)
        self.policy = CompressionPolicy(cell['compression_policy'])
        self.diagnostics = []

    def __getattr__(self, name): return getattr(self.core, name)

    def start(self, frame): return self.core.start(frame)

    def step(self, decision_frame, execution_frame):
        original = replay.rebalance_wallet
        pending = None
        def seam(wallet, targets, prices, **parameters):
            nonlocal pending
            result, pending = self.policy.rebalance(wallet, targets, prices, **parameters)
            return result
        replay.rebalance_wallet = seam
        try:
            result = self.core.step(decision_frame, execution_frame)
        finally:
            replay.rebalance_wallet = original
        if pending is None: raise ValueError('successful native step did not expose a validated quantity seam')
        self.policy.commit(pending)
        self.diagnostics.append(pending['diagnostic'])
        return result
