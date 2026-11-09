"""Audit accepted-lot and successful-epoch witnesses in the saved held250 control."""

import argparse
import ast
from collections import defaultdict
import csv
from decimal import Decimal
import gzip
import json
from pathlib import Path

from CODE.job5.replay_v5_dynamic_35bps import digest
from CODE.job5.replay_v5_preopen_35bps import write


MANIFEST = Path("RESULTS/JOB4-JOB45-CLOSURE-EXECUTION-EFFICIENCY-20261005/r5-held-routine-comparison.json")
DATA = Path("DATA/derived/job45_execution_efficiency_20261005/r5_held_routine_normal10")
MANIFEST_SHA = "4c253b9f1092f852a1f2d5da25c8982f6f558703627586ad7b6dc27e5114778a"
WITNESSES = {"2018-01-02","2018-01-03","2023-05-25","2023-05-26","2024-04-22"}


def verify(repo):
    assert digest(repo/MANIFEST)==MANIFEST_SHA
    manifest=json.loads((repo/MANIFEST).read_bytes())
    pins={r["path"]:r["sha256_provenance"]["sha256"] for r in manifest["data_catalog"]}
    used={MANIFEST.as_posix():MANIFEST_SHA}

    def rows(name):
        path=DATA/(name+".csv.gz")
        sha=digest(repo/path)
        assert sha==pins[path.as_posix()]
        used[path.as_posix()]=sha
        with gzip.open(repo/path,"rt",encoding="utf8",newline="") as stream:
            return list(csv.DictReader(stream))

    diag,actions,accepted,daily,promotions=map(rows,("pre_seam_diagnostics","actions","accepted","daily","promotions"))
    identities={r["identity"] for r in accepted}
    assert len(identities)==len(accepted)
    lots=[lot for a in actions for lot in (ast.literal_eval(a["lot_ids"]) if a["lot_ids"] else [a["lot_id"]])]
    distinct=set(lots)
    assert all(lot.rsplit("::",2)[0] in identities for lot in distinct)
    assert all(p["lot_id"] in distinct and p["accepted_identity_preserved"]==p["lot_id"].rsplit("::",2)[0]
               and p["native_lifecycle_identity"] in identities for p in promotions)
    by_day=defaultdict(list)
    for a in actions:
        by_day[a["execution_date"]].append(a)
    held={"ADD","RANK_DEMOTION_REDUCE"}
    last=None
    resets,entry_only=0,0
    events={}
    for epoch,d in enumerate(diag):
        day=d["execution_date"][:10]
        prior=d["previous_actual_routine_execution_session"]
        age=0 if last is None else epoch-last
        assert int(d["session"])==epoch and (Decimal(prior) if prior else None)==last
        assert int(d["routine_execution_age"])==age
        eligible={r["code"] for r in json.loads(d["target_vector_json"])
                  if r["reason"] in held and r["current_weight"]>0}
        actual=[a["code"] for a in by_day[day] if a["reason"] in held and a["code"] in eligible]
        if day in WITNESSES:
            events[day]=dict(epoch=epoch,age=age,previous_reset=last,
                             gross_bps=d["routine_portfolio_delta_bps"],reset_symbols=actual,
                             action_reasons=[a["reason"] for a in by_day[day]])
        if actual:
            last,resets=epoch,resets+1
        elif any(a["reason"] in {"NEW_ENTRY","REPLACEMENT"} for a in by_day[day]):
            entry_only+=1
    assert len(diag)==2193 and len(daily)==2194 and resets==1320 and entry_only==307
    return dict(identity="JOB45_FIXED_V5::HELD_ROUTINE_GROSS_DELTA_250::V1",
                evidence_tier="PIT_PROXY_RESEARCH_ONLY",friction_bps_per_side=10,rows=len(daily),
                successful_epochs=len(diag),held_reset_epochs=resets,entry_or_replacement_only_epochs=entry_only,
                accepted_identities=len(identities),references=len(lots),distinct_lots=len(distinct),
                promotion_links=len(promotions),witnesses=events,inputs_sha256=used,
                remaining="Historical carried wallet only. Formal 2018 fresh MAIN and Select075, same-clock 35 bps integer funded orders and 2023-05-25 paired inputs remain UNKNOWN.")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out",type=Path,default=Path("DATA/local/held250-epoch-witness.json"))
    a=p.parse_args()
    print(write(a.out,verify(Path.cwd())))
