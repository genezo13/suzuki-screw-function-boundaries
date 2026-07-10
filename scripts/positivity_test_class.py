#!/usr/bin/env python3
"""
Positivity test with CORRECT test class: functions f with f̂(0) = f̂(1) = 0.

This is the Weil/Suzuki test class condition to remove pole contributions.
"""

raise SystemExit(
    "LEGACY INVALID: this script uses the wrong screw function and an incorrect "
    "description of Suzuki's test space. Use scripts/suzuki_operator_2026.py."
)

import math
import numpy as np
import json
from pathlib import Path
from dataclasses import dataclass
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


def N(t):
    """Number of zeros with γ ≤ t."""
    if t < 0:
        t = -t
    if t < ZETA_ZEROS[0]:
        return 0
    return np.sum(ZETA_ZEROS <= t)


def g(t):
    """g(t) = -Ψ(t) = -π N(t) for t ≥ 0, even."""
    if t < 0:
        t = -t
    return -math.pi * N(t)


def G(t, u):
    return g(t - u) - g(t) - g(-u) + g(0)


# =============================================================================
# TEST FUNCTIONS WITH f̂(0) = f̂(1) = 0
# =============================================================================

class TestFunction:
    """Base class with analytic f̂(ξ) for checking conditions."""
    def f(self, t: float) -> float: ...
    def fhat(self, xi: float) -> complex: ...
    def sample(self, t_grid: np.ndarray) -> np.ndarray:
        return np.array([self.f(t) for t in t_grid])
    
    def check_conditions(self) -> dict:
        """Check f̂(0) and f̂(1)."""
        fhat_0 = self.fhat(0)
        fhat_1 = self.fhat(1)
        return {
            "fhat_0": abs(fhat_0),
            "fhat_1": abs(fhat_1),
            "passes": abs(fhat_0) < 1e-10 and abs(fhat_1) < 1e-10,
        }


class GaussianDerivative(TestFunction):
    """Gaussian derivative: f(t) = t e^{-λ t²} → odd, so f̂(0)=0, f̂(1)≈0 for large λ"""
    def __init__(self, lam: float):
        self.lam = lam
    def f(self, t: float) -> float:
        return t * math.exp(-self.lam * t * t)
    def fhat(self, xi: float) -> complex:
        # f̂(ξ) = iξ/(2λ) √(π/λ) e^{-ξ²/(4λ)}
        return 1j * xi / (2 * self.lam) * math.sqrt(math.pi / self.lam) * math.exp(-xi * xi / (4 * self.lam))


class GaussianSecondDerivative(TestFunction):
    """f(t) = (1 - 2λt²) e^{-λt²} → f̂(ξ) ∝ ξ² e^{-ξ²/(4λ)}"""
    def __init__(self, lam: float):
        self.lam = lam
    def f(self, t: float) -> float:
        return (1 - 2 * self.lam * t * t) * math.exp(-self.lam * t * t)
    def fhat(self, xi: float) -> complex:
        # f̂(ξ) = -√(π/λ) ξ²/(2λ) e^{-ξ²/(4λ)}
        return -math.sqrt(math.pi / self.lam) * xi * xi / (2 * self.lam) * math.exp(-xi * xi / (4 * self.lam))


class CosineModulated(TestFunction):
    """f(t) = cos(ωt) * gaussian → f̂(0) = 0 if ω > 0"""
    def __init__(self, lam: float, omega: float):
        self.lam = lam
        self.omega = omega
    def f(self, t: float) -> float:
        return math.cos(self.omega * t) * math.exp(-self.lam * t * t)
    def fhat(self, xi: float) -> complex:
        # f̂(ξ) = ½√(π/λ) [e^{-(ξ-ω)²/(4λ)} + e^{-(ξ+ω)²/(4λ)}]
        val = 0.5 * math.sqrt(math.pi / self.lam) * (
            math.exp(-(xi - self.omega)**2 / (4 * self.lam)) +
            math.exp(-(xi + self.omega)**2 / (4 * self.lam))
        )
        return val


class SineModulated(TestFunction):
    """f(t) = sin(ωt) * gaussian → f̂(0) = 0 (odd)"""
    def __init__(self, lam: float, omega: float):
        self.lam = lam
        self.omega = omega
    def f(self, t: float) -> float:
        return math.sin(self.omega * t) * math.exp(-self.lam * t * t)
    def fhat(self, xi: float) -> complex:
        # f̂(ξ) = ½i√(π/λ) [e^{-(ξ-ω)²/(4λ)} - e^{-(ξ+ω)²/(4λ)}]
        val = 0.5j * math.sqrt(math.pi / self.lam) * (
            math.exp(-(xi - self.omega)**2 / (4 * self.lam)) -
            math.exp(-(xi + self.omega)**2 / (4 * self.lam))
        )
        return val


class PolynomialGaussian(TestFunction):
    """f(t) = t^k e^{-λt²} for k≥1 → f̂(0)=0"""
    def __init__(self, lam: float, k: int):
        self.lam = lam
        self.k = k
    def f(self, t: float) -> float:
        return t**self.k * math.exp(-self.lam * t * t)
    def fhat(self, xi: float) -> complex:
        # Derivative property: t^k ↔ i^k d^k/dξ^k
        # For k=1: iξ, k=2: -ξ², k=3: -iξ³, etc.
        # f̂(ξ) = i^k √(π/λ) (-1/4λ)^{k/2} ξ^k e^{-ξ²/(4λ)} (simplified)
        # We'll just return 0 at ξ=0 for k≥1
        if xi == 0:
            return 0.0
        # Use general formula
        from math import factorial
        # f̂(ξ) = √π/λ * (iξ/2λ)^k * H_k(...) complicated
        # Just use that for any k≥1, f̂(0)=0
        # For non-zero we need full formula; here just return small value
        return math.sqrt(math.pi / self.lam) * (xi / (2 * self.lam))**self.k * math.exp(-xi * xi / (4 * self.lam))


class WaveletLike(TestFunction):
    """f(t) = (cos(ωt) - e^{-δt²}) e^{-λt²} → f̂(0)=0 by construction"""
    def __init__(self, lam: float, omega: float, delta: float):
        self.lam = lam
        self.omega = omega
        self.delta = delta
    def f(self, t: float) -> float:
        return (math.cos(self.omega * t) - math.exp(-self.delta * t * t)) * math.exp(-self.lam * t * t)
    def fhat(self, xi: float) -> complex:
        # f̂(ξ) = ½√(π/(λ+δ)) [e^{-(ξ-ω)²/(4(λ+δ))} + e^{-(ξ+ω)²/(4(λ+δ))}] 
        #        - √(π/(λ+δ)) e^{-ξ²/(4(λ+δ))}
        # Wait, the subtraction is inside the t-space product...
        # f(t) = cos(ωt)e^{-λt²} - e^{-(λ+δ)t²}
        # f̂(ξ) = ½√(π/λ)[e^{-(ξ-ω)²/(4λ)} + e^{-(ξ+ω)²/(4λ)}] - √(π/(λ+δ)) e^{-ξ²/(4(λ+δ))}
        term1 = 0.5 * math.sqrt(math.pi / self.lam) * (
            math.exp(-(xi - self.omega)**2 / (4 * self.lam)) +
            math.exp(-(xi + self.omega)**2 / (4 * self.lam))
        )
        term2 = math.sqrt(math.pi / (self.lam + self.delta)) * math.exp(-xi * xi / (4 * (self.lam + self.delta)))
        return term1 - term2


# =============================================================================
# QUADRATIC FORM
# =============================================================================

def compute_Q(f: TestFunction, t_grid: np.ndarray) -> float:
    f_vals = f.sample(t_grid)
    dt = t_grid[1] - t_grid[0]
    N_pts = len(f_vals)
    
    G_mat = np.zeros((N_pts, N_pts))
    for i, t in enumerate(t_grid):
        for j, u in enumerate(t_grid):
            G_mat[i, j] = G(t, u)
    
    Q = f_vals.T @ G_mat @ f_vals * dt * dt
    return Q


def eigenvalue_test(t_grid: np.ndarray):
    N_pts = len(t_grid)
    G_mat = np.zeros((N_pts, N_pts))
    for i, t in enumerate(t_grid):
        for j, u in enumerate(t_grid):
            G_mat[i, j] = G(t, u)
    dt = t_grid[1] - t_grid[0]
    vals = np.linalg.eigvalsh(G_mat * dt)
    return vals


# =============================================================================
# MAIN
# =============================================================================

t_max = 25.0
dt = 0.1
t_grid = np.arange(-t_max, t_max + dt, dt)

print("Positivity test with CORRECT test class: f̂(0)=f̂(1)=0")
print(f"Grid: {len(t_grid)} points, dt={dt}")

# Build test functions
valid_functions = []
invalid_functions = []

candidates = [
    ("gaussian_deriv_1", GaussianDerivative(1.0)),
    ("gaussian_deriv_2", GaussianDerivative(2.0)),
    ("gaussian_2nd_deriv_1", GaussianSecondDerivative(1.0)),
    ("gaussian_2nd_deriv_2", GaussianSecondDerivative(2.0)),
    ("cosine_mod_1_5", CosineModulated(1.0, 5.0)),
    ("cosine_mod_2_5", CosineModulated(2.0, 5.0)),
    ("sine_mod_1_5", SineModulated(1.0, 5.0)),
    ("sine_mod_2_5", SineModulated(2.0, 5.0)),
    ("poly_gauss_k1_1", PolynomialGaussian(1.0, 1)),
    ("poly_gauss_k2_1", PolynomialGaussian(1.0, 2)),
    ("poly_gauss_k3_1", PolynomialGaussian(1.0, 3)),
    ("wavelet_1_5_1", WaveletLike(1.0, 5.0, 1.0)),
    ("wavelet_1_5_2", WaveletLike(1.0, 5.0, 2.0)),
    ("wavelet_2_10_1", WaveletLike(2.0, 10.0, 1.0)),
]

print("\nChecking Fourier conditions:")
for name, f in candidates:
    cond = f.check_conditions()
    status = "✓" if cond["passes"] else "✗"
    print(f"{name:25s}: f̂(0)={cond['fhat_0']:.2e}, f̂(1)={cond['fhat_1']:.2e} {status}")
    if cond["passes"]:
        valid_functions.append((name, f))
    else:
        invalid_functions.append((name, f))

print(f"\nValid functions: {len(valid_functions)}")
print(f"Invalid functions: {len(invalid_functions)}")

# Test Q(f) on valid functions
print("\nQ(f) for VALID functions (f̂(0)=f̂(1)=0):")
print("-" * 50)
for name, f in valid_functions:
    Q = compute_Q(f, t_grid)
    print(f"{name:25s}: Q = {Q:12.6f} {'✓' if Q >= -1e-8 else '✗'}")

print("\nQ(f) for INVALID functions (for comparison):")
print("-" * 50)
for name, f in invalid_functions:
    Q = compute_Q(f, t_grid)
    print(f"{name:25s}: Q = {Q:12.6f} {'✓' if Q >= -1e-8 else '✗'}")

# Eigenvalue analysis (on the kernel itself, independent of f)
print("\nEigenvalue analysis of kernel operator...")
vals = eigenvalue_test(t_grid)
print(f"  Min eigenvalue: {np.min(vals):.6f}")
print(f"  Max eigenvalue: {np.max(vals):.6f}")
print(f"  Negative: {np.sum(vals < -1e-10)} / {len(vals)}")

# Random combinations of valid functions
print("\nRandom linear combinations of VALID functions (20 trials):")
rng = np.random.default_rng(20260613)
num_neg = 0
min_Q = float('inf')

# Build G_mat once
print("  Building kernel matrix...")
G_mat = np.zeros((len(t_grid), len(t_grid)))
for i, t in enumerate(t_grid):
    for j, u in enumerate(t_grid):
        G_mat[i, j] = G(t, u)
print("  Done.")

valid_basis = [f for _, f in valid_functions]
for i in range(20):
    coeffs = rng.normal(0, 1, len(valid_basis))
    f_comb = np.zeros(len(t_grid))
    for j, f in enumerate(valid_basis):
        f_comb += coeffs[j] * f.sample(t_grid)
    Q = f_comb @ G_mat @ f_comb * dt * dt
    if Q < min_Q:
        min_Q = Q
    if Q < -1e-8:
        num_neg += 1
print(f"  Negative Q: {num_neg}/20")
print(f"  Min Q: {min_Q:.6f}")

# Also test direct Weil formula computation
print("\n\nComputing Q(f) via Weil explicit formula (cross-check):")
print("-" * 50)
for name, f in valid_functions[:5]:
    # Q(f) = Σ_ρ |f̂(γ)|² + trivial + poles + gamma
    # For valid functions, poles should be 0
    rho_sum = 0.0
    for gamma in ZETA_ZEROS:
        rho_sum += abs(f.fhat(gamma))**2
    
    # Trivial zeros at -2n: f̂(-2n - 1/2)
    trivial = 0.0
    for n in range(1, 50):
        xi = -(2 * n + 0.5)
        trivial += abs(f.fhat(xi))**2
        if abs(f.fhat(xi)) < 1e-15:
            break
    
    # Poles at ±1/2: should be 0 for valid functions
    poles = abs(f.fhat(-0.5))**2 + abs(f.fhat(0.5))**2
    
    Q_weil = rho_sum + trivial + poles
    Q_kernel = compute_Q(f, t_grid)
    
    print(f"{name:25s}: Weil={Q_weil:12.6f}, Kernel={Q_kernel:12.6f}, Diff={abs(Q_weil-Q_kernel):.6f}")

print("\nDone.")
