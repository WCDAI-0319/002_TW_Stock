"""Attribute pinned Job 5 journals without generating targets, orders or fills."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from decimal import Decimal as D
import gzip
from hashlib import sha256
import json
from math import log
from pathlib import Path

from CODE.job5.bounded_checkpoint import load_journals
from CODE.job5.bounded_source_repair import repaired_ranking
from CODE.job5.causal_industry_extension import read_archive
from CODE.job5.causal_industry_sources import TASK as EARLY
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.reference_outage import opening_archive, fingerprint
from CODE.job5.reference_outage_source import PRIOR, ROOT, EVIDENCE as TAIL
from CODE.job5.replay_v5_preopen_35bps import calendars, frames, read, write

TASK = ROOT / "RESULTS/JOB5-J50-FULL-WINDOW-BASELINE-ATTRIBUTION-20261109"
REG = TASK / "EVIDENCE/preregistered-attribution.json"
REG_SHA = "8efa635f3b1c40e280b59268cea60480d80b4e8d60a2d344e2edf784a119d487"
VERSIONS = ("retained", "recovery_anchor")
BASE = D(1000000)
ZERO = D(0)
RATE = D(".0035")
END = "2025-12-31"
SPLICE = "2025-06-11"
ROUTE = {"CURRENT_DAY_ROUTE_RESTRICTION", "PREANNOUNCED_ROUTE_RESTRICTION",
         "CORPORATE_ACTION_EXECUTION_BOUNDARY"}
COMPONENTS = ("opening_lot_marks", "trade_to_close", "ordinary_delivery",
              "friction", "cash_entitlement", "paid_election", "stock_claim_change", "fraction_claim_change")


def money(row, field):
    return D(str(row.get(field, 0)))


def pinned_json(path, receipt):
    raw = gzip.decompress(path.read_bytes())
    check(digest(path) == receipt["gzip_sha256"] and sha256(raw).hexdigest() == receipt["raw_sha256"],
          f"archive hash mismatch: {path.name}")
    return json.loads(raw)


def group(rows, field):
    result = defaultdict(list)
    for row in rows:
        result[row[field]].append(row)
    return result


def archive_cases():
    index = read(TAIL / "outage-study.json")
    a, early = load_journals()
    first = read_archive()
    result, tails, receipts = {}, {}, {}
    for key in early:
        label = "/".join(key)
        receipt = a["reconciliation"][label]
        middle = pinned_json(EARLY / "EVIDENCE" / receipt["ledger"], receipt)
        previous, prefix, sha = opening_archive("retained", key, early[key])
        check(len(first[key]["daily"]) == 67 and len(prefix["daily"]) == 1808, "opening span")
        pair = {}
        for version in VERSIONS:
            ref = index["versions"][version]["accounts"][label]
            predecessor, _, prior_sha = opening_archive(version, key, early[key])
            check(sha == prior_sha and previous == predecessor, "1808-day account parity")
            check(fingerprint(predecessor["checkpoint"]) == ref["opening_fingerprint"]
                  and ref["prefix_sha256"] == sha, "checkpoint fingerprint")
            ledger = pinned_json(TAIL / ref["account_file"], ref)
            check(ledger["opening_holdings"] == prefix["daily"][-1]["holdings"]
                  and ledger["daily"][0]["decision_date"] == SPLICE
                  and len(ledger["daily"]) == 140 and ledger["daily"][-1]["date"] == END,
                  "tail append boundary")
            exact(ledger["daily"][-1]["nav"], ref["common"]["nav"], "published terminal NAV")
            pair[version] = ledger
        keep = set(pair["retained"]) - {"source_route_coverage"}
        check(all(pair["retained"][k] == pair["recovery_anchor"][k] for k in keep), "tail account parity")
        last = pair["retained"]
        stages = [first[key], middle, previous, last]
        fields = ("daily", "tickets", "rights", "deliveries", "elections", "held_clock",
                  "intent_changes", "residuals", "settlements", "outage")
        result[label] = {f: [row for stage in stages for row in stage.get(f, [])] for f in fields}
        check(result[label]["daily"][:1808] == prefix["daily"] and
              result[label]["tickets"][:len(prefix["tickets"])] == prefix["tickets"], "prefix splice")
        tails[label] = pair
        receipts[label] = {v: index["versions"][v]["accounts"][label] for v in VERSIONS}
    return result, tails, receipts, index["source"]


def source_funnel(runtime, raw_root, dates, tails, correction):
    archive = PRIOR / "EVIDENCE"
    check(digest(runtime / "causal-m50-selectors.csv.gz") ==
          digest(archive / "causal-m50-selectors.csv.gz"), "pinned cohort selectors")
    for version in VERSIONS:
        file = f"rapid-repaired-{version}.csv.gz"
        check(digest(runtime / file) == digest(archive / file), "pinned Rapid20 selectors")
    branches, ready = repaired_ranking(runtime, raw_root)
    witness = next(iter(tails.values()))
    output = []
    for version in VERSIONS:
        rank, winners = branches[version]
        by_signal = {d: {r.code: [r.tier, float(r.rank), r.lane] for r in rows.itertuples()}
                     for d, rows in winners.groupby("date")}
        ranks = {d: [[r.code, r.tier, float(r.rank), r.lane] for r in rows.itertuples()]
                 for d, rows in rank.groupby("date")}
        # Both variants share the same date coverage. The tail source rows are read
        # separately from the archived variants by the caller.
        coverage = {r["day"]: r for r in witness[version]["source_route_coverage"]}
        for i, day in enumerate(dates):
            signal = dates[i-1] if i else None
            mark = "OPENING_SEED" if signal is None else "EVALUATED" if signal in ready else "UNAVAILABLE"
            rows = by_signal.get(signal, {}) if mark == "EVALUATED" else None
            ranked_rows = ranks.get(signal, []) if rows is not None else None
            if day in coverage:
                proof = coverage[day]
                check(proof["signal"] == signal and proof["evaluated"] == (rows is not None), "tail source clock")
                if rows is not None:
                    delta = correction["merged"][version].get(signal, {})
                    observed = proof["selected"]
                    added = {tuple(r) for r in delta.get("added", [])}
                    removed = {tuple(r) for r in delta.get("removed", [])}
                    check({(c, t) for c, t in observed.items()} ==
                          ({(c, v[0]) for c, v in rows.items()} - removed) | added, "archived split selection")
                    if delta.get("shared_rank_changes") or added or removed:
                        rows = {c: [t, None, rows[c][2] if c in rows else "M50"] for c,t in observed.items()}
                        ranked_rows = None
            output.append(dict(day=day, signal=signal, version=version, source_state=mark,
                               ranked_code_tier_rows=ranked_rows, selected=rows,
                               original_first_preopen="UNKNOWN" if i == 0 else None))
    check(END in ready, "final evaluated close has no next in-window preopen")
    return output


def tickets_day(tickets, selected, previous_nav):
    count, reasons, exit_groups, lot_origin = Counter(), Counter(), Counter(), Counter()
    nums = defaultdict(lambda: ZERO)
    orders = []
    attempted, funded, filled_names = set(), set(), set()
    for t in tickets:
        status, side, reason = (t[k] for k in ("status", "side", "reason"))
        qty, fill, limit = t["shares"], t["filled"], t["limit"]
        intent = t.get("intent_reason")
        check(0 <= fill <= qty and (status == "DEFERRED" or limit is not None), "ticket quantity/limit")
        count[f"{side}_{status}"] += 1
        if status != "FILLED":
            reasons[f"{side}_{reason}"] += 1
        if status != "DEFERRED":
            nums[side+"_submitted_shares"] += qty
            nums[side+"_submitted_limit"] += D(limit) * qty
        else:
            nums[side+"_deferred_shares"] += qty
            if limit is not None:
                nums[side+"_deferred_limit"] += D(limit) * qty
            else:
                count[side+"_deferred_no_limit"] += 1
        if fill:
            fill_value = money(t, "price") * fill
            fee = money(t, "fees")
            exact(fee, fill_value * RATE, "per-ticket fee")
            nums[side+"_gross"] += fill_value
            nums[side+"_fill_shares"] += fill
            nums["fees"] += fee
            nums[side+"_fees"] += fee
            if side == "SELL":
                group_ = ("REQUIRED_G" if t["forced"] else "CAUSAL_EXIT" if intent == "EXIT"
                          else "ROUTINE_OR_REPLACEMENT" if intent in {"RANK_DEMOTION_REDUCE","REPLACEMENT","G_REDUCTION"}
                          else "UNKNOWN")
                exit_groups[group_] += 1
                nums["SELL_gross_"+group_] += fill_value
                if t["forced"] and intent == "EXIT":
                    count["forced_with_exit_intent"] += 1
            else:
                for lot, shares in t["lots"]:
                    origin = ("MERGED_SIGNAL" if lot.startswith("J50-PROXY::") else
                              "ACTIVATION" if lot.startswith("ACTIVATION_BOOK_ROW::") else "UNKNOWN")
                    lot_origin[origin] += shares
        count["forced_ticket"] += int(t["forced"])
        if t["forced"] and reason == "TICKET_TARGET":
            count["required_dropped_by_target"] += 1
        membership = None if selected is None else t["symbol"] in selected
        if side == "BUY":
            attempted.add(t["symbol"])
            if status != "DEFERRED":
                funded.add(t["symbol"])
            if fill:
                filled_names.add(t["symbol"])
        orders.append([t["symbol"], side, t["lot"], status, reason, intent, t["forced"], qty, limit, fill,
                       t.get("price"), t.get("fees"), membership, t.get("submitted_priority"), t.get("lots", [])])
    for name, symbols in (("recorded_buy_intent_codes",attempted),("funded_buy_codes",funded),
                          ("filled_buy_codes",filled_names)):
        count[name] = len(symbols)
        if selected is not None:
            count[name+"_in_common_selection"] = len(symbols & selected.keys())
    gross = nums["SELL_gross"] + nums["BUY_gross"]
    nums["turnover"] = gross / previous_nav
    nums["submitted_buy_limit_weight"] = nums["BUY_submitted_limit"] / previous_nav
    nums["executed_buy_gross_weight"] = nums["BUY_gross"] / previous_nav
    return count, reasons, exit_groups, lot_origin, dict(nums), orders


def trade_cash(day):
    return money(day,"bank") + money(day,"trade_receivable") - money(day,"trade_payable")


def positions(marks, holdings):
    return sum((marks[code]*qty for code,qty in holdings.items()), ZERO)


def replay_attribution(account, archive, day_marks, source):
    tickets = group(archive["tickets"], "date")
    rights = defaultdict(list)
    for r in archive["rights"]:
        rights[r.get("observed_on", r["date"])].append(r)
    delivery = group(archive["deliveries"], "day")
    elections = group(archive["elections"], "day")
    clocks = {r["day"]:r for r in archive["held_clock"]}
    changes = group(archive["intent_changes"], "date")
    settlements = group(archive["settlements"], "observed_on")
    carry = group(archive["residuals"], "day")
    risk_only = {r["day"] for r in archive["outage"]}
    before = {"nav":BASE, "bank":BASE, "holdings":{}}
    output = []
    for day in archive["daily"]:
        date = day["date"]
        mark = day_marks[date]
        previous_nav = money(before, "nav")
        last_marks = mark
        open_value = money(before,"marked_holdings")
        closing_marked = positions(last_marks, day["holdings"])
        exact(closing_marked, day["marked_holdings"], f"{account}/{date} ordinary mark")
        counts, reasons, exit_groups, origins, sizing, orders = tickets_day(tickets[date], source[date]["selected"], previous_nav)
        exact(sizing.get("fees",ZERO), day["fees"], f"{date} fees")
        exact(sizing.get("BUY_submitted_limit",ZERO)*(1+RATE), day["reserved_buying_power"], f"{date} reserved")
        in_shares = Counter(before["holdings"])
        signed = Counter()
        for t in tickets[date]:
            if t["filled"]:
                signed[t["symbol"]] += t["filled"] * (1 if t["side"]=="BUY" else -1)
        deliveries = Counter()
        for r in delivery[date]:
            if r["kind"] == "RELEASE_AFTER_CLOSE":
                deliveries[r["code"]] += r["whole"]
        in_shares.update(signed)
        in_shares.update(deliveries)
        check(dict(+in_shares) == day["holdings"] and min(in_shares.values(),default=0)>=0, f"{account}/{date} shares")
        earned = sum((D(r["amount"]) for r in rights[date] if r["kind"]=="EX_DATE_RECEIVABLE"), ZERO)
        paid = sum((D(r["amount"]) for r in rights[date] if r["kind"]=="DIVIDEND_PAYMENT"), ZERO)
        elected = sum((D(r["cost"]) for r in elections[date] if r["result"]=="ELECT"), ZERO)
        received = sum((D(r["receivable"]) for r in settlements[date]), ZERO)
        remitted = sum((D(r["payable"]) for r in settlements[date]), ZERO)
        settled = received - remitted
        exact(money(day,"trade_receivable")-money(before,"trade_receivable"),
              sizing.get("SELL_gross",ZERO)-sizing.get("SELL_fees",ZERO)-received, f"{account}/{date} receivable")
        exact(money(day,"trade_payable")-money(before,"trade_payable"),
              sizing.get("BUY_gross",ZERO)+sizing.get("BUY_fees",ZERO)-remitted, f"{account}/{date} payable")
        # Opening paid elections are applied before bank/settlement posting.
        exact(money(day,"bank")-money(before,"bank"), settled+paid-elected, f"{account}/{date} bank event movement")
        exact(money(day,"dividend_receivable")-money(before,"dividend_receivable"), earned-paid,
              f"{account}/{date} dividend accrual")
        close_trade = positions(last_marks, signed)
        gross_net = sizing.get("SELL_gross",ZERO)-sizing.get("BUY_gross",ZERO)
        bridge = dict(opening_lot_marks=positions(last_marks,before["holdings"])-open_value,
                      trade_to_close=close_trade+gross_net, ordinary_delivery=positions(last_marks,deliveries),
                      trade_cash_before_fee=gross_net, friction=-sizing.get("fees",ZERO),
                      cash_entitlement=earned, paid_election=-elected,
                      stock_claim_change=money(day,"nonspendable_stock_claim")-money(before,"nonspendable_stock_claim"),
                      fraction_claim_change=money(day,"nonspendable_fraction_claim")-money(before,"nonspendable_fraction_claim"))
        exact(trade_cash(day)-trade_cash(before), gross_net + bridge["friction"]+paid-elected, f"{account}/{date} trade cash")
        exact(sum(bridge[k] for k in ("opening_lot_marks","trade_to_close","ordinary_delivery"))-gross_net,
              closing_marked-open_value, f"{account}/{date} holdings delta")
        nav, residual = money(day,"nav"), money(day,"nav")-previous_nav-sum(bridge[k] for k in COMPONENTS)
        # The trade-to-close component already nets execution cash. Store both
        # views, with its offset, so gross cash cannot be counted twice.
        bridge["trade_mark_change"] = bridge["trade_to_close"] - gross_net
        exact(residual, 0, f"{account}/{date} NAV delta")
        exact(nav, trade_cash(day)+money(day,"dividend_receivable")+closing_marked+
              money(day,"nonspendable_stock_claim")+money(day,"nonspendable_fraction_claim"), f"{account}/{date} NAV level")
        power, reserved = money(day,"confirmed_preopen_buying_power"), money(day,"reserved_buying_power")
        cap = D(str(day["G_cap"]))
        exposed = closing_marked+money(day,"nonspendable_stock_claim")
        regime = ("OPENING_SEED" if not day.get("decision_date") else "RISK_ONLY" if date in risk_only
                  else "TAIL_EVALUATED" if date > SPLICE else "PREFIX_EVALUATED")
        output.append(dict(day=date, signal=day["decision_date"], regime=regime, g_cap=cap, nav=nav,
                           prior_nav=previous_nav, residual=residual, bridge=bridge, sizing=sizing, counts=dict(counts),
                           primary_nonfull_reasons=dict(reasons), positive_sell_groups=dict(exit_groups),
                           funded_buy_lot_shares=dict(origins), order_columns=["code","side","lot","status","primary_reason",
                           "intent","forced","shares","limit","fill","price","fees","in_common_selection","priority","lots"],
                           orders=orders, desired_order_count=None, desired_weights=None, account_eligible_universe=None,
                           held_clock=clocks.get(date), intent_witnesses=changes[date], required_carry=carry[date],
                           holdings=day["holdings"], held_weights={c:last_marks[c]*q/nav for c,q in day["holdings"].items()},
                           stale_marks=day["stale_held_marks"], exposure=exposed/nav,
                           g_excess=max(ZERO,exposed-cap*nav), bank=money(day,"bank"),
                           preopen_bank=day.get("bank_preopen"), receivable=money(day,"trade_receivable"),
                           payable=money(day,"trade_payable"), dividend_claim=money(day,"dividend_receivable"),
                           stock_claim=money(day,"nonspendable_stock_claim"), fraction_claim=money(day,"nonspendable_fraction_claim"),
                           preopen_power=power, reserved=reserved, unreserved_power=power-reserved,
                           settlement_net=settled, cash_paid=paid, settlement_rows=settlements[date],
                           rights_events=rights[date], delivery_events=delivery[date], elections=elections[date],
                           fillable_g_beyond_target=day["ticket_checks"].get(
                           "fillable_g_tickets_beyond_target", [])))
        before = day
    return output



def observed_marks(cases, dates):
    wanted = defaultdict(set)
    for account in cases.values():
        previous = {}
        for r in account["daily"]:
            wanted[r["date"]].update(previous.keys() | r["holdings"].keys())
            previous = r["holdings"]
        for t in account["tickets"]:
            if t["filled"]:
                wanted[t["date"]].add(t["symbol"])
        for r in account["deliveries"]:
            if r["kind"] == "RELEASE_AFTER_CLOSE":
                wanted[r["day"]].add(r["code"])
    all_dates, _ = calendars(ROOT)
    current = {}
    for day, frame in frames(ROOT, all_dates, first_index=all_dates.index(dates[0])):
        for code, close in zip(frame.code, frame.close, strict=True):
            if close > 0:
                current[code] = close
        yield day, {c: D(str(current[c])) for c in wanted[day]}


def rollup(rows):
    check(bool(rows), "empty period")
    summary = {}
    for field in ("counts", "primary_nonfull_reasons", "positive_sell_groups", "funded_buy_lot_shares",
                  "sizing", "bridge"):
        sums = defaultdict(lambda: ZERO)
        for r in rows:
            for name, value in r[field].items():
                sums[name] += value
        summary[field] = dict(sums)
    days = len(rows)
    start, stop = rows[0]["prior_nav"], rows[-1]["nav"]
    nav_move = sum((r["nav"]-r["prior_nav"] for r in rows),ZERO)
    residual = nav_move - sum((summary["bridge"].get(k,ZERO) for k in COMPONENTS),ZERO)
    exact(residual, ZERO, "rollup additive NAV")
    mean = lambda f: sum((r[f] for r in rows),ZERO)/days
    peak, dd = start, ZERO
    for r in rows:
        peak = max(peak,r["nav"])
        dd = min(dd,r["nav"]/peak-1)
    clocks = [r["held_clock"] for r in rows if r["held_clock"] is not None]
    held = dict(epochs=len(clocks), suppressed_days=sum(bool(c["suppressed"]) for c in clocks),
                suppressed_code_days=sum(len(c["suppressed"]) for c in clocks),
                released_epochs=sum(c["released"] for c in clocks),
                threshold_met=sum(D(c["gross_bps"])>=250 for c in clocks), age_met=sum(c["age"]>=5 for c in clocks),
                defensive_bypass=sum(c["defensive_bypass"] for c in clocks),
                reset_epochs=sum(c["reset"]!=c["prior_reset"] for c in clocks))
    mix = Counter(r["regime"] for r in rows)
    clip = [j for r in rows for j in r["intent_witnesses"] if j["reason"]=="PREOPEN_BUYING_POWER"]
    check(sum(summary["primary_nonfull_reasons"].values()) ==
          sum(v for k,v in summary["counts"].items() if k.endswith(("_UNFILLED","_PARTIAL","_DEFERRED"))),
          "nonfull reason coverage")
    return summary | dict(days=days, first=rows[0]["day"], last=rows[-1]["day"],
                          start_nav=start, end_nav=stop, nav_move=nav_move,
                          calendar_contiguous=all(a["nav"]==b["prior_nav"] for a,b in zip(rows,rows[1:])),
                          contiguous_return=stop/start-1, contiguous_mdd=dd, residual=residual,
                          max_abs_daily_residual=max(abs(r["residual"]) for r in rows),
                          mean_exposure=mean("exposure"), mean_bank=mean("bank"),
                          mean_preopen_power=mean("preopen_power"), mean_reserved=mean("reserved"),
                          mean_unreserved_power=mean("unreserved_power"),
                          mean_trade_receivable=mean("receivable"), mean_trade_payable=mean("payable"),
                          exposure_days=sum(r["exposure"]>0 for r in rows),
                          fully_cash_days=sum(r["exposure"]==0 for r in rows),
                          positive_unreserved_power_days=sum(r["unreserved_power"]>0 for r in rows),
                          zero_preopen_power_days=sum(r["preopen_power"]==0 for r in rows),
                          g_excess_days=sum(r["g_excess"]>D(".00001") for r in rows),
                          max_g_excess=max(r["g_excess"] for r in rows),
                          fillable_required_beyond_target_days=sum(bool(r["fillable_g_beyond_target"]) for r in rows),
                          fillable_required_beyond_target_tickets=sum(len(r["fillable_g_beyond_target"]) for r in rows),
                          observed_route_ticket_days=sum(any(o[4] in ROUTE for o in r["orders"]) for r in rows),
                          held250=held, signal_regimes=dict(mix), funding_clip_intents=len(clip),
                          funding_clipped_shares=sum(r["requested_shares"]-r["planned_shares"] for r in clip),
                          funding_clipped_limit_notional=sum(((r["requested_shares"]-r["planned_shares"])*
                                                              D(str(r["limit"])) for r in clip),ZERO))


def period_groups(rows):
    years = defaultdict(list)
    regimes = defaultdict(list)
    for r in rows:
        years[r["day"][:4]].append(r)
        regimes["G_CAP_"+str(r["g_cap"])].append(r)
        regimes["SOURCE_"+r["regime"]].append(r)
        restricted = any(o[4] in ROUTE for o in r["orders"])
        regimes["ROUTE_TICKET_OBSERVED" if restricted else "NO_RECORDED_ROUTE_TICKET"].append(r)
    report = {"full":rollup(rows), "prefix":rollup([r for r in rows if r["day"]<=SPLICE]),
              "tail":rollup([r for r in rows if r["day"]>SPLICE]),
              "years":{y:rollup(ds) for y,ds in years.items()}, "regimes":{}}
    for key, ds in regimes.items():
        period = rollup(ds)
        if not period["calendar_contiguous"]:
            for name in ("contiguous_return","contiguous_mdd"):
                period[name] = None
        report["regimes"][key] = period
    return report


def source_summary(source):
    a, b = ([r for r in source if r["version"]==v] for v in VERSIONS)
    check([r["day"] for r in a] == [r["day"] for r in b], "version source calendar")
    groups = defaultdict(Counter)
    for left,right in zip(a,b,strict=True):
        chosen_a, chosen_b = left["selected"],right["selected"]
        for c in (groups["full"], groups[left["day"][:4]], groups["tail" if left["day"]>SPLICE else "prefix"]):
            c[left["source_state"]] += 1
            if chosen_a is None or chosen_b is None:
                check(chosen_a is chosen_b is None, "version source coverage")
                continue
            c["retained_selected_code_days"] += len(chosen_a)
            c["recovery_selected_code_days"] += len(chosen_b)
            c["ranking_or_selection_diff_days"] += chosen_a != chosen_b
            c["selection_identity_diff_days"] += ({(code, row[0]) for code, row in chosen_a.items()} !=
                                                   {(code, row[0]) for code, row in chosen_b.items()})
            c["retained_only_code_days"] += len(chosen_a.keys()-chosen_b.keys())
            c["recovery_only_code_days"] += len(chosen_b.keys()-chosen_a.keys())
    return {k:dict(v) for k,v in groups.items()}


def paired(rollups):
    a = "v5-rule/confirmed_preopen"
    b = "held250-rule/confirmed_preopen"
    c = "v5-rule/settled_cash"
    d = "held250-rule/settled_cash"
    contrasts = {"v5_minus_held_confirmed":(a,b), "v5_minus_held_settled":(c,d),
                 "confirmed_minus_settled_v5":(a,c), "confirmed_minus_settled_held":(b,d)}
    labels = ["full","prefix","tail",*sorted(rollups[a]["years"])]
    output = {}
    for label in labels:
        period = {k:(v[label] if label in v else v["years"][label]) for k,v in rollups.items()}
        comparisons = {}
        for name,(left,right) in contrasts.items():
            x,y = period[left],period[right]
            check((x["first"],x["last"],x["days"]) == (y["first"],y["last"],y["days"]), "unmatched contrast")
            bridges = {k:x["bridge"].get(k,ZERO)-y["bridge"].get(k,ZERO) for k in COMPONENTS}
            end_gap, start_gap = x["end_nav"]-y["end_nav"], x["start_nav"]-y["start_nav"]
            residual = end_gap-start_gap-sum(bridges.values(),ZERO)
            exact(residual,ZERO,"paired NAV bridge")
            comparisons[name] = dict(return_difference=x["contiguous_return"]-y["contiguous_return"],
                                     mdd_difference=x["contiguous_mdd"]-y["contiguous_mdd"],
                                     log_wealth_difference=log(float(x["end_nav"]/x["start_nav"]))-
                                     log(float(y["end_nav"]/y["start_nav"])), end_nav_difference=end_gap,
                                     start_nav_difference=start_gap, bridge=bridges, residual=residual)
        output[label] = dict(comparisons=comparisons, log_wealth_interaction=
                             comparisons["v5_minus_held_confirmed"]["log_wealth_difference"]-
                             comparisons["v5_minus_held_settled"]["log_wealth_difference"])
    return output


def pack(out, name, rows):
    path = out / (name+".json")
    raw_sha = write(path, rows)
    z = path.with_suffix(".json.gz")
    z.write_bytes(gzip.compress(path.read_bytes(),mtime=0))
    return dict(file=z.name, raw_sha256=raw_sha, gzip_sha256=digest(z))


def run(out, runtime, raw_root):
    prereg_bytes = REG.read_bytes().replace(bytes((13,10)), bytes((10,)))
    check(sha256(prereg_bytes).hexdigest() == REG_SHA, "preregistered attribution rules changed")
    prereg = json.loads(prereg_bytes)
    check(prereg["identity"]=="J50-ATTRIBUTION-ARCHIVED-BOUNDED-V1" and prereg["portfolio_runs"]==0,
          "wrong attribution protocol")
    cases,tails,proof,correction = archive_cases()
    calendar, _ = calendars(ROOT)
    dates = calendar[calendar.index("2018-01-02"):]
    check(len(dates)==1948 and all([r["date"] for r in case["daily"]]==dates for case in cases.values()), "full paired calendar")
    source = source_funnel(runtime,raw_root,dates,tails,correction)
    selected = {r["day"]:r for r in source if r["version"]=="retained"}
    counts = source_summary(source)
    check(counts["full"].get("OPENING_SEED")==1 and counts["full"].get("UNAVAILABLE")==5
          and counts["full"].get("EVALUATED")==1942, "source/activation coverage")
    marks = dict(observed_marks(cases,dates))
    evidence = {"source":pack(out,"decision-funnel",source)}
    rollups = {}
    for key, case in cases.items():
        rows = replay_attribution(key,case,marks,selected)
        report = period_groups(rows)
        ref = proof[key]["retained"]
        full = report["full"]
        exact(full["end_nav"],ref["common"]["nav"],"terminal published NAV")
        exact(full["contiguous_return"],ref["common"]["return"],"published return")
        exact(full["contiguous_mdd"],ref["common"]["mdd"],"published drawdown")
        exact(full["sizing"]["turnover"],ref["common"]["gross_turnover"],"published turnover")
        check(full["counts"].get("required_dropped_by_target",0)==0, "fillable required drop needs separate analysis")
        for days in tails[key].values():
            check(len(days["outage"])==5, "archived risk-only sessions")
        check(report["tail"]["days"]==140 and report["tail"]["sizing"]["turnover"]==0
              and report["tail"]["primary_nonfull_reasons"]==
              {"SELL_STALE_PRIOR_CLOSE":53,"SELL_NO_OBSERVED_TRADE":25,"SELL_VOLUME_CAP":62},
              "tail execution witness")
        report["tail_witness"] = {name:ref[name] for name in ("required_5205","fraction_thresholds","held_epoch_open","held_epoch_end")}
        evidence[key] = pack(out,key.replace("/","-")+"-attribution",rows)
        rollups[key] = report
        print(key,full["end_nav"],full["max_abs_daily_residual"],flush=True)
    write(out/"attribution-summary.json",dict(identity=prereg["identity"], preregistration_sha256=REG_SHA,
          predecessor_proof={"tail_index_sha256": sha256((TAIL/"outage-study.json").read_bytes().replace(
              bytes((13,10)), bytes((10,)))).hexdigest(),
              "account_1808_day_journal_sha256": {k:v["retained"]["prefix_sha256"] for k,v in proof.items()},
              "opening_checkpoint_fingerprint": {k:v["retained"]["opening_fingerprint"] for k,v in proof.items()}},
          accounts=rollups, source=counts, contrasts=paired(rollups), evidence=evidence,
          additive_nav_components=COMPONENTS, version_account_parity="EXACT_ARCHIVED_ACCOUNT_FIELDS",
          evaluated_signal_closes=1943, dated_active_preopen_evaluations=1942,
          terminal_signal_close_without_in_window_execution=END, opening_seed=1,
          risk_only=5, portfolio_runs=0, formal="UNKNOWN", uses_2026_outcomes=False))


def main():
    p = ArgumentParser(description=__doc__)
    for name in ("out","runtime","raw-root"):
        p.add_argument("--"+name,type=Path,required=True)
    a = p.parse_args()
    check(a.out.resolve().is_relative_to(ROOT/"DATA/local"), "runtime output outside DATA/local")
    a.out.mkdir(parents=True,exist_ok=True)
    run(a.out,a.runtime,a.raw_root)


if __name__ == "__main__":
    main()
