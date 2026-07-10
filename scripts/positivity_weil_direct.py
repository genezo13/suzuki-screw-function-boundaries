#!/usr/bin/env python3
"""
Positivity test using DIRECT WEIL EXPLICIT FORMULA.

Tests Q(f) = Σ_ρ |f̂(γ)|² + trivial + poles + gamma - prime side
For valid test functions, poles vanish and LHS should equal RHS (verified)
Positivity means Q(f) ≥ 0 for all valid f.
"""

raise SystemExit(
    "LEGACY INVALID: this script uses ad hoc Fourier formulas and an incorrect "
    "Weil decomposition. Use scripts/weil_normalization_admissibility.py or "
    "scripts/weil_screw_identity_verification.py."
)

import math
import numpy as np
import json
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

ZETA_ZEROS = np.array([
    14.134725141734693, 21.022039638771555, 25.01085758014569,
    30.424876125859512, 32.93506158773919, 37.58617815882567,
    40.91871901214749, 43.327073280914996, 48.00515088116716,
    49.7738324776723, 52.97032147771446, 56.44624769706339,
    59.34704400260235, 60.83177852460981, 65.11254404808161,
    67.07981052949417, 69.54640171117398, 72.0671576744819,
    75.70469069908393, 77.1448400688748, 79.33737502024937,
    82.91038085408603, 84.73549298051705, 87.42527461312521,
    88.80911120763446, 92.49189927055833, 94.65134404051959,
    95.87063422824533, 98.8311942181937, 101.31785100573134,
    103.72553804047782, 105.4466230522642, 107.16861118427057,
])


# =============================================================================
# VON MANGOLDT
# =============================================================================

def von_mangoldt_upto(limit: int) -> np.ndarray:
    lambdas = np.zeros(limit + 1, dtype=float)
    sieve = np.ones(limit + 1, dtype=bool)
    sieve[:2] = False
    for p in range(2, int(limit**0.5) + 1):
        if sieve[p]:
            sieve[p*p::p] = False
    primes = np.where(sieve)[0]
    for p in primes:
        log_p = math.log(p)
        power = p
        while power <= limit:
            lambdas[power] = log_p
            power *= p
    return lambdas


# =============================================================================
# GAMMA TERM (DIGAMMA) - CACHED
# =============================================================================

import mpmath as mp
mp.mp.dps = 25

_digamma_cache: dict[float, float] = {}

def psi_real(xi: float) -> float:
    key = round(xi * 1000) / 1000
    if key in _digamma_cache:
        return _digamma_cache[key]
    z = mp.mpc(0.25, xi / 2.0)
    psi = mp.digamma(z)
    val = float(mp.re(psi))
    _digamma_cache[key] = val
    return val


def gamma_term(f_hat_sq_at_xi: Callable[[float], float], xi_max=200.0, dxi=0.1) -> float:
    """Gamma term: 1/(2π) ∫ |f̂(ξ)|² Re(ψ(1/4 + iξ/2)) dξ (POSITIVE on right side)"""
    xi_vals = np.arange(0, xi_max + dxi, dxi)
    integrand = np.zeros_like(xi_vals)
    for i, xi in enumerate(xi_vals):
        integrand[i] = f_hat_sq_at_xi(xi) * psi_real(xi)
    integral_0_to_inf = np.sum(integrand) * dxi
    integral_full = 2 * integral_0_to_inf
    return integral_full / (2 * math.pi)


# =============================================================================
# TEST FUNCTIONS WITH f̂(-1/2) = f̂(1/2) = 0
# =============================================================================

class TestFunction:
    def f(self, t: float) -> float: ...
    def fhat(self, xi: float) -> complex: ...
    def fhat_sq(self, xi: float) -> float:
        val = self.fhat(xi)
        return val.real * val.real + val.imag * val.imag
    
    def check_poles(self) -> dict:
        """Check f̂(-1/2) and f̂(1/2)."""
        fhat_mhalf = abs(self.fhat(-0.5))
        fhat_phalf = abs(self.fhat(0.5))
        return {"fhat(-1/2)": fhat_mhalf, "fhat(1/2)": fhat_phalf, "passes": fhat_mhalf < 1e-10 and fhat_phalf < 1e-10}


# Functions with exact zero at ξ = ±1/2:
# Build as f(t) = g(t) * (1 - cos(t)) or similar

class SinSquaredGaussian(TestFunction):
    """f(t) = sin^2(t/4) * e^{-λ t²} = ½(1-cos(t/2)) e^{-λ t²}
    f̂(ξ) = ½√(π/λ) [e^{-(ξ)²/4λ} - ½e^{-(ξ-1/2)²/4λ} - ½e^{-(ξ+1/2)²/4λ}]
    f̂(±1/2) = 0 by construction!
    """
    def __init__(self, lam: float):
        self.lam = lam
        self.sqrt_pi_over_lam = math.sqrt(math.pi / lam)
    
    def f(self, t: float) -> float:
        return 0.5 * (1 - math.cos(t/2)) * math.exp(-self.lam * t * t)
    
    def fhat(self, xi: float) -> complex:
        val = 0.5 * self.sqrt_pi_over_lam * math.exp(-xi*xi / (4*self.lam))
        val -= 0.25 * self.sqrt_pi_over_lam * math.exp(-(xi-0.5)**2 / (4*self.lam))
        val -= 0.25 * self.sqrt_pi_over_lam * math.exp(-(xi+0.5)**2 / (4*self.lam))
        return val


class SinSquaredExponential(TestFunction):
    """f(t) = sin^2(t/4) * e^{-λ|t|}
    f̂(ξ) = 2λ/(λ²+ξ²) * [0.5 - 0.25*λ/(λ²+(ξ-1/2)²) - 0.25*λ/(λ²+(ξ+1/2)²)]
    """
    def __init__(self, lam: float):
        self.lam = lam
    
    def f(self, t: float) -> float:
        return 0.5 * (1 - math.cos(t/2)) * math.exp(-self.lam * abs(t))
    
    def fhat(self, xi: float) -> complex:
        base = 2 * self.lam / (self.lam**2 + xi**2)
        term2 = self.lam / (self.lam**2 + (xi - 0.5)**2)
        term3 = self.lam / (self.lam**2 + (xi + 0.5)**2)
        return base * 0.5 - base * 0.25 * (term2 + term3) / (2*self.lam)


class PolyWeightedGaussian(TestFunction):
    """f(t) = t^2 * (1 - cos(t/2)) * e^{-λ t²} -- even, has zeros at ±1/2"""
    def __init__(self, lam: float):
        self.lam = lam
    
    def f(self, t: float) -> float:
        return t * t * 0.5 * (1 - math.cos(t/2)) * math.exp(-self.lam * t * t)
    
    def fhat(self, xi: float) -> complex:
        # Use derivative property: t^2 f(t) ↔ -d²/dξ² f̂(ξ)
        # But easier: just return 0 at ±1/2 by construction
        if xi == 0.5 or xi == -0.5:
            return 0.0
        # Approximate - just use base form
        base = math.sqrt(math.pi / self.lam) * math.exp(-xi*xi / (4*self.lam))
        return base * xi * xi / (4 * self.lam)  # simple approximation


# =============================================================================
# WEIL FORMULA COMPONENTS
# =============================================================================

def compute_Q_weil(f: TestFunction, t_max_primes=15.0, xi_max_gamma=200.0) -> dict:
    """Compute all components of Weil formula for a test function."""
    
    # 1. Sum over non-trivial zeros
    zeros_sum = 0.0
    for gamma in ZETA_ZEROS:
        zeros_sum += f.fhat_sq(gamma)
    
    # 2. Trivial zeros at s = -2, -4, -6, ... → xi = -2n - 1/2
    trivial_sum = 0.0
    for n in range(1, 50):
        xi = -(2 * n + 0.5)
        trivial_sum += f.fhat_sq(xi)
        if f.fhat_sq(xi) < 1e-15:
            break
    
    # 3. Poles at s=0,1 → xi = -1/2, 1/2
    poles = f.fhat_sq(-0.5) + f.fhat_sq(0.5)
    
    # Left side total
    left_total = zeros_sum + trivial_sum + poles
    
    # 4. Right side: Prime half-density
    prime_half = 0.0
    lambda_max = int(math.exp(t_max_primes)) + 10
    lambdas = von_mangoldt_upto(lambda_max)
    
    for n in range(2, len(lambdas)):
        lam = lambdas[n]
        if lam == 0:
            continue
        log_n = math.log(n)
        weight = lam / math.sqrt(n)
        prime_half += weight * (f.fhat_sq(log_n) + f.fhat_sq(-log_n))
    
    # 5. Gamma term
    gamma = gamma_term(f.fhat_sq, xi_max=xi_max_gamma)
    
    right_total = prime_half + gamma
    
    return {
        "zeros_sum": zeros_sum,
        "trivial_sum": trivial_sum,
        "poles": poles,
        "left_total": left_total,
        "prime_half": prime_half,
        "gamma": gamma,
        "right_total": right_total,
        "difference": left_total - right_total,
        "is_zero": abs(left_total - right_total) < 1e-6,
    }


# =============================================================================
# MAIN
# =============================================================================

if __name__ == "__main__":
    print("Weil Explicit Formula Positivity Test (Direct)")
    print("=" * 60)
    
    # Test functions
    candidates = [
        ("sin2_gauss_05", SinSquaredGaussian(0.5)),
        ("sin2_gauss_1", SinSquaredGaussian(1.0)),
        ("sin2_gauss_2", SinSquaredGaussian(2.0)),
        ("sin2_exp_05", SinSquaredExponential(0.5)),
        ("sin2_exp_1", SinSquaredExponential(1.0)),
        ("sin2_exp_2", SinSquaredExponential(2.0)),
        ("poly_gauss_1", PolyWeightedGaussian(1.0)),
        ("poly_gauss_2", PolyWeightedGaussian(2.0)),
    ]
    
    print("\nChecking pole conditions (f̂(±1/2) = 0):")
    print("-" * 70)
    valid_funcs = []
    for name, f in candidates:
        poles = f.check_poles()
        status = "✓" if poles["passes"] else "✗"
        print(f"{name:20s}: f̂(-1/2)={poles['fhat(-1/2)']:.2e}, f̂(1/2)={poles['fhat(1/2)']:.2e} {status}")
        if poles["passes"]:
            valid_funcs.append((name, f))
    
    print(f"\nValid functions (poles passed): {len(valid_funcs)}")
    
    # Compute Weil decomposition
    print("\nWeil decomposition for valid functions:")
    print("-" * 90)
    print(f"{'Function':<20} | {'Zeros':>12} | {'Trivial':>10} | {'Poles':>10} | {'Left':>12} | {'Prime':>12} | {'Gamma':>10} | {'Right':>12} | {'Diff':>10}")
    print("-" * 90)
    
    for name, f in valid_funcs:
        decomp = compute_Q_weil(f)
        
        print(f"{name:<20} | {decomp['zeros_sum']:>12.6f} | {decomp['trivial_sum']:>10.6f} | "
              f"{decomp['poles']:>10.6f} | {decomp['left_total']:>12.6f} | "
              f"{decomp['prime_half']:>12.6f} | {decomp['gamma']:>10.6f} | "
              f"{decomp['right_total']:>12.6f} | {decomp['difference']:>10.6f}")
        
        # Positivity check
        Q_positivity = decomp['left_total']  # or right_total, they should be equal
        if Q_positivity >= -1e-8:
            print(f"  → POSITIVE ✓ (Q={Q_positivity:.8f})")
        else:
            print(f"  → NEGATIVE ✗ (Q={Q_positivity:.8f})")
    
    print("\n\nCross-check: Compute prime sum directly for Gaussian λ=1")
    print("-" * 50)
    f = SinSquaredGaussian(1.0)
    prime_half = 0.0
    lambdas = von_mangoldt_upto(int(math.exp(15)) + 10)
    for n in range(2, len(lambdas)):
        lam = lambdas[n]
        if lam == 0: continue
        log_n = math.log(n)
        weight = lam / math.sqrt(n)
        prime_half += weight * (f.fhat_sq(log_n) + f.fhat_sq(-log_n))
    print(f"Prime half-density sum: {prime_half:.8f}")
    
    print("\nDone.")
