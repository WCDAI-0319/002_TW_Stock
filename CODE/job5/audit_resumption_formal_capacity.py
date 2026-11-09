"""Static integer-route bounds for the preserved May 25 control actions."""

import csv, gzip, hashlib, json
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
from CODE.job5.execution import ExecutionPolicy, Order, plan_tickets
from CODE.job5.v5_preopen_execution import fill_ticket, limit_at_close

def pin(path, sha):
    p = Path(path)
    assert hashlib.sha256(p.read_bytes()).hexdigest() == sha, p
    return p

def rows(path):
    with gzip.open(path, 'rt', encoding='utf8') as f:
        yield from csv.DictReader(f)

def n(value):
    return D(str(value).replace(',', '').strip())

book = pin('DATA/derived/job4_capital_rotation_20261002/book_2023.csv.gz',
           '391499048a31c6dc21d06983de0b1e707e0471fe2cfec568e3ee5c4dcb7d7b80')
tape = pin('DATA/local/job5-mixed-rights-meta/TPEx_20230525_new.json',
           '443288ebe2f3d7bbbde613f0a6fbb9a4a70b6725b7f90c11117a856f7b2097f2')
v5 = pin(book.parent / 'w13_feasible_band/actions.csv.gz',
         'f32ee0340c048fcc635af3d5f3f55ca780b2dacf2436deac37dcad680149204a')
held = pin('DATA/derived/job45_execution_efficiency_20261005/r5_held_routine_normal10/actions.csv.gz',
           '41a369ac9e1fc9da46df03884ba22eeacb4eba22348404b3ce550022df0610cc')
cells = [(v5, 'BOOK_I21_R0_ADAPTIVE_GAP_NONE_V1::HYBRID_M70_I_B25_V2::G_FEASIBLE_V3'),
         (held, 'JOB45_FIXED_V5::HELD_ROUTINE_GROSS_DELTA_250::V1')]
baskets = {cell: [r for r in rows(path) if r['cell'] == cell and
                 r['cost_bps'] == '10.0' and r['execution_date'] == '2023-05-25']
           for path, cell in cells}
codes = {r['code'] for basket in baskets.values() for r in basket}
marks = {r['code']: n(r['close']) for r in rows(book)
         if r['date'] == '2023-05-24' and r['code'] in codes}
fields = ('open', 'high', 'low', 'close', 'volume')
quotes = {r[0]: {k: n(r[i]) for k, i in zip(fields, (4, 5, 6, 2, 8))}
          for r in json.loads(tape.read_bytes())['tables'][0]['data'] if r[0] in codes}
policy = ExecutionPolicy(35, 15, 2)
for cell, basket in baskets.items():
    orders = [Order(a['code'], a['direction'], int(abs(n(a['delta_quantity']))),
                    limit_at_close(marks[a['code']], a['direction']), 1000) for a in basket]
    plan = plan_tickets(policy, orders, D('1000000000'))
    assert not plan.deferred
    print(cell, 'reserve', plan.reserved_buying_power)
    for mode in ('uncapped', 'board_only', 'capped', 'original15_guard'):
        used = defaultdict(int)
        gross_credit = gross_debit = fee = equity = D(0)
        for t in sorted(plan.tickets, key=lambda t: t.lot != 'ROUND'):
            if (mode == 'board_only' and t.lot == 'ODD') or (
                mode == 'original15_guard' and t.symbol == '5701'
            ):
                continue
            q = quotes[t.symbol]
            mark = marks[t.symbol]
            market = dict(q, volume=D('1000000000')) if mode == 'uncapped' else q
            count, price, status = fill_ticket(t, market, used[t.symbol],
                                                limit_at_close(mark, 'BUY'),
                                                limit_at_close(mark, 'SELL'))
            used[t.symbol] += count
            gross = count * price if count else D(0)
            cost = policy.fee(gross)
            fee += cost
            if t.side == 'SELL':
                gross_credit += gross - cost
                equity -= count * q['close']
            else:
                gross_debit += gross + cost
                equity += count * q['close']
        net = gross_credit - gross_debit
        print(mode, sum(used.values()), fee, gross_credit, gross_debit, net, net + equity)


def opening_fixture():
    import pandas as pd
    from CODE.research.job4_rotation_execution import new_wallet, rebalance_wallet
    from CODE.research.job45_held_routine_batch import HeldRoutinePolicy

    accepted = pin(held.parent / 'accepted.csv.gz',
                   '77a0978fe02bbfc7adf5c8ea489344d36a216daac6f84a2da3c3d6f4d9aef575')
    book_2017 = pin(book.with_name('book_2017.csv.gz'),
                    '4480967f971bbce966ed32134244837fec8192d378b1c7f0eda9715f6096b118')
    matches = [r for r in rows(accepted) if r['code'] == '2478' and r['signal_date'] == '2017-12-29']
    meta, = matches
    original, = [r for r in rows(book_2017) if r['code'] == '2478' and r['date'] == '2017-12-29']
    assert n(original['close']) == D('37.50') and meta['origin_pool'] == 'ACTIVATION'
    target = pd.DataFrame(dict(code=['2478'], target_weight=[.05], reason=['NEW_ENTRY'],
                               target_pool=['ACTIVATION'], tradable=[True],
                               causal_facts=['NEW_SIGNAL_ADD'], routing_cause=['NONE']))
    config = dict(name='HELD_ROUTINE_GROSS_DELTA_250', mode='held_budget',
                  routine_delta_budget_bps=250., max_wait_sessions=5)
    model = HeldRoutinePolicy(config)
    params = dict(cap=.8, decision_date='2017-12-29', execution_date='2018-01-02', next_session='2018-01-02',
                  accepted_identities={'2478': meta}, cost_bps=35., no_trade_band_bps=25.)
    wallet = new_wallet(1_000_000.)
    expected = rebalance_wallet(wallet, target, {'2478': 37.5}, **params)
    observed, pending = model.rebalance(wallet, target, {'2478': 37.5}, **params)
    assert observed == expected and not pending['held_routine_codes']
    assert pending['diagnostic']['routine_portfolio_delta_bps'] == 0.
    model.commit(pending)
    assert model.session == 1 and model.last_held_routine_execution_session is None
    quantity = int(observed['actions'][0]['delta_quantity'])
    order = Order('2478', 'BUY', quantity, limit_at_close(D('37.50'), 'BUY'), 1000)
    plan = plan_tickets(policy, [order], D('1000000'))
    assert [t.shares for t in plan.tickets] == [1000, 333] and plan.reserved_buying_power == D('55178.701875')
    print('2018_FRESH_CASH_FIXTURE', quantity, plan.reserved_buying_power, model.session)


opening_fixture()
