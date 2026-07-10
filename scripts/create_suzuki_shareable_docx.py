#!/usr/bin/env python3
"""Create a polished DOCX for the Suzuki screw-function boundary manuscript."""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manuscripts" / "current" / "Farinez_Suzuki_kernel_positivity_boundaries_2026-06-15.docx"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
INK = RGBColor(20, 31, 45)
MUTED = RGBColor(89, 99, 110)
FILL_LIGHT = "F2F4F7"
FILL_BLUE = "E8EEF5"
FILL_CALLOUT = "F4F6F9"
FILL_WARN = "FFF6D8"
BORDER = "D0D7DE"


def load_json(name: str):
    with (ROOT / "results" / name).open("r", encoding="utf-8") as f:
        return json.load(f)


def set_run_font(run, size=None, color=None, bold=None, italic=None, name="Calibri"):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_hyperlink(paragraph, text, url, size=11, color_hex="2E74B5"):
    part = paragraph.part
    r_id = part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)
    new_run = OxmlElement("w:r")
    r_pr = OxmlElement("w:rPr")

    r_style = OxmlElement("w:rStyle")
    r_style.set(qn("w:val"), "Hyperlink")
    r_pr.append(r_style)

    color_node = OxmlElement("w:color")
    color_node.set(qn("w:val"), color_hex)
    r_pr.append(color_node)

    underline = OxmlElement("w:u")
    underline.set(qn("w:val"), "single")
    r_pr.append(underline)

    size_node = OxmlElement("w:sz")
    size_node.set(qn("w:val"), str(int(size * 2)))
    r_pr.append(size_node)

    font_node = OxmlElement("w:rFonts")
    font_node.set(qn("w:ascii"), "Calibri")
    font_node.set(qn("w:hAnsi"), "Calibri")
    r_pr.append(font_node)

    new_run.append(r_pr)
    text_node = OxmlElement("w:t")
    text_node.text = text
    new_run.append(text_node)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_cell_width(cell, width_dxa):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.find(qn("w:tcW"))
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(width_dxa))
    tc_w.set(qn("w:type"), "dxa")


def set_table_geometry(table, widths_dxa):
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    table.autofit = False
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    tbl_layout = tbl_pr.find(qn("w:tblLayout"))
    if tbl_layout is None:
        tbl_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn("w:type"), "fixed")
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(sum(widths_dxa)))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_ind = tbl_pr.find(qn("w:tblInd"))
    if tbl_ind is None:
        tbl_ind = OxmlElement("w:tblInd")
        tbl_pr.append(tbl_ind)
    tbl_ind.set(qn("w:w"), "120")
    tbl_ind.set(qn("w:type"), "dxa")
    grid = tbl.tblGrid
    for child in list(grid):
        grid.remove(child)
    for width in widths_dxa:
        col = OxmlElement("w:gridCol")
        col.set(qn("w:w"), str(width))
        grid.append(col)
    for idx, width in enumerate(widths_dxa):
        table.columns[idx].width = Inches(width / 1440)
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            cell.width = Inches(widths_dxa[idx] / 1440)
            set_cell_width(cell, widths_dxa[idx])
            set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER


def set_table_borders(table, color=BORDER):
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.find(qn("w:tblBorders"))
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        node = borders.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), "6")
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)


def paragraph_border_bottom(paragraph, color="2E74B5", size="12", space="4"):
    p_pr = paragraph._p.get_or_add_pPr()
    p_bdr = p_pr.find(qn("w:pBdr"))
    if p_bdr is None:
        p_bdr = OxmlElement("w:pBdr")
        p_pr.append(p_bdr)
    bottom = p_bdr.find(qn("w:bottom"))
    if bottom is None:
        bottom = OxmlElement("w:bottom")
        p_bdr.append(bottom)
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), space)
    bottom.set(qn("w:color"), color)


def add_para(doc, text="", style=None, size=11, color=INK, bold=False, italic=False, after=6, before=0):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.10
    if text:
        r = p.add_run(text)
        set_run_font(r, size=size, color=color, bold=bold, italic=italic)
    return p


def add_key_value(doc, rows):
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    set_table_geometry(table, [1500, 7680])
    set_table_borders(table)
    for label, value in rows:
        cells = table.add_row().cells
        set_cell_shading(cells[0], FILL_LIGHT)
        p0 = cells[0].paragraphs[0]
        p0.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(label)
        set_run_font(r0, bold=True, color=DARK_BLUE)
        p1 = cells[1].paragraphs[0]
        p1.paragraph_format.space_after = Pt(0)
        if isinstance(value, str) and value.startswith("https://"):
            add_hyperlink(p1, value, value, size=11)
        else:
            r1 = p1.add_run(value)
            set_run_font(r1, color=INK)
    return table


def add_data_table(doc, headers, rows, widths_dxa, header_fill=FILL_BLUE, numeric_cols=None):
    numeric_cols = set(numeric_cols or [])
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_borders(table)
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_shading(cell, header_fill)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(header)
        set_run_font(r, size=9.5, color=DARK_BLUE, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if i in numeric_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(value))
            set_run_font(r, size=9.5, color=INK)
    set_table_geometry(table, widths_dxa)
    return table


def fmt_result(value):
    return f"{float(value):.6g}"


def add_callout(doc, label, body, fill=FILL_CALLOUT):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    set_table_geometry(table, [9360])
    set_table_borders(table, color="D8DEE8")
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)
    cell = table.cell(0, 0)
    set_cell_shading(cell, fill)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.keep_together = True
    r = p.add_run(label)
    set_run_font(r, size=10.5, color=DARK_BLUE, bold=True)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    p2.paragraph_format.line_spacing = 1.10
    p2.paragraph_format.keep_together = True
    r2 = p2.add_run(body)
    set_run_font(r2, size=10.5, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def setup_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.492)
    section.footer_distance = Inches(0.492)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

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
        style.paragraph_format.keep_with_next = True

    header = section.header.paragraphs[0]
    header.text = "Kernel Positivity and Admissibility in Suzuki's Framework"
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_run_font(header.runs[0], size=9, color=MUTED)

    footer = section.footer.paragraphs[0]
    footer.text = "Alberto Farinez | reproducible boundary-mapping manuscript | June 15, 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(footer.runs[0], size=9, color=MUTED)
    return doc


def main():
    # The June 15 builder encoded kernel claims that were invalidated in v0.4.
    # Preserve its formatting helpers, but route all manuscript generation to
    # the corrected exact-screw-function manuscript.
    from create_suzuki_v04_docx import main as create_v04

    return create_v04()

    suzuki = load_json("suzuki_validation.json")
    normalization = load_json("weil_normalization_verification.json")
    odlyzko = load_json("weil_odlyzko_100k_sweep.json")
    positivity = load_json("positivity_exploration.json")
    display_rows = [row for row in normalization["results"] if row["display_in_paper"]]
    coefficient_rows = [
        row for row in normalization["results"]
        if row["s"] in {1.0, 1.5, 2.0}
    ]

    doc = setup_document()

    title = add_para(
        doc,
        "Empirical Boundaries of Kernel Positivity and Test-Function Admissibility in Suzuki's Screw-Function Framework",
        size=19,
        color=INK,
        bold=True,
        after=4,
    )
    paragraph_border_bottom(title, color="2E74B5", size="14", space="6")
    add_para(
        doc,
        "A reproducibility-gated boundary-mapping manuscript. Weil normalization is verified on an admissible test class; the current kernel route fails broadly under exploratory tests. No RH proof claim.",
        size=12,
        color=MUTED,
        italic=True,
        after=12,
    )
    add_key_value(
        doc,
        [
            ("Author", "Alberto Farinez"),
            ("Date", "June 15, 2026"),
            ("Repository", "https://github.com/genezo13/suzuki-screw-function-boundaries"),
            ("Primary fixture", "data/fixtures/zeta_zeros_90.csv; gamma_1=14.134725141734693790457251983562, gamma_90=219.06759634902137898567725659044"),
            ("Scale audit", "data/fixtures/odlyzko_zeros_100k.txt.gz; first 100,000 ordinates; source accuracy about 3e-9"),
            ("Primary anchor", "Masatoshi Suzuki, Journal of the London Mathematical Society 108 (2023), 1448-1487"),
            ("Status", "Weil normalization verified on admissible Gaussians; kernel positivity fails broadly in exploratory tests"),
        ],
    )

    add_callout(
        doc,
        "Positioning",
        "This manuscript is anchored to Suzuki's peer-reviewed screw-function framework and makes no RH proof claim. "
        "Its explicit-formula component is positive and reproducible on admissible Gaussian test functions. Its "
        "main negative finding is empirical: the current kernel normalization is nonnegative in one narrow scripted "
        "family but fails broadly under exploratory tests. The paper therefore maps a practical boundary of the "
        "current computational route rather than presenting an RH bridge.",
    )

    doc.add_heading("Abstract", level=1)
    add_para(
        doc,
        "We present reproducible numerical experiments on explicit-formula normalization and kernel positivity "
        "conditions within Suzuki's screw-function framework for the Riemann zeta-function. The Weil explicit-formula "
        "target is verified on admissible, entire Gaussian test functions, with balanced relative residuals below "
        "1e-30 on the high-precision rows s=2,5,8,12. A larger Odlyzko first-100,000-zero fixture is added as a "
        "truncation and scaling audit; because that public table is advertised as accurate to about 3e-9, it is "
        "not used as a 1e-28 precision certificate. The main negative finding is empirical: kernel positivity holds "
        "in one narrow scripted family but fails broadly in exploratory tests, including 162/200 negative random "
        "trials and a discretized operator with many negative eigenvalues. No RH proof is claimed.",
    )

    doc.add_heading("Mathematical Frame", level=1)
    add_para(
        doc,
        "Suzuki introduces a screw function corresponding to the Riemann zeta-function and proves several "
        "conditions equivalent to RH, including an analog of Weil positivity or Li's criterion. The present "
        "project uses that work as a literature-anchored positivity route while treating numerical agreement as "
        "diagnostic only. Only a full positivity theorem or exact Weil-form identity could create a serious RH route.",
    )
    add_para(
        doc,
        "The practical split is now clear: the Weil explicit-formula normalization has a checked target on "
        "admissible test functions, while the current kernel search maps a negative boundary under broader exploration.",
    )

    doc.add_heading("Numerical Results", level=1)
    doc.add_heading("Weil Explicit Formula: Verified Normalization", level=2)
    add_callout(
        doc,
        "Convention",
        "g(u) = (1 / 2*pi) int h(r) exp(-i*u*r) dr. For Gaussian h_s(r)=exp(-r^2/(2s^2)), "
        "the true transform is g_s(u)=s/sqrt(2*pi) exp(-s^2 u^2/2), and the prime coefficient is 2.",
    )
    for row in display_rows:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.10
        r = p.add_run(
            f"s={row['s']:.0f}: zero={fmt_result(row['zero_side'])}; "
            f"pole+arch={fmt_result(row['pole_plus_arch'])}; "
            f"prime={fmt_result(row['prime_with_coefficient_2'])}; "
            f"bal. rel. residual={fmt_result(row['balanced_rel_error'])}"
        )
        set_run_font(r, size=10.5, color=INK)
    add_para(
        doc,
        "Prime coefficient pin: s=1.0, s=1.5, and s=2.0 all infer coefficient 2.0.",
        size=10.5,
        color=INK,
        bold=True,
    )
    add_para(
        doc,
        "Balanced relative residual means |zero - (pole + arch - prime)| divided by "
        "max(|zero|, |pole + arch|, |prime|, 1). The widest row is limited by 90-zero "
        "truncation; the narrower rows verify the normalization to high precision.",
        size=10.5,
        color=MUTED,
    )

    doc.add_heading("Odlyzko 100k-Zero Scale Audit", level=2)
    odlyzko_rows = [
        (
            f"{row['s']:.0f}",
            row["zero_side"],
            row["pole_plus_arch"],
            row["balanced_rel_error"],
        )
        for row in odlyzko["results"]
    ]
    add_data_table(
        doc,
        ["s", "zero side", "pole + arch", "balanced rel. residual"],
        odlyzko_rows,
        [900, 3000, 3000, 2460],
        numeric_cols={0, 1, 2, 3},
    )
    add_para(
        doc,
        "This larger fixture removes the first-90-zero truncation bottleneck for wide Gaussians, but it is "
        "a scale audit rather than a high-precision certificate because Odlyzko's public first-100,000-zero "
        "table is advertised as accurate only to about 3e-9.",
        size=10.5,
        color=MUTED,
    )

    doc.add_heading("Admissibility", level=2)
    add_data_table(
        doc,
        ["Family", "Status", "Reason"],
        [
            ("Gaussian", "Admissible", "Entire, even, suitably decaying in horizontal strips."),
            ("Two-sided exponential", "Inadmissible", "Not analytic at r=0; h(i/2) is not defined by the needed contour shift."),
            ("Triangular", "Inadmissible", "Nonzero compact support is incompatible with analyticity."),
        ],
        [2100, 1800, 5460],
    )
    add_callout(
        doc,
        "Legacy rows",
        "The earlier exponential and triangular failures are preserved in results/legacy_invalid_weil_rows.json, "
        "but they are now classified as invalid inputs rather than current failures of the repaired formula.",
        fill=FILL_WARN,
    )

    doc.add_heading("Empirical Boundaries of Kernel Positivity", level=2)
    add_data_table(
        doc,
        ["Diagnostic", "Observed Result", "Public Interpretation"],
        [
            (
                "Restricted random combinations",
                f"0/100 negative; min Q = {suzuki['random_combinations']['min_Q']:.2e}",
                "Consistent with non-negativity at floating-point precision in one narrow scripted family.",
            ),
            (
                "Broader positivity exploration",
                f"{positivity['random_combinations']['num_negative']}/{positivity['random_combinations']['total_trials']} negative random trials",
                f"Minimum Q = {positivity['random_combinations']['min_Q']:.6g}; the current kernel route is not validated.",
            ),
            (
                "Discretized operator spectrum",
                f"min eigenvalue = {positivity['eigenvalues']['min_eig']:.6g}; {positivity['eigenvalues']['num_negative']} negative eigenvalues",
                "Broad discretized exploration is incompatible with a robust positive-definite kernel.",
            ),
            (
                "Finite-difference Psi derivative",
                f"{suzuki['screw_derivative']['negative_derivative_count']} negative grid values; min = -10*pi",
                "Phase-unwrapping/grid clue only; theoretical monotonicity must come from Suzuki's framework.",
            ),
        ],
        [2100, 2700, 4560],
    )

    doc.add_heading("Li Coefficients: Sanity Check", level=2)
    li_pairs = sorted(
        (int(n), float(v))
        for n, v in suzuki["li_coefficients"]["li_coefficients"].items()
    )
    li_rows = []
    for i in range(5):
        row = []
        for n, value in (li_pairs[i], li_pairs[i + 5], li_pairs[i + 10]):
            row.extend([n, f"{value:.8f}"])
        li_rows.append(tuple(row))
    add_data_table(
        doc,
        ["n", "lambda_n", "n", "lambda_n", "n", "lambda_n"],
        li_rows,
        [760, 1780, 760, 1780, 760, 1780],
        numeric_cols={0, 1, 2, 3, 4, 5},
    )
    add_para(
        doc,
        "All fifteen finite estimates are positive, with minimum "
        f"{suzuki['li_coefficients']['min_li']:.8f}. This is expected and should be treated as a pipeline sanity check.",
        size=10.5,
        color=MUTED,
    )

    doc.add_page_break()
    doc.add_heading("Proof Obligations", level=1)
    for text in [
        "Extend explicit-formula tests only within admissible analytic families.",
        "Prove or reject kernel positivity on the correctly specified admissible space; the 162/200 exploratory failure rate is the baseline obstruction.",
        "Complete the symbolic zero-coupling reduction to the verified Weil target.",
        "Keep Li coefficients as a sanity check, not the headline result.",
        "Do not upgrade any RH-equivalent criterion into an RH proof.",
    ]:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.167
        r = p.add_run(text)
        set_run_font(r, size=11, color=INK)

    doc.add_heading("References", level=1)
    refs = [
        "Suzuki, M. Aspects of the screw function corresponding to the Riemann zeta-function. Journal of the London Mathematical Society 108, no. 4 (2023): 1448-1487. doi:10.1112/jlms.12785; arXiv:2206.03682.",
        "Li, X.-J. The Positivity of a Sequence of Numbers and the Riemann Hypothesis. Journal of Number Theory 65, no. 2 (1997): 325-333. doi:10.1006/jnth.1997.2137.",
        "Bombieri, E., and Lagarias, J. C. Complements to Li's Criterion for the Riemann Hypothesis. Journal of Number Theory 77, no. 2 (1999): 274-287. doi:10.1006/jnth.1999.2392.",
        "Weil, A. Sur les 'formules explicites' de la theorie des nombres premiers. Comm. Sem. Math. Univ. Lund [Medd. Lunds Univ. Mat. Sem.] Tome Supplementaire (1952): 252-265.",
        "Odlyzko, A. M. On the distribution of spacings between zeros of the zeta function. Mathematics of Computation 48, no. 177 (1987): 273-308. See also Odlyzko's online tables of zeros of the Riemann zeta function.",
        "Gourdon, X. The 10^13 first zeros of the Riemann Zeta function, and zeros computation at very large height. Unpublished manuscript, 2004.",
    ]
    for ref in refs:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(1)
        p.paragraph_format.line_spacing = 1.0
        r = p.add_run(ref)
        set_run_font(r, size=9, color=INK)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
