"""Render the reviewed numerical decision package from verified evidence tables."""
import json
import pandas as pd
from CODE.research.package_job4_corrective_terminal import ROOT,REPORT,TASK


def table(rows):
    header=list(rows[0]);lines=['| '+' | '.join(header)+' |','| '+' | '.join(['---']*len(header))+' |']
    for row in rows:lines.append('| '+' | '.join(str(row[k]) for k in header)+' |')
    return '\n'.join(lines)


def run():
    verification=json.loads((ROOT/'research_package_verification.json').read_text())
    if verification['status']!='PASS':raise ValueError('UNVERIFIED_RESEARCH')
    summary=pd.read_csv(ROOT/'candidate_summary.csv').set_index('candidate_id')
    annual=pd.read_csv(ROOT/'yearly_reset_comparison.csv').set_index(['candidate_id','year'])
    chosen='ROBUST_SELECT110_SEL070';fmb='FRONT_MIDDLE_BACK'
    c=summary.loc[chosen];b=summary.loc[fmb]
    finalists=[]
    for name in (fmb,chosen):
        r=summary.loc[name]
        finalists.append({'Candidate':name,'Mean return %':f'{100*r.mean_return:.4f}','Mean 0050 excess pp':f'{100*r.mean_0050_excess:.4f}',
            '2022 return %':f'{100*r.return2022:.4f}','2022 MDD %':f'{100*r.mdd2022:.4f}','Worst annual MDD %':f'{100*r.worst_mdd:.4f}'})
    yearly=[]
    for year in range(2017,2026):
        r=annual.loc[(chosen,year)];base=annual.loc[(fmb,year)]
        yearly.append({'Year':year,'FMB %':f'{100*base.yearly_return:.4f}','Select070+ceiling %':f'{100*r.yearly_return:.4f}',
            '0050 %':f'{100*r.formal_0050_return:.4f}','Alpha vs FMB pp':f'{100*(r.yearly_return-base.yearly_return):+.4f}',
            'Excess vs 0050 pp':f'{100*r.formal_0050_excess:+.4f}'})
    module=[]
    for r in pd.read_csv(ROOT/'g_conditioned_module_matrix.csv').itertuples():
        module.append({'Family':r.family,'GLOBAL alpha pp':f'{100*r.global_alpha:+.4f}','Conditional effect pp':f'{100*r.conditional_effect:+.4f}',
            'Conditioning premium pp':f'{100*r.conditioning_premium:+.4f}','Premium ex largest-gain year pp':f'{100*r.premium_ex_largest_gain_year:+.4f}'})
    params=[]
    for name in ('ROBUST_SELECT110_SEL065',chosen,'COMPOSITE_SELECT_110','ROBUST_SELECT110_SEL080','ROBUST_SELECT070_CAP0075','ROBUST_SELECT070_CAP0125',
                 'ROBUST_FMB_FRONT075','ROBUST_FMB_MIDDLE110','ROBUST_FMB_MIDDLE130'):
        r=summary.loc[name];params.append({'Control':name,'Mean return %':f'{100*r.mean_return:.4f}','Alpha vs FMB pp':f'{100*r.delta_vs_fmb:+.4f}',
            '2022 return %':f'{100*r.return2022:.4f}','2022 MDD %':f'{100*r.mdd2022:.4f}'})
    costs=[]
    for r in pd.read_csv(ROOT/'matched_finalist_cost_sensitivity.csv').query("threshold_family == 'SELECT070'").itertuples():
        costs.append({'Cost bps':r.transaction_cost_bps,'Candidate return %':f'{100*r.candidate_mean_return:.4f}','Same-cost FMB %':f'{100*r.fmb_same_cost_mean_return:.4f}',
            'Matched alpha pp':f'{100*r.matched_mean_alpha:+.4f}','Candidate 0050 excess pp':f'{100*r.candidate_mean_0050_excess:+.4f}'})
    effects=pd.read_csv(ROOT/'interaction_ablation_matrix.csv',dtype={'mask':str})
    means=effects[effects.year.ge(2018)].groupby(['factorial_family','mask']).effect.mean()
    selected=means.loc['SELECT070_SIZING'];standalone=selected['10']+selected['01'];interaction=selected['11']
    global_compare=pd.read_csv(ROOT/'matched_composite_global_control.csv').query("threshold_family == 'SELECT070'")
    premium=global_compare.conditioning_premium
    routing=[]
    details=pd.read_csv(ROOT/'leader_capital_routing_comparison.csv').set_index(['candidate_id','year'])
    for year in (2019,2024,2025):
        for name in ('ROBUST_FMB_REFERENCE',chosen):
            r=details.loc[(name,year)]
            routing.append({'Year':year,'Candidate':name,'Code funded rate %':f'{100*r.top_decile_funded_rate:.2f}',
                'Leader capital-day share %':f'{100*r.top_decile_capital_day_share:.2f}','Nonleader capital-days NTD':f'{r.nonleader_capital_days:.0f}',
                'Mean leader weight %':f'{100*r.leader_mean_portfolio_weight:.4f}'})
    text=f'''# Job4 corrective decision package

task_id: {TASK}
status: COMPLETE
terminal_state: JOB4_CORRECTIVE_PREEXECUTION_FINALIST__AWAITING_USER_DECISION_FOR_JOB4_5
jev_status: JEV_CAPABILITY_BLOCKED
jev_checkpoint_manifest: DATA/derived/job4_corrective_gcond_jev_20260927/jev_lifecycle_checkpoints.json

## Decision

Preserve **FRONT_MIDDLE_BACK_WITH_CURRENT_G** as incumbent and retain one additional
research tradeoff: GLOBAL ret20 percentile Select **0.70**, with a **1% NAV
tradable per-code target ceiling only in YELLOW/ORANGE**, Current G and inherited
Dynamic Trend20/BACK unchanged. Its replay ID is `{chosen}` (the historical
seed name does not mean a 0.75 threshold). There is **no automatic replacement,
CLEAR_ROBUST_WIN, production adoption, or Freeze**. The user owns the next gate.

{table(finalists)}

Means use the eight invested years2018-2025; the empty2017 strategy row is retained
in every yearly-reset table. The challenger improves {int(c.positive_years_vs_fmb)}/8 years;
alpha excluding both the strongest-return and largest-increment year2020 is
{100*c.delta_ex_largest_gain_year:.4f} pp. Excluding2019/2024/2025 gives
{100*c.delta_ex_diagnostic:.4f} pp. Improved2022 return does not erase worse2022 MDD.
No claim that all benchmark deficits are solved or that the entire possible
strategy space is exhausted is made.

## Authority, governance and Jev

The permanent GOVERNANCE_REOPEN bootstrap was pushed at
`c1a258205ba3d2cdf2f68422992fb98a59ccbd72`; exact governance CI run36323721011
succeeded. The SAME READY was rebound and acquired one ROADMAP_JOB lock at
dispatch `c0ddadd09a11d3eabe363287b273933fc4ec077a`, input blob
`9f78b7371b145392a16d462c376e7f69b0a4a14b`. No second task, lock or post-lock
preflight was created. Prior Job3/FMB and superseded Job4 evidence remain intact.

`CENTRAL/RESEARCH_KNOWLEDGE_REGISTRY.json` now owns durable conclusions. Its
regression guard enforces evidence hashes, protected conclusion/path history,
full terminal inheritance and independently reviewed report/registry bindings.
The primary baton preserves seven prior questions; the registry also records
the new corrected-carrier Select/sizing plateau and its failure boundary.

The real environment-backed Jev adapter and typed tests are implemented. Official
contract: https://docs.typesafe.ai/api ; endpoint `/v1/systemone`, pinned requested
model `jev-1.13.0`. Live validation returned **CREDENTIALS_UNAVAILABLE** before
any service success. No environment key value or local `.env` value was read,
printed or committed. Loading that ignored file was not authorized. Test doubles
are not live proof. The explicit ingress fallback permits deterministic research;
**Jev integration is NOT claimed complete**. Lifecycle records include explicit
skips, including honestly retrospective start/blocker documentation, not invented
historical invocations. Readiness and next-runtime recommendations remain advisory.

## G closure before downstream tuning

The research lock was recorded at2026-09-27T14:30:01.936241+00:00, before new
downstream replays. It preserves COMPOSITION_027 + LIGHT_SWITCH_015: GREEN1,
YELLOW0.8, ORANGE0.5, RED0 and unknown0. Recovery wave2 remains a separate
non-RED0.65 cap marker, not a new G state. This is research locking, not Freeze.

All69 sensor slots were classified:36 materialized (31 exact incumbent,2 allowed
proxy,2 authorized exact redesign,1 semantic-equivalent),23 acquisition-pending,
10 semantic fail-closed. Coverage varies over time. Source integrity and semantic
completeness remain separate dimensions. SLOOS was already in the incumbent:
36 releases produce21 valid observations after16-observation warmup, starting
2020-11-10. The later rescue panel dates20/21 overlaps earlier and was NOT promoted.

Lawful earlier-SLOOS/ALFRED, AAII and CAPE attempts returned recorded network,
timeout or access failures; older HY and full PIT breadth/mcap bytes remain
missing. FINRA is a sidecar without verified historical release timing. No new
source/PIT-admissible sensor was invented. Structural-vulnerability/fast-risk
cross-tabs, forward20-session5%/10% audit-only drawdown labels and matched G
portfolio tests explicitly measure early-risk and false-brake tradeoffs.

Current G exactly reproduces prior states/caps and FMB yearly outcomes. Early
orange90 improves2022 but lowers mean/ex2020 results; yellow75 relaxation raises
mean but worsens2022 return/MDD. Keep Current G; preserve both tradeoffs. Exact
weights, pool budgets, controls, classifications, source gaps and hashes are in
`g_baseline_lock.json`, `g_69_sensor_closure.csv` and the G closure tables here.

## Inherited causal knowledge and matched module study

Wholesale leader absence is not the primary full-cohort diagnosis. The prior
532/532,486/486,430/430 signaled-leader coverage for2019/2024/2025 remains valid
in its scope; it does not cover the entire rejected universe. Capital dilution,
strong-name allocation and lifecycle remain material. FMB's gain,2022 and cost
limits, the older ret20/Allocation034/revenue/lifecycle gains, and previous matched
GLOBAL falsifications remain inherited—not relabeled unknown or added twice.

All interventions use the same corrected carrier, fixed audit-only labels,
shared cash, no leverage, next-observable-open execution and2017-2025 window.
Profit is a30% close-gain identity retirement at next code open, not average-cost
portfolio harvesting. BACK uses actual entry-session close G even across
suspensions. Fixed lifecycle preserves earlier BACK exits and frozen eligibility.

{table(module)}

Alpha/effect use each family's matched no-rule baseline (FRONT_MIDDLE for Exit,
FRONT_BACK for Allocation/M; otherwise FMB); premium always means conditional
minus the identical GLOBAL rule. Select/Exit/Allocation conditioning loses
GLOBAL controls. Entry, Profit, lifecycle and ret20 conditional premiums fail
largest-increment-year exclusion. Profit's small premium does not overcome its
negative standalone alpha. Conditional sizing is useful as a risk component,
not a standalone return winner. All candidate definitions and annual controls
are preserved in the two G-conditioned matrices and runnable research code.

## Composite accounting and bounded survivor search

Four complete three-factor cubes measure inherited F/M/B, removal of
ret20/Allocation034/revenue with FMB fixed, and the two return/sizing/lifecycle
stacks. A separate complete two-factor cube measures the selected0.70 rule.
Every cube reconciles exactly; totals from overlapping/different baselines are
never added. Dynamic-extension removal is an additional explicit ablation.

For the selected0.70 endpoint versus FMB, standalone Select contributes
{100*selected['10']:.4f} pp and standalone conditional sizing
{100*selected['01']:.4f} pp: cumulative standalone {100*standalone:.4f} pp,
pair interaction {100*interaction:.4f} pp, total {100*(standalone+interaction):.4f} pp.
Mean interaction is negative—not fictitious synergy. In2022, however, the same
pair interaction is +1.7981 pp and offsets part of Select's downside. Its own
two-factor Shapley allocation is used; fixed lifecycle contributes zero to this
selected endpoint. Full111 alternatives have separate attribution.

Removing ret20,Allocation034 or revenue from FMB lowers mean return by about
0.8360,1.4935 and3.2519 pp; removing dynamic extension lowers it1.6735 pp.
These conditional necessities are not additive historical gains. Fixed10 and
ret20/sizing combinations retain real risk tradeoffs but do not dominate the
incumbent. Select075+ceiling initially gains2.7628 pp, yet its .80 neighbor fails.
One prespecified lower probe confirms a .65-.75 positive plateau; retain its
middle .70 rather than optimize to the largest grid return. There was no further
threshold search. All alternatives, including failed and mixed paths, remain.

The selected conditional ceiling has mean conditioning premium
{100*premium.mean():.4f} pp over its exact GLOBAL ceiling control. Excluding the
largest premium year gives {100*premium.drop(premium.idxmax()).mean():.4f} pp.
This separates genuine state-specific sizing from GLOBAL Select alpha.

## Annual benchmark comparison and capital routing

{table(yearly)}

Residual2019/2024/2025 deficits remain structurally meaningful; improvement is
not a full benchmark solution. Selected mean leader capital-day share is
{100*c.mean_leader_capital_day_share:.2f}% versus{100*b.mean_leader_capital_day_share:.2f}%,
effective holdings {c.mean_effective_holdings:.1f} versus{b.mean_effective_holdings:.1f},
and utilization {100*c.mean_utilization:.2f}% versus{100*b.mean_utilization:.2f}%.

{table(routing)}

The new Select deliberately reduces code capture while increasing capital share
in retained names; do not reinterpret this as discovery that prior leaders were
absent. Funded rate here is unique fixed-label codes held while valid divided by
signaled codes—not identity fill rate. The full routing table also records actual
buy-notional share, median weights, concentration distribution, bottom-half PnL
drag, winner hold coverage and giveback. Same-session sell-funded leader buying
uses explicit pro-rata fungible-cash attribution, not traced dollars. Giveback is
capital-day-weighted code peak-to-last-held-close, an audit diagnostic, not PnL.

## Parameter and cost robustness

{table(params)}

The .80 boundary is not hidden. Neighboring ceilings trade downside against
participation; none is promoted because it scores best. FMB FRONT/MIDDLE
neighbors test the entire integrated incumbent, not just standalone components.
Actual targets obey outer G safety; locked positions and subsequent price drift
are reported exceptions, not a claim that all observed weights stay below1%.

{table(costs)}

Costs are exact replay sensitivities at identical bps for each candidate and FMB,
not candidate-net versus zero-cost baseline. Prior FMB cost runs are reused after
exact engine/no-op reconciliation. Real fees, capacity and daily action budgets
are unproven. High friction can erase benchmark excess. No Job4.5 action
optimization, production investment recommendation or calibrated net-alpha claim.

## Integrity, readiness and next gate

The package contains {verification['complete_candidate_count']} complete candidate/control
series ({verification['year_rows']} annual rows),8 matched families, four3factor cubes
and one2factor cube. Every included annual cap flag is a non-null true boolean;
all PnL reconciliation values are finite, maximum absolute error
{verification['max_gross_pnl_reconciliation_abs_ntd']:.3g} NTD. FMB no-op matches
annual NAV/MDD/holdings/turnover. Eighteen older scored/G/label inputs were exactly
reconstructed from current pinned sources. Two score/filter paths had an unused
whole-policy hash predating a BACK-only repair; their narrowly scoped reconciliation
does not pretend the old file hash equals the new one. Original pins remain.

The incorrect predecessor-day BACK partial is preserved and excluded. Its
entry-close replacement is tested. Local rule/ownership/model guards pass;
task-scoped hygiene retains historical ignored/unregistered artifacts as warnings,
without deletion. Source gaps, proxy PIT, missing clean-clone external restore,
adaptive historical selection, cost and2022-MDD limitations remain explicit in
the separate model/data readiness dimensions. No production certification follows.

Machine evidence: `terminal_manifest.json`, `research_package_verification.json`,
`exact_lineage_source_manifest.csv`, `legacy_replay_reconciliation.json`,
`decision_record.json`, `jev_live_validation.json`, `jev_lifecycle_checkpoints.json`,
`rule_audit.csv` and `WORKSPACE_HYGIENE.md` under this task's derived directory.
The verified snapshot binds replay/source/code/decision and inherited cost inputs;
independent semantic review binds this report, registry, decision and verification.

Next: coordinator/user review of the incumbent and conditional-sizing tradeoff.
Following ingress preferences, recommend GPT-5.6 Sol/High for that review and
GPT-6 Astra/High for a separately authorized semantic execution task; user runtime
override wins. Read exact warm pointers only. Retry Jev only with a lawfully
available environment credential. Do not publish a Job4.5 READY, Freeze, enter
Job5/6, open2026 outcomes, or delete quarantine/archive evidence.

Terminal publication is the standard finalizer's commit/push -> exact pushed-SHA
successful governance CI -> dispatch ACK/ingress consumption transaction. Local
research completion alone is not remote terminal synchronization.
'''
    REPORT.write_text(text,encoding='utf-8')


if __name__=='__main__':run()
