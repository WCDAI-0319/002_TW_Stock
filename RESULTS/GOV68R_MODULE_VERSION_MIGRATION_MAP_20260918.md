# GOV68R Module Version Migration Map

Status: `MAP_ONLY__NO_BULK_MIGRATION`

The target layout is module-local: `MODEL/modules/<Module>/<Version>/MODULE_VERSION.json`. Each snapshot must contain every applicable lane, Freeze, retained managed Candidates, canonical dependency identities, and Validation transaction evidence. `MODEL/LATEST_MODEL.md` alone composes module → exact latest snapshot.

| Scope | Current truth artifact(s) | Target role after pilot | Mapping/blocker |
| --- | --- | --- | --- |
| Monster50 Select / Entry | `MODEL/JOB1_RESEARCH_FREEZE.yaml`; `MODEL/Monster50/MONSTER50_CURRENT_DEFINITION.md`; `CURRENT_REBUILT_DEPENDENCY_MANIFEST.json` | Monster50 Version Freeze lanes | Preserve the frozen JOB80 selector identity and full dependency set; legacy D31/D36 rebuild/protocol remains evidence unless user approves Candidate formation. |
| Monster50 Profit / Exit | Job1 freeze; `CURRENT_REBUILT_DEPENDENCY_MANIFEST.json` D42/D43/D44/D69/D72 | Monster50 Version Freeze lanes | Existing current detail is incomplete as a target snapshot; pilot must copy all lanes, not create an exit-only version. |
| Rapid20 Select / Entry | Job1 freeze; `MODEL/Rapid20/RAPID20_CURRENT_DEFINITION.md` | Rapid20 Version Freeze lanes | Preserve D93-8/D32/D36 frozen research state and blocked source/PIT facts. |
| Rapid20 Profit / Exit | Job1 freeze; Rapid20 current-definition D46/D56/D58/D62/D63 | Rapid20 Version Freeze lanes | D46 Max is Freeze component; D62 rejected and other variants evidence/history unless user approves a Candidate. |
| G / Market Safety | `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md`; sensor integrity manifest | TW-G Version Freeze lanes | Frozen state engine and source/PIT gate must be complete in snapshot; `JOB2_G_GATE_BLOCKED` remains an external job gate. |
| Crash | `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`; `MODEL/MODULE_CONTRACTS.md` | Crash Version Freeze/Candidate after dedicated audit | Current detail is legacy/recovered; no target Version exists. Do not infer a Candidate from old D6/D7 wording. |
| Recovery | `MODEL/MODULE_CONTRACTS.md`; operational spec | Recovery Version Freeze/Candidate after dedicated audit | Current contract is cross-module history; exact complete lane snapshot is absent. |
| Allocation / M | `MODEL/MODULE_CONTRACTS.md`; operational spec | Allocation Version Freeze/Candidate after Job2 authorization | Job1 allocation is noncanonical diagnostic; no current target Version. |
| Sizing | `MODEL/MODULE_CONTRACTS.md` | Sizing Version Freeze/Candidate after Job2 authorization | Only cross-module boundary exists; no snapshot or Candidate. |
| Portfolio / Execution | `MODEL/MODULE_CONTRACTS.md` | Portfolio/Execution Version Freeze/Candidate after Job2 authorization | Downstream role contract only; no portfolio/NAV authority is created. |
| Job2 stacking | `MODEL/JOB2_ENTRY_OWNERSHIP_CONTRACT.yaml` | Job/phase pin and evidence/history | Not a Module Version or managed Candidate; a future user-approved rule must be created in its target module snapshot. |
| `MODEL/JOB1_RESEARCH_FREEZE.yaml` | Job/package freeze record | Job/phase pin | It pins legacy frozen research semantics during transition; it must not be copied as second module-rule truth. |
| `MODEL/LATEST_MODEL.md` | Compatibility pointer plus migration gate | Composition pointer | Replace only through a validated pilot with exact module Version rows; never write job status here. |

Ambiguity is intentional rather than guessed: Crash, Recovery, Allocation/M, Sizing, and Portfolio/Execution need their own scoped module inventory before a pilot. GOV68R does not classify any historical artifact as a managed Candidate and does not migrate module contents.
