import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "tools" / "foundation_integrity_audit.py"


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("utf-8") + data).hexdigest()


class FoundationIntegrityAuditTests(unittest.TestCase):
    fieldnames = [
        "generation",
        "id",
        "role",
        "path",
        "containment",
        "required",
        "hash_policy",
        "expected_git_blob_sha",
        "required_marker",
        "forbidden_marker",
        "reference_hash",
        "status",
    ]

    def base_row(self, **overrides):
        row = {
            "generation": "GOV64R_FOUNDATION_V1",
            "id": "ACTIVE_STATUS",
            "role": "ACTIVE_AUTHORITY",
            "path": "CENTRAL/CURRENT_STATUS.md",
            "containment": "REPO_TRACKED",
            "required": "true",
            "hash_policy": "GIT_BLOB_SHA",
            "expected_git_blob_sha": "",
            "required_marker": "JOB2_ACTIVE__G_GATE_BLOCKED",
            "forbidden_marker": "JOB37_CURRENT",
            "reference_hash": "",
            "status": "CURRENT",
        }
        row.update(overrides)
        return row

    def write_manifest(self, repo: Path, rows: list[dict]):
        target = repo / "DATA" / "FOUNDATION_REFERENCE_MANIFEST.csv"
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=self.fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    def run_audit(self, repo: Path):
        return subprocess.run(
            [sys.executable, str(AUDIT), "--repo", str(repo), "--json"],
            capture_output=True,
            text=True,
        )

    def write_compatibility_manifest(self, repo: Path, *, owner_path: str, bound_ids: str = "ACTIVE_STATUS"):
        target = repo / "DATA" / "FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST.csv"
        target.write_text(
            "generation,current_owner_id,current_owner_path,owner_generation,data_generation,source_generation,pit_status,bound_reference_ids,compatibility_mode,promotion_status,compatibility_declaration\n"
            f"TEST,ACTIVE_STATUS,{owner_path},OWNER,DATA,SOURCE,PIT,{bound_ids},EXPLICIT_CURRENT_GENERATION,CURRENT,fixture declaration\n",
            encoding="utf-8",
        )

    def test_accepts_a_pinned_repo_tracked_current_authority(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            authority = repo / "CENTRAL" / "CURRENT_STATUS.md"
            authority.parent.mkdir(parents=True)
            content = b"mainline_status: JOB2_ACTIVE__G_GATE_BLOCKED\n"
            authority.write_bytes(content)
            self.write_manifest(repo, [self.base_row(expected_git_blob_sha=git_blob_sha(content))])

            result = self.run_audit(repo)

            self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual("PASS", json.loads(result.stdout)["status"])

    def test_rejects_external_dependency_without_immutable_provenance(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            self.write_manifest(
                repo,
                [
                    self.base_row(
                        id="EXTERNAL_OHLCV",
                        role="ACTIVE_REFERENCE",
                        path="external://twse/ohlcv-2017-2025",
                        containment="EXTERNAL_HASHED_NOT_REPO_CONTAINED",
                        hash_policy="EXISTS",
                        expected_git_blob_sha="",
                        required_marker="",
                        reference_hash="",
                        status="EXTERNAL_HASHED_NOT_REPO_CONTAINED",
                    )
                ],
            )

            result = self.run_audit(repo)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("EXTERNAL_HASH_MISSING", result.stdout)

    def test_rejects_machine_local_path_in_active_authority(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            authority = repo / "CENTRAL" / "CURRENT_STATUS.md"
            authority.parent.mkdir(parents=True)
            content = b"active_input: C:\\Users\\User\\Desktop\\data.csv\n"
            authority.write_bytes(content)
            self.write_manifest(
                repo,
                [
                    self.base_row(
                        expected_git_blob_sha=git_blob_sha(content),
                        required_marker="",
                    )
                ],
            )

            result = self.run_audit(repo)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("ABSOLUTE_LOCAL_PATH", result.stdout)

    def test_rejects_frozen_hash_drift(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            authority = repo / "CENTRAL" / "CURRENT_STATUS.md"
            authority.parent.mkdir(parents=True)
            authority.write_text("mainline_status: JOB2_ACTIVE__G_GATE_BLOCKED\n", encoding="utf-8")
            self.write_manifest(
                repo,
                [
                    self.base_row(
                        expected_git_blob_sha="0" * 40,
                    )
                ],
            )

            result = self.run_audit(repo)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("HASH_MISMATCH", result.stdout)

    def test_rejects_stale_compatibility_owner_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            repo = Path(temporary)
            authority = repo / "CENTRAL" / "CURRENT_STATUS.md"
            authority.parent.mkdir(parents=True)
            content = b"mainline_status: JOB2_ACTIVE__G_GATE_BLOCKED\n"
            authority.write_bytes(content)
            compatibility = repo / "DATA" / "FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST.csv"
            rows = [
                self.base_row(expected_git_blob_sha=git_blob_sha(content)),
                self.base_row(
                    id="FOUNDATION_COMPATIBILITY_PROMOTION",
                    role="ACTIVE_REFERENCE",
                    path="DATA/FOUNDATION_COMPATIBILITY_PROMOTION_MANIFEST.csv",
                    hash_policy="EXISTS",
                    expected_git_blob_sha="",
                    required_marker="TEST",
                ),
            ]
            self.write_manifest(repo, rows)
            self.write_compatibility_manifest(repo, owner_path="CENTRAL/STALE.md")

            result = self.run_audit(repo)

            self.assertNotEqual(0, result.returncode)
            self.assertIn("COMPATIBILITY_OWNER_PATH_STALE", result.stdout)


if __name__ == "__main__":
    unittest.main()
