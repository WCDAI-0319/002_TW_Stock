"""Fixed INPUT and single-TASK transitions for the main-only dispatch entry."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory


INPUT_PATH = "CENTRAL/CODEX_INPUT.md"
STATE_PATH = "CENTRAL/CODEX_JOB_STATE.md"
TASK_ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{1,63}\Z", re.ASCII)
OID = re.compile(r"[0-9a-f]{40}\Z")
UUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\Z")
LIVE = {"PUBLISHED", "RUNNING", "INTERRUPTED", "PENDING"}
STOPPED = {"COMPLETE", "CANCELLED"}
IDENTITY = ("task_id", "input_blob_sha", "writer_thread_id", "base_commit")


def task_record(task_id):
    if not isinstance(task_id, str) or not TASK_ID.fullmatch(task_id):
        raise ValueError("INVALID_TASK_ID")
    if task_id.casefold() in {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)),
                             *(f"lpt{i}" for i in range(1, 10))}:
        raise ValueError("INVALID_TASK_ID")
    return f"RESULTS/{task_id}/TASK.md"


def blob_id(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


def read_header(raw):
    """Read a unique, contiguous field block from exact UTF-8 Git bytes."""
    fields = {}
    for line in raw.decode("utf-8").splitlines():
        if not line:
            break
        match = re.fullmatch(r"([a-z][a-z_0-9]*): ([^\x00-\x1f\x7f]+)", line)
        if not match:
            raise ValueError("INVALID_CONTROL_HEADER")
        key, value = match.groups()
        if key in fields:
            raise ValueError("AMBIGUOUS_CONTROL_HEADER")
        fields[key] = value
    if not fields:
        raise ValueError("CONTROL_HEADER_REQUIRED")
    return fields


def render_header(fields):
    raw = ("\n".join(f"{key}: {value}" for key, value in fields.items()) + "\n\n").encode("utf-8")
    if read_header(raw) != fields:
        raise ValueError("INVALID_CONTROL_HEADER")
    return raw


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _body(raw):
    lines = raw.decode("utf-8").splitlines(keepends=True)
    separator = next((i for i, line in enumerate(lines) if not line.strip()), len(lines))
    return "".join(lines[separator + 1:]).encode("utf-8")


@dataclass(frozen=True)
class Control:
    input_bytes: bytes
    state: dict[str, str]
    task: dict[str, str]
    task_body: bytes = b""

    @classmethod
    def publish(cls, input_bytes, *, writer, base, checkout=None):
        task_id = read_header(input_bytes).get("task_id")
        task_record(task_id)
        if not UUID.fullmatch(writer or "") or not OID.fullmatch(base or ""):
            raise ValueError("PUBLICATION_BINDING_REQUIRED")
        identity = dict(task_id=task_id, input_blob_sha=blob_id(input_bytes),
                        writer_thread_id=writer, base_commit=base)
        if checkout:
            identity["execution_checkout"] = checkout
        common = dict(identity, status="PUBLISHED", writer_stopped="false",
                      native_codex_started="false")
        return cls(input_bytes, common, dict(common))

    @classmethod
    def read(cls, input_bytes, state_bytes, task_bytes):
        state, task = read_header(state_bytes), read_header(task_bytes)
        if (read_header(input_bytes).get("task_id") != state.get("task_id")
                or state.get("input_blob_sha") != blob_id(input_bytes)
                or state.get("execution_checkout") != task.get("execution_checkout")
                or any(not state.get(key) or state[key] != task.get(key)
                       for key in (*IDENTITY, "status", "native_codex_started", "writer_stopped"))):
            raise ValueError("CONTROL_IDENTITY_MISMATCH")
        task_record(state["task_id"])
        status = state["status"]
        if (status not in LIVE | STOPPED or not UUID.fullmatch(state["writer_thread_id"])
                or not OID.fullmatch(state["base_commit"])
                or state["writer_stopped"] != ("true" if status in STOPPED else "false")
                or state["native_codex_started"] != ("false" if status == "PUBLISHED" else "true")
                or (status != "PUBLISHED" and not task.get("accepted_at"))
                or (status != "PUBLISHED" and state.get("execution_checkout") and not task.get("native_turn_id"))
                or (status in STOPPED and (not task.get("stop_evidence") or
                                          task["stop_evidence"] != state.get("stop_evidence")))
                or (status == "CANCELLED" and (not task.get("cancellation_authority") or
                                              task["cancellation_authority"] != state.get("cancellation_authority")))
                or (status == "COMPLETE" and (not OID.fullmatch(state.get("completion_sha", ""))
                                               or not state.get("source_ci_run")
                                               or any(state.get(k) != task.get(k)
                                                      for k in ("completion_sha", "source_ci_run"))))):
            raise ValueError("UNKNOWN_OR_INVALID_CONTROL_STATE")
        return cls(input_bytes, state, task, _body(task_bytes))

    def _writer(self, thread, checkout):
        if thread != self.state["writer_thread_id"] or (
                self.state.get("execution_checkout") and checkout != self.state["execution_checkout"]):
            raise ValueError("WRITER_IDENTITY_MISMATCH")

    def _update(self, status, *, common=None, task_only=None, task_body=None):
        shared = dict(common or {}, status=status)
        state = dict(self.state, **shared)
        task = dict(self.task, **shared, **(task_only or {}))
        return Control(self.input_bytes, state, task,
                       self.task_body if task_body is None else task_body)

    def admit(self, thread, checkout, native_turn_id=None):
        self._writer(thread, checkout)
        if self.state["status"] != "PUBLISHED":
            raise ValueError("NOT_PUBLISHED")
        if self.state.get("execution_checkout") and not native_turn_id:
            raise ValueError("NATIVE_TURN_REQUIRED")
        receipt = {"accepted_at": _now()}
        if native_turn_id:
            receipt["native_turn_id"] = native_turn_id
        return self._update("RUNNING", common={"native_codex_started": "true"}, task_only=receipt)

    def activity(self, status, thread, checkout, reason):
        self._writer(thread, checkout)
        current = self.state["status"]
        if ((current, status) not in {("RUNNING", "INTERRUPTED"), ("RUNNING", "PENDING"),
                                     ("INTERRUPTED", "RUNNING"), ("PENDING", "RUNNING")}
                or not reason):
            raise ValueError("INVALID_ACTIVITY_TRANSITION")
        return self._update(status, task_only={"activity_reason": reason})

    def can_replace(self, next_task_id):
        task_record(next_task_id)
        return (self.state["status"] in STOPPED and self.state.get("writer_stopped") == "true"
                and self.task.get("writer_stopped") == "true"
                and next_task_id.casefold() != self.state["task_id"].casefold())

    def close(self, status, thread, checkout, *, stop, source=None, ci=None, cancellation_authority=None):
        self._writer(thread, checkout)
        if self.state["status"] not in {"RUNNING", "INTERRUPTED", "PENDING"} or status not in STOPPED:
            raise ValueError("INVALID_TERMINAL_TRANSITION")
        if not stop:
            raise ValueError("STOP_EVIDENCE_REQUIRED")
        common = {"stop_evidence": stop, "writer_stopped": "true"}
        if status == "COMPLETE":
            if (not OID.fullmatch(source or "") or not ci or ci.get("sha") != source
                    or ci.get("status") != "PASS" or not ci.get("run_id")):
                raise ValueError("EXACT_SOURCE_CI_REQUIRED")
            common.update(completion_sha=source, source_ci_run=str(ci["run_id"]))
        else:
            if not cancellation_authority:
                raise ValueError("CANCELLATION_AUTHORITY_REQUIRED")
            common["cancellation_authority"] = cancellation_authority
        return self._update(status, common=common)

    def files(self):
        return {INPUT_PATH: self.input_bytes, STATE_PATH: render_header(self.state),
                task_record(self.state["task_id"]): render_header(self.task) + self.task_body}


MAIN = "refs/heads/main"
_CONTROL_HOOK = """#!/bin/sh
input="$DISPATCH_PUSH_HOOK_INPUT"
cat > "$input" || exit 91
seen=0
while read -r local_ref local_oid remote_ref remote_oid; do
    if [ "$remote_ref" != "refs/heads/main" ] ||
       [ "$remote_oid" != "$DISPATCH_EXPECTED_MAIN" ] ||
       [ "$local_oid" != "$DISPATCH_CANDIDATE_MAIN" ]; then
        echo "dispatch: advertised main changed" >&2
        exit 92
    fi
    seen=$((seen + 1))
done < "$input"
[ "$seen" -eq 1 ] || exit 93
if [ -x "$DISPATCH_ORIGINAL_PRE_PUSH" ]; then
    "$DISPATCH_ORIGINAL_PRE_PUSH" "$@" < "$input" || exit $?
fi
"""


class GitDispatch:
    """Publish a single exact child to main using a normal receive-pack transaction."""

    def __init__(self, root):
        self.root = Path(root).resolve()

    def git(self, *args, data=None, env=None, optional=False):
        result = subprocess.run(["git", "-C", str(self.root), *args], input=data,
                                capture_output=True, env=env, check=False)
        if result.returncode:
            if optional:
                return None
            raise ValueError(f"GIT_{args[0].upper()}_FAILED")
        return result.stdout

    def oid(self, *args):
        value = self.git(*args).decode("ascii").strip()
        if not OID.fullmatch(value):
            raise ValueError("EXACT_GIT_OID_REQUIRED")
        return value

    def remote_main(self):
        rows = self.git("ls-remote", "--exit-code", "origin", MAIN).decode("ascii").splitlines()
        if len(rows) != 1:
            raise ValueError("REMOTE_MAIN_UNKNOWN")
        oid, sep, ref = rows[0].partition("\t")
        if sep != "\t" or ref != MAIN or not OID.fullmatch(oid):
            raise ValueError("REMOTE_MAIN_UNKNOWN")
        return oid

    def snapshot(self, expected=None):
        if expected is not None and not OID.fullmatch(expected):
            raise ValueError("EXPECTED_MAIN_REQUIRED")
        remote = self.remote_main()
        if expected is not None and remote != expected:
            raise ValueError("STALE_MAIN")
        self.git("fetch", "--no-tags", "origin", remote)
        if self.remote_main() != remote:
            raise ValueError("STALE_MAIN")
        return remote

    def file(self, commit, path):
        if not OID.fullmatch(commit):
            raise ValueError("EXACT_GIT_OID_REQUIRED")
        return self.git("show", f"{commit}:{path}")

    def pair(self, commit):
        return tuple(self.oid("rev-parse", "--verify", f"{commit}:{p}")
                     for p in (INPUT_PATH, STATE_PATH))

    def read(self, commit, *, expected_pair=None):
        actual_pair = self.pair(commit)
        if expected_pair is not None and actual_pair != expected_pair:
            raise ValueError("STALE_BLOB")
        input_bytes = self.file(commit, INPUT_PATH)
        state_bytes = self.file(commit, STATE_PATH)
        task_path = task_record(read_header(state_bytes).get("task_id"))
        return Control.read(input_bytes, state_bytes, self.file(commit, task_path))

    def task_already_exists(self, commit, task_id):
        path = task_record(task_id).rsplit("/", 1)[0]
        folders = self.git("ls-tree", "-d", "--name-only", f"{commit}:RESULTS").decode("utf-8")
        return any(f"RESULTS/{name}".casefold() == path.casefold() for name in folders.splitlines())

    def verify_clean_writer(self, expected):
        if self.oid("rev-parse", "HEAD") != expected or self.git(
                "--no-optional-locks", "status", "--porcelain=v1", "--untracked-files=all"):
            raise ValueError("WRITER_CHECKOUT_NOT_AT_CLEAN_MAIN")

    def make_commit(self, parent, files, message):
        if not OID.fullmatch(parent) or not files:
            raise ValueError("EXACT_COMMIT_PARENT_AND_DELTA_REQUIRED")
        with TemporaryDirectory(prefix="dispatch-index-") as tmp:
            env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp, "index")))
            self.git("read-tree", parent, env=env)
            for path, raw in files.items():
                oid = self.git("hash-object", "-w", "--stdin", data=raw).decode("ascii").strip()
                if oid != blob_id(raw):
                    raise ValueError("GIT_BLOB_IDENTITY_MISMATCH")
                self.git("update-index", "--add", "--cacheinfo", f"100644,{oid},{path}", env=env)
            tree = self.git("write-tree", env=env).decode("ascii").strip()
        return self.oid("commit-tree", tree, "-p", parent, "-m", message)

    def push_exact(self, commit, expected_main):
        if not OID.fullmatch(commit) or not OID.fullmatch(expected_main):
            raise ValueError("EXACT_GIT_OID_REQUIRED")
        line = self.git("rev-list", "--parents", "-n", "1", commit).decode("ascii").split()
        if line != [commit, expected_main]:
            raise ValueError("EXACT_MAIN_PARENT_MISMATCH")
        if self.remote_main() != expected_main:
            raise ValueError("STALE_MAIN")
        original_hook = self.git("rev-parse", "--path-format=absolute", "--git-path",
                                 "hooks/pre-push").decode("utf-8").strip()
        with TemporaryDirectory(prefix="dispatch-push-") as tmp:
            hook = Path(tmp, "pre-push")
            hook.write_text(_CONTROL_HOOK, encoding="utf-8", newline="\n")
            hook.chmod(0o755)
            env = dict(os.environ, DISPATCH_EXPECTED_MAIN=expected_main,
                       DISPATCH_CANDIDATE_MAIN=commit,
                       DISPATCH_ORIGINAL_PRE_PUSH=Path(original_hook).as_posix(),
                       DISPATCH_PUSH_HOOK_INPUT=Path(tmp, "advertised-input").as_posix())
            result = self.git("-c", f"core.hooksPath={Path(tmp).as_posix()}",
                              "push", "origin", f"{commit}:{MAIN}", env=env, optional=True)
        try:
            durable = self.remote_main()
        except ValueError:
            raise ValueError("PUBLICATION_UNKNOWN") from None
        if durable != commit:
            if result is None and durable != expected_main:
                raise ValueError("STALE_MAIN")
            raise ValueError("PUBLICATION_UNKNOWN")

    def publish_control(self, expected, control, message, *, owner_files=None):
        files = control.files()
        if owner_files:
            if set(files) & owner_files.keys():
                raise ValueError("CONTROL_PATH_CANNOT_BE_REPLACED")
            files.update(owner_files)
        candidate = self.make_commit(expected, files, message)
        for path, raw in files.items():
            if self.file(candidate, path) != raw:
                raise ValueError("COMMIT_CONTROL_READBACK_MISMATCH")
        self.push_exact(candidate, expected)
        stored = self.read(candidate)
        if stored.files() != control.files():
            raise ValueError("DURABLE_CONTROL_READBACK_MISMATCH")
        return candidate
