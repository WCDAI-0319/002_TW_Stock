"""Close the W2 v1 replay matrix without treating interrupted duplicates as candidates."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, default=ROOT / "w2_candidate_catalog.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "w2_research_guard_matrix.csv")
    parser.add_argument("--excluded", type=Path, default=ROOT / "w2_partial_replay_dispositions.json")
    args = parser.parse_args()

    raw = pd.read_csv(args.raw).fillna("")
    catalog = pd.read_csv(args.catalog).fillna("")
    ids = set(catalog.candidate_id)
    if len(catalog) != 14 or len(ids) != 14:
        raise SystemExit("Expected exactly 14 unique W2 v1 candidates")
    if set(raw.candidate_id) != ids:
        raise SystemExit(f"Raw replay coverage mismatch: {sorted(ids ^ set(raw.candidate_id))}")
    chosen, excluded = [], []
    for cid in sorted(ids):
        rows = raw.loc[raw.candidate_id.eq(cid)]
        complete = rows.loc[rows.status.eq("COMPLETE") & rows.guard_pass.astype(str).eq("True")]
        if len(complete) != 1:
            raise SystemExit(f"Need one guard-passing complete replay for {cid}; found {len(complete)}")
        selected = complete.iloc[0]
        chosen.append(selected.to_dict())
        for _, row in rows.drop(complete.index).iterrows():
            if row.status != "RUNNING_OR_PARTIAL":
                raise SystemExit(f"Unexpected extra terminal replay for {cid}: {row.status}")
            excluded.append({"candidate_id": cid, "replay_root": row.replay_root,
                             "status": row.status, "reason": "INTERRUPTED_DUPLICATE_NOT_RANKED"})
    pd.DataFrame(chosen).to_csv(args.output, index=False)
    args.excluded.write_text(json.dumps({"schema_version": 1, "excluded": excluded}, indent=2) + "\n",
                             encoding="utf-8")
    print(f"W2 guard closure: {len(chosen)} complete; {len(excluded)} duplicate partials excluded")


if __name__ == "__main__":
    main()
