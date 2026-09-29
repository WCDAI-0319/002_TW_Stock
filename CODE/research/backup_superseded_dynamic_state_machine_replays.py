"""Hash-inventory and preserve superseded dynamic-state replay outputs."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
TASK = "JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929"
DEFAULT_SOURCE = ROOT / "DATA/derived/job45_dynamic_state_machine_20260929/replays"
POINTER = ROOT / "DATA/derived/job45_dynamic_state_machine_20260929/superseded_replay_backup_pointer.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inventory(root: Path) -> list[dict[str, object]]:
    return [
        {
            "relative_path": path.relative_to(root).as_posix(),
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        for path in sorted(root.rglob("*"))
        if path.is_file()
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backup-dir", type=Path, required=True)
    args = parser.parse_args()
    source = DEFAULT_SOURCE.resolve(strict=True)
    backup = args.backup_dir.resolve()
    if not source.is_dir() or source.name != "replays":
        raise ValueError(f"unexpected source directory: {source}")
    if ROOT in backup.parents or backup == ROOT:
        raise ValueError("backup directory must remain outside the active repository")
    if backup.exists():
        raise FileExistsError(backup)
    backup.parent.mkdir(parents=True, exist_ok=True)

    before = inventory(source)
    total_bytes = sum(int(row["bytes"]) for row in before)
    shutil.move(str(source), str(backup))
    after = inventory(backup)
    if before != after:
        raise RuntimeError("SHA256 inventory changed during replay preservation move")

    manifest = {
        "schema_version": 1,
        "task_id": TASK,
        "status": "PRESERVED_SUPERSEDED_NON_CANONICAL_REPLAYS",
        "reason": "Initial replay generation inferred Run1 WEAK state from unmapped RADAR tier/repeat count; exact Run1 labels are required. Preserve all outputs but exclude from ranking/terminal evidence.",
        "source_repository_path": str(source),
        "backup_directory": str(backup),
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "files": len(before),
        "bytes": total_bytes,
        "unique_evidence_deleted": False,
        "inventory": before,
    }
    manifest_path = backup.parent / f"{backup.name}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    pointer = {
        "task_id": TASK,
        "status": manifest["status"],
        "canonical": False,
        "backup_directory": str(backup),
        "manifest_path": str(manifest_path),
        "manifest_sha256": sha256(manifest_path),
        "files": len(before),
        "bytes": total_bytes,
        "unique_evidence_deleted": False,
    }
    POINTER.write_text(json.dumps(pointer, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(pointer, indent=2))


if __name__ == "__main__":
    main()
