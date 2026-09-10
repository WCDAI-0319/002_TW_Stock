"""Run the approved Job 1 TW-G historical daily materialization."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from CODE.tw_g.calendar import load_legacy_taiwan_calendar
from CODE.tw_g.materialize import materialize_foundation, sha256_file


TRUSTED_INPUT_SHA256 = {
    "fred_daily_l1_panel.csv": "a6e3f0a534b55fe8298c7339da5e0d6857f5d40f713332b94387ed3d5e21a1e2",
    "tw_g_source_certification_final.csv": "90645dda9b8e7908d69380580893d9151772ddf253b42c0ac55834874a46813e",
    "run_one_read_only/01_Raw_Market_2017_2021.zip": "1711dff8eed15fcc9493343d7cd0792ac856a3065d235746943bb57f020079ca",
    "run_one_read_only/02_Raw_Market_2022_2025.zip": "b4aaa9258bc351569c023f6ee896802c6000718cec7b79ef618116474f58277a",
}


def source_hashes_verified(source_hashes: dict[str, str]) -> bool:
    return all(source_hashes.get(name) == expected for name, expected in TRUSTED_INPUT_SHA256.items())


def run(repo_root: Path, run_one_root: Path, output_dir: Path, *, verify_determinism: bool = True) -> dict[str, object]:
    evidence_root = repo_root / "DATA" / "evidence" / "tw_g_gpt_handoff_20260910" / "run_one"
    fred_path = evidence_root / "DATA" / "derived" / "DATA_PIT_CERTIFICATION_FINAL" / "fred_daily_l1_panel.csv"
    certification_path = (
        evidence_root / "DATA" / "derived" / "DATA_PIT_CERTIFICATION_FINAL" / "tw_g_source_certification_final.csv"
    )
    archives = [
        run_one_root / "HISTORY" / "legacy_sources" / "01_Raw_Market_2017_2021.zip",
        run_one_root / "HISTORY" / "legacy_sources" / "02_Raw_Market_2022_2025.zip",
    ]
    for path in [fred_path, certification_path, *archives]:
        if not path.is_file():
            raise FileNotFoundError(path)
    dates, calendar_hashes = load_legacy_taiwan_calendar(archives, range(2017, 2026))
    fred_l1 = pd.read_csv(fred_path, dtype={"sensor_id": "string", "series_id": "string"})
    certification = pd.read_csv(certification_path, dtype={"sensor_id": "string", "pool": "string"})
    source_hashes = {
        "fred_daily_l1_panel.csv": sha256_file(fred_path),
        "tw_g_source_certification_final.csv": sha256_file(certification_path),
        **{f"run_one_read_only/{name}": digest for name, digest in calendar_hashes.items()},
    }
    source_evidence_verified = source_hashes_verified(source_hashes)
    if not source_evidence_verified:
        raise ValueError("TW-G certified source evidence hash mismatch")
    files = materialize_foundation(
        decision_dates=dates,
        fred_l1=fred_l1,
        certification=certification,
        output_dir=output_dir,
        source_hashes=source_hashes,
        source_evidence_verified=source_evidence_verified,
    )
    manifest = json.loads(files["source_manifest"].read_text(encoding="utf-8"))
    deterministic = True
    if verify_determinism:
        with TemporaryDirectory() as temporary_directory:
            replay_files = materialize_foundation(
                decision_dates=dates,
                fred_l1=fred_l1,
                certification=certification,
                output_dir=Path(temporary_directory),
                source_hashes=source_hashes,
                source_evidence_verified=source_evidence_verified,
            )
            replay_manifest = json.loads(replay_files["source_manifest"].read_text(encoding="utf-8"))
            deterministic = manifest["output_frame_sha256"] == replay_manifest["output_frame_sha256"]
    replay_result = {
        "deterministic_replay_match": deterministic,
        "output_frame_sha256": manifest["output_frame_sha256"],
        "decision_rows": manifest["decision_rows"],
    }
    replay_path = output_dir / "deterministic_replay.json"
    replay_path.write_text(json.dumps(replay_result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if not deterministic:
        raise RuntimeError("TW-G deterministic replay hash mismatch")
    return {"files": {name: str(path) for name, path in files.items()}, **replay_result}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--run-one-root", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--skip-determinism-check", action="store_true")
    args = parser.parse_args()
    repo_root = args.repo_root.resolve()
    run_one_root = (args.run_one_root or (repo_root.parent / "飆股")).resolve()
    output_dir = args.output_dir or (
        repo_root / "DATA" / "derived" / "tw_g_job1" / "historical_daily_foundation_20260910"
    )
    result = run(repo_root, run_one_root, output_dir, verify_determinism=not args.skip_determinism_check)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
