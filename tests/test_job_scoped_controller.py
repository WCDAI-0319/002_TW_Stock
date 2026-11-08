import shutil
import subprocess
import tempfile
import unittest
import json
from pathlib import Path


from tools.job_controller import assess_job_progress, controller_metadata, validate_blocker_evidence_text


ROOT = Path(__file__).resolve().parents[1]


class JobScopedControllerTests(unittest.TestCase):
    def test_roadmap_job_keeps_one_running_transaction_across_complete_checkpoints(self):
        decision = assess_job_progress(
            "ROADMAP_JOB",
            [
                {"work_unit_id": "A1", "status": "COMPLETE"},
                {"work_unit_id": "A2", "status": "COMPLETE"},
            ],
        )

        self.assertEqual("RUNNING", decision["outer_status"])
        self.assertEqual("CONTINUE", decision["action"])
        self.assertFalse(decision["terminal_ack_required"])
        self.assertEqual(["A1", "A2"], decision["checkpoint_ids"])

    def test_blocked_path_with_an_actionable_alternative_cannot_terminalize_job(self):
        decision = assess_job_progress(
            "ROADMAP_JOB",
            [
                {
                    "work_unit_id": "P5.1",
                    "status": "BLOCKED_PATH",
                    "remaining_authorized_paths": ["P5.3 official chain"],
                }
            ],
        )

        self.assertEqual("RUNNING", decision["outer_status"])
        self.assertEqual("CONTINUE", decision["action"])
        self.assertFalse(decision["terminal_ack_required"])

    def test_outer_blocked_requires_an_alternatives_exhausted_evidence_matrix(self):
        incomplete = assess_job_progress(
            "ROADMAP_JOB",
            [{"work_unit_id": "P5.1", "status": "BLOCKED_PATH"}],
            blocker_evidence={"blocked_prerequisite": "P5 breadth"},
        )
        complete = assess_job_progress(
            "ROADMAP_JOB",
            [{"work_unit_id": "P5.1", "status": "BLOCKED_PATH"}],
            blocker_evidence={
                "blocked_prerequisite": "P5/P7 Candidate-B breadth",
                "attempted_paths": ["P5.1 MOPS replay"],
                "unattempted_paths": [{"path": "P5.3", "reason": "official endpoint unavailable"}],
                "required_evidence_to_unblock": "a reproducible official or authorized semantic-equivalent chain",
                "no_other_productive_path": True,
            },
        )

        self.assertEqual("RUNNING", incomplete["outer_status"])
        self.assertEqual("BLOCKED", complete["outer_status"])
        self.assertTrue(complete["terminal_ack_required"])

    def test_pending_is_limited_to_an_explicit_reserved_user_decision(self):
        decision = assess_job_progress(
            "ROADMAP_JOB",
            [],
            reserved_user_decision="Freeze",
            reserved_user_decisions=["Freeze"],
        )

        self.assertEqual("PENDING", decision["outer_status"])
        self.assertTrue(decision["terminal_ack_required"] is False)

    def test_task_scope_preserves_legacy_single_task_terminal_behavior(self):
        decision = assess_job_progress(
            "TASK",
            [{"work_unit_id": "legacy-task", "status": "COMPLETE"}],
        )

        self.assertEqual("COMPLETE", decision["outer_status"])
        self.assertTrue(decision["terminal_ack_required"])

    def test_controller_has_no_planner_daemon_or_separate_authority(self):
        metadata = controller_metadata()

        self.assertEqual(['CENTRAL/SPEC.md','CENTRAL/ROADMAP.md','CENTRAL/MAINLINE_AUTHORIZATION.json',
                          'CENTRAL/ACTIVE_JOB_CONTRACT.json','TASK_DELTA'], metadata["decision_envelope"])
        self.assertFalse(metadata["background_service"])
        self.assertFalse(metadata["coordinator_planning"])

    def test_outer_blocker_evidence_requires_every_exhaustion_section(self):
        partial = "## Blocked prerequisite\n\nP5/P7 breadth\n"
        empty_sections = "\n".join(
            [
                "## Blocked prerequisite",
                "## Attempted in-envelope paths",
                "## Unattempted paths and disposition",
                "## Exact evidence needed to unblock",
                "## No other productive in-envelope path",
            ]
        )
        complete = """## Blocked prerequisite

P5/P7 Candidate-B breadth

## Attempted in-envelope paths

- P5.1 official replay

## Unattempted paths and disposition

- P5.3: official endpoint is unavailable

## Exact evidence needed to unblock

A reproducible official or authorized semantic-equivalent chain.

## No other productive in-envelope path

All presently authorized paths are either exhausted or need unavailable external evidence.
"""

        self.assertFalse(validate_blocker_evidence_text(partial))
        self.assertFalse(validate_blocker_evidence_text(empty_sections))
        self.assertTrue(validate_blocker_evidence_text(complete))

    def test_generic_terminal_rejects_incomplete_roadmap_lock_exhaustion_before_ack(self):
        # Universal BLOCKED closure integrity is independent of selected domain HOW.
        with tempfile.TemporaryDirectory() as temporary:
            root=Path(temporary);(root/'tools/.runtime/codex').mkdir(parents=True);(root/'CENTRAL').mkdir()
            shutil.copy2(ROOT/'tools/validate_terminal_evidence.ps1',root/'tools/validate_terminal_evidence.ps1')
            shutil.copy2(ROOT/'tools/job_controller.py',root/'tools/job_controller.py')
            (root/'CENTRAL/SKILL_ROUTING_POLICY.json').write_text('{}')
            (root/'tools/.runtime/codex/CODEX_INPUT.md').write_text('task_id: TASK\nexecution_scope: ROADMAP_JOB\n',encoding='utf-8')
            (root/'evidence.md').write_text('Task: TASK\nStatus: BLOCKED\n',encoding='utf-8')
            result=subprocess.run(['powershell','-NoProfile','-ExecutionPolicy','Bypass','-File',str(root/'tools/validate_terminal_evidence.ps1'),'-RepoPath',str(root),'-TaskId','TASK','-Status','BLOCKED','-Evidence','evidence.md'],capture_output=True,text=True)
            self.assertNotEqual(0,result.returncode)
            self.assertIn('NOT_TERMINAL:roadmap_job_blocker_evidence_incomplete',result.stdout+result.stderr)

    def test_active_authorities_define_job_scoped_continuation_without_a_daemon(self):
        from tools.job_authority import load_effective_authority
        from tools.workflow_policy_projection import canonical_contract

        authority = load_effective_authority(ROOT)
        policy_path = ROOT / "CENTRAL" / "WORKSPACE_POLICY.md"
        policy = policy_path.read_text(encoding="utf-8")
        projection, _ = canonical_contract(policy)
        continuation = projection["continuation"]

        self.assertEqual(3, authority["pointer"]["schema_version"])
        self.assertEqual("COMPOSED_CANONICAL", continuation["authority"])
        self.assertIs(continuation["task_complete_is_job_complete"], False)
        self.assertEqual("CODEX_SINGLE_WRITER", continuation["canonical_executor"])
        self.assertIn("Internal `COMPLETE` and `BLOCKED_PATH`", policy)
        self.assertIn("No daemon, watcher, background service", policy)


class ReservedDecisionReceiptTests(unittest.TestCase):
    """Real Git control-plane provenance, independent of executor activity."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / 'repo'; self.root.mkdir()
        self.remote = Path(self.temp.name) / 'remote.git'
        subprocess.run(['git','init','--bare',str(self.remote)],check=True,capture_output=True)
        self.git('init','-b','main'); self.git('config','user.name','Fixture')
        self.git('config','user.email','fixture@example.invalid')
        self.git('remote','add','origin',str(self.remote))
        (self.root/'seed').write_text('preserved')
        self.git('add','.'); self.git('commit','-m','fixture')
        self.base = self.git('rev-parse','HEAD')
        self.git('push','origin','main','HEAD:refs/heads/task/retired')
        self.git('checkout','-b','gpt-dispatch')
        (self.root/'CENTRAL').mkdir()
        inbox='status: READY\ntask_id: TASK\ndispatch_base_commit: '+self.base+'\n'
        (self.root/'CENTRAL/CODEX_INPUT.md').write_text(inbox,encoding='utf8')
        self.blob=self.git('hash-object','CENTRAL/CODEX_INPUT.md')
        self.request={'task_id':'TASK','pending_decision_id':'D1','input_blob':self.blob,
          'base_commit':self.base,'action':'DELETE_REF','target':'refs/heads/task/retired',
          'expected_current_identity':self.base,'proposed_identity':'ABSENT'}
        self.state('PENDING'); self.commit('pending reserved decision')
        self.pending=self.git('rev-parse','HEAD'); self.publish()

    def git(self,*args):
        return subprocess.check_output(['git',*args],cwd=self.root,text=True,encoding='utf8',stderr=subprocess.DEVNULL).strip()

    def commit(self,message):
        self.git('add','.'); self.git('commit','-m',message)

    def publish(self):
        self.git('push','origin','gpt-dispatch')

    def state(self,activity):
        import base64
        payload=base64.b64encode(json.dumps(self.request,sort_keys=True,separators=(',',':')).encode()).decode()
        (self.root/'CENTRAL/CODEX_JOB_STATE.md').write_text(
          'status: RUNNING\nexecutor_status: '+activity+'\ntask_id: TASK\nrunning_input_blob: '+self.blob+
          '\nrunning_main_base: '+self.base+'\npending_decision_b64: '+payload+'\n',encoding='utf8')

    def receipt(self,original_user_message=None,**changes):
        import hashlib
        directory=self.root/'DATA/Download/TASK'; directory.mkdir(parents=True,exist_ok=True)
        authority={**self.request,'decision':'APPROVE','kind':'USER_EXPLICIT_RESERVED_DECISION',
          'original_user_message':original_user_message or 'APPROVE TASK D1 DELETE_REF refs/heads/task/retired '+self.base+' ABSENT'}
        raw=(json.dumps(authority,sort_keys=True)+'\n').encode()
        (directory/'user-authority-D1.json').write_bytes(raw)
        receipt={**self.request,'schema_version':1,'decision':'APPROVE',
          'pending_dispatch_commit':self.pending,
          'request_sha256':hashlib.sha256(json.dumps(self.request,sort_keys=True,separators=(',',':')).encode()).hexdigest(),
          'user_authority_evidence':{'path':'DATA/Download/TASK/user-authority-D1.json',
            'sha256':hashlib.sha256(raw).hexdigest()}}
        receipt.update(changes)
        (directory/'reserved-decision-D1.json').write_text(json.dumps(receipt),encoding='utf8')
        self.commit('coordinator exact decision publication'); self.publish()

    def verify(self,request=None):
        from tools import job_controller
        verifier=getattr(job_controller,'verify_reserved_action',None)
        self.assertTrue(callable(verifier),'Missing fail-closed reserved-action receipt seam')
        return verifier(self.root,request or self.request)

    def test_pending_to_active_without_receipt_cannot_approve(self):
        self.state('ACTIVE'); self.commit('generic Continue'); self.publish()
        result=self.verify(); self.assertEqual('STOP',result['decision'])

    def test_executor_local_user_approved_claim_is_not_remote_authority(self):
        directory=self.root/'DATA/Download/TASK'; directory.mkdir(parents=True)
        (directory/'reserved-decision-D1.json').write_text(json.dumps({**self.request,'decision':'APPROVE'}))
        self.assertEqual('STOP',self.verify()['decision'])

    def test_exact_coordinator_receipt_allows_only_the_named_action(self):
        self.receipt(); self.state('ACTIVE'); self.commit('resume'); self.publish()
        result=self.verify(); self.assertEqual('PASS',result['decision'],result)
        self.assertEqual(self.base,self.git('ls-remote','origin','refs/heads/task/retired').split()[0])

    def test_mismatched_action_ref_or_sha_denied(self):
        self.receipt()
        for key,value in [('action','FORCE_UPDATE_REF'),('target','refs/heads/main'),
                          ('expected_current_identity','a'*40),('proposed_identity','b'*40)]:
            with self.subTest(key=key):
                self.assertEqual('STOP',self.verify({**self.request,key:value})['decision'])

    def test_denied_receipt_does_not_approve(self):
        self.receipt(decision='DENY'); self.assertEqual('STOP',self.verify()['decision'])

    def test_stale_pending_generation_denied(self):
        self.receipt(); self.request={**self.request,'pending_decision_id':'D2'}
        self.state('ACTIVE'); self.commit('new pending generation'); self.publish()
        self.assertEqual('STOP',self.verify()['decision'])

    def test_changed_live_target_denied(self):
        self.receipt(); (self.root/'seed').write_text('new identity')
        self.commit('different target'); self.git('push','origin','HEAD:refs/heads/task/retired')
        self.assertEqual('STOP',self.verify()['decision'])

    def test_receipt_introduced_after_active_resume_denied(self):
        self.state('ACTIVE'); self.commit('continue without approval'); self.publish()
        self.receipt(); self.assertEqual('STOP',self.verify()['decision'])

    def test_generic_continue_as_user_authority_denied(self):
        self.receipt(original_user_message='Continue')
        self.assertEqual('STOP',self.verify()['decision'])

    def test_receipt_cannot_be_republished_under_another_task(self):
        self.receipt(task_id='OTHER'); self.assertEqual('STOP',self.verify()['decision'])

    def test_changed_current_user_authority_invalidates_old_receipt(self):
        self.receipt()
        p=self.root/'DATA/Download/TASK/user-authority-D1.json'
        d=json.loads(p.read_text());d['decision']='DENY';p.write_text(json.dumps(d))
        self.commit('coordinator revokes original user evidence');self.publish()
        self.assertEqual('STOP',self.verify()['decision'])

    def test_malformed_remote_receipt_returns_stop(self):
        self.receipt()
        p=self.root/'DATA/Download/TASK/reserved-decision-D1.json';p.write_text('null')
        self.commit('malformed receipt');self.publish()
        self.assertEqual('STOP',self.verify()['decision'])

    def test_supervisor_never_turns_activity_into_reserved_action_authority(self):
        from tools.job_controller import resolve_supervisor_action
        state={'status':'RUNNING','executor_status':'ACTIVE','task_id':'TASK','mainline_job':'JOB4_5',
               'base_commit':'base','expected_base_commit':'base','input_hash':'input','expected_input_hash':'input'}
        authority={'job':'JOB4_5','job_active':True,'spec':{},'job_rules':{},'pointer':{},'authorization':{}}
        result=resolve_supervisor_action(state,authority,{'reserved_action':self.request,'user_approved':True})
        self.assertEqual('USER_GATE',result['action'])


if __name__ == "__main__":
    unittest.main()
