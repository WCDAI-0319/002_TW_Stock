# TW_Stock

Run Two canonical repository. `main` owns research, governance, data, code, tests, and durable project truth. `gpt-dispatch` is a narrow control plane and must never mirror repository truth.

## Default recovery

Read progressively; do not whole-repo scan by default.

1. `README.md`
2. `CENTRAL/CURRENT_STATUS.md`
3. follow the `ACTIVE_TASK` pointer in that file
4. read only the task-specific exact pointers it lists

Read a whole file only when the referenced section is insufficient. Whole-repo semantic scans are reserved for governance audits, unresolved reference failures, or explicit user requests.

## Authority map

| Concern | Canonical owner |
| --- | --- |
| mutable current execution state | `CENTRAL/CURRENT_STATUS.md` |
| research/model contracts | `CENTRAL/SPEC.md` and canonical files under `MODEL/` |
| research sequence and user gates | `CENTRAL/ROADMAP.md` |
| workflow/routing/Git/audit/backup/runtime mechanics | `CENTRAL/WORKSPACE_POLICY.md` |
| data roles and PIT semantics | `DATA/DATA_CATALOG.md` |
| concrete source provenance | `DATA/SOURCE_MANIFEST.md` |
| operational procedures | `SKILLS/*/SKILL.md` |
| pointer-only recovery aid | `HANDOFF.md` |
| superseded/historical material | `HISTORY/` |
| active/retained research evidence | `RESULTS/ACTIVE/` |

A mutable fact has one canonical owner. Other files point to it; they do not copy its changing value.

## Protected research boundaries

- Run One is read-only evidence.
- Job 2 requires explicit user approval before it starts.
- 2026 strategy outcomes remain sealed until the authorized forward-check gate.
- PIT/source discipline is fail-closed and may not be weakened.
- Job37/TW-G source recovery is `FREE_ONLY`.
- Frozen formulas, weights, thresholds, caps, NA semantics, and accepted research conclusions are not changed by governance work.
- Job34 retained raw cache/evidence and Monster50/Rapid20/TW-G provenance remain traceable.

For mechanics, read `CENTRAL/WORKSPACE_POLICY.md`; for current work, read only `CENTRAL/CURRENT_STATUS.md`.