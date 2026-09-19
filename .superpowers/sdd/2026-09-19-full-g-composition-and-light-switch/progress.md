# SDD ledger — plan: docs/superpowers/plans/2026-09-19-full-g-composition-and-light-switch.md

Pre-flight: Task 1 produces parameterized engine/materializer inputs consumed by Task 2; Task 2 produces `G_COMPOSITION_STAGE_LOCK` consumed by Task 3.

Pre-flight: Ruling: the prescribed bash task helpers are unavailable on this PowerShell-only host; execute the same test-first task sequence manually and preserve this ledger — cost if wrong: task-completion metadata is manual rather than helper-generated.

Pre-flight: Ruling: explicit user authorization permits execution on `main` under the existing ROADMAP_JOB lock, so no isolated worktree is created — cost if wrong: ordinary checkpoint commits are shared, mitigated by scoped backup and clean-status checks.

Task 1: complete (tests: `python -m unittest tests.test_tw_g_materialize tests.test_tw_g_composition_config tests.test_tw_g_engine` → 39 pass). Ruling: pool budgets remain coverage denominators in Stage 1 until a later candidate evaluation proves an existing direct state-path use; this preserves frozen state-transition logic while allowing a full composition configuration — cost if wrong: pool-relative effects may be weaker than intended and will be surfaced in Stage-1 diagnostics.

Task 2: complete (tests: `python -m unittest tests.test_job2_g_full_composition tests.test_tw_g_composition_config tests.test_tw_g_materialize tests.test_tw_g_engine` → 45 pass; deterministic 64-candidate 2017-2025 replay selected COMPOSITION_027 and serialized `G_COMPOSITION_STAGE_LOCK`). Ruling: strictly positive weights protect all observed evidence; the lock is internal only and does not alter formal release state.
