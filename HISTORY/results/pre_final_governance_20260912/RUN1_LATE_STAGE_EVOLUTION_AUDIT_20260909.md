# Run One Late-Stage Evolution Audit — 2026-09-09

Status: `AUDIT_COMPLETE__DO_NOT_RESUME_CODEX_UNTIL_AUTHORITY_PATCHED`

Scope: Run One (`WCDAI-0319/001_stock-strategy`) read-only forensic audit of late-stage model evolution before resuming Run Two Job 1.

## Executive conclusion

There is confirmed late-stage-evolution risk beyond the already-known Monster50 D20 stale-generation issue.

The main problem is not simply "old files exist". Run One evolved through multiple accepted research checkpoints, add-ons, and integrated stacks that were not always folded back into one canonical model file. Therefore a Run Two process that reads only the apparent current module document can miss later accepted behavior or mis-assign ownership.

Before further Job 1 execution, Run Two should use this audit as an authority filter.

## Classification rules

- `CURRENT_RESEARCH`: latest accepted/frozen Run One research authority or primary lane.
- `LATE_ACCEPTED_ADDON`: later accepted behavior that materially changed a lane/stack and must be considered before rejection/rebuild.
- `PRESERVED_ALTERNATIVE`: accepted alternative kept for coverage/sensitivity, not primary.
- `SUPERSEDED`: older generation explicitly replaced.
- `DIAGNOSTIC_ONLY`: evidence/overlay/research result not deployable authority.
- `UNRESOLVED_OWNERSHIP`: useful logic exists but its layer/lane ownership must be separated before Run Two inheritance.

---

# 1. Monster50

## 1.1 Current core generation

Classification: `CURRENT_RESEARCH`

Run One explicitly states that current Monster50 is the rebuilt research-v1/core generation, not legacy D20 Type1/multiplier lineage.

Recovered core:
- Select/Entry: D31 + D36
- Hold/Profit: D42/D43
- Early Failure: D44
- D47 freezes this rebuilt research-v1/core stack

Do not re-promote D20 Type1 / taxonomy / multiplier into this generation.

## 1.2 Later Monster50 alternatives after D47

Classification: `PRESERVED_ALTERNATIVE`

Run One did not stop at D47. D50/D51/D52 explored wider Monster50 coverage:
- D47 remained primary.
- D50-QUALITY and D50-BALANCED were preserved as cleaner/wider alternatives.
- D50-BALANCED was specifically retained as a coverage alternative rather than discarded.

Implication for Run Two:
- D47/D31-D36 remains the incumbent strong prior.
- But a Run Two audit must not describe the only historical alternative as "fresh challenger" if D50-BALANCED already exists as an accepted Run One coverage alternative.
- D50 family should be included in any incumbent-vs-challenger comparison before inventing a brand-new Monster50 branch.

## 1.3 Monster50 current-definition risk

Known issue remains: D23/D30 outcome-selection contaminated historical D31/D36 pool/threshold selection. This makes the historical implementation diagnostic as-is, but it does not invalidate the core objective/feature architecture.

Source/PIT reconstruction remains necessary.

---

# 2. Rapid20 / Filler20

## 2.1 Early/current research-v1 lineage

Classification: `CURRENT_RESEARCH_STRONG_PRIOR`

Recovered:
- D32 Select/Entry
- D36 exclusions
- D46 Profit redesign

D46 retained THREE Profit/Exit branches:
- `D46-FAST-T30-10BD`
- `D46-MAX-T40-20BD`
- `D46-BAL-HIT30-TRAIL12-15BD`

Therefore using only D46 Fast as the definitive Run One Rapid20 exit is incomplete.

## 2.2 D56

Classification: `PRESERVED_ALTERNATIVE / SENSITIVITY`

D56 tested Rapid20 D36/exclusion sensitivity. Restoring selected exclusions recovered the 2019 `5259` opportunity, but the broad no-D36 route was rejected and current D36 remained baseline.

Implication:
- D56 is not the main quick-exit addon.
- It is evidence for coverage/early-NG/exclusion sensitivity.

## 2.3 D58 wide+quick / Filler20

Classification: `LATE_ACCEPTED_ADDON`

This is a major late-stage branch and MUST be audited before Rapid20 rejection.

Run One explicitly accepted the principle that lower-precision filler entries and even initial negative trades can be worthwhile when:
- big winners remain,
- weak/filler losers become small and fast,
- total return improves.

Recorded Run One result:
- baseline: 211 entries, 1635.18% equal-unit return, median -0.68%
- wide without quick: 221 entries, 1658.59%, median -0.78%
- wide+quick: 221 entries, 1948.08%, median -0.61%
- Filler20 attribution: 358.30% -> 671.20%
- negative weak/filler median holding: 10bd -> 5bd
- 42 quick replacements

Important ownership nuance:
D58 is not merely "Rapid20 standalone got better". It is a combined wide+quick architecture using Monster50 Bridge plus Rapid20 restore Fast as `Filler20`.

Therefore Run Two must not blindly copy D58 as standalone Rapid20. It should recover the mechanisms separately:
- opportunity expansion/coverage
- filler lane semantics
- quick-loss replacement logic
- interaction with Monster50 bridge

## 2.4 D59 Crash permission

Classification: `DIAGNOSTIC_ONLY / DOWNSTREAM_OVERLAY_EVIDENCE`

D59 applied Crash permission to D58 paths and improved total return by blocking losers, but it was not the core 2025 Rapid/Filler repair.

Recorded evidence:
- +63.46% overall on the tested path
- 5 losers blocked, 0 winners blocked
- 2025 unchanged

Ownership:
- keep under G/Crash/downstream permission, not Rapid20 Entry.

## 2.5 D61 industry/M-layer attribution

Classification: `DIAGNOSTIC_ONLY`

D61 used the fixed D58 accepted-trade path for industry/M attribution.
It explicitly did not change Selection/Entry or Exit.

Do not promote D61 industry buckets into Rapid20 Entry gating.

## 2.6 D62 no-follow-through / negative filler study

Classification: `LATE_ACCEPTED_RESEARCH_CLUE`

D62 directly inspected negative Filler returns on the accepted D58 wide+quick path and tested no-follow-through exit overlays.

This is a high-priority source for:
- bad-trade commonality
- early NG detection
- failed-continuation / fast-loss exit

Exact deployable authority still requires formula/status recovery, but conceptually this is precisely the late-stage repair path that was being missed in Run Two.

## 2.7 D63/D64

Classification: `UNRESOLVED_OWNERSHIP`

Later work includes conditional Filler20 release and no-GIM stack comparisons.
These are material but must be split carefully:
- trade-model exit/release logic may belong to Job 1
- portfolio replacement/capital-release logic may belong to Job 2

Do not inherit the entire D63/D64 stack into Job 1 without ownership separation.

---

# 3. Integrated v2 stack — major missed late-stage authority

## 3.1 D73 S7

Classification: `CURRENT_RESEARCH`

Run One's best integrated v2 stack was:

`D73-S7-V2-CANDIDATE = D68 C4 crash + D69 specialized loss-loop block + D72 C6 weak-only company-loss-memory exit`

Run One recorded:
- D65 G2 baseline 2109.85% -> D73 S7 2419.37%
- +309.52%
- entries 221 -> 202
- 19 blocked losers / 0 blocked winners
- 8 released losers / 0 released winners

Candidate registry marks D73-S7 as `CURRENT_PRIMARY` with `VALIDATED_DIAGNOSTIC` maturity, not canonical/live release.

## 3.2 D74

Classification: `CURRENT_RESEARCH_FREEZE`

User explicitly froze D73 S7 as research-v2 in D74.

This is critical: Run Two should treat D74/D73 as the latest accepted Run One integrated research package, even though it is non-PIT diagnostic and not canonical/live.

## 3.3 Ownership warning — HIGH SEVERITY

Run Two has recently described D69 and D72 as Monster50 downstream strong priors. Run One evidence shows D69/D72 were integrated into the D73 base/v2 stack with D68 crash and applied on the combined accepted-trade path.

Therefore their ownership is NOT safely assumed to be Monster50-only.

Required Run Two correction:
- recover exact lane scope for D69 loss-loop block
- recover exact lane/tier scope for D72 C6 weak-only exit
- only then attach them to Monster50, Rapid/Filler, or global base layers

This is a confirmed ownership-risk analogous to version confusion, though not necessarily a stale-generation error.

---

# 4. G / Crash / GIM

## 4.1 D68 C4 crash

Classification: `CURRENT_RESEARCH_COMPONENT`

D68 C4 is part of the D73 S7 research-v2 frozen stack.

## 4.2 D76 GIM-on-v2

Classification: `REJECTED_FOR_PROMOTION / DIAGNOSTIC`

Later Run One evidence explicitly says GIM hard-block variants damaged winners and should not be promoted as v2 rules.

Implication:
- Do not mistake D76 hard-block behavior for current G authority.
- The later roadmap planned a new GIM Portfolio Governor (D79/D80) using D77/D78 no-GIM baseline; that work was NEXT, not completed current authority.

## 4.3 G future ownership

Classification: `UNRESOLVED / JOB 2`

D79/D80 were planned next, not completed.
Thus Run Two's G architecture must not claim it is simply inheriting a completed Run One GIM governor.

---

# 5. Portfolio / sizing / benchmark

## D77 / D78

Classification: `BASELINE_CONTROL / JOB 2 EVIDENCE`

Run One:
- D77 built a no-GIM sizing skeleton.
- D78 compared that skeleton with 0050 and preserved it as baseline control for later GIM/recovery work.

These are not Job 1 trade-model rules.
They should remain downstream evidence for Job 2.

---

# 6. Confirmed contamination / omission matrix

| Area | Finding | Severity | Required action before further execution |
|---|---|---:|---|
| Monster50 D20 | Superseded D20 Type1/taxonomy/multiplier previously mis-promoted | HIGH, already confirmed | Keep LEGACY_ONLY |
| Monster50 D50 | Later accepted coverage alternatives can be omitted if only D47 is read | MEDIUM | Include D50-BALANCED/QUALITY in historical alternatives map |
| Rapid20 D46 | Fast-only view omits Max/Balanced | HIGH | Recover/PK all 3 branches |
| Rapid20 D58/D62 | Late repair/addon chain was omitted, causing premature rejection risk | HIGH | Mandatory recovery before rejection |
| D59/D61 | Downstream/diagnostic logic can be mis-promoted into Entry | MEDIUM | Preserve ownership boundaries |
| D63/D64 | Release logic straddles trade-model vs portfolio ownership | HIGH | Split ownership before inheritance |
| D69/D72 | Run Two may be treating integrated-v2 rules as Monster50-only | HIGH | Recover exact lane/tier scope from Run One |
| D73/D74 | Latest user-frozen integrated research-v2 package can be missed if only canonical files are read | CRITICAL | Treat D74/D73 as latest accepted research authority, with NON-PIT diagnostic status |
| D76 GIM | Hard-block variants were tested and should not be promoted | HIGH | Mark rejected/diagnostic |
| D77/D78 | Downstream sizing/benchmark baseline can leak into Job 1 | MEDIUM | Keep Job 2 only |

---

# 7. New mandatory process rule

Before Run Two declares any inherited model/module:
- weak,
- rejected,
- superseded,
- blocked enough to redesign,
- or ready to freeze,

it must first complete a `RUN1_LATE_STAGE_EVOLUTION_CHECK` for that module/lane.

Minimum check:
1. original objective
2. generation timeline
3. latest accepted primary/freeze
4. later accepted addons
5. preserved alternatives
6. rejected branches
7. diagnostic-only branches
8. layer/lane ownership
9. PIT/leakage maturity
10. whether Run Two authority omitted any later accepted behavior

The user should not be required to remember module IDs or historical rescue paths.

---

# 8. Job 1 resume prerequisites

Before Codex resumes Job 1:

1. Attach this audit to Job 1 authority.
2. Update Rapid20 recovery to include D46 three-way + D56 + D58 + D62 + D63/D64 ownership split.
3. Add D50 Monster50 preserved alternatives to the Monster50 comparison map.
4. Recover exact D69/D72 lane/tier ownership before using them as Monster50-only downstream rules.
5. Treat D73/D74 as latest accepted integrated Run One research package, but retain `NON_PIT_DIAGNOSTIC_ONLY` maturity.
6. Keep D76 GIM hard-block variants rejected for promotion.
7. Keep D77/D78 outside Job 1.

Only after these authority corrections should model reconstruction/validation continue.
