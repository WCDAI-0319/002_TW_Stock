# GOV68R Module Version Migration Map

Status: `MAP_ONLY__NO_BULK_MIGRATION`

The target layout is module-local: `MODEL/modules/<Module>/<Version>/MODULE_VERSION.json`. Each snapshot must contain every applicable lane, Freeze, retained managed Candidates, canonical dependency identities, and Validation transaction evidence. `MODEL/LATEST_MODEL.md` alone composes module → exact latest snapshot.

| Scope | Current truth artifact(s) | Target role after pilot | Mapping/blocker |
| --- | --- | --- | --- |
| Select | Job1 freeze; Monster50/Rapid20 current detail | Functional Select Version with Monster50 + Rapid20 lanes | Preserve each lane as legacy migration input; a Select snapshot copies both lanes even when one changes. |
| Profit | Job1 freeze; Monster50/Rapid20 current detail | Functional Profit Version with Monster50 + Rapid20 lanes | A pilot copies both lanes; no lane is a top-level Version. |
| Entry | Job1 freeze; Monster50/Rapid20 current detail | Functional Entry Version with Monster50 + Rapid20 lanes | Preserve D93-8/D32/D36 and M50 entry state; no lane is a top-level Version. |
| Profit | Job1 freeze; Monster50/Rapid20 current detail | Functional Profit Version with Monster50 + Rapid20 lanes | D46 Max remains legacy freeze component; historical variants remain evidence unless user approves a Candidate. |
| Exit | Job1 freeze; Monster50/Rapid20 current detail | Functional Exit Version with Monster50 + Rapid20 lanes | D62 and other historical exit variants remain evidence unless user approves a Candidate. |
| G / Market Safety | `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`; sensor integrity manifest | Functional G / Market Safety Version with TW-G lane | Frozen state engine and source/PIT gate must be complete in the functional snapshot; `JOB2_G_GATE_BLOCKED` remains an external job gate. |
| Crash | `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`; `MODEL/ARCHITECTURE.md` | Crash Version Freeze/Candidate after dedicated audit | Current detail is legacy/recovered; no target Version exists. |
| Recovery | `MODEL/ARCHITECTURE.md`; operational spec | Recovery Version Freeze/Candidate after dedicated audit | Current contract is cross-module history; exact complete lane snapshot is absent. |
| Allocation / M | `MODEL/ARCHITECTURE.md`; operational spec | Allocation Version Freeze/Candidate after Job2 authorization | Job1 allocation is noncanonical diagnostic; no current target Version. |
| Sizing | `MODEL/ARCHITECTURE.md` | Sizing Version Freeze/Candidate after Job2 authorization | Only cross-module boundary exists; no snapshot or Candidate. |
| Portfolio / Execution | `MODEL/ARCHITECTURE.md` | Portfolio/Execution Version Freeze/Candidate after Job2 authorization | Downstream role contract only; no portfolio/NAV authority is created. |
| Job2 stacking | `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` | Job/phase pin and evidence/history | Not a Module Version or managed Candidate; a future user-approved rule must be created in its target module snapshot. |
| `MODEL/JOB1_RESEARCH_FREEZE.yaml` | Job/package freeze record | Job/phase pin | It pins legacy frozen research semantics during transition; it must not be copied as second module-rule truth. |
| `MODEL/LATEST_MODEL.md` | Compatibility pointer plus migration gate | Composition pointer | Replace only through a validated pilot with exact module Version rows; never write job status here. |

Ambiguity is intentional rather than guessed: Crash, Recovery, Allocation/M, Sizing, and Portfolio/Execution need their own scoped module inventory before a pilot. GOV68R does not classify any historical artifact as a managed Candidate and does not migrate module contents.
