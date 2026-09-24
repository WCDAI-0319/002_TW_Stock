"""Pure decision-time replacement matching for the Job3 Rescue queue."""
from __future__ import annotations

import pandas as pd


def choose_replacements(candidates: pd.DataFrame, holdings: pd.DataFrame, *, margin: float) -> pd.DataFrame:
    """Pair strongest new candidates with weakest distinct-code holdings.

    This function makes no execution or outcome decision.  The NAV adapter must
    still enforce next-open fills, cash, G and per-code concentration limits.
    """
    if margin < 0:
        raise ValueError("replacement margin must be non-negative")
    required = {"code", "priority_score"}
    if required.difference(candidates) or required.difference(holdings):
        raise ValueError("candidates and holdings require code and priority_score")
    incoming = candidates.sort_values(["priority_score", "code"], ascending=[False, True]).reset_index(drop=True)
    outgoing = holdings.sort_values(["priority_score", "code"], ascending=[True, True]).reset_index(drop=True)
    pairs: list[dict[str, object]] = []
    used_outgoing: set[str] = set()
    for candidate in incoming.itertuples(index=False):
        if candidate.code in set(holdings.code):
            continue
        eligible = outgoing.loc[~outgoing.code.isin(used_outgoing)]
        if eligible.empty:
            break
        weakest = eligible.iloc[0]
        if float(candidate.priority_score) < float(weakest.priority_score) + margin:
            break
        pairs.append({"incoming_code": candidate.code, "outgoing_code": weakest.code, "incoming_score": float(candidate.priority_score), "outgoing_score": float(weakest.priority_score)})
        used_outgoing.add(weakest.code)
    return pd.DataFrame(pairs, columns=["incoming_code", "outgoing_code", "incoming_score", "outgoing_score"])
