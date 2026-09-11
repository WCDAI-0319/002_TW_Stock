# Tools

Operational verification only. Tools do not own project truth.

- `governance_audit.py`: deterministic semantic/structure checks for the governance invariants that can be machine-verified.

Runtime/watchers, ACK/finalizer choreography, dispatch payload byte limits, and duplicate state writers are retired. Machine evidence stays in tool/test output; surface only concise summaries to the LLM unless a failure needs detail.