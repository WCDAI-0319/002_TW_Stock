"""Verify the preserved 2023-05-25 original-control and tape diagnostic."""

import csv, gzip, hashlib, json, re
from decimal import Decimal as D
from pathlib import Path

book = Path('DATA/derived/job4_capital_rotation_20261002/book_2023.csv.gz')
local = Path('DATA/local/job5-mixed-rights-meta')
def checked(path, sha):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == sha, path
    return path
num = lambda x: D(str(x).replace(',', '').strip())
def tape(name, sha, indexes):
    tables = json.loads(checked(local/name, sha).read_bytes())['tables']
    table = next(t for t in tables if (t.get('fields') or [''])[0] in {'證券代號','代號'})
    out = {}
    for r in table['data']:
        code = r[0].strip()
        if not re.fullmatch(r'[1-9][0-9]{3}', code): continue
        try: values = tuple(num(r[i]) for i in indexes)
        except ArithmeticError: continue
        if min(values) > 0: out[code] = values
    return out

twse = tape('TWSE_MI_INDEX_20230525.json','da40638162ecb58a9610d3f6b2b6a868896d055999d85b53371d3499f6cfba08',(5,6,7,8,2))
tpex = tape('TPEx_20230525_new.json','443288ebe2f3d7bbbde613f0a6fbb9a4a70b6725b7f90c11117a856f7b2097f2',(4,5,6,2,8))
bookdays = {f'2023-05-{d}':{} for d in (24,25,26)}
feature = []
with gzip.open(checked(book,'391499048a31c6dc21d06983de0b1e707e0471fe2cfec568e3ee5c4dcb7d7b80'),'rt',encoding='utf8') as f:
    for r in csv.DictReader(f):
        day, code = r['date'], r['code']
        if day in bookdays: bookdays[day][code] = r
        if code == '2454' and day <= '2023-05-26': feature.append(r)
b24,b25,b26 = bookdays.values()
missing = (twse.keys() | tpex.keys()) - b25.keys()
assert not (twse.keys() & b25.keys()) and b25.keys() <= tpex.keys()
assert all(tuple(num(r[k]) for k in ('open','high','low','close')) == tpex[c][:4] for c,r in b25.items())
print('coverage',len(twse),len(tpex),len(b25),sorted(tpex.keys()-b25.keys()),len(missing & b24.keys() & b26.keys()),sum(b24[c]['research_feature_eligible']=='True' for c in missing & b24.keys()),sum(b24[c]['main_entry_eligible']=='True' for c in missing & b24.keys()))
print('volume',sum(num(r['volume']) != tpex[c][4] for c,r in b25.items()),sum(num(r['volume']) for r in b25.values()),sum(tpex[c][4] for c in b25))

controls = [
 ('V5',book.parent/'w13_feasible_band/actions.csv.gz','f32ee0340c048fcc635af3d5f3f55ca780b2dacf2436deac37dcad680149204a','BOOK_I21_R0_ADAPTIVE_GAP_NONE_V1::HYBRID_M70_I_B25_V2::G_FEASIBLE_V3'),
 ('held250',Path('DATA/derived/job45_execution_efficiency_20261005/r5_held_routine_normal10/actions.csv.gz'),'41a369ac9e1fc9da46df03884ba22eeacb4eba22348404b3ce550022df0610cc','JOB45_FIXED_V5::HELD_ROUTINE_GROSS_DELTA_250::V1')]
for label,path,sha,cell in controls:
    with gzip.open(checked(path,sha),'rt',encoding='utf8') as f:
        actions=[a for a in csv.DictReader(f) if a['execution_date']=='2023-05-25' and a['cell']==cell and num(a['cost_bps'])==10]
    for a in actions:
        c=a['code']; source=b24[c]
        assert a['decision_date']==source['date'] and source['source_cutoff']=='DATE_CLOSE' and source['earliest_executable_date']==a['execution_date']
        assert num(a['price'])==tpex[c][0]
        if c in {'6169','5701'}: print(label,c,abs(num(a['delta_quantity'])),tpex[c][4],int(tpex[c][4]*D('.01')))
    print(label,'open matches',len(actions))

assert [r['date'] for r in feature[-2:]]==['2023-05-24','2023-05-26']
def metrics(rows):
    c=[num(r['close']) for r in rows]
    return rows[-21]['date'],c[-1]/c[-21]-1,c[-1]/c[-11]-1,sum(c[-20:])/20
insert = dict(date='2023-05-25',close=twse['2454'][3],volume=twse['2454'][4])
old = metrics(feature)
assert all(abs(a-num(feature[-1][k]))<D('1e-8') for a,k in zip(old[1:],('ret20','ret10','trend_ma20')))
assert feature[-1]['research_feature_eligible']=='True' and feature[-1]['ca_quarantine60']=='False'
print('2454',insert,old,metrics(feature[:-1]+[insert]),metrics(feature[:-1]+[insert,feature[-1]]))
