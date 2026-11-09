"""Reconstruct frozen candidate ranks and the May 2023 observation window."""

import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

def read(path, sha, cols=None):
    p = Path(path)
    with p.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == sha, p
    return pd.read_csv(p, usecols=cols, dtype={'code': str}, low_memory=False)

days = ['2017-12-29', '2023-05-24', '2023-05-25', '2023-05-26']
source = 'DATA/derived/job4_im_addreduce_lifecycle_20260926/c_dynamic_trend20/candidate_trades.csv.gz'
native = read(source, '622ff10f690621eb81df6307f1ee328d0273169547ce052bfcb92e28b35af2cd',
              ['signal_date','code','lane','tier_identity','ret20','ret20_percentile','m_score'])
assert native.signal_date.min() == '2018-01-09'
native = native[native.signal_date.isin(days)].copy()
native['rebuilt'] = native.groupby('signal_date').ret20.rank(pct=True, method='average')
assert np.allclose(native.rebuilt, native.ret20_percentile, rtol=0, atol=1e-12)
native['gate'] = native.rebuilt.ge(.75)
base = 'DATA/derived/job4_capital_rotation_20261002/book_'
pins = {2017: '4480967f971bbce966ed32134244837fec8192d378b1c7f0eda9715f6096b118',
        2023: '391499048a31c6dc21d06983de0b1e707e0471fe2cfec568e3ee5c4dcb7d7b80'}
cols = ['date','code','close','volume','ca_quarantine60','ret20','ret20_percentile',
        'main_signal_present','main_entry_eligible','research_feature_eligible',
        'native_ret20_percentile','native_signal_score','tier_identity','native_select075']
books = {}
for year, sha in pins.items():
    book = read(f'{base}{year}.csv.gz', sha, cols)
    books[year] = book[book.date.isin(days)]
for day in days:
    b = books[int(day[:4])]
    b = b[b.date.eq(day)].set_index('code')
    s = native[native.signal_date.eq(day)]
    w = s.sort_values(['m_score','lane'], ascending=[False,True], kind='stable')
    w = w.drop_duplicates('code').set_index('code')
    assert set(w.index) == set(b.index[b.main_signal_present])
    aligned = b.reindex(w.index)
    for new, old in [('rebuilt','native_ret20_percentile'),('m_score','native_signal_score')]:
        assert np.allclose(w[new], aligned[old], rtol=0, atol=1e-12)
    assert np.array_equal(w.tier_identity.to_numpy(), aligned.tier_identity.to_numpy()), day
    assert np.array_equal(w.gate.to_numpy(), aligned.native_select075.eq(True).to_numpy()), day
    gate = w.gate & aligned.research_feature_eligible.eq(True)
    assert set(gate[gate].index) == set(b.index[b.main_entry_eligible])
    obs = b.ret20.where(~b.ca_quarantine60 & b.close.gt(0) & b.volume.gt(0)).rank(pct=True)
    assert np.allclose(obs, b.ret20_percentile, rtol=0, atol=1e-12, equal_nan=True)
    print(day, len(b), obs.count(), len(s), len(w), gate.sum(),
          (aligned.ret20_percentile.ge(.75) & ~w.gate).sum())


def rebuild_observation_window():
    """Insert verified closes for adjacent, sufficiently seasoned, nonquarantined rows."""
    import json

    file = Path("DATA/local/job5-mixed-rights-meta/TWSE_MI_INDEX_20230525.json")
    raw = file.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == "da40638162ecb58a9610d3f6b2b6a868896d055999d85b53371d3499f6cfba08"
    tables = json.loads(raw)["tables"]
    table = next(x for x in tables if x.get("fields", [""])[0] == "證券代號")
    official = {}
    for r in table["data"]:
        if len(r[0]) == 4 and r[0].isdigit():
            try:
                if float(r[8].replace(",", "")) > 0 and int(r[2].replace(",", "")) > 0:
                    official[r[0]] = float(r[8].replace(",", ""))
            except ValueError:
                continue
    history = read(f"{base}2023.csv.gz", pins[2023],
                   ["date","code","close","volume","ca_quarantine60","ret20","ret20_percentile"])
    history = history.loc[history.date.le("2023-05-26")]
    old = {d: g.set_index("code") for d,g in history[history.date.isin(days)].groupby("date")}
    prev, missing, following = days[1:]
    possible = set(official) & set(old[prev].index) & set(old[following].index) - set(old[missing].index)
    possible = {c for c in possible if not old[prev].loc[c,"ca_quarantine60"] and
                not old[following].loc[c,"ca_quarantine60"]}
    patch25, patch26 = {}, {}
    for code, group in history[history.code.isin(possible)].groupby("code"):
        usable = group[group.close.gt(0)&group.volume.gt(0)].sort_values("date")
        prior = usable.loc[usable.date.lt(missing),"close"].tolist()
        if len(prior) < 20:
            continue
        patch25[code] = official[code]/prior[-20]-1
        patch26[code] = old[following].loc[code,"close"]/prior[-19]-1
    assert len(patch25) == 892
    for day, revised in ((missing,patch25),(following,patch26)):
        original = old[day]
        ret = original.ret20.where(~original.ca_quarantine60 & original.close.gt(0)&original.volume.gt(0)).dropna()
        before = ret.rank(pct=True,method="average")
        assert np.allclose(before,original.ret20_percentile.dropna(),atol=1e-12)
        if day == missing:
            new = pd.concat([ret,pd.Series(revised)])
        else:
            new = ret.copy()
            changes = new.index.intersection(revised)
            new.loc[changes] = pd.Series(revised).reindex(changes)
        after = new.rank(pct=True,method="average").reindex(before.index)
        crossings = {k:(int(((before<k)&(after>=k)).sum()),int(((before>=k)&(after<k)).sum())) for k in (.7,.75)}
        print("observed_rebuild",day,len(before),len(new),int((abs(before-after)>1e-12).sum()),crossings,
              "old_ret20_changed",int((abs(new.reindex(ret.index)-ret)>1e-12).sum()))


rebuild_observation_window()
