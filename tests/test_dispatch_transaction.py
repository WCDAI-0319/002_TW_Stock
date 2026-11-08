import hashlib
from pathlib import Path
import tempfile
import unittest

from tools.dispatch_transaction import Control, blob_id, read_header, render_header


TASK = "GOV-NATIVE-SMOKE"
WRITER = "11111111-1111-7111-8111-111111111111"
BASE = "1" * 40
SOURCE = "2" * 40
INPUT = b"task_id: GOV-NATIVE-SMOKE\n\n## Intent\nOnly the controlled no-data check.\n"


def publication():
    return Control.publish(INPUT, writer=WRITER, checkout="C:/002", base=BASE)


class ControlTest(unittest.TestCase):
    def test_control_keeps_exact_input_and_binds_writer_on_admission(self):
        published = publication()
        with self.assertRaisesRegex(ValueError, "WRITER_IDENTITY_MISMATCH"):
            published.admit("wrong", "C:/002", "turn")
        with self.assertRaisesRegex(ValueError, "WRITER_IDENTITY_MISMATCH"):
            published.admit(WRITER, "C:/other", "turn")
        running = published.admit(WRITER, "C:/002", "turn")
        self.assertEqual(running.input_bytes, INPUT)
        self.assertEqual(running.state["input_blob_sha"], blob_id(INPUT))
        self.assertEqual(running.task["native_turn_id"], "turn")
        self.assertEqual(running.state["status"], "RUNNING")
        with self.assertRaisesRegex(ValueError, "NOT_PUBLISHED"):
            running.admit(WRITER, "C:/002", "turn")

    def test_pending_writer_cannot_be_replaced_and_resume_uses_same_input(self):
        running = publication().admit(WRITER, "C:/002", "turn")
        paused = running.activity("INTERRUPTED", WRITER, "C:/002", "external result")
        with self.assertRaisesRegex(ValueError, "WRITER_IDENTITY_MISMATCH"):
            paused.activity("RUNNING", "wrong", "C:/002", "resume")
        resumed = paused.activity("RUNNING", WRITER, "C:/002", "result available")
        self.assertEqual(resumed.task["accepted_at"], running.task["accepted_at"])
        self.assertEqual(resumed.input_bytes, INPUT)

    def test_completion_requires_exact_ci_and_stop(self):
        running = publication().admit(WRITER, "C:/002", "turn")
        ci = {"status": "PASS", "sha": SOURCE, "run_id": 41}
        with self.assertRaisesRegex(ValueError, "STOP_EVIDENCE_REQUIRED"):
            running.close("COMPLETE", WRITER, "C:/002", stop="", source=SOURCE, ci=ci)
        with self.assertRaisesRegex(ValueError, "EXACT_SOURCE_CI_REQUIRED"):
            running.close("COMPLETE", WRITER, "C:/002", stop="journal", source=BASE, ci=ci)
        closed = running.close("COMPLETE", WRITER, "C:/002", stop="journal", source=SOURCE, ci=ci)
        self.assertTrue(closed.can_replace("GOV-NEXT-CHECK"))
        self.assertFalse(closed.can_replace(TASK.lower()))

    def test_cancelled_unfinished_task_can_be_followed_without_completion_ci(self):
        running = publication().admit(WRITER, "C:/002", "turn")
        self.assertFalse(running.can_replace("GOV-NEXT-CHECK"))
        with self.assertRaisesRegex(ValueError, "CANCELLATION_AUTHORITY_REQUIRED"):
            running.close("CANCELLED", WRITER, "C:/002", stop="journal")
        closed = running.close("CANCELLED", WRITER, "C:/002", stop="journal",
                               cancellation_authority="exact user instruction reference")
        self.assertTrue(closed.can_replace("GOV-NEXT-CHECK"))
        self.assertNotIn("completion_sha", closed.state)

    def test_readback_rejects_changed_input_and_duplicate_headers(self):
        published = publication()
        with self.assertRaisesRegex(ValueError, "CONTROL_IDENTITY_MISMATCH"):
            Control.read(INPUT + b"new scope\n", render_header(published.state),
                         render_header(published.task))
        with self.assertRaisesRegex(ValueError, "AMBIGUOUS_CONTROL_HEADER"):
            read_header(b"task_id: one\ntask_id: two\n\nbody\n")
