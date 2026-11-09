"""Inventory retained generation states without substituting historical intent."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd

from CODE.job5.native_v5_fidelity import TASK, REG
from CODE.job5.replay_v5_dynamic_35bps import digest, read
from CODE.job5.replay_v5_preopen_35bps import write
from CODE.research.job4_rotation_replay import BINDING_PATH

NATIVE_PATH = Path("DATA/derived/job4_im_addreduce_lifecycle_20260926/c_dynamic_trend20/candidate_trades.csv.gz")
ROOT80 = Path("DATA/derived/job1_final/job80r_final_research_contract_20260915")
LEDGER_SHA = "49374de2d1e51a61d0e49e6ff09cb0f130ec1d50a621959d33b0208e38b0f6b2"
REGISTRY_SHA = "a61d572b3f6d051c080c3c01dce99d08ae95e83f37024f0ec82cbca05450a1db"
IDENTITY = ["lane","signal_date","code","tier","selector_id","entry_date","policy_id"]
KEY = IDENTITY[:3]
EXAMPLE = "2025-12-30"


def provenance(repo):
    root = repo/"RESULTS"
    files = (
        root/"JOB5-35BPS-FOREIGN-FLOW-20261108/EVIDENCE/2018-native-reconstruction-gate.json",
        root/"JOB5-CAUSAL-BASELINE-VALIDATION-20261108/EVIDENCE/source-validation.json",
        root/"JOB5-J50-OVERALL-BASELINE-COMPLETION-20261109/EVIDENCE/formal-control-coverage.json",
        root/"JOB5-J50-ISOLATED-RESEARCH-CONTROLS-20261109/EVIDENCE/source-clock.json",
        root/"JOB5-V5-BASELINE-IDENTITY-RECONCILIATION-20261109/EVIDENCE/artifact-index.json",
    )
    gate, causal, overall, isolated, _ = (read(f) for f in files)
    return dict(
        previous_receipts={f.relative_to(repo).as_posix():digest(f,normalize=True) for f in files},
        first_2018_gate=gate["opening_gate"], prior_parent_join=gate["parent_parity"],
        observed_clock_fields=gate["inherited_clock_labels"],
        prior_2018_retained_exit_validation=gate["january_retained_exit_rule_validation"],
        known_funding_lower_bound_counts=overall["legacy_insufficient_days"],
        proxy_source_grade=isolated["grade"], proxy_clock_block=isolated["coverage"]["first_material_boundary"],
        causal_baseline_blockers=causal["blockers"],
        interpretation="Prior receipts reused at their original grades. Job76R and Job77R prelabel reconstruction does not provide original contemporaneous complete MAIN or rejected intent.")


def native_join(repo, binding):
    native_path, ledger, registry = repo/NATIVE_PATH, repo/ROOT80/"retained_policy_trade_ledger.csv.gz", repo/ROOT80/"unique_signal_registry.csv.gz"
    ref = next(r for r in binding["source_bindings"] if r["path"]==NATIVE_PATH.as_posix())
    for path, value in ((native_path,ref["sha256"]),(ledger,LEDGER_SHA),(registry,REGISTRY_SHA)):
        if digest(path)!=value:
            raise ValueError(f"source identity drift: {path.name}")
    native = pd.read_csv(native_path,dtype={"code":str},usecols=IDENTITY+["yearly_reset_eligibility_exit_date","ret20","ret20_percentile"])
    saved = pd.read_csv(ledger,dtype={"code":str},usecols=IDENTITY+["exit_date"])
    rows = native.merge(saved,on=IDENTITY,how="left",indicator=True,validate="one_to_one")
    ranked = native.groupby("signal_date").ret20.rank(pct=True,method="average")
    rank_delta = float((ranked-native.ret20_percentile).abs().max())
    flips = int((ranked.ge(.75)!=native.ret20_percentile.ge(.75)).sum())
    if rank_delta>1e-12 or flips:
        raise ValueError("retained native rank reproduction failed")
    if not (len(rows)==496969 and rows._merge.eq("both").all()
            and rows.yearly_reset_eligibility_exit_date.eq(rows.exit_date).all()):
        raise ValueError("retained native/Job80 identity and base exit mismatch")
    flags = pd.read_csv(registry,dtype={"code":str},usecols=KEY+["ca_admissible_by_tier"])
    early = flags.loc[flags.signal_date.eq(EXAMPLE)]
    after = rows.loc[rows.signal_date.eq(EXAMPLE)]
    counts = early.groupby("lane").size().to_dict()
    tier_counts = Counter(s for v in early.ca_admissible_by_tier for s in v.split("|"))
    if not (len(early)==324 and early.code.nunique()==323 and after.empty
            and all(x.endswith(":false") for x in tier_counts)):
        raise ValueError("near-seal generator witness drift")
    return dict(keys=IDENTITY,matched=len(rows),matching_base_exit_dates=len(rows),
                job80_other_rows=len(saved)-len(rows),
                retained_rank=dict(dates=native.signal_date.nunique(),rows=len(native),
                    max_absolute_error=rank_delta,select075_flips=flips,positive_rows=int(ranked.ge(.75).sum()),
                    denominator="Post-completion retained tier rows; missing candidates not assigned ranks"),
                native_lane_and_tier=[dict(lane=k[0],tier=k[1],rows=n) for k,n in rows.groupby(["lane","tier"]).size().items()],
                near_seal=dict(decision_date=EXAMPLE,prelabel_registry_rows=len(early),distinct_codes=early.code.nunique(),
                    counts_by_lane=counts,tier_ca_flags=tier_counts,retained_trade_rows=len(after),native_input_rows=len(after),
                    interpretation="One in-window session follows the signal. Future-complete outcome horizons cannot be observed. False aggregate admissibility is not proof of a corporate-action event or a unique per-row exclusion reason.",
                    first_stage="Retained source selection changes upstream of V5. Alternate target and P&L remain UNKNOWN."),
                source_sha256={p.relative_to(repo).as_posix():digest(p) for p in (native_path,ledger,registry)})


def book_states(repo,binding):
    fields=["date","main_entry_reason","main_entry_eligible","main_signal_present","research_feature_eligible",
            "source_cutoff","revenue_available_at"]
    rows, annual = [], defaultdict(Counter)
    for ref in binding["book_partitions"]:
        p = repo/ref["path"]
        if digest(p)!=ref["sha256"]:
            raise ValueError(f"book partition drift: {p.name}")
        book = pd.read_csv(p,usecols=fields,dtype={"date":str},low_memory=False)
        date = pd.to_datetime(book.date)
        clock = pd.to_datetime(book.revenue_available_at)
        if (clock.notna() & clock.gt(date)).any():
            raise ValueError("post-decision revenue in bound book")
        for day,frame in book.groupby("date",sort=True):
            reasons = Counter(frame.main_entry_reason)
            stat = dict(retained_rows=len(frame),main_signal_rows=int(frame.main_signal_present.sum()),
                eligible_feature_rows=int(frame.research_feature_eligible.sum()),
                main_eligible_rows=int(frame.main_entry_eligible.sum()),
                source_cutoff=sorted(set(frame.source_cutoff)),revenue_clock_rows=int(frame.revenue_available_at.notna().sum()))
            rows.append(dict(day=day,**stat,research_gate_reasons=reasons,
                             original_evaluated_zero="UNKNOWN",original_publication_vintage="UNKNOWN"))
            annual[day[:4]].update({k:v for k,v in stat.items() if k!="source_cutoff"})
            annual[day[:4]].update(reasons)
            annual[day[:4]]["book_dates"]+=1
            annual[day[:4]]["saved_zero_main_flag_dates"]+=int(stat["main_eligible_rows"]==0)
    if len(rows)!=2194:
        raise ValueError("book decision calendar drift")
    return dict(daily=rows,annual=annual,opening_snapshot=rows[0],
                reason_scope="Recorded book-generator dispositions, not contemporaneously complete evaluated/zero original decisions.")


if __name__=="__main__":
    p=ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,required=True)
    a=p.parse_args()
    repo=Path.cwd()
    out=a.out.resolve()
    if not out.is_relative_to(repo/"DATA/local"):
        raise ValueError("local output required")
    reg=repo/"RESULTS"/TASK/"EVIDENCE/preregistered-observation.json"
    if digest(reg)!=REG:
        raise ValueError("preregistration drift")
    out.mkdir(parents=True,exist_ok=True)
    binding=read(repo/BINDING_PATH)
    write(out/"native-source-inventory.json",dict(bound_book=book_states(repo,binding),
          generator_join=native_join(repo,binding),previous=provenance(repo),available_at_rules=binding["available_at_rules"],
          generator_sources={name:digest(repo/name,normalize=True) for name in (
              "CODE/research/job4_opportunity_book.py","CODE/research/run_job4_im_addreduce_lifecycle.py",
              "CODE/job1/run_job79r_profit_hold_exit.py","CODE/job1/job80r_final_contract.py")},
          uses_2026_outcomes=False,formal_source_vintage="UNKNOWN"))
    print("Native source inventory and lineage join verified")
