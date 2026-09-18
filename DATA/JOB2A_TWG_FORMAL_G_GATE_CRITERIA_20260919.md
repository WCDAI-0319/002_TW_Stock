# JOB2A TW-G Formal G Gate Criteria Derivation

Status: `BLOCKED__CANONICAL_FORMAL_RELEASE_GATE_ABSENT`

## Scope and source basis

This Phase 1 derivation does not alter the frozen G engine, sensor semantics,
trust states, weights, formulas, thresholds, or current Module Version. It
uses the exact authorities at JOB2A base `c7d12f2fc47f53396049568e2026b7ae974058a6`.

| Authority | SHA-256 | Relevant authority |
| --- | --- | --- |
| `MODEL/modules/G_Market_Safety/V1/MODULE_VERSION.json` | `4994631F6BA34BBB92E6350F7FBF9897F39122CA0FE072744DF866A597303D95` | current G/V1 reference set: 69 sensors plus engine identity |
| `DATA/PROJECT_DATA_DEPENDENCY_MANIFEST.csv` | `83724E865E8F2A3479156E041C3DBD965475E57121061FC449D585A7B5FC99D2` | formal dependency trust state |
| `MODEL/TW_G/TW_G3_SENSOR_INTEGRITY_MANIFEST.csv` | `0B36C3214482A8258E26E2125A4ADE34F9D548014C605684C6C191D3D2235634` | 69-sensor semantic/source-integrity mapping |
| `DATA/PROJECT_DATA_TRUST_POLICY.md` | `B1327169F11E83C323C45F19825064DA0AA505F8B37AD6F9CDBD3692639081C0` | project-wide forward/historical admissibility |
| `MODEL/TW_G/TW_G3_SOURCE_ACCEPTANCE_POLICY.md` | `9C6D023A7C45233374CF66A79DCA77169FB7EE867482654AD932D5396BDF3874` | stricter TW-G source acceptance |
| `MODEL/TW_G/TW_G_HISTORICAL_DAILY_FOUNDATION_CONTRACT.md` | `E589FDD7FE996BB742977545F9F112C59E379E65190D8E63C326F510E189DF0F` | frozen engine, individual-source conditions, research-ledger boundary |
| `DATA/derived/job2_entry/job83r_twg_gate_20260916/twg_gate_reconciliation.json` | `511F916075DCCE203C080D8606577643AF402DF8CEA5DF429116426987856401` | current formal/research reconciliation |

## Derived answers from existing authority

| Required question | Existing canonical answer | Explicitness | Consequence |
| --- | --- | --- | --- |
| Historical trust state for a contributing sensor | `HISTORICAL_VERIFIED` or `HISTORICAL_VERIFIED_RECONSTRUCTION` can support a formal historical input; reconstruction is possible only after `FORWARD_PIT_CERTIFIABLE` unlocks historical relaxation. `HISTORICAL_FAIL` is `FORWARD_ONLY_SHADOW` and cannot contribute to 2017-2025. | Explicit: Trust Policy, Historical States. | All 69 current sensor records are ineligible: each is `HISTORICAL_FAIL`. |
| Treatment of unverified/failed sensor | Source failure is `NA` on affected dates; missing is never zero or favourable imputation. | Explicit: foundation contract §§2,5; source acceptance policy. | The frozen engine may retain NA observations. |
| Date-level, per-pool, global formal row readiness | Individual source conditions and a required `global PIT/source readiness indicator` exist, but no authority defines a formal row-release, pool-release, global-coverage, or required-interval predicate. | Absent. | CoverageFactor/confidence and engine state transitions cannot become a formal Job2 release gate. |
| 2017 usability | Formal replay must include 2017; no 2018-start shortcut is allowed unless authority permits it. Reconciliation says no usable 2017 G state. No rule defines what makes a row/year formally usable. | Inclusion/blocker explicit; release criterion absent. | 2017 cannot be certified or waived. |
| P5/P7 operational coverage | Research-MVP targets mention P5 4.0/12 and P7 4.5/8, but are source-strategy targets, not a formal Job2 release rule. Reconciliation records both at zero. | Zero coverage explicit; formal requirement absent. | Neither waiver nor threshold may be inferred. |
| Required sensor set | Research MVP does not require all 53/53 and permits optional NA. No authority specifies the formal set: all 69, a named subset, valid-weight condition, or other. | Research behavior explicit; formal release criterion absent. | This task cannot select a formal subset. |
| Complete PASS/FAIL | No authority combines these conditions into a formal Job2 G-gate decision. | Absent. | Phase 2 acquisition/reconstruction is prohibited. |

## Determination

Authority is sufficient to fail closed for individual sensors, but insufficient
to decide formal release for a row, pool, 2017, P5/P7, or the complete interval.
The task must not invent those criteria. Gate result: `JOB2_G_GATE_BLOCKED`.

### Smallest required user decision

Approve one canonical formal Job2 G-release gate stating, without changing the
frozen engine: required historical trust for contributing inputs; permitted NA
and required sensors/pools; date/pool/global row-readiness predicates; whether
every 2017 decision date must satisfy them; and P5/P7 conditions. Until then,
no source may be promoted for a guessed gate and no formal ledger may be called
usable.

The 69-sensor snapshot is at
`DATA/derived/job2_g_gate/job2a_formal_twg_20260919/sensor_formal_status.csv`.
