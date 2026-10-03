import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import pandas as pd
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from CODE.research import job4_rotation_feasible_band_study as study
from CODE.research.job4_rotation_feasible_band import BAND_POLICY,FeasibleBandChain
from CODE.research.job4_rotation_replay import predeclared_cells
from CODE.research.job4_rotation_exit_clock import CLOCK

class FeasibleBandStudyTests(unittest.TestCase):
 def test_existing_evidence_rejects_before_source_read_and_factory_restores(self):
  original=study.common.ReplayChain
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/study.SPEC['report'];p.parent.mkdir(parents=True);p.write_text('{}')
   with patch.object(study.common,'verified_sources') as read,self.assertRaisesRegex(ValueError,'canonical evidence already exists'):
    study.run_band_study(root)
   read.assert_not_called()
  self.assertIs(study.common.ReplayChain,original);self.assertNotIn('band_guard',study.common.STUDIES)
 def test_validated_protocol_uses_exact_new_factory_and_partial_failure_stays_nonzero(self):
  original=study.common.ReplayChain
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/study.SPEC['protocol'];p.parent.mkdir(parents=True)
   cell={**predeclared_cells()[0],'identity':'distinct-new-band-fixture','band':25.,'g_band_policy':BAND_POLICY,'native_exit_clock':CLOCK}
   doc=dict(state='DEFINITION_VALIDATED_FOR_EXECUTION',input_references=[],protocol=dict(native_exit_clock=CLOCK,uses_2026_outcomes=False,qualification='PIT_PROXY_RESEARCH_ONLY',cases=[dict(cell=cell,cost_bps=10.)]))
   p.write_text(json.dumps(doc))
   a=pd.DataFrame([{'date':pd.Timestamp('2017-01-03'),'code':'1101','close':10.,'G_deployable_cap':.5}]);b=a.assign(date=pd.Timestamp('2017-01-04'),open=10.)
   def verified(repo):
    self.assertIs(study.common.ReplayChain,FeasibleBandChain);return {},{},{},lambda:iter([a,b])
   with patch.object(study.common,'verified_sources',side_effect=verified):report=study.run_band_study(root)
   self.assertEqual(report['compared_cases'],1);self.assertEqual(report['completed_cases'],0);self.assertEqual(report['sessions'],2);self.assertEqual(len(report['failures']),1)
   self.assertEqual(study.common.study_exit_code(report),2);self.assertEqual(len(report['artifacts']),7);self.assertEqual(report['g_band_policy'],BAND_POLICY)
  self.assertIs(study.common.ReplayChain,original);self.assertNotIn('band_guard',study.common.STUDIES)
 def test_unvalidated_definition_fails_and_restores_factory(self):
  original=study.common.ReplayChain
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/study.SPEC['protocol'];p.parent.mkdir(parents=True);p.write_text(json.dumps({'state':'DRAFT','protocol':{}}))
   with self.assertRaisesRegex(ValueError,'published validated definition required'):study.run_band_study(root)
  self.assertIs(study.common.ReplayChain,original);self.assertNotIn('band_guard',study.common.STUDIES)

if __name__=='__main__':unittest.main()
