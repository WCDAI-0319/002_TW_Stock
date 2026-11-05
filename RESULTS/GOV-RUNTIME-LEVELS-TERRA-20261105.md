# GOV-RUNTIME-LEVELS-TERRA-20261105

Task: GOV-RUNTIME-LEVELS-TERRA-20261105
Status: COMPLETE
terminal_status_sync_token: TERRA1105
jev_checkpoint_manifest: RESULTS/GOV-RUNTIME-LEVELS-TERRA-20261105.json

Source checkpoint: bde1c2a77b11ce6ac158b30ccb4a900a59fa2b05. This is the source/package report. Formal task closure requires exact pushed-main governance CI, matching COMPLETE ACK and transport retirement; their durable external records own those results.

| Level | Current mapping | Invocation rule |
|---|---|---|
| L1 | Luna medium | Automatic |
| L2 | Terra medium | Automatic |
| L3 | Sol high | Automatic |
| L4 | Sol xhigh | Automatic |
| L5 | Sol max | Automatic |
| L6 | Astra xhigh | Sealed, nonautomatic; exact task/unit explicit unseal approval required |

AI_RUNTIME_LEVELS owns the mapping. The parser validates six levels, the projection and router expose only five automatic profiles, and native-model equality cannot enable L6. Automatic and noncanonical manual aliases that point to the sealed model are rejected. Host-supplied PRO identity cannot bypass canonical L6 unseal approval. Legacy nonautomatic records retain their existing explicit authorization boundaries; this task invokes none of them.

The current writer is the original native Sol/XHigh thread. Terra availability and L6 activation were not probed or asserted. Tests use synthetic metadata. No paid model calls, credentials/permissions, 003_AI_Stock or OpenClaw P2 operations occurred.

Affected verification: 170 tests ran successfully (2 skips) in 198.38 seconds. Independent review found one sealed-identity alias gap; the original writer repaired it and 55 affected tests then passed in 4.28 seconds. These runs overlap and are not summed. The selected final governance check results and exact fingerprints are recorded once in the machine manifest. An initial affected run exposed an obsolete L6-absent expectation and a synthetic archive fixture lacking the certificate/READY/original-lock facts already required by the unchanged validator. Only that temporary test fixture was corrected; no historical task record or production validator was weakened. An incorrect focused testcase selector was corrected before the final passing run.

Previous task GOV-DISPATCH-LEAN-20261021 closed normally on main 19bda18984a89c0d16be5480037327a97960fb40: workflow 39562123957 attempt2 SUCCESS; ACK 50a56c4a790f821207b06a3da93ca50aac6e8804; transport retirement 2c6c8854ea14d0f1a0aa796a446c44d222b4f79a. Attempt1 and the unused historical waiver remain historical evidence. Frozen task records were not rewritten.

Job4.5 accepted science42/42 and UNVERIFIED historical provenance remain inherited, not reexecuted or newly certified. Research/model baseline/PIT/raw data, Job5-8, Freeze/production and sealed2026 remain unchanged. Token/billing savings are UNKNOWN.

## Next Gate

TERRA1105: verify this commit's actual normal CI/ACK/retirement records; once complete, await separately authorized work. No L6 activation, paid probe or other-project work is authorized.
