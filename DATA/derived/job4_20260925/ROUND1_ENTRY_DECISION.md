# Round 1 Entry timing decision

`JOB4_GCOND_ENTRY_DELAY1` delays only Yellow-state entries by one additional
code-specific observable open.  It retains original signal-time G caps,
removes an identity when the delay reaches its exit, and never creates a fill
before the original next observable open.  The matched GLOBAL control delays
every entry once.

The Yellow-only candidate has mean annual return +4.487988pp versus frozen;
its matched GLOBAL control is -0.684094pp, yielding a +5.172082pp
conditioning premium.  The adjacent Yellow+Orange candidate has a -0.379109pp
premium and is rejected.  Yellow-only is the sole Round-1 Entry survivor,
research-only and not a Freeze.  Exact annual values are in
`round1_entry_neighbourhood.csv`.
