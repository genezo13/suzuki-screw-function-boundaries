from pathlib import Path
from fractions import Fraction
import json
import sys
import unittest
import mpmath as mp
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from certificate_intervals import interval_endpoints
from suzuki_float_balls import from_intervals,verify_spd
from suzuki_spectral_isolation import shifted_schur,trial_quotient,second_level_lower
from suzuki_v2_aperture_one_certificate import propose_factor


class SpectralIsolationTests(unittest.TestCase):
    def setUp(self):
        self.context=mp.mp.dps,mp.iv.dps
        mp.mp.dps=80;mp.iv.dps=100

    def tearDown(self):
        mp.mp.dps,mp.iv.dps=self.context

    def fixture(self):
        # A genuine coupled block operator and an intentionally imperfect Z.
        A=mp.matrix([[2,0,mp.mpf('.2'),mp.mpf('.1')],
                     [0,9,mp.mpf('.3'),mp.mpf('-.2')],
                     [mp.mpf('.2'),mp.mpf('.3'),4,0],
                     [mp.mpf('.1'),mp.mpf('-.2'),0,5]])
        T=mp.matrix([[2,1],[0,1]])
        Z=mp.matrix([[mp.mpf('.02'),mp.mpf('.04')],[mp.mpf('-.01'),0]])
        V=mp.matrix(4,2);V[:2,:]=T;V[2:,:]=-Z
        R=A[2:,:]*V
        iv=lambda M:mp.iv.matrix(M.tolist())
        Vi=iv(V);Ai=iv(A);Ri=Ai[2:,:]*Vi
        return A,T,Z,V,R,from_intervals((Vi.T*Ai*Vi).tolist()),from_intervals((Ri.T*Ri).tolist())

    def test_shifted_lower_bound_against_exact_schur_with_nonzero_residual(self):
        A,T,Z,V,R,K,E=self.fixture()
        iv=lambda M:mp.iv.matrix(M.tolist())
        shift=mp.mpf('1');beta=mp.iv.mpf(3)
        bound=shifted_schur(K,E,iv(V),iv(Z),beta,mp.iv.mpf(shift),mp.iv.mpf('.01'))
        exact_shift=A-shift*mp.eye(4)
        exact_schur=T.T*(exact_shift[:2,:2]-A[:2,2:]*exact_shift[2:,2:]**-1*A[2:,:2])*T
        # Upper-endpoint entry uncertainty has spectral norm <= d*r.
        center=mp.matrix(bound.c.tolist())
        radius=interval_endpoints(bound.r)[1]
        self.assertGreater(mp.eigsy(exact_schur-center,eigvals_only=True)[0],2*radius)
        verify_spd(bound,propose_factor(bound))
        self.assertGreater(mp.eigsy(A,eigvals_only=True)[0],shift)
        # A shift above the true ground cannot be certified by this lower bound.
        bad=shifted_schur(K,E,iv(V),iv(Z),beta,mp.iv.mpf('2.5'),mp.iv.mpf('.01'))
        self.assertLess(np.linalg.eigvalsh(bad.c)[0],0)
        with self.assertRaises(ArithmeticError):
            verify_spd(bad,[[float(x).hex() for x in row] for row in np.eye(2)])

    def test_rayleigh_encloses_exact_trial_energy_with_full_norm(self):
        A,T,Z,V,R,K,E=self.fixture()
        for j in range(2):
            q=trial_quotient(K,mp.iv.matrix(V.tolist()),j)
            reference=(V[:,j].T*A*V[:,j])[0]/mp.fdot(V[:,j],V[:,j])
            lo,hi=interval_endpoints(q)
            self.assertLessEqual(lo,reference);self.assertGreaterEqual(hi,reference)

    def test_codimension_bound_separates_ground_from_second_level(self):
        # The first coordinate is the tiny mode; tail spectrum begins at 9.
        # The codimension bound need not use an orthogonal complement to V_0.
        T=mp.iv.matrix([[10,0],[0,mp.iv.mpf('.5')]])
        Z=mp.iv.zeros(2,2)
        bound,_=second_level_lower(T,Z,mp.iv.mpf(0),mp.iv.mpf(9),mp.iv.mpf(1))
        self.assertTrue(bound>mp.iv.mpf('.01'))
        self.assertTrue(bound<=4)
        # Deleting the other coordinate cannot isolate the tiny first level.
        wrong,_=second_level_lower(T,Z,mp.iv.mpf(0),mp.iv.mpf(9),mp.iv.mpf(1),1)
        self.assertTrue(wrong<=mp.iv.mpf('.01'))

    def test_invalid_shift_and_coordinate_rejected(self):
        A,T,Z,V,R,K,E=self.fixture()
        Vi=mp.iv.matrix(V.tolist());Zi=mp.iv.matrix(Z.tolist())
        for shift,epsilon in [(-1,1),(3,1),(4,1),(1,0),(1,-1)]:
            with self.assertRaises(ValueError):
                shifted_schur(K,E,Vi,Zi,mp.iv.mpf(3),mp.iv.mpf(shift),mp.iv.mpf(epsilon))
        with self.assertRaises(ValueError):trial_quotient(K,Vi,2)
        with self.assertRaises(ValueError):
            second_level_lower(mp.iv.matrix(T.tolist()),Zi,mp.iv.mpf(1),mp.iv.mpf(3),mp.iv.mpf('.01'),2)

    def test_nonorthogonal_coordinate_restriction_uses_minmax(self):
        T=mp.matrix([[10,2],[1,mp.mpf('.5')]])
        # T*H*T=I, with strongly nonorthogonal columns of T.
        H=T.T**-1*T**-1
        A=mp.diag([0,0,9,10]);A[:2,:2]=H
        eigenvalues=mp.eigsy(A,eigvals_only=True)
        self.assertNotEqual(mp.fdot(T[:,0],T[:,1]),0)
        bound,_=second_level_lower(mp.iv.matrix(T.tolist()),mp.iv.zeros(2,2),
            mp.iv.mpf(0),mp.iv.mpf(9),mp.iv.mpf(1))
        lo,hi=interval_endpoints(bound)
        self.assertGreater(lo,eigenvalues[0])
        self.assertLessEqual(hi,eigenvalues[1])

    def test_shortened_claims_and_ground_trial_accuracy_by_exact_rationals(self):
        path=Path(__file__).resolve().parents[1]/'results/suzuki_v2_spectral_isolation.json'
        result=json.loads(path.read_text())['verified_result']
        even=next(row for row in result['sectors'] if row['parity']=='even')
        F=Fraction
        L=F('3e-30');U=F('6.004737e-30');B=F('2.178591e-25')
        self.assertLessEqual(L,F(result['ground_eigenvalue_lower']))
        self.assertGreaterEqual(U,F(result['ground_eigenvalue_upper']))
        self.assertLessEqual(B,F(even['second_even_eigenvalue_lower']))
        self.assertLessEqual(F('1.4414185e-28'),F(result['spectral_gap_lower']))
        p=(U-L)/(B-L)
        self.assertLess(p,F('.000014'))
        self.assertLess(2*p/(2-p),F('.00375')**2)


if __name__=='__main__':unittest.main()
