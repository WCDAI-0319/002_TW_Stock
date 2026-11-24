# Local Tools

Run these commands from a clean checkout of 002. `do job` uses the main-only entry.

- `python -B tools/dispatch.py transaction status` reads remote main, INPUT,
  STATE and TASK. Use `transaction sync --expect-main <sha>` to update a clean
  checkout.
- The Coordinator uses `publish` or the bounded `transition` documented in
  CENTRAL/DISPATCH_CONTRACT.md. Job 5 to Job 6 requires the recorded stage
  evidence and exact user approval with the same Writer. For ordinary publish
  supply the designated Writer thread. The original Writer syncs first, then uses
  `admit` and verifies remote RUNNING before work. Desktop and supervisor Writers use the same entry.
- Use `continue`, `interrupt` or `pending` on the same TASK for activity changes.
  `native-probe` reads the designated Writer match; checkout-bound historical
  tasks keep their native evidence probe.
- `source` publishes a clean local commit whose sole parent is exact remote main.
  Run `python -B tools/run_dispatch_checks.py --repo .` against that candidate.
  `complete` takes the exact CI-verified source SHA and Writer stop reference.
  `cancel` takes the exact user authority and stop reference.

## New dispatch INPUT

Use this header and add the task scope and acceptance detail after the blank line.
Keep the existing user authority and Writer binding. Complete the
[Roadmap Alignment Gate](../CENTRAL/DISPATCH_CONTRACT.md#roadmap-alignment-gate)
before submitting this file with `--input`.

```text
task_id: <task ID>
mainline_job: <authorized Job>
task_kind: <task kind>
uses_2026_outcomes: <true or false under the existing seal>
work_class: <work class>
user_authority: <user authority reference>
scope_paths: <exact write scopes separated by comma and space>
expected_deliverable: <verifiable outcome this task will deliver>
roadmap_alignment: <current stage and acceptance item this task completes, or confirmed blocker and its evidence>
```

See `transaction --help` for arguments. For the retired preflight, activity and
ACK scripts, read
`git show c844c9acf75af55798b3a3138d73467b7ed69e20:tools/README.md`.

Operational tools consume the canonical project, model and data owners.
