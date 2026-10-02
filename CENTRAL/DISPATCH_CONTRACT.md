# Dispatch Construction Contract

Owner: `CENTRAL/DISPATCH_CONTRACT.md`

Read this exact pointer whenever creating, modifying, repairing, resuming or
validating a dispatch. Recovery remains README -> CURRENT_STATUS -> active
CODEX_INPUT/CODEX_JOB_STATE -> ROADMAP -> necessary exact pointers.
WORKSPACE_POLICY owns lifecycle, authority and Skill invocation. This document
owns READY construction and publication procedure. Existing preflight, routing,
runtime, readiness and write-scope tools retain their machine enforcement roles.

## Build and verify READY

1. Fetch and reread `origin/main` and `origin/gpt-dispatch`. Record both exact
   heads and the current control pair. A RUNNING task retains its existing lock;
   resume it through the existing activity procedure. Never construct a competing
   READY or run acquisition preflight to resume it.
2. Choose the exact current main `dispatch_base_commit`. Verify the intended
   checkout is at that commit and the remote main has not moved. Record the
   dispatch transaction's exact `dispatch_parent_commit`. Reject conflicting
   active task, occupied lock or consumed task-bound authorization.
3. Read MAINLINE_AUTHORIZATION and ACTIVE_JOB_CONTRACT at that base. Derive
   `authority_mode` from those owners and the exact user grant. ACTIVE_JOB,
   GOVERNANCE_REOPEN and GOVERNANCE_TRANSITION are distinct existing paths;
   WORKSPACE_POLICY owns their lifecycle and permitted Job relationships.
4. Declare truthful comma-separated `scope_paths` before Skill selection. Include
   every intended changed owner, including governance/tooling/test/CI owners.
   Keep every metadata field in one contiguous top block before the first blank
   line or heading. Current parsers stop there. Reject duplicate keys.
5. Derive project Skills from the exact-base task_class and path_skill_requirements
   through the existing skill_router selection functions. Task-class Skills are
   derived; path-owner Skills are included because the declared scope requires
   them. Declare the exact set in use_skills and safety requirements in
   required_skills. Reject missing, irrelevant or duplicate project Skills.
   Hand-adding an irrelevant Skill cannot bypass routing.
6. Bind reopen/transition ingress under `DATA/Download/` with exact
   USER_AUTHORIZED_REOPEN or USER_AUTHORIZED_TRANSITION metadata, including task,
   mode, target Job, from/to fields where applicable, ROADMAP_JOB scope and 2026
   state. Bind the same fields literally to both control files. The attachment
   belongs only to the dispatch branch; main consumes Git objects/runtime copies.
7. Resolve stable recommended_level through AI_RUNTIME_LEVELS. Bind
   recommended_runtime_display, profile/model/reasoning, executor_thread_id and
   the literal execution_checkout. Native journal metadata must match the selected
   level. A display label or supplied JSON is not runtime/writer proof.
8. Write the final CODEX_INPUT, then compute its final Git blob with its canonical
   path attributes. Write CODEX_JOB_STATE with `input_path: CENTRAL/CODEX_INPUT.md`,
   matching input_hash_or_blob and identical pair fields. Any input edit invalidates
   the prior state hash; rebuild it before validation.
9. Commit the draft transaction only in the dispatch preparation checkout. Before
   publishing READY, run existing validate_dispatch_content with
   ValidateRequiredSkills; run gpt_dispatch_write_scope on the full intended
   parent-to-draft range; run execution_readiness on the actual intended executor
   checkout with the construction inputs below. All checks must pass. A failed
   proof leaves the draft unpublished; coordinator repairs belong here.
10. Publish only the allowed dispatch controls and declared ingress, using an exact
    expected remote head. Reread the final remote pair and attachment as Git
    objects; verify final input blob, pair fields, parent/base and declared ingress
    identities. Verify no undeclared attachment or forbidden owner delta.
11. Repeat the existing readiness/construction checks against the intended
    execution checkout and exact published objects before executor handoff. If
    main, runtime, checkout or control identity moved, hold handoff and rebuild a
    lawful transaction. Codex acquisition preflight remains the absolute execution
    gate and preserves STOP semantics; it never repairs coordinator errors.

## Construction check through existing readiness tooling

Use the executor checkout as `--repo` and pass its literal root, target repository
and exact main base. Draft/published-object runtime copies are read-only inputs.

```powershell
python tools/execution_readiness.py --repo <executor-root> --checkout <executor-root> --target-repo WCDAI-0319/002_TW_Stock --base <exact-main> --phase pre-ready --dispatch-input <input-copy> --dispatch-state <state-copy> --dispatch-ingress <ingress-copy>
```

Omit dispatch-ingress only for a lawful task with no attachment. This extends the
existing readiness seam; it creates no lock, controller or second checker. Scope
truth still requires semantic review of the intended owner delta. The existing
write-scope guard checks the entire draft commit range separately.

## Common failures and prevention

| Failure | Prevention before READY/handoff |
| --- | --- |
| MISS_MODEL / native model or effort mismatch | Resolve the selected LEVEL and check fresh native metadata from the original executor's journal. |
| Missing/mismatched executor_thread_id or execution_checkout | Bind literal identity to both files; verify the actual checkout and origin. |
| Reopen/transition authorization missing or not task-bound | Verify exact USER_AUTHORIZED metadata in the declared Git ingress and both files. |
| Missing/irrelevant/duplicate Skills | Derive from exact-base class and owner scope, then run existing selection validation. |
| Missing or untruthful scope_paths | Classify intended changed owners before selection; reconcile the actual delta. |
| Metadata after a blank line or heading | Keep the complete metadata header contiguous; reject displaced fields before publication. |
| Pair mismatch / stale input blob | Finalize input first, bind its Git blob, then reread both committed objects. |
| Stale base / moved main | Fetch, compare exact main and repeat readiness immediately before handoff. |
| Active task / occupied lock | Preserve the current lock; use same-task activity recovery, never a replacement READY. |
| Wrong mode / Job / 2026 state | Derive from canonical authorization, terminal pointer and task-bound grant; retain reserved gates. |
| Write-scope violation / undeclared ingress | Run existing full-range dispatch write-scope guard and verify declared attachment identities. |
| Dirty/wrong execution checkout | Run readiness on the actual executor root; coordinator resolves preparation errors before publication. |

Artifact ownership and reference discipline follow WORKSPACE_POLICY's Single
Canonical Artifact Rule. Other recovery documents point here instead of copying
this build procedure or failure table.
