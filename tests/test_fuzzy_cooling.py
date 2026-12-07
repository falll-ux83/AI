"""Unit test untuk Smart Cooling System berbasis Logika Fuzzy Mamdani."""

from __future__ import annotations

import unittest

from src.evaluation import evaluate_scenarios
from src.fuzzy_cooling import RULE_DEFINITIONS, SmartCoolingFuzzySystem, classify_fan_speed
from src.scenarios import FIVE_LAB_SCENARIOS, TELEMETRY_BENCHMARK_DATASET


class TestSmartCoolingFuzzySystem(unittest.TestCase):
    """Pengujian unit untuk memastikan kesesuaian model dengan laporan."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.system = SmartCoolingFuzzySystem()

    def test_rule_base_completeness(self) -> None:
        """Memastikan terdapat tepat 27 aturan unik (3 x 3 x 3 kombinasi)."""
        self.assertEqual(len(RULE_DEFINITIONS), 27)
        combos = {
            (r.cpu_temp, r.cpu_load, r.room_temp)
            for r in RULE_DEFINITIONS
        }
        self.assertEqual(len(combos), 27)

    def test_membership_vertices(self) -> None:
        """Memverifikasi titik puncak dan batas fungsi keanggotaan sesuai Bab IV 4.2.a."""
        deg = self.system.fuzzify(62.5, 55.0, 28.0)
        self.assertAlmostEqual(deg["cpu_temp"]["normal"], 1.0, places=4)
        self.assertAlmostEqual(deg["cpu_load"]["sedang"], 1.0, places=4)
        self.assertAlmostEqual(deg["room_temp"]["hangat"], 1.0, places=4)

        deg_low = self.system.fuzzify(30.0, 0.0, 18.0)
        self.assertAlmostEqual(deg_low["cpu_temp"]["dingin"], 1.0, places=4)
        self.assertAlmostEqual(deg_low["cpu_load"]["rendah"], 1.0, places=4)
        self.assertAlmostEqual(deg_low["room_temp"]["sejuk"], 1.0, places=4)

        deg_high = self.system.fuzzify(100.0, 100.0, 40.0)
        self.assertAlmostEqual(deg_high["cpu_temp"]["panas"], 1.0, places=4)
        self.assertAlmostEqual(deg_high["cpu_load"]["tinggi"], 1.0, places=4)
        self.assertAlmostEqual(deg_high["room_temp"]["panas"], 1.0, places=4)

    def test_output_within_bounds(self) -> None:
        """Memastikan output RPM selalu berada pada rentang 800..3000 RPM."""
        test_points = [
            (30.0, 0.0, 18.0),
            (50.0, 40.0, 24.5),
            (62.5, 55.0, 28.0),
            (75.0, 78.0, 31.0),
            (100.0, 100.0, 40.0),
        ]
        for ct, cl, rt in test_points:
            rpm = self.system.compute(ct, cl, rt)
            self.assertGreaterEqual(rpm, 800.0)
            self.assertLessEqual(rpm, 3000.0)

    def test_manual_explanation_matches_skfuzzy(self) -> None:
        """Memastikan perhitungan manual Mamdani Min-Max Centroid identik dengan skfuzzy."""
        explanation = self.system.explain_calculation(50.0, 40.0, 24.5)
        self.assertGreater(len(explanation["active_rules"]), 1)
        self.assertAlmostEqual(
            explanation["centroid_rpm"],
            explanation["skfuzzy_rpm"],
            places=2,
        )

    def test_thermal_monotonicity(self) -> None:
        """Kenaikan suhu CPU tidak boleh menurunkan kecepatan kipas pada beban/ruang tetap."""
        temps = [35.0, 45.0, 55.0, 65.0, 75.0, 85.0, 95.0]
        rpms = [self.system.compute(t, 55.0, 28.0) for t in temps]
        for prev_rpm, next_rpm in zip(rpms, rpms[1:]):
            self.assertGreaterEqual(next_rpm, prev_rpm - 1e-6)

    def test_invalid_inputs_raise_value_error(self) -> None:
        """Input di luar semesta pembicaraan harus ditolak dengan ValueError."""
        with self.assertRaises(ValueError):
            self.system.compute(25.0, 50.0, 25.0)
        with self.assertRaises(ValueError):
            self.system.compute(50.0, 105.0, 25.0)
        with self.assertRaises(ValueError):
            self.system.compute(50.0, 50.0, 45.0)

    def test_scenarios_and_metrics(self) -> None:
        """Memastikan 5 skenario dan 15 data telemetri dapat dievaluasi tanpa error."""
        rows_5, metrics_5 = evaluate_scenarios(self.system, FIVE_LAB_SCENARIOS)
        self.assertEqual(len(rows_5), 5)
        self.assertEqual(classify_fan_speed(rows_5[0].predicted_rpm), "Lambat")
        self.assertEqual(classify_fan_speed(rows_5[-1].predicted_rpm), "Cepat")
        self.assertGreater(metrics_5.r2, 0.9)

        rows_15, metrics_15 = evaluate_scenarios(self.system, TELEMETRY_BENCHMARK_DATASET)
        self.assertEqual(len(rows_15), 15)
        self.assertGreater(metrics_15.r2, 0.9)


if __name__ == "__main__":
    unittest.main()
