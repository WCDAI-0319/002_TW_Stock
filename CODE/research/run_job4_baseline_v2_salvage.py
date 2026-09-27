"""Bounded, Jev-ordered compatibility projections on the fixed Baseline V2."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.research import run_job4_corrective_research as inherited
from CODE.research.run_job3_loser_dilution_three_stage import make_scores
from CODE.research.run_job4_baseline_v2_yellow75 import ROOT, PRIOR, TASK, geometric

BASELINE = PRIOR / "replays/ROBUST_SELECT110_SEL070/yearly_metrics.csv"
TRANSFORMS = {
    "ROBUST_FMB_MIDDLE130": "MIDDLE130",
    "RET20_TILT150__GLOBAL": "RET20_GLOBAL",
    "RET20_TILT150__GREEN": "RET20_GREEN",
}
OUTPUT_NAMES = {
    "MIDDLE130": "SALVAGE_MIDDLE130",
    "RET20_GLOBAL": "SALVAGE_RET20_GLOBAL",
    "RET20_GREEN": "SALVAGE_RET20_GREEN",
}


def transformed(base, fmb, g, transforms):
    if "RET20_GLOBAL" in transforms and "RET20_GREEN" in transforms:
        raise ValueError("REDUNDANT_RET20_SCOPE_COMBINATION")
    rows = (make_scores(fmb, front_factor=.5, middle_power=1.3, candidate_id="MIDDLE130")
            if "MIDDLE130" in transforms else fmb.copy())
    pct = pd.to_numeric(base.ret20_percentile)
    if any(name.startswith("RET20_") for name in transforms):
        tilt = ((1+1.5*(pct-.5))/(1+pct-.5))**1.2
        mask = (pd.Series(True, index=rows.index) if "RET20_GLOBAL" in transforms else
                base.signal_date.map(g.set_index("decision_date").g_state).eq("GREEN"))
        rows.loc[mask, "m_score"] *= tilt.loc[mask]
    return rows.loc[pct.ge(.70)].copy()


def _load():
    base, fmb, original, current, labels, markets = inherited.load_inputs()
    yellow = pd.read_csv(PRIOR / "g_closure/FALSE_BRAKE_YELLOW75/daily_g_ledger.csv")
    yellow["decision_date"] = pd.to_datetime(yellow.decision_date)
    yellow["current_cap"] = yellow.current_cap.fillna(0.)
    inherited.ROOT = ROOT
    return base, fmb, original, current, yellow, labels, markets


def _replay(name, base, fmb, original, g, labels, markets, transforms):
    rows = transformed(base, fmb, g, transforms)
    return inherited.replay(name, rows, g, markets, original, labels,
                            diagnostics=True, ceiling=.01,
                            ceiling_states={"YELLOW", "ORANGE"})


def project():
    triage = json.loads((ROOT / "jev_salvage_triage.json").read_text())
    inventory = pd.read_csv(ROOT / "legacy_candidate_salvage_registry.csv")
    expected = set(inventory.loc[inventory.projection_required.eq(True), "candidate_or_path_id"])
    order = triage["projection_order"]
    if set(order) != expected or len(order) != len(expected):
        raise ValueError("SALVAGE_TRIAGE_ORDER_INCOMPLETE")
    base, fmb, original, current, yellow, labels, markets = _load()
    for previous_id in order:
        transform = TRANSFORMS[previous_id]
        _replay(OUTPUT_NAMES[transform] + "_CURRENT_G", base, fmb, original,
                current, labels, markets, {transform})
    summarize()


def summarize():
    baseline = pd.read_csv(BASELINE).set_index("year").loc[2018:2025]
    inventory = pd.read_csv(ROOT / "legacy_candidate_salvage_registry.csv")
    active = inventory[(inventory.record_kind == "MEASURED_LEGACY_CANDIDATE") &
                       inventory.classification.eq("ACTIVE_SALVAGE_CANDIDATE")]
    results = []
    for row in active.itertuples(index=False):
        is_projection = bool(row.projection_required)
        path = (ROOT / "replays" / (OUTPUT_NAMES[TRANSFORMS[row.candidate_or_path_id]] + "_CURRENT_G") /
                "yearly_metrics.csv") if is_projection else PRIOR / "replays" / row.candidate_or_path_id / "yearly_metrics.csv"
        y = pd.read_csv(path).set_index("year").loc[2018:2025]
        if y.index.tolist() != list(range(2018, 2026)) or not y.all_open_cap_invariants_pass.astype(str).eq("True").all():
            raise ValueError("INCOMPLETE_OR_INVALID_SALVAGE " + row.candidate_or_path_id)
        delta = y.yearly_return - baseline.yearly_return
        strongest_gain = int(delta.idxmax())
        ex = y.drop(strongest_gain); bex = baseline.drop(strongest_gain)
        results.append({"legacy_candidate_id": row.candidate_or_path_id,
                        "current_candidate_id": y.candidate_id.iloc[0],
                        "compatibility": row.compatibility,
                        "evidence_status": "NEW_EXACT_BASELINE_V2_PROJECTION" if is_projection else "INHERITED_EXACT_CORRECTED_CARRIER_ALTERNATIVE",
                        "projection_on_baseline_v2": is_projection,
                        "geometric_return": geometric(y.yearly_return),
                        "geometric_baseline_v2": geometric(baseline.yearly_return),
                        "geometric_increment": geometric(y.yearly_return)-geometric(baseline.yearly_return),
                        "geometric_increment_ex_largest_gain_year": float(np.expm1(np.log1p(ex.yearly_return).mean())-
                                                                          np.expm1(np.log1p(bex.yearly_return).mean())),
                        "largest_gain_year": strongest_gain,
                        "arithmetic_mean_return": float(y.yearly_return.mean()),
                        "arithmetic_increment": float(delta.mean()),
                        "increment2019": float(delta.loc[2019]), "increment2024": float(delta.loc[2024]),
                        "increment2025": float(delta.loc[2025]),
                        "return2022": float(y.loc[2022, "yearly_return"]),
                        "mdd2022": float(y.loc[2022, "mdd"]),
                        "worst_annual_mdd": float(y.mdd.min()),
                        "mean_utilization": float(y.mean_gross_utilization.mean()),
                        "mean_turnover_notional": float(y.turnover_notional.mean()),
                        "mean_0050_excess": float(y.formal_0050_excess.mean()),
                        "source_annual": path.as_posix(),
                        "source_sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    table = pd.DataFrame(results).sort_values("geometric_increment", ascending=False)
    table.to_csv(ROOT / "salvage_candidate_long_horizon_comparison.csv", index=False)
    print(table[["legacy_candidate_id", "projection_on_baseline_v2", "geometric_increment",
                 "geometric_increment_ex_largest_gain_year", "mdd2022"]].to_string(index=False), flush=True)
    return table


def composite(survivors):
    if not survivors or len(survivors) > 2 or len(set(survivors)) != len(survivors):
        raise ValueError("ONE_OR_TWO_DISTINCT_SURVIVORS_REQUIRED")
    if not set(survivors) <= set(OUTPUT_NAMES):
        raise ValueError("UNPROJECTED_SURVIVOR")
    if "RET20_GLOBAL" in survivors and "RET20_GREEN" in survivors:
        raise ValueError("REDUNDANT_SCOPE_COMPOSITE")
    comparison = pd.read_csv(ROOT / "salvage_candidate_long_horizon_comparison.csv")
    for survivor in survivors:
        row = comparison.set_index("legacy_candidate_id").loc[next(k for k,v in TRANSFORMS.items() if v == survivor)]
        if row.geometric_increment <= 0 or row.geometric_increment_ex_largest_gain_year <= 0:
            raise ValueError("NO_DURABLE_GEOMETRIC_SURVIVOR " + survivor)
    base, fmb, original, current, yellow, labels, markets = _load()
    for survivor in survivors:
        _replay(OUTPUT_NAMES[survivor] + "_YELLOW75_G", base, fmb, original, yellow, labels, markets, {survivor})
    if len(survivors) == 2:
        for label, g in (("CURRENT_G", current), ("YELLOW75_G", yellow)):
            _replay("SALVAGE_COMPOSITE_" + "_".join(survivors) + "_" + label,
                    base, fmb, original, g, labels, markets, set(survivors))
    ablate(survivors)


def ablate(survivors):
    from itertools import product
    from CODE.research.job4_factorial_accounting import decompose
    survivors = list(survivors)
    if not 1 <= len(survivors) <= 2:
        raise ValueError("INVALID_COMPOSITE_DIMENSION")
    mapping = {}
    for mask in product((0, 1), repeat=len(survivors)+1):
        subset = [s for s, bit in zip(survivors, mask[:-1]) if bit]
        gtag = "YELLOW75_G" if mask[-1] else "CURRENT_G"
        if not subset:
            name = "BASELINE_V2_YELLOW75_G" if mask[-1] else "ROBUST_SELECT110_SEL070"
            path = ((ROOT / "replays/BASELINE_V2_YELLOW75_G/yearly_metrics.csv") if mask[-1] else BASELINE)
        elif len(subset) == 1:
            name = OUTPUT_NAMES[subset[0]] + "_" + gtag
            path = ROOT / "replays" / name / "yearly_metrics.csv"
        else:
            name = "SALVAGE_COMPOSITE_" + "_".join(subset) + "_" + gtag
            path = ROOT / "replays" / name / "yearly_metrics.csv"
        mapping[mask] = (name, path)
    annual = {mask: pd.read_csv(path).set_index("year").loc[2018:2025]
              for mask, (_, path) in mapping.items()}
    records = []
    for year in range(2018, 2026):
        cells = {mask: float(frame.loc[year, "yearly_return"]) for mask, frame in annual.items()}
        effects = decompose(cells)
        for mask, value in effects.items():
            records.append({"year": year, "factor_axes": "+".join(survivors + ["YELLOW75_G"]),
                            "mask": "".join(map(str, mask)), "order": sum(mask), "effect": value,
                            "effect_pp": value*100,
                            "full_stack_increment": cells[(1,)*len(mask)]-cells[(0,)*len(mask)],
                            "cell_candidate_id": mapping[mask][0],
                            "accounting": "Exact same-engine cube; no inherited or differently based gains summed."})
    pd.DataFrame(records).to_csv(ROOT / "salvage_composite_ablation.csv", index=False)
    cell_summary = [{"mask": "".join(map(str, mask)), "candidate_id": mapping[mask][0],
                     "geometric_return": geometric(frame.yearly_return),
                     "arithmetic_mean_return": float(frame.yearly_return.mean()),
                     "return2022": float(frame.loc[2022, "yearly_return"]),
                     "mdd2022": float(frame.loc[2022, "mdd"]),
                     "worst_mdd": float(frame.mdd.min()),
                     "annual_sha256": hashlib.sha256(mapping[mask][1].read_bytes()).hexdigest()}
                    for mask, frame in annual.items()]
    pd.DataFrame(cell_summary).to_csv(ROOT / "salvage_composite_cell_summary.csv", index=False)
    (ROOT / "salvage_composite_design.json").write_text(json.dumps({"task_id": TASK,
        "survivors": survivors, "cell_count": len(mapping), "fixed_years": list(range(2018, 2026)),
        "factor_axes": survivors + ["YELLOW75_G"],
        "basis": "Same corrected engine, matched 2018-2025 yearly-reset cohort; exact finite cube."}, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("project", "summarize", "composite", "ablate"))
    parser.add_argument("--survivors", nargs="*", default=[])
    args = parser.parse_args()
    {"project": project, "summarize": summarize,
     "composite": lambda: composite(args.survivors),
     "ablate": lambda: ablate(args.survivors)}[args.stage]()
