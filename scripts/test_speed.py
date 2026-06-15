#!/usr/bin/env python3
"""Minimal test to find bottleneck."""

import math
import mpmath as mp
import numpy as np

mp.mp.dps = 25

# Test mpmath digamma speed
print("Testing mpmath digamma...")
for i in range(10):
    z = mp.mpc(0.25, i / 2.0)
    psi = mp.digamma(z)
    print(f"  xi={i}: Re(psi)={float(mp.re(psi)):.6f}")
print("Done.")

# Test fhat evaluation speed
class TestFunction:
    def fhat_real(self, xi: float) -> float:
        return math.exp(-xi * xi / 2)  # Gaussian

f = TestFunction()
print("Testing fhat_real...")
for i in range(100):
    f.fhat_real(i)
print("Done.")

# Test array operations
print("Testing numpy operations...")
xi_vals = np.arange(0, 200, 0.2)
fhat_sq = np.array([math.exp(-xi * xi / 2) for xi in xi_vals])
psi_vals = np.array([math.log(xi / 2) if xi > 1 else 0 for xi in xi_vals])
integrand = fhat_sq * psi_vals[:len(fhat_sq)]
result = np.sum(integrand) * 0.2
print(f"Result: {result}")
print("Done.")