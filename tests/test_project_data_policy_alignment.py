import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
POLICY_POINTER = "DATA/PROJECT_DATA_TRUST_POLICY.md"


class ProjectDataPolicyAlignmentTests(unittest.TestCase):
    def test_current_authorities_defer_to_project_data_trust_policy(self) -> None:
        paths = [
            "DATA/DATA_CATALOG.md",
            "DATA/SOURCE_MANIFEST.md",
            "CENTRAL/SPEC.md",
            "MODEL/MODULE_CONTRACTS.md",
            "MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md",
            "MODEL/Monster50/MONSTER50_FREE_ONLY_RESEARCH_BOUNDARY.md",
            "MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md",
            "MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md",
            "MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md",
            "MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md",
        ]
        for relative in paths:
            self.assertIn(POLICY_POINTER, (ROOT / relative).read_text(encoding="utf-8"), relative)

    def test_monster50_manifest_keeps_its_existing_formal_gate(self) -> None:
        text = (ROOT / "MODEL/Monster50/CURRENT_REBUILT_DEPENDENCY_MANIFEST.json").read_text(encoding="utf-8")
        self.assertIn("PIT_CERTIFIED", text)
        self.assertIn("project_data_trust_policy", text)
