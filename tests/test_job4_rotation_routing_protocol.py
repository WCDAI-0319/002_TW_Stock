import copy,sys,unittest
from pathlib import Path
ROOT=Path.cwd();sys.path.insert(0,str(ROOT));sys.path.insert(0,str(Path(__file__).parent))
from CODE.research.job4_rotation_routing_protocol import routing_protocol
from tests.test_job4_rotation_cost_stress import screen
from CODE.research.job4_rotation_replay import predeclared_cells

class RoutingProtocolTests(unittest.TestCase):
    def test_two_distinct_material_anchors_and_no_baseline_rerun(self):
        p=routing_protocol(screen())
        self.assertEqual(len(p['anchors']),2)
        self.assertEqual(len(p['cells']),36)
        old={c['identity'] for c in predeclared_cells()}
        self.assertFalse(old&{c['identity'] for c in p['cells']})
        for c in p['cells']:
            self.assertNotEqual((c['main'],c['activation'],c['hurdle'],c['band'],c.get('admission_policy')),
                ('fullmarket','off',0.,0.,None))

    def test_hybrid_h20_has_one_numeric_cell_per_configuration(self):
        p=routing_protocol(screen());tuples=[]
        for c in p['cells']:
            nominal='fullmarket' if c['main']=='hybrid' else c['main']
            tuples.append((c['anchor'],nominal,c['activation'],c['hurdle'],c['band'],c.get('admission_policy')))
        self.assertEqual(len(tuples),len(set(tuples)))
        self.assertTrue(p['numeric_aliases_are_references'])

    def test_source_clock_partial_and_nonfinite_screen_fail_closed(self):
        for key,value in [('sessions',2000),('completed_cells',32),('failures',[{}]),
                          ('native_exit_clock','EARLY_OPEN'),('research_qualification','PIT_CERTIFIED')]:
            s=screen();s[key]=value
            with self.subTest(key=key),self.assertRaises(ValueError):routing_protocol(s)
        s=screen();s['metrics'][next(iter(s['metrics']))]['annual']['2024']=float('nan')
        with self.assertRaises(ValueError):routing_protocol(s)

    def test_seed_literal_activation_and_hysteresis_band_families_preserved(self):
        p=routing_protocol(screen())
        self.assertEqual(p['cost_bps'],10.)
        self.assertEqual(p['hysteresis_family'],[0.,.1,.2,.35])
        self.assertEqual(p['band_family_bps'],[0.,10.,25.])
        self.assertEqual(p['literal_refill_off_disposition'],'CLOSED_BY_COLD_CASH_INVARIANT__NOT_CONCEPT_REJECTION')
        for anchor in p['anchors']:
            rows=[c for c in p['cells'] if c['anchor']==anchor]
            self.assertEqual({c['activation'] for c in rows if c.get('admission_policy')},{'off','m65','m70_i'})
            self.assertEqual({c['activation'] for c in rows if c['main']=='refill'},{'m65','m70_i'})
        self.assertFalse(p['exhaustion'])

    def test_anchor_selection_is_repeatable_and_source_definitions_immutable(self):
        s=screen();before=copy.deepcopy(s);p=routing_protocol(s)
        self.assertEqual(p,routing_protocol(s));self.assertEqual(s,before)
        self.assertFalse(p['candidate_adoption'])

if __name__=='__main__':unittest.main()
