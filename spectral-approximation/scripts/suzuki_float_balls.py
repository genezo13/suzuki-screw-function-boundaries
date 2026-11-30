"""Float64 matrix centers with outward interval bounds for every entry.

Assumes IEEE binary64 round-to-nearest and standard dot-product GEMM
(including FMA/reassociation), without overflow. Error allowances include
gradual underflow. Numerical factorizations propose witnesses only.
"""
from dataclasses import dataclass
import numpy as np
import mpmath as mp


def point(x):
    return mp.iv.mpf(float(x))


def gamma(k):
    u=mp.iv.mpf(2)**-53
    return k*u/(1-k*u)


def tiny():
    return mp.iv.mpf(2)**-1074


def center_row_sum(array):
    d=array.shape[1]
    rounded=np.max(np.sum(np.abs(array),axis=1),initial=0)
    return (point(rounded)/(1-gamma(d+2))+(d+2)*tiny()).b


@dataclass
class Ball:
    c: np.ndarray
    r: object

    def __post_init__(self):
        self.c=np.asarray(self.c,dtype=np.float64)
        if not np.all(np.isfinite(self.c)) or not self.r>=0:
            raise ArithmeticError('nonfinite center or negative radius')
        if np.max(np.abs(self.c),initial=0)>1e140 or not self.r<mp.iv.mpf('1e140'):
            raise ArithmeticError('outside the checked no-overflow range')
        self.r=self.r.b

    @property
    def a(self):return point(np.max(np.abs(self.c),initial=0))
    @property
    def T(self):return Ball(self.c.T,self.r)

    def add(self,other):
        return Ball(self.c+other.c,self.r+other.r+gamma(2)*(self.a+other.a)+2*tiny())

    def scale(self,s):
        from suzuki_fourier_certificate import midpoint,magnitude
        q=float(midpoint(s));rq=magnitude(s-point(q)).b
        return Ball(self.c*q,abs(point(q))*self.r+self.a*rq+self.r*rq
                    +gamma(2)*self.a*abs(point(q))+2*tiny())

    def mul(self,other):
        return Ball(self.c*other.c,self.a*other.r+other.a*self.r+self.r*other.r
                    +gamma(2)*self.a*other.a+2*tiny())

    def dot(self,other):
        if self.c.ndim!=2 or other.c.ndim!=2 or self.c.shape[1]!=other.c.shape[0]:
            raise ValueError('incompatible matrix dimensions')
        k=self.c.shape[1]
        rows=center_row_sum(self.c);columns=center_row_sum(other.c.T)
        error=rows*other.r+columns*self.r+k*self.r*other.r
        product1=rows*other.a;product2=columns*self.a
        products=product1 if product1<product2 else product2
        error+=gamma(2*k+2)*products+(2*k+2)*tiny()/(1-gamma(2*k+2))
        return Ball(self.c@other.c,error)


def exact(array):
    return Ball(np.asarray(array,dtype=np.float64),mp.iv.mpf(0))


def from_intervals(values):
    from suzuki_fourier_certificate import midpoint,magnitude
    values=np.asarray(values,dtype=object)
    centers=np.empty(values.shape,dtype=np.float64);radius=mp.iv.mpf(0)
    for index in np.ndindex(values.shape):
        centers[index]=float(midpoint(values[index]))
        error=magnitude(values[index]-point(centers[index])).b
        if error>radius:radius=error
    return Ball(centers,radius)


def inv_pi_integer(denominator):
    """Enclose 1/(pi*d), for exactly representable nonzero integer d."""
    d=np.asarray(denominator,dtype=np.float64)
    if np.any(d==0) or np.any(np.abs(d)>2**52) or np.any(d!=np.floor(d)):
        raise ValueError('nonzero exactly representable integer denominators required')
    if not abs(mp.iv.pi-point(np.pi))<point(np.pi)*mp.iv.mpf(2)**-53:
        raise ArithmeticError('binary64 pi constant is not correctly rounded')
    center=1/(np.pi*d)
    return Ball(center,gamma(4)*point(np.max(np.abs(center)))/(1-gamma(4))+4*tiny())


def row_norm_upper(ball):
    d=ball.c.shape[1]
    rounded=np.max(np.sum(np.abs(ball.c),axis=1),initial=0)
    return (point(rounded)/(1-gamma(d+2))+d*ball.r+(d+2)*tiny()).b


def verify_spd(ball,inverse_cholesky_hex):
    n=ball.c.shape[0]
    if ball.c.shape!=(n,n):raise ValueError('square matrix required')
    W=exact([[float.fromhex(x) for x in row] for row in inverse_cholesky_hex])
    if W.c.shape!=(n,n):raise ValueError('factor dimensions mismatch')
    congruent=W.T.dot(ball.dot(W)).add(exact(-np.eye(n)))
    error=row_norm_upper(congruent)
    if not error<1:
        raise ArithmeticError('congruence distance from identity is not below one')
    return (1-error).a,error
