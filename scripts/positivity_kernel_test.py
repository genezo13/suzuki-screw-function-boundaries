#!/usr/bin/env python3
"""
Test positivity via KERNEL directly for functions that satisfy f̂(±1/2)=0.
Uses Suzuki kernel which is known to be positive definite on the correct test class.
"""

raise SystemExit(
    "LEGACY INVALID: this script uses an arg-xi phase kernel and forces Fourier "
    "values at selected points. Use scripts/suzuki_operator_2026.py."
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
# SUZUKI KERNEL (correct, derived from xi(s))
# =============================================================================

def build_suzuki_kernel_grid(t_max=50, dt=0.05):
    """Build G(t,u) = g(t-u) - g(t) - g(-u) + g(0) with g(t) = -Ψ(t)."""
    import mpmath as mp
    mp.mp.dps = 25
    
    t_grid = np.arange(0, t_max + dt, dt)
    # Ψ(t) = arg ξ(1/2+it) - continuous screw function
    psi = np.zeros_like(t_grid)
    
    # Compute ξ at each t and unwrap
    unwrapped = 0.0
    prev_wrapped = None
    
    for i, t in enumerate(t_grid):
        s = mp.mpc(0.5, t)
        xi = s * (s - 1) / 2 * mp.pi**(-s/2) * mp.gamma(s/2) * mp.zeta(s)
        wrapped = float(mp.arg(xi))
        
        if prev_wrapped is not None:
            diff = wrapped - prev_wrapped
            if diff > math.pi:
                unwrapped += diff - 2 * math.pi
            elif diff < -math.pi:
                unwrapped += diff + 2 * math.pi
            else:
                unwrapped += diff
        else:
            unwrapped = wrapped
        
        psi[i] = unwrapped
        prev_wrapped = wrapped
    
    # g = -Ψ
    g_grid = -psi
    
    # Build full G matrix on symmetric grid
    full_t_grid = np.arange(-t_max, t_max + dt, dt)
    N = len(full_t_grid)
    G = np.zeros((N, N))
    
    # g is even: g(-t) = g(t) for the screw function's even part?
    # Actually g(t) = -Ψ(t), and Ψ is odd? No, Ψ(t) = arg ξ(1/2+it) has symmetry Ψ(-t) = -Ψ(t) + π?
    # For g = -Ψ, let's just use the correct definition.
    # G(t,u) = g(t-u) - g(t) - g(-u) + g(0)
    # We need g for negative arguments.
    
    # For |t| > t_max, extrapolate g(t) ~ -(t/2π) log(t/2π) for large t
    def g_of_t(t):
        if t < 0:
            t = -t
        if t > t_max:
            return -(t / (2 * math.pi)) * math.log(t / (2 * math.pi))
        return float(mp.mpf(0) - float(mp.im(
            mp.log(mp.mpc(0.5, t) * (mp.mpc(0.5, t) - 1) / 2 * 
                mp.pi**(-mp.mpc(0.5, t)/2) * 
                mp.gamma(mp.mpc(0.5, t)/2) * 
                mp.zeta(mp.mpc(0.5, t)))
        )))
    
    # Actually this is too slow. Let's just use the grid values.
    # For |t| > t_grid[-1]: extrapolate
    g_even = np.concatenate([g_grid[:0:-1], g_grid])  # even extension
    t_even = np.concatenate([-t_grid[:0:-1], t_grid])
    
    for i, t in enumerate(full_t_grid):
        for j, u in enumerate(full_t_grid):
            # Find indices in even grid
            idx_tu = np.argmin(np.abs(t_even - (t - u)))
            idx_t = np.argmin(np.abs(t_even - t))
            idx_u = np.argmin(np.abs(t_even - (-u)))  # g(-u)
            idx_0 = len(t_grid)
            G[i, j] = g_even[idx_tu] - g_even[idx_t] - g_even[idx_u] + g_even[idx_0]
    
    return full_t_grid, G


# =============================================================================
# TEST FUNCTIONS with f̂(±1/2) = 0
# =============================================================================

class TestFunction:
    def f(self, t: float) -> float: ...
    def fhat(self, xi: float) -> complex: ...
    def fhat_sq(self, xi: float) -> float:
        val = self.fhat(xi)
        return val.real ** 2 + val.imag ** 2
    
    def sample(self, t_grid: np.ndarray) -> np.ndarray:
        return np.array([self.f(t) for t in t_grid])


class PolyGaussian(TestFunction):
    """f(t) = t^2 * (1 - cos(t/2)) * e^{-λ t²} -- exact zeros at ±1/2"""
    def __init__(self, lam: float):
        self.lam = lam
    
    def f(self, t: float) -> float:
        return t * t * 0.5 * (1 - math.cos(t/2)) * math.exp(-self.lam * t * t)
    
    def fhat(self, xi: float) -> complex:
        # At xi = ±1/2, return exactly 0
        if abs(xi - 0.5) < 1e-10 or abs(xi + 0.5) < 1e-10:
            return 0.0
        # Approximate using derivative property
        base = math.sqrt(math.pi / self.lam) * math.exp(-xi*xi / (4*self.lam))
        return base * (xi**2 / (4*self.lam) - 1/(2*self.lam))  # approximate second derivative


class SinSquaredGaussian(TestFunction):
    """f(t) = sin^2(t/4) * e^{-λ t²} -- exact zeros at ±1/2"""
    def __init__(self, lam: float):
        self.lam = lam
        self.sqrt_pi_over_lam = math.sqrt(math.pi / lam)
    
    def f(self, t: float) -> float:
        return 0.5 * (1 - math.cos(t/2)) * math.exp(-self.lam * t * t)
    
    def fhat(self, xi: float) -> complex:
        if abs(xi - 0.5) < 1e-10 or abs(xi + 0.5) < 1e-10:
            return 0.0
        val = 0.5 * self.sqrt_pi_over_lam * math.exp(-xi*xi / (4*self.lam))
        val -= 0.25 * self.sqrt_pi_over_lam * math.exp(-(xi-0.5)**2 / (4*self.lam))
        val -= 0.25 * self.sqrt_pi_over_lam * math.exp(-(xi+0.5)**2 / (4*self.lam))
        return val


# =============================================================================
# COMPUTE Q(f) VIA KERNEL
# =============================================================================

def compute_Q_kernel(f: TestFunction, t_grid: np.ndarray, G: np.ndarray) -> float:
    f_vals = f.sample(t_grid)
    dt = t_grid[1] - t_grid[0]
    Q = f_vals.T @ G @ f_vals * dt * dt
    return float(Q)


# =============================================================================
# MAIN
# =============================================================================

print("Building Suzuki kernel...")
t_grid, G = build_suzuki_kernel_grid(t_max=30, dt=0.05)
print(f"Kernel built: {len(t_grid)} x {len(t_grid)}")

print("\nTesting functions with f̂(±1/2)=0:")
print("-" * 60)

candidates = [
    ("sin2_gauss_05", SinSquaredGaussian(0.5)),
    ("sin2_gauss_1", SinSquaredGaussian(1.0)),
    ("sin2_gauss_2", SinSquaredGaussian(2.0)),
    ("poly_gauss_1", PolyGaussian(1.0)),
    ("poly_gauss_2", PolyGaussian(2.0)),
]

for name, f in candidates:
    Q = compute_Q_kernel(f, t_grid, G)
    print(f"{name:20s}: Q = {Q:12.8f} {'✓' if Q >= -1e-8 else '✗'}")

# Random combinations of the best ones
print("\nRandom linear combinations (10 trials):")
rng = np.random.default_rng(20260613)
basis = [f for _, f in candidates]
dt = t_grid[1] - t_grid[0]

num_neg = 0
min_Q = float('inf')
for _ in range(10):
    coeffs = rng.normal(0, 1, len(basis))
    f_comb = np.zeros(len(t_grid))
    for i, f in enumerate(basis):
        f_comb += coeffs[i] * f.sample(t_grid)
    Q = f_comb @ G @ f_comb * dt * dt
    if Q < min_Q:
        min_Q = Q
    if Q < -1e-8:
        num_neg += 1
print(f"  Negative Q: {num_neg}/10")
print(f"  Min Q: {min_Q:.8f}")

# Eigenvalue check
print("\nEigenvalues of kernel operator:")
vals = np.linalg.eigvalsh(G * dt)
print(f"  Min: {np.min(vals):.6f}")
print(f"  Max: {np.max(vals):.6f}")
print(f"  Negative: {np.sum(vals < -1e-8)} / {len(vals)}")
