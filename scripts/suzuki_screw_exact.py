#!/usr/bin/env python3
"""Exact arithmetic implementation of Suzuki's zeta screw function.

Suzuki defines the continuous even function ``g(t) = -Psi(t)`` by

    g(t) = -4(e^(|t|/2) + e^(-|t|/2) - 2)
           + sum_{n <= e^|t|} Lambda(n)/sqrt(n) (|t| - log n)
           - |t|/2 (digamma(1/4) - log(pi))
           - 1/4 (zeta(2,1/4)
                    - e^(-|t|/2) Phi(e^(-2|t|),2,1/4)).

This is not the unwrapped argument of xi(1/2+it).  The latter is a phase/zero-
counting object and was used incorrectly by legacy scripts in this repository.

References:
  Suzuki, JLMS 108 (2023), Eq. (1.1), with g=-Psi.
  Suzuki, arXiv:2606.09096 (2026), Eq. (1.3) and Eq. (2.2).
"""

from __future__ import annotations

import math
from functools import lru_cache

import mpmath as mp


def von_mangoldt_values(limit: int) -> list[mp.mpf]:
    """Return Lambda(n) for 0 <= n <= limit."""
    values = [mp.mpf("0")] * (limit + 1)
    sieve = [True] * (limit + 1)
    if limit >= 0:
        sieve[0] = False
    if limit >= 1:
        sieve[1] = False
    for p in range(2, math.isqrt(limit) + 1):
        if sieve[p]:
            for composite in range(p * p, limit + 1, p):
                sieve[composite] = False
    for p in range(2, limit + 1):
        if not sieve[p]:
            continue
        log_p = mp.log(p)
        power = p
        while power <= limit:
            values[power] = log_p
            power *= p
    return values


@lru_cache(maxsize=None)
def _constants(dps: int) -> tuple[mp.mpf, mp.mpf, mp.mpf, mp.mpf]:
    with mp.workdps(dps):
        quarter = mp.mpf("0.25")
        zeta_quarter = mp.zeta(2, quarter)
        psi_quarter = mp.digamma(quarter)
        psi_two = mp.digamma(2)
        linear_constant = (mp.log(2 * mp.pi) - psi_two) / 2
        return tuple(+value for value in (zeta_quarter, psi_quarter, psi_two, linear_constant))


@lru_cache(maxsize=None)
def _local_coefficients(terms: int, dps: int) -> tuple[mp.mpf, ...]:
    """Coefficients of Suzuki's convergent expansion for |t| < pi."""
    with mp.workdps(dps):
        quarter = mp.mpf("0.25")
        coefficients = [
            mp.zeta(2 - n, quarter) * mp.power(-2, n) / mp.factorial(n) / 4
            for n in range(2, terms + 1)
        ]
        return tuple(+value for value in coefficients)


def _prime_term(t: mp.mpf, lambdas: list[mp.mpf]) -> mp.mpf:
    upper = int(mp.floor(mp.e**t))
    if upper >= len(lambdas):
        raise ValueError(f"Lambda table ends at {len(lambdas) - 1}, but e^|t| requires {upper}")
    total = mp.mpf("0")
    for n in range(2, upper + 1):
        if lambdas[n] != 0:
            total += lambdas[n] / mp.sqrt(n) * (t - mp.log(n))
    return total


def g_direct(t: mp.mpf | float, lambdas: list[mp.mpf]) -> mp.mpf:
    """Evaluate g from Suzuki's defining Hurwitz-Lerch formula."""
    t = abs(mp.mpf(t))
    if t == 0:
        return mp.mpf("0")
    zeta_quarter, psi_quarter, _, _ = _constants(mp.mp.dps)
    lerch = mp.lerchphi(mp.e ** (-2 * t), 2, mp.mpf("0.25"))
    return (
        -4 * (mp.e ** (t / 2) + mp.e ** (-t / 2) - 2)
        + _prime_term(t, lambdas)
        - (t / 2) * (psi_quarter - mp.log(mp.pi))
        - mp.mpf("0.25") * (zeta_quarter - mp.e ** (-t / 2) * lerch)
    )


def g_local(
    t: mp.mpf | float,
    lambdas: list[mp.mpf],
    *,
    terms: int = 400,
) -> mp.mpf:
    """Evaluate g using Suzuki's expansion, valid for |t| < pi.

    The expansion handles the ``|t| log |t|`` cusp explicitly and is much faster
    than repeatedly evaluating the Hurwitz-Lerch function in adaptive quadrature.
    """
    t = abs(mp.mpf(t))
    if t == 0:
        return mp.mpf("0")
    if t >= mp.pi:
        raise ValueError(f"local expansion requires |t| < pi; received {t}")

    _, _, _, linear_constant = _constants(mp.mp.dps)
    coefficients = _local_coefficients(terms, mp.mp.dps)
    series = mp.mpf("0")
    t_power = t * t
    for coefficient in coefficients:
        series += coefficient * t_power
        t_power *= t

    return (
        mp.mpf("0.5") * t * mp.log(t)
        + linear_constant * t
        + _prime_term(t, lambdas)
        - 4 * (mp.e ** (t / 2) + mp.e ** (-t / 2) - 2)
        + series
    )


def required_lambda_limit(max_abs_t: float) -> int:
    """Return a safe Lambda-table limit for evaluations through max_abs_t."""
    return max(2, int(mp.floor(mp.e ** mp.mpf(str(max_abs_t)))) + 1)
