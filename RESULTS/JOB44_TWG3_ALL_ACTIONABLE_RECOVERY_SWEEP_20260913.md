# JOB44 — TW-G3 all actionable recovery sweep

Task: `JOB44-TWG3-ALL-ACTIONABLE-RECOVERY-SWEEP-20260913`  
Dispatch input: `32e0bc790490ab941b5c965ab3c9c92e9d812983`  
Period: `2017-01-01` through `2025-12-31`  
Spend: `NT$0`  
Terminal state: `JOB44_TWG3_ALL_ACTIONABLE_RECOVERY_SWEEP_COMPLETE`

## Outcome

The global queue covers all 69 original slots. It started from 25 source gaps, 11 semantic repair gaps, and 26 concrete shortened certified intervals. Every free, authorized, bounded recovery action was executed. The final queue has **zero `ACTIONABLE_NOW`**, 30 `CERTIFIED`, 39 `HARD_BLOCKED`, and zero `NEED_USER` entries.

No canonical source, integrity-manifest row, raw/normalized panel, or G-engine behavior was changed. No candidate cleared all required original-semantic, provenance, PIT/vintage, universe, and deterministic-replay gates.

## Executed source-family work

- **Market / microstructure:** retrieved and hashed official TWSE BWIBBU, MI_QFIIS, and MI_MARGN anchors; bounded the MI_MARGN post-gap grid to 44 contiguous successful dates before the official route returned 403; and expanded TPEx market-value anchors across 2017–2025. The endpoints prove limited historical reach, not a replayable PIT panel with a survivorship-safe combined universe, lifecycle/industry joins, or historical publication/version chain.
- **Fundamentals / macro:** rechecked MOPS/MOEA archival paths, enumerated DGBAS historical release grids, checked a dated MoF release, retrieved CBC rate-decision anchors, and ran an exact P4.3 frozen-formula replay. MOPS/MOEA/MoF unresolved consumers lack complete first-publication/version/revision/universe proof. Existing certified DGBAS/CBC/FRED/ALFRED intervals were not weakened.
- **Exact semantics:** cross-checked all eleven repair targets against preserved candidate lineage. Those formulas are expressly non-canonical or remain specification gaps, so none can replace an original slot.

## Interval findings and replay

Several apparent prefix gaps are legitimate frozen warmups, not missing recoverable data. P4.2, P4.3, P4.5, P4.6, P4.7, P4.8, P6.4, and P6.7 retain their existing certified intervals. P4.3's new source check was replayed through the exact frozen implementation: 1,977 of 1,977 overlapping values matched the existing output, with maximum floating difference `4.99e-11`. Its 2017 raw history cannot form an eligible value until the required `V20` and daily PIT minimum are satisfied.

P2.5, P6.2, and P6.5 retain their already-certified subintervals but their requested extensions are `HARD_BLOCKED`; no interval was silently relabeled structural merely to increase coverage.

Baseline deterministic replay remains unchanged: 2,194 decision dates and the pre-existing output hashes in the 69-slot matrix. Since there was no promotion, no new canonical replay was appropriate.

## Durable evidence

- [Final global queue](RESULTS/JOB44_TWG3_ACTIONABLE_QUEUE_20260913.json) — one terminal entry per original sensor, including before/after state, actions, blockers, reopen conditions, and explicit zero-actionable assertion.
- [69-slot integrity and interval matrix](RESULTS/JOB44_TWG3_69_SLOT_INTERVAL_MATRIX_20260913.json) — original 69-slot before/after state, valid interval, promotion result, and coverage effect.
- [Source-family action registry](RESULTS/JOB44_TWG3_SOURCE_FAMILY_ACTION_REGISTRY_20260913.json) — consumer de-duplication, URLs/families, temporary raw evidence hashes, PIT outcome, and promotion result.

The raw temporary evidence is intentionally not canonical: it is recorded by hash and route in the source-family registry. Notable bounded-acquisition hashes include the 44-date MI_MARGN grid `7A550B19C25597C2784A90DECF0DE49BEB8E7730BD3FBD6C78E82AA3E5D486DA`, TPEx anchor aggregate `B778F46876D94C2EF9AEC8009A40888750B0D202EBFC6B88D2022BD03AA3464A`, and P4.3 formula replay `5A85EEFAA7B8E960CD794DB4B9559EF4C6B0C8762EC8A36A246006C368F14811`.

## Reopen conditions

Source gaps reopen only with a complete documented public or authorized original panel that satisfies the frozen semantic contract plus lineage, complete historical coverage (or defensible interval), available-at/vintage/revision evidence, universe treatment, raw provenance, and deterministic replay. Semantic gaps reopen only with an authoritative, non-outcome-selected exact original formula/construct; similar candidates remain sidecars.

No paid route, anti-bot bypass, unauthorized credentials, 2026 outcomes, Job2 work, optimization, allocation, or G-engine change was used.

## Focused verification and workspace hygiene

`RESULTS/JOB44_TWG3_ACTIONABLE_QUEUE_20260913.json` and the interval matrix each parse as 69 unique sensor rows. The final queue asserts zero `ACTIONABLE_NOW`; the frozen baseline replay remains `deterministic_replay_match=true` over 2,194 decision dates; and the integrity manifest SHA-256 remains `2D890242C7B87ED09E298B09E04E545ACCE3848A05CAF5F1E7258CA8CF5FA623`.

Focused hygiene is `OK`: the worktree contains only this task's five intended paths, `main` has no tracked `DATA/Download/**` file, and no cleanup was performed. Temporary raw evidence is documented by route and SHA-256 only because it did not pass promotion gates.
