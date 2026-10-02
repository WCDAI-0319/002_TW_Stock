import importlib
import unittest

import numpy as np
import pandas as pd


class SemanticOwnershipTests(unittest.TestCase):
    def restore(self, rows):
        try:
            module = importlib.import_module('CODE.research.job4_capital_rotation_score')
        except ModuleNotFoundError:
            self.fail('W1 information/momentum ownership adapter is missing')
        return module.restore_information_momentum(rows)

    def fixture(self):
        frame = pd.DataFrame({
            'signal_date': pd.to_datetime(['2024-01-02'] * 3),
            'code': ['A', 'B', 'C'],
            'independent_information_i': [1., 1., 1.],
            'm_fundamental_first_revenue': np.array([1.4, .5, 1.]) ** 1.3,
            'm_fundamental_repeat_revenue': [1.25, .75, 1.],
            'm_momentum': [2.3, 1.4, .8],
            'strategy_prior': [1., .75, 1.25],
            'repeat_confirmation_interaction': [1.5, 1., 1.25],
        }, index=[9, 2, 7])
        frame['m_fundamental'] = frame.m_fundamental_first_revenue * frame.m_fundamental_repeat_revenue
        frame['legacy_score'] = frame.m_fundamental * frame.m_momentum * frame.strategy_prior * frame.repeat_confirmation_interaction
        frame['m_score'] = frame.legacy_score
        return frame

    def test_information_includes_fundamentals_and_momentum_excludes_them(self):
        before = self.fixture()
        after = self.restore(before)
        np.testing.assert_array_equal(after.I_total, before.m_fundamental)
        np.testing.assert_array_equal(after.M_total, before.m_momentum)
        np.testing.assert_array_equal(after.I_event_news, np.ones(3))
        self.assertFalse(after.I_total.eq(1).all())
        pd.testing.assert_frame_equal(before, self.fixture())

    def test_exact_engine_score_rank_and_normalized_target_inputs_are_preserved(self):
        before = self.fixture()
        after = self.restore(before)
        np.testing.assert_array_equal(after.m_score, before.m_score)
        self.assertEqual(list(before.index), list(after.index))
        self.assertEqual(list(before.m_score.sort_values(ascending=False, kind='stable').index),
                         list(after.m_score.sort_values(ascending=False, kind='stable').index))
        np.testing.assert_array_equal(after.m_score / after.m_score.sum(), before.m_score / before.m_score.sum())
        np.testing.assert_allclose(after.I_total * after.M_total * after.strategy_prior * after.repeat_confirmation_interaction, before.legacy_score, rtol=1e-12)

    def test_changed_scores_or_inconsistent_lineage_require_affected_replay(self):
        for column in ['m_score', 'm_fundamental', 'm_momentum']:
            rows = self.fixture()
            rows.loc[9, column] *= .5
            with self.subTest(column=column), self.assertRaisesRegex(ValueError, 'PARITY|LINEAGE'):
                self.restore(rows)

    def test_unverified_news_or_nonfinite_components_fail_closed(self):
        for column, value in [('independent_information_i', 1.2), ('m_momentum', np.inf), ('m_fundamental', np.nan)]:
            rows = self.fixture()
            rows.loc[9, column] = value
            with self.subTest(column=column), self.assertRaises(ValueError):
                self.restore(rows)

    def test_sealed_date_is_rejected_and_empty_frame_retains_schema(self):
        rows = self.fixture()
        rows.loc[9, 'signal_date'] = pd.Timestamp('2026-01-02')
        with self.assertRaisesRegex(ValueError, '2026|development'):
            self.restore(rows)
        after = self.restore(self.fixture().iloc[:0])
        self.assertEqual(0, len(after))
        self.assertTrue({'I_total', 'M_total', 'I_event_news'}.issubset(after.columns))


if __name__ == '__main__':
    unittest.main()
