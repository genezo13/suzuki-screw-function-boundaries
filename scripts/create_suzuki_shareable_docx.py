#!/usr/bin/env python3
"""Create a polished, shareable DOCX for the Suzuki/RH numerical note."""

from __future__ import annotations

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manuscripts" / "current" / "Suzuki_RH_Numerical_Experiments_Shareable.docx"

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
    for row in table.rows:
        for idx, cell in enumerate(row.cells):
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
        r1 = p1.add_run(value)
        set_run_font(r1, color=INK)
    return table


def add_data_table(doc, headers, rows, widths_dxa, header_fill=FILL_BLUE, numeric_cols=None):
    numeric_cols = set(numeric_cols or [])
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    set_table_geometry(table, widths_dxa)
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
    return table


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
    header.text = "Reproducibility-Gated RH Numerical Note"
    header.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_run_font(header.runs[0], size=9, color=MUTED)

    footer = section.footer.paragraphs[0]
    footer.text = "Alberto Farinez | Suzuki screw-function numerical experiments | June 2026"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(footer.runs[0], size=9, color=MUTED)
    return doc


def main():
    suzuki = load_json("suzuki_validation.json")
    dcc = load_json("d_cc_decomposition.json")
    positivity = load_json("positivity_exploration.json")

    doc = setup_document()

    add_para(doc, "SCIENTIFIC NOTE", size=10, color=MUTED, bold=True, after=4)
    title = add_para(
        doc,
        "Numerical Experiments with Suzuki Screw-Function Criteria for the Riemann Hypothesis",
        size=22,
        color=INK,
        bold=True,
        after=4,
    )
    paragraph_border_bottom(title, color="2E74B5", size="14", space="6")
    add_para(
        doc,
        "Reproducibility-gated research brief for public sharing; no proof claim.",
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
            ("Scope", "First 90 non-trivial zeta-zero ordinates; finite numerical tests only"),
            ("Primary anchor", "Masatoshi Suzuki, Journal of the London Mathematical Society 108 (2023), 1448-1487"),
            ("Status", "Numerical exploration consistent with known RH-equivalent criteria; not a proof"),
        ],
    )

    add_callout(
        doc,
        "Verdict",
        "The Suzuki reference checks out and the computational layer is worth developing. "
        "The manuscript should be positioned as a reproducible experimental note, because the current evidence "
        "does not prove positivity for the full admissible test class.",
    )

    doc.add_heading("Abstract", level=1)
    add_para(
        doc,
        "This note reports reproducible numerical experiments around RH-equivalent criteria associated with "
        "Suzuki's screw-function framework. The current implementation confirms positivity of the first fifteen "
        "finite Li-coefficient estimates, gives one selected Weil explicit-formula check at 0.07% relative error, "
        "records one restricted Suzuki-kernel positivity run with zero violations, and diagnoses finite-difference "
        "screw-function derivative spikes near zeta-zero locations. These are useful consistency checks, not a "
        "solution of the Riemann Hypothesis.",
    )

    doc.add_heading("Veracity Review", level=1)
    add_data_table(
        doc,
        ["Claim Area", "Assessment", "Required Public Wording"],
        [
            ("Suzuki reference", "Verified", "Published JLMS paper; cite DOI 10.1112/jlms.12785 and arXiv:2206.03682."),
            ("Li coefficients", "Supported for finite run", "Positive for n=1..15 using 90 zeros; not Li's all-n theorem."),
            ("Weil identity", "Partially supported", "One selected Gaussian lambda=1 check matches to 0.07%; other tests need audit."),
            ("Kernel positivity", "Restricted support", "One scripted family has 0/100 violations; broader exploratory tests contain negatives."),
            ("Screw monotonicity", "Diagnostic only", "Finite-difference spikes are consistent with artifacts but not a proof of monotonicity."),
        ],
        [1900, 2100, 5360],
    )

    doc.add_heading("Mathematical Frame", level=1)
    add_para(
        doc,
        "Suzuki introduces a screw function corresponding to the Riemann zeta-function and proves several "
        "conditions equivalent to RH, including an analog of Weil positivity or Li's criterion. The present "
        "project uses that work as a literature-anchored positivity route: numerical agreement can motivate "
        "the bridge, but only a full positivity proof or exact Weil-form identity would create a serious RH route.",
    )
    add_para(
        doc,
        "The practical proof gate is therefore narrow: formalize the admissible test class, align the kernel "
        "normalization term by term with the Weil form, and prove non-negativity on the full class.",
    )

    doc.add_heading("Numerical Results", level=1)
    doc.add_heading("Li Coefficients", level=2)
    li_rows = [
        (n, f"{v:.8f}")
        for n, v in suzuki["li_coefficients"]["li_coefficients"].items()
    ]
    add_data_table(doc, ["n", "lambda_n"], li_rows, [1200, 2200], numeric_cols={0, 1})
    add_para(
        doc,
        "All fifteen finite estimates are positive, with minimum "
        f"{suzuki['li_coefficients']['min_li']:.8f}. This is consistent with RH but not a proof.",
        size=10.5,
        color=MUTED,
    )

    doc.add_heading("Weil Explicit-Formula Checks", level=2)
    rows = []
    for item in dcc:
        status = "selected pass" if item["rel_error_percent"] < 0.1 else "needs audit"
        rows.append(
            (
                item["name"],
                f"{item['left_total']:.6g}",
                f"{item['right_total']:.6g}",
                f"{item['rel_error_percent']:.3f}%",
                status,
            )
        )
    add_data_table(
        doc,
        ["Test", "Left", "Right", "Rel. Error", "Status"],
        rows,
        [2100, 1500, 1500, 1500, 2760],
        numeric_cols={1, 2, 3},
    )
    add_callout(
        doc,
        "Interpretation",
        "The Gaussian lambda=1 case is the strongest current result. The other rows show why the manuscript "
        "must not claim general validation under the present truncation and normalization scheme.",
        fill=FILL_WARN,
    )

    doc.add_heading("Kernel and Monotonicity Diagnostics", level=2)
    add_data_table(
        doc,
        ["Diagnostic", "Observed Result", "Public Interpretation"],
        [
            (
                "Restricted random combinations",
                f"0/100 negative; min Q = {suzuki['random_combinations']['min_Q']:.2e}",
                "Useful finite consistency check inside one scripted family.",
            ),
            (
                "Broader positivity exploration",
                f"{positivity['random_combinations']['num_negative']}/{positivity['random_combinations']['total_trials']} negative random trials",
                "Shows the admissible test class and kernel normalization need audit.",
            ),
            (
                "Finite-difference Psi derivative",
                f"{suzuki['screw_derivative']['negative_derivative_count']} negative grid values; min {suzuki['screw_derivative']['min_derivative']:.4f}",
                "Diagnostic only; theoretical monotonicity must come from Suzuki's framework.",
            ),
        ],
        [2100, 2700, 4560],
    )

    doc.add_heading("Proof Obligations", level=1)
    for text in [
        "Replace sampled positivity with a theorem on the full admissible test class.",
        "Verify the Fourier-side vanishing condition for every proposed test family without code-level overrides.",
        "Upgrade the Weil-form check from one selected matching case to a term-by-term identity with controlled truncation error.",
        "Keep all public language below the level of proof until those gates pass.",
    ]:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.167
        r = p.add_run(text)
        set_run_font(r, size=11, color=INK)

    doc.add_heading("Publication Readiness", level=1)
    add_para(
        doc,
        "Best first destination: arXiv as a cautious preprint after the corrected title, bibliography, and "
        "claim language are in place. Best journal target after strengthening: Experimental Mathematics. "
        "Mathematics of Computation and Journal of Number Theory are higher bars unless the paper adds certified "
        "error bounds, substantially deeper computation, or a new theorem.",
    )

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
