#!/usr/bin/env python3
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import mpmath as mp
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from suzuki_screw_exact import g_direct, g_local, von_mangoldt_values  # noqa: E402
from weil_screw_identity_verification import cosine_window_hat  # noqa: E402


class SuzukiV04Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        mp.mp.dps = 50
        cls.lambdas = von_mangoldt_values(32)

    def test_exact_screw_function_is_even_and_zero_at_origin(self) -> None:
        self.assertEqual(g_local(0, self.lambdas), 0)
        self.assertEqual(g_local(1, self.lambdas), g_local(-1, self.lambdas))

    def test_local_expansion_matches_defining_formula(self) -> None:
        cases = [
            (0.1, mp.mpf("1e-40")),
            (1.0, mp.mpf("1e-40")),
            (2.0, mp.mpf("1e-40")),
            (3.0, mp.mpf("1e-12")),
        ]
        for t, tolerance in cases:
            self.assertLess(abs(g_direct(t, self.lambdas) - g_local(t, self.lambdas)), tolerance)

    def test_cosine_transform_handles_removable_values(self) -> None:
        a = 1.25
        k = mp.pi / (2 * a)
        values = cosine_window_hat(np.array([float(k), -float(k), 0.0]), a)
        np.testing.assert_allclose(values[:2], [a, a], rtol=0, atol=1e-14)
        self.assertAlmostEqual(values[2], 4 * a / float(mp.pi), places=14)

    def test_weil_screw_identity_result(self) -> None:
        data = json.loads((ROOT / "results" / "weil_screw_identity_verification.json").read_text())
        self.assertEqual(data["status"], "verified_published_weil_suzuki_identity_on_cosine_windows")
        self.assertTrue(data["no_rh_proof_claim"])
        for row in data["results"]:
            self.assertLess(float(row["balanced_relative_difference"]), 1e-8)

    def test_projected_operator_diagnostics(self) -> None:
        data = json.loads((ROOT / "results" / "suzuki_operator_2026.json").read_text())
        self.assertEqual(data["status"], "exact_projected_operator_discretization")
        for row in data["results"]:
            self.assertLess(row["self_adjoint_error"], 1e-12)
            self.assertLess(row["projection_error"], 1e-12)
            self.assertLess(row["krein_form_difference"], 1e-12)

    def test_legacy_kernel_results_are_invalidated(self) -> None:
        for name in ["positivity_exploration.json", "suzuki_validation.json"]:
            data = json.loads((ROOT / "results" / name).read_text())
            self.assertTrue(data["do_not_use_for_suzuki_claims"])


if __name__ == "__main__":
    unittest.main()
