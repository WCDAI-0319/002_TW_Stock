status: READY
task_id: GOV75R-INSTALL-MATT-POCOCK-SKILLS-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f760f3a0d58e462d84d8a03d8f2206a40b0cee63
dispatch_parent_commit: 58568a12b5f604e390f097497d4148bbf0b6a439
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV75R

objective:
Install Matt Pocock's official skills into this repository for Codex use, project-local only, without changing any model/data/research truth and without overwriting or redefining the repository's existing SKILLS/** authorities.

upstream:
- source: mattpocock/skills
- official Codex/other-agent install route: npx skills@latest add mattpocock/skills
- project-local only; do not use --global
- include setup-matt-pocock-skills
- install stable published skills only; exclude deprecated and in-progress material

required_work:
1. Inspect existing repo skill discovery/layout and the current skills CLI help before installing.
2. Use the upstream skills.sh installer or its documented project-local equivalent targeting Codex.
3. Preserve existing root SKILLS/** unchanged unless a minimal non-semantic registration pointer is technically required.
4. Do not create duplicate copies of the same Matt Pocock skill across multiple active discovery locations. If the installer creates symlinks/agent pointers, keep one canonical project-local copy.
5. Ensure at minimum these stable skills are available after install:
   - setup-matt-pocock-skills
   - grill-me
   - grilling
   - grill-with-docs
   - to-spec
   - to-tickets
   - implement
   - tdd
   - code-review
   - improve-codebase-architecture
   - diagnosing-bugs
6. Prefer installing the complete stable official set if the installer cleanly supports that without deprecated/in-progress material.
7. Record exact installed skill names and locations.
8. Run the upstream setup-matt-pocock-skills guidance only insofar as it configures project-local discovery; do not let it rewrite TW_Stock governance, AGENTS, model contracts, dispatch protocol, or authority ownership.
9. If upstream setup proposes conflicting workflow changes, leave them unapplied and document them for later review.

guardrails:
- No global install.
- No model/data/source/research changes.
- No 2026 outcomes.
- No changes to gpt-dispatch from main executor.
- No replacement of existing SKILLS/**.
- No automatic adoption of Matt Pocock workflow rules into TW_Stock governance yet; this task is installation only.
- No agents/subagents/workers.

verification:
- enumerate installed project-local skill directories;
- verify every installed SKILL.md parses/is discoverable by Codex;
- verify minimum required skill list above;
- confirm no deprecated/in-progress skills;
- repository ownership audit;
- git diff --check;
- workspace hygiene;
- exact final main SHA governance.yml SUCCESS before terminal ACK.

output:
RESULTS/GOV75R_MATT_POCOCK_SKILLS_INSTALL_20260919.md

completion:
GOV75R_MATT_POCOCK_SKILLS_INSTALL_COMPLETE
GOV75R_MATT_POCOCK_SKILLS_INSTALL_BLOCKED
GOV75R_MATT_POCOCK_SKILLS_INSTALL_FAILED

interruption_rule:
Continue through install, discovery verification, tests/audits, commit/push, exact-SHA CI and terminal ACK. Only genuine external dependency, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
