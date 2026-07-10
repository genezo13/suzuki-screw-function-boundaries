#!/usr/bin/env python3
"""
Positivity test with step-function screw function g(t) = -π N(t).
"""

raise SystemExit(
    "LEGACY INVALID: g(t)=-pi*N(t) is not Suzuki's continuous screw function. "
    "Use scripts/suzuki_operator_2026.py."
)

import math
import numpy as np
import json
from pathlib import Path
from dataclasses import dataclass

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


# Test functions
class TestFunction:
    def f(self, t: float) -> float: ...
    def sample(self, t_grid: np.ndarray) -> np.ndarray:
        return np.array([self.f(t) for t in t_grid])


class Gaussian(TestFunction):
    def __init__(self, lam): self.lam = lam
    def f(self, t): return math.exp(-self.lam * t * t)


class Exponential(TestFunction):
    def __init__(self, lam): self.lam = lam
    def f(self, t): return math.exp(-self.lam * abs(t))


class Triangular(TestFunction):
    def __init__(self, t): self.t = t
    def f(self, t): return max(self.t - abs(t), 0.0)


class Sech(TestFunction):
    def __init__(self, w): self.w = w
    def f(self, t): return 1.0 / math.cosh(self.w * t)


class Cosine(TestFunction):
    def __init__(self, freq): self.freq = freq
    def f(self, t): return math.cos(self.freq * t)


def compute_Q(f: TestFunction, t_grid: np.ndarray) -> float:
    """Q(f) = ∫∫ f(t) f(u) G(t,u) dt du"""
    f_vals = f.sample(t_grid)
    dt = t_grid[1] - t_grid[0]
    N_pts = len(f_vals)
    
    # Build G matrix
    G_mat = np.zeros((N_pts, N_pts))
    for i, t in enumerate(t_grid):
        for j, u in enumerate(t_grid):
            G_mat[i, j] = G(t, u)
    
    Q = f_vals.T @ G_mat @ f_vals * dt * dt
    return Q


def eigenvalue_test(t_grid: np.ndarray):
    """Check eigenvalues of discretized kernel."""
    N_pts = len(t_grid)
    G_mat = np.zeros((N_pts, N_pts))
    for i, t in enumerate(t_grid):
        for j, u in enumerate(t_grid):
            G_mat[i, j] = G(t, u)
    dt = t_grid[1] - t_grid[0]
    vals = np.linalg.eigvalsh(G_mat * dt)
    return vals

# Grid
t_max = 20.0
dt = 0.1
t_grid = np.arange(-t_max, t_max + dt, dt)

print("Testing positivity with step-function g(t) = -π N(t)")
print(f"Grid: {len(t_grid)} points, dt={dt}")

# Basis
basis = [
    ("gaussian_l05", Gaussian(0.5)),
    ("gaussian_l1", Gaussian(1.0)),
    ("gaussian_l2", Gaussian(2.0)),
    ("exponential_l05", Exponential(0.5)),
    ("exponential_l1", Exponential(1.0)),
    ("exponential_l2", Exponential(2.0)),
    ("triangular_t1", Triangular(1)),
    ("triangular_t3", Triangular(3)),
    ("triangular_t5", Triangular(5)),
    ("sech_05", Sech(0.5)),
    ("sech_1", Sech(1.0)),
    ("cosine_05", Cosine(0.5)),
    ("cosine_1", Cosine(1.0)),
]

print("\nQ(f) for basis functions:")
for name, f in basis:
    Q = compute_Q(f, t_grid)
    print(f"{name:20s}: Q = {Q:12.6f} {'✓' if Q >= -1e-8 else '✗'}")

print("\nEigenvalue analysis...")
vals = eigenvalue_test(t_grid)
print(f"  Min eigenvalue: {np.min(vals):.6f}")
print(f"  Max eigenvalue: {np.max(vals):.6f}")
print(f"  Negative: {np.sum(vals < -1e-10)} / {len(vals)}")

# Random combinations
print("\nRandom linear combinations (10 trials):")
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

for _ in range(10):
    coeffs = rng.normal(0, 1, len(basis))
    f_comb = np.zeros(len(t_grid))
    for i, (_, f) in enumerate(basis):
        f_comb += coeffs[i] * f.sample(t_grid)
    Q = f_comb @ G_mat @ f_comb * dt * dt
    if Q < min_Q:
        min_Q = Q
    if Q < -1e-8:
        num_neg += 1
print(f"  Negative Q: {num_neg}/10")
print(f"  Min Q: {min_Q:.6f}")
