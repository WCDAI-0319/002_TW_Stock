# Round 1 Select eligibility decision

This test only removes frozen-OBS10 identities with a signal-time ret20
percentile below 0.75.  The conditional version applies that removal only
when the frozen G state is Yellow; it cannot expand the universe or risk.

Conditional Select adds +2.317344pp mean annual return versus frozen, while
the matched GLOBAL Select control adds +7.649482pp.  The conditioning premium
is -5.332138pp.  It is not a Round-2 survivor.  See
`round1_select_causal.csv` for the annual causal table.
