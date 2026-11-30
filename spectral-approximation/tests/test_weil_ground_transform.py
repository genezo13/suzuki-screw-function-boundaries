"""Independent normalization checks and failure cases for the transform certificate."""
import json
from decimal import Decimal
import sys
import unittest
from pathlib import Path

import mpmath as mp
from flint import arb, arb_mat, ctx

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_weil_ground_gap import certify, projected_derivative_error
from check_weil_ground_transform_zero import main as enclose_local_zeros, transform_pair


class TransformTests(unittest.TestCase):
    def test_cosine_basis_and_slope_against_quadrature(self):
        mp.iv.dps = 60
        with mp.workdps(90):
            t = mp.mpf('14.125')
            f = lambda x: 3/mp.sqrt(2) - 2*mp.cos(mp.pi*x) + mp.cos(2*mp.pi*x)
            actual = transform_pair(list(map(mp.iv.mpf, [3, -2, 1])), mp.iv.mpf('14.125'))
            references = (mp.quad(lambda x: f(x)*mp.cos(t*x), [-1, 0, 1]),
                          mp.quad(lambda x: -x*f(x)*mp.sin(t*x), [-1, 0, 1]))
            for interval, reference in zip(actual, references):
                self.assertLessEqual(mp.mpf(interval.a), reference)
                self.assertGreaterEqual(mp.mpf(interval.b), reference)

    def test_gram_residual_against_integral(self):
        ctx.prec = 256
        t, g, c = arb('21.125'), arb('14.25'), arb('-0.75')
        gram = arb_mat([[1 + (2*g).sinc()]])
        computed = projected_derivative_error(t, [g], [c], gram, arb(1), arb(0), arb(0))
        with mp.workdps(100):
            y = lambda x: -x*mp.sin(mp.mpf('21.125')*x) + mp.mpf('0.75')*mp.cos(mp.mpf('14.25')*x)
            ref = mp.sqrt(mp.quad(lambda x: y(x)**2, [-1, 0, 1]))
            self.assertTrue(computed.overlaps(arb(mp.nstr(ref, 90))))

    def test_printed_enclosures_and_cover(self):
        result = enclose_local_zeros()
        second = result['crossing_near_second_zeta_ordinate']
        for record, lower, upper, left, right, radius in [
                (result, 'first_ground_transform_zero_lower', 'first_ground_transform_zero_upper',
                 '14.1347251417331151', '14.1347251417362725', '1.58e-12'),
                (second, 'zero_lower', 'zero_upper', '21.022039638749627', '21.022039638793483', '2.20e-11')]:
            self.assertGreaterEqual(Decimal(record[lower]), Decimal(left))
            self.assertLessEqual(Decimal(record[upper]), Decimal(right))
            self.assertLess(Decimal(record['absolute_height_difference_upper']), Decimal(radius))
        self.assertGreater(Decimal(result['transform_lower_on_0_to_13']), Decimal('0.0018139'))
        self.assertLess(Decimal(result['derivative_upper_on_13_to_14_14']), Decimal('-0.0004792'))
        self.assertGreater(Decimal(result['absolute_derivative_lower_on_local_interval']), Decimal('0.0010977'))
        self.assertGreater(Decimal(second['local_derivative_lower']), Decimal('0.0000790193'))
        data = json.loads((ROOT/'results/weil_ground_gap_witness.json').read_text())
        self.assertEqual(certify(data)['fine_cells'], 711)

    def test_incomplete_mesh_and_ineffective_witness_are_rejected(self):
        data = json.loads((ROOT/'results/weil_ground_gap_witness.json').read_text())
        with self.assertRaisesRegex(ValueError, 'quarter step'):
            certify({**data, 'rows': data['rows'][:-1]})
        with self.assertRaisesRegex(ArithmeticError, 'Sign cover'):
            certify({**data, 'rows': [['0']*128 for _ in data['rows']]})
