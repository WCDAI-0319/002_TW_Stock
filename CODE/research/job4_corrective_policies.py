"""Decision-time research transformations; no outcome-labelled inputs."""
from __future__ import annotations
import numpy as np
import pandas as pd


class MarketIndex:
    def __init__(self,markets):
        frame=pd.concat([m[['date','code','open','close']] for m in markets.values()],ignore_index=True)
        frame['date']=pd.to_datetime(frame.date,errors='raise')
        if frame.date.dt.year.gt(2025).any():raise ValueError('SEALED_DATE')
        frame['code']=frame.code.astype(str).str.zfill(4)
        self.codes={}
        for code,b in frame.sort_values(['code','date']).groupby('code',sort=False):
            if b.date.duplicated().any():raise ValueError('DUPLICATE_MARKET_DATE')
            self.codes[code]=(b.date.to_numpy(),b.open.to_numpy(float),b.close.to_numpy(float))

    def data(self,code):return self.codes[str(code).zfill(4)]


def _exit_fields(rows,index):
    rows=rows.copy()
    prices=[];holds=[]
    for r in rows[['code','entry_date','exit_date']].itertuples(index=False):
        dates,opening,_=index.data(r.code)
        p=int(dates.searchsorted(np.datetime64(r.exit_date)))
        e=int(dates.searchsorted(np.datetime64(r.entry_date)))
        if p>=len(dates) or dates[p]!=np.datetime64(r.exit_date):raise ValueError('EXIT_NOT_OBSERVABLE')
        prices.append(opening[p]);holds.append(p-e)
    rows['exit_price']=prices;rows['holding_sessions']=holds
    if 'entry_price' in rows:rows['realized_return']=rows.exit_price/rows.entry_price-1
    return rows


def profit_retirement(rows,index,g_states,*,states=None,threshold=.30):
    if not 0<threshold<1:raise ValueError('INVALID_PROFIT_THRESHOLD')
    out=rows.copy();exits=[]
    for r in rows[['code','entry_date','exit_date']].itertuples(index=False):
        dates,opening,closing=index.data(r.code)
        start=int(dates.searchsorted(np.datetime64(r.entry_date)))
        end=int(dates.searchsorted(np.datetime64(r.exit_date)))
        new_exit=r.exit_date
        if start<end and np.isfinite(opening[start]) and opening[start]>0:
            hits=np.flatnonzero(closing[start:end]/opening[start]-1>=threshold)+start
            for hit in hits:
                if hit+1>=end:break
                if states is None or g_states.get(pd.Timestamp(dates[hit]),'UNKNOWN') in states:
                    new_exit=pd.Timestamp(dates[hit+1]);break
        exits.append(new_exit)
    out['exit_date']=pd.to_datetime(exits)
    return _exit_fields(out,index)


def delay_entry(rows,index,mask,delay=1):
    out=rows.copy();out['entry_delay_sessions']=0
    entries=out.entry_date.to_numpy(copy=True);prices=out.entry_price.to_numpy(copy=True)
    keep=np.ones(len(out),dtype=bool)
    for i in np.flatnonzero(np.asarray(mask,dtype=bool)):
        r=out.iloc[i];dates,opening,_=index.data(r.code)
        p=int(dates.searchsorted(np.datetime64(r.entry_date)))+delay
        if p>=len(dates) or dates[p]>=np.datetime64(r.exit_date):keep[i]=False;continue
        entries[i]=dates[p];prices[i]=opening[p]
    out['entry_date']=entries;out['entry_price']=prices
    out.loc[np.asarray(mask,dtype=bool),'entry_delay_sessions']=delay
    return out.loc[keep].copy()


def conditioned_back(base,fmb,g_states):
    """D62 F1 D1 observes entry-close, even if next code-open is suspended."""
    out=fmb.copy()
    triggered=fmb.exit_date.lt(base.exit_date)
    eligible=fmb.entry_date.map(g_states).isin(['YELLOW','ORANGE'])
    restore=triggered & ~eligible
    out.loc[restore,'exit_date']=base.loc[restore,'exit_date']
    return out


def fixed_lifecycle(base,fmb,index,mask,extension=10):
    """Replace Dynamic Trend20 with fixed extension; earlier BACK exits win."""
    out=fmb.copy();exits=out.exit_date.to_numpy(copy=True)
    selected=np.asarray(mask,dtype=bool) & pd.to_numeric(base.ret20_percentile).ge(.75).to_numpy()
    for i in np.flatnonzero(selected):
        r=base.iloc[i];dates,_,_=index.data(r.code)
        frozen=pd.Timestamp(r.yearly_reset_eligibility_exit_date)
        p=int(dates.searchsorted(np.datetime64(frozen)))
        year_end=np.datetime64(f'{frozen.year}-12-31')
        last=int(dates.searchsorted(year_end,side='right'))-1
        proposed=dates[min(p+extension,last)]
        if fmb.exit_date.iloc[i]<base.exit_date.iloc[i]:proposed=min(proposed,np.datetime64(fmb.exit_date.iloc[i]))
        exits[i]=proposed
    out['exit_date']=pd.to_datetime(exits)
    return _exit_fields(out,index)
