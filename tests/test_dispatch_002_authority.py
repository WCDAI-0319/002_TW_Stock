import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from tools.dispatch_002_authority import (authorize_input, assert_result_scope, verify_native_invocation,
                                          write_scopes)


class OwnerTests(unittest.TestCase):
    def setUp(self):
        fixture = TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        self.root = Path(fixture.name)
        self.fields = dict(task_id="GOV-TEST", mainline_job="JOB5",
                           uses_2026_outcomes="false", task_kind="research", work_class="L3",
                           user_authority="fixture grant", scope_paths="CODE/job5/review.py")
        self.authority = dict(job="JOB5", job_active=True,
                              spec={"2026_open_job":"JOB9","2026_sealed_jobs":["JOB5"]},
                              authorization={"job5_authorized":True,"uses_2026_outcomes":False},
                              pointer={"mainline_job":"JOB5","uses_2026_outcomes":False})

    def test_authorized_job_five_same_job_is_valid_and_cross_job_denied(self):
        self.assertEqual(authorize_input(self.root,self.fields,authority=self.authority),
                         ["CODE/job5/review.py"])
        with self.assertRaisesRegex(ValueError,"JOB_AUTHORITY_MISMATCH"):
            authorize_input(self.root,dict(self.fields,mainline_job="JOB6"),authority=self.authority)

    def test_sealed_outcomes_and_level_six_are_rejected(self):
        for fields, reason in [(dict(self.fields,uses_2026_outcomes="true"),"SEALED_2026"),
                               (dict(self.fields,work_class="L6"),"AUTOMATIC_WORK_CLASS")]:
            with self.assertRaisesRegex(ValueError,reason):
                authorize_input(self.root,fields,authority=self.authority)

    def test_governance_cannot_modify_research_or_source_authority(self):
        with self.assertRaisesRegex(ValueError,"GOVERNANCE_CANNOT_WRITE_RESEARCH"):
            authorize_input(self.root,dict(self.fields,task_kind="governance"),authority=self.authority)
        for path in ("CENTRAL/SPEC.md", "DATA/Initials/example", "HISTORY", "../sibling", "MODEL/LATEST_MODEL.md"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                write_scopes([path],self.root)

    def test_inactive_job_research_path_cannot_be_relabelled(self):
        closed = dict(self.authority,job_active=False)
        for kind in ('code','cleanup','organize'):
            for path in ('CODE/job5/review.py','DATA/DATA_CATALOG.md','DATA/SOURCE_MANIFEST.md'):
                with self.subTest(kind=kind,path=path), self.assertRaisesRegex(ValueError,'JOB_IS_NOT_ACTIVE'):
                    authorize_input(self.root,dict(self.fields,task_kind=kind,scope_paths=path),authority=closed)
        policy = 'DATA/PROJECT_DATA_TRUST_POLICY.md'
        self.assertEqual(authorize_input(self.root,dict(self.fields,task_kind='governance',scope_paths=policy),authority=closed),[policy])

    def test_delta_requires_literal_scope(self):
        assert_result_scope(["tools/new.py"],["tools/new.py"])
        with self.assertRaisesRegex(ValueError,"UNDECLARED_RESULT_PATH"):
            assert_result_scope(["tools/new.py"],["tools/new.py.bak"])

    def test_writer_evidence_accepts_opaque_call_only_with_live_attested_host(self):
        journal = self.root / "journal.jsonl"
        native = {"thread_id": "thread", "turn_id": "turn", "journal": journal}
        task = "GOV-NATIVE"
        args = SimpleNamespace(action="native-probe", native_task=task, native_invocation="a"*32,
                               expect_main="b"*40, expect_input="c"*40, expect_state="d"*40)
        start = {"type": "event_msg", "payload": {"type": "task_started", "turn_id": "turn"}}
        call = {"type": "response_item", "payload": {"type": "custom_tool_call", "name": "exec",
                "call_id": "call_one", "input": "gAAAAA" + "x"*80}}
        output = {"type": "response_item", "payload": {"type": "custom_tool_call_output",
                  "call_id": "call_one"}}
        cli = self.root / "signed-runtime"
        env = {"CODEX_SESSION_ID": "thread", "CODEX_THREAD_ID": "thread",
               "CODEX_TOOL_CALL_ID": "exec-11111111-1111-1111-1111-111111111111",
               "CODEX_APP_RUNTIME_CLI_PATH": str(cli)}

        def write(*rows):
            journal.write_text("".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8")

        with patch.dict("os.environ", env), \
             patch("tools.dispatch_002_authority.attest_host_process", create=True) as attest:
            write(start, call)
            attest.return_value = "verified-test-attestor"
            self.assertEqual(verify_native_invocation(native, args, task)["journal_call_id"], "call_one")
            attest.assert_called_once_with(cli)
            for rows in ((start, call, output), (start, call, call)):
                write(*rows)
                with self.assertRaisesRegex(ValueError, "BLOCKED_NATIVE_WRITER_INVOCATION"):
                    verify_native_invocation(native, args, task)
            write(start, call)
            attest.side_effect = ValueError("BLOCKED_NATIVE_WRITER_PROCESS")
            with self.assertRaisesRegex(ValueError, "BLOCKED_NATIVE_WRITER_PROCESS"):
                verify_native_invocation(native, args, task)
