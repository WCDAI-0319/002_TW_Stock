task_id: JOB5-NATIVE-V5-SOURCE-FIDELITY-20261109
input_blob_sha: a3e2d78818430a1d6b0123e8b65c480ac9e4e96d
writer_thread_id: 01a1b917-f969-71b0-b767-72d2cc294418
base_commit: 17a00237ede1cd2da9f05f2372ee8e94979a1005
status: COMPLETE
writer_stopped: true
native_codex_started: true
accepted_at: 2026-11-09T11:08:05+00:00
stop_evidence: native-writer-turn/01a1c00b-08a1-76f2-bce8-60cf67a6b402
completion_sha: ef72e9d8de5fd0a9ff711ca76bda0f83508480de
source_ci_run: 42609086027


## Source fidelity result

Resumed the same accepted Writer, INPUT and task. Original native turn `01a1bffd-d79c-7df0-a5ba-92706563f679` admitted main `1ebfaad03d96bd643306577593cc57d276fd7dd5`, STATE `4dcaa0964d454052d42149a09bc4547a989234d1`, TASK `9a0fb12b4aa384f351922d0028a66c5df334d186`. The original observation process exited 0 and its saved outputs were verified and integrated without another replay. The independent source witness was integrated from native completion event `0f624ef5adb94001f937a3edaad062149412faaa46c90c6db345bfb7a009a0fa`.

| Work package | Result |
|---|---|
| Fixed source and prior evidence | Prior baseline source `2b43f4170b7566d63213097f1a5a9d1e2c0e5d68`, exact CI run 42603566989. Original 35 bps archive `f9dc90460aab1edc6d1088d1bc1a516325edbc5a` and bound W12/W13 inputs verified. 496,969 native retained rows and base Exit dates match Job80. |
| Parity and read-only observation | 2,194 dates, 22,256 ordered actions, 5,027 admission metadata rows, 168 promotions and eight year boundaries equal the archive. The new intermediate trace records reproduced decisions. Original intermediate archive parity remains UNKNOWN. |
| Same-state dependency | 2,193 hidden-open and 14 price-variation cases. Hidden-open positive targets differ on 1,489 days and are not reached on 536 days. Two price-variation cases change target weights. No probe posts actions. |
| Formal exclusions | The 2018 fresh-cash first decision still needs 2017-12-29 complete MAIN/Select075, availability and first preopen intent. Formal executable comparison still needs the causal source vintage, decision-time route, lot, capacity, rights and confirmed T+2 evidence for a same-state second arm. Counterfactual orders, returns and executable qualification remain UNKNOWN. Existing bounded J5.1/J5.2 and T+2 receipts are reused at their prior grades. |

[Research report](REPORT.md) · [Evidence and hashes](EVIDENCE/artifact-index.json)
