"""Exact inputs and outward serialization for mpmath interval certificates."""
from __future__ import annotations

from fractions import Fraction
import math

import mpmath as mp


def binary_fraction(endpoint) -> Fraction:
    sign, mantissa, exponent, _ = endpoint
    if not mantissa and exponent:
        raise ValueError("finite endpoints required")
    numerator = (-1 if sign else 1) * int(mantissa)
    return (Fraction(numerator * (1 << exponent)) if exponent >= 0
            else Fraction(numerator, 1 << -exponent))


def interval_endpoints(value):
    """Return exact binary endpoints, without string or low-precision rounding."""
    left, right = value._mpi_
    with mp.workprec(max(mp.mp.prec, left[3], right[3]) + 8):
        return mp.mpf(left), mp.mpf(right)


def decimal_endpoint(value, side: str, digits: int = 40) -> str:
    if side not in ("lower", "upper") or digits < 0:
        raise ValueError("side must be lower/upper and digits nonnegative")
    fraction = binary_fraction(value._mpi_[side == "upper"])
    scaled = fraction * 10**digits
    integer = math.floor(scaled) if side == "lower" else math.ceil(scaled)
    sign = "-" if integer < 0 else ""
    whole, decimal = divmod(abs(integer), 10**digits)
    return f"{sign}{whole}.{decimal:0{digits}d}" if digits else f"{sign}{whole}"


def decimal_interval(value, digits: int = 60) -> list[str]:
    return [decimal_endpoint(value, "lower", digits),
            decimal_endpoint(value, "upper", digits)]


def exact_prime_powers(limit: int) -> list[tuple[int, int]]:
    sieve = [True] * (limit + 1)
    if limit >= 0:
        sieve[0] = False
    if limit >= 1:
        sieve[1] = False
    for p in range(2, math.isqrt(limit) + 1):
        if sieve[p]:
            for multiple in range(p*p, limit+1, p):
                sieve[multiple] = False
    result = []
    for p in range(2, limit+1):
        if sieve[p]:
            power = p
            while power <= limit:
                result.append((power, p))
                power *= p
    return sorted(result)


def arithmetic_prime_sum(a):
    """Enclose the active sum, including uncertainty at an event boundary.

    The returned list is a conservative superset of active prime powers. For
    an undecided event add [0, coefficient.upper], so containment is valid on
    either side of the event. Never round a logarithm into an interval point.
    """
    a_iv = a if hasattr(a, "_mpi_") else mp.iv.mpf(str(a))
    if not a_iv > 0:
        raise ValueError("a must be strictly positive")
    cutoff = mp.iv.exp(2 * a_iv)
    lo, hi = map(binary_fraction, cutoff._mpi_)
    total = mp.iv.mpf(0)
    terms = []
    for number, prime in exact_prime_powers(math.floor(hi)):
        weight = mp.iv.log(mp.iv.mpf(prime)) / mp.iv.sqrt(mp.iv.mpf(number))
        if number <= lo:
            total += weight
        else:
            total += mp.iv.mpf([0, weight.b])
        terms.append(number)
    return total, terms
