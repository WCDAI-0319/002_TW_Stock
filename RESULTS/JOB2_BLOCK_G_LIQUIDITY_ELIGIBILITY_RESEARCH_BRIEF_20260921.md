# Job2 Block G — liquidity eligibility candidate brief

Status: `AUTHORIZED_RESEARCH_IN_PROGRESS`

The user authorized a Portfolio / Execution-only liquidity eligibility filter.
It may read only the decision-date and earlier historical market-panel rows for
the same code. It cannot use later missing rows, G=0 shortfalls, exit dates,
returns, or any 2026 observation as a feature.

Candidates are fixed binary status rules: no filter, and code-specific
continuous observed positive-volume session coverage over the most recent 5,
10, or 20 global market sessions including the decision date. Each candidate
is evaluated over the full 2017--2025 stateful NAV, not fitted to individual
future shortfall events. The simplest candidate that eliminates material cap
shortfalls without a material wealth loss is eligible for selection.
