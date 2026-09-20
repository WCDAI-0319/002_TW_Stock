# Job2 Block D — Recovery validation

Status: `RCR_EVENT_MATERIALIZED__NO_NEW_RECOVERY_OVERLAY_PROMOTED`

The fixed D7 recurrence produces 51 RCR-confirmed recovery events across
2017-2025.  Confirmation occurs after close and is usable no earlier than
T+1.  Its frozen Job1 same-signal diagnostic covers 11,903 independent rows.

The event-conditioned results are materially mixed: mean returns are negative
in 2018, 2019, and 2022, and positive in 2020, 2021, and 2023-2025. This does
not establish a robust bounded re-entry rule. No Recovery cap, G cap, Entry
rule, or allocation rule is changed.

RCR remains a reconstructed diagnostic/event input. The downstream baseline is
therefore `NO_NEW_RECOVERY_OVERLAY`: it preserves the existing fixed G and
Crash boundaries while avoiding a new outcome-selected re-entry policy.
Detailed events and frozen-signal diagnostics are in
`DATA/derived/job2_block_d/recovery_event_diagnostics_20260920/`.
