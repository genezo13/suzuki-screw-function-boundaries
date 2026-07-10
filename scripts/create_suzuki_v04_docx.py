#!/usr/bin/env python3
"""Create the v0.4 Weil-Suzuki calibration manuscript in DOCX format."""

from __future__ import annotations

import json
from pathlib import Path

from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt

from create_suzuki_shareable_docx import (
    DARK_BLUE,
    FILL_WARN,
    INK,
    MUTED,
    add_callout,
    add_data_table,
    add_hyperlink,
    add_key_value,
    add_para,
    paragraph_border_bottom,
    set_run_font,
    setup_document,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manuscripts" / "current" / "Farinez_Weil_Suzuki_identity_calibration_v0_4_2026-07-10.docx"


def load_result(name: str) -> dict:
    return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))


def compact_number(value: str | float, digits: int = 8) -> str:
    return f"{float(value):.{digits}g}"


def add_numbered_item(doc, text: str) -> None:
    paragraph = doc.add_paragraph(style="List Number")
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.line_spacing = 1.08
    run = paragraph.add_run(text)
    set_run_font(run, size=10.5, color=INK)


def main() -> None:
    normalization = load_result("weil_normalization_verification.json")
    identity = load_result("weil_screw_identity_verification.json")
    operator = load_result("suzuki_operator_2026.json")

    doc = setup_document()
    section = doc.sections[0]
    header = section.header.paragraphs[0]
    header.text = "Numerical Calibration of the Weil-Suzuki Identity"
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_run_font(header.runs[0], size=9, color=MUTED)
    footer = section.footer.paragraphs[0]
    footer.text = "Alberto Farinez | reproducible calibration manuscript | July 10, 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(footer.runs[0], size=9, color=MUTED)

    add_para(doc, "SCIENTIFIC CALIBRATION NOTE | v0.4", size=10, color=MUTED, bold=True, after=4)
    title = add_para(
        doc,
        "Numerical Calibration of the Weil-Suzuki Identity: Explicit-Formula Normalization and Exact Screw-Function Implementation",
        size=19,
        color=INK,
        bold=True,
        after=8,
    )
    paragraph_border_bottom(title, color="2E74B5", size="14", space="6")
    add_para(
        doc,
        "A reproducible correction and calibration of published identities. No new theorem and no RH proof claim.",
        size=11.5,
        color=MUTED,
        italic=True,
        after=10,
    )

    add_key_value(
        doc,
        [
            ("Author", "Alberto Farinez"),
            ("Date", "July 10, 2026"),
            ("Primary result", "Arithmetic and 100k-zero Weil-Suzuki forms agree to about 1e-10 relative error"),
            ("Correction", "Earlier phase/step-function kernel results withdrawn"),
            ("Repository", "https://github.com/genezo13/suzuki-screw-function-boundaries"),
        ],
    )

    add_callout(
        doc,
        "Positioning",
        "The Gaussian explicit-formula normalization remains valid. The new v0.4 layer implements Suzuki's actual continuous arithmetic function g=-Psi and the projected operator G_a=P_a G P_a. It reproduces a published Weil-Suzuki identity; it does not establish positivity or prove RH.",
    )

    doc.add_heading("Abstract", level=1)
    add_para(
        doc,
        "We report a reproducible numerical calibration of the Weil explicit formula and Suzuki's screw-function realization of the Weil quadratic form. The explicit-formula normalization and prime coefficient 2 remain stable to high precision on admissible Gaussian tests. We correct a material implementation error in earlier repository versions: Suzuki's continuous even Psi is neither the unwrapped argument of xi(1/2+it) nor pi*N(t). Using Suzuki's arithmetic definition of g=-Psi, we construct G_a=P_a G P_a and compare <G_a Dv,Dv> with the zero-spectral Weil form for compactly supported cosine windows. With Odlyzko's first 100,000 ordinates, the two sides agree to approximately 1e-10 balanced relative error at a=0.5,1.0,1.5. Earlier negative-kernel claims are withdrawn. The genuine open bridge is Suzuki's 2026 uniform-on-compact operator limit; no part of that limit is proved here.",
        size=10.5,
    )

    doc.add_heading("Correction of the Earlier Kernel Experiment", level=1)
    add_para(
        doc,
        "The June 15 scripts substituted an arg-xi phase or a zero-counting step function for Suzuki's continuous arithmetic Psi. The following values are therefore withdrawn from the scientific argument: 0/100 restricted negative trials, 162/200 broad negative trials, 819 negative eigenvalues, and the finite-difference spike near -10*pi. These records remain preserved with explicit invalidation metadata, but they do not test Suzuki's theorem.",
        size=10.5,
    )
    add_callout(
        doc,
        "Retraction boundary",
        "No numerical conclusion about Suzuki kernel positivity survives from the phase/step-function experiments. The v0.4 results begin from the exact arithmetic definition.",
        fill=FILL_WARN,
    )

    doc.add_heading("Weil Explicit-Formula Calibration", level=1)
    add_para(
        doc,
        "With g(u)=(1/2*pi) int h(r) exp(-iur) dr, the tested positive-ordinate formula contains the pole term 2h(i/2), the archimedean digamma integral, and the prime-power term with coefficient 2. Recalculation at 50, 80, and 100 decimal digits preserves the high-precision Gaussian results.",
        size=10.5,
    )
    by_width = {row["s"]: row for row in normalization["results"]}
    gaussian_rows = [
        (
            f"{width:.0f}",
            compact_number(by_width[width]["zero_side"]),
            compact_number(by_width[width]["pole_plus_arch"]),
            compact_number(by_width[width]["prime_with_coefficient_2"]),
            compact_number(by_width[width]["balanced_rel_error"], 6),
        )
        for width in [2.0, 5.0, 8.0, 12.0]
    ]
    add_data_table(
        doc,
        ["s", "zero side", "pole + arch", "prime term", "balanced relative residual"],
        gaussian_rows,
        [540, 2200, 2200, 2200, 2220],
        numeric_cols={0, 1, 2, 3, 4},
    )
    add_para(
        doc,
        "This verifies the implementation of a standard identity. It is not a new theorem.",
        size=10,
        color=MUTED,
        italic=True,
        after=8,
    )

    doc.add_heading("Exact Continuous Screw Function", level=1)
    add_para(
        doc,
        "The corrected module evaluates Suzuki's prime, pole, digamma, and Hurwitz-Lerch expression for g(t)=-Psi(t), extended evenly. A convergent local expansion isolates the |t| log|t| cusp and makes adaptive quadrature practical. The maximum direct-versus-local difference across t=0.1,1,2,3 is "
        + identity["definition_crosscheck"]["max_abs_difference"]
        + ".",
        size=10.5,
    )

    doc.add_heading("Projected Operator Diagnostics", level=2)
    max_self = max(row["self_adjoint_error"] for row in operator["results"])
    max_projection = max(row["projection_error"] for row in operator["results"])
    max_krein = max(row["krein_form_difference"] for row in operator["results"])
    add_data_table(
        doc,
        ["Diagnostic", "Maximum observed value", "Interpretation"],
        [
            ("Weighted self-adjointness", f"{max_self:.3e}", "G_a is symmetric to numerical precision"),
            ("Zero-mean projection", f"{max_projection:.3e}", "P_a annihilates the constant direction"),
            ("Convolution vs. Krein form", f"{max_krein:.3e}", "Forms agree on zero-mean vectors"),
        ],
        [2600, 2200, 4560],
        numeric_cols={1},
    )

    # Keep the identity table and its interpretation together on a fresh page.
    doc.add_page_break()
    doc.add_heading("Weil-Suzuki Identity Calibration", level=1)
    add_para(
        doc,
        "For v_a(x)=cos(pi*x/(2a)) on [-a,a] and zero outside, v_a belongs to H_0^1(-a,a) and has a closed Fourier transform. Its derivative autocorrelation is also closed-form, reducing the arithmetic kernel calculation to one dimension. We compare the arithmetic form <G_a Dv_a,Dv_a> with the spectral Weil form.",
        size=10.5,
    )
    identity_rows = [
        (
            f"{row['a']:.1f}",
            compact_number(row["kernel_form"]),
            compact_number(row["spectral_90"]),
            compact_number(row["spectral_100k"]),
            compact_number(row["balanced_relative_difference"], 6),
        )
        for row in identity["results"]
    ]
    add_data_table(
        doc,
        ["a", "arithmetic kernel", "90 zeros", "100k zeros", "balanced difference"],
        identity_rows,
        [540, 2250, 2050, 2250, 2270],
        numeric_cols={0, 1, 2, 3, 4},
    )
    add_para(
        doc,
        "The 90-to-100,000-zero increment exceeds the final arithmetic-versus-spectral difference. The remaining discrepancy is consistent with zero truncation, source precision, and endpoint convergence of the local series.",
        size=10,
        color=MUTED,
    )

    doc.add_heading("Gate 6.3 Status", level=1)
    add_callout(
        doc,
        "Calibrated identity",
        "At zero coupling, define Q_CC^0(v):=<G_a Dv,Dv>. Suzuki's established result gives Q_CC^0(v)=W(v*v~). This closes the implementation subgate by importing a known theorem; it does not create a new project-derived bridge.",
    )

    doc.add_heading("The Genuine Open Bridge", level=1)
    add_para(
        doc,
        "Suzuki's 2026 construction produces entire functions W(a,theta;z) whose zeros are real because they are spectra of self-adjoint extensions. Corollary 1.6 states that RH follows from uniform-on-compact convergence of a nonvanishing normalization of W(a,theta(a);z) to z^2 xi(1/2-iz)/xi'(1/2-iz) as a tends to infinity. This limit remains completely open here; controlling the arithmetic prime contribution is the principal analytic obligation.",
        size=10.5,
    )
    for item in [
        "Solve the finite Fredholm equations defining the deficiency vectors.",
        "Construct W(a,theta;z) without fitting theta or normalization to known zeros.",
        "Test compact convergence on complex grids under precision, interval, and discretization refinement.",
        "Seek analytic bounds on the prime contribution strong enough to prove the compact limit.",
    ]:
        add_numbered_item(doc, item)

    doc.add_heading("Conclusion", level=1)
    add_para(
        doc,
        "The project now has a correct computational base: the Weil formula is normalized, Suzuki's continuous arithmetic function is implemented, the projected operator passes structural diagnostics, and the published Weil-Suzuki identity is independently reproduced to about 1e-10 relative error on three finite-interval tests. The previous kernel-obstruction narrative is withdrawn. Future work should target Suzuki's 2026 compact-limit problem rather than return to Stern-Brocot, mod-24 spectral fitting, or phase-based kernels.",
        size=10.5,
    )

    doc.add_heading("References", level=1)
    references = [
        "Masatoshi Suzuki. Aspects of the screw function corresponding to the Riemann zeta-function. Journal of the London Mathematical Society 108(4), 1448-1487, 2023. doi:10.1112/jlms.12785; arXiv:2206.03682.",
        "Masatoshi Suzuki. Weil's quadratic form via the screw function. arXiv:2606.09096, 2026.",
        "Xian-Jin Li. The Positivity of a Sequence of Numbers and the Riemann Hypothesis. Journal of Number Theory 65(2), 325-333, 1997.",
        "Enrico Bombieri and Jeffrey C. Lagarias. Complements to Li's Criterion for the Riemann Hypothesis. Journal of Number Theory 77(2), 274-287, 1999.",
        "Andre Weil. Sur les formules explicites de la theorie des nombres premiers. Comm. Sem. Math. Univ. Lund, Tome Supplementaire, 252-265, 1952.",
        "Andrew M. Odlyzko. Tables of zeros of the Riemann zeta function; and On the distribution of spacings between zeros of the zeta function. Mathematics of Computation 48(177), 273-308, 1987.",
    ]
    for reference in references:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(4)
        run = paragraph.add_run(reference)
        set_run_font(run, size=9.5, color=INK)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
