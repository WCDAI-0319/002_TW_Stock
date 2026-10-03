import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from CODE.research import job4_rotation_cost_stress as stress
from CODE.research.job4_rotation_replay import predeclared_cells
from CODE.research.job4_rotation_exit_clock import CLOCK


def screen():
    return dict(completed_cells=33, compared_cells=33, sessions=2194, cost_bps=10.,
                failures=[], native_exit_clock=CLOCK,
                research_qualification='PIT_PROXY_RESEARCH_ONLY',
                metrics={c['identity']:dict(same_chain_cagr=.4+i*.001, mdd=-.3,
                                            annual={'2024':.5, '2025':.6})
                         for i,c in enumerate(predeclared_cells())})


class CostProtocolTests(unittest.TestCase):
    def test_factorial_controls_survive_pareto_elimination(self):
        p=stress.make_protocol(screen())
        controls={c['identity'] for c in predeclared_cells()
                  if c['stage']=='I2_REPEAT_CONCENTRATION'}
        self.assertTrue(controls <= set(p['selected_cells']))
        self.assertEqual(p['cost_bps'],[5.,25.])
        self.assertFalse(p['candidate_adoption'])

    def test_2024_capture_tradeoff_is_retained(self):
        s=screen();cid=predeclared_cells()[20]['identity']
        s['metrics'][cid]['annual']['2024']=3.
        self.assertIn(cid,stress.make_protocol(s)['pareto_cells'])

    def test_incomplete_and_failed_screen_rejected(self):
        for key,value in [('completed_cells',32),('sessions',2000),('failures',[{'reason':'guard'}])]:
            s=screen();s[key]=value
            with self.assertRaises(ValueError):stress.make_protocol(s)

    def test_sealed_clock_and_promoted_source_claim_rejected(self):
        for key,value in [('native_exit_clock','EARLIER_OPEN'),('research_qualification','PIT_CERTIFIED')]:
            s=screen();s[key]=value
            with self.assertRaises(ValueError):stress.make_protocol(s)

    def test_unknown_missing_and_nonfinite_metrics_rejected(self):
        s=screen();s['metrics']['unknown']=s['metrics'].pop(next(iter(s['metrics'])))
        with self.assertRaises(ValueError):stress.make_protocol(s)
        s=screen();s['metrics'][next(iter(s['metrics']))]['same_chain_cagr']=float('nan')
        with self.assertRaises(ValueError):stress.make_protocol(s)

    def test_chain_costs_are_distinct_and_original_cells_unchanged(self):
        original=predeclared_cells();before=copy.deepcopy(original)
        p=stress.make_protocol(screen());chains=stress.make_chains(p,{}, {}, {})
        self.assertEqual(len(chains),len(p['selected_cells'])*2)
        self.assertEqual({c.cost_bps for c in chains},{5.,25.})
        self.assertTrue(all(c.cell['native_exit_clock']==CLOCK for c in chains))
        self.assertEqual(original,before)

    def test_ten_bps_replay_or_duplicate_cell_rejected(self):
        p=stress.make_protocol(screen());p['cost_bps']=[5.,10.,25.]
        with self.assertRaises(ValueError):stress.make_chains(p,{}, {}, {})
        p=stress.make_protocol(screen());p['selected_cells'].append(p['selected_cells'][0])
        with self.assertRaises(ValueError):stress.make_chains(p,{}, {}, {})

    def test_partial_diagnostic_success_cannot_exit_zero(self):
        self.assertEqual(stress.study_exit_code({'sessions':2194,'completed_cells':49,
                                                'compared_cells':50,'failures':[]}),2)
        self.assertEqual(stress.study_exit_code({'sessions':2194,'completed_cells':50,
                                                'compared_cells':50,'failures':[{}]}),2)
        self.assertEqual(stress.study_exit_code({'sessions':2194,'completed_cells':50,
                                                'compared_cells':50,'failures':[]}),0)

    def fixture_repo(self,root):
        s=screen();raw=(json.dumps(s)+'\n').encode()
        path=root/stress.SCREEN;path.parent.mkdir(parents=True);path.write_bytes(raw)
        p={'protocol':stress.make_protocol(s),'screen_reference':{'sha256':hashlib.sha256(raw).hexdigest()}}
        (root/stress.PROTOCOL).write_text(json.dumps(p))
        return p

    def test_changed_screen_binding_rejects_before_source_or_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.fixture_repo(root)
            raw=(root/stress.SCREEN).read_text();(root/stress.SCREEN).write_text(raw+' ')
            with patch.object(stress,'verified_sources') as source:
                with self.assertRaisesRegex(ValueError,'binding drift'):stress.run_cost_stress(root)
                source.assert_not_called()
            self.assertFalse((root/stress.DATA_OUT).exists())

    def test_real_driver_exports_guard_failure_as_nonzero_incomplete(self):
        class BlockedChain:
            cost_bps=5.;cell={'identity':predeclared_cells()[0]['identity']}
            def __init__(self):self.daily=[];self.actions=[];self.known={}
            def start(self,frame):
                self.wallet={'cash':100.,'lots':[]};self.marks={};self.daily.append({'date':frame.date.iloc[0]})
            def step(self,previous,frame):raise ValueError('exact quote/source guard fixture')
        frames=[pd.DataFrame({'date':[pd.Timestamp(d)],'code':['1101'],'open':[10.]})
                for d in ['2017-01-03','2017-01-04']]
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);self.fixture_repo(root)
            with patch.object(stress,'verified_sources',return_value=({}, {}, {}, lambda:iter(frames))), \
                 patch.object(stress,'make_chains',return_value=[BlockedChain()]):
                report=stress.run_cost_stress(root)
            self.assertEqual(stress.study_exit_code(report),2)
            self.assertEqual(report['completed_cells'],0)
            self.assertEqual(report['failures'][0]['reason'],'exact quote/source guard fixture')
            self.assertTrue((root/stress.REPORT).is_file())
