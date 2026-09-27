"""Matched module controls and annual robustness; no terminal auto-approval."""
import pandas as pd
from CODE.research.run_job4_corrective_research import ROOT
from CODE.research.run_job3_loser_dilution_three_stage import OUTPUT_ROOT

PAIRS=[
 ('Select','FRONT_MIDDLE_BACK','SELECT075__GLOBAL','SELECT075__YELLOW'),
 ('Entry','FRONT_MIDDLE_BACK','ENTRY_DELAY1__GLOBAL','ENTRY_DELAY1__YELLOW'),
 ('Profit','FRONT_MIDDLE_BACK','PROFIT030__GLOBAL','PROFIT030__YELLOW_ORANGE'),
 ('Exit','FRONT_MIDDLE','FRONT_MIDDLE_BACK','BACK__YELLOW_ORANGE_ENTRYCLOSE'),
 ('Allocation_M','FRONT_BACK','FRONT_MIDDLE_BACK','MIDDLE120__GREEN'),
 ('Sizing','FRONT_MIDDLE_BACK','SIZING001__GLOBAL','SIZING001__YELLOW_ORANGE'),
 ('Lifecycle','FRONT_MIDDLE_BACK','FIXED10__GLOBAL','FIXED10__GREEN'),
 ('Leader_Routing','FRONT_MIDDLE_BACK','RET20_TILT150__GLOBAL','RET20_TILT150__GREEN')]

def annuals():
    frames=[pd.read_csv(OUTPUT_ROOT/'matched_seven_cell_annual_metrics.csv')]
    for path in sorted((ROOT/'replays').glob('*/yearly_metrics.csv')):
        if (path.parent/'INVALID_PARTIAL.json').exists() or not (path.parent/'portfolio_nav_result.json').exists():continue
        a=pd.read_csv(path)
        if len(a)!=9 or sorted(a.year)!=list(range(2017,2026)):raise ValueError('INVALID_ANNUAL_COHORT '+str(path))
        frames.append(a)
    return pd.concat(frames,ignore_index=True)

def summarize():
    all_rows=annuals();all_rows.to_csv(ROOT/'yearly_reset_comparison.csv',index=False)
    by={name:b.set_index('year').sort_index() for name,b in all_rows.groupby('candidate_id')}
    base=by['FRONT_MIDDLE_BACK'];summary=[]
    for name,b in by.items():
        y=b.loc[2018:2025];delta=y.yearly_return-base.loc[2018:2025].yearly_return
        strongest=int(y.yearly_return.idxmax())
        strongest_gain=int(delta.idxmax())
        summary.append({'candidate_id':name,'mean_return':y.yearly_return.mean(),'mean_0050_excess':y.formal_0050_excess.mean(),
            'delta_vs_fmb':delta.mean(),'positive_years_vs_fmb':int(delta.gt(1e-10).sum()),
            'strongest_year':strongest,'excess_ex_strongest':y.drop(strongest).formal_0050_excess.mean(),
            'delta_ex_strongest':delta.drop(strongest).mean(),'delta_ex2020':delta.drop(2020).mean(),
            'largest_gain_year':strongest_gain,'delta_ex_largest_gain_year':delta.drop(strongest_gain).mean(),
            'delta_ex_diagnostic':delta.drop([2019,2024,2025]).mean(),
            'diagnostic_mean_delta':delta.loc[[2019,2024,2025]].mean(),
            'return2022':y.loc[2022,'yearly_return'],'delta2022':delta.loc[2022],
            'mdd2022':y.loc[2022,'mdd'],'worst_mdd':y.mdd.min(),'mean_turnover':y.turnover_notional.mean(),
            'mean_utilization':y.mean_gross_utilization.mean(),'mean_effective_holdings':y.mean_effective_holdings.mean(),
            'mean_leader_capital_day_share':y.top_decile_capital_day_share.mean(),
            'bottom_half_pnl_drag_ntd':y.bottom_half_code_pnl_drag_ntd.mean(),
            'all_cap_invariants_pass':bool(b.all_open_cap_invariants_pass.all())})
    pd.DataFrame(summary).to_csv(ROOT/'candidate_summary.csv',index=False)
    matrices=[];annual=[]
    for family,reference,global_id,conditioned in PAIRS:
        if not all(x in by for x in (reference,global_id,conditioned)):continue
        b=by[reference].loc[2018:2025];glob=by[global_id].loc[2018:2025];cond=by[conditioned].loc[2018:2025]
        alpha=glob.yearly_return-b.yearly_return;effect=cond.yearly_return-b.yearly_return;premium=cond.yearly_return-glob.yearly_return
        matrices.append({'family':family,'baseline':reference,'global_candidate':global_id,'conditioned_candidate':conditioned,
            'global_alpha':alpha.mean(),'conditional_effect':effect.mean(),'conditioning_premium':premium.mean(),
            'premium_positive_years':int(premium.gt(1e-10).sum()),'premium_ex2020':premium.drop(2020).mean(),
            'premium_ex_largest_gain_year':premium.drop(premium.idxmax()).mean(),
            'premium_ex_diagnostic':premium.drop([2019,2024,2025]).mean(),'premium2022':premium.loc[2022],
            'conditional_2022_return_delta':effect.loc[2022],'conditional_2022_mdd_delta':cond.loc[2022,'mdd']-b.loc[2022,'mdd'],
            'interpretation':'NO_POSITIVE_CONDITIONING_PREMIUM' if premium.mean()<=0 else 'POSITIVE_MEAN_PREMIUM__CHECK_GLOBAL_ALPHA_AND_ROBUSTNESS'})
        for year in b.index:
            annual.append({'family':family,'year':year,'baseline_return':b.loc[year,'yearly_return'],
                'global_return':glob.loc[year,'yearly_return'],'conditioned_return':cond.loc[year,'yearly_return'],
                'global_alpha':alpha.loc[year],'conditional_effect':effect.loc[year],'conditioning_premium':premium.loc[year]})
    pd.DataFrame(matrices).to_csv(ROOT/'g_conditioned_module_matrix.csv',index=False)
    pd.DataFrame(annual).to_csv(ROOT/'g_conditioned_vs_global_controls.csv',index=False)
    routing=[]
    for path in sorted((ROOT/'replays').glob('*/leader_routing_detail.csv')):
        if not (path.parent/'INVALID_PARTIAL.json').exists(): routing.append(pd.read_csv(path))
    if routing:pd.concat(routing,ignore_index=True).to_csv(ROOT/'leader_capital_routing_comparison.csv',index=False)
    print(pd.DataFrame(summary)[['candidate_id','mean_return','delta_vs_fmb','delta2022','worst_mdd']].to_string(index=False))
    print('COMPLETE_MATCHED_FAMILIES',len(matrices),'OF',len(PAIRS))

if __name__=='__main__':summarize()
