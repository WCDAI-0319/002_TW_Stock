import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from tools import dispatch_legacy_cutover as cutover
from tools.dispatch_transaction import Control, GitDispatch, INPUT_PATH, STATE_PATH, blob_id, render_header
from tools.dispatch_legacy_cutover import retry_accounting
from tools.dispatch_002_authority import verify_cancellation_authority


WRITER = "11111111-1111-7111-8111-111111111111"


def command(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE).decode().strip()


class CutoverTransport(unittest.TestCase):
    def setUp(self):
        fixture = TemporaryDirectory()
        self.addCleanup(fixture.cleanup)
        home = Path(fixture.name)
        bare, self.work = home/"remote.git", home/"writer"
        command(home, "init", "--bare", "--initial-branch=main", str(bare))
        command(home, "clone", str(bare), str(self.work))
        command(self.work, "config", "user.name", "Fixture Writer")
        command(self.work, "config", "user.email", "fixture@example.invalid")
        (self.work/"README.md").write_text("synthetic 002 no-data checkout\n", encoding="utf-8")
        command(self.work, "add", "README.md")
        command(self.work, "commit", "-m", "fixture")
        command(self.work, "push", "origin", "main")
        self.git = GitDispatch(self.work)
        self.base = self.git.remote_main()

    def published(self, task="GOV-NATIVE-CONTROLLED"):
        return Control.publish(f"task_id: {task}\n\n## Exact intent\nRead metadata only.\n".encode(),
                               writer=WRITER, checkout=self.work.as_posix(), base=self.base)

    def test_legacy_exit_before_first_native_publish_and_exact_ci_completion(self):
        legacy, smoke = cutover.CUTOVER, cutover.CUTOVER_SMOKE
        checkout = self.work.as_posix()
        plan = f"TEMPORARY/{legacy}/execution-plan.json"
        ingress = f"DATA/Download/{legacy}.md"
        result = f"RESULTS/{legacy}.json"
        report = f"RESULTS/{smoke}/REPORT.md"
        legacy_input = render_header({"status": "READY", "task_id": legacy})
        input_oid = blob_id(legacy_input)
        before = {"status": "RUNNING", "task_id": legacy, "execution_plan_path": plan,
                  "running_input_blob": input_oid, "running_main_base": self.base,
                  "target_repo": cutover.REPOSITORY, "executor_thread_id": WRITER,
                  "execution_checkout": checkout}
        lock = self.git.make_commit(self.base, {INPUT_PATH: legacy_input,
            STATE_PATH: render_header(before), plan: b"{}\n", ingress: b"fixture authority\n"}, "legacy lock")
        anchor_input = render_header({"task_id": legacy})
        anchor = self.git.make_commit(self.base, {INPUT_PATH: anchor_input,
            STATE_PATH: render_header({"status": "CUTOVER_STAGED", "task_id": legacy,
                "input_blob_sha": blob_id(anchor_input), "legacy_lock": lock, "legacy_input_blob": input_oid}),
            result: json.dumps({"task_id": legacy, "status": "COMPLETE", "original_lock_commit": lock,
                "authorized_input_blob": input_oid, "base_commit": self.base,
                "executor_thread_id": WRITER}).encode()}, "stage candidate")
        self.git.push_exact(anchor, self.base)
        command(self.work, "merge", "--ff-only", anchor)
        command(self.work, "push", "origin", f"{lock}:{cutover.LEGACY_REF}")
        request = self.work.parent / "smoke-input.md"
        request.write_bytes(render_header({"task_id": smoke, "mainline_job": "JOB4_5", "task_kind": "governance",
            "uses_2026_outcomes": "false", "work_class": "L4", "user_authority": input_oid,
            "scope_paths": report, "expected_deliverable": "Verify the native handoff receipt",
            "roadmap_alignment": "Job 4.5 closure handoff verification"}))

        def call(action, head, **fields):
            input_blob, state_blob = self.git.pair(head)
            args = dict(repo=self.work, action=action, expect_main=head, expect_input=input_blob,
                        expect_state=state_blob, input=request, writer=WRITER, checkout=checkout,
                        source=None, stop=None, authority=None)
            args.update(fields)
            return cutover.transact(SimpleNamespace(**args), ci_check=ci)

        ci = Mock(return_value={"status": "PASS", "sha": anchor, "run_id": 1})
        with patch.multiple(cutover, CUTOVER_LOCK=lock, CUTOVER_INPUT=input_oid, CUTOVER_BASE=self.base,
                            CUTOVER_WRITER=WRITER, CUTOVER_CHECKOUT=checkout), \
             patch.object(cutover, "authorize_input", return_value=[report]), \
             patch.dict(os.environ, CODEX_THREAD_ID=WRITER), \
             patch.object(cutover, "verify_native_invocation"), \
             patch.object(cutover, "verify_native_writer", return_value=(checkout, {"turn_id": "fixture-turn"})):
            with self.assertRaisesRegex(ValueError, "LEGACY_EXACT_RETIREMENT_REQUIRED"):
                call("publish", anchor)
            ci.assert_not_called()
            ack = {key: value for key, value in before.items() if key not in {"running_input_blob", "running_main_base"}}
            ack["status"] = "COMPLETE"
            terminal = {key: value for key, value in ack.items() if key != "execution_plan_path"}
            terminal["execution_plan_terminal_reference"] = f"{anchor}:{result}#execution_plan"
            complete_input = render_header({"status": "COMPLETE", "task_id": legacy})

            def commit_ack(input_bytes):
                command(self.work, "checkout", "--detach", lock)
                (self.work/INPUT_PATH).write_bytes(input_bytes)
                (self.work/STATE_PATH).write_bytes(render_header(ack))
                command(self.work, "rm", ingress)
                command(self.work, "add", INPUT_PATH, STATE_PATH)
                command(self.work, "commit", "-m", "fixture ACK")
                return command(self.work, "rev-parse", "HEAD")

            def retire(ack_oid, ref):
                command(self.work, "checkout", "--detach", ack_oid)
                (self.work/STATE_PATH).write_bytes(render_header(terminal))
                command(self.work, "rm", plan)
                command(self.work, "add", STATE_PATH)
                command(self.work, "commit", "-m", "fixture retirement")
                command(self.work, "push", "origin", f"HEAD:{ref}")
                command(self.work, "checkout", "main")

            for index, malformed_input in enumerate((legacy_input, complete_input + b"\nChanged intent.\n")):
                with self.subTest(legacy_ack=index):
                    partial_ref = f"refs/heads/partial-ack-{index}"
                    retire(commit_ack(malformed_input), partial_ref)
                    with patch.object(cutover, "LEGACY_REF", partial_ref), \
                         self.assertRaisesRegex(ValueError, "LEGACY_ACK_INPUT_OR_DELTA_MISMATCH"):
                        call("publish", anchor)
                    ci.assert_not_called()
            ack_oid = commit_ack(complete_input)
            command(self.work, "push", "origin", f"{ack_oid}:{cutover.LEGACY_REF}")
            command(self.work, "checkout", "main")
            with self.assertRaisesRegex(ValueError, "LEGACY_EXACT_RETIREMENT_REQUIRED"):
                call("publish", anchor)
            retire(ack_oid, cutover.LEGACY_REF)
            ci.return_value = {"status": "PASS", "sha": self.base, "run_id": 1}
            with self.assertRaisesRegex(ValueError, "LEGACY_EXACT_SOURCE_CI_REQUIRED"):
                call("publish", anchor)
            ci.return_value = {"status": "PASS", "sha": anchor, "run_id": 1}
            published = call("publish", anchor)["main"]
            command(self.work, "merge", "--ff-only", published)
            running = call("admit", published)["main"]
            command(self.work, "merge", "--ff-only", running)
            (self.work/report).write_text("Fixture only.\n", encoding="utf8")
            command(self.work, "add", report)
            command(self.work, "commit", "-m", "fixture result")
            with self.assertRaisesRegex(ValueError, "CUTOVER_SMOKE_NATIVE_RECEIPT_REQUIRED"):
                call("source", running)
            wrong_binding = {'packet':{'admitted_control':{'main':anchor}},'call':{},'receipt':{}}
            (self.work/report).write_text('```native-smoke\n'+json.dumps(wrong_binding)+'\n```\n',encoding='utf8')
            command(self.work,'add',report)
            command(self.work,'commit','--amend','--no-edit')
            with self.assertRaisesRegex(ValueError, 'CUTOVER_SMOKE_ADMISSION_BINDING_MISMATCH'):
                call('source',running)
            with patch.object(cutover, "verify_smoke_source") as fixture_host:
                source = call("source", running)["main"]
                with self.assertRaisesRegex(ValueError, "EXACT_NATIVE_WRITER_STOP_REQUIRED"):
                    call("complete", source, source=source, stop="fixture stop")
                with self.assertRaisesRegex(ValueError, "CUTOVER_SMOKE_SOURCE_NOT_CURRENT"):
                    call("complete", source, source=running, stop="native-writer-turn/fixture-turn")
                ci.return_value = {"status": "PASS", "sha": source, "run_id": 2}
                complete = call("complete", source, source=source, stop="native-writer-turn/fixture-turn")["main"]
                self.assertEqual(fixture_host.call_count, 2)
            self.assertEqual(self.git.read(complete).state["completion_sha"], source)
            self.assertEqual(self.git.read(complete).task["source_ci_run"], "2")
            self.assertEqual({self.git.pair(commit)[0] for commit in (published, running, source, complete)},
                             {self.git.pair(published)[0]})

    def test_remote_competition_accepts_one_exact_child(self):
        proposals = [self.published("GOV-CONTROLLED-ONE"), self.published("GOV-CONTROLLED-TWO")]
        def compete(control):
            try:
                return self.git.publish_control(self.base, control, control.state["task_id"])
            except ValueError as exc:
                self.assertIn(str(exc), {"STALE_MAIN", "PUBLICATION_UNKNOWN"})
                return None
        with concurrent.futures.ThreadPoolExecutor(2) as workers:
            results = list(workers.map(compete, proposals))
        winner, = [result for result in results if result is not None]
        self.assertEqual(self.git.remote_main(), winner)
        self.assertEqual(command(self.work, "rev-parse", winner+"^"), self.base)

    def test_actual_main_git_lifecycle_and_input_immutability(self):
        initial = self.published()
        head = self.git.publish_control(self.base, initial, "publish")
        blob = self.git.pair(head)[0]
        for phase in ("admit", "interrupt", "continue", "cancel"):
            control = self.git.read(head)
            if phase == "admit":
                updated = control.admit(WRITER, self.work.as_posix(), "isolated-test-turn")
            elif phase == "cancel":
                updated = control.close("CANCELLED", WRITER, self.work.as_posix(),
                                        stop="isolated test stop", cancellation_authority="isolated test grant")
            else:
                status = "RUNNING" if phase == "continue" else "INTERRUPTED"
                updated = control.activity(status, WRITER, self.work.as_posix(), "test")
            head = self.git.publish_control(head, updated, phase)
            self.assertEqual(self.git.pair(head)[0], blob)
            self.assertEqual(self.git.file(head, INPUT_PATH), initial.input_bytes)
        cancelled = self.git.read(head)
        self.assertTrue(cancelled.can_replace("GOV-NATIVE-NEXT"))
        next_task = self.published("GOV-NATIVE-NEXT")
        next_head = self.git.publish_control(head, next_task, "publish successor")
        self.assertEqual(self.git.read(next_head).state["task_id"], "GOV-NATIVE-NEXT")
        self.assertEqual(self.git.read(head).state["status"], "CANCELLED")

    def test_ordinary_writer_lifecycle_uses_current_thread_without_desktop_attestation(self):
        report = "RESULTS/GOV-PORTABLE/REPORT.md"
        prior = self.published().admit(WRITER, self.work.as_posix(), "prior-turn")
        prior = prior.close("COMPLETE", WRITER, self.work.as_posix(), stop="prior stop",
                            source=self.base, ci={"sha": self.base, "status": "PASS", "run_id": 1})
        head = self.git.publish_control(self.base, prior, "prior completion")
        command(self.work, "merge", "--ff-only", head)
        request = self.work.parent / "portable-input.md"
        request.write_bytes(render_header({
            "task_id": "GOV-PORTABLE", "work_class": "L4",
            "expected_deliverable": "Verify the handoff across workstations",
            "roadmap_alignment": "Job 4.5 closure handoff verification",
        }))

        def call(action, **fields):
            expected_input, expected_state = self.git.pair(head)
            args = dict(repo=self.work, action=action, expect_main=head, expect_input=expected_input,
                        expect_state=expected_state, input=request, writer=WRITER, checkout=None,
                        source=None, stop=None, authority=None)
            args.update(fields)
            return cutover.transact(SimpleNamespace(**args), ci_check=ci)["main"]

        ci = Mock(return_value={"status": "PASS", "sha": None, "run_id": 2})
        with patch.object(cutover, "authorize_input", return_value=[report]), \
             patch.object(cutover, "verify_native_writer", side_effect=AssertionError("desktop gate used")), \
             patch.object(cutover, "verify_native_invocation", side_effect=AssertionError("desktop gate used")):
            head = call("publish")
            command(self.work, "merge", "--ff-only", head)
            self.assertNotIn("execution_checkout", self.git.read(head).state)
            with patch.dict(os.environ, CODEX_THREAD_ID="foreign-writer"):
                with self.assertRaisesRegex(ValueError, "WRITER_IDENTITY_MISMATCH"):
                    call("admit")
            with patch.dict(os.environ, CODEX_THREAD_ID=WRITER):
                head = call("admit")
                command(self.work, "merge", "--ff-only", head)
                self.assertEqual(self.git.read(head).state["status"], "RUNNING")
                head = call("interrupt", reason="fixture handoff")
                command(self.work, "merge", "--ff-only", head)
                head = call("continue", reason="fixture resume")
                command(self.work, "merge", "--ff-only", head)
                (self.work / report).write_text("Reviewed fixture result.\n", encoding="utf-8")
                command(self.work, "add", report)
                command(self.work, "commit", "-m", "fixture result")
                head = call("source")
                source = head
                ci.return_value["sha"] = source
                head = call("complete", source=source, stop="writer receipt from fixture")
                self.assertEqual(self.git.read(head).state["completion_sha"], source)
                self.assertTrue(self.git.read(head).can_replace("GOV-SUCCESSOR"))

    def test_direct_governance_ci_keeps_terminal_control_and_research_immutable(self):
        from tools.verify_dispatch_package import verify

        prior = self.published().admit(WRITER, self.work.as_posix(), "prior-turn")
        prior = prior.close("COMPLETE", WRITER, self.work.as_posix(), stop="prior stop",
                            source=self.base, ci={"sha": self.base, "status": "PASS", "run_id": 1})
        closed = self.git.publish_control(self.base, prior, "prior completion")
        candidate = self.git.make_commit(closed, {"tools/dispatch.py": b"# fixture\n"}, "maintenance")
        command(self.work, "merge", "--ff-only", candidate)
        self.assertEqual(verify(self.work)["mode"], "DIRECT_GOVERNANCE")
        outside = self.git.make_commit(candidate, {"CODE/strategy.py": b"# unauthorized\n"}, "research")
        command(self.work, "merge", "--ff-only", outside)
        with self.assertRaisesRegex(ValueError, "DIRECT_GOVERNANCE_SCOPE"):
            verify(self.work)

    def test_pre_push_hook_rejection_leaves_main_at_expected_parent(self):
        hook = self.work/".git/hooks/pre-push"
        hook.write_text("#!/bin/sh\nexit 13\n", encoding="utf-8", newline="\n")
        hook.chmod(0o755)
        with self.assertRaisesRegex(ValueError, "PUBLICATION_UNKNOWN"):
            self.git.publish_control(self.base, self.published(), "declined")
        self.assertEqual(self.git.remote_main(), self.base)

    def test_an_older_green_source_cannot_cover_later_changes(self):
        task = 'GOV-SOURCE-CURRENT-TREE'
        published = self.published(task)
        running = published.admit(WRITER,self.work.as_posix(),'fixture-turn')
        run_head = self.git.publish_control(self.base,running,'fixture admission')
        source = self.git.make_commit(run_head,{'README.md':b'green source\n'},'fixture source')
        self.git.push_exact(source,run_head)
        current = self.git.make_commit(source,{'README.md':b'new unverified source\n'},'later source')
        self.git.push_exact(current,source)
        command(self.work,'merge','--ff-only',current)
        inp, state = self.git.pair(current)
        args=SimpleNamespace(repo=self.work,action='complete',expect_main=current,expect_input=inp,
            expect_state=state,source=source,stop='native-writer-turn/fixture-turn',authority=None)
        ci=Mock()
        with patch.object(cutover,'authorize_input',return_value=['README.md']), \
             patch.object(cutover,'verify_native_writer',return_value=(self.work.as_posix(),{'turn_id':'fixture-turn'})), \
             patch.object(cutover,'verify_native_invocation'), patch.dict(os.environ,CODEX_THREAD_ID=WRITER):
            with self.assertRaisesRegex(ValueError,'SOURCE_RESULT_TREE_CHANGED'):
                cutover.transact(args,ci_check=ci)
        ci.assert_not_called()
        self.assertEqual(self.git.remote_main(),current)

    def test_cancellation_requires_exact_user_message_for_current_input(self):
        task, blob = 'GOV-CANCEL-FIXTURE', 'a'*40
        command = f'cancel {task} {blob}'
        journal = self.work.parent/'writer-fixture.jsonl'
        journal.write_text(json.dumps({'type':'event_msg','payload':{'type':'user_message','message':command}})+'\n',encoding='utf8')
        digest='sha256:'+hashlib.sha256(command.encode()).hexdigest()
        verify_cancellation_authority({'journal':journal},task,blob,digest)
        with self.assertRaisesRegex(ValueError,'EXACT_USER_CANCELLATION_REQUIRED'):
            verify_cancellation_authority({'journal':journal},task,'b'*40,digest)

    def test_job_transition_is_one_compare_and_swap_on_an_isolated_remote(self):
        source_root = Path(__file__).resolve().parents[1]
        owners = ("CENTRAL/MAINLINE_AUTHORIZATION.json", "CENTRAL/ACTIVE_JOB_CONTRACT.json")
        fixture = {path: (source_root / path).read_bytes()
                   for path in ("CENTRAL/SPEC.md", "CENTRAL/ROADMAP.md")}
        old = self.published().admit(WRITER, self.work.as_posix(), "old-turn")
        old = old.close("COMPLETE", WRITER, self.work.as_posix(), stop="fixture-stop",
                        source=self.base, ci={"sha": self.base, "status": "PASS", "run_id": 1})
        authorization = dict(mainline_job="JOB4_5", job4_5_authorized=True,
                             job4_5_complete=True, job5_authorized=False, uses_2026_outcomes=False)
        pointer = dict(schema_version=3, owner=owners[1], mainline_job="JOB4_5", active_job="JOB4_5",
                       job_status="COMPLETE", status="COMPLETE", task_id=old.state["task_id"],
                       base_commit=self.base, current_task={"task_id": old.state["task_id"],
                       "dispatch_input_blob": old.state["input_blob_sha"]},
                       authorization_reference=owners[0], spec_reference="CENTRAL/SPEC.md",
                       roadmap_reference="CENTRAL/ROADMAP.md", uses_2026_outcomes=False)
        fixture.update({path: json.dumps(value).encode("utf-8")
                        for path, value in zip(owners, (authorization, pointer))})
        head = self.git.make_commit(self.base, fixture | old.files(), "completed Job 4.5 fixture")
        self.git.push_exact(head, self.base)
        command(self.work, "merge", "--ff-only", head)
        request = self.work.parent / "job5-input.md"
        fields = dict(task_id="JOB5-TRANSITION-TEST", mainline_job="JOB5", task_kind="research",
                      work_class="L3", uses_2026_outcomes="false", user_authority="fixture",
                      scope_paths="CODE/job5/example.py",
                      expected_deliverable="Reconcile the paired 0050 control ledger",
                      roadmap_alignment="J5.0 matched benchmark and real-ticket ledger")
        request.write_bytes(render_header(fields))
        inp, state = self.git.pair(head)
        args = SimpleNamespace(repo=self.work, action="transition", expect_main=head, expect_input=inp,
                               expect_state=state, input=request, writer=WRITER, checkout=self.work.as_posix(),
                               authority=None, native_task=fields["task_id"])
        journal = self.work.parent / "transition-native-fixture.jsonl"
        native = {"turn_id": "live-turn", "journal": journal}
        grant = (f"transition JOB4_5 JOB5 {head} {inp} {state} "
                 f"{blob_id(request.read_bytes())} {WRITER} {self.work.as_posix()}")
        args.authority = "sha256:" + hashlib.sha256(grant.encode()).hexdigest()

        def user_event(message, *, role="user", content_type="input_text"):
            journal.write_text(json.dumps({"type": "response_item", "payload": {
                "type": "message", "role": role,
                "content": [{"type": content_type, "text": message}],
            }}) + "\n", encoding="utf-8")

        with patch.object(cutover, "verify_native_invocation"), \
             patch.object(cutover, "native_runtime", return_value=native), \
             patch.dict(os.environ, CODEX_THREAD_ID=WRITER):
            user_event("Do")
            for action in ("publish", "transition"):
                for field in ("expected_deliverable", "roadmap_alignment"):
                    for value in (None, "   "):
                        with self.subTest(action=action, field=field, value=value):
                            candidate = fields.copy()
                            if value is None:
                                del candidate[field]
                            else:
                                candidate[field] = value
                            request.write_bytes(render_header(candidate))
                            proposed = SimpleNamespace(**(vars(args) | {"action": action}))
                            with self.assertRaisesRegex(ValueError, f"ROADMAP_ALIGNMENT_FIELDS_REQUIRED:{field}"):
                                cutover.transact(proposed)
            self.assertEqual(self.git.remote_main(), head)
            request.write_bytes(render_header(fields))
            with self.assertRaisesRegex(ValueError, "EXACT_USER_TRANSITION_REQUIRED"):
                cutover.transact(args)
            with self.assertRaisesRegex(ValueError, "JOB_AUTHORITY_MISMATCH"):
                cutover.transact(SimpleNamespace(**(vars(args) | {"action": "publish"})))
            for delta, reason in [({"mainline_job": "JOB6"}, "JOB_TRANSITION_NOT_ALLOWED"),
                                  ({"uses_2026_outcomes": "true"}, "JOB_TRANSITION_2026_SEALED")]:
                request.write_bytes(render_header(fields | delta))
                with self.assertRaisesRegex(ValueError, reason):
                    cutover.transact(args)
            self.assertEqual(self.git.remote_main(), head)
            request.write_bytes(render_header(fields | {"scope_paths": "CODE/job5/different.py"}))
            user_event(grant)
            with self.assertRaisesRegex(ValueError, "EXACT_USER_TRANSITION_REQUIRED"):
                cutover.transact(args)
            request.write_bytes(render_header(fields))
            for source in ({"role": "assistant"}, {"role": "developer"}, {"content_type": "output_text"}):
                user_event(grant, **source)
                with self.assertRaisesRegex(ValueError, "EXACT_USER_TRANSITION_REQUIRED"):
                    cutover.transact(args)
            user_event(grant + "\n")
            with self.assertRaisesRegex(ValueError, "EXACT_USER_TRANSITION_REQUIRED"):
                cutover.transact(args)
            self.assertEqual(self.git.remote_main(), head)
            user_event(grant)
            expected_authority = args.authority
            args.authority = "sha256:" + "0" * 64
            with self.assertRaisesRegex(ValueError, "EXACT_USER_TRANSITION_REQUIRED"):
                cutover.transact(args)
            args.authority = expected_authority
            result = cutover.transact(args)
            self.assertNotIn("execution_checkout", self.git.read(result["main"]).state)
            with self.assertRaisesRegex(ValueError, "STALE_MAIN"):
                cutover.transact(args)
        successor = result["main"]
        self.assertEqual(result["status"], "PUBLISHED")
        self.assertEqual(command(self.work, "rev-parse", successor + "^"), head)
        self.assertEqual(self.git.file(successor, INPUT_PATH), request.read_bytes())
        self.assertEqual(self.git.read(successor).task["job_transition_authority"], args.authority)
        for path in owners:
            self.assertEqual(json.loads(self.git.file(successor, path))["mainline_job"], "JOB5")
        self.assertEqual(self.git.read(head).state["status"], "COMPLETE")

    def test_job6_transition_binds_stage_review_and_publishes_atomically(self):
        owners = ("CENTRAL/MAINLINE_AUTHORIZATION.json", "CENTRAL/ACTIVE_JOB_CONTRACT.json")
        task = "JOB5-STAGE-FIXTURE"
        folder = f"RESULTS/{task}"
        report = f"{folder}/REPORT.md"
        manifest = f"{folder}/EVIDENCE/stage-completion.json"
        receipt = f"{folder}/EVIDENCE/jev-review-receipt.json"
        prior_fields = dict(task_id=task, mainline_job="JOB5", task_kind="research",
                            uses_2026_outcomes="false", scope_paths=f"{report}, {folder}/EVIDENCE")
        running = Control.publish(render_header(prior_fields), writer=WRITER, base=self.base).admit(
            WRITER, self.work.as_posix(), "fixture-turn")
        prior_oid = running.state["input_blob_sha"]
        stage_review = dict(job_objective_satisfied=True, exhaustion_evidence_verified=True,
                            full_period_evaluation_verified=True, architecture_comparison_verified=True,
                            jev_completion_review=dict(verified=True, no_material_path=True),
                            matched_annual_returns={str(y): [.44, .2] for y in range(2017, 2026)},
                            closed_holding_outcomes=dict(wins=46, completed=100, unknown=0))
        package = dict(schema_version=3, task_id=task, mainline_job="JOB5", status="COMPLETE",
                       job_complete=True, uses_2026_outcomes=False, authorized_input_blob=prior_oid,
                       base_commit=self.base, executor_thread_id=WRITER, terminal_evidence=report,
                       jev_review_receipt=receipt, completion_review=stage_review)
        invoked = dict(checkpoint="TERMINAL_UNRESOLVED_RISK", state="INVOKED",
                       jev_invoked=True, service_requests=1, outbound_data_sent=True,
                       result="fixture outcome for stage review")
        authority = dict(mainline_job="JOB5", job5_authorized=True, job5_complete=True,
                         job5_completion_evidence=manifest, job6_authorized=False, uses_2026_outcomes=False)
        pointer = dict(schema_version=3, owner=owners[1], mainline_job="JOB5", active_job="JOB5",
                       job_status="COMPLETE", status="COMPLETE", task_id=task,
                       base_commit=self.base, current_task=dict(task_id=task, dispatch_input_blob=prior_oid),
                       terminal_evidence=report, terminal_manifest=manifest,
                       authorization_reference=owners[0], spec_reference="CENTRAL/SPEC.md",
                       roadmap_reference="CENTRAL/ROADMAP.md", uses_2026_outcomes=False)

        def raw(value):
            return json.dumps(value).encode("utf-8")

        source_root = Path(__file__).resolve().parents[1]
        contracts = {path: (source_root / path).read_bytes()
                     for path in ("CENTRAL/SPEC.md", "CENTRAL/ROADMAP.md")}
        source = self.git.make_commit(self.base, contracts | running.files() | {
            report: b"Synthetic stage report.\n", manifest: raw(package), receipt: raw(invoked),
            owners[0]: raw(authority), owners[1]: raw(pointer),
        }, "synthetic reviewed Job 5 source")
        close = running.close("COMPLETE", WRITER, self.work.as_posix(), stop="native-writer-turn/fixture-turn",
                              source=source, ci={"sha": source, "status": "PASS", "run_id": 7})
        active = self.git.make_commit(source, close.files() | {
            owners[1]: raw(dict(pointer, job_status="ACTIVE"))
        }, "synthetic stopped TASK with active Job 5")
        head = self.git.make_commit(active, {owners[1]: raw(pointer)}, "synthetic recorded stage completion")
        self.git.push_exact(source, self.base)
        command(self.work, "merge", "--ff-only", source)
        request = self.work.parent / "job6-input.md"
        fields = dict(task_id="JOB6-TRANSITION-FIXTURE", mainline_job="JOB6", task_kind="research",
                      work_class="L3", uses_2026_outcomes="false", user_authority="fixture",
                      scope_paths="CODE/job6/example.py",
                      expected_deliverable="Attribute the 2019 matched-account deficit",
                      roadmap_alignment="Job 6 2019 attribution")

        def args_at(commit, **changes):
            inp, state = self.git.pair(commit)
            values = dict(repo=self.work, action="transition", expect_main=commit, expect_input=inp,
                          expect_state=state, input=request, writer=WRITER, checkout=self.work.as_posix(),
                          authority=None, native_task=fields["task_id"])
            return SimpleNamespace(**(values | changes))

        journal = self.work.parent / "stage-user-event.jsonl"
        ci = Mock(return_value={"sha": source, "status": "PASS", "run_id": 7})
        request.write_bytes(render_header(fields))
        with self.assertRaisesRegex(ValueError, "PUBLISHED_INPUT_IMMUTABLE"):
            cutover.transact(args_at(source), ci_check=ci)
        self.git.push_exact(active, source)
        command(self.work, "merge", "--ff-only", active)
        with self.assertRaisesRegex(ValueError, "JOB_TRANSITION_REQUIRES_COMPLETED_PREDECESSOR"):
            cutover.transact(args_at(active), ci_check=ci)
        self.git.push_exact(head, active)
        command(self.work, "merge", "--ff-only", head)
        args = args_at(head)
        grant = (f"transition JOB5 JOB6 {head} {args.expect_input} {args.expect_state} "
                 f"{blob_id(request.read_bytes())} {WRITER} {self.work.as_posix()}")
        args.authority = "sha256:" + hashlib.sha256(grant.encode()).hexdigest()

        def user_event(message, role="user"):
            journal.write_text(json.dumps({"type": "response_item", "payload": {
                "type": "message", "role": role, "content": [{"type": "input_text", "text": message}],
            }}) + "\n", encoding="utf-8")

        with patch.object(cutover, "verify_native_invocation"), \
             patch.object(cutover, "native_runtime", return_value={"journal": journal}), \
             patch.dict(os.environ, CODEX_THREAD_ID=WRITER):
            user_event(grant, role="assistant")
            with self.assertRaisesRegex(ValueError, "EXACT_USER_TRANSITION_REQUIRED"):
                cutover.transact(args, ci_check=ci)
            user_event(grant)
            for delta, reason in (
                ({"expect_state": "0"*40}, "STALE_BLOB"),
                ({"writer": "22222222-2222-7222-8222-222222222222"}, "WRITER_IDENTITY_MISMATCH"),
            ):
                with self.subTest(delta=delta), self.assertRaisesRegex(ValueError, reason):
                    cutover.transact(args_at(head, **delta), ci_check=ci)
            with self.assertRaisesRegex(ValueError, "JOB_AUTHORITY_MISMATCH"):
                cutover.transact(args_at(head, action="publish"), ci_check=ci)
            for delta, reason in (
                ({"mainline_job": "JOB7"}, "JOB_TRANSITION_NOT_ALLOWED"),
                ({"uses_2026_outcomes": "true"}, "JOB_TRANSITION_2026_SEALED"),
                ({"expected_deliverable": "Mutated INPUT"}, "EXACT_USER_TRANSITION_REQUIRED"),
            ):
                request.write_bytes(render_header(fields | delta))
                with self.subTest(delta=delta), self.assertRaisesRegex(ValueError, reason):
                    cutover.transact(args, ci_check=ci)
            request.write_bytes(render_header(fields))
            original_file = GitDispatch.file
            for path, replacement, at, reason in (
                (manifest, dict(package, authorized_input_blob="0" * 40),
                 {source, head}, "JOB_TRANSITION_STAGE_EVIDENCE_MISMATCH"),
                (receipt, dict(invoked, state="SKIPPED", jev_invoked=False, result=None),
                 {source, head}, "JOB_TRANSITION_STAGE_REVIEW_UNVERIFIED"),
                (manifest, dict(package, completion_review=dict(stage_review, full_period_evaluation_verified=False)),
                 {source, head}, "JOB_TRANSITION_STAGE_REVIEW_UNVERIFIED"),
                (receipt, dict(invoked, result="post-CI replacement"),
                 {head}, "JOB_TRANSITION_STAGE_REVIEW_UNVERIFIED"),
            ):
                def evidence_variant(git, commit, name):
                    return raw(replacement) if name == path and commit in at else original_file(git, commit, name)

                with self.subTest(path=path, reason=reason), patch.object(GitDispatch, "file", evidence_variant):
                    with self.assertRaisesRegex(ValueError, reason):
                        cutover.transact(args, ci_check=ci)
            ci.return_value = {"sha": source, "status": "PASS", "run_id": 8}
            with self.assertRaisesRegex(ValueError, "JOB_TRANSITION_EXACT_SOURCE_CI_REQUIRED"):
                cutover.transact(args, ci_check=ci)
            ci.return_value = {"sha": source, "status": "PASS", "run_id": 7}
            self.assertEqual(self.git.remote_main(), head)
            result = cutover.transact(args, ci_check=ci)
            with self.assertRaisesRegex(ValueError, "STALE_MAIN"):
                cutover.transact(args, ci_check=ci)

        successor = result["main"]
        self.assertEqual(command(self.work, "rev-list", "--parents", "-n", "1", successor), f"{successor} {head}")
        self.assertEqual(set(command(self.work, "diff", "--name-only", head, successor).splitlines()),
                         {INPUT_PATH, STATE_PATH, f"RESULTS/{fields['task_id']}/TASK.md", *owners})
        self.assertEqual(self.git.file(successor, INPUT_PATH), request.read_bytes())
        self.assertEqual(self.git.read(successor).task["job_transition_from"], "JOB5")
        self.assertEqual(self.git.read(successor).task["job_transition_authority"], args.authority)
        new_authority = json.loads(self.git.file(successor, owners[0]))
        self.assertTrue(new_authority["job6_authorized"])
        self.assertEqual(new_authority["job5_completion_evidence"], manifest)
        self.assertFalse(new_authority["uses_2026_outcomes"])
        self.assertEqual(json.loads(self.git.file(successor, owners[1]))["roadmap_section"],
                         "Job 6 - 2019 Attribution, Cross-Year Repair and New Alpha")

    def test_retry_budget_is_bounded_and_unknown_is_never_replayed(self):
        running = self.published().admit(WRITER,self.work.as_posix(),"isolated-test-turn")
        for _ in range(3):
            running = retry_accounting(running,"reserve-retry","probe","transient")
            running = retry_accounting(running,"settle-retry","probe","transient","FAILED")
        with self.assertRaisesRegex(ValueError,"RETRY_BUDGET"):
            retry_accounting(running,"reserve-retry","probe","transient")
        reserved = retry_accounting(running,"reserve-retry","other","external")
        unknown = retry_accounting(reserved,"settle-retry","other","external","UNKNOWN")
        with self.assertRaisesRegex(ValueError,"RETRY_BUDGET"):
            retry_accounting(unknown,"reserve-retry","other","external")


class NativeHostReceipt(unittest.TestCase):
    def test_opaque_host_message_uses_exact_same_turn_preparation(self):
        preparation, spawn, turn = 'call_prepare', 'call_spawn', 'parent-turn'
        call = {'arguments': {'task_name':'probe','message':'exact packet','fork_turns':'none',
                              'model':'gpt-6-luna','reasoning_effort':'medium'},
                'native_call_sha256':'a'*64}
        response = {'task_name':'/root/probe'}

        def event(kind, **fields):
            return {'type':'event_msg','payload':{'type':kind,**fields}}

        def item(kind, call_id, **fields):
            return {'type':'response_item','payload':{'type':kind,'call_id':call_id,**fields}}

        def prepared(arguments):
            stdout=json.dumps({'arguments':arguments,'call_sha256':call['native_call_sha256']})
            return [{'type':'input_text','text':json.dumps({'exit_code':0,'output':stdout+'\n'})}]

        actual = dict(call['arguments'],message='gAAAAA'+'a'*90+'==')
        rows = [event('task_started',turn_id=turn),item('custom_tool_call',preparation,name='exec'),
            item('custom_tool_call_output',preparation,output=prepared(call['arguments'])),
            item('function_call',spawn,namespace='collaboration',name='spawn_agent',arguments=json.dumps(actual)),
            item('function_call_output',spawn,output=json.dumps(response))]

        with TemporaryDirectory() as tmp:
            journal=Path(tmp)/'native.jsonl'

            def verify(records):
                journal.write_text(''.join(json.dumps(row)+'\n' for row in records),encoding='utf8')
                cutover.verify_smoke_host_call(journal,turn,preparation,spawn,call,response)

            verify(rows)
            variants=[
                (rows[:3]+[event('task_started',turn_id='other')]+rows[3:],'HOST_CALL_SEQUENCE_MISMATCH'),
                (rows[:2]+[item('custom_tool_call_output',preparation,
                    output=prepared(dict(call['arguments'],message='different packet')))]+rows[3:],
                    'PREPARED_ARGUMENTS_MISMATCH'),
                (rows[:3]+[item('function_call',spawn,namespace='collaboration',name='spawn_agent',
                    arguments=json.dumps(dict(actual,reasoning_effort='high')))]+rows[4:],'HOST_CALL_MISMATCH'),
                (rows[:4]+[item('function_call_output',spawn,output=json.dumps({'task_name':'/root/other'}))],
                    'HOST_CALL_MISMATCH'),
                (rows[:3]+[item('function_call',spawn,namespace='collaboration',name='spawn_agent',
                    arguments=json.dumps(dict(actual,message='different clear text')))]+rows[4:],'HOST_CALL_MISMATCH'),
            ]
            for records, reason in variants:
                with self.subTest(reason=reason), self.assertRaisesRegex(ValueError,reason):
                    verify(records)
