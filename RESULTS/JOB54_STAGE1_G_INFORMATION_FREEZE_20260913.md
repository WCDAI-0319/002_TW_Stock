# JOB54 Stage 1 information inventory freeze

Task: `JOB54-G-INFORMATION-EXPANSION-20260913`

The frozen inventory is [JOB54_STAGE1_G_INFORMATION_INVENTORY_20260913.csv](JOB54_STAGE1_G_INFORMATION_INVENTORY_20260913.csv), SHA256 `44fe841acd11dd83c695766196c5ea3bcbf3dfc255e37c1860dde92c2fff5272`. It contains exactly 16 acquisition candidates (four per approved family), so failed rows cannot be replaced.

Semantic de-duplication is conservative: existing ledger outputs such as stress breadth are not treated as proof that a named external series is represented. Only generic TWSE breadth, Nasdaq-semiconductor stress, and DGBAS industrial production have direct overlap evidence in the existing authority. All remaining named candidates require a canonical sensor crosswalk and their own source/PIT proof.

The inventory has no predictive-outcome fields. Its Stage-2 routes fail closed where historical public archives, release timestamps, vintage evidence, or source permissions are incomplete; no paid TWSE/TAIFEX history or prohibited auto-extraction is used.
