# Job 1 Model Detail Handoff Verification

Status: `PASS__FINAL_PARAMETER_HANDOFF_SPECIFICATION_COMPLETE`

| Check | Result | Evidence |
| --- | --- | --- |
| Monster50 D31 four ignition clauses | PASS | Four verbatim clauses in `MODEL/JOB1_OPERATIONAL_MODEL_SPEC.yaml`; Run Two incumbent spec remains reference. |
| Monster50 D36/D44/D42/D43/D69/D72 | PASS | Controlled 1743-byte D35 artifact records all eight D36 rules; D44, D42/D43 hold/warning, D69 and D72 fields are explicit in model spec. |
| Rapid20 D93-8 and threshold table | PASS | Feature formulas, 60-session CA quarantine, all 2018-2025 prior-year values/training windows and proof SHA are recorded. |
| Rapid20 D36/D46/D58/D62/D63/D64 classification | PASS | Five Rapid D36 exclusions, three D46 variants and historical/diagnostic classifications are explicit; no branch promoted. |
| Crash/M10 D5 feature layer | PASS | Exact raw inputs, transforms, rolling windows, T-close/T+1 rule, missing behavior and PIT_AMBER status recorded. |
| Crash/M10 D7 stage/permission/RCR | PASS | Exact crash/recovery formulas, six stage cutoffs, permission mapping, debt/RCR and generated-versus-schedule boundary recorded. |
| D68 C4 permission overlay | PASS | Exact RED/all, BROAD_STRESS/weak-addon, otherwise/no-block logic and inputs recorded. |
| M allocation D79 | PASS | Exact input fields, precedence, bucket labels/scores, candidate score, proportional allocation and G separation recorded. |
| I fixed neutral | PASS | `I=1.00`, no active information formula, real score deferred. |
| TW-G P1-P7 sensor level | PASS | 69 individual P1-P7 records; no grouped placeholder or Run One lookup instruction remains. |
| TW-G formula/control layer | PASS | Pool aggregation, state thresholds, PIT windows, CoverageFactor/StressBreadth, caps, Yellow, coupling, Red and recovery rules recorded. |
| TW-G unresolved authority fields | PASS | Authority-level incompleteness is labelled `SPEC_GAP`/`SOURCE_MISSING`/NA; no formula or source is inferred. |
| Implementation dependency matrix | PASS | D5/D7/D68, each TW-G pool and D79 M/I carry item, decision-time, reference and blocker semantics. |
| Authority boundaries | PASS | Current, historical, diagnostic, deferred and Job 2 roles remain explicit. |
| 2026 sealed | PASS | Operational spec usage rule and all handoff artifacts. |
| No research/backtest/optimization | PASS | Recovery/specification only: no replay, optimization, Stage A/B/C, Job 2, or 2026 work. |

Targeted recovery found the exact D35 file at Run One backup path, 1,743 bytes, SHA256 `b7f10c56daa97a0843a48cf716663d0da32affda7d8fa73d7a8cb0695cc2b15b`. No broad Run One rescan was performed.
