# JOB45 — TW-G3 free-only semantic-equivalent recovery

Task: `JOB45-TWG3-FREE-ONLY-SEMANTIC-EQUIVALENT-RECOVERY-20260913`
Input: `9c75504de832f784fbc09f8be13d3102ab861469`
Period: `2017-01-01` through `2025-12-31`
Spend: `NT$0`

## Terminal outcome

All 39 JOB44 hard-blocked rows were reopened under the canonical semantic-equivalence policy and adjudicated. The final queue has zero `ACTIONABLE_NOW`: one `CERTIFIED_EXACT`, one `CERTIFIED_EQUIVALENT`, 35 `HARD_BLOCKED_FREE_ONLY`, and two `ACCESS_BLOCKED` entries. No near proxy was promoted.

Two slots cleared all semantic, source/PIT, provenance, and deterministic-replay gates:

- `P1.6 hh_hl_breakout_failure` is `SEMANTIC_EQUIVALENT`. Its retained Tier-A TWSE OHLC panel already supplied the compatible population and next-session timing. The new documented measurement uses a prior 20-session close low plus a prior 60-session high breakout that fails within **five** following sessions. The predecessor only checked four sessions. The original authority called the component combination approximate, so this is equivalent rather than exact.
- `P6.2 export_momentum` is `EXACT_ORIGINAL`. The promoted Tier-A source is the complete 108-month official MOF External Trade release chain, selecting the Table-1 value explicitly counted in N.T. Dollars for the current release month. Every release page and attachment is hash-linked, and eligibility is the next Taiwan session after its dated official release.

## Evidence and replay

P1.6 uses the retained OHLC package hash `c2786b043bf43c65ae175c377439564321984686754059132b1ef3828381698e`; it contributes 1,942 eligible observations from `2018-01-10` through `2025-12-31`.

P6.2 uses 108 official release pages (aggregate `76fa6dcbe85f9c779d75faef257b6a0669e7bbb7412fbd25025f5a63a15ea6f4`) and 108 Table-1 attachments (aggregate `aa40d51d4257eaf64b4ae439cbe7dbcb26ddbdd970689d27c1f998c55090ddee`). The normalized NTD panel hash is `755f05436905ff2be817b6842ecbdd7e51e52b24a26f259598580a9581ec7e94`; its provenance metadata hash is `d9111a2e815538aa4547317b25afb1f11076984b6e80df0540811b24fb201110`. The frozen export-momentum formula yields 71 eligible daily decision observations from `2020-02-27` through `2025-12-18`.

The full TW-G3 materialization replay passed deterministically over 2,194 decision dates. Materialized slots increased from 33 to 34: P1.6 is the newly materialized slot, while P6.2 extends its pre-existing 22 observations to the complete 71-observation as-released MOF panel. P1 mean valid-weight coverage rises from `0.417520510483136` to `0.470628988149476`; P6 rises from `0.223906107566` to `0.308340929809`. No slot weight, pool budget, threshold, or G-engine rule changed.

## Remaining closure

The 35 free-only hard blocks and two access blocks remain because a candidate was a different construct, lacked a defined component/direction/horizon, or lacked required free historic PIT/vintage/universe/revision proof. Examples include TAIFEX foreign-TX positioning (no free full historical panel), Fed SEP forward trajectory (no authoritative `ExpectedPolicyRate_12M` horizon selector, so interpolation was not invented), P6.5 (2024 population redesign lacks an approved continuity/CPI-vintage bridge), and TWSE/TPEx per-date query panels (current reconstruction does not establish historical release timing or survivorship-safe universe). Detailed per-slot blockers and reopen conditions remain in the queue.

## Outputs

- `MODEL/TW_G/TW_G3_SEMANTIC_EQUIVALENCE_POLICY.md`
- `RESULTS/JOB45_TWG3_FREE_ONLY_SEMANTIC_EQUIVALENT_QUEUE_20260913.json`
- `RESULTS/JOB45_TWG3_SEMANTIC_EQUIVALENCE_REGISTRY_20260913.json`
- `RESULTS/JOB45_TWG3_SOURCE_FAMILY_REGISTRY_20260913.json`
- `RESULTS/JOB45_TWG3_69_SLOT_INTERVAL_MATRIX_20260913.json`

The task-owned raw P6.2 release package is under the ignored canonical local data lane `DATA/raw/tw_g/job45_semantic_equivalent_20260913/`; its reproducible hashes, URLs, release dates, schema, units, available-at rule, and limitations are recorded in the equivalence registry.
