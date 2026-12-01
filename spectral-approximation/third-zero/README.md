# A third consecutive zero at half-width one

The accompanying proof supplement extends the two-zero result through height 25.125. The enclosure and comparison bound apply to the cosine transform of the unit even ground state of the full closed Weil form. The proof uses RH, the published full-form spectral estimates and Platt’s zeta ordinate data.

[Proof (PDF)](third-zero.pdf) · [Editable TeX](third-zero.tex) · [Verifier and coefficient generator](third_zero.py) · [Frozen coefficients](third-witness.json) · [Tests](test_third_zero.py)

## Reproduce

Use Python 3.13 and the [base package at commit 204c510](https://github.com/genezo13/suzuki-screw-function-boundaries/tree/204c510fef3785bb9cb4ce3ca0b9ccab93a3a355/spectral-approximation). From the supplement directory in this checkout, run

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r ../requirements.txt
python ../scripts/check_weil_ground_inputs.py
python ../scripts/check_weil_ground_transform_zero.py
python ../scripts/check_weil_ground_gap.py
python third_zero.py
python -m unittest -v test_third_zero
```

The first three checks establish the inherited spectral inequalities and the two-zero prefix. The fourth checks every new cell and the third crossing. All four checks use local files after installation.

The expected output includes 900 value cells, 650 derivative cells, the enclosure [25.010857579938, 25.010857580353] and the absolute comparison bound 2.07e-10. Failure to certify a required strict inequality raises an error. Coefficients may be regenerated and checked separately with an unused output filename.

```sh
python third_zero.py --generate my-witness.json
python third_zero.py --witness my-witness.json
```

The SVD is used only to propose coefficients. The proof checks those coefficients in 256-bit Arb arithmetic against analytic integrals. The inputs have the numerical assumptions of the base package, including its binary64 error model. The tests check the full statement, compare a value-kernel residual with independent high-precision quadrature, and exercise missing and ineffective witnesses. To typeset the supplement, run `tectonic third-zero.tex`.
