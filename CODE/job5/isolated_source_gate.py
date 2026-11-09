"""Reproduce source and date eligibility evidence without loading outcome files."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from CODE.monster50.run_job76r_d20_refinement import OUT as M50, _candidates
from CODE.rapid20.pit_sources import FEATURE_COLUMNS, frozen_threshold_table, generate_frozen_candidates
from CODE.rapid20.proxy_features import build_proxy_feature_rows
from CODE.rapid20.run_job77r_select_entry import OUTPUT_DIR as R20, REFINEMENT_GRID, _select_config


ROOT = Path(__file__).resolve().parents[2]
TASK = ROOT / "RESULTS/JOB5-J50-ISOLATED-RESEARCH-CONTROLS-20261109"
PRE = TASK / "EVIDENCE/preregistered-contract.json"
PRE_SHA = "867cac04132b4881d8894b4e3c921b75bb4f03249c0dd728739ac72f808acb83"
M_SELECT = ("B_PARENT_REFERENCE", "B_SOFT_W0.5_S3.50")
R_SELECT = ("D93_8_PARENT_UNCAPPED", "REFINE_S_R0.450_V2.500_D36_ON",
            "REFINE_W_V2.100_R0.750_D36_ON")
CORRECTED = "REFINE_W_V2.100_R0.850_D36_ON"
KEY = ["date", "code"]
EXTRA = ("label", "future_return", "accepted_trade", "later_execution",
         "censor_flag", "future_right", "future_outcome")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def exact_pin(path, expected):
    if digest(path) == expected:
        return True
    # Git's Windows checkout may change line endings; compare exact declared
    # bytes after that normalization only for the pinned text formats.
    if path.suffix not in {".csv", ".json", ".md", ".py", ".yaml"}:
        return False
    lf = path.read_bytes().replace(b"\r\n", b"\n")
    return any(hashlib.sha256(raw).hexdigest() == expected
               for raw in (lf, lf.replace(b"\n", b"\r\n")))


def check(ok, message):
    if not ok:
        raise ValueError(message)


def keys(frame):
    check(not frame.duplicated(KEY).any(), "duplicate date/code")
    return set(frame[KEY].itertuples(index=False, name=None))


def add_untrusted(frame):
    return frame.assign(**{col: (i + 1) * np.arange(len(frame)) for i, col in enumerate(EXTRA)})


def common_rank(rows):
    """Prospective cross-lane rank; it is not the historical native score."""
    keys_ = ["date", "code", "lane", "tier"]
    check(not rows.duplicated(keys_).any(), "duplicate lane/tier rank member")
    result = rows[keys_ + ["ret20"]].copy()
    result["ret20"] = result["ret20"].where(np.isfinite(result["ret20"]))
    result["rank"] = result.groupby("date")["ret20"].rank(pct=True, method="average")
    result["select"] = result["rank"].ge(.75)
    return result


def monster_witness():
    dates = pd.bdate_range("2017-01-03", periods=254)
    fixtures = pd.DataFrame([dict(date=d, code=code, industry_code=ind, industry_rs20=1.,
                                   stock_vs_ind20=1., ret60=1., ret20=1., vol20=1., vol5_20=1.)
                             for d in dates for code, ind in [("1111", "A"), ("2222", "B")]])
    baseline = _candidates(fixtures)[0]
    modified = add_untrusted(fixtures)
    pd.testing.assert_frame_equal(_candidates(modified.sample(frac=1, random_state=17))[0], baseline)
    modified.loc[modified.date.eq(dates[-1]), ["ret60", "stock_vs_ind20"]] = -99.
    earlier = lambda x: x[x.date.lt(dates[-1])].reset_index(drop=True)
    pd.testing.assert_frame_equal(earlier(_candidates(modified)[0]), earlier(baseline))
    core = baseline.loc[baseline.selector_id.eq(M_SELECT[1])]
    check(core.date.min() == dates[252] and set(core.d20_industry_rank) == {1, 2},
          "Monster50 warm-up or industry tie rank")
    missing = fixtures.copy()
    missing.loc[missing.date.eq(dates[252]) & missing.code.eq("1111"), "stock_vs_ind20"] = np.nan
    got = _candidates(missing)[0]
    check(not ((got.date == dates[252]) & (got.code == "1111")).any(), "missing feature selected")

    ranking = pd.DataFrame(dict(date=[dates[252]] * 5, code=["1", "2", "3", "4", "5"],
                                lane=["M50", "R20", "R20", "M50", "R20"], tier=["CORE"] * 5,
                                ret20=[.1, .2, .3, .3, np.nan]))
    result = common_rank(ranking)
    pd.testing.assert_frame_equal(result, common_rank(add_untrusted(ranking)))
    check(result["rank"].iloc[:4].tolist() == [.25, .5, .875, .875]
          and result["select"].tolist() == [False, False, True, True, False]
          and pd.isna(result["rank"].iloc[4]), "common rank tie/missing")
    return {"first_eligible_fixture_index_zero_based": 252, "forbidden_and_future_perturbation": "PASS",
            "industry_tie_missing_and_common_rank": "PASS", "common_rank_fixture_only": True}


def monster_archive():
    frame = pd.read_csv(M50 / "candidate_streams.csv.zip", dtype={"code": str},
                        parse_dates=["date"]).query("selector_id in @M_SELECT").copy()
    radar, core = (frame.loc[frame.selector_id.eq(s)] for s in M_SELECT)
    check(keys(core) <= keys(radar), "Monster50 Core outside Radar")
    check(frame.decision_time_only.eq(True).all(), "Monster50 decision-only marker missing")
    check(frame.confirmation_count.between(2, 3).all(), "Monster50 confirmation count")
    expected = (1.11 - frame.d20_industry_rank / 100).where(frame.d20_industry_rank.le(10), 1.)
    np.testing.assert_allclose(frame.d20_inspired_multiplier, expected, atol=1e-12, rtol=0)
    np.testing.assert_allclose(radar.b_strength_score, radar.confirmation_count * radar.d20_inspired_multiplier,
                               atol=1e-12, rtol=0)
    inferred = (core.b_strength_score / core.d20_inspired_multiplier - core.confirmation_count) * 2
    check(core.b_strength_score.ge(3.5).all() and inferred.between(-1e-12, 1 + 1e-12).all(),
          "Monster50 Core score inconsistent")
    check("ret20" not in frame.columns, "retained Monster50 feature inventory changed")
    intervals = pd.read_csv(ROOT / "DATA/derived/monster50_job1/industry_intervals_2017_2025.csv",
                            dtype={"code": str})
    return radar, core, {"industry_interval_rows": len(intervals),
                         "archive_lacks_ret20_and_rejected_parent": True,
                         "reconstructed_membership_vintage": "UNKNOWN",
                         "archive_first_radar": str(radar.date.min().date())}


def rapid_archive():
    opts = {"dtype": {"code": str}, "parse_dates": ["date"]}
    parent = pd.read_csv(R20 / "d93_8_parent_candidates_uncapped.csv.gz", **opts)
    by_year = pd.concat([pd.read_csv(R20 / "yearly" / f"parent_{year}.csv.gz", **opts)
                         for year in range(2018, 2026)], ignore_index=True)
    sort = lambda x: x.sort_values(KEY).reset_index(drop=True)
    pd.testing.assert_frame_equal(sort(parent), sort(by_year), check_dtype=False)
    archive = pd.read_csv(R20 / "selector_candidate_streams.csv.gz", **opts)
    check(CORRECTED not in set(archive.selector), "preregistered selector erratum no longer holds")
    explicit = parent.assign(pit_valid=True)
    emitted = generate_frozen_candidates(explicit).rename(columns={"signal_date": "date"})
    check(keys(parent) == keys(emitted), "saved Rapid20 parent does not satisfy threshold")
    pd.testing.assert_frame_equal(generate_frozen_candidates(explicit),
                                  generate_frozen_candidates(add_untrusted(explicit).sample(frac=1, random_state=19)))
    records, lanes = {}, []
    for name in R_SELECT:
        actual = archive.loc[archive.selector.eq(name)]
        got = parent
        if name != R_SELECT[0]:
            config = next(x for x in REFINEMENT_GRID if x["d36_exclusion"]
                          and f"REFINE_{x['configuration']}_D36_ON" == name)
            got = _select_config(parent, config)
            verify = _select_config(add_untrusted(parent), config)
            pd.testing.assert_frame_equal(got[KEY + ["entry_tier"]], verify[KEY + ["entry_tier"]])
        check(len(got) > 0 and keys(actual) == keys(got), f"Rapid20 selector mismatch: {name}")
        records[name] = {"rows": len(got), "first_decision": str(got.date.min().date())}
        if "entry_tier" in got:
            records[name]["reconstructed_tiers"] = dict(Counter(got.entry_tier))
        lanes.append(got)
    return lanes, {"selectors": records, "erratum_missing_selector": CORRECTED,
                   "forbidden_field_perturbation": "PASS",
                   "stored_positives_not_complete_evaluated_parent": True}


def rapid_feature_witness():
    dates = pd.bdate_range("2017-09-01", periods=66)
    raw = pd.DataFrame([dict(date=day, code=code, close=base + i + (i % 3), volume=1000 + i)
                        for i, day in enumerate(dates) for code, base in [("0050", 100), ("1234", 50)]])
    no_events = pd.DataFrame(columns=["event_date", "code"])
    baseline = build_proxy_feature_rows(raw, no_events)
    modified = add_untrusted(raw)
    modified.loc[modified.date.eq(dates[-1]), "close"] = 1000
    event = pd.DataFrame([dict(event_date=dates[-1], code="1234", future_right="not an input")])
    got = build_proxy_feature_rows(modified, event)
    keep = KEY + list(FEATURE_COLUMNS) + ["ca_quarantine_clean"]
    before = lambda frame: frame.loc[frame.date.lt(dates[-1]), keep].reset_index(drop=True)
    check(len(before(baseline)) > 0, "Rapid20 empty rolling-feature fixture")
    pd.testing.assert_frame_equal(before(baseline), before(got))
    on_event = got.loc[got.date.eq(dates[-1]) & got.code.eq("1234")]
    check(len(on_event) == 1 and not bool(on_event.ca_quarantine_clean.iloc[0]), "event-date close quarantine")
    return "PASS_PRIOR_FEATURES_UNCHANGED_BY_LATER_BAR_OR_RIGHTS"


def rapid_clock(lead, anchor, parent):
    table = frozen_threshold_table()
    exact = table.iloc[0]
    row = {k: exact[k] for k in FEATURE_COLUMNS}
    dates = ["2017-12-29", "2018-01-02", "2018-01-02", "2018-01-02", "2018-01-02"]
    fixture = pd.DataFrame([dict(row, date=day, code=str(i), lane="RAPID_ONLY_V2",
                                 pit_valid=i != 2, ca_quarantine_clean=i != 3)
                            for i, day in enumerate(dates)])
    fixture.loc[4, "ret60"] = np.nan
    result = generate_frozen_candidates(fixture)
    check(result.code.tolist() == ["0001"] and result.signal_date.iloc[0] == pd.Timestamp("2018-01-02"),
          "Rapid20 year, inclusive threshold or input eligibility")
    try:
        generate_frozen_candidates(fixture, table.assign(training_end="2018-01-02"))
    except ValueError as exc:
        check("training_end must be strictly before" in str(exc), "wrong training date exception")
    else:
        raise ValueError("same-day training did not fail")
    receipt = {"years": table.signal_year.tolist(), "earliest_signal_under_recipe": "2018-01-02",
               "first_possible_next_session_under_recipe": "2018-01-03",
               "available_at": "UNKNOWN", "training_end": exact.training_end, "clock_fixture": "PASS",
               "external_readonly_lead": "NOT_RECHECKED"}
    if lead:
        other = pd.read_csv(lead, float_precision="round_trip").rename(columns={"year": "signal_year"})
        check(other.pop("pit_valid").eq(True).all(), "threshold receipt PIT marker")
        check(set(other) == set(table) and other.signal_year.tolist() == table.signal_year.tolist(),
              "threshold lead layout")
        metadata = [x for x in table if x not in FEATURE_COLUMNS]
        pd.testing.assert_frame_equal(table[metadata], other[metadata], check_dtype=False, check_exact=True)
        differences = {str(int(year)): {f: {"frozen": float(a[f]), "local_lead": float(b[f])}
                                        for f in FEATURE_COLUMNS if a[f] != b[f]}
                       for year, a, b in zip(table.signal_year, table.to_dict("records"),
                                             other.to_dict("records"), strict=True)}
        receipt.update(external_readonly_lead="LATER_LOCAL_VARIANT_METADATA_ONLY",
                       external_exact_value_years=[int(y) for y, d in differences.items() if not d],
                       external_value_differences={y: d for y, d in differences.items() if d},
                       external_sha256=digest(lead), external_lf_sha256=hashlib.sha256(
                           lead.read_bytes().replace(b"\r\n", b"\n")).hexdigest(),
                       upstream_reference=exact.source_hash_ref,
                       external_size=lead.stat().st_size)
    if anchor:
        expected = exact.source_hash_ref
        with ZipFile(anchor) as archive:
            names = [n for n in archive.namelist()
                     if n.endswith("/outputs_param_rebuild_v1/RAPID20_PIT_THRESHOLDS_PARAM_REBUILD_V1.csv")]
            check(len(names) == 1, "exact anchor member ambiguous")
            payload = archive.read(names[0])
        check(len(payload) == 1322 and hashlib.sha256(payload).hexdigest() == expected,
              "recovery anchor threshold does not match declared upstream bytes")
        source = pd.read_csv(BytesIO(payload), float_precision="round_trip").rename(columns={"year": "signal_year"})
        fields = ["signal_year", *FEATURE_COLUMNS, "training_start", "training_end", "method"]
        pd.testing.assert_frame_equal(table.loc[table.signal_year.lt(2025), fields],
                                      source.loc[source.signal_year.lt(2025), fields], check_exact=True)
        original = source.loc[source.signal_year.eq(2025)].iloc[0]
        deployed = table.loc[table.signal_year.eq(2025)].iloc[0]
        deltas = {f: {"frozen": float(deployed[f]), "archive": float(original[f])}
                  for f in FEATURE_COLUMNS if deployed[f] != original[f]}
        check(len(deltas) == 5 and all(original[f] > deployed[f] for f in FEATURE_COLUMNS),
              "2025 archived threshold difference changed")
        if lead:
            pd.testing.assert_frame_equal(other[fields], source[fields], check_exact=True)
        year = parent.loc[parent.date.dt.year.eq(2025)]
        surviving = generate_frozen_candidates(year.assign(pit_valid=True), source)
        receipt["anchor"] = {"member": names[0], "sha256": expected, "bytes": len(payload),
                             "matches_2018_through_2024": True, "2025_fields_differ": deltas,
                             "2025_frozen_retained_rows": len(year),
                             "2025_anchor_retained_subset_rows": len(surviving),
                             "2025_retained_rows_failing_anchor": len(year) - len(surviving),
                             "diagnostic": "positive retained inputs only; no change to pinned scanner or performance",
                             "002_source_introduction": "a430de919b5f6150fc7dbdd626b0e80ebbad8a8a",
                             "revision_or_effective_date_evidence": "UNKNOWN"}
    return receipt


def date_matrix(lanes, proxy_path=None):
    annual = {str(year): pd.read_csv(R20 / "yearly" / f"sessions_{year}.csv",
                                     parse_dates=["date"]).date.sort_values().tolist()
              for year in range(2017, 2026)}
    sessions = sum(annual.values(), [])
    check(len(sessions) == len(set(sessions)) == 2194 and len(annual["2017"]) == 246,
          "calendar count mismatch")
    counts = [dict(frame.groupby("date").size()) for frame in lanes]
    check(all(set(count) <= set(sessions) for count in counts), "candidates off retained calendar")
    full_proxy = None
    first_m_feature_index = 0
    if proxy_path:
        full_proxy = json.loads(proxy_path.read_bytes())
        check(full_proxy["preregistration_sha256"] == PRE_SHA and not full_proxy["portfolio_replay"],
              "wrong raw proxy receipt")
        proxies = [full_proxy["m50"]["selectors"][s] for s in M_SELECT] + [full_proxy["r20"]]
        check(all(r["both"] == r["archived"] == r["raw_proxy_reconstructed"]
                  for r in proxies), "raw proxy does not fully reconcile to retained keys")
        first_m_feature_index = sessions.index(pd.Timestamp(full_proxy["m50"]["first_feature_session"]))
        check(len(sessions) - first_m_feature_index == full_proxy["m50"]["feature_sessions"]
              and sessions[first_m_feature_index + 252] == lanes[0].date.min(),
              "unexpected Monster50 feature coverage or warm-up")
    tape_first = pd.Timestamp("2021-09-06")
    tape_days = sum(d >= tape_first for d in sessions)
    check(tape_days == 1051, "published later tape span does not map to calendar")
    rows = []
    for i, decision in enumerate(sessions):
        vals = [int(c[decision]) if decision in c else None for c in counts]
        rows.append([str(decision.date()), str(sessions[i+1].date()) if i+1 < len(sessions) else None,
                     "MATH_WARMUP" if i < first_m_feature_index + 252
                     else "SELECTED_UNADMITTED" if vals[0]
                     else "PROXY_ZERO_OUTPUT_UNADMITTED" if full_proxy else "UNEVALUATED",
                     "NO_YEAR_THRESHOLD" if decision.year == 2017
                     else "SELECTED_UNADMITTED" if vals[2]
                     else "PROXY_ZERO_OUTPUT_UNADMITTED" if full_proxy else "UNEVALUATED",
                     *vals,
                     bool(i+1 < len(sessions) and sessions[i+1] >= tape_first)])
    boundary = next(row for row in rows if row[1] == "2018-01-02")
    check(boundary[:4] == ["2017-12-29", "2018-01-02", "MATH_WARMUP", "NO_YEAR_THRESHOLD"], "first decision")
    summary = {}
    for yr, days in annual.items():
        summary[yr] = {"decision_calendar_days": len(days),
                       "archived_rows_by_selector": [sum(int(c.get(d, 0)) for d in days) for c in counts],
                       "archived_positive_dates_by_selector": [sum(d in c for d in days) for c in counts],
                       "proxy_zero_output_dates_by_lane": [
                           sum(r[0].startswith(yr) and r[col] == "PROXY_ZERO_OUTPUT_UNADMITTED"
                               for r in rows) for col in (2, 3)] if full_proxy else None,
                       "admitted_evaluated_zero_dates": 0}
    return {"columns": ["decision_session", "next_calendar_session", "m50_grade", "r20_grade",
                        *M_SELECT, *R_SELECT, "next_session_retained_tape_route_span"],
            "null": "no retained positive row; never an admitted evaluated zero",
            "raw_proxy_receipt_sha256": hashlib.sha256(proxy_path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() if proxy_path else None,
            "proxy_zero_output": "exactly reproduced research proxy emitted no Radar; original point-in-time parent remains unadmitted",
            "next_session": "calendar successor only, not instrument routing or release certification",
            "calendar_sha256": {yr: digest(R20 / "yearly" / f"sessions_{yr}.csv") for yr in annual},
            "annual": summary, "rows": rows,
            "calendar_evaluation_sessions": len(sessions) - len(annual["2017"]),
            "first_material_boundary": boundary, "common_contiguous_admitted_sessions": 0,
            "blocked_order_window": ["2018-01-02", "2025-12-31"],
            "dependency_grades": {
                "raw_calendar": "retained proxy calendar; no instrument eligibility inferred",
                "complete_membership_and_rejected_parent": "UNKNOWN",
                "common_RET20_rank": "RAW_PROXY_DIAGNOSTIC_NOT_ADMITTED" if full_proxy
                else "FIXTURE_ONLY_M50_ARCHIVE_LACKS_FIELD",
                "threshold_effective_at": "UNKNOWN_ALL_8_YEARS",
                "rights_known_at": "UNKNOWN_AS_COMPLETE_COMMON_PARENT",
                "incumbent_G": "FIXED_NOT_REBUILT_NO_ADMISSIBLE_PAIRED_ORDER_STATE",
                "first_order_clock": "2018-01-02 09:00 Asia/Taipei; requires 2017-12-29 close or explicit zero"
            },
            "independent_later_evidence": {"first": "2021-09-06", "last": "2025-12-31",
                                           "sessions": 1051, "scope": "retained tape and route reports, not source admission"}}


def audit(lead=None, anchor=None, proxy=None):
    check(exact_pin(PRE, PRE_SHA), "preregistration bytes changed")
    pins = json.loads(PRE.read_text(encoding="utf-8"))["pins"]
    for name, receipt in pins.items():
        check(exact_pin(ROOT / name, receipt["sha256"]), f"source pin changed: {name}")
    m_radar, m_core, m_info = monster_archive()
    r_lanes, r_info = rapid_archive()
    return {"preregistration_sha256": PRE_SHA, "pins_checked": len(pins),
            "grade": "PRE_LABEL_RECONSTRUCTION_WITNESS_NOT_HISTORICAL_ADMISSION",
            "m50": m_info | monster_witness(), "r20": r_info | rapid_clock(lead, anchor, r_lanes[0])
            | {"rolling_feature_causality": rapid_feature_witness()},
            "proxy_corporate_action_source_sha256": {
                path.relative_to(ROOT).as_posix(): digest(path)
                for path in sorted((ROOT / "DATA/raw/monster50_pit/TWSE/ex_right").glob("*/*_ex_right_events.csv"))
                if path.parent.name in {str(year) for year in range(2017, 2026)}
            },
            "coverage": date_matrix([m_radar, m_core, *r_lanes], proxy),
            "overall_dynamic_result": "UNKNOWN", "formal_original_pair": "UNKNOWN",
            "performance_backtest_executed": False, "uses_2026_outcomes": False}


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--threshold-lead", type=Path)
    parser.add_argument("--threshold-anchor", type=Path)
    parser.add_argument("--proxy-receipt", type=Path)
    args = parser.parse_args()
    receipt = audit(args.threshold_lead, args.threshold_anchor, args.proxy_receipt)
    # Keep each date on one line so the entire coverage map remains reviewable.
    coverage = receipt["coverage"]
    rows = coverage.pop("rows")
    serial = json.dumps(receipt, indent=2, sort_keys=True)
    encoded = ",\n".join("      " + json.dumps(row, separators=(",", ":")) for row in rows)
    serial = serial.replace('    "null":', '    "rows": [\n' + encoded + '\n    ],\n    "null":', 1)
    args.out.write_text(serial + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"pins": receipt["pins_checked"], "first_boundary": coverage["first_material_boundary"],
                      "evaluation_sessions": coverage["calendar_evaluation_sessions"],
                      "admitted_sessions": coverage["common_contiguous_admitted_sessions"]}))


if __name__ == "__main__":
    main()
