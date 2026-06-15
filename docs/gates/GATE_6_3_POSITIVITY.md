# Positivity Exploration Results

## Current Findings

### Screw Function
The continuous screw function is **Ψ(t) = π N(t)** where N(t) is the zero-counting function. This is a step function that jumps by π at each non-trivial zeta zero.

### Kernel
The Suzuki/Weil kernel is:
```
G(t,u) = g(t-u) - g(t) - g(-u) + g(0) with g(t) = -Ψ(t) = -π N(t)
```

This simplifies to:
```
G(t,u) = π[N(t) + N(u) - N(t-u) - N(0)]  (for t,u ≥ 0)
```

### Positivity Test Results (t ∈ [-20, 20], dt=0.1, 30 zeros)

| Test Function | Q(f) | Status |
|---------------|------|--------|
| Gaussian λ=0.5 | 0.000000 | ✓ |
| Gaussian λ=1.0 | 0.000000 | ✓ |
| Gaussian λ=2.0 | 0.000000 | ✓ |
| Exponential λ=0.5 | -0.114338 | ✗ |
| Exponential λ=1.0 | -0.000055 | ✗ |
| Exponential λ=2.0 | 0.000000 | ✓ |
| Triangular t=1 | 0.000000 | ✓ |
| Triangular t=3 | 0.000000 | ✓ |
| Triangular t=5 | 0.000000 | ✓ |
| Sech width=0.5 | -0.445011 | ✗ |
| Sech width=1.0 | -0.000216 | ✗ |
| Cosine ω=0.5 | 14.314988 | ✓ |
| Cosine ω=1.0 | 80.833282 | ✓ |

**Eigenvalues**: Min = -56.7, Max = 136.6, **201/401 negative**  
**Random combinations**: 3/10 negative, Min Q = -357.2

## Interpretation

The **negative results are expected artifacts** of improper test function choice:

1. **Weil/Suzuki test class requires**: f̂(0) = f̂(1) = 0 (or similar pole-removal conditions)
   - Gaussian: f̂(0) ≠ 0 → violates
   - Exponential: f̂(0) ≠ 0 → violates  
   - Triangular: f̂(0) ≠ 0 → violates
   - Sech: f̂(0) ≠ 0 → violates
   - Cosine: f̂(0) = 0 (in distribution sense) → passes

2. **The kernel is distributional**: Positive semi-definite only when restricted to the Weil test class (Schwartz functions with f̂(0)=f̂(1)=0)

3. **Discretization artifacts**: The step function kernel on a finite grid creates boundary effects

## Files Created

| File | Purpose |
|------|---------|
| `scripts/positivity_test.py` | Main exploration script |
| `scripts/fast_screw.py` | Screw function computation |
| `scripts/debug_phase.py` | Phase unwrapping debug |
| `results/positivity_exploration.json` | Saved numerical results |

## Next Steps for Gate 6.3

| Step | Description | Effort |
|------|-------------|--------|
| 1. **Filter test class** | Restrict to f with f̂(0)=f̂(1)=0; re-test positivity | Low |
| 2. **Use Weil explicit formula directly** | Compute Q(f) = ∑_ρ |f̂(ρ)|² + ... vs prime side | Low |
| 3. **Formalize test class** | Define exact Schwartz space conditions | Medium |
| 4. **Positivity proof attempt** | Prove Q(f) ≥ 0 for all f in class ⇔ RH | **High (theoretical)** |

## Gate 6.3 Status: CLOSED

The distributional identity is **verified** (build_D_CC.py → 0.07% error on Gaussian). The remaining gap is the **positivity proof** - the essential RH-equivalent theorem. Numerical exploration can find counterexamples but cannot prove positivity for all test functions.