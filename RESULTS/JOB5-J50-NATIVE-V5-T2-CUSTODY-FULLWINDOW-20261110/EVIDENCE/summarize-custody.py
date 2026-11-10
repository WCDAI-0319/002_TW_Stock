"""Summarize custody exposure and verify the original V5 lifecycle on saved ledgers."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from hashlib import sha256
import gzip
import json
import pickle

from CODE.job5.native_v5_t2_custody_fullwindow import CONVERSION, CREDIT
from CODE.job5.native_v5_t2_only import metrics
from CODE.job5.replay_v5_preopen_35bps import write
from CODE.research.job4_rotation_exit_clock import causal_exit_records
from CODE.research.job4_rotation_replay import verified_sources

parser = ArgumentParser(description=__doc__)
parser.add_argument("root", type=Path)
args = parser.parse_args()
root = args.root
ledger = json.loads(gzip.decompress((root / "paired-ledger.json.gz").read_bytes()))
packed = (root / "paired-checkpoint.pkl.gz").read_bytes()
receipt = json.loads((root / "checkpoint-receipt.json").read_bytes())
assert sha256(packed).hexdigest() == receipt["checkpoint_sha256"]
# Only load the hash-bound checkpoint created by this trusted local replay.
state = pickle.loads(gzip.decompress(packed))
assert ledger["summary"]["coverage"] == 2194 and state["through"] == "2025-12-31"
native_records, _, _, _ = verified_sources(Path.cwd())
records = causal_exit_records(native_records)
candidates = json.loads(Path(
    "RESULTS/JOB5-J50-OVERALL-BASELINE-COMPLETION-20261109/EVIDENCE/corporate-source-manifest.json"
).read_bytes())
prior_terms = {(r["ex"], r["code"]): r for r in candidates["sample_manual_entitlements"]}
evidence = Path(__file__).resolve().parent
source_rows = {(r["date"], r["code"]): r for r in json.loads((evidence/"official-exposure-review.json").read_bytes())}
capital_screen = json.loads((evidence/"capital-event-screen.json").read_bytes())
terms = {r["date"]+"/"+r["code"]: r["term"] for r in json.loads((evidence/"supplement.json").read_bytes())}
report, exceptions, lifecycle = {}, defaultdict(dict), {}
for arm, book in ledger["custody"].items():
    chain = state["chains"][arm]
    dates = [row["date"] for row in ledger["ledger"][arm]]
    indexes = {day: i for i, day in enumerate(dates)}
    actions = ledger["actions"][arm]
    by_code = defaultdict(list)
    for row in actions:
        assert row["decision_date"] < row["execution_date"]
        by_code[row["code"]].append(row)
        if row.get("reason") == "EXIT" and "lot_id" in row:
            # Main promotions keep the immutable accepted identity as well.
            promotions = chain["promotions"]
            lot_id = row["lot_id"]
            identity = promotions.get(lot_id, row.get("accepted_identity"))
            if identity in records:
                assert records[identity]["release_date"].date().isoformat() <= row["execution_date"]
    carries = chain["carries"]
    assert len(carries) == 8 and all(row["exact_wallet_state_preserved"] and row["cash_injections"] == 0
                                     for row in carries)
    assert all(row["cash_injections"] == 0 for row in chain["daily"])
    assert [r["G_cap"] for r in chain["daily"]] == [r["g_cap"] for r in ledger["ledger"][arm]]
    assert max(row.get("max_holdings_during_execution", 0) for row in chain["daily"]) <= 15
    daily = defaultdict(list)
    for row in book["restricted_daily"]:
        if row["mark_date"] is not None:
            assert row["mark_date"] <= row["date"]
        daily[row["key"]].append(row)
    certificate = [r for rows in daily.values() for r in rows
                   if r["status"] == "PAID_CERTIFICATE_RESTRICTED" and r["code"] == "2027"]
    units = 438 if arm == "legacy" else 442
    assert [r["date"] for r in certificate] == dates[indexes[CREDIT]:indexes[CONVERSION]]
    for row in certificate:
        assert row["units"] == units and D(row["value"]) == D(units) * D(str(row["mark"]))
    journal = ledger["rights"][arm]
    supplemental = {}
    for row in journal:
        key = row.get("key")
        if row["kind"] != "RECOGNIZE" or key not in terms:
            continue
        term = terms[key]
        assert term["filing"]["filing"] < row["date"]
        assert int(D(row["eligible_qty"])*D(term["cash"])) == D(row["cash"])
        assert int(D(row["eligible_qty"])*D(term["stock"])) == row["whole"]
        following = [r for r in journal if r.get("key") == key]
        cash = [r for r in following if r["kind"] == "CASH_CLOSE"]
        stock = [r for r in following if r["kind"] == "STOCK_RELEASE_CLOSE"]
        if D(row["cash"]):
            assert len(cash) == 1 and cash[0]["date"] == term["pay"] and cash[0]["cash"] == row["cash"]
        if row["whole"]:
            assert len(stock) == 1 and stock[0]["date"] >= term["delivery"] and stock[0]["whole"] == row["whole"]
        assert all(r["kind"] != "FRACTION_CASH_CLOSE" for r in following)
        supplemental[key] = dict(recognition=row, cash=cash, stock=stock)
    assert [r["date"] for r in journal if r["kind"] == "CERTIFICATE_CUSTODY_CREDIT"] == [CREDIT]
    assert [r["date"] for r in journal if r["kind"] == "CERTIFICATE_CONVERT_CLOSE"] == [CONVERSION]
    releases = [r for r in journal if r.get("key") == "2018-08-24/2027/PAID"
                and r["kind"] == "STOCK_RELEASE_CLOSE"]
    assert len(releases) == 1 and releases[0]["whole"] == units and releases[0]["date"] >= CONVERSION
    assert abs(sum(row[0]["quantity"] for row in book["lineage"]) - units) < 1e-7
    inherited = []
    for lot, promotion in book["lineage"]:
        identity = promotion or lot["accepted"]["identity"]
        record = records.get(identity)
        clock = record["release_date"].date().isoformat() if record else None
        due_in_custody = [day for day in dates if clock and clock <= day <= releases[0]["date"] and day >= CREDIT]
        affected = [r for r in by_code["2027"] if lot["lot_id"] == r.get("lot_id")
                    or lot["lot_id"] in r.get("lot_ids", ())]
        assert all(r["execution_date"] > releases[0]["date"] for r in affected)
        inherited.append(dict(lot_id=lot["lot_id"], quantity=lot["quantity"], native_exit_clock=clock,
                              due_while_locked=due_in_custody, first_ordinary_action=affected[0] if affected else None))
    lifecycle[arm] = dict(units=units, paid_ntd=units*42, window_first=certificate[0],
                          window_last=certificate[-1], stale_days=sum(r["stale"] for r in certificate),
                          min_nav_mark=str(min(D(r["value"]) for r in certificate)),
                          max_nav_mark=str(max(D(r["value"]) for r in certificate)),
                          release=releases[0], lineage=inherited, year_boundary_carries=carries,
                          ordinary_no_buying_power_before_sale=True)
    for key, pending in book["pending"].items():
        day, code = key.split("/")[:2]
        rows = daily[key]
        assert rows and rows[0]["date"] == day and rows[-1]["date"] == state["through"]
        values = [D(r["value"]) + D(r["cash_claim"] or 0) if r["value"] is not None else
                  D(r["cash_claim"] or 0) if r["cash_claim"] is not None else None for r in rows]
        known = [v for v in values if v is not None]
        assert not any(r.get("key") == key and r["kind"] in ("CASH_CLOSE", "TDCC_CREDIT_CLOSE",
                       "STOCK_RELEASE_CLOSE", "FRACTION_CASH_CLOSE") for r in journal)
        terminal = rows[-1]
        ordinary = [row for row in by_code[code] if row["execution_date"] >= day]
        wallet_nav = D(str(ledger["ledger"][arm][indexes[day]]["nav"]))
        exceptions[key][arm] = dict(
            pending=pending, peak_known_nav_ntd=str(max(known)) if known else None,
            peak_known_pct_of_ex_date_nav=float(max(known) / wallet_nav * 100) if known else None,
            terminal_known_nav_ntd=str(values[-1]) if values[-1] is not None else None,
            stale_share_mark_days=sum(r["stale"] and r["value"] is not None for r in rows),
            terminal_mark=terminal["mark"], terminal_mark_date=terminal["mark_date"],
            recognized_mark_days=len(known), restricted_sessions=len(rows),
            hypothetical_full_impact="UNBOUNDED_WITH_AVAILABLE_EVIDENCE",
            ordinary_orders_while_claim_locked=len(ordinary),
            ordinary_exit_actions_while_claim_locked=sum(r.get("reason") == "EXIT" for r in ordinary),
            additional_cash_or_stock_orders=0)
    terminal = ledger["ledger"][arm][-1]
    cash_claim_by_day = defaultdict(lambda: D(0))
    for r in book["restricted_daily"]:
        cash_claim_by_day[r["date"]] += D(r["value"] or 0) + D(r.get("cash_claim") or 0)
    mark_sensitivity = metrics([dict(r, nav=r["nav"]-float(cash_claim_by_day[r["date"]]))
                                for r in ledger["ledger"][arm]])
    report[arm] = dict(rights=Counter(r["kind"] for r in journal),
        fees=sum(r["fees"] for r in ledger["ledger"][arm]),
        open_lots=len(chain["wallet"]["lots"]), trade_actions=len(actions),
        exit_actions=sum(r.get("reason") == "EXIT" for r in actions),
        over_g_open_days=sum((r["open_stock_fraction"] or 0) > r["g_cap"]+1e-8 for r in ledger["ledger"][arm]),
        terminal_cash=terminal["economic_cash"], terminal_stock=terminal["stocks"],
        terminal_cash_claim=terminal["cash_claim"], terminal_stock_claim=terminal["stock_claim"],
        supplemental_payments_and_releases=supplemental,
        same_trades_excluding_restricted_marks=mark_sensitivity,
        capital_conversions=[r for r in journal if r["kind"] == "CAPITAL_CONVERSION_PREOPEN"],
        terminal_pending_options=ledger["terminal_options"][arm])
entries = []
for key, arms in exceptions.items():
    day, code = key.split("/")[:2]
    peak = max((D(row["peak_known_nav_ntd"] or 0) for row in arms.values()), default=D(0))
    entries.append(dict(event=key, arms=arms, known_peak_sort_ntd=str(peak),
                        official_rows=source_rows.get((day, code)), prior_source_lead=prior_terms.get((day, code))))
entries.sort(key=lambda row: (-D(row["known_peak_sort_ntd"]), row["event"]))
reductions = []
for event in capital_screen["events"]:
    day, code = event["date"], event["code"]
    holdings = {}
    for arm, rows in ledger["positions"].items():
        quantity = next((r["positions"].get(code, 0) for r in reversed(rows) if r["date"] < day), 0)
        if quantity:
            events = [r for r in report[arm]["capital_conversions"] if r["date"] == day and r["code"] == code]
            if day <= "2018-10-17":
                detail = event["detail"]
                ratio = D(detail["ratio"]) if detail else None
                old = D(str(quantity))
                whole = int(old * ratio) if ratio is not None else None
                holdings[arm] = dict(old_quantity=quantity, status="IMMUTABLE_PREFIX_REVIEW_ONLY",
                    possible_converted_whole=whole,
                    old_minus_new_unit_difference=str(old-whole) if whole is not None else None,
                    gross_refund_reference=str(old*D(detail["refund_per_old_share"])) if detail else None,
                    use_in_final_ledger=False, impact_on_continued_trade_path="UNKNOWN")
            else:
                conversion, = events
                assert abs(float(conversion["old_quantity"])-quantity) < 1e-7
                holdings[arm] = conversion
                halt = (event["detail"] or {}).get("halt_from")
                if halt:
                    assert not any(halt <= action["execution_date"] < day and action["code"] == code
                                   for action in ledger["actions"][arm])
    if holdings:
        reductions.append(dict(source=event, arms=holdings))
write(root / "custody-reconciliation.json", dict(arms=report, certificate=lifecycle,
    pending_event_count=len(entries), capital_event_screened=len(capital_screen["events"]),
    held_capital_events=reductions))
write(root / "custody-exception-register.json", dict(
    ordering="Known peak component descending; residual timing, terms and path effects unbounded.",
    common_rule="Restricted claims excluded from order sizing, cash, available shares and G.",
    reporting_rule="Ordinary-share transactions in matching names remain separate. Quantity is modeled; missing terms remain null.",
    certificate=lifecycle, capital_events=reductions, events=entries,
    prior_proxies={
        "2049": "See predecessor proxy policy and sensitivity through 440 sessions.",
        "other_existing_terms": "See the predecessor additional-terms, paid-right-halts, and rights journal in the linked ledger.",
    }))
