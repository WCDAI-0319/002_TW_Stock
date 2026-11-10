"""Bind the archived result, independently compare account paths, and rank residual claims."""
from argparse import ArgumentParser
from collections import defaultdict
from decimal import Decimal as D, getcontext
from hashlib import sha256
from pathlib import Path
import gzip
import json

from CODE.job5.native_v5_t2_material_reconciliation import HALT, RESUME, TASK
from CODE.job5.native_v5_t2_continuation import read_checkpoint
from CODE.job5.native_v5_t2_only import metrics
from CODE.job5.replay_v5_preopen_35bps import write
from CODE.research.job4_opportunity_book import load_book
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_replay import verified_sources

getcontext().prec = 60
ROOT = Path("RESULTS/JOB5-J50-NATIVE-V5-T2-CUSTODY-FULLWINDOW-20261110/EVIDENCE")
CAP = RESUME+"/3071/CAPITAL"
FORK = "2019-07-17"
ARMS = ("legacy", "t2")
parser = ArgumentParser(description=__doc__)
parser.add_argument("root",type=Path)
root = parser.parse_args().root
read=lambda p:json.loads(p.read_bytes())

def ledger(p):
    return json.loads(gzip.decompress((p/"paired-ledger.json.gz").read_bytes()))

def by_day(rows, field):
    groups = defaultdict(list)
    for row in rows:
        groups[row[field]].append(row)
    return groups

def verify_prefix(left,right,through):
    for key,field in (("ledger","date"),("positions","date"),("actions","execution_date"),("rights","date")):
        for arm in ARMS:
            a,b=([r for r in source[key][arm] if r[field]<=through] for source in (left,right))
            assert a==b, (key,arm,through)
    for key in ("orders","postings"):
        a,b=([r for r in source[key] if r["date"]<=through] for source in (left,right))
        assert a==b, (key,through)

archived_index = read(ROOT/"artifact-index.json")
old_raw = (ROOT/"paired-ledger.json.gz").read_bytes()
assert sha256(old_raw).hexdigest() == archived_index["files"]["paired-ledger.json.gz"]["sha256"]
archived = json.loads(gzip.decompress(old_raw))
shared, only, combined = (ledger(root/name) for name in ("shared","3071-only","consolidated"))
for new in (only, combined):
    assert new["summary"]["coverage"] == 2194 and new["summary"]["boundary"] is None
    verify_prefix(shared,new,FORK)
verify_prefix(archived,shared,"2017-11-24")
assert all([r["date"] for r in x["ledger"]["legacy"]] == [r["date"] for r in archived["ledger"]["legacy"]]
           for x in (only,combined))

# Actual prior-close lot/valuation decisions come from the same pinned native book.
book2017 = load_book(Path.cwd(), 2017)
quote = book2017.loc[(book2017["code"]=="3071") & (book2017["date"].dt.strftime("%Y-%m-%d")==RESUME)]
assert len(quote)==1 and quote.iloc[0]["open"]>0 and quote.iloc[0]["close"]>0
opening, closing = (D(str(quote.iloc[0][key])) for key in ("open","close"))
records = causal_exit_records(verified_sources(Path.cwd())[0])
policy = read(TASK/"EVIDENCE/source-policy.json")
new_terms = {r["date"]+"/"+r["code"]:r["term"] for r in policy["new_stock_terms"]}
prior = {row["event"]:row for row in policy["prior_26_screen"]}
prior_issuer = {(row["date"],row["code"]):row for row in read(ROOT/"official-exposure-review.json")}
ranked = defaultdict(dict)
witness = {}
checks = {}
for name, data in (("3071-only",only),("consolidated",combined)):
    location = root/name
    receipt = read(location/"checkpoint-receipt.json")
    state = read_checkpoint(location/"paired-checkpoint.pkl.gz", receipt["checkpoint_sha256"])
    checks[name] = {}
    for arm in ARMS:
        chain = state["chains"][arm]
        assert len(chain["carries"])==8 and all(
            row["exact_wallet_state_preserved"] and row["cash_injections"]==0 for row in chain["carries"])
        assert all(r["cash_injections"]==0 for r in chain["daily"])
        assert [r["G_cap"] for r in chain["daily"]]==[r["g_cap"] for r in data["ledger"][arm]]
        assert max(row.get("max_holdings_during_execution",0) for row in chain["daily"])<=15
        assert all(r["decision_date"]<r["execution_date"] for r in data["actions"][arm])
        exit_count = 0
        for row in data["actions"][arm]:
            if row.get("reason")!="EXIT" or "lot_id" not in row:
                continue
            exit_count += 1
            identity = chain["promotions"].get(row["lot_id"],row.get("accepted_identity"))
            if identity in records:
                assert records[identity]["release_date"].date().isoformat()<=row["execution_date"]
        checks[name][arm] = dict(year_boundary_carries=8, native_lot_exits=exit_count,
                                 cap_matches_native=True)
    del state

def first_change(a,b,arm,key,date_field):
    aa,bb = (by_day(x[key][arm],date_field) for x in (a,b))
    for day in sorted(aa.keys()|bb.keys()):
        if aa[day]!=bb[day]:
            return dict(date=day, before=aa[day], after=bb[day])
    return None

def terminal_nav(s,arm):
    return s["summary"]["arms"][arm]["nav"]

for arm in ARMS:
    cap = [r for r in combined["rights"][arm] if r["kind"]=="CAPITAL_CONVERSION_PREOPEN" and r["key"]==CAP]
    old_positions = {r["date"]:r["positions"] for r in combined["positions"][arm]}
    held = D(str(old_positions["2017-11-15"].get("3071",0)))
    assert not [r for r in combined["actions"][arm] if r["code"]=="3071" and HALT<=r["execution_date"]<RESUME]
    assert all(D(str(r.get("3071",0)))==held for day,r in old_positions.items() if HALT<=day<RESUME)
    refund = combined["custody"][arm]["pending"].get(CAP+"/REFUND")
    if held:
        event, = cap
        gross = held*D("1.4982")
        whole = int(held*D(".85018"))
        assert abs(D(event["old_quantity"])-held)<D("1e-7") and event["new_quantity"]==whole
        assert abs(D(refund["cash"])-gross)<D("1e-7") and refund["fractional_units"] is None
        assert combined["custody"][arm]["pending"][CAP]["cash"] is None
        mechanical = dict(old_qty=str(held), new_qty=whole, old_last_close="2017-11-15",
            first_new_open=str(opening), same_open_stock_change=str((whole-held)*opening),
            first_new_close=str(closing), same_close_stock_change=str((whole-held)*closing),
            known_gross_receivable=str(gross), close_fixed_orders_combined_change=str((whole-held)*closing+gross),
            no_spendable_refund=True, fractional_quantity=event["fraction"])
    else:
        assert not cap and refund is None
        mechanical = {"old_qty":"0","exposure":"NO_OLD_LOTS"}
    days = combined["ledger"][arm]
    g_over = [r["date"] for r in days if (r["open_stock_fraction"] or 0)>r["g_cap"]+1e-8]
    assert all(r["decision_date"] < r["execution_date"] for r in combined["actions"][arm])
    assert max(len(r["positions"]) for r in combined["positions"][arm]) <= 15
    mark_by_day = defaultdict(lambda:D(0))
    daily = by_day(combined["custody"][arm]["restricted_daily"],"key")
    for rows in daily.values():
        for r in rows:
            assert r["mark_date"] is None or r["mark_date"]<=r["date"]
            mark_by_day[r["date"]] += D(r["value"] or 0)+D(r.get("cash_claim") or 0)
    action_by_code = by_day(combined["actions"][arm],"code")
    journals = combined["rights"][arm]
    delivery_witnesses = {}
    for key,term in new_terms.items():
        matched = [r for r in journals if r.get("key")==key]
        recognition = [r for r in matched if r["kind"]=="RECOGNIZE"]
        if not recognition:
            continue
        r, = recognition
        whole = int(D(r["eligible_qty"])*D(term["stock"]))
        assert r["whole"]==whole and r["fraction_cash"] is None
        release = [r for r in matched if r["kind"]=="STOCK_RELEASE_CLOSE"]
        if whole:
            row, = release
            assert row["date"]>=term["delivery"] and row["whole"]==whole
        else:
            assert not release
        delivery_witnesses[key]=dict(recognition=r,release=release,tdcc_delivery=term["delivery"])
    for key, claim in combined["custody"][arm]["pending"].items():
        day,code = key.split("/")[:2]
        rows = daily[key]
        assert rows[0]["date"]==day and rows[-1]["date"]=="2025-12-31"
        values = [D(r["value"] or 0)+D(r.get("cash_claim") or 0) for r in rows
                  if r["value"] is not None or r.get("cash_claim") is not None]
        assert not [r for r in journals if r.get("key")==key and r["kind"] in {
            "CASH_CLOSE","FRACTION_CASH_CLOSE","STOCK_RELEASE_CLOSE","TDCC_CREDIT_CLOSE"}]
        last = rows[-1]
        terminal = None if last["value"] is None and last.get("cash_claim") is None else (
            D(last["value"] or 0)+D(last.get("cash_claim") or 0))
        ordinary = [r for r in action_by_code[code] if r["execution_date"]>=day]
        ranked[key][arm] = dict(claim=claim, peak_known_nav=str(max(values)) if values else None,
            terminal_known_nav=terminal, stale_mark_days=sum(r["stale"] and r["value"] is not None for r in rows),
            ordinary_action_count=len(ordinary), ordinary_exit_count=sum(r.get("reason")=="EXIT" for r in ordinary),
            claim_cash_or_orders=0, unbounded_order_path="UNKNOWN")
    cert = [r for r in journals if r.get("code")=="2027" and r["kind"]=="OPTION_PAID"]
    lineage = []
    if cert:
        paid, = cert
        units = paid["units"]
        for event_type, date in (("CERTIFICATE_CUSTODY_CREDIT","2018-10-18"),
                                ("CERTIFICATE_CONVERT_CLOSE","2018-11-08")):
            r, = [r for r in journals if r["kind"]==event_type]
            assert r["units"]==units and r["date"]==date
        release, = [r for r in journals if r["kind"]=="STOCK_RELEASE_CLOSE" and
                    r.get("key")=="2018-08-24/2027/PAID"]
        assert release["whole"]==units and release["date"]>="2018-11-08"
        allocated = combined["custody"][arm]["lineage"]
        assert abs(sum(lot["quantity"] for lot,_ in allocated)-units)<1e-7
        for lot,promotion in allocated:
            identity=promotion or lot["accepted"]["identity"]
            clock=records[identity]["release_date"].date().isoformat() if identity in records else None
            actions = [r for r in action_by_code["2027"] if r.get("lot_id")==lot["lot_id"]
                       or lot["lot_id"] in r.get("lot_ids",())]
            assert all(r["execution_date"]>release["date"] for r in actions)
            if clock:
                assert all(r["execution_date"]>=clock for r in actions if r.get("reason")=="EXIT")
            lineage.append(dict(id=lot["lot_id"],quantity=lot["quantity"],exit_clock=clock,
                                exit_due_by_release=bool(clock and clock<=release["date"]),
                                first_ordinary_action=actions[0] if actions else None))
    stripped=metrics([dict(r,nav=r["nav"]-float(mark_by_day[r["date"]])) for r in days])
    witness[arm]=dict(
        fixed_order_3071=mechanical, certificate_payments=cert, certificate_lineage=lineage,
        verified_new_deliveries=delivery_witnesses,
        source_open_g_exceedance_days=g_over, current_nav=terminal_nav(combined,arm),
        same_orders_excluding_recorded_restricted_marks=stripped,
        archive_to_3071_nav_delta=terminal_nav(only,arm)-terminal_nav(archived,arm),
        batch_after_3071_nav_delta=terminal_nav(combined,arm)-terminal_nav(only,arm),
        first_3071_account_change=first_change(archived,only,arm,"ledger","date"),
        first_3071_trade_change=first_change(archived,only,arm,"actions","execution_date"),
        first_batch_account_change=first_change(only,combined,arm,"ledger","date"),
        first_batch_trade_change=first_change(only,combined,arm,"actions","execution_date"))

assert [r["g_cap"] for r in combined["ledger"]["legacy"]]==[r["g_cap"] for r in combined["ledger"]["t2"]]
entries=[]
for key,arms in ranked.items():
    day,code=key.split("/")[:2]
    peak=max((D(r["peak_known_nav"] or 0) for r in arms.values()))
    issuer_clock = None
    if (day,code)==("2019-12-30","6276"):
        issuer_clock = dict(aggregate_refund="2020-01-03",
            source="https://antec.com/documents/investor2/2020%E8%AD%B0%E4%BA%8B%E6%89%8B%E5%86%8A.pdf",
            limitation="Issuer retrospective aggregate evidence. Individual availability and rounding unconfirmed.")
    entries.append(dict(event=key,arms=arms,peak_known_nav=str(peak),
                       prior_exposure=prior.get(key), prior_issuer_source=prior_issuer.get((day,code)),
                       supplemental_issuer_clock=issuer_clock))
entries.sort(key=lambda r:(-D(r["peak_known_nav"]),r["event"]))
write(root/"reconciliation.json",dict(prefix_through="2017-08-30",prefix_sessions=161,
    first_archive_difference_checked_after="2017-11-24",shared_fork=FORK,
    shared_sessions=shared["summary"]["coverage"],arms=witness,lifecycle_checks=checks,
    prior_source_commit="2f8f0cc9e05d703d9067d7e941c9153f40853948",prior_ci_run="42788641186"))
write(root/"exception-register.json",dict(events=entries,prior_26_screen=policy["prior_26_screen"],
    pricing_note="Missing amounts remain null. Known modeled receivable marks are not spendable. Missing path effects are unbounded.",
    certificates={arm:witness[arm]["certificate_lineage"] for arm in ARMS}))
