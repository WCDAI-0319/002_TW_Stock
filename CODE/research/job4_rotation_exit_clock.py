"""Conservative availability boundary for inherited native Exit events.

An inherited realized Exit date is observed by that session's close. It cannot
select a sale at the earlier open. Keep original row identities and metadata;
release the event at the first observed open strictly after that source date.
This changes the research lifecycle clock, not the original native artifact.
"""
from __future__ import annotations

import pandas as pd

from CODE.research.job4_rotation_replay import _date


CLOCK='NATIVE_EXIT_SOURCE_CLOSE_RELEASE_V2'


def causal_exit_records(records):
    """Share immutable metadata; derive one in-memory event availability map.

    No source outcome, current/future price or guessed target trigger enters
    this adapter. Even scheduled native exits use this conservative boundary.
    December31 releases may remain pending after the sealed evaluation end;
    no 2026 observations are loaded and no terminal liquidation is invented.
    """
    dates={record['release_date'] for record in records.values()}
    released={date:_date(date)+pd.Timedelta(days=1) for date in dates}
    result={}
    for identity,record in records.items():
        if 'exit_clock_definition' in record:
            raise ValueError('native event is already clock-bound; never defer twice')
        original=record['release_date']
        result[identity]={**record,'source_observed_exit_date':original,
            'release_date':released[original],'exit_clock_definition':CLOCK}
    return result
