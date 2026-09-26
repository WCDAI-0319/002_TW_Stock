"""Bounded builders and summaries for the Job4 Final Integrated Model search.

Live candidate transformations use only signal-time fields.  Outcome columns
may remain attached for later diagnostics, but no builder reads them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


def _validate_dates(rows: pd.DataFrame) -> pd.DataFrame:
    output = rows.copy()
    for column in ("signal_date", "entry_date", "exit_date"):
        if column in output:
            output[column] = pd.to_datetime(output[column], errors="raise")
    if "signal_date" not in output or output.signal_date.max() > pd.Timestamp("2025-12-31"):
        raise ValueError("sealed 2026 input detected")
    return output


def _normalize_score(rows: pd.DataFrame) -> pd.DataFrame:
    output = rows.copy()
    score = pd.to_numeric(output.m_score, errors="raise")
    cap = pd.to_numeric(output.current_cap, errors="raise")
    if output.groupby("signal_date").current_cap.nunique().gt(1).any():
        raise ValueError("signal timestamp has more than one frozen G cap")
    denominator = score.groupby(output.signal_date).transform("sum")
    if denominator.le(0).any():
        raise ValueError("nonpositive signal-cohort score")
    output["allocation_fraction"] = cap * score / denominator
    output["sized_allocation_fraction"] = output.allocation_fraction
    return output


def reweight_existing_revenue_overlay(
    rows: pd.DataFrame, *, confirmed_multiplier: float, unconfirmed_multiplier: float
) -> pd.DataFrame:
    """Replace an existing revenue overlay without reading outcome fields."""
    required = {
        "signal_date", "current_cap", "m_score", "i_revenue_available",
        "i_revenue_confirmed", "revenue_priority_multiplier",
    }
    if missing := required.difference(rows.columns):
        raise ValueError(f"rows missing {sorted(missing)}")
    if confirmed_multiplier <= 0 or unconfirmed_multiplier <= 0:
        raise ValueError("revenue multipliers must be positive")
    output = _validate_dates(rows)
    prior = pd.to_numeric(output.revenue_priority_multiplier, errors="raise")
    if prior.le(0).any():
        raise ValueError("existing revenue multiplier must be positive")
    base_score = pd.to_numeric(output.m_score, errors="raise") / prior
    available = output.i_revenue_available.fillna(False).astype(bool)
    confirmed = output.i_revenue_confirmed.fillna(False).astype(bool)
    multiplier = pd.Series(1.0, index=output.index)
    multiplier.loc[confirmed] = confirmed_multiplier
    multiplier.loc[available & ~confirmed] = unconfirmed_multiplier
    output["revenue_priority_multiplier"] = multiplier
    output["m_score"] = base_score * multiplier
    output["allocation_candidate_id"] = "RET20_X_ALLOCATION_034_X_REVENUE"
    output["ret20_revenue_variant"] = (
        f"RET20_X_ALLOCATION_034_X_REVENUE__CONF_{confirmed_multiplier:.2f}"
        f"__UNCONF_{unconfirmed_multiplier:.2f}"
    )
    return _normalize_score(output)


def apply_global_select(rows: pd.DataFrame, *, cutoff: float) -> pd.DataFrame:
    """Apply one fixed signal-time ret20 eligibility threshold globally."""
    if not 0 < cutoff < 1:
        raise ValueError("cutoff must be in (0, 1)")
    output = _validate_dates(rows)
    percentile = pd.to_numeric(output.ret20_percentile, errors="raise")
    if (~percentile.between(0, 1)).any():
        raise ValueError("ret20 percentile must be in [0, 1]")
    output = output.loc[percentile.ge(cutoff)].copy()
    if output.empty:
        raise ValueError("global select removed all identities")
    output["select_candidate_id"] = f"GLOBAL_RET20_SELECT_{cutoff:.2f}"
    return _normalize_score(output)


def summarize_annual_robustness(
    frozen: pd.DataFrame, candidate: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return fixed-candidate annual effects and leave-one-year-out summaries."""
    required = {"year", "yearly_return"}
    for name, rows in (("frozen", frozen), ("candidate", candidate)):
        if missing := required.difference(rows.columns):
            raise ValueError(f"{name} rows missing {sorted(missing)}")
        if rows.year.duplicated().any():
            raise ValueError(f"{name} contains duplicate years")
    annual = frozen.loc[:, ["year", "yearly_return"]].merge(
        candidate.loc[:, ["year", "yearly_return"]],
        on="year",
        how="outer",
        validate="one_to_one",
        suffixes=("_frozen", "_candidate"),
        indicator=True,
    )
    if not annual._merge.eq("both").all():
        raise ValueError("frozen and candidate year sets differ")
    annual = annual.drop(columns="_merge").sort_values("year").reset_index(drop=True)
    annual["effect_vs_frozen_pp"] = 100.0 * (
        annual.yearly_return_candidate - annual.yearly_return_frozen
    )
    leave_one_out = pd.DataFrame(
        {
            "excluded_year": annual.year,
            "mean_effect_pp": [
                annual.loc[annual.year.ne(year), "effect_vs_frozen_pp"].mean()
                for year in annual.year
            ],
            "positive_years": [
                int(annual.loc[annual.year.ne(year), "effect_vs_frozen_pp"].gt(0).sum())
                for year in annual.year
            ],
        }
    )
    return annual, leave_one_out


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_candidate(rows: pd.DataFrame, output: Path, definition: dict[str, object], source: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    rows.to_csv(output, index=False, compression={"method": "gzip", "compresslevel": 1})
    manifest = {
        **definition,
        "source": str(source),
        "source_sha256": _digest(source),
        "candidate_sha256": _digest(output),
        "rows": len(rows),
        "uses_2026_outcomes": False,
        "status": "RESEARCH_ONLY_NOT_FROZEN",
    }
    output.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["revenue-neighbour", "global-select"])
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--confirmed-multiplier", type=float)
    parser.add_argument("--unconfirmed-multiplier", type=float)
    parser.add_argument("--cutoff", type=float)
    args = parser.parse_args()
    rows = pd.read_csv(args.source, dtype={"code": str}, low_memory=False)
    if args.mode == "revenue-neighbour":
        if args.confirmed_multiplier is None or args.unconfirmed_multiplier is None:
            parser.error("revenue-neighbour requires both multipliers")
        candidate = reweight_existing_revenue_overlay(
            rows,
            confirmed_multiplier=args.confirmed_multiplier,
            unconfirmed_multiplier=args.unconfirmed_multiplier,
        )
        definition = {
            "family": "ranking_x_allocation_x_revenue",
            "confirmed_multiplier": args.confirmed_multiplier,
            "unconfirmed_multiplier": args.unconfirmed_multiplier,
        }
    else:
        if args.cutoff is None:
            parser.error("global-select requires --cutoff")
        candidate = apply_global_select(rows, cutoff=args.cutoff)
        definition = {"family": "global_select", "ret20_cutoff": args.cutoff}
    write_candidate(candidate, args.output, definition, args.source)
    print(args.output)


if __name__ == "__main__":
    main()
