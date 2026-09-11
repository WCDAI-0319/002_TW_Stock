---
name: rule_audit
description: Run semantic governance checks after governance/routing/file-architecture changes.
---

# Rule Audit

This skill owns HOW only; global rules are in `CENTRAL/WORKSPACE_POLICY.md`.

1. Run `python tools/governance_audit.py`.
2. Inspect only reported failures and their exact owning files.
3. Repair root-cause ownership/routing/reference defects rather than adding a compensating document.
4. Re-run the audit and relevant tests.
5. Provide the LLM a concise PASS/FAIL summary; do not paste raw machine evidence unless a decision requires it.

A whole-repo semantic scan is exceptional, used when deterministic checks or exact-pointer review cannot resolve a conflict. PASS is an ordinary check and execution continues.