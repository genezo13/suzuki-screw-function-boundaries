"""Replay the full form inequalities against the paper's conservative thresholds."""
import mpmath as mp
import numpy as np

from check_weil_ground_transform_zero import (GROUND_LOWER, SECOND_EVEN_LOWER,
                                             SPECTRAL_HASH, TRIAL_UPPER, checked_record)
from suzuki_float_balls import exact, point, verify_spd
from suzuki_inverse_certificate_math import reconstruction_lower
from suzuki_spectral_isolation import second_level_lower, shifted_schur, trial_quotient
from suzuki_v2_aperture_one_certificate import (build_residual, build_schur, prepare_form,
                                                source_hashes, verify_weight)


def main():
    spectral = checked_record('suzuki_v2_spectral_isolation.json', SPECTRAL_HASH)
    base = checked_record('suzuki_v2_aperture_one_certificate.json', spectral['base_certificate_sha256'])
    if base['source_sha256'] != source_hashes():
        raise ValueError('Base certificate sources differ from their frozen revision')
    form = prepare_form()
    iv = mp.iv
    prime, _ = verify_weight(base['prime_weight_witness'])
    beta, delta, shift = map(iv.mpf, ['1.8', '0.01', GROUND_LOWER])
    for witness in base['sector_witnesses']:
        parity = witness['parity']
        V = iv.matrix(witness['rational_corrected_basis'])
        tail, _ = build_schur(form, prime, parity, '1.8')
        verify_spd(tail, witness['complement_congruence_hex'])
        K, E, T, Z, _ = build_residual(form, V, parity)
        schur = K.add(E.scale(-1/beta)).add(exact(-np.eye(T.cols)).scale(delta))
        verify_spd(schur, witness['schur_congruence_hex'])
        trace = sum((point(E.c[j, j]) for j in range(T.cols)), iv.mpf(0)) + T.cols*E.r
        hs = iv.sqrt(trace.b).b
        if parity == 'even':
            shifted = shifted_schur(K, E, V, Z, beta, shift, iv.mpf('1e-20'))
            verify_spd(shifted, spectral['shift_congruence_hex'])
            b, _ = second_level_lower(T, Z, hs, beta, delta)
            if not (b > iv.mpf(SECOND_EVEN_LOWER) and trial_quotient(K, V) < iv.mpf(TRIAL_UPPER)):
                raise ArithmeticError('Trial energy or second even level missed its threshold')
        else:
            floor, _ = reconstruction_lower(T, Z, hs, beta.a, delta.a)
            if not floor > iv.mpf('1.50e-28'):
                raise ArithmeticError('First odd level missed its threshold')
        print(f'Full {parity} spectral bounds passed', flush=True)


if __name__ == '__main__':
    main()
