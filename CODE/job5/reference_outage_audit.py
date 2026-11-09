"""Reconcile each tail ledger independently from market tape, terms and opening receipts."""
from collections import Counter, defaultdict
from decimal import Decimal as D
from hashlib import sha256
import json
from zipfile import ZipFile
import gzip

from CODE.job5.bounded_audit import ClaimsAudit, check_lots, check_required
from CODE.job5.causal_industry_audit import matched_summary, reconcile
from CODE.job5.isolated_source_gate import check, digest
from CODE.job5.proxy_pair_audit import exact
from CODE.job5.reference_outage_source import EVIDENCE
from CODE.job5.replay_v5_preopen_35bps import read, write

ZERO = D(0)
RATE = D(".0035")
LIQUIDITY_SHA = "a8ba3465e569a12da7d2aee1e4a3d1b9897e5db7175cf4d9e72e1d8683bee0ae"


def funding_boundaries(result):
    actual = defaultdict(int)
    for t in result["tickets"]:
        if t["side"] == "BUY" and t["status"] != "DEFERRED":
            actual[t["date"], t["symbol"]] += t["shares"]
    near, count = [], 0
    for clip in result["intent_changes"]:
        if clip["reason"] != "PREOPEN_BUYING_POWER":
            continue
        count += 1
        planned = clip["planned_shares"]
        unit = D(clip["limit"]) * (1 + RATE)
        available = D(clip["cash_before_buy"])
        threshold = (planned + 1) * unit
        check(int(available // unit) == planned < clip["requested_shares"], "funding clip formula")
        check(actual[clip["date"], clip["symbol"]] <= planned, "submitted buy exceeds funding cap")
        distance = threshold - available
        check(0 < distance <= unit, "next integer funding threshold")
        if distance <= 7:
            near.append(dict(date=clip["date"], code=clip["symbol"], next_share=planned+1,
                             planned=planned, submitted=actual[clip["date"], clip["symbol"]],
                             shortfall=str(distance), hypothetical_5_crosses=distance<=5,
                             hypothetical_7_crosses=True))
    return dict(tested_clips=count, near_boundaries=near, recognized_credit="0",
                downstream_counterfactual="UNKNOWN")


def verify_outage(result, opening, calendar, reg, tape, known, arm):
    days = [r["date"] for r in result["daily"]]
    check(days == calendar[1:len(days)+1], "account calendar discontinuity")
    expected = [d for d in reg["risk_only_preopens"] if d in days]
    check([r["day"] for r in result["outage"]] == expected, "risk-only coverage")
    check(not any(t["side"] == "BUY" for t in result["tickets"] if t["date"] in expected), "outage buy")
    check(not any(t["result"] == "ELECT" for t in result["elections"] if t["day"] in expected), "outage election")
    check(not any(row["day"] in expected for row in result["held_clock"]), "outage consumed a held epoch")
    if arm == "held250-rule":
        check([row["day"] for row in result["held_clock"]] == [d for d in days if d not in expected],
              "missing successful held epochs")
        check(result["checkpoint"]["held_clock"]["epoch"] ==
              opening["held_clock"]["epoch"] + len(days) - len(expected), "closing held epoch")
    for row in result["outage"]:
        check(row["held_before"] == row["held_after"] == opening["held_clock"], "outage changed held epoch/reset")
        close = tape[row["signal"]].set_index("code")
        for t in result["tickets"]:
            if t["date"] != row["day"]:
                continue
            code = t["symbol"]
            required = row["required"].get(code)
            if t["status"] == "DEFERRED":
                if t["reason"] == "STALE_PRIOR_CLOSE":
                    check(code not in close.index or not close.at[code, "observed_tradability_proxy"]
                          or required and required["mark_date"] != row["signal"], "false stale exit block")
                elif t["reason"] == "PREANNOUNCED_ROUTE_RESTRICTION":
                    check(code in known[row["day"]], "false route exit block")
                continue
            check(code in close.index and close.at[code, "observed_tradability_proxy"], "stale executable mark")
            exact(t["prior_close"], close.at[code, "close"], "outage executable prior close")
            if required:
                check(t["forced"] and t["intent_reason"] == "G_REQUIRED_EXIT_CARRY", "missing fixed-G priority")
            elif t["filled"]:
                check(t["intent_reason"] == "EXIT" and all(lot in row["released_lots"] for lot, _ in t["lots"]),
                      "outage sale lacks causal lot Exit")
    return len(expected)


def event_coverage(result, days, winners, ready, known, actual, events, checked, cash, joint):
    rows = []
    prior_holdings = result["opening_holdings"]
    daily = {d["date"]: d for d in result["daily"]}
    for signal, day in zip(days, days[1:]):
        if day not in daily:
            break
        chosen = set(winners.get(signal, {})) if signal in ready else set()
        h = set(prior_holdings)
        row = daily[day]
        admitted = cash[day].keys() | joint[day].keys()
        evaluated = signal in ready
        rows.append(dict(day=day, signal=signal, evaluated=evaluated,
                         chosen_count=len(chosen) if evaluated else None,
                         selected=winners.get(signal, {}) if evaluated else None,
                         route_coverage=sorted(v for v in ("TPEx", "TWSE") if (day, v) in checked),
                         known_route=sorted((chosen | h) & known[day]), actual_route=sorted((chosen | h) & actual[day]),
                         candidate_events=sorted(chosen & events[day].keys()),
                         candidate_unadmitted=sorted(chosen & (events[day].keys()-admitted)),
                         held_events=sorted(h & events[day].keys()), held_5205=prior_holdings.get("5205", 0),
                         relevant_rights={c: {"event": events[day][c], "cash": cash[day].get(c),
                                               "joint": joint[day].get(c)}
                                          for c in sorted((chosen | h) & events[day].keys())}))
        prior_holdings = row["holdings"]
    return rows


def audit_version(out, version, books, prefix, start, boundary, tape, calendar, settlement, environment,
                  winners, ready, reg):
    known, actual, events, checked, cash, joint = environment
    frames = {day: f.set_index("code") for day, f in tape.items()}
    lasts = {key: book.daily[-1]["date"] if book.daily else calendar[0] for key, book in books.items()}
    common = min(lasts.values())
    official = liquidity_witness(frames, calendar)
    summaries = {}
    for key, book in books.items():
        label = "/".join(key)
        account = "-".join((version, *key))
        path = out / (account+".json")
        opening = start[key]["state"]
        earlier = prefix[key]
        live = book.journal()
        live["opening_holdings"] = earlier["daily"][-1]["holdings"]
        live["source_route_coverage"] = event_coverage(live, calendar, winners, ready, known, actual,
                                                     events, checked, cash, joint)
        raw_sha = write(path, live)
        result = read(path)
        out_count = verify_outage(result, opening, calendar, reg, tape, known, key[0])
        audit = ClaimsAudit(result, joint, opening=opening, outage=reg["risk_only_preopens"])
        old = earlier | {"pending_at_end": opening["pending"], "remaining_lots": opening["wallet"]["lots"]}
        receipt = reconcile(result, old, frames, settlement, key[1], known, actual,
                            {r["date"]: set(events[r["date"]]) for r in result["daily"]}, cash,
                            rights_audit=audit, opening_claims=opening["dividend"], opening_marks=opening["marks"])
        check(not audit.events and not audit.elections, "unprocessed corporate journal")
        check_lots(result, old)
        required = check_required(result, old, opening_required=opening["required"],
                                  outage=reg["risk_only_preopens"])
        check(set(required["terminal_required"]) == set(result["checkpoint"]["required"]), "closing required state")
        merged = earlier["daily"] + result["daily"]
        tickets = earlier["tickets"] + result["tickets"]
        residual = [r for r in result["residuals"] if r["code"] == "5205"]
        liquidity = reconcile_5205(result, residual, official, frames, known, actual, events)
        metrics = matched_summary(merged, tickets, common)
        def fill_summary():
            return [dict(day=t["date"], shares=t["filled"], price=t["price"], due=t["due"], fee=t["fees"])
                    for t in result["tickets"] if t["symbol"]=="5205" and t["side"]=="SELL" and t["filled"]]
        zipped = path.with_suffix(".json.gz")
        zipped.write_bytes(gzip.compress(path.read_bytes(), mtime=0))
        summaries[label] = dict(account_file=zipped.name, raw_sha256=raw_sha, gzip_sha256=digest(zipped),
                                opening_fingerprint=start[key]["fingerprint"], prefix_sha256=start[key]["prefix_sha256"],
                                calendar_tail_sessions=len(result["daily"]), risk_only_sessions=out_count,
                                evaluated_tail_preopens=len(result["daily"])-out_count,
                                common=metrics, within_mode=matched_summary(merged, tickets, lasts[key]),
                                reconciliation=receipt | required, funding=funding_boundaries(result),
                                fraction_thresholds=archived_thresholds(earlier, opening),
                                required_5205=dict(sessions=len(residual), fills=fill_summary(), official_liquidity=liquidity,
                                                   last_remaining=residual[-1]["remaining"] if residual else None,
                                                   blocks=dict(Counter(r["block"] for r in residual if r["block"]))),
                                max_ticket_target=result["daily"][0]["ticket_checks"]["reference_ticket_limit"]
                                if result["daily"] else 15,
                                held_epoch_open=opening["held_clock"], held_epoch_end=result["checkpoint"]["held_clock"])
    return dict(accounts=summaries, boundary=boundary, common_through=common);



def archived_thresholds(earlier, opening):
    fraction = sum((D(v) for _, code, v in opening["fractions"] if code == "8436"), ZERO)
    if not fraction:
        return dict(face_claim="0", observed_credit="0", verified_clips=0, examples=[])
    days = {row["date"]: row for row in earlier["daily"]}
    by_day = defaultdict(list)
    clips = {(row["date"], row["symbol"]): row for row in earlier["archived_intent_changes"]
             if row["reason"] == "PREOPEN_BUYING_POWER" and row["date"] > "2018-08-06"}
    for t in earlier["tickets"]:
        if t["side"] == "BUY" and t["status"] != "DEFERRED" and t["date"] > "2018-08-06":
            by_day[t["date"]].append(t)
    samples = []
    for day, tickets in by_day.items():
        power = D(days[day]["confirmed_preopen_buying_power"])
        reserved, seen = ZERO, set()
        totals = Counter()
        for t in tickets:
            totals[t["symbol"]] += t["shares"]
        for t in sorted(tickets, key=lambda row: row["submitted_priority"]):
            code = t["symbol"]
            clip = clips.get((day, code))
            unit = D(t["limit"]) * (1 + RATE)
            available = power - reserved
            affordable = int(available // unit)
            if clip and code not in seen and affordable == totals[code] == clip["planned_shares"]:
                check(D(clip["limit"]) == D(t["limit"]) and affordable < clip["requested_shares"],
                      "archived clip did not match submitted limit or original target")
                gap = (affordable + 1) * unit - available
                samples.append(dict(day=day, code=code, available=str(available), unit_cost=str(unit),
                                    gap=str(gap), requested=clip["requested_shares"], submitted=affordable,
                                    shares_if_5_credited=min(int((available+5)//unit), clip["requested_shares"]),
                                    shares_if_7_credited=min(int((available+7)//unit), clip["requested_shares"])))
            reserved += t["shares"] * unit
            seen.add(code)
        exact(reserved, days[day]["reserved_buying_power"], "archived buy reservations")
    within_5 = [s for s in samples if D(s["gap"]) <= 5]
    only_7 = [s for s in samples if 5 < D(s["gap"]) <= 7]
    choose = lambda rows: sorted(rows, key=lambda s: (D(s["gap"]), s["day"]))[:1]
    return dict(face_claim=str(fraction), observed_credit="0", verified_clips=len(samples),
                affordable_changes_if_5=len(within_5), additional_changes_if_7=len(only_7),
                examples=choose(within_5) + choose(only_7), observed_order_changes=0,
                downstream_counterfactual="UNKNOWN")


def liquidity_witness(frames, calendar):
    path = EVIDENCE / "5205-tpex-2025H2.zip"
    check(digest(path) == LIQUIDITY_SHA, "5205 TPEx archive changed")
    daily = {}
    with ZipFile(path) as z:
        for name, pin in json.loads(z.read("manifest.json")).items():
            raw = z.read(name)
            check(sha256(raw).hexdigest() == pin["sha256"], "5205 monthly receipt changed")
            monthly = json.loads(raw)
            check(str(monthly["code"]) == "5205", "wrong TPEx security")
            for roc, v, _, o, h, l, c, *_ in monthly["tables"][0]["data"]:
                y, m, d = roc.split("/")
                day = f"{int(y)+1911}-{m}-{d}"
                check(day not in daily, "duplicate 5205 quote")
                daily[day] = int(v.replace(",", "")), (o, h, l, c)
    check([d for d in sorted(daily) if calendar[0] <= d <= calendar[-1]] == calendar, "5205 official clock")
    for day in calendar:
        thousands, ohlc = daily[day]
        quote = frames[day]
        if ohlc[-1] == "--":
            check(thousands == 0 and "5205" not in quote.index, "5205 absent tape conflict")
        else:
            row = quote.loc["5205"]
            check(abs(thousands*1000-int(row.volume)) <= 1000, "5205 archive volume vs TPEx thousands")
            for field, value in zip(("open", "high", "low", "close"), ohlc, strict=True):
                exact(value, row[field], f"5205 TPEx {day} {field}")
    return daily


def reconcile_5205(result, residual, official, frames, known, actual, events):
    required = {row["day"]: row for row in residual}
    sold = Counter()
    failures = Counter()
    upper = 0
    for ticket in result["tickets"]:
        day, signal = ticket["date"], ticket["decision_date"]
        if ticket["symbol"] != "5205" or day not in required:
            continue
        row = required[day]
        check(ticket["side"] == "SELL" and ticket["forced"] and ticket["lot"] == "ROUND"
              and ticket["shares"] == row["shares"] and ticket["shares"] % 1000 == 0, "5205 required board intent")
        prior = frames[signal]
        fresh = "5205" in prior.index and bool(prior.at["5205", "observed_tradability_proxy"])
        thousands, ohlc = official[day]
        # Allow one displayed thousand of rounding before taking the 1% ceiling.
        daily_upper = (thousands + 1) * 10
        upper = max(upper, daily_upper)
        check(daily_upper < 1000, "5205 requires exact-share tape to assess a board fill")
        if "5205" in known[day]:
            reason = "PREANNOUNCED_ROUTE_RESTRICTION"
        elif not fresh:
            reason = "STALE_PRIOR_CLOSE"
        elif "5205" in events[day] or "5205" in actual[day]:
            reason = ("CORPORATE_ACTION_EXECUTION_BOUNDARY" if "5205" in events[day]
                      else "CURRENT_DAY_ROUTE_RESTRICTION")
        elif ohlc[-1] == "--":
            reason = "NO_OBSERVED_TRADE"
        else:
            reason = "VOLUME_CAP"
        check(ticket["reason"] == reason and ticket["filled"] == 0, f"5205 no-fill audit {day}")
        if ticket["status"] != "DEFERRED":
            exact(ticket["prior_close"], prior.at["5205", "close"], "5205 executable prior close")
        sold[day] += ticket["filled"]
        failures[reason] += 1
    check(sum(failures.values()) == len(residual)
          and all(sold[r["day"]] == r["filled"] for r in residual), "5205 obligation coverage")
    return dict(archive_sha256=LIQUIDITY_SHA, witnessed_sessions=len(residual),
                max_conservative_1pct_shares=upper, ticket_reasons=dict(failures))


def compare_versions(report, out):
    a, b = (report[v]["accounts"] for v in ("retained", "recovery_anchor"))
    comparison = {}
    for key in a:
        first, other = (json.loads(gzip.decompress((out / s[key]["account_file"]).read_bytes())) for s in (a,b))
        stable = ("daily", "tickets", "settlements", "rights", "deliveries", "held_clock", "residuals",
                  "intent_changes", "elections", "pending", "checkpoint", "outage")
        first_coverage, other_coverage = ({r["day"]: r for r in ledger["source_route_coverage"]}
                                          for ledger in (first, other))
        comparison[key] = dict(prefix_exact=a[key]["prefix_sha256"] == b[key]["prefix_sha256"],
                               account_fields_equal={field: first[field] == other[field] for field in stable},
                               coverage_rows_changed=sum(first_coverage.get(d) != other_coverage.get(d)
                                                         for d in first_coverage.keys() | other_coverage.keys()))
    return comparison
