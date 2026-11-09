"""Observe the bound legacy V5 engine without modifying its execution or archives."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from copy import copy, deepcopy
from hashlib import sha256
import json
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from CODE.job5.replay_v5_dynamic_35bps import DEFINITION, IDENTITY, OUTPUT, REFERENCE, digest, read, verify_bindings
from CODE.job5.replay_v5_preopen_35bps import write
from CODE.research import job4_rotation_replay as engine
from CODE.research.job4_capital_auction import AuctionInfeasible
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_feasible_band import FeasibleBandChain

TASK = "JOB5-NATIVE-V5-SOURCE-FIDELITY-20261109"
REG = "60c883335a444c6829bfe1d19c0d046f7648ff0e6dbb92ee69bd8c8adf78a470"
ARCHIVE = "e598e2c991203c6f4ebe7bf8386467bbb0bb5d733eb0e12365148647895c707e"
SPECIAL = {"2017-03-14","2017-03-15","2018-01-02","2018-01-03","2019-05-14","2023-05-25","2025-02-06"}
SCORE_INPUTS = ["code","M_ret20","M_green_interaction","i_revenue_available",
                "i_revenue_confirmed","research_feature_eligible","tier_identity"]
TARGETS = ["code","target_weight","reason","target_pool"]


class SizingBoundary(Exception):
    """End a dependency observation before sizing or posting a trial action."""


def fingerprint(value):
    return sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()


def frame_hash(frame, fields):
    data = pd.util.hash_pandas_object(frame[fields], index=False).to_numpy(dtype="<u8")
    return sha256(data.tobytes()).hexdigest()


def wallet_quantities(wallet):
    quantities = defaultdict(float)
    for lot in wallet["lots"]:
        quantities[lot["accepted"]["code"]] += lot["quantity"]
    return dict(quantities)


class Observer:
    def __init__(self):
        self.mode = None
        self.row = None
        self.close = engine.close_lots
        self.score = engine.score_observations
        self.target = engine.integrated_targets
        self.size = engine.rebalance_wallet

    def start(self, mode):
        self.mode = mode
        self.row = dict(exit=[], score=[], targets=[], sizing=[])
        return self.row

    def exit_lots(self, wallet, ids, prices, **params):
        result = self.close(wallet, ids, prices, **params)
        self.row["exit"].append(dict(
            requested=list(ids), executed=[x["lot_id"] for x in result["events"]],
            pending=result["pending_lot_ids"], prices_digest=fingerprint(prices), positive_opens=len(prices),
            cash_before=wallet["cash"], post_exit_cash=result["wallet"]["cash"],
            post_exit_lots=len(result["wallet"]["lots"]), post_exit_wallet=fingerprint(result["wallet"])))
        return result

    def score_rows(self, frame, **params):
        score = self.score(frame, **params)
        scored = frame.assign(observed_score=score)
        static = frame["research_feature_eligible"]
        self.row["score"].append(dict(
            rows=len(frame), eligible_features=int(static.sum()), main_after_clock=int(frame.main_entry_eligible.sum()),
            legal_after_exit=int(frame.legal.sum()), open_tradable=int(frame.tradable.sum()),
            score_input=frame_hash(frame,SCORE_INPUTS), score_output=frame_hash(scored,["code","observed_score"]),
            static_score_output=frame_hash(scored.loc[static],["code","observed_score"]),
            effective_main=frame_hash(frame.loc[frame.main_entry_eligible],["code","tier_identity"]),
            current_weights=frame_hash(frame.loc[frame.current_weight.gt(0)],["code","current_weight","current_pool"])))
        return score

    def target_rows(self, frame, **params):
        target = self.target(frame, **params)
        chosen = target["targets"]
        weights = {r.code:float(r.target_weight) for r in chosen.itertuples() if r.target_weight>0}
        self.row["targets"].append(dict(
            digest=frame_hash(chosen,TARGETS), positive_targets=weights, routing=target["routing_phase"],
            cap=params["cap"], promotion_codes=target["promotion_codes"]))
        return target

    def size_wallet(self, wallet, targets, prices, **params):
        shape = dict(post_exit_cash=wallet["cash"], priced_inputs=fingerprint(prices),
                     band=params["no_trade_band_bps"], target_digest=frame_hash(targets,TARGETS),
                     accepted_count=len(params["accepted_identities"]))
        self.row["sizing"].append(shape)
        if self.mode != "actual":
            raise SizingBoundary
        result = self.size(wallet, targets, prices, **params)
        shape.update(action_count=len(result["actions"]), post_size_cash=result["wallet"]["cash"],
                     actions_sha256=fingerprint(result["actions"]),
                     gross=float(sum(a["notional"] for a in result["actions"])))
        return result


def probe(observer, chain, previous, current, mode):
    clone = copy(chain)
    # The probe ends before sizing and the engine writes no other chain-owned state
    # upstream, except its projected wallet and optional boundary carry.
    clone.wallet = deepcopy(chain.wallet)
    clone.carries = list(chain.carries)
    masked = current.copy()
    masked["open"] = float("nan") if mode == "hidden" else masked.open.where(
        ~pd.to_numeric(masked.open,errors="coerce").gt(0),pd.to_numeric(masked.open,errors="coerce")*1.01)
    data = observer.start(mode)
    try:
        clone.step(previous, masked)
    except SizingBoundary:
        data["stop"] = "BEFORE_REBALANCE"
    except AuctionInfeasible as exc:
        data["stop"] = str(exc)
    else:
        raise AssertionError("dependency probe unexpectedly completed a session")
    return data


def comparable(actual, observation):
    x, y = actual["score"][-1], observation["score"][-1]
    a, b = actual["exit"][-1], observation["exit"][-1]
    return dict(
        requested_exit_identical=a["requested"]==b["requested"],
        routed_exit_identical=a["executed"]==b["executed"],
        post_exit_wallet_identical=a["post_exit_wallet"]==b["post_exit_wallet"],
        feature_score_identical=x["static_score_output"]==y["static_score_output"],
        all_row_score_identical=x["score_output"]==y["score_output"],
        main_identities_identical=x["effective_main"]==y["effective_main"],
        opening_weights_identical=x["current_weights"]==y["current_weights"],
        tradable_count_identical=x["open_tradable"]==y["open_tradable"],
        target_identical=(actual["targets"][-1]["digest"]==observation["targets"][-1]["digest"]
                          if observation["targets"] else None),
        positive_targets_identical=(actual["targets"][-1]["positive_targets"]==observation["targets"][-1]["positive_targets"]
                                     if observation["targets"] else None),
        sizing_price_inputs_identical=(actual["sizing"][-1]["priced_inputs"]==observation["sizing"][-1]["priced_inputs"]
                                       if observation["sizing"] else None))


def run(repo, out):
    reg = repo/"RESULTS"/TASK/"EVIDENCE/preregistered-observation.json"
    if digest(reg)!=REG:
        raise ValueError("preregistration drift")
    archive_path = repo/OUTPUT/"legacy-replay.json"
    if digest(archive_path)!=ARCHIVE:
        raise ValueError("original archive drift")
    archive = read(archive_path)
    definition = read(repo/DEFINITION)
    case, = [x for x in definition["protocol"]["cases"] if x["cell"]["identity"]==IDENTITY and x["cost_bps"]==10]
    binding = read(repo/engine.BINDING_PATH)
    refs = [dict(x,hash_mode="RAW_BYTES") for x in binding["book_partitions"]]
    pins = verify_bindings(repo,definition["input_references"]+binding["source_bindings"]+refs)
    pins.update({str(path.as_posix()):digest(repo/path,normalize=True) for path in (DEFINITION,REFERENCE)})
    if pins!=archive["source_sha256"]:
        raise ValueError("reproduction source binding set differs")
    records, events, books, frames = engine.verified_sources(repo)
    records = causal_exit_records(records)
    chain = FeasibleBandChain(case["cell"],records,events,books,cost_bps=35.,excluded_codes=case.get("excluded_codes",()))
    observer = Observer()
    rows, positions, previous = [], [], None
    summaries = defaultdict(lambda: defaultdict(Counter))
    with patch.multiple(engine,close_lots=observer.exit_lots,score_observations=observer.score_rows,
                        integrated_targets=observer.target_rows,rebalance_wallet=observer.size_wallet):
        for frame in frames():
            day = frame.date.iloc[0].date().isoformat()
            idx = len(positions)
            if previous is None:
                chain.start(frame)
                rows.append(dict(day=day,phase="INITIAL_CASH",prior_state=chain._wallet_hash()))
            else:
                signal = previous.date.iloc[0].date().isoformat()
                before = chain._wallet_hash()
                hidden = probe(observer,chain,previous,frame,"hidden")
                varied = (probe(observer,chain,previous,frame,"varied")
                          if signal[:4]!=day[:4] or day in SPECIAL else None)
                if chain._wallet_hash()!=before:
                    raise AssertionError("probe mutated original wallet")
                actual = observer.start("actual")
                offset = len(chain.actions)
                chain.step(previous,frame)
                comparisons = {"hidden":comparable(actual,hidden)}
                if varied is not None:
                    comparisons["varied"] = comparable(actual,varied)
                for mode, values in comparisons.items():
                    for year in (day[:4],"full"):
                        counts = summaries[year][mode]
                        counts["dates"] += 1
                        for field, val in values.items():
                            counts[field+("_not_reached" if val is None else "_same" if val else "_different")] += 1
                actions = chain.actions[offset:]
                rows.append(dict(day=day,decision_close=signal,prior_state=before,
                    source_rows=len(previous),source_main_flags=int(previous.main_entry_eligible.sum()),
                    source_main_codes=previous.loc[previous.main_entry_eligible,"code"].tolist(),
                    source_feature_sha256=frame_hash(previous,SCORE_INPUTS+["main_entry_eligible"]),
                    source_G_state=previous.G_state.fillna("MISSING").iloc[0],
                    actual=actual, hidden=hidden, varied=varied, comparison=comparisons,
                    action_count=len(actions),ordered_action_hash=fingerprint(actions),
                    closing_wallet_sha256=chain._wallet_hash(),closing_cash=chain.wallet["cash"],
                    closing_nav=chain.daily[-1]["nav"],band_fallback=chain.daily[-1]["g_band_fallback"]))
            quantities = wallet_quantities(chain.wallet)
            position = {"date":day,"positions":quantities}
            if (chain.daily[-1]!=archive["daily"][idx] or position!=archive["positions_by_date"][idx]):
                raise AssertionError(f"daily or position parity failed {day}")
            positions.append(position)
            previous = frame
            if (idx+1)%250==0:
                print(f"Verified {idx+1} archived sessions through {day}",flush=True)
    output = chain.output()
    for name, data in output.items():
        if data!=archive[name]:
            raise AssertionError(f"archive {name} drift")
    if positions!=archive["positions_by_date"] or len(rows)!=2194:
        raise AssertionError("incomplete archive parity")
    write(out/"native-clock-trace.json",rows)
    write(out/"parity-and-dependency.json",dict(
        archive_sha256=ARCHIVE,source_bindings=pins,exact_fields=sorted(output.keys()|{"positions_by_date"}),
        account_sessions=len(rows),ordered_actions=len(output["actions"]),year_boundaries=len(output["year_boundary_carries"]),
        admission_metadata=Counter(r["identity"].split("::",1)[0] for r in output["accepted_metadata"]),
        promotion_events=len(output["promotion_events"]),
        legacy_exit_reason_actions=sum(r["reason"]=="EXIT" for r in output["actions"]),
        native_exit_routed_lots=sum(len(r["actual"]["exit"][-1]["executed"]) for r in rows if "actual" in r),
        year_boundary_proofs=output["year_boundary_carries"],final_wallet_sha256=chain._wallet_hash(),
        final_nav=output["daily"][-1]["nav"], dependency=summaries,
        historical_intermediate_parity="UNKNOWN; these traces are observational reproductions, not original archived intermediate rows",
        executable_matched_arm="UNKNOWN; no supported causal prior-open route, sizing and reserve inputs for the same state",
        exploratory_probes_posted_actions=0,uses_2026_outcomes=False))
    print("Exact native archive parity and observation receipt saved",flush=True)


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    repo=Path.cwd()
    out=args.out.resolve()
    if not out.is_relative_to(repo/"DATA/local"):
        raise ValueError("output must stay under DATA/local")
    out.mkdir(parents=True,exist_ok=True)
    run(repo,out)
