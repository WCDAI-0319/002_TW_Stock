# Job 1 Monster50 Profit/Failure/Exit Replay

Status: `NOT_RUN__UPSTREAM_SELECT_ENTRY_INVALID`

D42/D43 Hold/Profit Exit, D44 Early Failure Exit, D69 Repeated-Loss Permission, and D72 Weak-only Company-Memory Exit remain preserved downstream priors. Replay is intentionally not run: doing so would attach downstream returns to an invalid outcome-selected Entry policy and could create a misleading optimization loop. No +50% label is used as a forced exit.
