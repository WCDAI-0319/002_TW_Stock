# Scoped Job4 architecture review

## Architecture findings

The existing boundary is sufficient: frozen G supplies a prior observable
state/cap, downstream allocation supplies only relative cohort weights, and
Portfolio/Execution enforces shared cash plus the published cap.  The approved
interface note in `MODEL/ARCHITECTURE.md` makes this ordering explicit.  No G
sensor, threshold, cap, Recovery Wave2 boundary, frozen identity, or Module
Version is changed.  A conditional downstream rule must retain a GLOBAL/no-op
comparator and cannot expand risk as G worsens.

## Next-job plan

This review is evidence within the already authorized Job4 ROADMAP_JOB and is
not a new dispatch.  Job4 may evaluate downstream research Candidates only.
Any Freeze, Job5, 2026 outcome reading, source-policy change, or topology
change remains a separate user decision.
