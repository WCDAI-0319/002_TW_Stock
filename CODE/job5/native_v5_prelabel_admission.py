"""Audit frozen native V5 selection, without constructing an execution account."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

from CODE.job1.job80r_final_contract import RETAINED
from CODE.job1.run_job78r_tier_contract import M50_IDS, RAPID_IDS
from CODE.monster50.d31_d36_research_protocol import apply_ca_censoring_to_frozen_paths

DATA = Path("DATA/derived")
M50 = DATA / "monster50_job1/job76r_d20_inspired_refinement_20260915"
R20 = DATA / "rapid20_job1/job77r_select_entry_20260915"
CA = DATA / "monster50_job1/ca_accounting_closure_20260910/event_terms_affected_paths_2017_2025.csv"
JOB79 = DATA / "job1_profit_hold_exit/job79r_two_lane_20260915/independent_trade_ledger.csv.gz"
JOB80 = DATA / "job1_final/job80r_final_research_contract_20260915"
NATIVE = DATA / "job4_im_addreduce_lifecycle_20260926/c_dynamic_trend20/candidate_trades.csv.gz"
BOOK = DATA / "job4_capital_rotation_20261002"
W12 = Path("RESULTS/JOB4-CAPITAL-ROTATION-REOPEN-20261002/w12-source-dependency-bindings.json")
W13 = W12.with_name("w13-feasible-band-definition.json")
SOURCE = "ef72e9d8de5fd0a9ff711ca76bda0f83508480de"
KEY = ["lane", "signal_date", "code", "tier"]
DAY_CODE = ["signal_date", "code"]
POLICY_KEY = KEY + ["entry_date", "policy_id"]
TOLERANCE = 1e-12


def read(path, fields, **kwargs):
    return pd.read_csv(path, usecols=fields, dtype={"code": str}, encoding="utf-8", **kwargs)


def yes(values):
    return values.astype("string").str.lower().eq("true").fillna(False).astype(bool)


def keyed(frame, keys):
    if frame.duplicated(keys).any():
        raise ValueError(f"Unexpected duplicate in {keys}")
    return frame


def date_window(frame, fields):
    for field in fields:
        date = pd.to_datetime(frame[field], errors="raise")
        if date.isna().any() or not date.between("2017-01-01", "2025-12-31").all():
            raise ValueError(f"Out-of-window date in {field}")
    return frame


def m50_funnel():
    path = M50 / "candidate_streams.csv.zip"
    tiers = {selector: tier for tier, selector in M50_IDS.items()}
    blocks = [chunk.loc[chunk.selector_id.isin(tiers)] for chunk in
              read(path, ["date", "code", "selector_id", "entry_tier", "decision_time_only"], chunksize=200_000)]
    raw = pd.concat(blocks, ignore_index=True)
    assert yes(raw.decision_time_only).all()
    candidates = raw.drop_duplicates(["date", "code", "selector_id"]).copy()
    candidates["tier"] = candidates.selector_id.map(tiers)
    candidates["lane"] = "MONSTER50"
    labels = read(M50 / "selected_labels.csv.zip",
                  ["date", "code", "entry_date", "horizon_end", "label_window_complete"])
    date_window(labels, ["date", "entry_date", "horizon_end"])
    rows = candidates.merge(labels, on=["date", "code"], how="left", validate="many_to_one", indicator=True)
    rows["label_present"] = rows.pop("_merge").eq("both")
    rows["label_complete"] = yes(rows.label_window_complete).astype("boolean").where(rows.label_present)
    rows["archive_admissible"] = False
    events = read(CA, ["event_date", "code", "event_accounting_status"])
    for tier, group in rows.loc[rows.label_present].groupby("tier"):
        paths = group[["date", "code", "entry_date", "horizon_end"]].rename(columns={"date": "signal_date"})
        result = apply_ca_censoring_to_frozen_paths(group[["date", "code", "entry_tier"]], paths, events)
        passed = pd.MultiIndex.from_frame(result["admissible"][["date", "code"]])
        rows.loc[group.index, "archive_admissible"] = pd.MultiIndex.from_frame(
            group[["date", "code"]].assign(date=pd.to_datetime(group.date))).isin(passed)
    rows["label_reason"] = np.select(
        [~rows.label_present, ~rows.archive_admissible],
        ["NO_LABEL_RECORD", "MISSING_TERMS_IN_ARCHIVED_PATH"], default="ARCHIVE_CA_PASS")
    fields = ["date", "code", "selector_id", "lane", "tier", "label_present",
              "label_complete", "archive_admissible", "label_reason"]
    return rows[fields].rename(columns={"date": "signal_date"}), len(raw) - len(candidates)


def rapid_funnel():
    tiers = {selector: tier for tier, selector in RAPID_IDS.items()}
    cand = read(R20 / "selector_candidate_streams.csv.gz", ["selector", "date", "code"])
    labels = read(R20 / "selector_labeled_streams.csv.gz", ["selector", "date", "code", "ca_admissible"])
    keys = ["selector", "date", "code"]
    rows = cand.loc[cand.selector.isin(tiers)].merge(
        labels.loc[labels.selector.isin(tiers)], on=keys, how="outer", validate="one_to_one", indicator=True)
    assert rows.pop("_merge").eq("both").all()
    rows["lane"] = "RAPID20"
    rows["tier"] = rows.selector.map(tiers)
    rows["label_present"] = True
    rows["label_complete"] = pd.Series(pd.NA, index=rows.index, dtype="boolean")
    rows["archive_admissible"] = yes(rows.pop("ca_admissible"))
    rows["label_reason"] = np.where(rows.archive_admissible, "ARCHIVE_CA_PASS", "SAVED_FALSE_CA_OR_WINDOW_UNRESOLVED")
    return rows.rename(columns={"selector": "selector_id", "date": "signal_date"})


def downstream(funnel):
    j79 = read(JOB79, POLICY_KEY + ["exit_date"])
    date_window(j79, ["signal_date", "entry_date", "exit_date"])
    contract = pd.DataFrame([(lane, tier, selector, policy) for (lane, tier), (selector, policy) in RETAINED.items()],
                            columns=["lane", "tier", "contract_selector", "policy_id"])
    selected = j79.merge(contract, on=["lane", "tier", "policy_id"], validate="many_to_one")
    j80 = read(JOB80 / "retained_policy_trade_ledger.csv.gz", POLICY_KEY + ["selector_id", "exit_date"])
    check = keyed(selected, POLICY_KEY).merge(keyed(j80, POLICY_KEY), on=POLICY_KEY, how="outer",
                                              validate="one_to_one", suffixes=("_79", "_80"), indicator=True)
    assert check._merge.eq("both").all() and check.exit_date_79.eq(check.exit_date_80).all()
    assert check.contract_selector.eq(check.selector_id).all()
    native = read(NATIVE, POLICY_KEY + ["selector_id", "ret20", "ret20_percentile", "m_score",
                                        "tier_identity", "yearly_reset_eligibility_exit_date"])
    date_window(native, ["signal_date", "entry_date", "yearly_reset_eligibility_exit_date"])
    joined = keyed(native, POLICY_KEY).merge(j80, on=POLICY_KEY, how="left", validate="one_to_one",
                                             suffixes=("", "_80"), indicator=True)
    assert joined._merge.eq("both").all()
    assert joined.selector_id.eq(joined.selector_id_80).all()
    assert joined.yearly_reset_eligibility_exit_date.eq(joined.exit_date).all()
    registry = read(JOB80 / "unique_signal_registry.csv.gz",
                    KEY[:-1] + ["ca_admissible_by_tier"])
    registry["tier_flag"] = registry.ca_admissible_by_tier.str.split("|")
    reg = registry.explode("tier_flag").copy()
    reg[["tier", "registry_flag"]] = reg.tier_flag.str.split(":", n=1, expand=True)
    reg["registry_flag"] = yes(reg.registry_flag)
    reg = keyed(reg[KEY + ["registry_flag"]], KEY)
    f = keyed(funnel, KEY).merge(reg, on=KEY, how="outer", validate="one_to_one", indicator="registry_match")
    stats = {
        "job79_selected_policy_rows": len(selected), "job80_retained_rows": len(j80),
        "registry_lane_date_code": len(registry), "registry_tier_rows": len(reg),
        "registry_only": int(f.registry_match.eq("right_only").sum()),
        "prelabel_only": int(f.registry_match.eq("left_only").sum()),
        "registry_ca_disagreements_on_overlap": int(
            f.loc[f.registry_match.eq("both"), "registry_flag"].ne(
                f.loc[f.registry_match.eq("both"), "archive_admissible"]).sum()),
    }
    missing_registry = f.loc[f.registry_match.eq("left_only")]
    assert not stats["registry_only"] and not stats["registry_ca_disagreements_on_overlap"], stats
    assert missing_registry.lane.eq("RAPID20").all() and missing_registry.tier.eq("HIGH_PRECISION").all(), stats
    stats["registry_absent_high_alias"] = len(missing_registry)
    f["registry_tier_present"] = f.registry_match.eq("both")
    for name, stage in [("job79_any", j79), ("retained_policy", j80), ("native", native)]:
        keys = stage[KEY].drop_duplicates()
        stats[name + "_outside_prelabel"] = int(keys.merge(f[KEY], on=KEY, how="left", indicator=True)._merge.eq("left_only").sum())
        f = f.merge(keys.assign(**{name: True}), on=KEY, how="left", validate="one_to_one")
        f[name] = f[name].eq(True)
    f["terminal_reason"] = np.select(
        [~f.archive_admissible, ~f.retained_policy, ~f.native],
        [f.label_reason, "ARCHIVE_PASS_NO_FROZEN_POLICY", "JOB80_RETAINED_NOT_NATIVE"],
        default="NATIVE_RETAINED")
    fast = j79.loc[j79.lane.eq("RAPID20") & j79.policy_id.eq("D46-FAST-T30-10BD"), KEY]
    f = f.merge(fast.assign(rapid_fast_path=True), on=KEY, how="left", validate="one_to_one")
    f["rapid_fast_path"] = f.rapid_fast_path.eq(True)
    return f.drop(columns=["registry_match"]), native, stats


def native_rank(native):
    assert np.isfinite(native.ret20).all()
    rebuilt = native.groupby("signal_date").ret20.rank(pct=True, method="average")
    delta = (rebuilt - native.ret20_percentile).abs()
    flips = rebuilt.ge(.75).ne(native.ret20_percentile.ge(.75))
    assert delta.le(TOLERANCE).all() and not flips.any()
    result = native.assign(native_pass=rebuilt.ge(.75))
    return result, dict(rows=len(result), dates=result.signal_date.nunique(), passes=int(result.native_pass.sum()),
                        threshold_flips=int(flips.sum()), max_delta=float(delta.max()))


def w12_join(funnel, native):
    cols = ["date", "code", "ret20", "source_cutoff", "research_feature_eligible", "native_signal_score",
            "native_ret20_percentile", "tier_identity", "native_select075", "main_signal_present",
            "main_entry_eligible", "source_lanes"]
    representatives = native.sort_values(
        ["signal_date", "code", "m_score", "lane"], ascending=[True, True, False, True], kind="stable"
    ).drop_duplicates(DAY_CODE)
    lanes = native.groupby(DAY_CODE).lane.agg(lambda s: "|".join(sorted(set(s)))).rename("expected_lanes")
    representatives = representatives.merge(lanes, on=DAY_CODE, validate="one_to_one")
    books = []
    proof = []
    for year in range(2017, 2026):
        book = keyed(read(BOOK / f"book_{year}.csv.gz", cols).rename(
            columns={"date": "signal_date", "ret20": "w12_ret20", "tier_identity": "w12_tier"}), DAY_CODE)
        date_window(book, ["signal_date"])
        assert book.signal_date.str.startswith(str(year)).all() and book.source_cutoff.eq("DATE_CLOSE").all()
        rep = representatives.loc[representatives.signal_date.str.startswith(str(year))]
        archived = book.loc[yes(book.main_signal_present)]
        aligned = rep.merge(archived, on=DAY_CODE, how="outer", validate="one_to_one", indicator=True)
        both = aligned.loc[aligned._merge.eq("both")]
        differences = (
            ~np.isclose(both.m_score, both.native_signal_score, atol=TOLERANCE, rtol=0)
            | ~np.isclose(both.ret20_percentile, both.native_ret20_percentile, atol=TOLERANCE, rtol=0)
            | both.tier_identity.ne(both.w12_tier)
            | both.expected_lanes.ne(both.source_lanes)
            | both.native_pass.ne(yes(both.native_select075))
            | (both.native_pass & yes(both.research_feature_eligible)).ne(yes(both.main_entry_eligible))
        )
        proof.append(dict(year=year, representatives=len(rep), archive_present=len(archived),
                          native_only=int(aligned._merge.eq("left_only").sum()),
                          book_only=int(aligned._merge.eq("right_only").sum()),
                          representative_mismatch=int(differences.sum()), main_eligible=int(yes(archived.main_entry_eligible).sum())))
        assert not proof[-1]["book_only"] and not differences.any()
        books.append(book[DAY_CODE + ["w12_ret20", "research_feature_eligible"]])
        print(f"W12 {year} verified", flush=True)
    book = pd.concat(books, ignore_index=True)
    out = funnel.merge(book, on=DAY_CODE, how="left", validate="many_to_one", indicator="book_match")
    overlap = native.merge(book, on=DAY_CODE, how="left", validate="many_to_one", indicator="book_match")
    overlap["ret20_equivalent"] = np.isclose(overlap.ret20, overlap.w12_ret20, atol=TOLERANCE, rtol=0)
    overlap["w12_ret20_available"] = np.isfinite(overlap.w12_ret20)
    return out, overlap, proof, book[DAY_CODE[0]].drop_duplicates()


def per_year_lane(frame, fields):
    rows = frame.assign(year=frame.signal_date.str[:4]).groupby(["year", "lane", "tier"], sort=True)
    return rows[fields].sum().astype(int).reset_index().to_dict("records")


def diagnostic(funnel, lane, ret20_field):
    """One filter only: Job79 retained-policy presence on archive-admissible lane rows."""
    m = funnel.loc[funnel.lane.eq(lane) & funnel.archive_admissible].copy()
    m["finite"] = np.isfinite(m[ret20_field])
    info = m.groupby("signal_date").agg(population=("finite", "size"), finite=("finite", "sum"),
                                       retained=("retained_policy", "sum"))
    complete = info.population.eq(info.finite)
    eligible = complete & info.retained.gt(0) & info.retained.lt(info.population)
    m = m.loc[m.signal_date.isin(info.index[eligible])].copy()
    m["expanded_rank"] = m.groupby("signal_date")[ret20_field].rank(method="average", pct=True)
    m["retained_rank"] = m.loc[m.retained_policy].groupby("signal_date")[ret20_field].rank(method="average", pct=True)
    m["common"] = m.retained_policy
    m["added"] = ~m.retained_policy
    m["up"] = m.common & m.retained_rank.lt(.75) & m.expanded_rank.ge(.75)
    m["down"] = m.common & m.retained_rank.ge(.75) & m.expanded_rank.lt(.75)
    m["added_pass"] = m.added & m.expanded_rank.ge(.75)
    m["flip_feature_eligible"] = (m.up | m.down) & yes(m.research_feature_eligible)
    keys = KEY + [ret20_field, "retained_rank", "expanded_rank"]
    first = {}
    for name in ("up", "down", "added_pass"):
        frame = m.loc[m[name], keys].sort_values(KEY)
        if not frame.empty:
            row = frame.iloc[0].dropna()
            first[name] = row.to_dict()
    counts = {name: int(m[name].sum()) for name in ("common", "added", "up", "down", "added_pass", "flip_feature_eligible")}
    return dict(method=f"Archive-admissible {lane} tier rows only. Both arms use {ret20_field}; only path membership differs. No original cross-lane or formal PIT claim.",
                candidate_dates=len(info), finite_complete_dates=int(complete.sum()),
                incomplete_dates=int((~complete).sum()), incomplete_rows=int((info.population-info.finite).sum()),
                no_retained_dates=int((complete & info.retained.eq(0)).sum()),
                no_added_dates=int((complete & info.retained.eq(info.population)).sum()),
                contrasted_dates=int(eligible.sum()), counts=counts, first=first,
                annual_tier=per_year_lane(m, list(counts))), m[KEY + ["retained_rank", "expanded_rank"]]


def rapid_parent_and_reasons(funnel, native, sessions):
    parent = read(R20 / "d93_8_parent_candidates_uncapped.csv.gz", ["date", "code", "ret20", "training_end"])
    parent = keyed(parent.rename(columns={"date": "signal_date", "ret20": "rapid_parent_ret20"}), DAY_CODE)
    assert parent.training_end.lt(parent.signal_date).all()
    assert np.isfinite(parent.rapid_parent_ret20).all()
    rapid_native = native.loc[native.lane.eq("RAPID20")].merge(parent, on=DAY_CODE, how="left", validate="many_to_one")
    assert rapid_native.ret20.eq(rapid_native.rapid_parent_ret20).all()
    result = funnel.merge(parent[DAY_CODE + ["rapid_parent_ret20"]], on=DAY_CODE, how="left", validate="many_to_one")
    result.loc[~result.lane.eq("RAPID20"), "rapid_parent_ret20"] = np.nan
    days = pd.Series(sorted(sessions))
    remaining = days.groupby(days.str[:4]).transform("size") - days.groupby(days.str[:4]).cumcount() - 1
    result["same_year_calendar_days_remaining"] = result.signal_date.map(dict(zip(days, remaining)))
    rapid = result.lane.eq("RAPID20")
    m50 = result.lane.eq("MONSTER50")
    assert np.isfinite(result.loc[rapid, "rapid_parent_ret20"]).all()
    missing = result.archive_admissible & ~result.retained_policy
    short_rapid = rapid & missing & result.same_year_calendar_days_remaining.lt(20)
    fast_rapid = rapid & missing & ~short_rapid & result.rapid_fast_path
    assert (rapid & missing).eq(short_rapid | fast_rapid).all()
    short_m50 = m50 & missing & result.same_year_calendar_days_remaining.lt(41)
    result["path_reason"] = np.select(
        [short_rapid, fast_rapid, short_m50, missing, result.retained_policy],
        ["RAPID_MAX_SAME_YEAR_CALENDAR_LT20", "RAPID_FAST_EXISTS_MAX_ABSENT_USABLE_OHLC_LT20",
         "M50_TERMINAL_SAME_YEAR_CALENDAR_LT41", "POLICY_ENTRY_OR_PATH_UNRESOLVED", "FROZEN_POLICY_PRESENT"],
        default="NOT_ARCHIVE_ADMISSIBLE")
    return result, dict(parent_keys=len(parent), native_exact_raw_ret20=len(rapid_native),
                        exact_native_max_abs_delta=0.0,
                        path_reason={k: int(v) for k, v in result.path_reason.value_counts().items()})



def supplement(out):
    """Read the completed keyed audit and separate witnessed path reasons."""
    funnel = pd.read_csv(out / "tier-funnel.csv.gz", dtype={"code": str}, low_memory=False)
    coverage = pd.read_csv(out / "daily-coverage.csv.gz")
    m50 = funnel.lane.eq("MONSTER50")
    unresolved = funnel.path_reason.eq("POLICY_ENTRY_OR_PATH_UNRESOLVED")
    alternate = m50 & unresolved & funnel.job79_any
    funnel.loc[alternate, "path_reason"] = "M50_ALTERNATE_PATH_EXISTS_TERMINAL_ABSENT_LT41"
    still_unknown = unresolved & ~alternate
    ambiguous_days = funnel.loc[still_unknown, "signal_date"].unique()
    proved = funnel.loc[~funnel.signal_date.isin(ambiguous_days)]
    phase, _ = diagnostic(proved, "MONSTER50", "w12_ret20")
    labels = funnel.loc[m50 & funnel.no_label]
    near = labels.same_year_calendar_days_remaining.lt(20) & labels.signal_date.str.startswith("2025")
    missing = funnel.loc[funnel.w12_absent, KEY]
    rows = funnel.loc[funnel.lane.eq("RAPID20") & ~funnel.archive_admissible, DAY_CODE].drop_duplicates()
    flags = pd.concat([
        read(R20 / f"yearly/parent_labels_{year}.csv.gz", ["date", "code", "ca_quarantine_clean", "native_label_eligible"])
        for year in range(2018, 2026)
    ], ignore_index=True).rename(columns={"date": "signal_date"})
    rows = rows.merge(flags, on=DAY_CODE, validate="one_to_one")
    assert len(rows) == 16 and yes(rows.ca_quarantine_clean).all() and not yes(rows.native_label_eligible).any()
    assert coverage.exact_ret20_on_native_day.sum() == 1662
    assert len(missing) == 29 and missing.signal_date.nunique() == 7
    save_json(out / "path-and-source-exclusions.json", {
        "m50_reason_split": {k: int(v) for k, v in funnel.loc[m50, "path_reason"].value_counts().items()},
        "m50_dates_excluded_by_unresolved_path": len(ambiguous_days),
        "m50_unresolved_dates": sorted(ambiguous_days.tolist()),
        "m50_proved_horizon_phase": phase,
        "m50_label_missing_structural_full_window_lt20": int(near.sum()),
        "m50_label_missing_other_reason_unknown": int((~near).sum()),
        "rapid_label_false_but_ca_clean": rows.sort_values(DAY_CODE).to_dict("records"),
        "w12_missing_tier_keys": missing.sort_values(KEY).to_dict("records"),
        "joint_original_causal_admission": "UNKNOWN",
        "uses_2026_outcomes": False,
    })

def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True, allow_nan=False) + "\n",
                    encoding="utf-8", newline="\n")


def run(out):
    out.mkdir(parents=True, exist_ok=True)
    m50, duplicates = m50_funnel()
    f, native, stages = downstream(pd.concat([m50, rapid_funnel()], ignore_index=True))
    date_window(f, ["signal_date"])
    native, anchor = native_rank(native)
    f, overlap, w12, sessions = w12_join(f, native)
    f["finite_w12_ret20"] = np.isfinite(f.w12_ret20)
    f["w12_absent"] = f.book_match.eq("left_only")
    f["feature_eligible"] = yes(f.research_feature_eligible)
    f["prelabel_rows"] = 1
    f["label_window_incomplete_explicit"] = f.label_complete.eq(False).fillna(False)
    f["no_label"] = ~f.label_present
    f["missing_terms_path"] = f.label_reason.eq("MISSING_TERMS_IN_ARCHIVED_PATH")
    f["no_retained_policy_after_archive_pass"] = f.archive_admissible & ~f.retained_policy
    f["job80_not_native"] = f.retained_policy & ~f.native
    last = f.signal_date.eq("2025-12-30")
    edge = f.loc[last]
    assert edge[edge.lane.eq("MONSTER50")].tier.value_counts().to_dict() == {"RADAR": 323, "CORE": 144}
    assert not edge.loc[edge.lane.eq("MONSTER50"), "label_present"].any()
    assert len(edge[KEY[:-1]].drop_duplicates()) == 324 and edge.finite_w12_ret20.all()
    archive_days = overlap.assign(ret20_mismatch=overlap.w12_ret20_available & ~overlap.ret20_equivalent).groupby("signal_date").agg(
        native_rows=("ret20", "size"), exact_overlap=("ret20_equivalent", "sum"),
        available_overlap=("w12_ret20_available", "sum"), mismatch=("ret20_mismatch", "sum"))
    by_day = f.groupby("signal_date").agg(prelabel_rows=("prelabel_rows", "size"),
        w12_finite=("finite_w12_ret20", "sum"), m50_rows=("lane", lambda x: x.eq("MONSTER50").sum()),
        rapid_rows=("lane", lambda x: x.eq("RAPID20").sum()))
    coverage = archive_days.join(by_day, how="outer").fillna(0).astype(int)
    coverage["exact_ret20_on_native_day"] = coverage.native_rows.gt(0) & coverage.native_rows.eq(coverage.exact_overlap)
    coverage["full_w12_prelabel_day"] = coverage.prelabel_rows.gt(0) & coverage.prelabel_rows.eq(coverage.w12_finite)
    f, rapid_proof = rapid_parent_and_reasons(f, native, sessions)
    phase, rank_rows = diagnostic(f, "MONSTER50", "w12_ret20")
    rapid_phase, rapid_rank_rows = diagnostic(f, "RAPID20", "rapid_parent_ret20")
    f = f.merge(pd.concat([rank_rows, rapid_rank_rows], ignore_index=True), on=KEY, how="left", validate="one_to_one")
    fields = ["prelabel_rows", "label_present", "no_label", "label_window_incomplete_explicit", "missing_terms_path",
              "archive_admissible", "registry_tier_present", "job79_any", "retained_policy", "no_retained_policy_after_archive_pass", "native",
              "job80_not_native", "w12_absent", "finite_w12_ret20", "feature_eligible"]
    overlap_year = per_year_lane(overlap, ["ret20_equivalent", "w12_ret20_available", "native_pass"])
    stats = dict(task_id="JOB5-NATIVE-V5-PRELABEL-ADMISSION-20261109", prior_source=SOURCE, uses_2026_outcomes=False,
                 exact_native_rank=anchor, w12_projection=w12, retained_vs_w12_by_tier=overlap_year,
                 m50_prelabel_duplicate_rows=duplicates, stages=stages,
                 annual_funnel=per_year_lane(f, fields), funnel_totals={k: int(f[k].sum()) for k in fields},
                 terminal_reason={k: int(v) for k, v in f.terminal_reason.value_counts().items()},
                 candidate_dates=len(coverage), w12_calendar_dates=len(sessions),
                 exact_native_day_overlap=int(coverage.exact_ret20_on_native_day.sum()),
                 complete_w12_prelabel_dates=int(coverage.full_w12_prelabel_day.sum()),
                 complete_w12_and_exact_native_days=int((coverage.exact_ret20_on_native_day & coverage.full_w12_prelabel_day).sum()),
                 native_w12_rows=dict(finite=int(overlap.w12_ret20_available.sum()), equal=int(overlap.ret20_equivalent.sum())),
                 late_anchor=dict(tier_rows=len(edge), lane_date_code=len(edge[KEY[:-1]].drop_duplicates()),
                                  raw_ret20_finite=int(edge.finite_w12_ret20.sum())),
                 exact_joint_admission=dict(status="UNKNOWN", formal_pit_eligible_days=0,
                     reasons=["No dated original complete raw universe and effective selector vintages",
                              "Rapid20 2017 parent missing; High selector ID requires separate mapping",
                              "W12 raw Ret20 equivalence and native upstream feature eligibility not certified for added rows"]),
                 phase_diagnostic=phase, rapid_parent_proof=rapid_proof, rapid_phase_diagnostic=rapid_phase)
    save_json(out / "admission-audit.json", stats)
    for name, frame, index in (
        ("tier-funnel", f.sort_values(KEY), False), ("daily-coverage", coverage, True)
    ):
        with (out / (name + ".csv.gz")).open("wb") as stream:
            with gzip.GzipFile(filename="", mode="wb", fileobj=stream, mtime=0) as gz:
                gz.write(frame.to_csv(index=index, lineterminator="\n").encode())
    supplement(out)
    print(f"Saved {len(f):,} frozen selector tier rows; phase contrast {phase['contrasted_dates']} dates", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args().out)
