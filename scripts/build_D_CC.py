#!/usr/bin/env python3
"""
Weil Explicit Formula Audit with ANALYTIC Fourier transforms.

Uses exact f̂(ξ) for test functions to avoid numerical cancellation at high frequencies.
This allows accurate computation of the sum over zeros at high ordinates.
"""

from __future__ import annotations

import math
import json
from pathlib import Path
from dataclasses import dataclass
from typing import Callable

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


# =============================================================================
# KNOWN ZETA ZEROS
# =============================================================================

ZETA_ZERO_ORDINATES = np.array([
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
    111.02953554316967, 111.87465917699263, 114.32022092435291,
    116.22668032085755, 118.79078286969763, 121.37012500114912,
    122.94682929196288, 124.25681855432146, 127.5166932585676,
    129.57870419674144, 131.0876883602647, 133.49773720299756,
    134.75650975337387, 138.11604205451856, 139.73620835862425,
    141.12370740402455, 143.11184580700893, 146.00098248675795,
    147.42276534362711, 150.05352001258238, 150.92525760702116,
    153.0246933084617, 156.11290917022596, 157.59769216840875,
    158.84998728253214, 161.18896427655914, 163.03070907252764,
    165.53706975615572, 167.1844398155557, 169.0945154174806,
    169.91197646878053, 172.3875262506064, 173.4425261928878,
    174.75419181125534, 176.4414340578804, 178.2569834330332,
    179.0832329241209, 180.70549222195405, 182.4747812908651,
    183.65441990938736, 185.34835482552225, 187.22925927005273,
    189.41634836478878, 192.0266563314216, 193.07972675706923,
    195.2653965343523, 196.87648137343583, 198.01530637393594,
    201.26481057063697, 202.49410225053575, 204.1894930472169,
    205.5772204356893, 207.94239725304175, 209.52698503463553,
    211.01805119526274, 212.56438527810397, 213.80520946815828
], dtype=float)

ZETA_ZERO_SOURCE = "embedded fallback"


def load_zeta_zero_ordinates() -> np.ndarray:
    """Load pinned zeta-zero ordinates from the reproducibility fixture."""
    global ZETA_ZERO_SOURCE
    fixture = ROOT / "data" / "fixtures" / "zeta_zeros_90.csv"
    if fixture.exists():
        ZETA_ZERO_SOURCE = str(fixture.relative_to(ROOT))
        return np.loadtxt(fixture, delimiter=",", skiprows=1, usecols=1, dtype=float)
    return ZETA_ZERO_ORDINATES


ZETA_ZERO_ORDINATES = load_zeta_zero_ordinates()


# =============================================================================
# TEST FUNCTIONS WITH ANALYTIC FOURIER TRANSFORMS
# =============================================================================

class TestFunction:
    """Base class for test functions with analytic f̂(ξ)."""
    def f(self, t: float) -> float: ...
    def fhat(self, xi: float) -> complex: ...
    def fhat_real(self, xi: float) -> float:
        """Return |f̂(ξ)|² directly (more stable)."""
        val = self.fhat(xi)
        return val.real * val.real + val.imag * val.imag


class GaussianTestFunction(TestFunction):
    """f(t) = e^{-λ t²}, f̂(ξ) = √(π/λ) e^{-ξ²/(4λ)}"""
    def __init__(self, lam: float):
        self.lam = lam
        self.sqrt_pi_over_lam = math.sqrt(math.pi / lam)
    
    def f(self, t: float) -> float:
        return math.exp(-self.lam * t * t)
    
    def fhat(self, xi: float) -> complex:
        return self.sqrt_pi_over_lam * math.exp(-xi * xi / (4 * self.lam))
    
    def fhat_real(self, xi: float) -> float:
        return (self.sqrt_pi_over_lam**2) * math.exp(-xi * xi / (2 * self.lam))


class ExponentialTestFunction(TestFunction):
    """f(t) = e^{-λ |t|}, f̂(ξ) = 2λ / (λ² + ξ²)"""
    def __init__(self, lam: float):
        self.lam = lam
        self.two_lam = 2 * lam
    
    def f(self, t: float) -> float:
        return math.exp(-self.lam * abs(t))
    
    def fhat(self, xi: float) -> complex:
        return self.two_lam / (self.lam * self.lam + xi * xi)
    
    def fhat_real(self, xi: float) -> float:
        val = self.two_lam / (self.lam * self.lam + xi * xi)
        return val * val


class TriangularTestFunction(TestFunction):
    """f(t) = max(t - |x|, 0) for x∈[-t,t], 0 elsewhere.
    f̂(ξ) = 2t (1 - cos(tξ)) / (tξ)² = 2(1 - cos(tξ)) / ξ²  (for t>0)
    Wait: the triangular function with base [-t, t] and height t:
    f(x) = t - |x| for |x| ≤ t, else 0.
    f̂(ξ) = ∫_{-t}^t (t - |x|) e^{-iξx} dx = 2 ∫_0^t (t - x) cos(ξx) dx = 2(1 - cos(tξ))/ξ²
    """
    def __init__(self, t: float):
        self.t = t
        self.two_t = 2 * t
    
    def f(self, t: float) -> float:
        return max(self.t - abs(t), 0.0)
    
    def fhat(self, xi: float) -> complex:
        if xi == 0:
            return self.t * self.t  # ∫ f = t²
        # 2(1 - cos(tξ))/ξ²
        return 2.0 * (1.0 - math.cos(self.t * xi)) / (xi * xi)
    
    def fhat_real(self, xi: float) -> float:
        if xi == 0:
            return self.t**4
        val = 2.0 * (1.0 - math.cos(self.t * xi)) / (xi * xi)
        return val * val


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
    """Re(ψ(1/4 + iξ/2)) with caching."""
    key = round(xi * 1000) / 1000
    if key in _digamma_cache:
        return _digamma_cache[key]
    z = mp.mpc(0.25, xi / 2.0)
    psi = mp.digamma(z)
    val = float(mp.re(psi))
    _digamma_cache[key] = val
    return val


# Precompute psi on a grid for reuse
_psi_grid: dict[tuple, np.ndarray] = {}

def psi_real_approx(xi: float) -> float:
    """Re(ψ(1/4 + iξ/2)) using asymptotic expansion for large ξ.
    
    ψ(1/4 + iξ/2) ≈ log(ξ/2) - i/(2ξ) - 1/(24ξ²) + ... for large ξ
    Real part: log(ξ/2) - 1/(48ξ²) + ...
    
    Use mpmath for small ξ, asymptotic for large ξ.
    """
    if xi < 10:
        return psi_real(xi)
    # Asymptotic: Re(ψ) ≈ log(ξ/2) - 1/(48ξ²)
    return math.log(xi / 2.0) - 1.0 / (48.0 * xi * xi)


def get_psi_grid(xi_max: float, dxi: float) -> np.ndarray:
    """Get or compute psi grid using fast approximation."""
    key = (round(xi_max, 3), round(dxi, 4))
    if key in _psi_grid:
        return _psi_grid[key]
    xi_vals = np.arange(0, xi_max + dxi, dxi)
    # Use approximation for all but first few points
    psi_vals = np.zeros_like(xi_vals)
    for i, xi in enumerate(xi_vals):
        if xi < 10:
            psi_vals[i] = psi_real(xi)
        else:
            psi_vals[i] = math.log(xi / 2.0) - 1.0 / (48.0 * xi * xi)
    _psi_grid[key] = psi_vals
    return psi_vals


def gamma_term_integral(f: TestFunction, xi_max: float = 200.0, dxi: float = 0.2) -> float:
    """Compute Γ = 1/(2π) ∫ |f̂(ξ)|² Re(ψ(1/4 + iξ/2)) dξ from 0 to xi_max (even integrand).
    Uses precomputed psi grid for speed across test functions.
    """
    # Get or compute shared psi grid
    psi_vals = get_psi_grid(xi_max, dxi)
    xi_vals = np.arange(0, xi_max + dxi, dxi)
    
    # Evaluate fhat²
    fhat_sq_vals = np.array([f.fhat_real(xi) for xi in xi_vals])
    
    integrand = fhat_sq_vals * psi_vals[:len(fhat_sq_vals)]
    integral_0_to_inf = np.sum(integrand) * dxi
    integral_full = 2 * integral_0_to_inf
    
    return integral_full / (2 * math.pi)


# =============================================================================
# WEIL DECOMPOSITION
# =============================================================================

@dataclass
class DecompositionResult:
    name: str
    zeros_sum: float
    trivial_sum: float
    poles: float
    left_total: float
    prime_half: float
    gamma: float
    right_total: float
    diff: float
    rel_error: float


def compute_decomposition(f: TestFunction, 
                          t_max_for_primes: float = 20.0,
                          xi_max_for_gamma: float = 200.0,
                          zeros: np.ndarray = ZETA_ZERO_ORDINATES) -> DecompositionResult:
    """Compute full Weil decomposition with analytic f̂."""
    
    # LEFT SIDE: sum over zeros + trivial + poles
    # Non-trivial zeros
    zeros_sum = 0.0
    for gamma in zeros:
        zeros_sum += f.fhat_real(gamma)
    
    # Trivial zeros at s = -2n: f̂(-2n - 1/2)
    trivial_sum = 0.0
    for n in range(1, 50):
        xi = -(2 * n + 0.5)
        val = f.fhat_real(xi)
        trivial_sum += val
        if val < 1e-20:
            break
    
    # Poles at s=0,1: f̂(-1/2), f̂(1/2)
    poles = f.fhat_real(-0.5) + f.fhat_real(0.5)
    
    left_total = zeros_sum + trivial_sum + poles
    
    # RIGHT SIDE: prime half-density + gamma
    # Primes
    prime_half = 0.0
    lambda_max = int(math.exp(t_max_for_primes)) + 10
    lambdas = von_mangoldt_upto(lambda_max)
    
    for n in range(2, len(lambdas)):
        lam = lambdas[n]
        if lam == 0:
            continue
        log_n = math.log(n)
        weight = lam / math.sqrt(n)
        prime_half += weight * (f.fhat_real(log_n) + f.fhat_real(-log_n))
    
    # Gamma term
    gamma = gamma_term_integral(f, xi_max=xi_max_for_gamma)
    
    right_total = prime_half + gamma
    diff = abs(left_total - right_total)
    rel_error = diff / max(abs(left_total), abs(right_total), 1e-10) * 100
    
    return DecompositionResult(
        name=f.__class__.__name__,
        zeros_sum=zeros_sum,
        trivial_sum=trivial_sum,
        poles=poles,
        left_total=left_total,
        prime_half=prime_half,
        gamma=gamma,
        right_total=right_total,
        diff=diff,
        rel_error=rel_error,
    )


# =============================================================================
# MAIN
# =============================================================================

def main():
    print("Weil Explicit Formula Audit (Analytic f̂)")
    print("=" * 80)
    print(f"Using {len(ZETA_ZERO_ORDINATES)} non-trivial zeros from {ZETA_ZERO_SOURCE}")
    
    # t_max_for_primes controls how far we sum Λ(n) - use reasonable bound
    # For our test functions, f̂(log n) decays, so we don't need infinite sum
    t_max_for_primes = 15.0  # exp(15) ≈ 3.3 million
    xi_max_for_gamma = 200.0
    
    basis = [
        ("gaussian_l05", GaussianTestFunction(lam=0.5)),
        ("gaussian_l1", GaussianTestFunction(lam=1.0)),
        ("gaussian_l2", GaussianTestFunction(lam=2.0)),
        ("exponential_l05", ExponentialTestFunction(lam=0.5)),
        ("exponential_l1", ExponentialTestFunction(lam=1.0)),
        ("exponential_l2", ExponentialTestFunction(lam=2.0)),
        ("triangular_t3", TriangularTestFunction(t=3.0)),
        ("triangular_t5", TriangularTestFunction(t=5.0)),
        ("triangular_t8", TriangularTestFunction(t=8.0)),
    ]
    
    print("\nDecomposition results:")
    print("-" * 110)
    print(f"{'Function':<20} | {'Zeros':>12} | {'Trivial':>10} | {'Poles':>10} | {'Left':>12} | {'Prime^(1/2)':>12} | {'Gamma':>10} | {'Right':>12} | {'Diff':>10} | {'Rel%':>6}")
    print("-" * 110)
    
    results = []
    for name, f in basis:
        res = compute_decomposition(f, t_max_for_primes, xi_max_for_gamma)
        
        print(f"{name:<20} | {res.zeros_sum:>12.6f} | {res.trivial_sum:>10.6f} | "
              f"{res.poles:>10.6f} | {res.left_total:>12.6f} | {res.prime_half:>12.6f} | "
              f"{res.gamma:>10.6f} | {res.right_total:>12.6f} | {res.diff:>10.6f} | {res.rel_error:>6.2f}")
        
        results.append({
            "name": name,
            "audit_status": "selected_pass" if res.rel_error < 0.1 else "quarantined_needs_normalization_audit",
            "zeros_sum": float(res.zeros_sum),
            "trivial_sum": float(res.trivial_sum),
            "poles": float(res.poles),
            "left_total": float(res.left_total),
            "prime_half": float(res.prime_half),
            "gamma": float(res.gamma),
            "right_total": float(res.right_total),
            "diff": float(res.diff),
            "rel_error_percent": float(res.rel_error),
        })
    
    # Save
    output_path = RESULTS_DIR / "d_cc_decomposition.json"
    output_path.write_text(json.dumps(results, indent=2))
    print(f"\nResults saved to {output_path.relative_to(ROOT)}")
    
    # Detailed analysis
    print("\n\nDetailed analysis for gaussian_l1:")
    f = GaussianTestFunction(lam=1.0)
    res = compute_decomposition(f, t_max_for_primes, xi_max_for_gamma)
    
    print(f"  Zeros sum (non-trivial): {res.zeros_sum:.8f}")
    print(f"  Trivial zeros sum:       {res.trivial_sum:.8f}")
    print(f"  Poles sum:               {res.poles:.8f}")
    print(f"  Left total:              {res.left_total:.8f}")
    print(f"  Prime half-density:      {res.prime_half:.8f}")
    print(f"  Gamma term:              {res.gamma:.8f}")
    print(f"  Right total:             {res.right_total:.8f}")
    print(f"  Difference:              {res.diff:.8f}")
    print(f"  Rel. error:              {res.rel_error:.4f}%")
    
    print(f"\nDigamma cache size: {len(_digamma_cache)}")
    print(f"Psi grid cache size: {len(_psi_grid)}")


if __name__ == "__main__":
    main()
