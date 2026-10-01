status: USER_AUTHORIZED_REOPEN
task_id: GOV-AI-WORKUNIT-ROUTING-SMOKE-20261002
authority_mode: GOVERNANCE_REOPEN
reopen_job: JOB4_5
mainline_job: JOB4_5
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false

# GOV-AI-WORKUNIT-ROUTING-SMOKE-20261002

## User authorization

The user explicitly authorizes one small governance smoke test to verify that the new dynamic AI-level design is actually executed, not merely documented.

This task is verification-only. It does not authorize research/model/baseline/KPI/G/holdings/2026/Freeze/production/Job transition changes and must not create a follow-on governance task.

## Composite verification goal

After the outer executor acquires RUNNING, it must first normalize this task into a bounded Work Unit Plan before doing substantive work.

The composite work intentionally contains both:

- a very small deterministic/mechanical inspection component using current repository files; and
- a very small semantic/governance interaction analysis concerning the relationship between retry exhaustion and pre-RUNNING MISS_MODEL behavior.

Do not treat this prose as a pre-authored Work Unit Plan. Codex/coordinator must perform the decomposition required by current governance.

## Mandatory execution chain

Before substantive work:

1. Codex/coordinator consumes the dispatch and current exact authority.
2. Produce the normalized Work Unit Plan under the current mandatory decomposition rules.
3. Invoke the applicable Jev routing/matching review on that plan, or record an allowed explicit Jev-unavailable fallback.
4. Deterministically filter reusable agent/thread candidates by lineage/domain/availability/trustworthiness before Jev ranks lawful matches.
5. Finalize routing with stable LEVEL IDs.
6. Actually resume/spawn the selected agent/thread(s) where runtime capability exists.
7. Execute the work units.
8. Produce actual execution receipts and coordinator integration evidence.

Jev is advisory and cannot broaden scope, create authority, alter the runtime-level mapping, or bypass deterministic guards.

## Smoke-test intent

The decomposition must include at least:

- one genuinely mechanical/deterministic unit suitable for the low automatic end of the current mapping; and
- one semantic interaction unit that justifies a materially higher automatic level.

The mechanical work may inspect a few fixed governance/runtime files and report exact deterministic facts such as hashes, mapping rows, or presence/absence of required fields. It must not mutate them.

The semantic unit must answer one narrow question only:

Does the current retry policy correctly keep a pre-RUNNING MISS_MODEL correction outside the retry budget while still preventing a third same-root/same-path retry after RUNNING work has actually failed twice?

Use current canonical authority and implementation only. No redesign unless a critical contradiction is found.

## What this test must prove

A PASS requires evidence that routing is real execution behavior rather than a manifest-only recommendation.

For each finalized work unit, preserve:

- work_unit_id;
- normalized goal/type/dependencies/scope;
- recommended_level;
- resolved current concrete runtime from CENTRAL/AI_RUNTIME_LEVELS.json;
- actual concrete runtime observed from host/runtime evidence;
- reused or spawned agent/thread identity;
- deterministic/Jev matching rationale;
- start/completion status;
- compact output/evidence pointer.

The user-facing terminal summary must show both stable Level and concrete runtime name.

If the runtime cannot actually create/resume a required child agent/thread or cannot execute the resolved level, do not claim successful delegation. Record the exact capability blocker and what was and was not proven.

## Expected contrast

This test is designed so the two units should not collapse to the same difficulty class unless exact evidence explains why. The expected current mapping contrast is approximately:

- low mechanical unit -> LEVEL_1 — GPT-6 Luna / Low;
- semantic governance interaction -> LEVEL_4 — GPT-6.1 Sol / XHigh.

This is an expectation for the smoke test, not a second mapping authority. The canonical current mapping remains CENTRAL/AI_RUNTIME_LEVELS.json.

## Boundaries

- no MODEL/DATA/strategy/research mutation;
- no 2026 access;
- no Job5/6;
- no Freeze/production;
- no generic orchestration framework;
- no follow-on READY;
- no policy edits merely to force the smoke test to pass;
- no fake/substituted agent receipt;
- no retry-budget consumption for pre-RUNNING MISS_MODEL;
- no more than the minimum agent count needed to prove routing.

## Acceptance

PASS only if all are true:

1. RUNNING is acquired normally.
2. A task-local Work Unit Plan is produced before substantive work.
3. Jev routing/matching review or valid explicit fallback is recorded.
4. At least one low-level and one high-level work unit are finalized with distinct stable Levels consistent with canonical mapping.
5. Actual agent/thread execution receipts exist for each delegated unit, including actual concrete runtime.
6. Coordinator integration completes without scope expansion.
7. No protected project/research authority changes.
8. Relevant routing/decomposition/runtime receipt checks pass.
9. Terminal evidence explicitly states whether real multi-runtime/agent orchestration was proven, partially proven, or capability-blocked.
10. Exact-main governance CI and matching COMPLETE ACK finish normally.

A manifest-only result without actual execution receipts is NOT PASS.
