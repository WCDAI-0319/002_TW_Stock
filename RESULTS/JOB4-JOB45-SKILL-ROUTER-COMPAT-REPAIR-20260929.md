# Job4.5 fractional-phase skill-router compatibility repair

task_id: JOB4-JOB45-SKILL-ROUTER-COMPAT-REPAIR-20260929
status: COMPLETE
mainline_job: JOB4
terminal_status_sync_token: JOB4ROUTER
terminal_gate: JOB4_RESEARCH_BASELINE_V4_ADOPTED__JOB4_5_TRANSITION_AUTHORIZED_PENDING_FORMAL_DISPATCH
jev_checkpoint_manifest: DATA/derived/job45_skill_router_compat_20260929/jev_lifecycle_checkpoints.json

The separately user-authorized Job4.5 transition READY preflight returned STOP before a RUNNING lock. Its machine reason was skill routing rejecting the canonical JOB4_5 mainline identifier, although Roadmap and transition preflight recognize Job 4.5. A separate Job4 GOVERNANCE_REOPEN transaction acquired RUNNING for this purely mechanical repair. The first repair READY initially selected code_workflow's unavailable global implement skill and also STOPped; a new control-plane READY explicitly routed through available project Backup/Rule Audit skills, then acquired RUNNING. Neither STOP mutated main.

The fix accepts exactly canonical integer and one fractional underscore Job IDs and maps JOB4_5 to the exact Roadmap heading Job 4.5; malformed or nonexistent phases still fail closed. No transition authorization, preflight lock, source, PIT, strategy, G, RED, 2026, Freeze or production rule changed. Focused phase and governance-transition tests pass (13 tests); direct current-Roadmap JOB4_5 validation passes; ownership audit passes. A broader legacy router-integration test module has three pre-existing fixture failures because its synthetic repo omits the now-required ACTIVE_JOB_CONTRACT; they are outside this parser fix and are not part of governance CI. Exact pushed-SHA CI remains the terminal gate.

The Job4 research baseline remains V4, research-only and NOT_FROZEN. This same-Job task does not execute Job4.5. The user-authorized transition must be re-dispatched from this terminal main SHA and run through its own formal lock.
