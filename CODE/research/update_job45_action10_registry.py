"""Apply the authorized Job4.5 Action10 durable conclusion reopen."""

from __future__ import annotations

import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pandas as pd

from tools.research_conclusion_regression_audit import claim_digest, registry_digest


ROOT = Path("DATA/derived/job45_action10_reopen_20260929")
REGISTRY_PATH = Path("CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json")
RESULT = Path("RESULTS/JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929.md")
TASK = "JOB4_5-COMPOUND-ACTION10-CAPITAL-ROUTING-EARLY-EXIT-REOPEN-20260929"
QUESTION = "JOB45_RESEARCH_EXECUTION_ABSTRACTION_PARETO"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def main() -> None:
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    question = next(item for item in registry["questions"] if item["question_id"] == QUESTION)
    previous = deepcopy(question)
    evidence_paths = [
        RESULT,
        ROOT / "primary_candidate_summary.csv",
        ROOT / "factorial_interaction_effects.csv",
        ROOT / "serious_survivor_cost_sensitivity.csv",
        ROOT / "research_guard_matrix.csv",
        ROOT / "causal_attribution_2024_2025.csv",
        ROOT / "winner_selection.json",
        ROOT / "research_execution_manifest.json",
    ]
    hashes = {path.as_posix(): sha(path) for path in evidence_paths}
    catalog = pd.read_csv(ROOT / "research_candidate_catalog.csv")
    new_paths = catalog.candidate_id.astype(str).tolist()

    question.update(
        {
            "status": "SUPPORTED",
            "canonical_conclusion": (
                "Under the user's explicit single-KPI correction, Job4.5 terminal selection is determined only after deterministic Action10 filtering, then by maximum full 2017-2025 same-chain compounded terminal wealth at the central 10-bps research convention. Fixed JOB4_RESEARCH_BASELINE_V4 and continuous fractional-equivalent shared-cash/G/RED/no-leverage accounting were preserved. A complete 16-cell pool/routing/early-exit/replacement interaction matrix plus 15 integrated variants produced 31 lawful primary candidates. A10_Q90_D10_ADV25 is the unique winner within 1e-12 at 5.37205626623512x terminal wealth and 20.538762381827302% geometric return, with maximum 10 routine actions per day and zero days above ten; separately labeled mandatory exceptions are limited to genuine inherited lifecycle full reductions and G/RED cap reductions. It remains first among six serious survivors at 5/10/25 bps. Earlier multi-objective Pareto evidence and execution-risk cautions remain retained, but that Pareto set no longer owns terminal selection. The result is PIT_PROXY_RESEARCH_ONLY and NOT_FROZEN; production fills/capacity/calibrated costs, Job5/6 and 2026 remain outside authority."
            ),
            "evidence_pointers": [path.as_posix() for path in evidence_paths],
            "evidence_hashes": hashes,
            "hash_mode": "UTF8_LF",
            "established_by_tasks": list(dict.fromkeys(question["established_by_tasks"] + [TASK])),
            "still_unknown": [
                "Separate user Freeze/production decision for A10_Q90_D10_ADV25.",
                "Production broker routing, exact capacity, queue/fill, integer or odd-lot handling and calibrated realized costs.",
                "Independent future out-of-sample durability; 2026 outcomes remain sealed."
            ],
            "tested_paths": list(dict.fromkeys(question["tested_paths"] + new_paths)),
            "last_verified_main_sha": "5cfd25031cdf7ada633c19a46c0944a806899af8",
        }
    )
    dispositions = dict(question["path_dispositions"])
    dispositions.update({candidate: "TESTED_SUPPORTED" for candidate in new_paths})
    question["path_dispositions"] = dispositions

    new_evidence = [path.as_posix() for path in evidence_paths]
    new_hashes = {path: hashes[path] for path in new_evidence}
    previous_claim = claim_digest(previous)
    replacement_claim = claim_digest(question)
    review = {
        "schema_version": 1,
        "task_id": TASK,
        "question_id": QUESTION,
        "disposition": "ACCEPTED",
        "reviewer_role": "INDEPENDENT_REVIEWER",
        "independent_reviewers": [
            "reopen_spec_review independent specification reviewer",
            "reopen_standards_review independent standards reviewer",
        ],
        "previous_claim_sha256": previous_claim,
        "replacement_claim_sha256": replacement_claim,
        "evidence_hashes": new_hashes,
        "rationale": "Two independent read-only reviews verified the final corrected engine semantics, 43 current replay cells, Action10 and mandatory-exception ledgers, unique compound-return ranking, cost sensitivity, causal attribution, source lineage and protected research-only boundaries after all identified defects were repaired and replayed.",
    }
    review_path = ROOT / "registry_reopen_review.json"
    review_path.write_text(json.dumps(review, indent=2) + "\n", encoding="utf-8")
    question["reopen_record"] = {
        "condition": "NEW_CONTRARY_EVIDENCE",
        "previous_claim_sha256": previous_claim,
        "replacement_claim_sha256": replacement_claim,
        "contrary_observation": "The user explicitly corrected the terminal objective from multi-objective Pareto choice to one full-horizon compound-return KPI under a hard maximum of ten routine actions per trading day; the corrected Action10 replay establishes one unique lawful winner.",
        "reason": "Supersede only the prior Pareto terminal selection logic while retaining its measured evidence and production-execution cautions.",
        "evidence_pointers": new_evidence,
        "evidence_hashes": new_hashes,
        "hash_mode": "UTF8_LF",
        "review_artifact": review_path.as_posix(),
        "review_sha256": sha(review_path),
    }
    REGISTRY_PATH.write_text(
        json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    registry_sha = registry_digest(registry)
    report_sha = sha(RESULT)
    semantic_md = ROOT / "independent_semantic_review.md"
    semantic_md.write_text(
        "# Independent semantic review\n\n"
        f"Task: `{TASK}`\n"
        "Reviewer roles: independent specification and standards reviewers\n"
        "Status: `PASS`\n\n"
        "The final reviews independently reconciled all 43 current replay cells and their 2017-2025 annual, NAV and event evidence; verified current engine and callback pins; found no mandatory buys, non-full lifecycle exceptions, lost suspended-exit intent, routine-budget breach, G/RED buy, cash/accounting failure or 2026 access; and reproduced the unique lawful compound-return winner and cost-family ordering. The earlier invalid replay generations remain locally separated and are excluded from terminal evidence. No unresolved semantic finding remains. This review approves the research result, not production Freeze or broker execution.\n",
        encoding="utf-8",
    )
    record = {
        "schema_version": 1,
        "task_id": TASK,
        "status": "PASS",
        "report_path": RESULT.as_posix(),
        "report_sha256": report_sha,
        "registry_sha256": registry_sha,
        "independent_reviewers": [
            "reopen_spec_review independent specification reviewer",
            "reopen_standards_review independent standards reviewer",
        ],
        "unresolved_findings": [],
        "rationale": "Two independent read-only reviews accepted the corrected 43-cell Action10 evidence, unique sole-KPI winner, lifecycle exception semantics, complete lineage and protected research-only boundaries after mandatory replays.",
    }
    (ROOT / "semantic_review_record.json").write_text(
        json.dumps(record, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
