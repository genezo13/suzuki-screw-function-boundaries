"""Higher-accuracy interval Fourier form at the fixed aperture a=1.

Kept separate so the existing a<=0.5 witness and source hashes are unchanged.
Polynomial degree 320 and 500-digit interval arithmetic are recommended;
ordinary moment recurrences at very low frequencies undergo large cancellation.
"""
import math
import mpmath as mp

from certificate_intervals import exact_prime_powers
from suzuki_fourier_certificate import (FourierForm,rational_smooth_coefficients,
                                      widen,magnitude)


def si_cin_high_accuracy(n):
    if n==0:
        return mp.iv.mpf(0),mp.iv.mpf(0)
    x=2*mp.iv.pi*n
    if n>=48:
        f=mp.iv.mpf(0);g=mp.iv.mpf(0)
        for k in range(61):
            f+=(-1)**k*math.factorial(2*k)/x**(2*k+1)
            g+=(-1)**k*math.factorial(2*k+1)/x**(2*k+2)
        f=widen(f,math.factorial(122)/x**123)
        g=widen(g,math.factorial(123)/x**124)
        return mp.iv.pi/2-f,mp.iv.euler+mp.iv.log(x)+g
    si=mp.iv.mpf(0);cin=mp.iv.mpf(0);odd=x;even=x*x/2
    for k in range(2000):
        si+=(-1)**k*odd/(2*k+1);cin+=(-1)**k*even/(2*k+2)
        odd*=x*x/((2*k+2)*(2*k+3))
        even*=x*x/((2*k+3)*(2*k+4))
        ratio=x*x/((2*k+4)*(2*k+5))
        if ratio<mp.iv.mpf('0.5'):
            si_tail=magnitude(odd)/(2*k+3)/(1-ratio)
            cin_tail=magnitude(even)/(2*k+4)/(1-ratio)
            if si_tail<mp.iv.mpf('1e-100') and cin_tail<mp.iv.mpf('1e-100'):
                return widen(si,si_tail),widen(cin,cin_tail)
    raise ArithmeticError('special-function remainder target not met')


class ApertureOneForm(FourierForm):
    def __init__(self,degree=320):
        if not isinstance(degree,int) or degree<2:
            raise ValueError('polynomial degree must be an integer at least two')
        self.a=mp.iv.mpf(1);self.length=mp.iv.mpf(2);self.degree=degree
        self.coefficients=[mp.iv.mpf(p)/q for p,q in rational_smooth_coefficients(degree)]
        L=self.length
        self.smooth_error=(2/mp.iv.pi*(L/mp.iv.pi)**(degree+1)/(1-L/mp.iv.pi)
             +2*mp.iv.exp(L/2)*(L/2)**(degree+1)/math.factorial(degree+1))
        if not (mp.iv.log(7)<self.length and self.length<mp.iv.log(8)):
            raise ArithmeticError('prime-power cutoff not resolved')
        self.primes=[(mp.iv.log(n),mp.iv.log(p)/mp.iv.sqrt(n)) for n,p in exact_prime_powers(7)]
        self.values={}

    def spectral_data(self,n):
        if n<0:
            f,d=self.spectral_data(-n)
            return -f,d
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
        sine=widen(sine,L*self.smooth_error);cosine=widen(cosine,L*self.smooth_error/2)
        si,cin=si_cin_high_accuracy(n)
        f=si/2+sine
        diagonal=((1 if n==0 else cin)-mp.iv.log(L)-mp.iv.log(2*mp.iv.pi)-mp.iv.euler-2*cosine)
        for shift,weight in self.primes:
            angle=n*mp.iv.pi*shift/self.a
            f+=weight*mp.iv.sin(angle)
            diagonal-=2*weight*(1-shift/L)*mp.iv.cos(angle)
        if n==0:
            f=mp.iv.mpf(0)
        self.values[n]=f,diagonal
        return f,diagonal

    def derivative_bounds(self):
        L=self.length;J=self.degree;q=L/mp.iv.pi
        k0=sum((abs(c)*L**j for j,c in enumerate(self.coefficients)),mp.iv.mpf(0))+self.smooth_error
        k1=self.derivative_bound()
        k2=sum((j*(j-1)*abs(c)*L**(j-2) for j,c in enumerate(self.coefficients) if j>=2),mp.iv.mpf(0))
        # Twice differentiated geometric coefficient tail, plus the exponential tail.
        k2+=2/mp.iv.pi**3*(J*(J+1)*q**(J-1)/(1-q)
              +2*(J+1)*q**J/(1-q)**2+2*q**(J+1)/(1-q)**3)
        k2+=mp.iv.exp(L/2)*(L/2)**(J-1)/(2*math.factorial(J-1))
        return k0.b,k1.b,k2.b

    def smooth_double_tail(self,N):
        k0,k1,k2=self.derivative_bounds()
        # Mixed distributional derivative includes the jump 2*r'''(0+) delta.
        jump_slope=abs(self.coefficients[1]).b
        corner_edge_area=4*k0+8*self.a*k1+4*self.a**2*k2+4*self.a*jump_slope
        constant=self.a*corner_edge_area/(2*mp.iv.pi**2)
        return (2*constant/N).b

    def high_f_bound(self,M):
        k0,k1,_=self.derivative_bounds()
        prime=sum((w for _,w in self.primes),mp.iv.mpf(0))
        return (mp.iv.pi/4+prime+(2*k0+k1*self.length)*self.a/(mp.iv.pi*(M+1))).b
