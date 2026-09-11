# Run One Final Authority Resolution Detail — 2026-09-09

Status: `AUDIT_COMPLETE__CURRENT_LAYER_AMBIGUITIES_RESOLVED`

Purpose: resolve the three remaining current-layer ambiguities before any further Run Two model work. Intermediate experiments remain skipped unless they are needed to explain the final retained policy concept.

## 1. Monster50 D31/D36 — industry dependency is real

Classification: `CURRENT_STRONG_PRIOR__SOURCE_RECONSTRUCTION_REQUIRED`

Run One D31 explicitly defines the technical feature set as:
- `industry_rs20`
- `stock_vs_ind20`
- `vol20`
- `ret60`
- `vol5_20`
- `ret10`
- `ret20`

The preserved D30/D31 strong seeds directly consume `industry_rs20`:
- M50D23-0001 strong seed: `industry_rs20<=0.0959404266919 AND vol20<=0.0492100778763`
- M50D23-0006 strong seed: `industry_rs20<=0.103831121521 AND vol5_20>=3.34539545426`

The recovered weak branch also uses industry-relative information in at least one retained clause, including `stock_vs_ind20`.

Therefore the exact original D31-style concept cannot be reproduced faithfully without dated industry membership/interval data sufficient to compute contemporaneous industry-relative features. Present-day static backfill remains invalid.

Disposition:
- Keep original D31/D36 as the first-priority Monster50 strong prior.
- Attempt dated-industry source reconstruction first.
- If exact historical intervals remain unavailable, an industry-free candidate is a separate challenger, not the incumbent.
- D20 Type1/taxonomy/multiplier remains legacy-only and must not be revived merely to solve this source problem.

## 2. Rapid20 final policy map — D58/D62/D63 ownership resolved

Classification:
- D93-8 generator: `CURRENT`
- D32/D36 Select/Entry concept: `CURRENT_STRONG_PRIOR`
- D46 family: `CURRENT_PROFIT_POLICY_CANDIDATES`
- D56: `DIAGNOSTIC_SENSITIVITY_ONLY`
- D58 quick-loss idea: `LATE_ACCEPTED_POLICY_CONCEPT__RECONSTRUCT_OUTCOME_SAFELY`
- D62: `DIAGNOSTIC_EARLY_FAILURE_STUDY`
- D63 C3: `LATE_DIAGNOSTIC_CANDIDATE__NOT_CURRENT_AUTHORITY`
- D64: `REGRESSION/STACK_COMPARISON`
- Filler20/D58 accepted-path package as a whole: `REGRESSION_REFERENCE__NOT_SOURCE_TRUTH`

### D46 exact current carry-forward candidates

- `D46-FAST-T30-10BD`
  - family: profit threshold
  - target: +30%
  - max hold: 10bd
- `D46-MAX-T40-20BD`
  - family: profit threshold
  - target: +40%
  - max hold: 20bd
- `D46-BAL-HIT30-TRAIL12-15BD`
  - activation: +30%
  - trailing giveback: 12%
  - failure check: D5
  - failure if MFE < 10%, or drawdown <= -10%, or D5 close return < 0
  - max hold: 15bd

Fast was the historical integration preference, but Run One explicitly preserved all three. Therefore Fast alone is not sufficient to reject Rapid20.

### D56

D56 tested restoring the two overlapping Rapid20 D36 exclusions that removed the 2019 `5259` case. The result was retained as coverage sensitivity only; current D36 remained baseline and no-D36 was rejected.

Disposition: do not promote D56 as current Entry authority. Use only as a sensitivity/challenger around current D36.

### D58 — important policy concept, not whole-stack authority

D58 merged a wider Monster50 bridge with Rapid20 restore Fast into Filler20 and then added quick small-loss exits for weak Filler/Rapid trades.

Recovered D58 quick-exit candidates:

1. `D58-QE-05BD-NOIGNITE`
   - activation +30%
   - trailing giveback 12%
   - failure check D5
   - minimum MFE 5%
   - max drawdown -8%
   - max hold 10bd

2. `D58-QE-10BD-MFE-LT10`
   - activation +30%
   - trailing giveback 12%
   - failure check D10
   - minimum MFE 10%
   - max drawdown -12%
   - max hold 10bd

D58 only replaced a base trade when:
- it was on the weak Filler path;
- the base realized result was negative;
- the quick candidate exited no later than the base;
- the quick candidate return was no worse than the base.

This historical replacement selection uses realized outcomes, so it is not deployable as written. The valid inheritance is the policy concept: weak/no-ignite Rapid trades should prove themselves quickly and be cut earlier when continuation fails.

Historical diagnostic value remains important: wide+quick improved equal-unit return from 1635.18% to 1948.08%, Filler attribution from 358.30% to 671.20%, and negative weak/filler median holding from 10bd to 5bd. This is strong evidence to reconstruct the idea, not to copy the outcome-selected replacement mechanism.

### D62 / D63

D62 directly inspected negative Filler trades and showed the 2025 losers were mostly no-follow-through failures. Its broad early-release variants improved 2025 but worsened the full period and released winners. Therefore D62 is diagnostic evidence for what failure looks like, not final authority.

D63 best candidate was:
`D63-C3-D1-LE3-OR-D3-NOIGNITE-DAMAGE`
- release at D1 close if D1 <= -3%; otherwise
- release at D3 close if D3 close < 0, MFE3 < 4%, and MAE3 <= -5%.

It improved 2025 materially, but over the full 2018-2025 sample released 51 trades including 7 winners and remained weak in 2023/2024. It was promoted only to D64 combined replay candidate, not to Canonical/current policy.

Disposition:
- Use D62/D63 only as challenger evidence for early-failure feature design.
- Do not copy D63 C3 as current rule without fresh outcome-safe validation.

## 3. D69 / D72 exact lane and tier applicability

### D69

Classification: `CURRENT_MONSTER50_SPECIALIZED_PERMISSION_OVERLAY`

Exact route:
`D69-M50-LOSS-LOOP-WEAK-CAP3-ADDON-CAP2-10D`

Applies only to Monster50:
- `WEAK_IGNITION`: block after 3 prior same-code weak entries within 10 days.
- `BALANCED_ADDON`: block after 2 prior same-code addon entries within 10 days.
- `STRONG_IGNITION`: explicitly excluded.

Run One route attribution: 4 blocked trades, all 4 losers, 0 winners.

Disposition:
- Do not generalize D69 to Rapid20.
- Do not apply it to Monster50 strong entries.
- Preserve it as a Monster50 weak/addon repeated-loss permission overlay.

### D72

Classification: `CURRENT_MONSTER50_WEAK/ADDON_EXIT_OVERLAY`

Selected route:
`D72-C6-WEAK-ONLY-REPEAT-D3-GUARDED`

Scope is Monster50 weak/addon exit behavior, not Entry:
- allows entry first;
- same-code repeat pressure tightens proof requirements;
- Monster50 weak repeat pressure can tighten D5 to D3;
- addon path remains D5;
- strong entries are not the target of this overlay.

Run One selected route released 12 losers and 0 winners in the diagnostic accepted-path replay.

Disposition:
- D72 is not a Rapid20 rule.
- D72 is not an Entry block.
- Preserve exact Monster50 weak/addon applicability when rebuilt.

## Final component authority after this audit

### Monster50
CURRENT / strong prior:
- D31/D36 Select/Entry concept
- D44 Early Failure
- D42/D43 Hold/Profit/Exit
- D69 Monster50 weak/addon repeated-loss permission
- D72 Monster50 weak/addon company-memory exit

LATE RETAINED CHALLENGERS:
- D50-QUALITY
- D50-BALANCED

SOURCE BLOCKER STILL REAL:
- dated industry intervals needed for faithful D31-style industry-relative features.

### Rapid20
CURRENT / strong prior:
- D93-8 generated scanner
- D32/D36 Select/Entry concept
- D46 Fast / Max / Balanced profit family

LATE ACCEPTED POLICY CONCEPT TO REBUILD:
- D58 weak/no-ignite quick-loss / proof-fast concept

DIAGNOSTIC CHALLENGER EVIDENCE ONLY:
- D56 D36 sensitivity
- D62 no-follow-through study
- D63 C3 conditional release
- D64 stack comparison

NOT CURRENT SOURCE TRUTH:
- Filler20/D58 accepted-trade path itself
- outcome-selected quick replacements

### Other layers
- M10 generator: D5/D7
- Crash policy: D68-C4
- TW-G: formal new G direction
- M: D79
- I: 1.00
- D73/D74/D75: regression/freeze evidence only
- D77/D78: Job 2 portfolio/sizing evidence

## Resume rule

Run Two may resume only against this resolved authority map. Do not re-open intermediate Run One branches unless a current component explicitly depends on them. Job 1 should next focus on:
1. Monster50 dated-industry source reconstruction or explicit challenger fork if impossible;
2. Rapid20 outcome-safe reconstruction of D58-style fast proof / quick-loss logic while retaining all three D46 profit candidates for PK;
3. fresh validation without outcome-selected replacement logic;
4. no Job 2 until Job 1 is frozen.
