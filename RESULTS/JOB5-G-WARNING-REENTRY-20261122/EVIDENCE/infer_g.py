"""Rebuild the pinned G source clock and emit original and staged signal rows."""
from argparse import ArgumentParser
from dataclasses import fields, replace
from pathlib import Path
import json
import sys

import pandas as pd

from warning_signal import ROOT, digest, signals

sys.path.insert(0, str(ROOT))

from CODE.research import build_job4_corrective_g_closure as pinned
from CODE.research.job4_rotation_replay import G_PATH
from CODE.tw_g.engine import GEngineControls
from CODE.tw_g.materialize import materialize_foundation

FIRST_EVENT = "2026-11-02"
LAST_EVENT = "2026-11-20"
HIST_END = "2025-12-31"
SUPPLEMENT_COLUMNS = {"sensor_id", "source_id", "source_path_or_url", "series_id", "formula_id",
                      "vintage", "observation_date", "released_at", "available_at",
                      "valid_to", "lineage_kind", "raw_artifact_sha256", "raw_value", "value"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha_bytes_or_lf(path, expected):
    from hashlib import sha256
    data = path.read_bytes()
    return expected in (sha256(data).hexdigest(), sha256(data.replace(b"\r\n", b"\n")).hexdigest())


def load_fixed():
    lineage = pd.read_csv(ROOT / pinned.ROOT / "g_closure_lineage.csv", dtype=str)
    for row in lineage.itertuples(index=False):
        check(sha_bytes_or_lf(ROOT / row.path, row.sha256), f"source changed: {row.path}")
    lock = json.loads((ROOT / pinned.LOCK).read_text())
    table = pd.read_csv(ROOT / pinned.CONTROLS).set_index("candidate_id")
    default = GEngineControls()
    original = GEngineControls(**{f.name: type(getattr(default, f.name))(table.loc["LIGHT_SWITCH_015", f.name])
                                 for f in fields(default)})
    source = ROOT / pinned.INC
    risk = pd.read_csv(source / "sensor_risk_observations.csv", low_memory=False)
    dates = pd.read_csv(source / "daily_g_ledger_2017_2025.csv", usecols=["decision_date"])["decision_date"].tolist()
    certification = pd.read_csv(source / "sensor_source_certification_matrix.csv")
    weights = lock["selected_sensor_weights"]
    certification["sensor_weight"] = certification.sensor_id.map(weights).fillna(certification.sensor_weight)
    return dates, risk, certification, lock["selected_pool_budgets"], original, lineage


def authorized_extension(args, risk, certification, historical_dates):
    calendar = pd.read_csv(args.calendar, dtype=str)["date"].tolist()
    check(calendar == sorted(set(calendar)) and len(calendar) > 0, "calendar must be unique and increasing")
    check(calendar[0] > HIST_END and calendar[0].startswith("2026-01")
          and LAST_EVENT in calendar and FIRST_EVENT in calendar,
          "complete 2026 trading calendar through event required")
    extension = pd.read_csv(args.supplement, dtype=str, keep_default_na=False)
    check(set(extension.columns) == SUPPLEMENT_COLUMNS, "unexpected or missing supplement columns")
    required = set(SUPPLEMENT_COLUMNS) - {"raw_value", "value"}
    check(extension[list(required)].ne("").all().all(), "incomplete event-source provenance")
    check(extension["raw_artifact_sha256"].str.fullmatch("[0-9a-fA-F]{64}").all(), "invalid raw digest")
    check(extension["lineage_kind"].isin(("ORIGINAL", "FROZEN_REPLACEMENT", "PROXY")).all(), "invalid lineage classification")
    proxy = extension.loc[extension.lineage_kind.eq("PROXY")]
    extension = extension.loc[extension.lineage_kind.ne("PROXY")].copy()
    check(set(extension.sensor_id).issubset(set(certification.sensor_id)), "unregistered original slot")
    date_cols = ("released_at", "available_at", "valid_to")
    for column in date_cols:
        check(extension[column].str.contains(r"(?:Z|[+-]\d{2}:\d{2})$", regex=True, na=False).all(),
              f"time zone missing: {column}")
        extension[column] = pd.to_datetime(extension[column], utc=True, errors="raise")
    cutoff = pd.Timestamp(f"{LAST_EVENT}T09:00:00+08:00")
    last_history = pd.Timestamp(f"{HIST_END}T09:00:00+08:00")
    observed = pd.to_datetime(extension["observation_date"], errors="raise").dt.date
    check((extension["released_at"] <= extension["available_at"]).all()
          and (extension["available_at"] <= cutoff).all()
          and (extension["available_at"] > last_history).all()
          and (extension["valid_to"] >= extension["available_at"]).all()
          and (observed <= extension["available_at"].dt.tz_convert("Asia/Taipei").dt.date).all(),
          "publication/expiry order violation")
    check(not extension.duplicated(["sensor_id", "available_at"]).any(), "ambiguous original vintage")
    exact = certification.set_index("sensor_id")
    for row in extension.itertuples(index=False):
        expected = exact.loc[row.sensor_id]
        permitted_lineage = {"ORIGINAL":"ORIGINAL", "FROZEN_REPLACEMENT":"REDESIGN_JOB2"}
        check(expected["lineage_kind"] == permitted_lineage[row.lineage_kind]
              and (row.series_id, row.source_id, row.formula_id) ==
              (expected["actual_series_id"], expected["actual_source_id"], expected["formula_id"]),
              f"original slot source or formula mismatch: {row.sensor_id}")
    value = pd.to_numeric(extension["value"].replace("", None), errors="raise")
    check(value.dropna().between(0, 100).all(), "invalid risk percentile")
    extension["value"] = value
    # Old observations without expiry are valid for historical parity only.
    carried = risk.copy()
    historical_expiry = pd.to_datetime(carried["valid_to"], utc=True, errors="coerce")
    carried["valid_to"] = historical_expiry.fillna(last_history).clip(upper=last_history)
    combined = pd.concat([carried, extension], ignore_index=True)
    return historical_dates + [d for d in calendar if d <= LAST_EVENT], combined, calendar, proxy


def event_clock(output, args):
    date_map = output.set_index("decision")
    first = date_map.loc[FIRST_EVENT]
    last = date_map.loc[LAST_EVENT]
    previous = output["candidate_factor"].shift(1)
    during = output["decision"].between(FIRST_EVENT, LAST_EVENT)
    early = output.loc[during & output["phase"].eq("EARLY_WARNING")
                       & output["candidate_cap"].lt(output["original_overlay_cap"])]
    fields = ["decision", "next_exchange_open_date", "candidate_factor", "native_cap"]
    started = early[fields].head(1).to_dict("records")
    refills = output.loc[during & output["candidate_factor"].gt(previous)
                         & output["native_cap"].gt(0), fields].to_dict("records")
    pending = pd.isna(last["native_cap"]) or last["native_cap"] == 0 or last["candidate_factor"] < 1
    result = dict(first_early_warning=started[0] if started else None,
                  warning_missing_days=int(output.loc[during, "warning"].isna().sum()),
                  first_day_restricted_or_unknown=bool(pd.isna(first["native_cap"])
                      or first["native_cap"] == 0 or first["candidate_factor"] < 1),
                  refill_open_candidates=refills, refill_unresolved_at_cutoff=bool(pending),
                  instrument_executable_open="UNKNOWN",
                  note="Exchange open hints are not observed fills.")
    (args.out / "event-clock.json").write_text(json.dumps(result, indent=2, allow_nan=False,
        default=lambda value: value.item()) + "\n", encoding="utf-8", newline="\n")


def run(args):
    dates, risk, cert, budgets, original, lineage = load_fixed()
    proxy = pd.DataFrame()
    calendar = dates
    if args.mode == "event":
        check(args.supplement is not None and args.calendar is not None,
              "event mode requires an explicit independent supplement and calendar")
        check(args.out.resolve().is_relative_to((ROOT / "DATA/local").resolve()),
              "event result must remain outside historical acceptance artifacts")
        dates, risk, calendar, proxy = authorized_extension(args, risk, cert, dates)
    else:
        check(args.supplement is None and args.calendar is None, "historical mode cannot read an event input")
    active = replace(original, yellow_velocity=75.0)
    frames = {}
    for label, control in (("frozen_015", original), ("native_75", active)):
        frames[label] = materialize_foundation(
            decision_dates=dates, fred_l1=pd.DataFrame(), additional_risks=risk,
            certification=cert, output_dir=args.out,
            source_hashes={"incumbent_source_manifest": digest(ROOT / pinned.INC / "source_manifest.json")},
            source_evidence_verified=True, pool_budgets=budgets, engine_controls=control,
            write_artifacts=False)["daily_g_ledger_frame"]
    schedules = pd.DataFrame(signals(frames["native_75"].to_dict("records")))
    output = schedules.merge(
        frames["frozen_015"][["decision_date", "g_state", "current_cap"]],
        left_on="decision", right_on="decision_date", validate="one_to_one", suffixes=("", "_015"))
    output = output.merge(frames["native_75"], left_on="decision", right_on="decision_date",
                          suffixes=("", "_75"), validate="one_to_one")
    output["next_exchange_open_date"] = output["decision"].map(dict(zip(calendar, calendar[1:])))
    parity, archived_velocity = {}, {}
    for label, reference in (
        ("frozen_015", ROOT / pinned.INC / "daily_g_ledger_2017_2025.csv"),
        ("native_75", ROOT / G_PATH),
    ):
        actual = frames[label].loc[frames[label].decision_date.le(HIST_END)].reset_index(drop=True)
        expected = pd.read_csv(reference)
        fields_to_check = [f"{pool}_{metric}" for pool in (f"p{i}" for i in range(1, 8))
                           for metric in ("risk", "velocity_percentile", "valid_weight_coverage")]
        actual["g_state"] = actual["g_state"].fillna("NA")
        expected["g_state"] = expected["g_state"].fillna("NA")
        base_fields = [k for k in fields_to_check if "velocity_percentile" not in k]
        pd.testing.assert_frame_equal(actual[["decision_date", "g_state", "current_cap", *base_fields]],
                                      expected[["decision_date", "g_state", "current_cap", *base_fields]],
                                      check_dtype=False, check_exact=False, rtol=1e-10, atol=1e-10)
        for field in (k for k in fields_to_check if "velocity_percentile" in k):
            check(actual[field].isna().equals(expected[field].isna()), f"velocity coverage mismatch {field}")
            gap = (actual[field] - expected[field]).abs().dropna()
            archived_velocity[f"{label}/{field}"] = dict(changed=int(gap.gt(1e-9).sum()),
                max_abs=float(gap.max()) if len(gap) else None)
            if label == "native_75":
                check(not gap.gt(1e-9).any(), f"native velocity mismatch {field}")
        if label == "native_75":
            archived = pd.DataFrame(signals(expected.to_dict("records")))
            materialized = schedules.loc[schedules.decision.le(HIST_END)].reset_index(drop=True)
            pd.testing.assert_frame_equal(archived, materialized, check_exact=False, rtol=1e-10, atol=1e-10)
        parity[label] = len(actual)
    if args.mode == "event":
        output["next_exchange_open_date"] = output["next_exchange_open_date"].astype(object)
        output.loc[output["next_exchange_open_date"].isna(), "next_exchange_open_date"] = None
        event_clock(output, args)
        output = output.loc[output["decision"].between(FIRST_EVENT, LAST_EVENT)].copy()
        if len(proxy):
            proxy.to_csv(args.out / "proxy-not-admitted.csv", index=False)
    output.to_csv(args.out / "g-signals.csv", index=False, lineterminator="\n")
    result = {"mode": args.mode, "rows": len(output), "historical_parity": parity,
              "archived_velocity_differences": archived_velocity, "separate_proxy_rows": len(proxy),
              "historical_input_pins": dict(zip(lineage["path"], lineage["sha256"]))}
    (args.out / "inference-check.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n",
                                                  encoding="utf-8", newline="\n")
    print(json.dumps({"mode": args.mode, "rows": len(output), "historical_parity": parity,
                      "separate_proxy_rows": len(proxy)}), flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("historical", "event"))
    parser.add_argument("--supplement", type=Path)
    parser.add_argument("--calendar", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args())
