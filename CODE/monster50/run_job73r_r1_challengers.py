"""Resume JOB73R-R1 only after all challenger streams are frozen on disk."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from CODE.monster50.corporate_action_source import apply_post_event_quarantine
from CODE.monster50.d31_d36_research_protocol import apply_ca_censoring_to_frozen_paths
from CODE.monster50.research_challenger_generator import (
    RESEARCH_OUTPUT_LABEL,
    generate_frozen_challenger_candidates,
)
from CODE.monster50.research_label import build_mother_labels
from CODE.monster50.research_proxy_replay import build_research_proxy_snapshot
from CODE.monster50.run_d31_d36_research_protocol import _label_paths
from CODE.monster50.run_research_proxy import _load_events, _load_market


CHALLENGER_DIRECTORIES = {
    "M50-A": "job73r_m50_a_20260914",
    "M50-B": "job73r_m50_b_20260914",
    "M50-C": "job73r_m50_c_20260914",
}
EXPECTED_CONFIGURATION_SHAS = {
    "M50-A": "1c58851aad7cc1596e02e1b7e0390dde294cbf22eca2ab925fb9c91e4cc7959c",
    "M50-B": "56bad2aec2b24146f32f26941e602f6710b6f4f264baac9045ef954fd957df69",
    "M50-C": "fc408ac11c5167fe130839593cc704fef8aaaf0ccbb876778f2670ab03cde1b5",
}
DERIVED_ROOT = ROOT / "DATA" / "derived" / "monster50_job1"
MISSING_EVENT_PATH = DERIVED_ROOT / "ca_accounting_closure_20260910" / "event_terms_affected_paths_2017_2025.csv"
BASELINE_CANDIDATES = DERIVED_ROOT / "d31_d36_research_protocol_20260914" / "candidates_2017_2025.csv"
COMPARISON_PATH = DERIVED_ROOT / "m50_vs_a_b_c_comparison_20260915.csv"


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _load_and_verify_manifest(challenger: str, path: Path) -> dict[str, object]:
    manifest = json.loads(path.read_text(encoding="utf-8"))
    if manifest.get("challenger") != challenger:
        raise ValueError(f"{challenger} manifest challenger identity is ambiguous")
    declared = manifest.get("canonical_configuration_sha256", manifest.get("configuration_sha256"))
    expected = EXPECTED_CONFIGURATION_SHAS[challenger]
    if declared != expected:
        raise ValueError(f"{challenger} frozen configuration SHA mismatch")
    canonical = manifest.get("canonical_configuration_json")
    if not isinstance(canonical, str) or _sha256_bytes(canonical.encode("utf-8")) != expected:
        raise ValueError(f"{challenger} frozen canonical configuration mutation")
    return manifest


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def materialize_frozen_candidate_streams(
    snapshot: pd.DataFrame,
    manifest_paths: dict[str, Path],
    output_dirs: dict[str, Path],
) -> dict[str, dict[str, object]]:
    """Write all candidate-only artifacts; callers may not run diagnostics here."""
    if set(manifest_paths) != set(CHALLENGER_DIRECTORIES) or set(output_dirs) != set(CHALLENGER_DIRECTORIES):
        raise ValueError("JOB73R-R1 requires exactly the frozen M50-A, M50-B, and M50-C streams")
    manifests = {name: _load_and_verify_manifest(name, manifest_paths[name]) for name in CHALLENGER_DIRECTORIES}
    artifacts: dict[str, dict[str, object]] = {}
    for challenger in CHALLENGER_DIRECTORIES:
        candidates = generate_frozen_challenger_candidates(snapshot, manifests[challenger])
        output_dir = output_dirs[challenger]
        output_dir.mkdir(parents=True, exist_ok=True)
        candidate_path = output_dir / "candidates_2017_2025.csv"
        candidates.to_csv(candidate_path, index=False)
        artifact = {
            "challenger": challenger,
            "candidate_stream_path": str(candidate_path.relative_to(ROOT)).replace("\\", "/") if candidate_path.is_relative_to(ROOT) else str(candidate_path),
            "candidate_stream_sha256": _sha256(candidate_path),
            "row_count": int(len(candidates)),
            "frozen_configuration_sha256": EXPECTED_CONFIGURATION_SHAS[challenger],
            "frozen_manifest_sha256": _sha256(manifest_paths[challenger]),
            "research_output_label": RESEARCH_OUTPUT_LABEL,
            "barrier": "candidate_only_artifact; no CA-censor or research-label access occurred in this function",
        }
        artifact_path = output_dir / "candidate_stream_manifest.json"
        artifact_path.write_text(json.dumps(artifact, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
        artifacts[challenger] = artifact
    return artifacts


def _candidate_keys(rows: pd.DataFrame) -> set[tuple[str, str]]:
    return {
        (str(pd.Timestamp(row.date).date()), str(row.code).zfill(4))
        for row in rows.loc[:, ["date", "code"]].drop_duplicates().itertuples(index=False)
    }


def _post_freeze_diagnostic(
    challenger: str,
    candidates: pd.DataFrame,
    market: pd.DataFrame,
    labels: pd.DataFrame,
    missing_events: pd.DataFrame,
    candidate_artifact: dict[str, object],
) -> tuple[dict[str, object], pd.DataFrame]:
    frozen_candidates = candidates.copy()
    frozen_candidates["date"] = pd.to_datetime(frozen_candidates["date"], errors="raise")
    frozen_candidates["code"] = frozen_candidates["code"].astype(str).str.zfill(4)
    paths = _label_paths(market, frozen_candidates)
    eligible = frozen_candidates.merge(
        paths[["signal_date", "code"]], left_on=["date", "code"], right_on=["signal_date", "code"],
        how="inner", validate="one_to_one",
    ).drop(columns=["signal_date"])
    censor = apply_ca_censoring_to_frozen_paths(eligible, paths, missing_events)
    admissible = censor["admissible"].merge(labels, on=["date", "code"], how="inner", validate="one_to_one")
    output_dir = DERIVED_ROOT / CHALLENGER_DIRECTORIES[challenger]
    excluded_path = output_dir / "censored_candidate_label_paths_2017_2025.csv"
    censor["excluded"].to_csv(excluded_path, index=False)
    yearly = frozen_candidates.assign(year=frozen_candidates["date"].dt.year).groupby("year").size()
    diagnostic = {
        "task_id": "JOB73R-R1-MONSTER50-CHALLENGER-RUNTIME-RECOVERY-20260915",
        "challenger": challenger,
        "status": "RESEARCH_ONLY_POST_FREEZE_DESCRIPTIVE_DIAGNOSTIC",
        "research_output_label": RESEARCH_OUTPUT_LABEL,
        "candidate_artifact": candidate_artifact,
        "candidate_count": int(len(frozen_candidates)),
        "label_window_eligible_candidate_count": int(len(eligible)),
        "incomplete_label_window_candidate_count": int(len(frozen_candidates) - len(eligible)),
        "ca_censored_candidate_label_path_count": int(censor["excluded_count"]),
        "ca_admissible_candidate_label_path_count": int(censor["admissible_count"]),
        "admissible_label_hit_rate": float(admissible["label_hit_50pct"].mean()) if len(admissible) else None,
        "admissible_label_positive_count": int(admissible["label_hit_50pct"].sum()) if len(admissible) else 0,
        "yearly_candidate_density": {str(year): int(count) for year, count in yearly.items()},
        "censored_candidate_label_paths": {
            "path": str(excluded_path.relative_to(ROOT)).replace("\\", "/") if excluded_path.is_relative_to(ROOT) else str(excluded_path),
            "sha256": _sha256(excluded_path),
        },
        "caveat": "One descriptive post-freeze research diagnostic only; no formal PIT/source/release claim or retuning is permitted.",
    }
    (output_dir / "diagnostics.json").write_text(json.dumps(diagnostic, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
    return diagnostic, admissible


def main() -> None:
    market = _load_market()
    quarantined_market = apply_post_event_quarantine(market, _load_events(), sessions=60)
    intervals = pd.read_csv(DERIVED_ROOT / "industry_intervals_2017_2025.csv", dtype={"code": str})
    snapshot = build_research_proxy_snapshot(quarantined_market, intervals)
    manifest_paths = {name: DERIVED_ROOT / directory / "protocol_manifest.json" for name, directory in CHALLENGER_DIRECTORIES.items()}
    output_dirs = {name: DERIVED_ROOT / directory for name, directory in CHALLENGER_DIRECTORIES.items()}
    artifacts = materialize_frozen_candidate_streams(snapshot, manifest_paths, output_dirs)

    # This is intentionally after every candidate artifact exists and has a hash.
    missing_events = pd.read_csv(MISSING_EVENT_PATH, dtype={"code": str})
    if len(missing_events) != 111 or not missing_events["event_accounting_status"].eq("CA_SOURCE_MISSING_FAIL_CLOSED").all():
        raise ValueError("the expected 111 source-missing CA residual events are not intact")
    labels = build_mother_labels(market)
    baseline = pd.read_csv(BASELINE_CANDIDATES, dtype={"code": str})
    baseline_keys = _candidate_keys(baseline)
    all_label_positive_count = int(labels["label_hit_50pct"].sum())
    comparison_rows = []
    for challenger in CHALLENGER_DIRECTORIES:
        candidates = pd.read_csv(output_dirs[challenger] / "candidates_2017_2025.csv", dtype={"code": str})
        diagnostic, admissible = _post_freeze_diagnostic(challenger, candidates, market, labels, missing_events, artifacts[challenger])
        keys = _candidate_keys(candidates)
        overlap = len(keys & baseline_keys)
        code_counts = candidates["code"].astype(str).value_counts()
        comparison_rows.append({
            "strategy": challenger,
            "candidate_count": diagnostic["candidate_count"],
            "candidate_days": int(candidates["date"].nunique()),
            "mean_candidates_per_candidate_day": float(len(candidates) / candidates["date"].nunique()) if len(candidates) else 0.0,
            "max_candidates_per_day": int(candidates.groupby("date").size().max()) if len(candidates) else 0,
            "top_code_candidate_share": float(code_counts.iloc[0] / len(candidates)) if len(candidates) else 0.0,
            "ca_censored_count": diagnostic["ca_censored_candidate_label_path_count"],
            "ca_censor_rate": float(diagnostic["ca_censored_candidate_label_path_count"] / diagnostic["label_window_eligible_candidate_count"]) if diagnostic["label_window_eligible_candidate_count"] else None,
            "admissible_label_path_count": diagnostic["ca_admissible_candidate_label_path_count"],
            "admissible_label_hit_rate": diagnostic["admissible_label_hit_rate"],
            "admissible_label_recall": float(diagnostic["admissible_label_positive_count"] / all_label_positive_count) if all_label_positive_count else None,
            "baseline_m50_overlap_count": overlap,
            "baseline_m50_overlap_share": float(overlap / len(keys)) if keys else 0.0,
            "incremental_candidates_vs_m50": int(len(keys - baseline_keys)),
            "yearly_candidate_density_json": json.dumps(diagnostic["yearly_candidate_density"], sort_keys=True),
            "research_output_label": RESEARCH_OUTPUT_LABEL,
        })
    pd.DataFrame(comparison_rows).to_csv(COMPARISON_PATH, index=False)
    print(json.dumps({"candidate_artifacts": artifacts, "comparison_path": str(COMPARISON_PATH.relative_to(ROOT))}, ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
