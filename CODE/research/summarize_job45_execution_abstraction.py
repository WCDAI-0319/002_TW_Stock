"""Summarize Job4.5 research-execution cells and construct a strict Pareto set."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research.run_job45_execution_abstraction import (
    BASELINE,
    RESEARCH_COST_BPS,
    RESEARCH_EXECUTION_ABSTRACTION,
    ROOT,
    SOURCE_ROOT,
    research_candidate_eligible,
)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fixed_v4_fingerprint_path() -> Path:
    return SOURCE_ROOT / "replays" / BASELINE / "candidate_input_fingerprint.json"


def yearly_evidence_rows(
    annual: pd.DataFrame,
    pin: dict[str, object],
    candidate_id: str,
) -> pd.DataFrame:
    """Label the complete 2017-2025 validation cohort as independent resets."""
    annual = annual.sort_values("year").copy()
    if annual.year.tolist() != list(range(2017, 2026)):
        raise ValueError("INCOMPLETE_2017_2025_YEARLY_RESET_COHORT " + candidate_id)
    metadata = {
        "candidate_id": candidate_id,
        "candidate_family": pin["candidate_family"],
        "track": pin["track"],
        "cost_bps": float(pin["transaction_cost_bps"]),
        "validation_mode": "YEARLY_RESET",
    }
    for column, value in metadata.items():
        annual[column] = value
    front = list(metadata)
    return annual.loc[:, front + [column for column in annual if column not in front]]


def build_yearly_matrix() -> pd.DataFrame:
    frames: list[pd.DataFrame] = []
    for directory in sorted((ROOT / "replays").glob("*")):
        annual_path = directory / "yearly_metrics.csv"
        pin_path = directory / "candidate_input_fingerprint.json"
        if not (annual_path.is_file() and pin_path.is_file()):
            continue
        frames.append(yearly_evidence_rows(
            pd.read_csv(annual_path),
            json.loads(pin_path.read_text(encoding="utf-8")),
            directory.name,
        ))
    return pd.concat(frames, ignore_index=True)


def pareto_frontier(matrix: pd.DataFrame) -> pd.DataFrame:
    """Return candidates not weakly dominated on available research objectives."""
    objectives = [
        ("min_cost_geo", "max"),
        ("mean_annual_actions", "min"),
        ("mean_annual_turnover_ntd", "min"),
        ("worst_annual_mdd", "max"),
        ("mean_tracking_error", "min"),
    ]
    objectives = [(column, direction) for column, direction in objectives if column in matrix]
    keep: list[int] = []
    for index, candidate in matrix.iterrows():
        dominated = False
        for other_index, other in matrix.iterrows():
            if index == other_index:
                continue
            no_worse = []
            strictly_better = []
            for column, direction in objectives:
                if direction == "max":
                    no_worse.append(other[column] >= candidate[column])
                    strictly_better.append(other[column] > candidate[column])
                else:
                    no_worse.append(other[column] <= candidate[column])
                    strictly_better.append(other[column] < candidate[column])
            if all(no_worse) and any(strictly_better):
                dominated = True
                break
        if not dominated:
            keep.append(index)
    return matrix.loc[keep].sort_values("candidate_id").reset_index(drop=True)


def leave_one_year_out_min_geo(annual: pd.DataFrame) -> float:
    returns = annual.set_index("year").yearly_return
    values = []
    for omitted in returns.index:
        retained = returns.drop(index=omitted)
        values.append(float(np.prod(1.0 + retained) ** (1.0 / len(retained)) - 1.0))
    return min(values)


def build_cell_matrix() -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    fixed_pin = sha(fixed_v4_fingerprint_path())
    for directory in sorted((ROOT / "replays").glob("*")):
        annual_path = directory / "yearly_metrics.csv"
        pin_path = directory / "candidate_input_fingerprint.json"
        if not (annual_path.is_file() and pin_path.is_file()):
            continue
        annual = pd.read_csv(annual_path)
        annual = annual.loc[annual.year.between(2018, 2025)].sort_values("year")
        if annual.year.tolist() != list(range(2018, 2026)):
            raise ValueError("INCOMPLETE_YEARLY_COHORT " + directory.name)
        pin = json.loads(pin_path.read_text(encoding="utf-8"))
        nav_paths = sorted((directory / "nav").glob("*.csv"))
        negative_cash_rows = sum(int((pd.read_csv(path).cash_close < -1e-7).sum()) for path in nav_paths)
        gross_recon = float(annual.gross_code_pnl_reconciliation_ntd.abs().max())
        cap_fail = int(annual.cap_shortfall_sessions.sum())
        row = {
            "candidate_id": directory.name,
            "candidate_family": pin["candidate_family"],
            "track": pin["track"],
            "cost_bps": float(pin["transaction_cost_bps"]),
            "execution_abstraction": pin["execution_abstraction"],
            "geo_2018_2025": float(np.prod(1 + annual.yearly_return) ** (1 / 8) - 1),
            "loyo_min_geo": leave_one_year_out_min_geo(annual),
            "worst_annual_return": float(annual.yearly_return.min()),
            "worst_annual_mdd": float(annual.mdd.min()),
            "mean_annual_actions": float(annual.action_count.mean()),
            "mean_annual_turnover_ntd": float(annual.turnover_notional.mean()),
            "mean_tracking_error": float(annual.mean_target_tracking_error.mean()),
            "total_assumed_cost_ntd": float(annual.transaction_cost_ntd.sum()),
            "max_g_cap_shortfall_ntd": float(annual.maximum_cap_shortfall.max()),
            "g_cap_shortfall_sessions": cap_fail,
            "maximum_locked_cap_excess_ntd": float(annual.maximum_locked_cap_excess.max()),
            "locked_exposure_sessions": int(annual.locked_exposure_sessions.sum()),
            "g_guard_semantics": "OPEN_TRADABLE_CAP_WITH_INHERITED_LOCKED_UNTRADABLE_EXCEPTION",
            "negative_cash_rows": negative_cash_rows,
            "max_gross_code_pnl_reconciliation_ntd": gross_recon,
            "fixed_v4_pin_match": pin["source_candidate_pin_sha256"] == fixed_pin,
            "g_and_accounting_guard_pass": cap_fail == 0 and gross_recon <= 1e-5 and negative_cash_rows == 0,
            "proxy_liquidity_screen_pass": pd.NA,
            "proxy_liquidity_screen_state": "NOT_REEVALUATED_IN_THIS_RESEARCH_ABSTRACTION",
            "proxy_liquidity_role": "DIAGNOSTIC_ONLY_NOT_A_RESEARCH_SURVIVAL_GATE",
            "cost_maturity": "UNCALIBRATED_RESEARCH_SENSITIVITY",
            "uses_2026_outcomes": bool(pin["uses_2026_outcomes"]),
        }
        row["research_candidate_eligible"] = research_candidate_eligible(row)
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["candidate_family", "cost_bps"]).reset_index(drop=True)


def aggregate_families(cells: pd.DataFrame) -> pd.DataFrame:
    rows: list[dict[str, object]] = []
    for family, group in cells.groupby("candidate_family", sort=True):
        costs = tuple(sorted(group.cost_bps.unique()))
        complete = costs == RESEARCH_COST_BPS
        cost10 = group.loc[group.cost_bps.eq(10.0)]
        if cost10.empty:
            continue
        reference = cost10.iloc[0]
        rows.append({
            "candidate_id": family,
            "track": reference.track,
            "cost_family_complete": complete,
            "all_research_guards_pass": bool(group.research_candidate_eligible.all()),
            "min_cost_geo": float(group.geo_2018_2025.min()),
            "max_cost_geo": float(group.geo_2018_2025.max()),
            "min_cost_loyo_geo": float(group.loyo_min_geo.min()),
            "worst_annual_return": float(group.worst_annual_return.min()),
            "worst_annual_mdd": float(group.worst_annual_mdd.min()),
            "mean_annual_actions": float(reference.mean_annual_actions),
            "mean_annual_turnover_ntd": float(reference.mean_annual_turnover_ntd),
            "mean_tracking_error": float(reference.mean_tracking_error),
            "cost10_geo": float(reference.geo_2018_2025),
        })
    return pd.DataFrame(rows).sort_values("candidate_id").reset_index(drop=True)


def matched_cost10_deltas(cells: pd.DataFrame) -> pd.DataFrame:
    """Compare each 10-bps family with exact-target and error-priority controls."""
    cost10 = cells.loc[cells.cost_bps.eq(10.0)].copy()
    exact = cost10.loc[cost10.candidate_family.eq("EXACT")]
    error = cost10.loc[cost10.candidate_family.eq("BUDGET100_ERROR")]
    if len(exact) != 1 or len(error) != 1:
        raise ValueError("MATCHED_CONTROL_MISSING_OR_DUPLICATED")
    exact_row = exact.iloc[0]
    error_row = error.iloc[0]
    metrics = [
        column
        for column in [
            "geo_2018_2025",
            "loyo_min_geo",
            "worst_annual_return",
            "worst_annual_mdd",
            "mean_annual_actions",
            "mean_annual_turnover_ntd",
            "mean_tracking_error",
        ]
        if column in cost10
    ]
    rows: list[dict[str, object]] = []
    for _, candidate in cost10.sort_values("candidate_family").iterrows():
        row: dict[str, object] = {
            "candidate_id": candidate.candidate_id,
            "candidate_family": candidate.candidate_family,
            "track": candidate.track,
            "cost_bps": candidate.cost_bps,
        }
        for metric in metrics:
            row[metric] = float(candidate[metric])
            row[f"delta_{metric.replace('mean_annual_', '').replace('_2018_2025', '')}_vs_exact"] = (
                float(candidate[metric]) - float(exact_row[metric])
            )
            row[f"delta_{metric.replace('mean_annual_', '').replace('_2018_2025', '')}_vs_budget100_error"] = (
                float(candidate[metric]) - float(error_row[metric])
            )
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    cells = build_cell_matrix()
    ROOT.mkdir(parents=True, exist_ok=True)
    cells.to_csv(ROOT / "research_guard_matrix.csv", index=False)
    build_yearly_matrix().to_csv(ROOT / "yearly_robustness_matrix.csv", index=False)
    families = aggregate_families(cells)
    families.to_csv(ROOT / "cost_robustness_matrix.csv", index=False)
    matched_cost10_deltas(cells).to_csv(ROOT / "matched_cost10_deltas.csv", index=False)
    eligible = families.loc[families.cost_family_complete & families.all_research_guards_pass]
    frontier = pareto_frontier(eligible)
    frontier.to_csv(ROOT / "pareto_finalists.csv", index=False)
    manifest = {
        "schema_version": 1,
        "task_id": "JOB4_5-RESEARCH-EXECUTION-ABSTRACTION-REOPEN-20260929",
        "execution_abstraction": RESEARCH_EXECUTION_ABSTRACTION,
        "fixed_v4": BASELINE,
        "cost_sensitivities_bps": list(RESEARCH_COST_BPS),
        "candidate_families_complete": families.loc[families.cost_family_complete, "candidate_id"].tolist(),
        "pareto_finalists": frontier.candidate_id.tolist(),
        "exact_intraday_capacity_hard_gate": False,
        "integer_or_board_lot_rounding": False,
        "production_execution_certified": False,
        "freeze_authorized": False,
        "uses_2026_outcomes": False,
    }
    (ROOT / "research_execution_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
