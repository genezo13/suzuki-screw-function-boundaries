import json
import unittest

from flint import arb, arb_mat, ctx
import mpmath as mp

import third_zero as z


class ThirdZeroTests(unittest.TestCase):
    def setUp(self):
        self.proposal = json.loads((z.HERE / "third-witness.json").read_text())

    def test_full_claim(self):
        result = z.certify(self.proposal)
        self.assertEqual(result["value"]["cells"], 900)
        self.assertEqual(result["slope"]["cells"], 650)
        self.assertEqual(result["third_zero"]["enclosure"],
                         ("25.010857579938", "25.010857580353"))
        self.assertEqual(result["third_zero"]["absolute_error_upper"], "2.07e-10")

    def test_missing_cell_rejected(self):
        self.proposal["slope"].pop(8)
        with self.assertRaisesRegex(ValueError, "mesh"):
            z.certify(self.proposal)

    def test_ineffective_coefficients_rejected(self):
        for key in ("value", "slope", "local"):
            with self.subTest(key=key):
                broken = {**self.proposal, key: [["0"]*128 for _ in self.proposal[key]]}
                with self.assertRaisesRegex(ArithmeticError, key):
                    z.certify(broken)

    def test_value_residual_against_quadrature(self):
        ctx.prec = 256
        t, g, c = map(arb, ("22.125", "14.25", "-0.75"))
        gram = arb_mat([[1+(2*g).sinc()]])
        computed = z.value_error(t, [g], [c], gram, arb(1), arb(0), arb(0))
        with mp.workdps(100):
            f = lambda x: mp.cos(mp.mpf("22.125")*x) + mp.mpf(".75")*mp.cos(mp.mpf("14.25")*x)
            ref = mp.sqrt(mp.quad(lambda x: f(x)**2, [-1, 0, 1]))
            self.assertTrue(computed.overlaps(arb(mp.nstr(ref, 90))))


if __name__ == "__main__":
    unittest.main()
