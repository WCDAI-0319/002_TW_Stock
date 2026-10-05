---
name: research
description: Procedure for research after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Research

Start with a Problem Brief: problem, evidence, primary/secondary/interaction attribution, frozen modules, allowed scope, PIT limits, deliverable, and user decision. A candidate is evidence only, stored under the owning `RESULTS/` or `DATA/derived/` path, and may not become canonical.

An ordinary Candidate's canonical research record is lightweight:
`RESEARCH_RECORD_V1` with identity, definition/parameters, exact parent/input/source
and result hashes, disposition and its named owners. Owners select one exact JSON
row (Candidate fragment or JSON pointer); definition and
disposition each carry a canonical semantic projection SHA256, and parent hashes
identify actual canonical Candidate rows. These projections avoid self-hash cycles.
Use the existing task evidence owner, not a second registry. This records research without adopting current model
composition. Full snapshots remain required for promotion, baseline adoption or
material architecture survivors. Preserve legacy event/snapshot bytes and coverage.

Research is confined to its assigned Job and never uses 2026 outcomes before Job 5. Diagnose before proposing a change; keep unassigned modules frozen; record caveats and interactions. Hand off an evidence-backed hypothesis to `SKILLS/optimize/SKILL.md`, not directly to validation, Freeze, or release.

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: Problem Brief, active Job SPEC/ROADMAP slice, exact applicable research-registry rows and task evidence/source pointers. Inherit established conclusions; reopen only with the named condition and new contrary or reconciliation evidence.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [
    {
      "id": "research_conclusions",
      "argv": [
        "python",
        "tools/research_conclusion_regression_audit.py",
        "--repo",
        "{repo}"
      ],
      "sources": [
        "tools/research_conclusion_regression_audit.py"
      ]
    }
  ],
  "major_checks": [
    {
      "id": "research_full_regressions",
      "argv": [
        "python",
        "-m",
        "unittest",
        "tests.test_research_conclusion_regression",
        "tests.test_research_knowledge_ownership"
      ],
      "sources": [
        "tests/test_research_conclusion_regression.py",
        "tests/test_research_knowledge_ownership.py"
      ]
    }
  ],
  "manual_checks": [
    "problem_brief_and_conclusion_inheritance"
  ],
  "owner": "SKILLS/research/SKILL.md"
}
```
