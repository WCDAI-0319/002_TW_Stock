import tempfile
import unittest
from pathlib import Path
from tools.repository_ownership_audit import audit_repository_ownership


class KnowledgeOwnershipTests(unittest.TestCase):
    def test_registered_knowledge_owner_is_legal_but_unknown_owner_is_not(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'CENTRAL').mkdir();(root/'tools').mkdir()
            (root/'CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json').write_text('{}')
            self.assertEqual([],audit_repository_ownership(root))
            (root/'CENTRAL/UNAUTHORIZED_OWNER.json').write_text('{}')
            self.assertEqual(['CENTRAL_UNCLASSIFIED:CENTRAL/UNAUTHORIZED_OWNER.json'],audit_repository_ownership(root))
