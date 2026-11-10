"""Restart the paired run from a newly serialized, earlier supported close."""
from decimal import localcontext
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import json

from CODE.job5 import native_v5_t2_paired_fullwindow as paired
from CODE.job5.native_v5_t2_continuation import read_checkpoint
from CODE.job5.replay_v5_preopen_35bps import write
from CODE.research import job4_rotation_replay as engine

cut = "2017-08-25"
native = engine.verified_sources
def bounded(repo):
    records, admissions, books, frames = native(repo)
    def stop():
        for frame in frames():
            if frame.date.iloc[0].date().isoformat() > cut:
                break
            yield frame
    return records, admissions, books, stop

out = paired.LOCAL / "restart-proof"
split, restored = out / "split", out / "restored"
split.mkdir(parents=True, exist_ok=True)
restored.mkdir(exist_ok=True)
with localcontext() as context:
    context.prec = 60
    with patch.object(engine, "verified_sources", bounded):
        paired.run(Path.cwd(), split)
    receipt = json.loads((split / "checkpoint-receipt.json").read_bytes())
    assert receipt["through"] == cut
    state = read_checkpoint(split / "paired-checkpoint.pkl.gz", receipt["checkpoint_sha256"])
    paired.run(Path.cwd(), restored, resume=state)
fresh = paired.LOCAL / "final"
ledger = (fresh / "paired-ledger.json.gz").read_bytes()
assert ledger == (restored / "paired-ledger.json.gz").read_bytes()
fresh_receipt = json.loads((fresh / "checkpoint-receipt.json").read_bytes())
resumed_receipt = json.loads((restored / "checkpoint-receipt.json").read_bytes())
assert {k:v for k,v in fresh_receipt.items() if k != "checkpoint_sha256"} == {
    k:v for k,v in resumed_receipt.items() if k != "checkpoint_sha256"}
write(out / "checkpoint-restart-proof.json", dict(status="PASS", split_close=cut,
      through=fresh_receipt["through"], first_unsupported=fresh_receipt["first_unsupported"],
      split_checkpoint_sha256=receipt["checkpoint_sha256"], ledger_gzip_sha256=sha256(ledger).hexdigest(),
      raw_ledgers_byte_identical=True, first_unresolved_boundary_identical=True))
