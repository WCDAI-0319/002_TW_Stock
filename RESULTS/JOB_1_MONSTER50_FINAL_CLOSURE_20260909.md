# Job 1 Monster50 Final Closure

Status: `MONSTER50_SOURCE_BLOCKED__USER_DECISION_REQUIRED`

## Current Lane

The primary lane remains the current rebuilt Monster50 D31/D36 stack with D42/D43, D44, D69 and D72 as documented downstream priors. D20 taxonomy and multiplier lineage remains `LEGACY_ONLY`.

## Source-Generated Closure Test

The current dependency manifest requires `PIT_CERTIFIED` status for raw market/benchmark, dated industry membership, corporate-action price convention and the fresh Select/Entry generator. The primary controlling technical fields are `industry_ret20`, `industry_rs20` and `stock_vs_ind20`.

| Required item | Current evidence | Result |
| --- | --- | --- |
| Dated 2017-2025 industry intervals | One reconciled 2017-01-03 TWSE category seed only; no complete interval/event chain | BLOCKED |
| Industry feature semantics | Cannot be calculated over the full period without static/current backfill | BLOCKED |
| Static/current backfill | Explicitly forbidden | NOT USED |
| Industry-free replacement | Requires explicit user authorization | NOT CREATED |
| Fresh Select/Entry generator | D31/D30 seeds use future-derived diagnostic selection; no independent production generator exists | BLOCKED |
| Raw benchmark / corporate-action source | `PIT_AMBER` / `PIT_UNVERIFIED`, not accepted as `PIT_CERTIFIED` | BLOCKED |

No Stage A/B/C validation was run: absent source-generated primary inputs would make a replay non-responsive to the governing source gate. No outcome-selected D31/D36 threshold was promoted, and no accepted-trade table was used as source truth.

## Required User Decision

Provide or explicitly authorize a versioned, PIT-certified 2017-2025 dated-industry interval source that supports the current D31 semantics. An industry-free Monster50 challenger is a separate definition change and requires explicit authorization.
