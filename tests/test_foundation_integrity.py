import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "foundation_integrity_audit.py"

FIELDS = [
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


def git_blob_sha(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("utf-8")
    return hashlib.sha1(header + data).hexdigest()


def write_manifest(repo: Path, rows):
    path = repo / "DATA" / "FOUNDATION_REFERENCE_MANIFEST.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def run_audit(repo: Path):
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--repo", str(repo), "--json"],
        text=True,
        capture_output=True,
        check=False,
    )


class FoundationIntegrityAuditTests(unittest.TestCase):
    def base_row(self, **overrides):
        row = {
            "generation": "TEST_V1",
            "id": "AUTH",
            "role": "ACTIVE_AUTHORITY",
            "path": "MODEL/current.txt",
            "containment": "REPO_TRACKED",
            "required": "true",
            "hash_policy": "EXISTS",
            "expected_git_blob_sha": "",
            "required_marker": "CURRENT",
            "forbidden_marker": "STALE",
            "reference_hash": "",
            "status": "CURRENT",
        }
        row.update(overrides)
        return row

    def test_current_repository_foundation_is_clean(self):
        result = run_audit(ROOT)
        self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["total_unresolved"], 0)

    def test_missing_repo_path_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            write_manifest(repo, [self.base_row(path="MODEL/missing.txt", required_marker="")])
            result = run_audit(repo)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("MISSING_REPO_PATH", result.stdout)

    def test_absolute_local_path_in_active_authority_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            target = repo / "MODEL" / "current.txt"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("CURRENT\nsource=C:\\Users\\User\\Desktop\\OPEN_AI\\x.csv\n", encoding="utf-8")
            write_manifest(repo, [self.base_row()])
            result = run_audit(repo)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("ABSOLUTE_LOCAL_PATH", result.stdout)

    def test_hash_mismatch_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            target = repo / "MODEL" / "current.txt"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("CURRENT\n", encoding="utf-8")
            write_manifest(
                repo,
                [self.base_row(hash_policy="GIT_BLOB_SHA", expected_git_blob_sha="0" * 40)],
            )
            result = run_audit(repo)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("HASH_MISMATCH", result.stdout)

    def test_forbidden_stale_marker_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            target = repo / "MODEL" / "current.txt"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("CURRENT\nSTALE\n", encoding="utf-8")
            write_manifest(repo, [self.base_row()])
            result = run_audit(repo)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("FORBIDDEN_MARKER", result.stdout)

    def test_external_dependency_requires_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            write_manifest(
                repo,
                [
                    self.base_row(
                        id="EXT",
                        role="REFERENCE_DATA",
                        path="external://run-one/legacy_sources",
                        containment="EXTERNAL_HASHED_NOT_REPO_CONTAINED",
                        hash_policy="EXTERNAL_REFERENCE_HASH",
                        required_marker="",
                        forbidden_marker="",
                        reference_hash="",
                        status="EXTERNAL_HASHED_NOT_REPO_CONTAINED",
                    )
                ],
            )
            result = run_audit(repo)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("EXTERNAL_HASH_MISSING", result.stdout)

    def test_cold_evidence_may_preserve_historical_absolute_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            target = repo / "RESULTS" / "historical.txt"
            target.parent.mkdir(parents=True, exist_ok=True)
            content = "C:\\Users\\User\\Desktop\\OPEN_AI\\historical.csv\n"
            target.write_text(content, encoding="utf-8")
            write_manifest(
                repo,
                [
                    self.base_row(
                        id="COLD",
                        role="COLD_EVIDENCE",
                        path="RESULTS/historical.txt",
                        required_marker="",
                        forbidden_marker="",
                        hash_policy="GIT_BLOB_SHA",
                        expected_git_blob_sha=git_blob_sha(content.encode("utf-8")),
                    )
                ],
            )
            result = run_audit(repo)
            self.assertEqual(result.returncode, 0, msg=result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
