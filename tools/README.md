# Local Tools

Run these commands from a clean checkout of 002. `do job` uses the main-only entry.

- `python -B tools/dispatch.py transaction status` reads remote main, INPUT,
  STATE and TASK. Use `transaction sync --expect-main <sha>` to update a clean
  checkout.
- The Coordinator uses `publish` or the bounded `transition` documented in
  CENTRAL/DISPATCH_CONTRACT.md. For ordinary publish supply the designated Writer
  thread. The original Writer syncs first, then uses `admit` and verifies remote
  RUNNING before work. Desktop and supervisor Writers use the same entry.
- Use `continue`, `interrupt` or `pending` on the same TASK for activity changes.
  `native-probe` reads the designated Writer match; checkout-bound historical
  tasks keep their native evidence probe.
- `source` publishes a clean local commit whose sole parent is exact remote main.
  Run `python -B tools/run_dispatch_checks.py --repo .` against that candidate.
  `complete` takes the exact CI-verified source SHA and Writer stop reference.
  `cancel` takes the exact user authority and stop reference.

See `transaction --help` for arguments. For the retired preflight, activity and
ACK scripts, read
`git show c844c9acf75af55798b3a3138d73467b7ed69e20:tools/README.md`.

Operational tools consume the canonical project, model and data owners.
