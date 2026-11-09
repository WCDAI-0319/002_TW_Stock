import gzip
import json
import unittest
from hashlib import sha256
from pathlib import Path

from CODE.job5.native_v5_t2_continuation import (
    JOURNALS, PREFIX_SHA, native_cash_only_no_effect, read_checkpoint, same_prefix,
)

ROOT = Path(__file__).resolve().parents[1]
TASK = ROOT / "RESULTS/JOB5-J50-NATIVE-V5-T2-RIGHTS-CONTINUATION-20261110/EVIDENCE"
PRIOR = ROOT / "RESULTS/JOB5-J50-NATIVE-V5-T2-ONLY-20261110/EVIDENCE"


class RightsContinuation(unittest.TestCase):
    def test_cash_only_gate_requires_zero_entitlement_and_no_pending_right(self):
        terms, = json.loads((TASK / "chronological-terms.json").read_bytes())
        gap = {"date": "2017-06-29", "code": "1906", "treatment_position": 0.}
        self.assertTrue(native_cash_only_no_effect(gap, terms, {}, False))
        self.assertFalse(native_cash_only_no_effect(gap, terms, {"1906": .00001}, False))
        self.assertFalse(native_cash_only_no_effect(gap, terms, {}, True))
        self.assertFalse(native_cash_only_no_effect(gap, terms | {"issuer_confirmed_cash_only": False}, {}, False))
        self.assertFalse(native_cash_only_no_effect(gap | {"code": "8404"}, terms, {}, False))

    def test_archive_prefix_and_next_stop_in_packaged_ledger(self):
        predecessor = (PRIOR / "reconciled.json.gz").read_bytes()
        self.assertEqual(sha256(predecessor).hexdigest(), PREFIX_SHA)
        old = json.loads(gzip.decompress(predecessor))
        new = json.loads(gzip.decompress((TASK / "reconciled.json.gz").read_bytes()))
        sizes = same_prefix(old, new)
        self.assertEqual(set(sizes), set(JOURNALS))
        self.assertEqual(sizes["daily"], 116)
        self.assertEqual(len(new["daily"]), 135)
        self.assertEqual(new["daily"][-1]["date"], "2017-07-25")
        self.assertEqual(new["summary"]["boundary"]["code"], "8404")
        self.assertEqual(new["summary"]["excluded_sessions"], 2059)
        self.assertIsNone(new["summary"]["treatment"]["nine_year_cagr"])

    def test_checkpoint_bytes_and_untrusted_hash_rejection(self):
        checkpoint = TASK / "continuation-checkpoint.pkl.gz"
        receipt = json.loads((TASK / "checkpoint-receipt.json").read_bytes())
        self.assertEqual(sha256(checkpoint.read_bytes()).hexdigest(), receipt["sha256"])
        self.assertEqual(receipt["through"], "2017-07-25")
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            read_checkpoint(checkpoint, "0"*64)
