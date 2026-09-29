"""Select one terminal, source-pinned W1 replay per planned candidate."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path("DATA/derived/job45_dsm_reopen_20260929")


def main() -> None:
    raw = pd.read_csv(ROOT / "w1_guard_raw.csv").fillna("")
    catalog = pd.read_csv(ROOT / "w1_repair_candidate_catalog.csv")
    planned = set(catalog.candidate_id)
    if set(raw.candidate_id) != planned:
        raise SystemExit(f"candidate mismatch: missing={planned-set(raw.candidate_id)}, extra={set(raw.candidate_id)-planned}")
    terminal = []
    excluded = []
    reference = json.loads((ROOT / "w1_verified/replays/DSM_K1_CAPFIRST_V2/candidate_input_fingerprint.json").read_text(encoding="utf-8"))
    pinned = ("source_candidate_pin_sha256", "scored_frame_sha256", "engine_sha256",
              "runner_replay_semantics_sha256", "fixed_target_candidate_id",
              "strict_total_action_budget", "transaction_cost_bps", "uses_2026_outcomes")
    for cid in sorted(planned):
        group = raw.loc[raw.candidate_id.eq(cid)]
        complete = group.loc[group.status.eq("COMPLETE") & group.guard_pass.astype(str).eq("True")]
        rejected = group.loc[group.status.astype(str).str.contains("REJECT")]
        chosen = complete if not complete.empty else rejected
        if len(chosen) != 1:
            raise SystemExit(f"{cid}: expected one verified terminal row, got {len(chosen)}; {group.status.tolist()}")
        selected = chosen.iloc[0]
        if (str(selected.engine_sha_current) != "True" or
                str(selected.source_pin_present) != "True" or
                str(selected.fixed_v4_candidate) != "TIER_I_X_TIER__REPEAT_DIMINISHING_050_025_SIGNAL_PIT" or
                float(selected.cost_bps) != 10.0 or
                int(selected.strict_total_action_budget) != 10 or
                str(selected.uses_2026_outcomes) != "False"):
            raise SystemExit(f"{cid}: source, cost, action or 2026 guard drift")
        identity_path = Path(str(selected.replay_root)) / "replays" / cid / "candidate_input_fingerprint.json"
        identity = json.loads(identity_path.read_text(encoding="utf-8"))
        if any(identity.get(key) != reference.get(key) for key in pinned):
            raise SystemExit(f"{cid}: shared source/replay semantics fingerprint drift")
        terminal.append(chosen.iloc[0])
        for record in group.loc[~group.index.isin(chosen.index)].to_dict("records"):
            excluded.append({"candidate_id": cid, "status": record["status"],
                             "replay_root": record["replay_root"],
                             "reason": "DUPLICATE_PARTIAL_OR_SUPERSEDED_REPLAY; NOT_RANKED"})
    out = pd.DataFrame(terminal)
    out.to_csv(ROOT / "w1_repair_guard_matrix.csv", index=False)
    (ROOT / "w1_duplicate_partial_dispositions.json").write_text(
        json.dumps({"schema_version": 1, "excluded": excluded}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
