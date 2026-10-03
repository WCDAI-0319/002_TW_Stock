import sys,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));from CODE.research import job4_rotation_h35_study as study
class H35OwnerTests(unittest.TestCase):
 def test_only_exact_declared_context_bound_during_existing_owner_call(self):
  marker=object();callback=object()
  def run(repo,name,*,progress):self.assertEqual(repo,ROOT);self.assertEqual(name,'h35');self.assertIs(progress,callback);self.assertIs(study.common.STUDIES['h35'],study.SPEC);return marker
  with patch.object(study.common,'run_study',side_effect=run):self.assertIs(study.run_h35(ROOT,progress=callback),marker)
  self.assertNotIn('h35',study.common.STUDIES)
 def test_original_source_and_guard_failure_propagates_and_context_restores(self):
  with patch.object(study.common,'run_study',side_effect=ValueError('exact source/G guard')):
   with self.assertRaisesRegex(ValueError,'exact source/G'):study.run_h35(ROOT)
  self.assertNotIn('h35',study.common.STUDIES)
 def test_duplicate_context_rejects_before_any_source_call(self):
  with patch.dict(study.common.STUDIES,{'h35':{}}),patch.object(study.common,'run_study') as run:
   with self.assertRaisesRegex(ValueError,'isolated canonical'):study.run_h35(ROOT)
   run.assert_not_called()
 def test_foreign_factory_rejects_before_any_source_call(self):
  for name in ['ReplayChain','make_chains']:
   with patch.object(study.common,name,object()),patch.object(study.common,'run_study') as run:
    with self.assertRaisesRegex(ValueError,'isolated canonical'):study.run_h35(ROOT)
    run.assert_not_called()
 def test_canonical_output_collision_guard_propagates(self):
  with patch.object(study.common,'run_study',side_effect=ValueError('canonical evidence already exists')):
   with self.assertRaisesRegex(ValueError,'canonical evidence'):study.run_h35(ROOT)
if __name__=='__main__':unittest.main()
