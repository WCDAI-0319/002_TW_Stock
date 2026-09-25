# T86 information-value problem brief and execution ledger

Task: JOB3-T86-INFORMATION-VALUE-TEST-20260925
Base: f56fb883a4753a19ba170537cae6ad1367e3091f

## Problem and frozen boundary

Does reconstructed institutional flow add ranking information beyond ret20?
Primary attribution is ranking; secondary is funded exposure; their interaction
is portfolio NAV. All non-ranking modules and identity rows remain fixed.
Research evidence only; Rescue stays terminal, Job4 unopened, 2026 sealed.
User decisions on reopening/promotion remain reserved.

## Predeclared center (before new flow/label analysis)

Investment-trust 20-source-session directional flow strength:
sum(net shares) / sum(abs(net shares)). This dimensionless own-flow normalization
measures persistent institutional accumulation, not ownership or turnover intensity.
An observed all-zero window has strength zero; any missing session remains NA.
Choose trust because its institutional role and labels span both source regimes;
dealer flow includes hedging and foreign has a legacy semantic break.
Diagnostic family only: trust, dealer, modern foreign; 5 and 20 sessions;
cumulative signed shares, normalized strength and mean sign persistence.
No total/native-foreign score and no semantic bridging or missing-value filling.

Center score = same-signal-date percentile of trust20 strength, computed over
unique eligible codes (not repeated policy identities). Missing T86 gets neutral
0.5 for T86-only; combined falls back exactly to ret20. Combine percentiles with
T86 weight 0.5. Priority multiplier = 0.5 + percentile. Normalize within original
signal cohorts exactly as incumbent; no identity sorting, additions or deletions.
Hypothesis chosen for semantic defensibility, not in-sample strongest return.

At signal-date close, consume only source snapshots whose reconstructed earliest
use is <= that date 13:30 Asia/Taipei; same-date reports cannot enter. Windows
use source sessions, never sparse observations. Historical availability remains
an assumption, not retrospective PIT certification.

## Gate and bounded neighbourhood

Measure year-wise AUC, rank correlation, leader decile/quartile capture/enrichment,
same-date controls, conditional lift within ret20 deciles, coverage and lane
concentration. Industry taxonomy unavailable in frozen carrier: explicitly report
this limit rather than infer industry from code. Report code concentration too.
Use annual retrospective return labels only in diagnostics. Original R2 full
cohort and replay-eligible cohort are separate and reconciled by exact identities.
Treat positive trust20 within-ret20 AUC (>0.5) in >= half available years and
positive pooled conditional lift as sufficient exploratory incremental evidence
for weak/center/strong combined weights 0.25/0.5/0.75. No search or target-year
optimization. Primary NAVs run even for a weak gate to quantify the null.
Neighbourhood diagnostics are run only if gate passes; NAV robustness then uses
those same two neighbours, no additional formulation. No inferential p-value
claims from overlapping identities; yearly consistency is descriptive only.

## Implementation / verification plan

1. Public seam `flow_features`: full-calendar windows, missingness, regime NA.
2. Public seam `join_available_features`: as-of cutoff, future mutation invariance.
3. Public seam `priority_rows`: identity preservation, outcome independence,
   neutral/fallback handling and frozen normalization.
4. Manifest-selected source hashes and quarantine input hashes before use.
5. Reuse frozen NAV engine unchanged; verify all input identity/non-ranking
   columns, cash/G constraints and report inherited per-code cap semantics.
6. Persist compact diagnostics, candidate manifests, NAV and conversion evidence.
7. Independent Standards/Spec review, scoped tests, final governance publish.

Ruling: active approved Contract supplies implementation/seam authorization;
do not recreate launch planning, new worktree, task or lock. Task-local research
outputs serve as the execution ledger; quarantine remains read-only.

## Execution ledger

- T0: exact source authority and incumbent interfaces read; current lock resumed.
- Input read rule: selected normalization manifest only; no directory glob.
