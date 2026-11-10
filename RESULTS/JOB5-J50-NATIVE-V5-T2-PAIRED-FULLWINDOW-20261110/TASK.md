task_id: JOB5-J50-NATIVE-V5-T2-PAIRED-FULLWINDOW-20261110
input_blob_sha: c0a0660698315c1a058ec87ed375578c16673f22
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: decbdf64d9e3cd445a7a78151bbe0a1609a71d00
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-10T05:46:07+00:00
stop_evidence: native-writer-turn/01a1c3fd-6ff5-7752-b318-c065d6145e08
completion_sha: f54de85f4c484e425089236dd5be9ee98d3b63e4
source_ci_run: 42767263372

## Writer execution | 2026-11-10

- Original C13 and fixed INPUT retained. Accepted main 0d5bb02c145e669e0f177205dc58c7849fea887c, STATE 315cb54941db9eee714691c53b35320ca9c3605d and TASK 974edf0621a93cea4415f4b73c18525d044ea5dc. Original native turn 01a1c3fd-6ff5-7752-b318-c065d6145e08. One L3 work package with no delegation or Jev.
- Admitted the shared 8404 stock/cash policy and reconciled the pair through 2017-08-30, 161 matched sessions. Revised original-funding NAV NT$1,088,050.27 and T+2 NAV NT$1,196,879.58. Earlier bridge matched 109 sessions through 2017-06-19 before the actual 8279 entitlement. The independent ledger audit and the paired checkpoint restart both pass.
- First unresolved close 2017-08-31. Issuer evidence fixes 2049's fractional amount at NT$0/9 but does not give the remittance date. Two evidenced calendar candidates produce different T+2 buying power and 3071 fills on 2017-09-01. Remaining 2,033 reconciled closes and full-window comparison are UNKNOWN. An issuer or transfer-agent remittance record is needed for an evidenced replay. A proxy would require a separately accepted modeled convention.
- [Report](REPORT.md), [artifact index](EVIDENCE/artifact-index.json), [materiality diagnostic](EVIDENCE/2049-cash-sensitivity.json), [checkpoint restart](EVIDENCE/checkpoint-restart-proof.json).
