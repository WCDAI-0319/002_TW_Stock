# Block C1 — TWSE MI_INDEX historical dated-route probe

Nine representative TWSE trading dates, one from every 2017--2025 year, were
requested directly as `MI_INDEX?response=json&date=YYYYMMDD`. Every response
returned HTTP 200 / `stat: OK`, echoed its requested date, and had the same
ten-table schema. Raw response hashes, requested/returned dates, table titles,
fields, and provenance URLs are recorded in
`DATA/derived/job2_block_c/mi_index_c1_20260920/mi_index_c1_probe.csv`.

The endpoint consistently supplies a market advance/decline/unchanged table.
It does **not** supply 0050 presence or OHLC, nor a per-security table with
volume and price-direction fields: all nine probes are false for those required
D5 components. Therefore C1 establishes a historically dated, schema-continuous
partial breadth source, but `MI_INDEX` alone cannot reconstruct formal D5.

Raw payloads remain working source captures under
`DATA/raw/job2_block_c_mi_index_c1_20260920/`; their SHA-256 values are in the
tracked probe manifest. This result changes no DATA trust state and does not
release Crash D5/D7.
