"""Propose decimal coefficients for derivative estimates. Only the interval replay certifies them."""
import argparse
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def propose():
    source = json.loads((ROOT / 'results/weil_ground_transform_second_witness.json').read_text())
    nodes = np.asarray(source['ordinates'], dtype=float)
    x, weights = np.polynomial.legendre.leggauss(512)
    root = np.sqrt(weights)
    design = root[:, None] * np.cos(x[:, None] * nodes)
    u, singular, vt = np.linalg.svd(design, full_matrices=False)
    centers = np.arange(56, 86) / 4
    targets = -x[:, None] * np.sin(x[:, None] * centers)
    coeffs = vt.T @ ((singular / (singular**2 + 1e-24))[:, None] * (u.T @ (root[:, None] * targets)))
    return {'first_quarter': 56, 'last_quarter': 85,
            'rows': [[format(v, '.8f') for v in row] for row in coeffs.T]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='new proposal file')
    args = parser.parse_args()
    with args.output.open('x') as stream:
        json.dump(propose(), stream, indent=2)
        stream.write('\n')
