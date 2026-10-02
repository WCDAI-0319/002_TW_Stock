status: USER_AUTHORIZED_REOPEN
task_id: JOB4-CAPITAL-ROTATION-REOPEN-20261002
authority_mode: GOVERNANCE_REOPEN
reopen_from_job: JOB4_5
reopen_job: JOB4
mainline_job: JOB4
execution_scope: ROADMAP_JOB
uses_2026_outcomes: false
research_plan_path: DATA/Download/JOB4-CAPITAL-ROTATION-REOPEN-20261002/TW_Stock_Job4_Capital_Rotation_Research_Plan_20261002.txt
research_plan_blob: 0b19fee94286b556f9f00f3784ce9c0b92775a3f
open_problems_payload_path: DATA/Download/JOB4-CAPITAL-ROTATION-REOPEN-20261002/OPEN_PROBLEMS_UPDATE.md
open_problems_payload_blob: bd1cefeead8ce4e55a2a03a29096bfc57c1d562d

# User-authorized Job4 mainline reopen

The user explicitly authorized returning to the research mainline and executing
the attached/latest rebased Job4 Capital Rotation W0-W14 research plan.

Capital Rotation belongs to Job4 rather than Job4.5. Run the research as one
ROADMAP_JOB outer lock. Internal W0-W14 checkpoints are not separate terminal
dispatches. Reuse prior evidence and avoid replay of unchanged semantics.

The Open Problems payload is also user-authorized bookkeeping. Write it into the
canonical OPEN_PROBLEMS owner inside this same task without spawning a separate
governance project. It must not delay or expand the Job4 research envelope.

No Freeze, production, Job5, Job6 or 2026 outcome access is authorized.
