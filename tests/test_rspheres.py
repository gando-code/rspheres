import json
from datetime import date
from math import nan
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError

from rspheres.benchmark import evaluate
from rspheres.contracts import Observation, actionable
from rspheres.models import reference_cases, sweep
from rspheres.recovery import stress
from rspheres.research import lookup


class PhysicsTests(TestCase):
    def test_reference_scales(self):
        cases = reference_cases()
        self.assertAlmostEqual(cases["impact_energy_j"] / 1e21, 1.414, places=3)
        self.assertAlmostEqual(cases["half_au_at_60_km_s_days"], 14.43, places=2)
        self.assertAlmostEqual(cases["dark_core_to_solar_tidal_scale_ratio"], 1e-6)
        self.assertAlmostEqual(cases["shell_mass_solar_at_one_au"] / 1e7, 5.065, places=3)

    def test_each_model_is_reproducible(self):
        result = sweep(23, 100)
        self.assertEqual(result, sweep(23, 100))
        self.assertEqual(set(result), set(stress(23, 100)))
        self.assertEqual(len(result), 10)
        for model in result.values():
            self.assertLessEqual(model["p05_design_quantile"], model["median"])
            self.assertLessEqual(model["median"], model["p95_design_quantile"])
        self.assertGreaterEqual(result["02"]["p05_design_quantile"], -1e-12)

    def test_followup_uses_matched_workload(self):
        result = evaluate(20261203, 4000)
        for key, item in result["deployment_days"].items():
            self.assertEqual(item["attempted_followups_per_arm"], 800)
            for true, false in zip(item["true_alerts"], item["false_alerts"]):
                self.assertLessEqual(true + false, 800)
            if key == "90":
                self.assertEqual(item["true_alerts"], [0, 0, 0, 0])


class EvidenceTests(TestCase):
    def test_causal_and_provenance_gate(self):
        frame = "synthetic-projection-v1"
        a = Observation("optical", "a", 0, frame, 1, 0.1)
        b = Observation("infrared", "b", 2, frame, 1, 0.1)
        spoof = Observation("infrared", "a", 2, frame, 1, 0.1)
        self.assertTrue(actionable((a, b), effect_days=6, decision_days=1, deploy_days=2))
        self.assertFalse(actionable((a, b), effect_days=5, decision_days=1, deploy_days=2))
        self.assertFalse(actionable((a, spoof), effect_days=6, decision_days=1, deploy_days=2))
        with self.assertRaises(ValueError):
            Observation("optical", "a", 0, frame, nan, 1)

    @patch("rspheres.research.sleep")
    @patch("rspheres.research.fetch")
    def test_research_candidates_are_deduplicated_and_scoped(self, fetch, _sleep):
        hit = {"DOI": "10.1234/ABC", "title": ["Infrared detection of an interstellar comet"]}
        fetch.return_value = json.dumps({"message": {"items": [hit, hit]}}).encode()
        result = lookup(date(2026, 12, 3))
        self.assertEqual(result["capabilities"]["02"]["status"], "no_matches_under_query")
        self.assertEqual(len(result["capabilities"]["01"]["candidates"]), 1)
        self.assertEqual(fetch.call_count, 10)

    @patch("rspheres.research.fetch")
    def test_rate_limit_is_not_a_negative_literature_finding(self, fetch):
        fetch.side_effect = HTTPError("url", 429, "rate limit", {}, None)
        result = lookup(date(2026, 12, 3))
        self.assertEqual(result["capabilities"]["01"]["status"], "source_unavailable")
        self.assertEqual(result["capabilities"]["10"]["status"], "skipped_after_rate_limit")
        self.assertEqual(fetch.call_count, 1)
