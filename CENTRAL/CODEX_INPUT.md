status: COMPLETE
task_id: GOV75R-INSTALL-MATT-POCOCK-SKILLS-20260919
target_repo: WCDAI-0319/002_TW_Stock
target_branch: main
dispatch_base_commit: f760f3a0d58e462d84d8a03d8f2206a40b0cee63
dispatch_parent_commit: 313676798ef9033f16c152555565c787d5e12dce
mainline_job: JOB2
uses_2026_outcomes: false
terminal_status_sync_required: true
terminal_status_sync_token: GOV75R

objective:
Install Matt Pocock's official stable skills globally for Codex so they are available across repositories and sessions. Do not change TW_Stock model/data/research truth and do not replace the repository's existing SKILLS/** authorities.

upstream:
- source: mattpocock/skills
- official installer: npx skills@latest add mattpocock/skills --global
- target: global Codex/agent skill location
- include setup-matt-pocock-skills
- stable published skills only; exclude deprecated and in-progress material

required_work:
1. Inspect the current skills CLI help and current global Codex skill discovery paths before installing.
2. Use the upstream skills.sh installer or documented equivalent with --global.
3. Do not copy Matt Pocock skills into TW_Stock project-local discovery if global discovery already works.
4. Preserve existing TW_Stock root SKILLS/** unchanged.
5. Ensure at minimum these stable skills are globally available:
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
6. Prefer the complete stable official set if the installer supports it cleanly; exclude deprecated and in-progress skills.
7. Record exact installed skill names, canonical global location, and discovery mechanism.
8. Run setup-matt-pocock-skills only as needed to validate global discovery. Do not let it rewrite TW_Stock governance, AGENTS, model contracts, dispatch protocol, or authority ownership.
9. If upstream setup proposes repo/workflow changes, leave them unapplied and document them for later review.
10. Because the actual skill installation is global machine state, do not pretend the repo is its canonical owner. The repo result file is only an installation/audit record.

guardrails:
- Global install is explicitly authorized.
- No duplicate project-local Matt Pocock copy unless technically required for Codex discovery and documented.
- No model/data/source/research changes.
- No 2026 outcomes.
- No replacement of existing SKILLS/**.
- No automatic adoption of Matt Pocock workflow rules into TW_Stock governance; installation only.
- No agents/subagents/workers.

verification:
- enumerate globally installed skill directories;
- verify minimum required skill list;
- verify Codex can discover/read the installed SKILL.md files;
- confirm no deprecated/in-progress skills were installed;
- confirm TW_Stock existing SKILLS/** unchanged;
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
Continue through global install, discovery verification, audit record, commit/push, exact-SHA CI and terminal ACK. Only genuine external dependency, unavoidable session ending, recoverable blocker, or final exact-SHA CI may interrupt.
