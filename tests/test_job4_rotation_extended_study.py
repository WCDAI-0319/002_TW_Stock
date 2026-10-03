import copy,hashlib,json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from CODE.research import job4_rotation_extended_study as study
from CODE.research.job4_rotation_replay import predeclared_cells
from CODE.research.job4_rotation_exit_clock import CLOCK
from CODE.research.job4_rotation_seed_refill import SeedRefillChain,ADMISSION_POLICY

def cases():
    cell={**predeclared_cells()[0],'identity':'explicit-extended-fixture','native_exit_clock':CLOCK}
    return [dict(cell=cell,cost_bps=10.)]

class ExtendedStudyTests(unittest.TestCase):
    def test_factory_keeps_existing_chain_and_selects_only_declared_seed(self):
        rows=cases();before=copy.deepcopy(rows)
        ordinary=study.make_chains(rows,{}, {}, {})[0]
        self.assertNotIsInstance(ordinary,SeedRefillChain)
        rows[0]['cell']['admission_policy']=ADMISSION_POLICY
        self.assertIsInstance(study.make_chains(rows,{}, {}, {})[0],SeedRefillChain)
        self.assertNotIn('admission_policy',before[0]['cell'])

    def test_unknown_clock_cost_policy_duplicate_case_and_empty_reject(self):
        with self.assertRaises(ValueError):study.make_chains([],{}, {}, {})
        rows=cases();rows*=2
        with self.assertRaises(ValueError):study.make_chains(rows,{}, {}, {})
        for key,value in [('native_exit_clock','EARLY_OPEN'),('admission_policy','UNKNOWN')]:
            rows=cases();rows[0]['cell'][key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):study.make_chains(rows,{}, {}, {})
        rows=cases();rows[0]['cost_bps']=100.
        with self.assertRaises(ValueError):study.make_chains(rows,{}, {}, {})

    def fixture(self,root):
        path=root/study.STUDIES['routing']['protocol'];path.parent.mkdir(parents=True)
        source=root/'RESULTS/fixture.json';source.write_text('{}\n')
        value=dict(state='DEFINITION_VALIDATED_FOR_EXECUTION',protocol=dict(cases=cases(),native_exit_clock=CLOCK,
            uses_2026_outcomes=False,qualification='PIT_PROXY_RESEARCH_ONLY'),
            input_references=[dict(path='RESULTS/fixture.json',hash_mode='UTF8_LF',sha256=hashlib.sha256(source.read_bytes().replace(b'\r\n',b'\n')).hexdigest())])
        path.write_text(json.dumps(value));return path,value

    def test_existing_canonical_output_rejects_before_any_source_read(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/study.STUDIES['routing']['report'];p.parent.mkdir(parents=True);p.write_text('{}')
            with patch.object(study,'verified_sources') as read:
                with self.assertRaisesRegex(ValueError,'already exists'):study.run_study(root,'routing')
                read.assert_not_called()

    def test_changed_declared_input_or_unvalidated_state_rejects_before_sources(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);path,value=self.fixture(root)
            (root/'RESULTS/fixture.json').write_text('{"changed":true}\n')
            with patch.object(study,'verified_sources') as read:
                with self.assertRaisesRegex(ValueError,'input drift'):study.run_study(root,'routing')
                read.assert_not_called()
            value['state']='FIXTURES_ONLY';path.write_text(json.dumps(value))
            with patch.object(study,'verified_sources') as read:
                with self.assertRaisesRegex(ValueError,'validated definition'):study.run_study(root,'routing')
                read.assert_not_called()

    def test_real_partial_driver_export_has_nonzero_status_and_no_complete_metrics(self):
        class Blocked:
            cost_bps=10.;cell={'identity':'explicit-blocked-fixture'}
            def __init__(self):self.daily=[];self.actions=[];self.known={};self.promotion_events=[]
            def start(self,frame):
                self.wallet={'cash':1_000_000.,'lots':[]};self.marks={};self.daily.append({'date':frame.date.iloc[0]})
            def step(self,previous,frame):raise ValueError('exact quote/slot/source guard')
        frames=[pd.DataFrame({'date':[pd.Timestamp(d)],'code':['1101'],'open':[10.]}) for d in ['2017-01-03','2017-01-04']]
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);self.fixture(root)
            with patch.object(study,'verified_sources',return_value=({}, {}, {},lambda:iter(frames))),patch.object(study,'make_chains',return_value=[Blocked()]):
                result=study.run_study(root,'routing')
            self.assertEqual(study.study_exit_code(result),2)
            self.assertEqual(result['completed_cases'],0)
            self.assertEqual(result['failures'][0]['reason'],'exact quote/slot/source guard')
            self.assertEqual(result['metrics'],{})
            self.assertEqual(len(result['artifacts']),7)
            self.assertTrue((root/study.STUDIES['routing']['report']).exists())

    def test_incomplete_count_or_failed_case_cannot_exit_zero(self):
        r=dict(sessions=2194,completed_cases=1,compared_cases=1,failures=[])
        self.assertEqual(study.study_exit_code(r),0)
        for key,value in [('sessions',2193),('completed_cases',0),('failures',[{}])]:
            bad={**r,key:value};self.assertEqual(study.study_exit_code(bad),2)

if __name__=='__main__':unittest.main()
