import numpy as np
import pandas as pd
import unittest
import tempfile
from pathlib import Path

from CODE.research.job3_t86_information_value import flow_features


def test_flow_windows_require_every_source_session_and_preserve_zero():
    dates = pd.date_range('2020-01-01', periods=6)
    panel = pd.DataFrame({'report_date': dates, 'security_code': '1234',
                          'trust_net': [1, 1, -1, 1, 2, np.nan],
                          'dealer_net': 0, 'foreign_net': np.nan})
    result = flow_features(panel, dates, windows=(5,))
    assert np.isclose(result.loc[4, 'trust_strength_5'], 4 / 6)
    assert result.loc[4, 'dealer_strength_5'] == 0
    assert pd.isna(result.loc[4, 'foreign_strength_5'])
    assert pd.isna(result.loc[5, 'trust_strength_5'])


def load_tests(loader, tests, pattern):
    return unittest.TestSuite(unittest.FunctionTestCase(value) for name, value in globals().items()
                              if name.startswith('test_'))


def test_join_uses_previous_available_report_and_ignores_future_mutation():
    from CODE.research.job3_t86_information_value import join_available_features
    rows = pd.DataFrame({'signal_date': ['2020-01-06', '2020-01-07'], 'code': ['1234', '1234']})
    features = pd.DataFrame({'report_date': ['2020-01-03', '2020-01-06'], 'code': ['1234', '1234'],
                             'trust_strength_20': [0.2, 0.9]})
    availability = {'2020-01-03': '2020-01-06T09:00:00+08:00',
                    '2020-01-06': '2020-01-07T09:00:00+08:00'}
    actual = join_available_features(rows, features, availability)
    assert actual.trust_strength_20.tolist() == [0.2, 0.9]
    features.loc[1, 'trust_strength_20'] = -999
    assert join_available_features(rows, features, availability).loc[0, 'trust_strength_20'] == 0.2


def test_priority_preserves_rows_and_fallback_independent_of_labels():
    from CODE.research.job3_t86_information_value import priority_rows
    rows = pd.DataFrame({'signal_date': ['2020-01-06'] * 3, 'code': ['1', '2', '3'],
                         'current_cap': 0.5, 'ret20_percentile': [0.2, 0.4, 0.8],
                         'trust_strength_20': [-1, 1, np.nan], 'realized_return': [10, -10, 0]})
    actual = priority_rows(rows, t86_weight=0.5, candidate_id='combined')
    assert actual.code.tolist() == rows.code.tolist()
    assert actual.priority_percentile.tolist() == [0.35, 0.7, 0.8]
    assert np.isclose(actual.allocation_fraction.sum(), 0.5)
    rows.realized_return = [999, 999, 999]
    changed = priority_rows(rows, t86_weight=0.5, candidate_id='combined')
    assert changed.m_score.equals(actual.m_score)
    pure = priority_rows(rows, t86_weight=1, candidate_id='pure')
    assert pure.loc[2, 'priority_percentile'] == 0.5


def test_diagnostic_auc_uses_ties_and_missing_denominator():
    from CODE.research.job3_t86_information_value import separation_metrics
    result = separation_metrics(pd.Series([0, 0, 1, np.nan]), pd.Series([False, True, True, True]))
    assert result['auc'] == 0.75
    assert result['coverage'] == 0.75
    assert result['eligible'] == 3


def test_candidate_write_compares_date_identity_not_serialization_dtype():
    from CODE.research import run_job3_t86_information_value as runner
    from CODE.research.job3_t86_information_value import priority_rows
    original = pd.DataFrame({'signal_date': ['2020-01-06'], 'code': ['1234'],
                            'current_cap': [0.5], 'ret20_percentile': [1.]})
    joined = original.assign(signal_date=pd.to_datetime(original.signal_date), trust_strength_20=1.)
    scored = priority_rows(joined, t86_weight=1, candidate_id='test')
    old_out, old_large = runner.OUT, runner.LARGE
    with tempfile.TemporaryDirectory(dir=runner.ROOT / 'tools/.runtime') as directory:
        try:
            runner.OUT = runner.LARGE = Path(directory)
            runner.write_candidate(original, scored, 'test', 1)
            assert pd.read_csv(Path(directory) / 'test.csv.gz').signal_date.tolist() == ['2020-01-06']
        finally:
            runner.OUT, runner.LARGE = old_out, old_large


def test_source_calendar_rejects_nonchronological_windows():
    panel = pd.DataFrame({'report_date': pd.date_range('2020-01-01', periods=5), 'security_code': '1',
                          'trust_net': 1, 'dealer_net': 1, 'foreign_net': 1})
    with unittest.TestCase().assertRaises(ValueError):
        flow_features(panel, pd.date_range('2020-01-01', periods=5)[::-1])


def test_date_matched_control_is_not_composition_weighted():
    from CODE.research.job3_t86_information_value import date_matched_difference
    rows = pd.DataFrame({'signal_date': ['a', 'a', 'b', 'b', 'b', 'b'],
                         'score': [1, 0, 1, 1, 1, 1], 'leader': [True, False, True, False, False, False]})
    assert date_matched_difference(rows, 'score', 'leader') == 0.5


def test_lot_attribution_excludes_cross_year_identity_with_same_code():
    from CODE.research.job3_t86_information_value import attribute_funding
    rows = pd.DataFrame({'signal_date': ['2020-12-01'] * 3, 'entry_date': ['2020-12-02'] * 3,
                         'exit_date': ['2020-12-20', '2020-12-21', '2021-01-05'],
                         'code': ['1234'] * 3, 'sized_allocation_fraction': [0.1, 0.2, 0.3]})
    events = pd.DataFrame({'date': ['2020-12-02'] * 2, 'event_type': ['FROZEN_ENTRY'] * 2,
                           'code': ['1234'] * 2, 'lot_id': [0, 1], 'notional': [100., 200.]})
    nav = pd.DataFrame({'date': ['2020-12-02'], 'opening_nav': [1000.]})
    actual = attribute_funding(rows, events, nav)
    assert actual.initial_funded_notional.tolist() == [100, 200, 0]
    assert actual.initial_nav_fraction.tolist() == [0.1, 0.2, 0]
    assert np.isclose(actual.initial_funded_fraction.sum(), 1)


def test_funding_honours_inherited_equal_m_execution_branch():
    from CODE.research.job3_t86_information_value import attribute_funding
    rows = pd.DataFrame({'signal_date': ['2020-01-01', '2020-01-02'], 'entry_date': ['2020-01-03'] * 2,
                         'exit_date': ['2020-01-10'] * 2, 'code': ['1', '2'], 'm_score': 1.,
                         'sized_allocation_fraction': [0.1, 0.2], 'allocation_fraction': [0.1, 0.2]})
    events = pd.DataFrame({'date': ['2020-01-03'] * 2, 'event_type': 'FROZEN_ENTRY',
                           'code': ['1', '2'], 'lot_id': [0, 1], 'notional': [150., 150.]})
    nav = pd.DataFrame({'date': ['2020-01-03'], 'opening_nav': [1000.]})
    assert attribute_funding(rows, events, nav).initial_funded_notional.tolist() == [150, 150]


def test_dealer_followup_uses_declared_flow_not_original_trust():
    from CODE.research.job3_t86_information_value import priority_rows
    rows = pd.DataFrame({'signal_date': ['2020-01-01'] * 2, 'code': ['1', '2'], 'current_cap': 1.,
                         'ret20_percentile': [0.5, 1.], 'trust_strength_20': [1., -1.],
                         'dealer_persistence_20': [-1., 1.]})
    score = priority_rows(rows, t86_weight=1, candidate_id='dealer', flow_column='dealer_persistence_20')
    assert score.priority_percentile.tolist() == [0.5, 1.]


def test_funding_preserves_engine_eligibility_exit_override():
    from CODE.research.job3_t86_information_value import attribute_funding
    rows = pd.DataFrame({'signal_date': ['2020-12-01'], 'entry_date': ['2020-12-02'],
                         'exit_date': ['2021-01-05'], 'yearly_reset_eligibility_exit_date': ['2020-12-30'],
                         'code': ['1'], 'sized_allocation_fraction': [1.]})
    events = pd.DataFrame({'date': ['2020-12-02'], 'event_type': ['FROZEN_ENTRY'],
                           'code': ['1'], 'lot_id': [0], 'notional': [100.]})
    nav = pd.DataFrame({'date': ['2020-12-02'], 'opening_nav': [1000.]})
    assert attribute_funding(rows, events, nav).initial_funded_notional.tolist() == [100]
