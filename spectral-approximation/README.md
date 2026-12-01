# Two consecutive zeros of the finite-window Weil ground-state transform

Alberto Farinez · November 30, 2026 · Computer-assisted research paper

At half-width one, the first two positive real zeros of the unit Weil ground-state transform lie within 1.58 × 10⁻¹² and 2.20 × 10⁻¹¹ of the corresponding zeta ordinates. Both are simple and the count through 21.25 is exactly two. RH and the tabulated ordinates are inputs. The paper gives the normalization, the statement on the closed form domain, and the proof of the zero count. External mathematical review is pending.

[Paper (PDF)](spectral-approximation.pdf) · [LaTeX source](spectral-approximation.tex) · [Derivation of the full spectral inputs](spectral-inputs.md)

The [third-zero supplement](third-zero/) extends the count to three simple positive real zeros through height 25.125, under the same assumptions.

## Full replay

From the repository root, use Python 3.13 and a fresh virtual environment. The pinned dependencies include the Arb library through the python-flint wheel. Installation requires internet access or a local wheelhouse. All subsequent checks run offline.

```sh
cd spectral-approximation
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/check_weil_ground_inputs.py
python scripts/check_weil_ground_transform_zero.py
python scripts/check_weil_ground_gap.py
```

The full-input replay is the slowest step. It includes both parity sectors, rechecks the finite congruences with their tail estimates and compares against the mathematical thresholds used by the paper. Floating-point intermediate centers may vary by BLAS. The assumptions are standard IEEE binary64 arithmetic with gradual underflow, the explicit dot-product error bounds in the supplement, and correct execution of the pinned interval libraries.

| Step | Expected result |
| --- | --- |
| Full spectral inputs | Both even and odd full spectral bounds pass. Includes ground floor 3 × 10⁻³⁰, trial ceiling 6.004737 × 10⁻³⁰ and second-even-level floor 2.178591 × 10⁻²⁵. |
| Local crossings | First interval [14.1347251417331151, 14.1347251417362725]. Second interval [21.022039638749627, 21.022039638793483]. |
| Intervening interval | 711 fine cells, covering [14.14, 21.25]. The derivative drops below −0.002 on [14.25, 14.50], remains below 0.0006 on the bridge, and exceeds 0.000034 from 16.25 onward. |

Running only the two transform scripts treats the full spectral inequalities as inputs. The test suite checks the paper's printed bounds, validates the analytic Gram residual against separate high-precision quadrature, exercises matrix error bounds and rejects an ineffective witness. The older hash-pinned base scripts remain as provenance for the included matrices. The three commands above are the supported end-to-end replay.

## Data and proposals

The [frozen local witness](results/weil_ground_transform_second_witness.json) includes the first 128 positive ordinates from the LMFDB, in order, their conservative uncertainty and the second crossing's derivative coefficients. The [gap witness](results/weil_ground_gap_witness.json) has 30 coefficient vectors. Its verifier checks the continuous Gram residual for every vector. Raw data attribution and precision are documented by the [LMFDB](https://www.lmfdb.org/zeros/zeta/Source). The [original export](https://www.lmfdb.org/zeros/zeta/list?N=1&limit=128) contains the first 128 entries.

To propose a replacement set of gap witnesses and check it, choose a new output filename. The proposal can change with the SVD implementation. The acceptance conditions remain identical.

```sh
python scripts/propose_weil_gap_witness.py my-gap-witness.json
python scripts/check_weil_ground_gap.py --proposal my-gap-witness.json
```

To typeset the manuscript, run `tectonic spectral-approximation.tex` with a standard Tectonic bundle. The PDF is also included.
