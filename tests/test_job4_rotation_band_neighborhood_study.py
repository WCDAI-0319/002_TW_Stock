import json,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent));from CODE.research import job4_rotation_band_neighborhood_study as study
class NeighborhoodOwnerTests(unittest.TestCase):
 def test_exact_existing_band_owner_receives_spec_and_unique_source_identity(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);target=root/study.SPEC['report'];target.parent.mkdir(parents=True)
   marker={'source_identity':'W13_DECLARED_BAND_GUARD_STUDY','metrics':{'case':{'terminal_wealth':2e6}}};callback=object()
   def run(repo,*,progress):self.assertEqual(repo,root);self.assertIs(progress,callback);self.assertIs(study.band.SPEC,study.SPEC);return marker
   with patch.object(study.band,'run_band_study',side_effect=run):self.assertIs(study.run_neighborhood(root,progress=callback),marker)
   stored=json.loads(target.read_text());self.assertEqual(stored['metrics'],{'case':{'terminal_wealth':2e6}});self.assertEqual(stored['source_identity'],'W13_DECLARED_BAND_NEIGHBORHOOD_STUDY')
  self.assertIs(study.band.SPEC,study.ORIGINAL_SPEC)
 def test_original_owner_source_or_guard_failure_restores_spec(self):
  with patch.object(study.band,'run_band_study',side_effect=ValueError('source hash drift')):
   with self.assertRaisesRegex(ValueError,'source hash drift'):study.run_neighborhood(ROOT)
  self.assertIs(study.band.SPEC,study.ORIGINAL_SPEC)
 def test_existing_study_binding_rejects_before_owner_call(self):
  with patch.dict(study.band.common.STUDIES,{'band_guard':{}}),patch.object(study.band,'run_band_study') as run:
   with self.assertRaisesRegex(ValueError,'isolated exact'):study.run_neighborhood(ROOT)
   run.assert_not_called()
 def test_foreign_spec_or_factory_rejects_before_owner_call(self):
  for owner,name in [(study.band,'SPEC'),(study.band.common,'ReplayChain')]:
   with patch.object(owner,name,object()),patch.object(study.band,'run_band_study') as run:
    with self.assertRaisesRegex(ValueError,'isolated exact'):study.run_neighborhood(ROOT)
    run.assert_not_called()
 def test_original_canonical_artifact_guard_propagates(self):
  with patch.object(study.band,'run_band_study',side_effect=ValueError('canonical evidence already exists')):
   with self.assertRaisesRegex(ValueError,'canonical evidence'):study.run_neighborhood(ROOT)
if __name__=='__main__':unittest.main()
