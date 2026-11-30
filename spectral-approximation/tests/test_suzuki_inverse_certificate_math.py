from pathlib import Path
import sys
import unittest
import mpmath as mp

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from certificate_intervals import interval_endpoints
from suzuki_inverse_certificate_math import weighted_column_gram_upper,reconstruction_lower
from suzuki_v2_cluster_certificate import verified_ldl
from suzuki_v2_aperture_one_inverse import verify_sector,validate_witness


class InverseCertificateMathTests(unittest.TestCase):
    def setUp(self):
        self.context=mp.mp.dps,mp.iv.dps
        mp.mp.dps=80;mp.iv.dps=100

    def tearDown(self):
        mp.mp.dps,mp.iv.dps=self.context

    def test_weighted_gram_dominates_correlated_unequal_columns(self):
        R=mp.iv.matrix([[100,mp.iv.mpf('0.01'),-2],[3,0,mp.iv.mpf('.1')]])
        bounds=[mp.iv.sqrt(sum(R[i,j]**2 for i in range(R.rows))).b for j in range(R.cols)]
        E=weighted_column_gram_upper(bounds)
        verified_ldl(E-R.T*R)
        with self.assertRaises(ValueError):
            weighted_column_gram_upper([mp.iv.mpf(-1)])
        self.assertEqual(weighted_column_gram_upper([mp.iv.mpf(0)])[0,0],0)

    def test_nonzero_inverse_residual_identity_and_reconstruction(self):
        # An intentionally imperfect inverse with residual inside and outside
        # its support. Test the identity without solving the witness equation.
        H=mp.matrix([[7,1],[1,6]])
        C=mp.matrix([[4,1,0],[1,5,1],[0,1,4]])
        B=mp.matrix([[1,2],[2,1],[1,-1]])
        T=mp.matrix([[2,1],[0,1]])
        Z=mp.matrix([[mp.mpf('.2'),mp.mpf('.1')],[0,0],[0,0]])
        Y=Z*T**-1
        R=B-C*Y
        K=H-B.T*Y-Y.T*B+Y.T*C*Y
        S=H-B.T*C**-1*B
        self.assertLess(mp.norm(K-R.T*C**-1*R-S),mp.mpf('1e-75'))
        RT=R*T;scaled=T.T*K*T-RT.T*RT/3
        delta=mp.mpf('.1')
        self.assertGreater(mp.eigsy(scaled,eigvals_only=True)[0],delta)
        lower,_=reconstruction_lower(mp.iv.matrix(T.tolist()),mp.iv.matrix(Z.tolist()),
            mp.iv.mpf(mp.nstr(mp.norm(RT),75))*mp.iv.mpf('1.000000001'),mp.iv.mpf(3),mp.iv.mpf('.1'))
        A=mp.matrix(5);A[:2,:2]=H;A[2:,:2]=B;A[:2,2:]=B.T;A[2:,2:]=C
        self.assertGreaterEqual(mp.eigsy(C,eigvals_only=True)[0],3)
        self.assertGreater(mp.eigsy(A,eigvals_only=True)[0],interval_endpoints(lower)[1])
        self.assertTrue(lower>0)

    def fixture(self,coupling=0):
        # Infinite diagonal operator with a single optional off-diagonal pair.
        # Its complement beyond 64 is exactly 4I; the arithmetic complement
        # bound returned with prime=0 is smaller, hence conservative here.
        class Form:
            def finite(self,N,parity):
                return [[self.parity_entry(i,j,parity) for j in range(N+1)] for i in range(N+1)]
            def parity_entry(self,n,m,parity):
                if n==m:return mp.iv.mpf(1 if n<=64 else 4)
                return mp.iv.mpf(coupling if {n,m}=={0,129} else 0)
            def smooth_double_tail(self,N):return mp.iv.mpf(0)
            def high_f_bound(self,M):return mp.iv.mpf(0)
            def spectral_data(self,m):return mp.iv.mpf(0),mp.iv.mpf(4)
        witness={'parity':'even','fourier_cutoff':64,'inverse_support_through':128,
            'explicit_residual_through':1024,'tail_expansion_order':24,'scaled_margin':'0.01',
            'rational_corrected_basis':[['1' if i==j else '0' for j in range(65)] for i in range(129)],
            'rational_test_direction':['1']+['0']*64}
        return Form(),witness

    def test_full_matrix_pass_branch_on_known_positive_infinite_operator(self):
        form,witness=self.fixture()
        result=verify_sector(form,mp.iv.mpf(0),witness)
        self.assertTrue(result['full_form_positivity_certified'])
        self.assertGreater(mp.mpf(result['full_form_lower']),0)
        self.assertLess(mp.mpf(result['full_form_lower']),1)

    def test_failure_branch_and_malformed_witness_rejection(self):
        form,witness=self.fixture(coupling=2)
        result=verify_sector(form,mp.iv.mpf(0),witness)
        self.assertFalse(result['full_form_positivity_certified'])
        self.assertLess(mp.mpf(result['near_residual_schur_surrogate'][1]),0)
        witness['rational_corrected_basis'].pop()
        with self.assertRaises(ValueError):validate_witness(witness)


if __name__=='__main__':
    unittest.main()
