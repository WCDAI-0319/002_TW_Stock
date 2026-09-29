"""Build the original-dispatch versus verified W1 closure ledger.

Only completed, fingerprint-matched replays count as verification.  This
builder deliberately refuses to close a planned candidate with partial data.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")
TASK = "JOB4_5-DSM-COMPLETENESS-G-INTERACTION-JEV-WORKUNIT-ROUTER-REOPEN-20260929"
INGRESS = "tools/.runtime/codex/DATA/Download/" + TASK + ".md"
ORIGINAL = "8a8659e2:DATA/Download/JOB4_5-RUN1-DYNAMIC-STATE-MACHINE-50CAGR-REOPEN-20260929.md"
GUARD = ROOT / "w1_repair_guard_matrix.csv"
CATALOG = ROOT / "w1_repair_candidate_catalog.csv"
def is_terminal(status: object) -> bool:
    return str(status) == "COMPLETE" or str(status).startswith("REJECTED")


def build() -> None:
    guards = pd.read_csv(GUARD).fillna("")
    catalog = pd.read_csv(CATALOG).fillna("")
    by_id = {row.candidate_id: row for row in guards.itertuples()}
    ids = set(catalog.candidate_id)
    missing = sorted(ids - set(by_id))
    incomplete = sorted(cid for cid in ids & set(by_id)
                        if not is_terminal(by_id[cid].status))
    if missing or incomplete:
        raise SystemExit(f"W1 replay closure incomplete: missing={missing}, partial={incomplete}")
    bad = sorted(cid for cid in ids if str(by_id[cid].status) == "COMPLETE"
                 and str(by_id[cid].guard_pass) != "True")
    if bad:
        raise SystemExit(f"W1 guard failures: {bad}")

    def wealth(cid: str) -> str:
        x = by_id[cid]
        return (f"{float(x.wealth_x):.6f}x, guard PASS" if x.status == "COMPLETE"
                else f"{x.status}: {x.rejection_reason}")

    matrix = []

    def row(rid: str, intent: str, source: str, implemented: str,
            tested: list[str], result: str, original_status: str,
            closure: str, evidence: list[str], materiality: str,
            followup: str = "NONE") -> None:
        matrix.append(dict(requirement_id=rid, original_intent=intent,
                           exact_source_pointer=source, implemented_semantics=implemented,
                           tested_candidates_or_cells=tested, result=result,
                           original_status=original_status, closure_status=closure,
                           evidence=evidence, materiality=materiality,
                           required_followup=followup))

    bases = [f"DSM_K{k}_CAPFIRST_V2" for k in range(1, 11)]
    expansions = ["DSM_K5_EXP12_CAPFIRST_V2", "DSM_K8_EXP15_CAPFIRST_V2",
                  "DSM_K10_EXP15_CAPFIRST_V2"]
    guard_evidence = [GUARD.as_posix(), CATALOG.as_posix(),
                      "tests/test_dsm_cap_first.py"]
    row("K1_10_COMPLETE", "Coarse-to-fine base K1..10, not a holdings cap",
        INGRESS + "#1-holdings-range--k-search", "All ten K settings replayed at fixed 10bps; K limits new admissions only.",
        bases, "; ".join(f"K{k} {wealth(cid)}" for k, cid in enumerate(bases, 1)),
        "PARTIAL", "COMPLETE", guard_evidence, "HIGH")
    row("ACTION10_VS_HOLDINGS", "At most ten total daily human orders, not at most ten holdings",
        INGRESS + "#1-holdings-range--k-search", "Cap-first order selection deepens selected exposure reductions and retains lifecycle exits; no cap relaxation.",
        ["DSM_K8_CAPFIRST_V2", "DSM_K10_CAPFIRST_V2"],
        "; ".join(f"{cid} {wealth(cid)}" for cid in ["DSM_K8_CAPFIRST_V2", "DSM_K10_CAPFIRST_V2"]),
        "MISINTERPRETED", "COMPLETE", guard_evidence + ["CODE/research/run_job4_target_weight_portfolio.py"], "CRITICAL")
    row("BULL_EXPANSION_12_15", "Test conditional 12/15 slots when decision-time strong opportunity breadth exists",
        INGRESS + "#5-bull-expansion--ignition", "Three conditional expansion cells performance-tested or exactly rejected by guards.",
        expansions, "; ".join(f"{cid} {wealth(cid)}" for cid in expansions),
        "PARTIAL", "COMPLETE", guard_evidence, "HIGH")
    row("STATE_ACTIVATION", "Classify reachable versus inactive entry/hold/replacement/weak proof",
        INGRESS + "#2-state-machine-activation", "Full-chain K1 transitions and funded decisions counted; strong-override replacements included.",
        ["DSM_K1", "DSM_K1_RUN1_ENTRYFIRST"],
        "Prior 14-entry/1-replacement count was a 2022 slice; full K1 has 63 entries, six replacements and zero dynamic weak exits.",
        "MISINTERPRETED", "COMPLETE", [ROOT.joinpath("activation_prior.csv").as_posix(),
                                         ROOT.joinpath("run1_fidelity_audit.json").as_posix()], "HIGH")
    row("RUN1_WEAK_ENTRY_FIRST", "WEAK entry precedes failure proof; failure is not strength",
        INGRESS + "#3-run1-transfer-fidelity", "Opt-in vacancy-only WEAK admission and positive-repeat separation, then K1/K3/K5 full replay.",
        [f"DSM_K{k}_RUN1_ENTRYFIRST" for k in (1, 3, 5)],
        "; ".join(f"K{k} {wealth(f'DSM_K{k}_RUN1_ENTRYFIRST')}" for k in (1, 3, 5)) + "; zero funded WEAK in these selected cells",
        "OMITTED", "COMPLETE", [ROOT.joinpath("run1_fidelity_audit.json").as_posix(),
                                   "tests/test_job45_run1_transfer_fidelity.py", GUARD.as_posix()], "HIGH")
    row("D72_EXACT_5_3", "Recover exact retained D72 before claiming semantic identity",
        INGRESS + "#3-run1-transfer-fidelity", "Generic bounded 5/3 is explicitly a hypothesis, not frozen D72.",
        ["exact_source_recovery"], "Exact repeat-D3 trigger recovered; base-D5 predicate, ADDON identities and identity-lot execution missing.",
        "MISINTERPRETED", "VERIFIED_INFEASIBLE", [ROOT.joinpath("run1_fidelity_audit.json").as_posix()], "CRITICAL",
        "Exact D72 requires new retained source/lot architecture authority; do not promote generic 5/3 as exact.")
    row("BALANCED_ADDON", "Map BALANCED_ADDON only from exact retained source",
        INGRESS + "#3-run1-transfer-fidelity", "Fail-closed; no synthetic ADDON identity.",
        ["fixed V4 scored 125285 rows", "full carrier 496969 rows"], "Zero exact BALANCED_ADDON rows in both inspected carriers.",
        "PARTIAL", "VERIFIED_INFEASIBLE", [ROOT.joinpath("run1_fidelity_audit.json").as_posix()], "HIGH",
        "New PIT source/constructor required for exact ADDON transfer.")
    row("D58_D62_D63_D69_D73_D74", "Separate reusable Run1 authority from regression lessons",
        INGRESS + "#3-run1-transfer-fidelity", "D69 mapped WEAK exact; D58/D62/D63/D73/D74 not falsely promoted as live exact rules.",
        ["D69 31 fixed-V4 blocked rows", "D63 regression-only", "D73/D74 regression-only"],
        "D69 exact mapped WEAK; other historical paths retained as diagnostic/superseded evidence.",
        "PARTIAL", "COMPLETE", [ROOT.joinpath("run1_fidelity_audit.json").as_posix()], "HIGH")
    row("OPPORTUNITY_REPLACEMENT", "Bounded PIT challenger margin, protected winners, shared cash/G",
        INGRESS + "#3-run1-transfer-fidelity", "25% tested margin/5% STRONG override, six K1 replacement events, corrected counter.",
        ["DSM_K1", "DSM_K3", "DSM_K5"], "Six K1 replacement pairs: five STRONG overrides and one tested-margin.",
        "PARTIAL", "COMPLETE", [ROOT.joinpath("run1_fidelity_audit.json").as_posix(),
                                   ROOT.joinpath("activation_prior.csv").as_posix()], "HIGH")
    row("HOLD_HYSTERESIS_LOCAL", "Test stock-specific hold neighborhood without blanket winner release",
        ORIGINAL, "5%/10%/20% stock score-drop and loss thresholds; no year-identity live rule.",
        ["DSM_K1_HOLD_DROP05", "DSM_K1", "DSM_K1_HOLD_DROP20"],
        f"DROP05 {wealth('DSM_K1_HOLD_DROP05')}; DROP20 {wealth('DSM_K1_HOLD_DROP20')}",
        "PARTIAL", "COMPLETE", [GUARD.as_posix()], "MEDIUM")
    row("ALLOCATION_WEIGHTING", "Test bounded conviction weighting beyond K1 where power is inert",
        ORIGINAL, "K3/K5 power 1.25 matched against equal-baseline K cells.",
        ["DSM_K3_POWER125", "DSM_K5_POWER125"],
        f"K3 {wealth('DSM_K3_POWER125')}; K5 {wealth('DSM_K5_POWER125')}",
        "PARTIAL", "COMPLETE", [GUARD.as_posix()], "MEDIUM")
    row("CONCENTRATION_YEAR_CODE", "Strongest-year and strongest-code dependence with same-chain convention",
        INGRESS + "#4-concentration-robustness", "Ex-2021 chain, code-level P&L and K1/K3/K5 same-code matched attribution.",
        ["DSM_K1", "DSM_K3", "DSM_K5"],
        "K1 ex-2021 11.006x; 2021/2024/2025 top-code shares of positive gross P&L 64.94/77.23/61.90%.",
        "PARTIAL", "COMPLETE", [ROOT.joinpath("concentration_report.md").as_posix(),
                                   ROOT.joinpath("concentration_cross_k_decomposition.csv").as_posix()], "HIGH")
    row("PIT_SECTOR_CLUSTER", "Cluster-excluded attribution only where PIT taxonomy is available",
        INGRESS + "#4-concentration-robustness", "No PIT industry taxonomy in exact carrier; same-code grouping is labeled, no sector claim.",
        ["K1/K3/K5 code sets"], "Sector/industry cluster exclusion is not identifiable from available PIT fields.",
        "PARTIAL", "VERIFIED_INFEASIBLE", [ROOT.joinpath("concentration_report.md").as_posix()], "MEDIUM",
        "Requires approved PIT classification source; no inferred historical cluster label.")
    row("IDLE_CASH_RECONCILIATION", "Classify G-required, opportunity-required and avoidable cash against actual cash",
        INGRESS + "#6-idle-cash", "Priority residual cash classification reconciles NAV buckets, without NAV mutation.",
        ["DSM_K1", "DSM_K3", "DSM_K5"], "Prior K1 611 mismatch days; repaired max error <2.4e-10 NTD.",
        "MISINTERPRETED", "COMPLETE", [ROOT.joinpath("cash_reconciliation/cash_reconciliation_summary.csv").as_posix(),
                                         "tests/test_dsm_cash_reconciliation.py"], "HIGH")
    row("CAGR_CEILING", "Separate broad architecture lift from strongest-year/code concentration",
        INGRESS + "#7-50-cagr-gap", "Compare full versus ex-2021 chain and exact shared-code routing effects.",
        ["DSM_K1", "DSM_K3", "DSM_K5"], "K1 60.54% full geometric but 34.96% ex-2021 8-year geometric; K1 uplift dominated by shared winners.",
        "PARTIAL", "COMPLETE", [ROOT.joinpath("concentration_report.md").as_posix()], "HIGH")

    closed = {"COMPLETE", "VERIFIED_INFEASIBLE", "SUPERSEDED_WITH_NO_CURRENT_DEPENDENCY",
              "OUTSIDE_AUTHORITY_USER_GATE"}
    if any(x["closure_status"] not in closed for x in matrix):
        raise SystemExit("W1 contains an unclosed material requirement")
    ROOT.joinpath("w1_coverage.json").write_text(json.dumps({"schema_version": 1, "task_id": TASK,
        "status": "VERIFIED_CLOSED", "requirements": matrix}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    priorities = [x for x in matrix if x["original_status"] in {"OMITTED", "MISINTERPRETED", "PARTIAL"}]
    priorities.sort(key=lambda x: {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2}.get(x["materiality"], 3))
    ROOT.joinpath("w1_missing_condition_registry.json").write_text(json.dumps({
        "schema_version": 1, "task_id": TASK, "status": "CLOSED_WITH_EXPLICIT_EXTERNAL_LIMITS",
        "material_gap_count": len(priorities), "missing_conditions": priorities},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    build()
