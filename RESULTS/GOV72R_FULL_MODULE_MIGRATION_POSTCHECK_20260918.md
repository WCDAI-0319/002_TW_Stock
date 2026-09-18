# GOV72R Full Module Migration Post-Check

Status: `PASS_LOCAL__EXACT_REMOTE_CI_PENDING`  
Architecture Version: `ARCH-V1-RECOVERED-20260918`  
Rollback checkpoint: `2808de981b355683c45d999a906b7a54ca2e50de`

| Module | V1 / required lanes | Equivalence conclusion |
| --- | --- | --- |
| Select | Monster50, Rapid20 | Frozen JOB80 selector identities, dispositions, dependency sets, research-only state, and 2026 seal retained. |
| Entry | Monster50, Rapid20 | Existing shared Select/Entry D31/D36 and D32/D36 identities retained; no new entry rule. |
| Profit | Monster50, Rapid20 | M50 D42/D44/D69/D72 and R20 D46 Max identities retained; Exit V1 unchanged. |
| Exit | Monster50, Rapid20 | Byte-identical to the pre-migration checkpoint. |
| G / Market Safety | TW-G | Frozen engine, all 69 sensors plus state engine, G gate, coverage gaps, and `SPEC_GAP` state retained. |
| Crash | Core | M10/D68 strong-prior and unresolved D5 convention retained; no formal Job2 model introduced. |
| Recovery | Core | D7 RCR semantics and upstream Crash boundary retained; no formal Job2 model introduced. |
| Allocation / M | Core | D79 diagnostic formula and no-allocation authorization retained. |
| Sizing | Core | Only existing G-cap invariant retained; no sizing rule fabricated. |
| Portfolio / Execution | Core | No released portfolio/NAV model and authorization boundary retained. |

Checks passed locally:

- `model_version_audit` governance and cutover: `CUTOVER`.
- `model_reference_audit --profile candidate`: `PASS` without legacy owner fallback.
- Manifest-derived dependency audit across every snapshot: `PASS`; required lane/dependency declaration mismatch is now fail-closed and covered by a new test.
- `repository_ownership_audit.py`: `PASS`; workspace hygiene: `OK` (only expected uncommitted GOV72R transaction paths before commit).
- Focused governance/model tests: 20/20 `PASS`; compatible-suite run: 111 tests passed. The remaining 34 discovery tests require unavailable `pandas` in the local Python 3.12 runtime and were not treated as migration failures.
- `git diff --check`: `PASS`; Exit V1 byte comparison with checkpoint: `PASS`.

Rule Audit counts: Semantic 0; Logic 0; AGENTS 0; WORKSPACE_POLICY 0; README 0; duplications 0; overlaps 0; legacy residues 0 (the retired-name matcher remains only as a validator/test fixture); wrong location 0; version conflicts 0; dead references 0; missing registration 0; orphan artifacts 0; unexpected 0; user decisions required 0; Total Unresolved 0; Status `PASS`.

No research, parameter, selector, threshold, PIT/source/release classification, Job1 freeze, Job2 G gate, or 2026 strategy-outcome state changed.
