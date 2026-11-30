from pathlib import Path
import sys
import unittest
import numpy as np
import mpmath as mp
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from suzuki_float_balls import Ball,exact,from_intervals,inv_pi_integer,verify_spd
from certificate_intervals import interval_endpoints


class FloatBallTests(unittest.TestCase):
    def setUp(self):
        self.context=mp.mp.dps,mp.iv.dps
        mp.mp.dps=100;mp.iv.dps=120
    def tearDown(self):mp.mp.dps,mp.iv.dps=self.context

    def assertEncloses(self,ball,reference):
        for i in range(reference.rows):
            for j in range(reference.cols):
                enclosed=mp.iv.mpf(float(ball.c[i,j]))+mp.iv.mpf([-ball.r.b,ball.r.b])
                lo,hi=interval_endpoints(enclosed)
                self.assertLessEqual(lo,reference[i,j]);self.assertGreaterEqual(hi,reference[i,j])

    def test_dot_rounding_cancellation_and_underflow(self):
        for a,b in [([[1e16,1,-1e16],[3,-2,7]],[[1,2],[1,4],[1,-3]]),
                    ([[1e-200,1e-200]],[[1e-200],[1e-200]])]:
            A=exact(a);B=exact(b)
            self.assertEncloses(A.dot(B),mp.matrix(A.c.tolist())*mp.matrix(B.c.tolist()))

    def test_input_radii_and_rectangular_products(self):
        A=Ball(np.array([[1.,-2.,3.],[4.,5.,-6.]]),mp.iv.mpf('.001'))
        B=Ball(np.array([[7.,8.],[-9.,10.],[11.,-12.]]),mp.iv.mpf('.002'))
        for sign in [-1,1]:
            a=mp.matrix(A.c.tolist());b=mp.matrix(B.c.tolist())
            for i in range(a.rows):
                for j in range(a.cols):a[i,j]+=sign*mp.mpf('.001')*(-1)**(i+j)
            for i in range(b.rows):
                for j in range(b.cols):b[i,j]+=sign*mp.mpf('.002')*(-1)**i
            self.assertEncloses(A.dot(B),a*b)

    def test_scalar_and_integer_pi_enclosures(self):
        denominators=[[1,-7],[513,4096]]
        ball=inv_pi_integer(denominators)
        self.assertEncloses(ball,mp.matrix([[1/(mp.pi*n) for n in row] for row in denominators]))
        x=from_intervals([[mp.iv.mpf(1)/3,mp.iv.sqrt(2)]])
        s=mp.iv.mpf(7)/11
        self.assertEncloses(x.scale(s),mp.matrix([[mp.mpf(7)/33,mp.sqrt(2)*7/11]]))

    def test_spd_witness_and_rejections(self):
        A=exact([[3,1],[1,2]])
        W=np.linalg.inv(np.linalg.cholesky(A.c).T)
        hx=[[float(x).hex() for x in row] for row in W]
        margin,_=verify_spd(A,hx);self.assertTrue(margin>0)
        for invalid in [exact([[1,2],[2,1]]),exact([[1,1],[1,1]])]:
            with self.assertRaises(ArithmeticError):verify_spd(invalid,[[float(x).hex() for x in row] for row in np.eye(2)])
        with self.assertRaises(ArithmeticError):exact([[float('nan')]])
        with self.assertRaises(ArithmeticError):Ball([[1]],mp.iv.mpf(-1))
        with self.assertRaises(ValueError):inv_pi_integer([[0]])


if __name__=='__main__':unittest.main()
