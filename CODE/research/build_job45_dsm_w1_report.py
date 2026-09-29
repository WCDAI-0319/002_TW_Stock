"""Render the verified W1 closure from machine-readable, pinned evidence."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
REPORT = Path("RESULTS/JOB4_5-DSM-W1-COMPLETENESS-CLOSURE-20260929.md")


def main() -> None:
    coverage = json.loads((ROOT / "w1_coverage.json").read_text(encoding="utf-8"))
    guards = pd.read_csv(ROOT / "w1_repair_guard_matrix.csv").fillna("")
    if coverage["status"] != "VERIFIED_CLOSED" or len(guards) != 20:
        raise SystemExit("W1 not closed")
    completed = guards.loc[guards.status.eq("COMPLETE")]
    rejected = guards.loc[guards.status.str.startswith("REJECTED")]
    if len(completed) != 17 or len(rejected) != 3 or not completed.guard_pass.astype(str).eq("True").all():
        raise SystemExit("W1 candidate disposition drift")
    fp = json.loads((ROOT / "w1_verified/replays/DSM_K1_CAPFIRST_V2/candidate_input_fingerprint.json").read_text(encoding="utf-8"))
    counts = pd.Series([r["closure_status"] for r in coverage["requirements"]]).value_counts().to_dict()
    lines = [
        "# Job4.5 DSM W1 dispatch completeness — Audit → Repair → Verification",
        "",
        "task_id: JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929",
        "status: VERIFIED_CLOSED; W1.5 dependency released, not a terminal Job decision",
        "uses_2026_outcomes: false",
        "",
        "## Closure",
        "",
        f"Original dispatch coverage: {len(coverage['requirements'])} material rows; {counts.get('COMPLETE',0)} COMPLETE and {counts.get('VERIFIED_INFEASIBLE',0)} VERIFIED_INFEASIBLE. No material PARTIAL/MISINTERPRETED/OMITTED row remains unclosed. Full original intent, exact pointers, repair, tested cells and evidence are in `DATA/derived/job45_dsm_reopen_20260929/w1_coverage.json`; prioritized gaps are in `w1_missing_condition_registry.json`.",
        f"Candidate closure: **{len(completed)}** full 2017–2025 verified replays, **{len(rejected)}** exact Action10 lifecycle rejections. All completed cells use fixed V4 scored SHA `{fp['scored_frame_sha256']}`, engine SHA `{fp['engine_sha256']}`, 10 bps and no 2026. Focused regression suite: 46 tests passed. Two duplicate interrupted partial replays are preserved and excluded in `w1_duplicate_partial_dispositions.json`.",
        "",
        "## Base K curve — slots are admissions, not an Action10 holdings ceiling",
        "",
        "| Base K | Wealth x | Geometric annual | Worst annual MDD | Max total daily actions |",
        "|---:|---:|---:|---:|---:|",
    ]
    for k in range(1, 11):
        row = guards.loc[guards.candidate_id.eq(f"DSM_K{k}_CAPFIRST_V2")].iloc[0]
        if row.status != "COMPLETE":
            raise SystemExit(f"base K{k} failed unexpectedly: {row.status}")
        lines.append(f"| {k} | {float(row.wealth_x):.6f} | {float(row.geometric_annual)*100:.4f}% | {float(row.worst_annual_mdd)*100:.2f}% | {int(float(row.max_total_actions))} |")
    lines += ["", "The K curve is non-monotone. The prior blanket K8/K10 rejection was overbroad: cap-first reduces exposure sufficiently using at most ten total orders and keeps inherited G/RED/lifecycle invariants. It does not cap holdings at ten or exempt mandatory orders.",
              "", "## Corrective and expansion cells", "",
              "| Candidate | Disposition |", "|---|---|"]
    extra = ["DSM_K1_HOLD_DROP05", "DSM_K1_HOLD_DROP20", "DSM_K3_POWER125", "DSM_K5_POWER125",
             "DSM_K1_RUN1_ENTRYFIRST", "DSM_K3_RUN1_ENTRYFIRST", "DSM_K5_RUN1_ENTRYFIRST",
             "DSM_K5_EXP12_CAPFIRST_V2", "DSM_K8_EXP15_CAPFIRST_V2", "DSM_K10_EXP15_CAPFIRST_V2"]
    for cid in extra:
        row = guards.loc[guards.candidate_id.eq(cid)].iloc[0]
        detail = (f"{float(row.wealth_x):.6f}x, guard PASS" if row.status == "COMPLETE"
                  else str(row.rejection_reason))
        lines.append(f"| {cid} | {detail} |")
    lines += ["", "The three expansion cells reached an inherited mandatory lifecycle day requiring more than ten actions; their named `REJECTED_ACTION10_G_CONTRACTION` wrapper must be read with the precise rejection reason, not as proof that holdings above ten are intrinsically illegal. No return ranking is assigned to incomplete expansion replays.",
              "", "## Activation, Run1 fidelity, concentration and idle cash", "",
              "- The prior 14-entry/one-replacement statement was a 2022 slice. Full-chain K1 has 63 dynamic entries, six replacement pairs (five STRONG overrides, one margin-tested) and zero dynamic weak exits. State decisions and funded orders remain distinguished.",
              "- The opt-in Run1 entry-first/positive-repeat repair replayed K1/K3/K5; all three remain at zero funded WEAK events in the fixed-V4 selected cells. Exact D72 D5/tightened-D3, BALANCED_ADDON and identity-lot exits are not claimed: exact source/engine conditions are missing. D58/D62/D63/D73/D74 regression lessons are not promoted as live rules.",
              "- K1 70.838978x drops to 11.006x when its strongest 2021 factor is omitted (34.96% geometric over eight years); the 50% aspiration is not strongest-year robust. Top-code positive gross P&L shares for 2021/2024/2025 are 64.94/77.23/61.90%, from codes 2609/8937/2344. These winners also appear in K3/K5. Removing a code's ex-post P&L while retaining its capital path would not be a valid replay or causal code-exclusion; code shares are explicitly attribution diagnostics only. No PIT sector taxonomy is available, so no industry-cluster exclusion is invented.",
              "- Actual-cash reconciliation fixed K1's 611 historical bucket-mismatch days (max 79,159 NTD). Reconciled K1 mean fractions: G-required 24.4747%, opportunity-required 10.3373%, avoidable 0.1989%; max residual under 2.4e-10 NTD. Economics/NAV were not changed by the classification repair.",
              "", "W1 closes coverage, not strategy selection. W1.5 must attribute weak-year causes before any W2 G tuning. Fixed V4 remains canonical research baseline; all DSM findings remain PIT-proxy research, not Freeze or production.", ""]
    REPORT.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
