#!/usr/bin/env python3
"""
Direct screw function with mpmath phase unwrapping - cached.
"""

raise SystemExit(
    "LEGACY INVALID: the unwrapped phase of xi is not Suzuki's continuous screw "
    "function. Use scripts/suzuki_screw_exact.py."
)

import math
import numpy as np
import mpmath as mp
mp.mp.dps = 25

# Precompute screw function once and interpolate
def compute_psi_cached(t_max=50, dt=0.02):
    """Precompute Ψ(t) = continuous arg ξ(1/2+it) on a grid."""
    t_grid = np.arange(0, t_max + dt, dt)
    psi_grid = np.zeros_like(t_grid)
    
    print("Computing screw function...")
    prev_wrapped = None
    unwrapped = 0.0
    
    for i, t in enumerate(t_grid):
        s = mp.mpc(0.5, t)
        xi = s * (s - 1) / 2 * mp.pi**(-s/2) * mp.gamma(s/2) * mp.zeta(s)
        wrapped = float(mp.arg(xi))  # in (-π, π]
        
        if prev_wrapped is not None:
            diff = wrapped - prev_wrapped
            if diff > math.pi:
                # Jump from near π to near -π (actually +π jump)
                unwrapped += diff - 2 * math.pi
            elif diff < -math.pi:
                # Jump from near -π to near π (actually -π jump) 
                unwrapped += diff + 2 * math.pi
            else:
                unwrapped += diff
        else:
            unwrapped = wrapped
        
        psi_grid[i] = unwrapped
        prev_wrapped = wrapped
        
        if i % 1000 == 0:
            print(f"  progress: {i}/{len(t_grid)}")
    
    return t_grid, psi_grid


# Precompute and save
t_grid, psi_grid = compute_psi_cached(50, 0.05)

# Save
np.savez('/tmp/suzuki_psi.npz', t_grid=t_grid, psi_grid=psi_grid)

# Test interpolation
t_grid, psi_grid = np.load('/tmp/suzuki_psi.npz')['t_grid'], np.load('/tmp/suzuki_psi.npz')['psi_grid']

def psi_suzuki(t):
    if t < 0:
        t = -t
    return float(np.interp(t, t_grid, psi_grid))

def g_suzuki(t):
    return -psi_suzuki(t)

def suzuki_G(t, u):
    return g_suzuki(t - u) - g_suzuki(t) - g_suzuki(-u) + g_suzuki(0.0)

print("Testing interpolated screw function:")
for t in [0, 5, 10, 14.13, 21.02, 25, 30, 35, 40]:
    print(f"t={t:6.2f}: Ψ={psi_suzuki(t):8.4f}")

print("\nTesting kernel G:")
for t, u in [(0,0), (10,0), (10,10), (10,20), (21.02, 0), (14.13, 0)]:
    print(f"G({t:.2f}, {u:.2f}) = {suzuki_G(t, u):8.4f}")
