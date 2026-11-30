"""Validated infinite Fourier complement at the fixed aperture a=1."""
import mpmath as mp

from certificate_intervals import decimal_endpoint
from suzuki_v2_structured_schur import leakage_upper_interval


def complement_lower(form, N, prime_upper):
    if not isinstance(N, int) or N < 1:
        raise ValueError('positive integer cutoff required')
    leakage = leakage_upper_interval(N)
    smooth = form.smooth_double_tail(N)
    lower = (mp.iv.log(mp.iv.mpf(N+1)/4)-leakage-prime_upper-smooth).a
    return lower, {
        'fourier_cutoff': N,
        'logarithmic_leakage_upper': decimal_endpoint(leakage, 'upper'),
        'joint_prime_norm_upper': decimal_endpoint(prime_upper, 'upper'),
        'smooth_double_tail_upper': decimal_endpoint(smooth, 'upper'),
        'outer_tail_lower': decimal_endpoint(lower, 'lower'),
        'all_omitted_modes_included': True,
    }
