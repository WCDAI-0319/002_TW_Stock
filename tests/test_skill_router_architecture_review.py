import copy
import json
import subprocess
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import skill_router  # noqa: E402


POLICY_PATH = ROOT / "CENTRAL" / "SKILL_ROUTING_POLICY.json"
PREFLIGHT = ROOT / "tools" / "do_job_preflight.ps1"


class SkillRouterTests(unittest.TestCase):
    def setUp(self):
        self.policy = skill_router.load_policy(POLICY_PATH)
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.global_root = self.root / "global"
        for name in {
            "diagnosing-bugs", "tdd", "implement", "code-review",
            "grill-with-docs", "grill-me", "to-spec", "to-tickets",
            "improve-codebase-architecture",
        }:
            path = self.global_root / name
            path.mkdir(parents=True)
            (path / "SKILL.md").write_text(f"# {name}\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def _resolve(self, metadata):
        return skill_router.resolve_skill_chain(
            metadata, self.policy, self.root, self.global_root
        )

    def test_each_explicit_router_class_has_the_required_chain(self):
        expected = {
            "bug": ["diagnosing-bugs", "tdd", "implement", "code-review"],
            "code_workflow": ["implement", "tdd", "code-review"],
            "architecture_decision": ["improve-codebase-architecture"],
            "large_feature": ["implement", "tdd", "code-review"],
            "documentation": [],
            "architecture_review": ["improve-codebase-architecture"],
        }
        for task_class, names in expected.items():
            with self.subTest(task_class=task_class):
                chain = self._resolve({"task_class": task_class})
                self.assertEqual(names, [item.name for item in chain])

    def test_governance_bundles_resolve_existing_project_skills(self):
        for task_class in ("governance_audit", "governance_repair", "repository_cleanup", "architecture_cleanup"):
            with self.subTest(task_class=task_class):
                for token in self.policy["project_primary_skills"][task_class]:
                    path = self.root / token
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("# test skill\n", encoding="utf-8")
                chain = self._resolve({"task_class": task_class,"use_skills":', '.join(self.policy['project_primary_skills'][task_class])})
                self.assertEqual(list(dict.fromkeys(self.policy["governance_skill_bundles"][task_class])),
                                 [item.name for item in chain])

    def test_research_data_keeps_project_skills_primary(self):
        for relative in ("SKILLS/research/SKILL.md", "SKILLS/data/SKILL.md"):
            path = self.root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("# project\n", encoding="utf-8")
        chain = self._resolve({"task_class": "research_data",'use_skills':'SKILLS/research/SKILL.md, SKILLS/data/SKILL.md'})
        self.assertEqual(
            ["SKILLS/research/SKILL.md", "SKILLS/data/SKILL.md"],
            [item.record for item in chain],
        )

    def test_explicit_override_and_addition_are_deterministic(self):
        chain = self._resolve(
            {
                "task_class": "documentation",
                "skill_route_override": "bug",
                "additional_skills": "global:grill-me",
            }
        )
        self.assertEqual(
            ["diagnosing-bugs", "tdd", "implement", "code-review", "grill-me"],
            [item.name for item in chain],
        )

    def test_explicit_project_procedure_precedes_global_execution_methods(self):
        for name in ('research','optimize','validation'):
            local = self.root / 'SKILLS' / name / 'SKILL.md'
            local.parent.mkdir(parents=True)
            local.write_text('# '+name+'\n',encoding='utf-8')
        chain = self._resolve({'task_class':'optimize','skill_route_override':'code_workflow',
                              'use_skills':'SKILLS/research/SKILL.md, SKILLS/optimize/SKILL.md, SKILLS/validation/SKILL.md'})
        self.assertEqual(['research','optimize','validation'],[item.name for item in chain[:3]])
        self.assertEqual(['implement','tdd','code-review'],[item.name for item in chain[3:]])

    def test_codex_router_does_not_auto_create_gpt_planning_flow(self):
        for task_class in ("architecture_decision", "large_feature"):
            with self.subTest(task_class=task_class):
                names = [item.name for item in self._resolve({"task_class": task_class})]
                self.assertFalse({"grill-with-docs", "to-spec", "to-tickets"} & set(names))

    def test_missing_required_skill_fails_closed(self):
        (self.global_root / "tdd" / "SKILL.md").unlink()
        with self.assertRaises(skill_router.RoutingError):
            self._resolve({"task_class": "code_workflow"})

    def test_project_local_exact_name_precedes_global_without_substitution(self):
        local = self.root / "SKILLS" / "tdd" / "SKILL.md"
        local.parent.mkdir(parents=True)
        local.write_text("# local tdd\n", encoding="utf-8")
        chain = self._resolve({"task_class": "code_workflow"})
        tdd = next(item for item in chain if item.name == "tdd")
        self.assertEqual("SKILLS/tdd/SKILL.md", tdd.record)


class ArchitectureReviewTriggerTests(unittest.TestCase):
    NOW = datetime(2026, 9, 19, 2, 0, tzinfo=timezone.utc)

    @staticmethod
    def _state(**changes):
        state = {
            "schema_version": 1,
            "last_architecture_review_at": "2026-09-12T02:00:00Z",
            "qualifying_dispatch_count_since_review": 0,
            "counted_task_ids_since_review": [],
            "last_reviewed_roadmap_phase": "JOB2",
            "last_architecture_review_task_id": "ARCH-OLD",
            "last_architecture_review_main_sha": "a" * 40,
        }
        state.update(changes)
        return state

    def test_49_to_50_prospectively_marks_due_without_blocking(self):
        state = self._state(
            last_architecture_review_at=(self.NOW - timedelta(days=6)).isoformat().replace("+00:00", "Z"),
            qualifying_dispatch_count_since_review=49,
            counted_task_ids_since_review=[f"TASK-{i}" for i in range(49)],
        )
        gate = skill_router.evaluate_architecture_gate(
            state, "JOB2", "code_workflow", self.NOW
        )
        self.assertFalse(gate.required)
        self.assertTrue(gate.due)
        self.assertEqual(["dispatch_count"], gate.reasons)

    def test_six_days_does_not_trigger_but_seven_days_does(self):
        state = self._state(last_architecture_review_at=(self.NOW - timedelta(days=6)).isoformat().replace("+00:00", "Z"))
        self.assertFalse(skill_router.evaluate_architecture_gate(state, "JOB2", "code_workflow", self.NOW).required)
        state["last_architecture_review_at"] = (self.NOW - timedelta(days=7)).isoformat().replace("+00:00", "Z")
        gate = skill_router.evaluate_architecture_gate(state, "JOB2", "code_workflow", self.NOW)
        self.assertFalse(gate.required)
        self.assertTrue(gate.due)
        self.assertEqual(["calendar_age"], gate.reasons)

    def test_phase_transition_marks_due_without_blocking_new_phase_work(self):
        state = self._state()
        gate = skill_router.evaluate_architecture_gate(state, "JOB3", "research_data", self.NOW)
        self.assertFalse(gate.required)
        self.assertTrue(gate.due)
        self.assertIn("roadmap_phase", gate.reasons)
        review_gate = skill_router.evaluate_architecture_gate(state, "JOB3", "architecture_review", self.NOW)
        self.assertFalse(review_gate.required)
        self.assertFalse(review_gate.due)

    def test_simultaneous_triggers_coalesce_to_one_required_review(self):
        state = self._state(
            last_architecture_review_at=(self.NOW - timedelta(days=7)).isoformat().replace("+00:00", "Z"),
            qualifying_dispatch_count_since_review=49,
            counted_task_ids_since_review=[f"TASK-{i}" for i in range(49)],
        )
        gate = skill_router.evaluate_architecture_gate(state, "JOB3", "code_workflow", self.NOW)
        self.assertFalse(gate.required)
        self.assertTrue(gate.due)
        self.assertEqual({"calendar_age", "dispatch_count", "roadmap_phase"}, set(gate.reasons))
        self.assertEqual(0, gate.review_jobs_required)

    def test_terminal_transition_counts_unique_locks_but_not_review_itself(self):
        state = self._state()
        first = skill_router.apply_terminal_transition(
            copy.deepcopy(state), {"task_id": "TASK-1", "task_class": "documentation"}, "COMPLETE", "JOB2", self.NOW
        )
        replay = skill_router.apply_terminal_transition(
            copy.deepcopy(first), {"task_id": "TASK-1", "task_class": "documentation"}, "COMPLETE", "JOB2", self.NOW
        )
        self.assertEqual(1, replay["qualifying_dispatch_count_since_review"])
        reset = skill_router.apply_terminal_transition(
            replay, {"task_id": "ARCH-NEW", "task_class": "architecture_review"}, "COMPLETE", "JOB3", self.NOW
        )
        self.assertEqual(0, reset["qualifying_dispatch_count_since_review"])
        self.assertEqual([], reset["counted_task_ids_since_review"])
        self.assertEqual("JOB3", reset["last_reviewed_roadmap_phase"])
        self.assertEqual("ARCH-NEW", reset["last_architecture_review_task_id"])
        next_task_gate = skill_router.evaluate_architecture_gate(
            reset, "JOB3", "code_workflow", self.NOW + timedelta(minutes=1), task_id="TASK-A"
        )
        self.assertFalse(next_task_gate.required)
        self.assertNotIn("unreviewed_baseline", next_task_gate.reasons)
        bound = skill_router.bind_review_main_sha(reset, "ARCH-NEW", "b" * 40)
        replay = skill_router.apply_terminal_transition(
            copy.deepcopy(bound), {"task_id": "ARCH-NEW", "task_class": "architecture_review"}, "COMPLETE", "JOB3", self.NOW + timedelta(minutes=1)
        )
        self.assertEqual(bound, replay)

    def test_identical_terminal_retry_does_not_retimestamp_an_existing_due_gate(self):
        state = self._state(
            schema_version=2,
            qualifying_dispatch_count_since_review=1,
            counted_task_ids_since_review=["TASK-1"],
            architecture_review_due=True,
            architecture_review_due_reasons=["roadmap_phase"],
            architecture_review_due_at="2026-09-19T02:00:00Z",
        )

        replay = skill_router.apply_terminal_transition(
            copy.deepcopy(state),
            {"task_id": "TASK-1", "task_class": "research_data"},
            "COMPLETE",
            "JOB3",
            self.NOW + timedelta(minutes=5),
            due_reasons=["roadmap_phase"],
        )

        self.assertEqual(state, replay)

    def test_review_transition_has_no_automatic_refactor_action(self):
        state = self._state()
        transition = skill_router.describe_review_completion(
            state, {"task_id": "ARCH-NEW", "task_class": "architecture_review"}, "COMPLETE", "JOB2", self.NOW
        )
        self.assertEqual("review_only", transition["mode"])
        self.assertEqual([], transition["automatic_refactor_actions"])
        self.assertEqual("separate_dispatch_with_user_authorization", transition["next_job_plan_policy"])


class PreflightSkillRouterIntegrationTests(unittest.TestCase):
    def test_fixture_resolves_methods_without_any_host_global_installation(self):
        from tools.skill_router import resolve_skill_chain,load_policy
        temporary, repo, base = self._fixture(ArchitectureReviewTriggerTests._state())
        with temporary, tempfile.TemporaryDirectory() as empty_global:
            chain=resolve_skill_chain({'task_class':'code_workflow'},load_policy(POLICY_PATH),repo,Path(empty_global))
            self.assertEqual(['SKILLS/implement/SKILL.md','SKILLS/tdd/SKILL.md','SKILLS/code-review/SKILL.md'],[s.record for s in chain])

    def _git(self, repo: Path, *args: str) -> str:
        result = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stderr)
        return result.stdout.strip()

    def _fixture(self, state: dict) -> tuple[tempfile.TemporaryDirectory, Path, str]:
        temporary = tempfile.TemporaryDirectory()
        repo = Path(temporary.name)
        self._git(repo, "init", "-b", "main")
        self._git(repo, "config", "user.email", "test@example.invalid")
        self._git(repo, "config", "user.name", "Router Test")
        (repo / "CENTRAL").mkdir()
        (repo / "CENTRAL" / "MAINLINE_AUTHORIZATION.json").write_text(
            '{"mainline_job":"JOB2","uses_2026_outcomes":false}', encoding="utf-8"
        )
        (repo / "CENTRAL" / "ACTIVE_JOB_CONTRACT.json").write_text(
            '{"task_id":"ROUTER-TEST","status":"ACTIVE","mainline_job":"JOB2","uses_2026_outcomes":false}',
            encoding="utf-8",
        )
        (repo / "CENTRAL" / "ROADMAP.md").write_text("# Roadmap\n\n## Job 2 - Fixture\n", encoding="utf-8")
        (repo / "CENTRAL" / "SKILL_ROUTING_POLICY.json").write_text(
            POLICY_PATH.read_text(encoding="utf-8"), encoding="utf-8"
        )
        (repo / "CENTRAL" / "ARCHITECTURE_REVIEW_STATE.json").write_text(
            json.dumps(state), encoding="utf-8"
        )
        (repo / "tools").mkdir()
        shutil.copy2(ROOT / "tools" / "skill_router.py", repo / "tools" / "skill_router.py")
        # Host installation is not test authority. Exercise the supported exact
        # project-local method precedence with disposable fixture-only sources.
        for name in ('implement','tdd','code-review'):
            method=repo/'SKILLS'/name/'SKILL.md'
            method.parent.mkdir(parents=True)
            method.write_text('# '+name+'\nDisposable supporting-method fixture.\n',encoding='utf-8')
        (repo / "CENTRAL" / "CODEX_INPUT.md").write_text("status: COMPLETE\n", encoding="utf-8")
        (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text("status: COMPLETE\n", encoding="utf-8")
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-m", "base")
        base = self._git(repo, "rev-parse", "HEAD")
        remote = repo.parent / f"{repo.name}-origin.git"
        self._git(repo, "init", "--bare", str(remote))
        self._git(repo, "remote", "add", "origin", str(remote))
        self._git(repo, "push", "origin", "main")
        self._git(repo, "checkout", "-b", "gpt-dispatch")
        input_text = (
            "status: READY\n"
            "task_id: ROUTER-TEST\n"
            "target_repo: test/repo\n"
            "target_branch: main\n"
            f"dispatch_base_commit: {base}\n"
            "mainline_job: JOB2\n"
            "uses_2026_outcomes: false\n"
            "task_class: code_workflow\n"
            "job_contract: CENTRAL/ACTIVE_JOB_CONTRACT.json\n"
        )
        (repo / "CENTRAL" / "CODEX_INPUT.md").write_text(input_text, encoding="utf-8")
        blob = self._git(repo, "hash-object", "CENTRAL/CODEX_INPUT.md")
        (repo / "CENTRAL" / "CODEX_JOB_STATE.md").write_text(
            "status: READY\n"
            "task_id: ROUTER-TEST\n"
            "input_path: CENTRAL/CODEX_INPUT.md\n"
            f"input_hash_or_blob: {blob}\n"
            f"dispatch_base_commit: {base}\n",
            encoding="utf-8",
        )
        self._git(repo, "add", "-A")
        self._git(repo, "commit", "-m", "dispatch")
        self._git(repo, "push", "origin", "gpt-dispatch")
        self._git(repo, "checkout", "main")
        return temporary, repo, base

    def _preflight(self, repo: Path, base: str) -> tuple[int, dict]:
        result = subprocess.run(
            [
                "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(PREFLIGHT),
                "-RepoPath", str(repo), "-SkipPull", "-BeforeHead", base, "-TestMode",
            ],
            cwd=repo,
            capture_output=True,
            text=True,
        )
        return result.returncode, json.loads(result.stdout)

    def test_preflight_records_resolved_chain_on_running_lock(self):
        state = ArchitectureReviewTriggerTests._state(
            last_architecture_review_at="2026-09-19T00:00:00Z",
            last_reviewed_roadmap_phase="JOB2",
        )
        temporary, repo, base = self._fixture(state)
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            locked = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            self.assertIn("skill_route_class: code_workflow", locked)
            self.assertIn("resolved_skill_chain: SKILLS/implement/SKILL.md|SKILLS/tdd/SKILL.md|SKILLS/code-review/SKILL.md", locked)

    def test_unreviewed_baseline_marks_due_and_allows_a_non_review_lock(self):
        temporary, repo, base = self._fixture(
            ArchitectureReviewTriggerTests._state(
                last_architecture_review_at=None,
                last_reviewed_roadmap_phase=None,
                last_architecture_review_task_id=None,
                last_architecture_review_main_sha=None,
            )
        )
        with temporary:
            code, payload = self._preflight(repo, base)
            self.assertEqual(0, code, payload)
            self._git(repo, "fetch", "origin", "gpt-dispatch")
            locked = self._git(repo, "show", "origin/gpt-dispatch:CENTRAL/CODEX_JOB_STATE.md")
            self.assertIn("architecture_review_triggers: unreviewed_baseline", locked)

    def test_partial_routing_stack_fails_closed(self):
        temporary, repo, base = self._fixture(ArchitectureReviewTriggerTests._state())
        with temporary:
            (repo / "CENTRAL" / "SKILL_ROUTING_POLICY.json").unlink()
            code, payload = self._preflight(repo, base)
            self.assertNotEqual(0, code)
            self.assertIn("required routing file missing", payload["reason"])

    def test_roadmap_phase_identity_requires_a_stable_job_heading(self):
        with tempfile.TemporaryDirectory() as root:
            roadmap = Path(root) / "ROADMAP.md"
            roadmap.write_text("# Roadmap\n\n## Job 2 - Portfolio\n## Job 4 - Integration\n## Job 4.5 - Execution\n", encoding="utf-8")
            skill_router.validate_roadmap_phase(roadmap, "JOB2")
            skill_router.validate_roadmap_phase(roadmap, "JOB4")
            skill_router.validate_roadmap_phase(roadmap, "JOB4_5")
            for invalid in ("JOB3", "JOB4_6", "JOB4_5_1", "JOB4.5"):
                with self.subTest(invalid=invalid), self.assertRaises(skill_router.RoutingError):
                    skill_router.validate_roadmap_phase(roadmap, invalid)



class GovernanceBoundaryReviewTests(unittest.TestCase):
    def test_completed_embedded_review_does_not_self_count_or_rearm_cached_due(self):
        now=ArchitectureReviewTriggerTests.NOW
        state=ArchitectureReviewTriggerTests._state()
        reviewed=skill_router.apply_terminal_transition(copy.deepcopy(state),
            {'task_id':'GOVAUTO2','task_class':'architecture_review'},'COMPLETE','JOB4_5',now)
        reviewed=skill_router.bind_review_main_sha(reviewed,'GOVAUTO2','a'*40)
        terminal=skill_router.apply_terminal_transition(copy.deepcopy(reviewed),
            {'task_id':'GOVAUTO2','task_class':'governance_repair'},'COMPLETE','JOB4_5',now,
            due_reasons=['roadmap_phase'])
        self.assertEqual(reviewed,terminal)
        self.assertFalse(terminal['architecture_review_due'])
        self.assertEqual(0,terminal['qualifying_dispatch_count_since_review'])

class CommittedTaskSparseRecoveryTests(unittest.TestCase):
    def fixture(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        root=Path(temp.name)/'repo';root.mkdir()
        def git(*args):return subprocess.check_output(['git',*args],cwd=root,text=True,stderr=subprocess.DEVNULL).strip()
        git('init','-b','main');git('config','user.name','Fixture');git('config','user.email','fixture@example.invalid')
        def write(p,d):
            dest=root/p;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(d),encoding='utf8')
        skills='SKILLS/workspace-hygiene/SKILL.md, SKILLS/rule_audit/SKILL.md, SKILLS/backup/SKILL.md'
        metadata={'task_id':'CURRENT','status':'COMPLETE','task_class':'governance_repair','dispatch_base_commit':'b'*40,
          'input_blob':'a'*40,'use_skills':skills,'scope_paths':'CENTRAL/WORKSPACE_POLICY.md','task_actions':'RAW_REPRESENTATION_MUTATION'}
        write('CENTRAL/SKILL_ROUTING_POLICY.json',json.loads(POLICY_PATH.read_text(encoding='utf8')))
        pointer={'task_id':'CURRENT','status':'COMPLETE','base_commit':'b'*40,'current_task':metadata,
          'terminal_manifest':'DATA/derived/current/terminal_manifest.json','terminal_evidence':'RESULTS/CURRENT.md'}
        write('CENTRAL/ACTIVE_JOB_CONTRACT.json',pointer)
        package={'task_id':'CURRENT','status':'COMPLETE','base_commit':'b'*40,'authorized_input_blob':'a'*40,
          'backup_manifest':'HISTORY/backup/current/manifest.json'}
        write(pointer['terminal_manifest'],package)
        write(package['backup_manifest'],{'task_id':'CURRENT','base_commit':'b'*40,'input_blob':'a'*40,'files':[]})
        write('HISTORY/backup/current/original.json',{'original':True})
        write('DATA/derived/other/keep-cold.json',{'other':True})
        (root/'RESULTS').mkdir();(root/'RESULTS/CURRENT.md').write_text('Task: CURRENT\nStatus: COMPLETE\n')
        git('add','.');git('commit','-m','fixture')
        git('sparse-checkout','set','--no-cone','/CENTRAL/','/RESULTS/')
        return root,git,write,pointer,package

    def recover(self,root):
        function=getattr(skill_router,'prepare_ci_recovery',None)
        self.assertTrue(callable(function),'Missing exact committed task artifact recovery')
        return function(root)

    def test_fresh_sparse_checkout_recovers_only_current_receipt_and_backup(self):
        root,git,write,pointer,package=self.fixture()
        self.assertFalse((root/pointer['terminal_manifest']).exists())
        result=self.recover(root);self.assertEqual('PASS',result['status'])
        self.assertTrue((root/pointer['terminal_manifest']).is_file())
        self.assertTrue((root/'HISTORY/backup/current/original.json').is_file())
        self.assertFalse((root/'DATA/derived/other/keep-cold.json').exists())

    def test_foreign_backup_binding_fails_closed(self):
        root,git,write,pointer,package=self.fixture()
        git('sparse-checkout','disable')
        write(package['backup_manifest'],{'task_id':'FOREIGN','base_commit':'b'*40,'input_blob':'a'*40,'files':[]})
        git('add','.');git('commit','-m','foreign rollback binding')
        git('sparse-checkout','set','--no-cone','/CENTRAL/','/RESULTS/')
        with self.assertRaises(ValueError):self.recover(root)

    def test_untracked_or_traversing_manifest_pointer_is_rejected(self):
        root,git,write,pointer,package=self.fixture()
        pointer['terminal_manifest']='DATA/derived/current/../../untracked.json'
        write('CENTRAL/ACTIVE_JOB_CONTRACT.json',pointer)
        git('add','CENTRAL/ACTIVE_JOB_CONTRACT.json');git('commit','-m','invalid committed task pointer')
        with self.assertRaises(ValueError):self.recover(root)


if __name__ == "__main__":
    unittest.main()
