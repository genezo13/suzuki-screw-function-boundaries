from fractions import Fraction
from pathlib import Path
import sys
import unittest

import mpmath as mp

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from certificate_intervals import (arithmetic_prime_sum, binary_fraction,
    decimal_interval, exact_prime_powers, interval_endpoints)


class CertificateIntervalTests(unittest.TestCase):
    def setUp(self):
        self.context = mp.mp.dps, mp.iv.dps
        mp.mp.dps = 30
        mp.iv.dps = 60

    def tearDown(self):
        mp.mp.dps, mp.iv.dps = self.context

    def test_prime_sum_contains_high_precision_reference(self):
        result, terms = arithmetic_prime_sum(1)
        lo, hi = map(binary_fraction, result._mpi_)
        mp.iv.dps = 140
        reference = sum((mp.iv.log(p)/mp.iv.sqrt(n)
                         for n,p in exact_prime_powers(7)), mp.iv.mpf(0))
        rlo, rhi = map(binary_fraction, reference._mpi_)
        self.assertEqual(terms, [2,3,4,5,7])
        self.assertLessEqual(lo, rlo)
        self.assertGreaterEqual(hi, rhi)

    def test_export_rounds_both_signs_outwards(self):
        for result in [mp.iv.log(2), -mp.iv.log(2), mp.iv.mpf(["-1e-70","2e-70"])]:
            lo,hi = map(binary_fraction, result._mpi_)
            text = decimal_interval(result, 40)
            self.assertLessEqual(Fraction(text[0]),lo)
            self.assertGreaterEqual(Fraction(text[1]),hi)

    def test_binary_endpoint_survives_smaller_ordinary_context(self):
        result=mp.iv.log(2)
        values=interval_endpoints(result)
        self.assertEqual(values[0]._mpf_,result._mpi_[0])
        self.assertEqual(values[1]._mpf_,result._mpi_[1])

    def test_uncertain_prime_event_encloses_both_sides(self):
        center=mp.iv.log(2)/2
        uncertain=center+mp.iv.mpf(["-1e-30","1e-30"])
        result,terms=arithmetic_prime_sum(uncertain)
        self.assertIn(2,terms)
        lo,hi=map(binary_fraction,result._mpi_)
        coefficient=mp.iv.log(2)/mp.iv.sqrt(2)
        self.assertLessEqual(lo,0)
        self.assertGreaterEqual(hi,binary_fraction(coefficient._mpi_[1]))
        below,_=arithmetic_prime_sum(center-mp.iv.mpf("1e-20"))
        above,_=arithmetic_prime_sum(center+mp.iv.mpf("1e-20"))
        self.assertEqual(binary_fraction(below._mpi_[1]),0)
        self.assertTrue(above>0)


if __name__ == "__main__":
    unittest.main()
