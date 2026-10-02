import unittest
import hashlib
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from CODE.research.job4_opportunity_book import build_book, portfolio_view, load_book, _write_gzip_csv


class OpportunityBookTests(unittest.TestCase):
    def inputs(self):
        dates = pd.bdate_range('2024-12-02', periods=48)
        prices = pd.DataFrame([
            {'date': d, 'code': code, 'name': code, 'open': 10+i*growth,
             'high': 11+i*growth, 'low': 9+i*growth, 'close': 10+i*growth,
             'volume': 1000+i*10}
            for code, growth in [('1101', .2), ('2330', .4)]
            for i, d in enumerate(dates)
        ])
        revenue = pd.DataFrame([
            {'company_code':'1101','available_at':'2024-12-11','revenue_month':'2024-11',
             'revenue_yoy_pct':20.,'prior_revenue_yoy_pct':10.,'market':'sii','company_class':'0'},
            {'company_code':'2330','available_at':'2025-01-13','revenue_month':'2024-12',
             'revenue_yoy_pct':30.,'prior_revenue_yoy_pct':20.,'market':'sii','company_class':'0'},
        ])
        signals = pd.DataFrame([
            {'signal_date':dates[24],'code':'2330','lane':'RAPID20','tier_identity':'RAPID20_CORE',
             'ret20_percentile':.8, 'm_score':2.5},
            {'signal_date':dates[25],'code':'2330','lane':'RAPID20','tier_identity':'RAPID20_CORE',
             'ret20_percentile':.9, 'm_score':3.},
        ])
        g = pd.DataFrame({'decision_date':dates,'g_state':'GREEN','current_cap':1.})
        events = pd.DataFrame({'event_date':[dates[28]],'code':['1101']})
        return prices, revenue, signals, g, events

    def test_all_observed_rows_and_past_only_prefix(self):
        p,r,s,g,e=self.inputs()
        complete=build_book(p,r,s,g,e)
        cutoff=sorted(p.date.unique())[32]
        prior=build_book(p.loc[p.date<=cutoff],r,s.loc[s.signal_date<=cutoff],g.loc[g.decision_date<=cutoff],e)
        cols=[c for c in complete if c!='earliest_executable_date']
        pd.testing.assert_frame_equal(complete.loc[complete.date<=cutoff,cols].reset_index(drop=True),prior[cols])
        self.assertEqual(len(complete),len(p))
        self.assertEqual(len(complete.loc[complete.main_entry_eligible]),2)
        self.assertFalse(complete.activation_entry_eligible.any())
        self.assertTrue(complete.loc[complete.revenue_available_at.notna(), 'revenue_available_at'].le(
            complete.loc[complete.revenue_available_at.notna(),'date']).all())

    def test_revenue_wait_warmup_and_ca_quarantine(self):
        p,r,s,g,e=self.inputs()
        b=build_book(p,r,s,g,e)
        first=b.loc[b.code.eq('2330')].iloc[0]
        self.assertTrue(np.isnan(first.ret20))
        self.assertEqual(first.I_total,1.)
        before=b.loc[b.code.eq('2330') & b.date.lt(pd.Timestamp('2025-01-13'))]
        self.assertFalse(before.i_revenue_available.any())
        after=b.loc[b.code.eq('2330') & b.date.ge(pd.Timestamp('2025-01-13'))]
        self.assertTrue(after.i_revenue_available.all())
        quarantined=b.loc[b.code.eq('1101') & b.date.ge(e.event_date.iloc[0])]
        self.assertTrue(quarantined.ca_quarantine60.all())
        self.assertFalse(quarantined.research_feature_eligible.any())
        self.assertFalse(b.loc[b.code.eq('1101') & b.date.lt(e.event_date.iloc[0]),'ca_quarantine60'].any())

    def test_future_labels_duplicate_prices_and_bad_revenue_fail_closed(self):
        p,r,s,g,e=self.inputs()
        for dirty in [p.assign(MFE=1.),pd.concat([p,p.iloc[:1]]),p.assign(date='2026-01-01')]:
            with self.subTest(columns=dirty.columns.tolist()), self.assertRaises(ValueError):
                build_book(dirty,r,s,g,e)
        with self.assertRaises(ValueError):
            build_book(p,r.assign(available_at='2024-11-20'),s,g,e)
        with self.assertRaises(ValueError):
            build_book(p,r,s.assign(exit_date='2025-01-01'),g,e)

    def test_missing_g_cap_and_missing_fundamental_fields_stay_explicit(self):
        p,r,s,g,e=self.inputs()
        g.loc[25,'current_cap']=np.nan
        b=build_book(p,r,s,g,e)
        self.assertTrue(b.loc[b.date.eq(g.decision_date.iloc[25]),'G_deployable_cap'].eq(0.).all())
        self.assertTrue(b.loc[b.date.eq(g.decision_date.iloc[25]),'G_missing_fail_closed'].all())
        self.assertTrue(b.EPS.isna().all())
        self.assertTrue(b.I_event_news.eq(1.).all())
        self.assertTrue(b.I_revenue_layer2.gt(1.).any())

    def test_quarantined_and_bad_price_rows_cannot_pollute_other_ranks(self):
        p,r,s,g,e=self.inputs()
        p.loc[p.code.eq('1101') & p.date.ge(e.event_date.iloc[0]),'close']=10000.
        p.loc[p.code.eq('1101') & p.date.eq(p.date.min()),'close']=0.
        b=build_book(p,r,s,g,e)
        ranked=b.loc[b.code.eq('2330') & b.date.ge(e.event_date.iloc[0])]
        self.assertTrue(ranked.ret20_percentile.eq(1.).all())
        self.assertFalse(np.isinf(b.ret20).any())

    def test_event_without_a_same_day_quote_quarantines_next_observation(self):
        p,r,s,g,e=self.inputs()
        p=p.loc[~(p.code.eq('1101') & p.date.eq(e.event_date.iloc[0]))]
        b=build_book(p,r,s,g,e)
        self.assertTrue(b.loc[b.code.eq('1101') & b.date.gt(e.event_date.iloc[0]),'ca_quarantine60'].all())

    def test_state_view_is_independent_of_new_signal_presence_and_keeps_lots(self):
        p,r,s,g,e=self.inputs()
        b=build_book(p,r,s,g,e)
        last=b.loc[b.date.eq(b.date.max())].copy()
        self.assertFalse(last.main_entry_eligible.any())
        before=last.copy(deep=True)
        state={'2330':{'weight':.4,'pool':'MAIN','lots':[{'lot_id':'TEST_REAL_LOT','quantity':100}],
                       'holding_state':'HELD','repeat_count':2,'pending_action':'REDUCE'}}
        v=portfolio_view(last,state)
        held=v.loc[v.code.eq('2330')].iloc[0]
        self.assertTrue(held.main_holding_eligible)
        self.assertEqual(held.current_weight,.4)
        self.assertEqual(held.current_lot_ids,'TEST_REAL_LOT')
        self.assertEqual(held.pending_lifecycle,'REDUCE')
        pd.testing.assert_frame_equal(last,before)
        with self.assertRaises(ValueError):
            portfolio_view(last,{'9999':{'weight':.1,'pool':'MAIN','lots':[]}})

    def test_cross_year_chunk_retains_the_same_features(self):
        p,r,s,g,e=self.inputs()
        complete=build_book(p,r,s,g,e)
        dates=pd.DatetimeIndex(sorted(p.date.unique()))
        prior=p.loc[p.date.dt.year.eq(2024)].sort_values(['code','date']).groupby('code').tail(61)
        next_year=pd.concat([prior,p.loc[p.date.dt.year.eq(2025)]],ignore_index=True)
        chunk=build_book(next_year,r,s,g,e,sessions=dates)
        expected=complete.loc[complete.date.dt.year.eq(2025)].reset_index(drop=True)
        pd.testing.assert_frame_equal(expected,chunk.loc[chunk.date.dt.year.eq(2025)].reset_index(drop=True))

    def test_reference_index_hash_and_deterministic_compression(self):
        p,r,s,g,e=self.inputs()
        frame=build_book(p,r,s,g,e)
        frame=frame.loc[frame.date.dt.year.eq(2025)]
        with tempfile.TemporaryDirectory() as tmp:
            repo=Path(tmp); root=repo/'DATA/derived/job4_capital_rotation_20261002'
            root.mkdir(parents=True)
            part=root/'book_2025.csv.gz'; _write_gzip_csv(frame,part)
            other=repo/'different-temporary-name.csv.gz'; _write_gzip_csv(frame,other)
            self.assertEqual(part.read_bytes(),other.read_bytes())
            index=pd.DataFrame([{'year':2025,'rows':len(frame),'path':part.relative_to(repo).as_posix(),
                                 'sha256':hashlib.sha256(part.read_bytes()).hexdigest()}])
            _write_gzip_csv(index,root/'opportunity_book.csv.gz')
            self.assertEqual(len(load_book(repo,2025)),len(frame))
            with self.assertRaises(ValueError): load_book(repo,2026)
            part.write_bytes(b'changed')
            with self.assertRaises(ValueError): load_book(repo,2025)

    def test_invalid_portfolio_weights_and_lots_fail_closed(self):
        p,r,s,g,e=self.inputs(); b=build_book(p,r,s,g,e)
        last=b.loc[b.date.eq(b.date.max())]
        for qty,weight in [(-1,.2),(1,-.1),(1,1.1)]:
            with self.subTest(qty=qty,weight=weight),self.assertRaises(ValueError):
                portfolio_view(last,{'2330':{'weight':weight,'pool':'MAIN','lots':[{'lot_id':'X','quantity':qty}]}})

    def test_final_scores_require_explicit_candidate_definition(self):
        p,r,s,g,e=self.inputs(); b=build_book(p,r,s,g,e); last=b.loc[b.date.eq(b.date.max())]
        with self.assertRaises(ValueError): portfolio_view(last,{},candidate_scores={'2330':3.})
        view=portfolio_view(last,{},candidate_scores={'2330':3.,'1101':1.},score_definition='SYNTHETIC_TEST_DEFINITION')
        self.assertEqual(view.loc[view.code.eq('2330'),'final_rank'].iloc[0],1.)
        self.assertTrue(view.true_main_empty.all())
        held=portfolio_view(last,{'2330':{'weight':.2,'pool':'MAIN','lots':[{'lot_id':'TEST','quantity':1}]}})
        self.assertFalse(held.true_main_empty.any())


if __name__=='__main__':
    unittest.main()
