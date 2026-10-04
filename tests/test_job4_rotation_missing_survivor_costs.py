"""Closed original-survivor selection and isolation of the reused cost driver."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from CODE.research import job4_rotation_cost_stress as existing
from CODE.research import job4_rotation_missing_survivor_costs as extension
from CODE.research.job4_rotation_replay import predeclared_cells
from CODE.research.job4_rotation_exit_clock import CLOCK


class MissingSurvivorCostTests(unittest.TestCase):
    def fixture(self):
        ids=[c['identity'] for c in predeclared_cells()]
        target='BOOK_I20_R1_CONCENTRATED_HURDLE_ONLY_V1'
        screen=dict(completed_cells=33,compared_cells=33,sessions=2194,cost_bps=10.,failures=[],native_exit_clock=CLOCK,research_qualification='PIT_PROXY_RESEARCH_ONLY',metrics={i:dict(same_chain_cagr=.4,mdd=-.2,annual={'2024':.5,'2025':.5}) for i in ids})
        records=[];decision=[]
        for i in ids:
            costs=[10.] if i==target else [5.,10.,25.]
            records += [dict(cell=i,source_identity='report::'+i if cost==10. else 'report::'+i+'::'+str(cost),cost_bps=cost,full_sessions=2194,actual_contributor_removal_replay=False,same_chain_cagr=.4,mdd=-.2,actions=100 if i==target else 200,strong_market2024_2025_factor=2.25) for cost in costs]
            decision.append(dict(source_identity=i,all5_10_25bps_observed=i!=target,normal10bps_floor_met=True))
        robust=dict(records=records,diagnostic_frontier={'10':['report::'+target]})
        return screen,robust,dict(records=decision),target

    def test_selects_exact_uncovered_nondominated_original_definition(self):
        s,r,d,target=self.fixture();p=extension.make_protocol(s,r,d)
        self.assertEqual([target],p['selected_cells']);self.assertEqual([5.,25.],p['cost_bps'])
        self.assertEqual(CLOCK,p['native_exit_clock']);self.assertFalse(p['candidate_adoption'])
        self.assertFalse(p['requires_model_version'])

    def test_dominated_control_is_not_replayed(self):
        s,r,d,target=self.fixture()
        other=next(x for x in r['records'] if x['cost_bps']==10 and x['cell']!=target)
        other.update(actions=50,same_chain_cagr=.5,mdd=-.1,strong_market2024_2025_factor=3.)
        with self.assertRaises(ValueError):extension.make_protocol(s,r,d)

    def test_unpublished_frontier_or_foreign_cell_rejects(self):
        for foreign in ('foreign::NOT_A_FORMED_CELL','report::'+self.fixture()[3]):
            s,r,d,target=self.fixture();r['diagnostic_frontier']['10']=[foreign] if foreign.startswith('foreign') else []
            with self.assertRaises(ValueError):extension.make_protocol(s,r,d)

    def test_already_costed_or_contradictory_cohort_rejects(self):
        s,r,d,target=self.fixture();r['records'].append({**next(x for x in r['records'] if x['cell']==target),'cost_bps':5.})
        with self.assertRaises(ValueError):extension.make_protocol(s,r,d)
        s,r,d,target=self.fixture();d['records'].append(copy.deepcopy(d['records'][0]))
        with self.assertRaises(ValueError):extension.make_protocol(s,r,d)

    def test_original_source_close_screen_guard_remains(self):
        s,r,d,target=self.fixture();s['native_exit_clock']='future-target-date'
        with self.assertRaises(ValueError):extension.make_protocol(s,r,d)
        s,r,d,target=self.fixture();s['sessions']=1100
        with self.assertRaises(ValueError):extension.make_protocol(s,r,d)

    def test_existing_driver_globals_restore_on_failure(self):
        s,r,d,target=self.fixture();p=extension.make_protocol(s,r,d)
        before={k:getattr(existing,k) for k in extension.ISOLATED_GLOBALS}
        with self.assertRaisesRegex(RuntimeError,'probe'):
            with extension.isolated_driver(p,s):
                self.assertEqual(extension.PROTOCOL,existing.PROTOCOL)
                self.assertEqual(p,existing.make_protocol(s))
                with self.assertRaises(ValueError):existing.make_protocol({**s,'sessions':1100})
                raise RuntimeError('probe')
        self.assertEqual(before,{k:getattr(existing,k) for k in extension.ISOLATED_GLOBALS})

    def test_reuses_existing_serialized_report_without_numpy_type_failure(self):
        import hashlib
        import numpy as np
        s,r,d,target=self.fixture();p=extension.make_protocol(s,r,d)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);references={}
            for path,doc in [(existing.SCREEN,s),(extension.ROBUSTNESS,r),(extension.DECISION,d)]:
                f=root/path;f.parent.mkdir(parents=True,exist_ok=True);raw=json.dumps(doc).encode();f.write_bytes(raw)
                references[path]=dict(hash_mode='UTF8_LF',sha256=hashlib.sha256(raw).hexdigest())
            (root/extension.PROTOCOL).write_text(json.dumps(dict(protocol=p,source_references=references)))
            def run(repo,**kwargs):
                result=dict(sessions=2194,compared_cells=2,completed_cells=2,failures=[],numpy_count=np.int64(7))
                (repo/existing.REPORT).write_text(json.dumps(result,default=lambda v:v.item()))
                return result
            with patch.object(existing,'run_cost_stress',side_effect=run):
                result=extension.run_extension(root)
            self.assertEqual(7,result['numpy_count']);self.assertEqual(2,result['completed_cells'])
            self.assertEqual('W14_MISSING_SURVIVOR_COST_COMPARISON',result['unit_id'])
