import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from CODE.research import job4_rotation_replay as core
from CODE.research.job4_rotation_exit_clock import causal_exit_records, CLOCK
from tests.test_job4_rotation_replay import observations, native


class NativeExitClockTests(unittest.TestCase):
    def record(self, release='2024-01-04'):
        return {'A': {'release_date':pd.Timestamp(release), 'metadata':{'identity':'A','code':'1101'}}}

    def test_source_close_event_cannot_release_at_same_day_open(self):
        out=causal_exit_records(self.record())
        self.assertGreater(out['A']['release_date'],pd.Timestamp('2024-01-04'))
        self.assertEqual(out['A']['release_date'],pd.Timestamp('2024-01-05'))

    def test_first_following_observed_open_consumes_weekend_release(self):
        out=causal_exit_records(self.record('2024-01-05'))
        self.assertGreater(out['A']['release_date'],pd.Timestamp('2024-01-05'))
        self.assertLessEqual(out['A']['release_date'],pd.Timestamp('2024-01-08'))

    def test_original_identity_metadata_and_source_date_are_preserved(self):
        source=self.record();before=copy.deepcopy(source);out=causal_exit_records(source)
        self.assertEqual(source,before)
        self.assertIs(out['A']['metadata'],source['A']['metadata'])
        self.assertEqual(out['A']['source_observed_exit_date'],pd.Timestamp('2024-01-04'))
        self.assertEqual(out['A']['exit_clock_definition'],CLOCK)

    def test_repeated_adapter_is_rejected(self):
        with self.assertRaisesRegex(ValueError,'already clock-bound'):
            causal_exit_records(causal_exit_records(self.record()))

    def test_release_does_not_access_2026_outcomes(self):
        out=causal_exit_records(self.record('2025-12-31'))
        self.assertGreater(out['A']['release_date'],pd.Timestamp('2025-12-31'))
        self.assertEqual(out['A']['source_observed_exit_date'],pd.Timestamp('2025-12-31'))
        with self.assertRaisesRegex(ValueError,'sealed'):
            causal_exit_records(self.record('2026-01-02'))

    def test_exact_lot_exit_waits_until_following_open(self):
        frames=[observations(d,1) for d in ['2024-01-02','2024-01-03','2024-01-04','2024-01-05']]
        for frame in frames[1:]:frame['main_entry_eligible']=False
        rows=native([('2024-01-02','2024-01-03','2024-01-04','1101')])
        records,events=core.native_records(rows,'DATA/native.csv','a'*64)
        cell=dict(i2=False,repeat=False,concentration='broad',channel='none',main='fullmarket',activation='off')
        chain=core.ReplayChain(cell,causal_exit_records(records),events,{2024:('DATA/book.csv','b'*64)},cost_bps=10.)
        chain.start(frames[0])
        for before,after in zip(frames,frames[1:]):chain.step(before,after)
        exits=[a for a in chain.actions if a['reason']=='EXIT']
        self.assertTrue(exits)
        self.assertTrue(all(a['execution_date']=='2024-01-05' for a in exits))
        self.assertEqual(chain.daily[2]['holdings'],1)
        self.assertEqual(chain.daily[3]['holdings'],0)

    def test_declared_future_native_date_has_no_earlier_release(self):
        record=self.record('2024-01-10');record['A']['future_outcome']='unconsumed'
        out=causal_exit_records(record)
        self.assertGreater(out['A']['release_date'],pd.Timestamp('2024-01-10'))
        self.assertEqual(out['A']['future_outcome'],'unconsumed')

    def test_comparison_caller_obeys_the_causal_exit_clock(self):
        from CODE.research import job4_rotation_metrics as metrics
        frames=[observations(d,1) for d in ['2024-01-02','2024-01-03','2024-01-04']]
        for frame in frames[1:]:frame['main_entry_eligible']=False
        rows=native([('2024-01-02','2024-01-03','2024-01-04','1101')])
        records,events=core.native_records(rows,'DATA/native.csv','a'*64)
        cell=dict(identity='CLOCK_FIXTURE',i2=False,repeat=False,concentration='broad',
                  channel='none',main='fullmarket',activation='off',hurdle=0.,band=0.)
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);(root/metrics.REPORT).parent.mkdir(parents=True)
            with patch.object(metrics,'predeclared_cells',return_value=[cell]),patch.object(metrics,
                    'verified_sources',return_value=(records,events,{2024:('DATA/book.csv','b'*64)},lambda:iter(frames))):
                result=metrics.run_comparison(root)
            self.assertFalse(result['failures'])
            daily=pd.read_csv(root/metrics.DATA_OUT/'daily.csv.gz')
            self.assertEqual(daily.iloc[-1].holdings,1)
            self.assertEqual(result['completed_cells'],0)
            self.assertFalse(result['job_complete'])


if __name__=='__main__':unittest.main()
