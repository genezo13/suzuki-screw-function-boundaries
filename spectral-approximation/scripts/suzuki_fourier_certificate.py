"""Validated real Fourier entries for the localized Weil form, 0<a<=1/2.

The logarithmic jump and multiplication terms are combined analytically.
Smooth integrals use exact Bernoulli-polynomial coefficients, exact polynomial
moments, and a uniform analytic remainder. No numerical quadrature is used.
See docs/audits/SUZUKI_V2_CLUSTER_CERTIFICATE.md for the derivation.
"""
from __future__ import annotations

from functools import lru_cache
import math

import mpmath as mp
import sympy as sp

from certificate_intervals import exact_prime_powers, interval_endpoints


def widen(value, radius):
    radius = abs(radius).b
    return value + mp.iv.mpf([-radius, radius])


def magnitude(value):
    return abs(value).b


def midpoint(value):
    lo, hi = interval_endpoints(value)
    return (lo+hi)/2


@lru_cache(maxsize=None)
def rational_smooth_coefficients(degree):
    result=[]
    for j in range(degree+1):
        coefficient=sp.bernoulli(j+1,sp.Rational(3,4))*2**j/sp.factorial(j+1)
        if j%2==0:
            coefficient-=sp.Rational(2,2**j*math.factorial(j))
        result.append((int(sp.numer(coefficient)),int(sp.denom(coefficient))))
    return tuple(result)


def si_cin_integer(n):
    """Enclose Si(2*pi*n), Cin(2*pi*n); positive integer n."""
    if n==0:
        return mp.iv.mpf(0),mp.iv.mpf(0)
    x=2*mp.iv.pi*n
    if n>=16:
        # Laplace representations of f,g, with a signed geometric remainder.
        f=mp.iv.mpf(0);g=mp.iv.mpf(0)
        for k in range(21):
            f+=(-1)**k*math.factorial(2*k)/x**(2*k+1)
            g+=(-1)**k*math.factorial(2*k+1)/x**(2*k+2)
        f=widen(f,math.factorial(42)/x**43)
        g=widen(g,math.factorial(43)/x**44)
        return mp.iv.pi/2-f,mp.iv.euler+mp.iv.log(x)+g
    # Convergent series. After decreasing terms, a geometric absolute tail
    # bound avoids relying on an ordinary-precision stopping decision.
    si=mp.iv.mpf(0);cin=mp.iv.mpf(0)
    odd=x;even=x*x/2
    for k in range(1000):
        si+=(-1)**k*odd/(2*k+1)
        cin+=(-1)**k*even/(2*k+2)
        odd=odd*x*x/((2*k+2)*(2*k+3))
        even=even*x*x/((2*k+3)*(2*k+4))
        ratio=x*x/((2*k+4)*(2*k+5))
        if ratio<mp.iv.mpf('0.5'):
            si_tail=magnitude(odd)/(2*k+3)/(1-ratio)
            cin_tail=magnitude(even)/(2*k+4)/(1-ratio)
            if si_tail<mp.iv.mpf('1e-45') and cin_tail<mp.iv.mpf('1e-45'):
                return widen(si,si_tail),widen(cin,cin_tail)
    raise ArithmeticError('series did not meet the certified tail threshold')


class FourierForm:
    def __init__(self,a,degree=56):
        self.a=mp.iv.mpf(str(a));self.length=2*self.a
        if not self.a>0 or not self.a<=mp.iv.mpf('0.5'):
            raise ValueError('validated smooth series currently restricted to 0<a<=0.5')
        self.degree=degree
        self.coefficients=[mp.iv.mpf(p)/q for p,q in rational_smooth_coefficients(degree)]
        L=self.length
        self.smooth_error=(2/mp.iv.pi*(L/mp.iv.pi)**(degree+1)/(1-L/mp.iv.pi)
             +2*mp.iv.exp(L/2)*(L/2)**(degree+1)/math.factorial(degree+1))
        self.primes=[]
        # exp(2a)<=e<3 on this range; equality events have zero translation
        # length but their pointwise coefficient still needs a decided formula.
        for number,p in exact_prime_powers(2):
            shift=mp.iv.log(number)
            if shift<self.length:
                self.primes.append((shift,mp.iv.log(p)/mp.iv.sqrt(number)))
            elif not shift>self.length:
                raise ValueError('undecided event; split aperture interval before matrix assembly')
        self.values={}

    def derivative_bound(self):
        L=self.length;J=self.degree;q=L/mp.iv.pi
        polynomial=sum((j*abs(c)*L**(j-1)
                        for j,c in enumerate(self.coefficients) if j),mp.iv.mpf(0))
        bernoulli_tail=2/mp.iv.pi**2*((J+1)*q**J/(1-q)+q**(J+1)/(1-q)**2)
        cosh_tail=mp.iv.exp(L/2)*(L/2)**J/math.factorial(J)
        return (polynomial+bernoulli_tail+cosh_tail).b

    def spectral_data(self,n):
        if n<0:
            f,diagonal=self.spectral_data(-n)
            return -f,diagonal
        if n in self.values:
            return self.values[n]
        L=self.length
        if n==0:
            real=[L**(j+1)/(j+1) for j in range(self.degree+2)]
            imag=[mp.iv.mpf(0) for _ in real]
        else:
            omega=n*mp.iv.pi/self.a
            real=[mp.iv.mpf(0)];imag=[mp.iv.mpf(0)]
            for j in range(1,self.degree+2):
                real.append(-j*imag[-1]/omega)
                imag.append((-L**j+j*real[-2])/omega)
        sine=sum((c*imag[j] for j,c in enumerate(self.coefficients)),mp.iv.mpf(0))
        cosine=sum((c*(real[j]-real[j+1]/L) for j,c in enumerate(self.coefficients)),mp.iv.mpf(0))
        sine=widen(sine,L*self.smooth_error)
        cosine=widen(cosine,L*self.smooth_error/2)
        si,cin=si_cin_integer(n)
        f=si/2+sine
        diagonal=((1 if n==0 else cin)-mp.iv.log(L)
                  -mp.iv.log(2*mp.iv.pi)-mp.iv.euler-2*cosine)
        for shift,weight in self.primes:
            angle=n*mp.iv.pi*shift/self.a
            f+=weight*mp.iv.sin(angle)
            diagonal-=2*weight*(1-shift/L)*mp.iv.cos(angle)
        if n==0:
            f=mp.iv.mpf(0)  # sine integrals vanish identically, including remainders
        self.values[n]=(f,diagonal)
        return f,diagonal

    def entry(self,n,m):
        fn,dn=self.spectral_data(n)
        if n==m:
            return dn
        fm,_=self.spectral_data(m)
        return (-1)**(n-m)*(fn-fm)/(mp.iv.pi*(n-m))

    def parity_entry(self,n,m,parity):
        if parity=='even':
            if n==0 and m==0:
                return self.entry(0,0)
            if n==0 or m==0:
                return mp.iv.sqrt(2)*self.entry(n,m)
            return self.entry(n,m)+self.entry(n,-m)
        if parity=='odd' and n>0 and m>0:
            return self.entry(n,m)-self.entry(n,-m)
        raise ValueError('invalid parity indices')

    def finite(self,N,parity):
        indices=list(range(0 if parity=='even' else 1,N+1))
        return [[self.parity_entry(n,m,parity) for m in indices] for n in indices]

    def high_f_bound(self,M):
        # |Si(2*pi*n)|<pi/2 for positive integer n, from its positive
        # Laplace remainder. Integration by parts bounds the smooth sine
        # integral using |r''|<=2*cosh(1/2)+exp(1/2)/4 and |r'''|<=8.
        half=mp.iv.mpf('0.5')
        sup=mp.iv.exp(half)+mp.iv.exp(-half)+mp.iv.exp(half)/4
        prime=sum((weight for _,weight in self.primes),mp.iv.mpf(0))
        return (mp.iv.pi/4+prime+(2*sup+8*self.length)*self.a/(mp.iv.pi*(M+1))).b
