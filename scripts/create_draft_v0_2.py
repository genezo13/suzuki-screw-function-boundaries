#!/usr/bin/env python3
"""Create Draft Paper v0.2 as a DOCX artifact."""

from __future__ import annotations

import csv
import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manuscripts" / "current" / "Alberto_Farinez_RH_Conic_Curvature_Draft_v0_2.docx"
RESULTS = ROOT / "results" / "benchmark_results.json"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(89, 89, 89)
LIGHT_FILL = "F2F4F7"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_width(cell, width_in: float) -> None:
    cell.width = Inches(width_in)
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(int(width_in * 1440)))
    tc_w.set(qn("w:type"), "dxa")


def set_table_borders(table) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        tag = f"w:{edge}"
        element = borders.find(qn(tag))
        if element is None:
            element = OxmlElement(tag)
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "D9DEE7")


def set_repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_font(run, name="Calibri", size=None, bold=None, italic=None, color=None) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def configure_document(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for name, size, color, before, after in [
        ("Heading 1", 16, BLUE, 16, 8),
        ("Heading 2", 13, BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
        style.font.size = Pt(size)
        style.font.color.rgb = color
        style.font.bold = True
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("Draft v0.2 - non-proof research manuscript")
    set_font(run, size=9, color=MUTED)


def para(doc, text="", style=None, bold=False, italic=False, color=None, size=None, align=None):
    p = doc.add_paragraph(style=style)
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        set_font(r, size=size, bold=bold, italic=italic, color=color)
    return p


def bullet(doc, text: str, level: int = 0) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.25 + 0.2 * level)
    p.paragraph_format.first_line_indent = Inches(-0.15)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    set_font(r, size=11)


def numbered(doc, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(0.25)
    p.paragraph_format.first_line_indent = Inches(-0.15)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    set_font(r, size=11)


def add_table(doc, headers: list[str], rows: list[list[str]], widths: list[float], font_size: float = 9.0):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    hdr = table.rows[0]
    set_repeat_table_header(hdr)
    for i, header in enumerate(headers):
        cell = hdr.cells[i]
        set_cell_width(cell, widths[i])
        set_cell_shading(cell, LIGHT_FILL)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(header)
        set_font(r, size=font_size, bold=True, color=DARK_BLUE)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cell = cells[i]
            set_cell_width(cell, widths[i])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT if i in (0, 1) else WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(value))
            set_font(r, size=font_size)
    doc.add_paragraph()
    return table


def load_results() -> dict:
    return json.loads(RESULTS.read_text(encoding="utf-8"))


def fmt(value) -> str:
    if value is None or value == "":
        return "NA"
    if isinstance(value, float):
        return f"{value:.1f}"
    return str(value)


def add_title(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Toward a Conic-Curvature and Stern-Brocot Corridor Framework")
    set_font(r, size=18, bold=True, color=DARK_BLUE)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r2 = p2.add_run("for Prime Structure and the Riemann Hypothesis")
    set_font(r2, size=18, bold=True, color=DARK_BLUE)
    p3 = doc.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r3 = p3.add_run("Draft Paper v0.2")
    set_font(r3, size=13, bold=True)
    p4 = doc.add_paragraph()
    p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r4 = p4.add_run("A mathematical proof-outline paper and reproducibility-gated research program")
    set_font(r4, size=11, italic=True, color=MUTED)
    para(doc, "Alberto Farinez", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True)
    para(doc, "Research in the Aeonic Living Continuum Mathematical Framework", align=WD_ALIGN_PARAGRAPH.CENTER)
    para(doc, "Date: June 13, 2026", align=WD_ALIGN_PARAGRAPH.CENTER)


def add_boundary(doc: Document) -> None:
    para(doc, "Boundary Statement", style="Heading 1")
    para(
        doc,
        "This manuscript does not claim to prove the Riemann Hypothesis. It constructs "
        "a disciplined proof program: definitions, established lemmas, conjectural "
        "bridges, and falsifiable tests. Draft v0.2 is a reproducibility and rigor "
        "revision of v0.1.1. Its single load-bearing addition is a deterministic "
        "benchmark appendix generated from saved semiprime fixtures and machine-readable "
        "results. The RH bridge remains conditional.",
        bold=True,
    )
    para(
        doc,
        "The document titled Structural Re-Alignment and Novel Spectral Bridges to the "
        "Riemann Hypothesis is treated as quarantined speculative material. Enneper, "
        "prime-error operator, and finite-ring-continuum claims are not load-bearing "
        "until each has a primary source or full derivation, exact theorem statement, "
        "proof status, and explicit RH implication status.",
    )


def add_revision_note(doc: Document) -> None:
    para(doc, "Revision Note (v0.2)", style="Heading 1")
    bullet(doc, "Adds deterministic semiprime fixtures at data/fixtures/semiprimes.csv.")
    bullet(doc, "Replaces the non-reproducible wide sweep with python3 sweep.py, a deterministic generator.")
    bullet(doc, "Adds repeated random-null trials with 95 percent intervals for Test B.")
    bullet(doc, "Generates Appendix C from results/benchmark_results.json and CSV result files.")
    bullet(doc, "Preserves v0.1.1's conclusion that P_SB and K_SB have no demonstrated factorization value.")
    bullet(doc, "Explicitly quarantines speculative spectral claims outside the load-bearing manuscript.")


def add_abstract(doc: Document) -> None:
    para(doc, "Abstract", style="Heading 1")
    para(
        doc,
        "This draft develops a proof-outline architecture connecting the mod-24 residue "
        "wheel, hyperbolic integer stations, Stern-Brocot rational corridors, the "
        "arithmetized density X_f, and possible Riemann-Hypothesis bridge mechanisms "
        "through trace formulas, positivity criteria, or spectral operators. Version "
        "0.1.1 proved two structural facts: K_SB is independent of N, and P_SB is "
        "rank-equivalent to the corridor invariant ad. Version 0.2 adds a deterministic "
        "computational layer: fixed semiprime fixtures, repeated random-null comparisons, "
        "machine-readable results, and a generated Appendix C. These results preserve "
        "the negative factorization conclusion. The RH bridge remains conditional on "
        "exact equivalence to a known RH-equivalent positivity or trace-formula criterion.",
    )
    para(
        doc,
        "Keywords: Riemann Hypothesis; Stern-Brocot tree; Farey sequences; unit "
        "hyperbola; Fermat factorization; prime residues mod 24; explicit formula; "
        "Weil positivity; Li's criterion; screw functions; conic arithmetic.",
        italic=True,
        color=MUTED,
    )


def add_contents(doc: Document) -> None:
    para(doc, "Contents", style="Heading 1")
    for item in [
        "0. Boundary, Source Basis, and Notation Discipline",
        "1. Riemann Target and Required Bridge",
        "2. Established Base: Mod-24 Prime Wheel",
        "3. Hyperbolic Integer Stations and Semiprime Rapidity",
        "4. Stern-Brocot Corridor Curvature",
        "5. Aeonic Curvature Translation",
        "6. From Curvature to RH: Bridge Candidates",
        "7. iHarmonic Prime Counting as a Separate Proof Track",
        "8. Theorem-Conjecture-Test Matrix",
        "9. Computational Falsification Plan",
        "10. Next Technical Program",
        "Appendix A. Equation Register",
        "Appendix B. Pseudocode Sketches",
        "Appendix C. Deterministic Computational Results",
        "References",
    ]:
        bullet(doc, item)


def add_core_sections(doc: Document) -> None:
    para(doc, "0. Boundary, Source Basis, and Notation Discipline", style="Heading 1")
    para(doc, "0.1 Source basis", style="Heading 2")
    para(
        doc,
        "This paper is assembled from three source classes. First, standard analytic "
        "number theory defines the Riemann target, the zeta function, and known "
        "RH-equivalent strategies. Second, the uploaded prime/conic materials provide "
        "the mod-24, iHarmonic, semiprime corridor, and unit-conic proof architecture; "
        "these are provenance, not mathematical authority. Third, the Aeonic Living "
        "Continuum supplies scalar-curvature vocabulary; in v0.2 that vocabulary is "
        "explicitly non-load-bearing unless translated into precise functions, kernels, "
        "operators, estimates, or theorems.",
    )
    add_table(
        doc,
        ["Class", "Meaning"],
        [
            ["Retrieved", "Material taken from standard references, primary sources, or generated project results."],
            ["Inferred", "Structural translation between project material and mathematical form."],
            ["Proposed", "New formal object introduced by the manuscript."],
            ["Conjectural", "Claim requiring proof, computation, or equivalence to a known RH criterion."],
            ["Unsupported", "Claim not yet backed by an adequate source or derivation."],
            ["Rejected", "Claim that overstates proof status or conflicts with the audit boundary."],
        ],
        [1.3, 5.2],
    )
    para(doc, "0.2 Notation discipline", style="Heading 2")
    add_table(
        doc,
        ["Object", "Notation", "Reason"],
        [
            ["Riemann xi function", "xi_R(s)", "Reserved for the completed zeta function."],
            ["Real Riemann Xi function", "Xi_R(t) = xi_R(1/2 + i t)", "Used for critical-line zero discussion."],
            ["Aeonic field density", "X or X(x)", "Avoids collision with xi_R."],
            ["von Mangoldt function", "Lambda_v(n)", "Standard arithmetic weight in explicit formulas."],
            ["Corridor curvature", "K_SB(I)", "Independent of N; K_SB(I; N) is deprecated."],
            ["Mean-value rapidity point", "eta*", "Avoids xi notation and identifies the divided-difference point."],
        ],
        [1.6, 2.0, 2.9],
        font_size=8.5,
    )

    para(doc, "1. Riemann Target and Required Bridge", style="Heading 1")
    para(
        doc,
        "The Riemann Hypothesis states that every nontrivial zero rho of zeta(s) has "
        "Re(rho) = 1/2. Equivalently, zeros of Xi_R(t) = xi_R(1/2 + i t) are real in "
        "the t-variable. A conic, residue, or curvature framework becomes relevant to "
        "RH only if it connects rigorously to xi_R and its zeros.",
    )
    para(doc, "A bridge must take one of four forms:", style="Heading 2")
    numbered(doc, "Spectral bridge: construct a self-adjoint operator whose spectrum is exactly the zero ordinates.")
    numbered(doc, "Trace-formula bridge: match prime powers and zeta zeros with enough control to force the line.")
    numbered(doc, "Positivity bridge: prove a known RH-equivalent quadratic form is nonnegative.")
    numbered(doc, "Prime-error bridge: prove an error bound strong enough to imply RH.")
    para(
        doc,
        "The recommended target remains the Weil positivity route. For the remainder "
        "of this draft, Q_RH denotes the Weil form W(g * g~) unless explicitly stated "
        "otherwise. Screw functions are retained only as a literature-review path for "
        "RH-equivalent positivity criteria, not as a proof.",
    )

    para(doc, "2. Established Base: Mod-24 Prime Wheel", style="Heading 1")
    para(
        doc,
        "For p > 3 prime, p mod 24 lies in R_24 = {1, 5, 7, 11, 13, 17, 19, 23}, "
        "and p^2 == 1 mod 24. The partition G = {1, 7, 13, 19} and E = {5, 11, "
        "17, 23} obeys G x G -> G, E x E -> G, and G x E -> E. This is reduction "
        "modulo 6 in disguise, useful for admissible factor-pair classification but "
        "not an arithmetic-depth invariant capable of proving RH.",
    )

    para(doc, "3. Hyperbolic Integer Stations and Semiprime Rapidity", style="Heading 1")
    para(
        doc,
        "For N = p q with p <= q, define s = sqrt(N) and eta = (1/2) log(q/p). "
        "Then p = s exp(-eta), q = s exp(eta), (p + q)/(2 sqrt(N)) = cosh(eta), "
        "and (q - p)/(2 sqrt(N)) = sinh(eta). Predicting eta is equivalent to "
        "predicting the Fermat midpoint M = (p + q)/2 and difference d = (q - p)/2. "
        "This coordinate system is exact, but by itself it is not an RH bridge.",
    )

    para(doc, "4. Stern-Brocot Corridor Curvature", style="Heading 1")
    para(
        doc,
        "A Stern-Brocot corridor is an adjacent reduced rational interval I = [a/b, c/d] "
        "with bc - ad = 1. Its rapidity width is Delta_eta(I) = (1/2) log(1 + 1/(ad)). "
        "Thus P_SB(I) = 1 / Delta_eta(I)^2 is a monotone function of ad and has no "
        "independent ranking value beyond that invariant.",
    )
    para(
        doc,
        "For any N > 0, the midpoint lift is M_N(r) = sqrt(N) cosh((1/2) log r). "
        "The normalized corridor curvature K_SB(I) is twice the second divided "
        "difference of the cosh lift over the corridor rapidity nodes, normalized by "
        "the mediant midpoint. The factor sqrt(N) cancels, so K_SB is independent of N. "
        "There exists eta* in the corridor such that K_SB(I) = cosh(eta*) / cosh(eta_M), "
        "and K_SB is bounded by sqrt(ad/(ad+1)) < K_SB(I) < sqrt((ad+1)/ad).",
    )
    para(
        doc,
        "Consequence: P_SB and K_SB are fixed corridor-intrinsic orderings. They cannot "
        "adapt to a particular semiprime. All N-dependence in the factorization pipeline "
        "lives in M_est(I; N), D_0, and exact isqrt-based Fermat recovery.",
        bold=True,
    )

    para(doc, "5. Aeonic Curvature Translation", style="Heading 1")
    para(
        doc,
        "The Aeonic scalar-curvature vocabulary remains motivational unless translated "
        "into precise mathematical objects. In v0.2, C_A and B_A are heuristic templates "
        "only. The load-bearing candidate is the arithmetized density X_f(t) = "
        "sum_{m >= 1} Lambda_v(m) f(t - log m), because explicit formulas relate "
        "weighted prime-power sums to zeta zeros.",
    )

    para(doc, "6. From Curvature to RH: Bridge Candidates", style="Heading 1")
    para(
        doc,
        "Conjecture 6.1 remains open: there may exist a test-function space F and a "
        "Hermitian kernel K_CC(u, v), built from arithmetized density and corridor data, "
        "such that Q_CC(f) is nonnegative and equivalent to an RH-positive quadratic form. "
        "The conditional theorem is only modus ponens: if Q_CC equals Q_RH and if Q_CC is "
        "nonnegative on the required class, then RH follows. The mathematical burden is "
        "the identity Q_CC = Q_RH and the positivity proof.",
    )
    para(
        doc,
        "Gate 6.3 remains closed. With alpha_SB = alpha_A = 0, the proposed base kernel "
        "must reproduce the Weil form term by term: pole contributions, archimedean "
        "integral, and prime-power sum. No nonzero coupling may be introduced until this "
        "zero-coupling identity is verified symbolically.",
        bold=True,
    )

    para(doc, "7. iHarmonic Prime Counting as a Separate Proof Track", style="Heading 1")
    para(
        doc,
        "The iHarmonic formula for pi(10^n) remains separate from the RH bridge. For any "
        "verified station with li(10^n) - pi(10^n) > 0, an exact correction exponent "
        "r*(n) exists automatically by continuity. Exactness at finitely many stations "
        "therefore has no evidentiary weight unless r(n) is given in closed form, fixed "
        "in advance, tested out of sample, and equipped with global error bounds. The "
        "expected anchor is r*(n) = 1/2 + O((log n)/n), with Littlewood sign-change "
        "behavior eventually accounted for.",
    )

    para(doc, "8. Theorem-Conjecture-Test Matrix", style="Heading 1")
    add_table(
        doc,
        ["Item", "Type", "Status", "Role"],
        [
            ["Prime residues mod 24", "Theorem", "Established", "Base residue sieve."],
            ["Spoke algebra equals mod-6 reduction", "Remark", "Established", "Bounds arithmetic depth."],
            ["Semiprime rapidity relation", "Theorem", "Established", "Exact factor-ratio coordinate."],
            ["P_SB ranking == ad ranking", "Proposition", "Proved", "No independent ranking value."],
            ["K_SB(I; N) = K_SB(I)", "Proposition", "Proved", "No semiprime-specific curvature signal."],
            ["Weil positivity criterion", "Retrieved theorem", "Stated", "Concrete RH-equivalent target."],
            ["Gate 6.3: Q_CC equals W", "Requirement", "Open", "Main bridge guardrail."],
            ["Deterministic benchmark appendix", "Computation", "Added in v0.2", "Reproducible falsification scaffold."],
            ["Spectral re-alignment claims", "Audit", "Quarantined", "Not load-bearing."],
        ],
        [1.65, 1.05, 1.25, 2.55],
        font_size=8.5,
    )

    para(doc, "9. Computational Falsification Plan", style="Heading 1")
    para(
        doc,
        "The role of computation is falsification and reproducibility, not proof by pattern. "
        "Draft v0.2 implements the reproducibility layer: deterministic semiprime fixtures, "
        "generated CSV/JSON outputs, repeated null trials, and a consistency script that "
        "checks P_SB/ad equivalence, K_SB corridor-intrinsic recomputation, exact isqrt "
        "recovery, and byte-identical repeated sweeps.",
    )
    numbered(doc, "Test A: scan corridor midpoints with exact Fermat recovery and compare with Fermat baseline.")
    numbered(doc, "Test B: score corridor orderings by first rank-position of a best midpoint corridor.")
    numbered(doc, "Test C: require closed-form iHarmonic r(n), not fitted station exactness.")
    numbered(doc, "Test D: require Gate 6.3 symbolic equality before any RH bridge coupling.")

    para(doc, "10. Next Technical Program", style="Heading 1")
    numbered(doc, "Freeze v0.2 as a reproducibility gate rather than a new proof claim.")
    numbered(doc, "Regenerate Appendix C only from saved fixtures/results.")
    numbered(doc, "Audit quarantined spectral claims before any migration into the canonical manuscript.")
    numbered(doc, "Choose the next single gate: closed-form r(n), symbolic Gate 6.3, or external math-only extract.")
    numbered(doc, "Move stable elementary lemmas into a proof assistant only after definitions stop changing.")


def add_appendix_a(doc: Document) -> None:
    para(doc, "Appendix A. Equation Register", style="Heading 1")
    rows = [
        ["Riemann zeta function", "zeta(s) = sum_{n >= 1} n^(-s), Re(s) > 1"],
        ["Completed xi function", "xi_R(s) = (1/2) s(s-1) pi^(-s/2) Gamma(s/2) zeta(s)"],
        ["RH target", "zeta(rho)=0, 0<Re(rho)<1 => Re(rho)=1/2"],
        ["Prime residue wheel", "R_24 = {1,5,7,11,13,17,19,23}"],
        ["Semiprime rapidity", "eta = (1/2) log(q/p)"],
        ["Fermat midpoint relation", "M/sqrt(N)=cosh(eta), d/sqrt(N)=sinh(eta)"],
        ["Stern-Brocot adjacency", "I=[a/b,c/d], bc-ad=1"],
        ["Rapidity width", "Delta_eta(I)=(1/2)log(1+1/(ad))"],
        ["Resolution pressure", "P_SB(I)=1/Delta_eta(I)^2"],
        ["Midpoint lift", "M_N(r)=sqrt(N) cosh((1/2)log r)"],
        ["Corridor curvature", "K_SB(I)=cosh(eta*)/cosh(eta_M)"],
        ["Arithmetized density", "X_f(t)=sum_{m>=1} Lambda_v(m) f(t-log m)"],
        ["Exact correction exponent", "r*(n)=(1/n)log_10(li^(-1)(li(10^n)-pi(10^n)))"],
    ]
    add_table(doc, ["Name", "Formula"], rows, [2.0, 4.5], font_size=8.5)


def add_appendix_b(doc: Document) -> None:
    para(doc, "Appendix B. Pseudocode Sketches", style="Heading 1")
    para(doc, "B.1 Stern-Brocot corridor factor scan", style="Heading 2")
    code = [
        "input: semiprime N, corridor list C",
        "for I in C:",
        "    r = mediant(I) = (a+c)/(b+d)",
        "    M = floor_sqrt_fraction(N*(r_num+r_den)^2, 4*r_num*r_den)",
        "    M = max(M, ceil_sqrt(N))",
        "    D0 = M*M - N",
        "    d = isqrt(D0)",
        "    if d*d == D0:",
        "        return (M-d, M+d)",
        "return failure",
    ]
    for line in code:
        p = para(doc, line)
        p.paragraph_format.left_indent = Inches(0.25)
        for run in p.runs:
            set_font(run, name="Courier New", size=9)

    para(doc, "B.2 Reproducibility commands", style="Heading 2")
    for cmd in [
        "python3 bench.py",
        "python3 sweep.py",
        "python3 scripts/check_consistency.py",
    ]:
        p = para(doc, cmd)
        p.paragraph_format.left_indent = Inches(0.25)
        for run in p.runs:
            set_font(run, name="Courier New", size=9)


def add_appendix_c(doc: Document, payload: dict) -> None:
    para(doc, "Appendix C. Deterministic Computational Results", style="Heading 1")
    para(
        doc,
        "Status: generated from saved fixtures and result files by python3 sweep.py. "
        f"Seed: {payload['seed']}. Semiprimes per cell: {payload['n_per_cell']}. "
        f"Random-null repeats: {payload['null_repeats']}. Ratio cap: {payload['ratio_cap']}. "
        "The benchmark cells are factor-size bands, not direct N bands.",
        bold=True,
    )
    para(doc, "C.1 Corridor sets", style="Heading 2")
    add_table(
        doc,
        ["den_max", "corridors", "ad range", "K_SB range"],
        [
            [
                row["den_max"],
                row["corridors"],
                f"{row['ad_min']}..{row['ad_max']}",
                f"{float(row['K_SB_min']):.6f}..{float(row['K_SB_max']):.6f}",
            ]
            for row in payload["corridor_summary"]
        ],
        [1.1, 1.3, 1.6, 2.5],
        font_size=8.5,
    )

    para(doc, "C.2 Test A - corridor scan factorization", style="Heading 2")
    para(doc, "Corridors are ordered by ad descending, equivalent to P_SB descending.")
    add_table(
        doc,
        ["factor band", "gap", "solved", "corr med", "Fermat med", "timeouts"],
        [
            [
                row["band"],
                row["gap"],
                f"{row['solved']}/{row['total']}",
                fmt(row["corridor_trials_median"]),
                fmt(row["fermat_trials_median"]),
                row["fermat_timeouts"],
            ]
            for row in payload["test_a"]
        ],
        [1.75, 0.75, 0.75, 0.85, 0.95, 0.75],
        font_size=8.0,
    )

    para(doc, "C.3 Test B - ordering value", style="Heading 2")
    para(
        doc,
        "Scores are mean rank positions of a best corridor. Lower is better. The null "
        "column is the repeated deterministic random-order mean with a 95 percent interval.",
    )
    for band in ["factors_1e6_1e7", "factors_1e9_1e10", "factors_1e12_1e13"]:
        if band == "factors_1e12_1e13":
            doc.add_page_break()
        para(doc, f"Factor band: {band.replace('factors_', '')}", style="Heading 3")
        test_b_rows = []
        for row in payload["test_b"]:
            if row["band"] != band:
                continue
            test_b_rows.append(
                [
                    row["gap"],
                    row["den_max"],
                    f"{row['null_mean']:.1f} [{row['null_ci_low']:.1f}, {row['null_ci_high']:.1f}]",
                    f"{row['ad_desc_P_SB']:.1f}",
                    f"{row['K_SB']:.1f}",
                    f"{row['depth_asc']:.1f}",
                    f"{row['depth_desc']:.1f}",
                ]
            )
        add_table(
            doc,
            ["gap", "den", "null mean [95%]", "ad/P_SB", "K_SB", "depth asc", "depth desc"],
            test_b_rows,
            [0.8, 0.45, 1.75, 0.75, 0.65, 0.9, 0.95],
            font_size=7.8,
        )

    para(doc, "C.4 Interpretation", style="Heading 2")
    para(
        doc,
        "The deterministic pass preserves the v0.1.1 conclusion: the corridor-curvature "
        "layer has no demonstrated factorization value. P_SB remains only a monotone "
        "transform of ad, and K_SB remains a fixed corridor ordering independent of N. "
        "Any isolated ordering win against the null is a benchmark signal to explain, "
        "not proof strength.",
    )


def add_references(doc: Document) -> None:
    para(doc, "References", style="Heading 1")
    refs = [
        "[1] Clay Mathematics Institute. Riemann Hypothesis. https://www.claymath.org/millennium/riemann-hypothesis/",
        "[2] Bombieri, Enrico. Problems of the Millennium: The Riemann Hypothesis. Clay Mathematics Institute, 2000.",
        "[3] NIST Digital Library of Mathematical Functions. Chapter 25, Zeta and Related Functions. https://dlmf.nist.gov/25",
        "[4] Hardy, G. H., and E. M. Wright. An Introduction to the Theory of Numbers. 6th ed., Oxford University Press, 2008.",
        "[5] Graham, R. L., D. E. Knuth, and O. Patashnik. Concrete Mathematics. 2nd ed., Addison-Wesley, 1994.",
        "[6] Edwards, H. M. Riemann's Zeta Function. Academic Press, 1974; Dover reprint, 2001.",
        "[7] Titchmarsh, E. C. The Theory of the Riemann Zeta-Function. 2nd ed., Oxford University Press, 1986.",
        "[8] Iwaniec, H., and Kowalski, E. Analytic Number Theory. AMS Colloquium Publications 53, 2004.",
        "[9] Weil, A. Sur les formules explicites de la theorie des nombres premiers. 1952.",
        "[10] Li, X.-J. The positivity of a sequence of numbers and the Riemann hypothesis. Journal of Number Theory 65 (1997), 325-333.",
        "[11] Bombieri, E., and Lagarias, J. C. Complements to Li's criterion for the Riemann hypothesis. Journal of Number Theory 77 (1999), 274-287.",
        "[12] Littlewood, J. E. Sur la distribution des nombres premiers. Comptes Rendus 158 (1914), 1869-1872.",
        "[13] Suzuki, M. Aspects of the screw function corresponding to the Riemann zeta-function. arXiv:2206.03682.",
    ]
    for ref in refs:
        p = para(doc, ref)
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.first_line_indent = Inches(-0.25)

    para(doc, "Provenance Register (Non-Load-Bearing)", style="Heading 2")
    para(
        doc,
        "Project materials from the Aeonic Living Codex, Aeonic Core Scrolls, Aeonic "
        "Field Infrastructure Scrolls, The Crystal Codex, The Golden Apple, and Grant "
        "prime/conic materials remain provenance only. No mathematical claim in the "
        "load-bearing sections rests on them as authority.",
    )


def main() -> None:
    payload = load_results()
    doc = Document()
    configure_document(doc)
    add_title(doc)
    add_boundary(doc)
    add_revision_note(doc)
    add_abstract(doc)
    add_contents(doc)
    doc.add_page_break()
    add_core_sections(doc)
    doc.add_page_break()
    add_appendix_a(doc)
    add_appendix_b(doc)
    add_appendix_c(doc, payload)
    add_references(doc)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
