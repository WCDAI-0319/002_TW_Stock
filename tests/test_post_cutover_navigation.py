import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PostCutoverNavigationTests(unittest.TestCase):
    def test_readme_names_the_sole_current_composition_owner(self):
        readme = (ROOT / 'README.md').read_text(encoding='utf-8')
        self.assertIn(
            '`MODEL/LATEST_MODEL.md` is the sole current Module Version composition owner.',
            readme,
        )
        self.assertIn('`MODULE_VERSION.json` `reference_dependencies`', readme)

    def test_job2_roadmap_routes_through_latest_composition_before_pins(self):
        roadmap = (ROOT / 'CENTRAL' / 'ROADMAP.md').read_text(encoding='utf-8')
        self.assertIn(
            'Start from `MODEL/LATEST_MODEL.md` as the current Module Version composition.',
            roadmap,
        )

    def test_architecture_does_not_present_legacy_lane_detail_as_current_contract(self):
        architecture = (ROOT / 'MODEL' / 'ARCHITECTURE.md').read_text(encoding='utf-8')
        self.assertNotIn('The current Monster50 contract is', architecture)
        self.assertNotIn('Job 0 must recover and verify current Rapid20 lineage', architecture)

    def test_current_status_does_not_duplicate_dispatch_lifecycle(self):
        status = (ROOT / 'CENTRAL' / 'CURRENT_STATUS.md').read_text(encoding='utf-8')
        self.assertNotIn('GOV73R', status)
        self.assertNotIn('EXACT_REMOTE_CI_PENDING', status)
        self.assertNotIn('terminal acknowledgement', status)

    def test_roadmap_orders_job4_before_job45_and_removes_job35(self):
        roadmap = (ROOT / 'CENTRAL' / 'ROADMAP.md').read_text(encoding='utf-8')

        job4 = roadmap.index('## Job 4 -')
        job45 = roadmap.index('## Job 4.5 -')
        job5 = roadmap.index('## Job 5 -')
        self.assertLess(job4, job45)
        self.assertLess(job45, job5)
        self.assertNotIn('## Job 3.5 -', roadmap)
        self.assertIn('Mandatory residual benchmark-capture root-cause block', roadmap[job4:job45])
        self.assertIn('hysteresis', roadmap[job45:job5])
        self.assertIn('Job 4.5 Final Integrated Model', roadmap[job5:])

    def test_architecture_assigns_execution_optimization_to_job45(self):
        architecture = (ROOT / 'MODEL' / 'ARCHITECTURE.md').read_text(encoding='utf-8')

        self.assertIn('Job 4.5 owns execution optimization', architecture)
        self.assertNotIn('Job 3.5 owns execution optimization', architecture)


if __name__ == '__main__':
    unittest.main()
