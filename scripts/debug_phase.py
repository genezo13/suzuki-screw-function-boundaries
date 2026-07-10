#!/usr/bin/env python3
"""
Debug phase unwrapping.
"""

raise SystemExit(
    "LEGACY INVALID: phase unwrapping is not a computation of Suzuki's continuous "
    "screw function. Use scripts/suzuki_screw_exact.py."
)

import mpmath as mp
import numpy as np
import math
mp.mp.dps = 25

# Check wrapped phase at various points
for t in np.linspace(0, 30, 61):
    s = mp.mpc(0.5, t)
    xi = s * (s - 1) / 2 * mp.pi**(-s/2) * mp.gamma(s/2) * mp.zeta(s)
    wrapped = float(mp.arg(xi))
    if abs(wrapped) > 0.01 or abs(wrapped - math.pi) < 0.01 or t > 29:
        print(f"t={t:5.2f}: wrapped={wrapped:8.4f}")

print("\n\nDetailed around first zero:")
for t in np.linspace(13, 16, 31):
    s = mp.mpc(0.5, t)
    xi = s * (s - 1) / 2 * mp.pi**(-s/2) * mp.gamma(s/2) * mp.zeta(s)
    wrapped = float(mp.arg(xi))
    print(f"t={t:6.4f}: wrapped={wrapped:8.6f}")

print("\n\nDetailed around second zero:")
for t in np.linspace(20, 23, 31):
    s = mp.mpc(0.5, t)
    xi = s * (s - 1) / 2 * mp.pi**(-s/2) * mp.gamma(s/2) * mp.zeta(s)
    wrapped = float(mp.arg(xi))
    print(f"t={t:6.4f}: wrapped={wrapped:8.6f}")
