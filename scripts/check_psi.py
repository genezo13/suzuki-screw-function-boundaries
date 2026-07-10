#!/usr/bin/env python3
"""
Quick check of screw function using known formulas.
"""

raise SystemExit(
    "LEGACY INVALID: this phase diagnostic does not evaluate Suzuki's Psi. "
    "Use scripts/suzuki_screw_exact.py."
)

import math
import mpmath as mp
mp.mp.dps = 25

print("Testing theta and S functions:")
for t in [0, 5, 10, 14.134725, 21.022039, 25, 30]:
    # theta(t) = arg Γ(1/4 + it/2) - (t/2) log π
    z = mp.mpc(0.25, t/2)
    theta_val = float(mp.im(mp.loggamma(z))) - (t/2) * math.log(math.pi)
    
    # S(t) = (1/π) arg ζ(1/2 + it)
    s = mp.mpc(0.5, t)
    # Use known zeros for arg
    # Could also use mp.arg(mp.zeta(s))
    zeta_val = mp.zeta(s)
    S_val = float(mp.arg(zeta_val)) / math.pi
    
    # Ψ(t) = theta(t) + pi * S(t)
    psi = theta_val + math.pi * S_val
    
    print(f"t={t:8.4f}: theta={theta_val:10.4f}, S={S_val:8.6f}, Ψ={psi:10.4f}")

print("\nDone.")
