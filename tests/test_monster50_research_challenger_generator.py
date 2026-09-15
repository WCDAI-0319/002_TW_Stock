import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from CODE.monster50.research_challenger_generator import generate_frozen_challenger_candidates


FIELDS = [
    "date", "code", "industry_rs20", "stock_vs_ind20", "vol20", "ret60",
    "vol5_20", "ret20", "decision_time_only",
]


def manifest(challenger):
    directory = {
        "M50-A": "job73r_m50_a_20260914",
        "M50-B": "job73r_m50_b_20260914",
        "M50-C": "job73r_m50_c_20260914",
    }[challenger]
    path = Path(__file__).resolve().parents[1] / "DATA" / "derived" / "monster50_job1" / directory / "protocol_manifest.json"
    return json.loads(path.read_text(encoding="utf-8"))


class FrozenResearchChallengerGeneratorTests(unittest.TestCase):
    @staticmethod
    def _row(date, code, value, **overrides):
        row = dict(zip(FIELDS, [date, code, value, value, value, value, value, value, True]))
        row.update(overrides)
        return row

    def _snapshot(self, current):
        prior = [
            self._row(str(date.date()), f"{1000 + index:04d}", float(index))
            for index, date in enumerate(pd.bdate_range("2017-01-02", periods=252), start=1)
        ]
        return pd.DataFrame(prior + current)

    def test_m50_b_confirmation_cap_and_tie_break_use_prior_only_reference(self):
        current = [
            self._row("2017-12-20", code, 300.0, stock_vs_ind20=stock)
            for code, stock in (("2330", 252), ("2317", 252), ("2303", 251), ("2454", 250), ("2412", 249), ("2881", 248))
        ]
        candidates = generate_frozen_challenger_candidates(self._snapshot(current), manifest("M50-B"))
        self.assertEqual(["2317", "2330", "2303", "2454", "2412"], candidates["code"].tolist())
        self.assertEqual([3] * 5, candidates["confirmation_count"].tolist())

    def test_m50_a_and_m50_c_use_their_own_frozen_dispatch_rules(self):
        current = [
            self._row("2017-12-20", "1111", 300.0),
            self._row("2017-12-20", "2222", 300.0, vol20=1.0),
            self._row("2017-12-20", "3333", 100.0),
        ]
        snapshot = self._snapshot(current)
        a = generate_frozen_challenger_candidates(snapshot, manifest("M50-A"))
        c = generate_frozen_challenger_candidates(snapshot, manifest("M50-C"))
        self.assertEqual(["2222", "1111", "3333"], a["code"].tolist())
        self.assertEqual(["2222"], c["code"].tolist())

    def test_rejects_unlisted_input_and_manifest_sha_mismatch_before_generation(self):
        snapshot = self._snapshot([self._row("2017-12-20", "1111", 300.0)])
        with self.assertRaisesRegex(ValueError, "forbidden or unexpected"):
            generate_frozen_challenger_candidates(snapshot.assign(label_hit_50pct=True), manifest("M50-B"))
        bad_manifest = {**manifest("M50-B"), "configuration_sha256": "0" * 64}
        with self.assertRaisesRegex(ValueError, "manifest SHA"):
            generate_frozen_challenger_candidates(snapshot, bad_manifest)

    def test_rejects_a_self_consistent_but_unapproved_frozen_manifest(self):
        snapshot = self._snapshot([self._row("2017-12-20", "1111", 300.0)])
        mutated = json.loads(manifest("M50-B")["canonical_configuration_json"])
        mutated["candidate_cap_per_date"] = 4
        canonical = json.dumps(mutated, sort_keys=True, separators=(",", ":"))
        self_consistent = {
            **manifest("M50-B"),
            "canonical_configuration_json": canonical,
            "configuration_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
        }
        with self.assertRaisesRegex(ValueError, "dispatch-frozen SHA"):
            generate_frozen_challenger_candidates(snapshot, self_consistent)

    def test_prior_percentiles_do_not_rescan_the_full_universe_for_each_session(self):
        snapshot = self._snapshot([
            self._row("2017-12-20", "2330", 300.0),
        ])
        with patch("CODE.monster50.research_challenger_generator.np.cumsum", wraps=np.cumsum) as cumsum:
            generate_frozen_challenger_candidates(snapshot, manifest("M50-A"))
        self.assertLessEqual(cumsum.call_count, 5)

    def test_m50_a_does_not_compute_unused_prior_quantile_thresholds(self):
        snapshot = self._snapshot([self._row("2017-12-20", "2330", 300.0)])
        with patch.object(pd.Series, "expanding", side_effect=AssertionError("unexpected quantile pass")):
            candidates = generate_frozen_challenger_candidates(snapshot, manifest("M50-A"))
        self.assertEqual(["2330"], candidates["code"].tolist())


if __name__ == "__main__":
    unittest.main()
