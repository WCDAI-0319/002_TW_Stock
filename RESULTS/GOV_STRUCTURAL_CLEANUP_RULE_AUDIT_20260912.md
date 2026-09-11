# GOV Structural Cleanup — Rule Audit

Task: `GOV-STRUCTURAL-CLEANUP-20260911-40`
Status: `NG`

| Check | Count |
| --- | ---: |
| Semantic Conflicts | 0 |
| Logic Conflicts | 0 |
| AGENTS Conflicts | 0 |
| WORKSPACE_POLICY Conflicts | 0 |
| README Responsibility Violations | 0 |
| Rule/Authority Duplications | 0 |
| Responsibility Overlaps | 0 |
| Legacy Residues | 1 |
| Wrong-location Artifacts | 0 |
| Version/Generation Conflicts | 0 |
| Dead/Stale References | 0 |
| Missing Registrations/Documentation | 0 |
| Orphan/Redundant Artifacts | 0 |
| Unexpected Conflicts | 0 |
| Repairs Applied | 10 |
| User Decisions Required | 0 |
| Total Unresolved | 1 |

The sole unresolved item is the generated `.codex-watcher/` directory. It has no active authority, is ignored, and has been replaced operationally by `tools/.runtime/codex/`; local execution safety policy rejected its verified in-workspace deletion. No deletion bypass was attempted.
