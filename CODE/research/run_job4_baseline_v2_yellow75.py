"""One matched Current/Yellow75 x FMB/BaselineV2 research interaction."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job4_corrective_research as inherited


TASK = "JOB4-BASELINE-V2-YELLOW75-INTERACTION-20260928"
ROOT = Path("DATA/derived/job4_baseline_v2_yellow75_interaction_20260928")
PRIOR = Path("DATA/derived/job4_corrective_gcond_jev_20260927")
CELL_IDS = {
    "A": "FMB_CURRENT_G",
    "B": "FMB_YELLOW75_G",
    "C": "BASELINE_V2_CURRENT_G",
    "D": "BASELINE_V2_YELLOW75_G",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def geometric(annual_returns) -> float:
    values = np.asarray(annual_returns, dtype=float)
    if len(values) != 8 or not np.isfinite(values).all() or (values <= -1).any():
        raise ValueError("INVALID_FIXED_2018_2025_RETURN_VECTOR")
    return float(np.expm1(np.log1p(values).mean()))


def _annual(path: Path, expected_name: str) -> pd.DataFrame:
    frame = pd.read_csv(path)
    if len(frame) != 9 or frame.year.tolist() != list(range(2017, 2026)):
        raise ValueError("INVALID_ANNUAL_COHORT " + str(path))
    if frame.candidate_id.nunique() != 1 or frame.candidate_id.iloc[0] != expected_name:
        raise ValueError("WRONG_CANDIDATE_ID " + str(path))
    if not frame.all_open_cap_invariants_pass.astype(str).eq("True").all():
        raise ValueError("CAP_INVARIANT_FAILURE " + str(path))
    if not np.isfinite(frame.code_pnl_reconciliation_ntd).all():
        raise ValueError("PNL_RECONCILIATION_NONFINITE " + str(path))
    return frame


def replay_interaction() -> None:
    base, fmb, original, current, labels, markets = inherited.load_inputs()
    yellow = pd.read_csv(PRIOR / "g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv")
    yellow["decision_date"] = pd.to_datetime(yellow.decision_date)
    yellow["current_cap"] = yellow.current_cap.fillna(0.)
    select = fmb.loc[pd.to_numeric(base.ret20_percentile).ge(.70)].copy()
    pin = json.loads((PRIOR / "replays/ROBUST_SELECT110_SEL070/corrective_input_fingerprint.json").read_text())
    if inherited.frame_hash(select) != pin["scored_frame_sha256"]:
        raise ValueError("BASELINE_V2_INPUT_DRIFT")
    if inherited.frame_hash(current) != pin["g_frame_sha256"]:
        raise ValueError("CURRENT_G_INPUT_DRIFT")
    if inherited.immutable_source_hashes() != pin["source_hashes"]:
        raise ValueError("INHERITED_SOURCE_DRIFT")
    ROOT.mkdir(parents=True, exist_ok=True)
    (ROOT / "inherited_cell_verification.json").write_text(json.dumps({
        "task_id": TASK, "status": "PASS", "baseline_v2_scored_frame_sha256": pin["scored_frame_sha256"],
        "current_g_frame_sha256": pin["g_frame_sha256"],
        "yellow75_g_frame_sha256": inherited.frame_hash(yellow),
        "source_hashes": pin["source_hashes"],
        "inherited_c_annual": (PRIOR / "replays/ROBUST_SELECT110_SEL070/yearly_metrics.csv").as_posix(),
        "inherited_c_annual_raw_sha256": digest(PRIOR / "replays/ROBUST_SELECT110_SEL070/yearly_metrics.csv"),
        "yellow75_ledger": (PRIOR / "g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv").as_posix(),
        "yellow75_ledger_raw_sha256": digest(PRIOR / "g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv"),
    }, indent=2) + "\n")
    inherited.ROOT = ROOT
    for name, rows, g, ceiling in (
        (CELL_IDS["A"], fmb, current, None),
        (CELL_IDS["B"], fmb, yellow, None),
        (CELL_IDS["D"], select, yellow, .01),
    ):
        inherited.replay(name, rows, g, markets, original, labels,
                         diagnostics=True, ceiling=ceiling,
                         ceiling_states={"YELLOW", "ORANGE"} if ceiling else None)
    analyze_interaction()


def analyze_interaction() -> dict:
    cells = {}
    for key, name in CELL_IDS.items():
        path = (PRIOR / "replays/ROBUST_SELECT110_SEL070/yearly_metrics.csv" if key == "C"
                else ROOT / "replays" / name / "yearly_metrics.csv")
        cells[key] = _annual(path, "ROBUST_SELECT110_SEL070" if key == "C" else name).set_index("year")
    c = cells["C"]
    inherited_fmb = _annual(PRIOR / "replays/G_CLOSURE__CURRENT_REBUILT/yearly_metrics.csv",
                            "G_CLOSURE__CURRENT_REBUILT").set_index("year")
    for field in ("yearly_return", "mdd", "mean_effective_holdings", "turnover_notional"):
        np.testing.assert_allclose(cells["A"][field], inherited_fmb[field], atol=1e-8, rtol=1e-9,
                                   equal_nan=True, err_msg="FMB_CURRENT_NOOP_" + field)
    years = list(range(2018, 2026))
    rows = []
    for y in years:
        row = {"year": y}
        for key in CELL_IDS:
            for field in ("yearly_return", "formal_0050_excess", "mdd", "mean_gross_utilization",
                          "mean_idle_cash", "top_decile_capital_day_share", "mean_effective_holdings",
                          "turnover_notional"):
                row[key + "_" + field] = float(cells[key].loc[y, field])
        row["strategy_effect_current"] = row["C_yearly_return"] - row["A_yearly_return"]
        row["strategy_effect_yellow75"] = row["D_yearly_return"] - row["B_yearly_return"]
        row["g_effect_fmb"] = row["B_yearly_return"] - row["A_yearly_return"]
        row["g_effect_baseline_v2"] = row["D_yearly_return"] - row["C_yearly_return"]
        row["pair_interaction"] = row["g_effect_baseline_v2"] - row["g_effect_fmb"]
        rows.append(row)
    annual = pd.DataFrame(rows)
    if not np.allclose(annual.strategy_effect_yellow75 - annual.strategy_effect_current,
                       annual.pair_interaction, atol=1e-12):
        raise ValueError("INTERACTION_IDENTITY_FAILURE")
    annual.to_csv(ROOT / "yellow75_baseline_v2_interaction_annual.csv", index=False)
    summary = []
    for key, name in CELL_IDS.items():
        y = cells[key].loc[years]
        summary.append({"cell": key, "candidate_id": name,
                        "annual_vector_basis": "2018-2025 invested-year YEARLY_RESET, eight equal-weight observations",
                        "arithmetic_mean_return": float(y.yearly_return.mean()),
                        "geometric_mean_return": geometric(y.yearly_return),
                        "geometric_definition": "exp(mean(log(1+annual_return_2018_to_2025)))-1",
                        "mean_0050_excess": float(y.formal_0050_excess.mean()),
                        "return2022": float(y.loc[2022, "yearly_return"]),
                        "mdd2022": float(y.loc[2022, "mdd"]),
                        "worst_annual_mdd": float(y.mdd.min()),
                        "mean_utilization": float(y.mean_gross_utilization.mean()),
                        "mean_idle_cash": float(y.mean_idle_cash.mean()),
                        "mean_leader_capital_day_share": float(y.top_decile_capital_day_share.mean()),
                        "mean_effective_holdings": float(y.mean_effective_holdings.mean()),
                        "mean_turnover_notional": float(y.turnover_notional.mean()),
                        "strongest_year": int(y.yearly_return.idxmax()),
                        "geometric_ex_strongest_year": geometric_excluded(y.yearly_return, int(y.yearly_return.idxmax())),
                        "all_cap_invariants_pass": True})
    pd.DataFrame(summary).to_csv(ROOT / "yellow75_baseline_v2_interaction_summary.csv", index=False)
    result = {"task_id": TASK, "status": "MEASURED", "fixed_years": years,
              "annual_return_unit": "fraction", "geometric_year_basis": "diagnostic chained-equivalent from yearly resets, not a continuous funded NAV",
              "strategy_mean_effect_current": float(annual.strategy_effect_current.mean()),
              "g_mean_effect_fmb": float(annual.g_effect_fmb.mean()),
              "g_mean_effect_baseline_v2": float(annual.g_effect_baseline_v2.mean()),
              "pair_mean_interaction": float(annual.pair_interaction.mean()),
              "g_geometric_effect_fmb": summary[1]["geometric_mean_return"] - summary[0]["geometric_mean_return"],
              "g_geometric_effect_baseline_v2": summary[3]["geometric_mean_return"] - summary[2]["geometric_mean_return"],
              "source_cells": {key: {"candidate_id": name,
                                     "annual_raw_sha256": digest(PRIOR / "replays/ROBUST_SELECT110_SEL070/yearly_metrics.csv" if key == "C"
                                                               else ROOT / "replays" / name / "yearly_metrics.csv")}
                               for key, name in CELL_IDS.items()}}
    (ROOT / "interaction_decision_metrics.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({key: result[key] for key in ("strategy_mean_effect_current", "g_mean_effect_fmb",
                                                      "g_mean_effect_baseline_v2", "pair_mean_interaction",
                                                      "g_geometric_effect_baseline_v2")}, indent=2), flush=True)
    return result


def geometric_excluded(annual_returns: pd.Series, excluded_year: int) -> float:
    values = annual_returns.drop(excluded_year).to_numpy(dtype=float)
    if len(values) != 7 or (values <= -1).any():
        raise ValueError("INVALID_EXCLUSION_VECTOR")
    return float(np.expm1(np.log1p(values).mean()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("replay", "analyze"))
    stage = parser.parse_args().stage
    replay_interaction() if stage == "replay" else analyze_interaction()
