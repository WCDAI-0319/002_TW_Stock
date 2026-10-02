"""Evaluation-clock adapter for an existing canonical gross total-return series.

Only explicitly evidenced suspension sessions may carry the preceding quoted
index. This is mark-to-last-traded-price accounting, not an official fund NAV,
a strategy signal, a new benchmark source, or an annual reset.
"""

import numpy as np
import pandas as pd


def _dates(values, name):
    dates = pd.DatetimeIndex(pd.to_datetime(list(values), errors="raise"))
    if (dates.isna().any() or dates.has_duplicates or dates.tz is not None
            or not dates.equals(dates.normalize())
            or ((dates.year < 2017) | (dates.year > 2025)).any()):
        raise ValueError(f"{name}: unique naive 2017-2025 session dates required")
    return dates


def align_benchmark(source, calendar, suspension_references):
    """Return an in-memory continuous evaluation view; never write a source copy.

    ``suspension_references`` must exactly enumerate missing calendar sessions
    with their last preceding *source quote* dates. The caller owns verification
    of the announcement and the source hashes. All original quoted-date index
    values are preserved; arbitrary forward-fill and backward-fill are rejected.
    """
    required = {"date", "total_return_index"}
    if not required.issubset(source.columns):
        raise ValueError("benchmark source requires date and total_return_index")
    if not {"date", "source_quote_date"}.issubset(suspension_references.columns):
        raise ValueError("suspension references require date and source_quote_date")
    quoted = _dates(source.date, "source")
    sessions = _dates(calendar, "calendar").sort_values()
    carries = _dates(suspension_references.date, "references")
    if not len(quoted) or not len(sessions):
        raise ValueError("source and calendar cannot be empty")
    if len(quoted.difference(sessions)):
        raise ValueError("source quotes outside evaluation calendar")
    values = pd.to_numeric(source.total_return_index, errors="raise").to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("source indices must be finite and positive")
    index = pd.Series(values, index=quoted).sort_index()
    missing = sessions.difference(index.index)
    if set(missing) != set(carries):
        raise ValueError("reference patch must exactly match missing quote sessions")
    reference_dates = pd.to_datetime(suspension_references.source_quote_date, errors="raise")
    references = dict(zip(carries, reference_dates))
    result = pd.DataFrame({"date": sessions})
    result["total_return_index"] = index.reindex(sessions).to_numpy()
    result["source_quote_date"] = sessions
    result["is_suspension_carry"] = sessions.isin(missing)
    for row, date in enumerate(sessions):
        if date not in references:
            continue
        preceding = index.index[index.index < date]
        if not len(preceding) or references[date] != preceding[-1]:
            raise ValueError("suspension reference must be the last preceding source quote")
        result.loc[row, "total_return_index"] = index.loc[preceding[-1]]
        result.loc[row, "source_quote_date"] = preceding[-1]
    result["continuous_factor"] = result.total_return_index.div(result.total_return_index.shift()).fillna(1.)
    result["normalized_nav"] = result.total_return_index / result.iloc[0].total_return_index
    return result
