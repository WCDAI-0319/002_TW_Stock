---
name: optimize
description: Procedure for optimize after selection by CENTRAL/WORKSPACE_POLICY.md.
---

# Optimize

Optimize only an authorized Job/module from decision-time inputs and 2017-2025 evidence. Start with an explicit hypothesis, success criteria, and the preserved champion/baseline. Change one attributable experimental delta/block at a time where that is needed to explain an effect; record the Candidate definition, baseline comparison, PIT status, cross-year robustness, reproducibility inputs, and rejected alternatives in the owning result.

Candidate creation, modification, comparison, combination, retention, replacement, and rejection are autonomous within an active Job Contract. An optimization result remains a Candidate: optimize neither changes current truth nor Freezes or Releases it.

Job1 Select/Entry/Profit/Exit remain frozen. After formal G release, Job2 may recursively cross-compare, backtrack, retune, and recombine its own B--G blocks against full-stack evidence; a locally attributable experiment does not prohibit later integrated feedback. Job4 alone owns a G-conditioned change that crosses back into frozen Job1 alpha.

Validation, `profit_sum`, and Performance have separate downstream roles: validation checks Candidate integrity; `profit_sum` evaluates stacked yearly-reset portfolios; Performance evaluates a fixed Candidate/package. Use diagnosing-bugs, TDD, and code-review methods when implementation defects arise, without creating a parallel project bug skill.

## Complete procedure and completion evidence

Invocation and dependency selection belong solely to `CENTRAL/WORKSPACE_POLICY.md`.

1. Read only: Approved hypothesis/Job envelope, preserved baseline, exact decision-time inputs and Candidate definition. Record attributable deltas, cross-year/regime and interaction evidence, rejected alternatives and reproducibility.
2. Record scoped pre-check authority, protected boundaries, inputs and blockers; do not convert an unsupported assumption into PASS.
3. Perform this Skill's procedure above and retain exact reproducible output/evidence pointers. Another selected Skill retains its own HOW; do not duplicate it here.
4. Run the Skill-owned checks below. At a policy-defined major node, include `major_checks`; these are part of this procedure, not generic lifecycle work. Domain-only procedures with no universal command use the named manual result covering the full applicable package.
5. Record every executable exit/result and the named manual observations with exact task/input/base/status, scoped evidence path/hash, relevant source identities and unresolved findings. Missing/failed/skipped work cannot claim COMPLETE; FAILED/BLOCKED retains its exact reason and partial results. Stop on a violated guard, preserve evidence and restore only when the authorized rollback procedure requires it.

```skill-postchecks
{
  "checks": [],
  "major_checks": [],
  "manual_checks": [
    "hypothesis_candidate_and_attribution"
  ],
  "owner": "SKILLS/optimize/SKILL.md"
}
```
