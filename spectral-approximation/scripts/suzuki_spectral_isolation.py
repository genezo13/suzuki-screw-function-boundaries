"""Certified shifted Schur bounds and codimension-one spectral isolation.

The shift uses R_t = R + t Z for V=[T;-Z]. No inverse is solved here.
All arguments of these helpers are already enclosed interval matrices or
float-center balls; see docs/audits/SUZUKI_V2_SPECTRAL_ISOLATION.md.
"""
import mpmath as mp
from suzuki_float_balls import from_intervals, point
from suzuki_inverse_certificate_math import reconstruction_lower


def shifted_schur(K, E, V, Z, beta, shift, epsilon):
    """Lower enclosure for V*(A-t)V - R_t*(C-t)^-1 R_t.

    R_t*R_t <= (1+eps) E + (1+1/eps)t^2 Z*Z by Young's
    inequality; this remains valid when the rounded inverse has residual.
    """
    if not shift >= 0 or not beta > shift or not epsilon > 0:
        raise ValueError('require 0 <= shift < beta and epsilon > 0')
    norm = from_intervals((V.T*V).tolist())
    znorm = from_intervals((Z.T*Z).tolist())
    shifted_residual = E.scale(1+epsilon).add(
        znorm.scale((1+1/epsilon)*shift**2))
    return K.add(norm.scale(-shift)).add(
        shifted_residual.scale(-1/(beta-shift)))


def trial_quotient(K, V, column=0):
    if not 0 <= column < V.cols:
        raise ValueError('trial column outside basis')
    norm = sum((V[i,column]**2 for i in range(V.rows)),mp.iv.mpf(0))
    if not norm > 0:
        raise ValueError('nonzero trial required')
    energy = point(K.c[column,column])+mp.iv.mpf([-K.r.b,K.r.b])
    return energy/norm


def second_level_lower(T, Z, residual_hs, beta, delta, omitted_column=0):
    """Min-max bound from the codimension-one condition u_j=0.

    T must be nonsingular, and T*S*T >= delta I must already be proved.
    The subspace is defined by low coordinates T u with u_j=0, not by
    deleting one Fourier mode or assuming a trial vector is an eigenvector.
    """
    if T.rows != T.cols or T.cols < 2 or Z.cols != T.cols:
        raise ValueError('compatible square low-coordinate basis required')
    if not 0 <= omitted_column < T.cols:
        raise ValueError('omitted column outside basis')
    columns=[j for j in range(T.cols) if j != omitted_column]
    reduced_T=mp.iv.matrix([[T[i,j] for j in columns] for i in range(T.rows)])
    reduced_Z=mp.iv.matrix([[Z[i,j] for j in columns] for i in range(Z.rows)])
    return reconstruction_lower(reduced_T,reduced_Z,residual_hs,beta,delta)
