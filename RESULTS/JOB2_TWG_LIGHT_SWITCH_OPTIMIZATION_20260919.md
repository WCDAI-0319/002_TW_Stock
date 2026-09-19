# Job2 TW-G locked-composition light-switch optimization

Status: `STAGE2_CANDIDATE_SELECTED__FORMAL_G_RELEASED`

Stage 2 read the immutable `G_COMPOSITION_STAGE_LOCK` (SHA-256
`cdca5874e8b1e99c0906e5cdc13d73068d94a799837612924f036bd3f3cd11f2`) and
evaluated 48 deterministic candidates. No candidate can alter pool or sensor
weights, sources/PIT, Recovery Wave 2, the 1.00/0.80/0.50/0.00 mapping, frozen
Job1 rules, or sealed 2026 outcomes.

`LIGHT_SWITCH_041` is selected by the disclosed 50% mean yearly return, 25%
median yearly return, and 25% worst yearly return rank. The Yearly Reset proxy
starts every signal-year at NT$1,000,000 and assigns equal notional to each
frozen independent trade within its own year. It is explicitly not executable
portfolio NAV, allocation, cash, overlap, or sizing evidence.

Selected diagnostics: mean year-end value NT$1,018,249.35; mean yearly return
1.8249%; worst yearly return -3.4049%; worst proxy MDD -3.5897%; mean capital
utilization proxy 74.4582%; mean idle-cash proxy 25.5418%; 564 state switches.
The complete candidate controls, yearly-reset diagnostics, selected result, and
lock hash are in `DATA/derived/job2_g_gate/job2_light_switch_20260919/`.

Formal Candidate-B readiness was re-evaluated from the selected composition's
unchanged coverage ledger: 333 row-ready dates, a longest ready interval of
333, and complete P5/P7 years in 2019--2023. The predicate records
`formal_release: true`. Its exact rows are under
`DATA/derived/job2_g_gate/job2_formal_g_after_stage2_20260919/`. This confirms
formal G release only; it does not Freeze G or authorize a change to current
model ownership.
