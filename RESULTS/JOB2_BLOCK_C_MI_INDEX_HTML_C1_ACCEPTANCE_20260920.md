# Block C1 acceptance — TWSE dated MI_INDEX HTML route

Status: `PASS_RECONSTRUCTION_ROUTE`

The required route
`MI_INDEX?date=YYYYMMDD&response=html&type=ALLBUT0999` was directly probed on
18 representative dates: one normal and one stress date for each 2017--2025
calendar year. All returned HTTP 200 pages with requested-date report titles,
0050 present with O/H/L/C, stock advance/decline/unchanged counts, and a
per-security table containing security code, volume, and price-direction
fields. The dated HTML schema is continuous across this sample.

Every raw-response SHA-256, URL, date, title, schema, and a 0050 row sample is
in `DATA/derived/job2_block_c/mi_index_html_c1_20260920/mi_index_html_c1_probe_matrix.csv`.
Raw captures are retained in `DATA/raw/job2_block_c_mi_index_html_c1_20260920/`.

This passes the **route** acceptance gate only. D5 materialization must still
retrieve the full date range, record response provenance, establish historical
availability treatment under the project reconstruction doctrine, and rebuild
D7 before any Crash release conclusion.
