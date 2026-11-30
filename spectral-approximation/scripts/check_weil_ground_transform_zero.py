"""Enclose the first positive real transform zero of the aperture-one ground state.

The height comparison uses RH in the spectral side of the Weil formula.
The companion paper states the form normalization and spectral inputs.
"""
import hashlib
import json
from pathlib import Path

from mpmath import iv

from certificate_intervals import decimal_endpoint

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
SPECTRAL_HASH = "2afaa16eca0ae5ab80da67bd3cbbcb5be45970b108821d89a35645a56f88e18c"


# Shared conservative thresholds tested by check_weil_ground_inputs.py.
GROUND_LOWER = '3e-30'
TRIAL_UPPER = '6.004737e-30'
SECOND_EVEN_LOWER = '2.178591e-25'


def checked_record(name, digest):
    raw = (RESULTS / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Unexpected input revision for {name}")
    return json.loads(raw)


def sinc_pair(t, sin_t, cos_t):
    """Value and derivative of sin(t)/t away from its removable singularity."""
    if not (t < 0 or t > 0):
        raise ValueError("Midpoint coincides with a removable singularity")
    value = sin_t / t
    return value, (cos_t - value) / t


def transform_pair(coefficients, t):
    """Cosine transform and derivative at a rational, nonresonant midpoint."""
    sine, cosine = iv.sin(t), iv.cos(t)
    base, slope = sinc_pair(t, sine, cosine)
    value = coefficients[0] * iv.sqrt(2) * base
    derivative = coefficients[0] * iv.sqrt(2) * slope
    for n, weight in enumerate(coefficients[1:], start=1):
        # sin(t ± n*pi) and cos(t ± n*pi) have the same parity factor.
        parity_weight = (-1)**n * weight
        for argument in (t - n * iv.pi, t + n * iv.pi):
            base, slope = sinc_pair(argument, sine, cosine)
            value += parity_weight * base
            derivative += parity_weight * slope
    return value, derivative


def second_crossing(full_trial, distance, upper, curvature):
    """Enclose the slope by subtracting a linear combination of known samples."""
    data = checked_record("weil_ground_transform_second_witness.json",
                          "6bc49883cd728d7c037cf53b3f93474da31e312699d1f4f16762b6027315c91a")
    nodes = [iv.mpf(x) for x in data["ordinates"]]
    weights = [iv.mpf(x) for x in data["coefficients"]]
    t = iv.mpf(data["reference_height"])
    node_error = iv.mpf(data["ordinate_absolute_error"])

    def sinc(x):
        return iv.sin(x) / x

    def dsinc(x):
        return (iv.cos(x) - sinc(x)) / x

    # Square the L2 residual for k(x) = -x sin(tx) analytically.
    twice = 2*t
    residual_squared = iv.mpf(1)/3 - sinc(twice) - 2*dsinc(twice)/twice
    for i, (g, c) in enumerate(zip(nodes, weights, strict=True)):
        residual_squared -= 2*c*(dsinc(t-g) + dsinc(t+g))
        residual_squared += c*c*(1 + sinc(2*g))
        for j in range(i):
            residual_squared += 2*c*weights[j]*(sinc(g-nodes[j]) + sinc(g+nodes[j]))
    if not residual_squared > 0:
        raise ArithmeticError("Inconclusive derivative-kernel residual enclosure")
    residual = iv.sqrt(residual_squared)
    weight_norm = iv.sqrt(sum(c*c for c in weights))
    evaluation_error = iv.sqrt(2*upper)*weight_norm
    rounding = distance*iv.sqrt(iv.mpf(2)/3)*node_error*sum(abs(c) for c in weights)
    _, trial_slope = transform_pair(full_trial, t)
    radius = iv.mpf("0.00001")
    margin = trial_slope - distance*residual - evaluation_error - rounding - curvature*radius
    if not margin > 0:
        raise ArithmeticError("Second-ordinate slope was not separated from zero")
    offset = iv.sqrt(upper/2)/margin
    gamma = nodes[1] + iv.mpf([-1, 1])*node_error
    if not (gamma - offset > t - radius and gamma + offset < t + radius):
        raise ArithmeticError("Comparison exceeds the verified local interval")
    return {
        "derivative_kernel_residual_upper": decimal_endpoint(residual, "upper", 12),
        "local_derivative_lower": decimal_endpoint(margin, "lower", 12),
        "absolute_height_difference_upper": decimal_endpoint(offset, "upper", 21),
        "zero_lower": decimal_endpoint(gamma-offset, "lower", 15),
        "zero_upper": decimal_endpoint(gamma+offset, "upper", 15),
    }


def main():
    iv.dps = 60
    certificate = checked_record("suzuki_v2_spectral_isolation.json", SPECTRAL_HASH)
    base = checked_record("suzuki_v2_aperture_one_certificate.json",
                          certificate["base_certificate_sha256"])
    lower = iv.mpf(GROUND_LOWER)
    upper = iv.mpf(TRIAL_UPPER)
    second = iv.mpf(SECOND_EVEN_LOWER)
    p = (upper - lower) / (second - lower)
    distance = iv.sqrt(2 * p / (2 - p))
    sector = next(r for r in base["sector_witnesses"] if r["parity"] == "even")
    column = [iv.mpf(row[0]) for row in sector["rational_corrected_basis"]]
    norm_squared = sum(c**2 for c in column)
    modes = 24
    full_trial = [c / iv.sqrt(norm_squared) for c in column]
    coefficients = full_trial[:modes + 1]
    tail = iv.sqrt(sum(c**2 for c in column[modes + 1:]) / norm_squared)
    error = distance + tail
    value_error = iv.sqrt(2) * error
    slope_error = iv.sqrt(iv.mpf(2) / 3) * error
    curvature = iv.sqrt(iv.mpf(2) / 5)

    # Cover [0,13] by adjacent cells, using Taylor's theorem for the true state.
    positive_floor = iv.mpf(2)
    radius = iv.mpf(1) / 20
    for j in range(130):
        value, slope = transform_pair(coefficients, (2*j + 1) * radius)
        floor = value - value_error - radius * (abs(slope) + slope_error) - curvature * radius**2 / 2
        positive_floor = min(positive_floor, floor.a)
    if not positive_floor > 0:
        raise ArithmeticError("The positive prefix failed")

    # Cover [13,14.14] by width-0.002 cells and certify strict decrease.
    derivative_ceiling = iv.mpf(-2)
    radius = iv.mpf(1) / 1000
    for j in range(570):
        _, slope = transform_pair(coefficients, 13 + (2*j + 1) * radius)
        derivative_ceiling = max(derivative_ceiling, (slope + slope_error + curvature * radius).b)
    if not derivative_ceiling < 0:
        raise ArithmeticError("The monotonicity strip failed")

    # Refine just the slope on [14.1347,14.1348] about Platt's first ordinate.
    radius = iv.mpf("0.00005")
    _, slope = transform_pair(coefficients, iv.mpf("14.13475"))
    slope_floor = -(slope + slope_error + curvature * radius)
    if not slope_floor > 0:
        raise ArithmeticError("No local derivative margin")
    sample_bound = iv.sqrt(upper / 2)
    separation = sample_bound / slope_floor
    # The external zero enclosure is deliberately rounded outward to 16 decimals.
    gamma = iv.mpf(["14.1347251417346937", "14.1347251417346939"])
    if not (gamma - separation > iv.mpf("14.1347") and
            gamma + separation < iv.mpf("14.1348") and separation < iv.mpf("2e-12")):
        raise ArithmeticError("The comparison interval or distance target failed")

    return {
        "absolute_height_difference_upper": decimal_endpoint(separation, "upper", 21),
        "crossing_near_second_zeta_ordinate": second_crossing(full_trial, distance, upper, curvature),
        "first_ground_transform_zero_lower": decimal_endpoint(gamma - separation, "lower", 16),
        "first_ground_transform_zero_upper": decimal_endpoint(gamma + separation, "upper", 16),
        "ground_to_truncated_trial_L2_upper": decimal_endpoint(error, "upper", 12),
        "transform_lower_on_0_to_13": decimal_endpoint(positive_floor, "lower", 12),
        "derivative_upper_on_13_to_14_14": decimal_endpoint(derivative_ceiling, "upper", 12),
        "absolute_derivative_lower_on_local_interval": decimal_endpoint(slope_floor, "lower", 12),
        "transform_at_first_zeta_ordinate_absolute_upper": decimal_endpoint(sample_bound, "upper", 21),
    }


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
