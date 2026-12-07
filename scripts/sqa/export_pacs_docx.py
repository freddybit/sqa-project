#!/usr/bin/env python3
"""Exportador DOCX Editorial del PACS Final v2.0 (IEEE Std 730-2014) — Equipo 11 SQA.

Lee `docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md` (fuente única de verdad)
y genera `docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.docx` maquetado con
`python-docx` para importación limpia en Word y Google Docs dentro de <= 30 páginas.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor


REPO_ROOT = Path(__file__).resolve().parents[2]
MD_PATH = REPO_ROOT / "docs" / "sqa" / "PACS_Final_Sistema_Kalamo_Equipo11.md"
DOCX_PATH = REPO_ROOT / "docs" / "sqa" / "PACS_Final_Sistema_Kalamo_Equipo11.docx"

NAVY_HEX = "0F2A4A"
BLUE_HEX = "1D4ED8"
DARK_BLUE_HEX = "1E3A8A"
SLATE_HEX = "1E293B"
MUTED_HEX = "475569"
FOOTER_HEX = "64748B"
BG_LIGHT_HEX = "F1F5F9"
BG_ALT_HEX = "F8FAFC"
BORDER_HEX = "CBD5E1"
RED_HEX = "991B1B"
GREEN_HEX = "166534"

COLOR_NAVY = RGBColor(0x0F, 0x2A, 0x4A)
COLOR_BLUE = RGBColor(0x1D, 0x4E, 0xD8)
COLOR_DARK_BLUE = RGBColor(0x1E, 0x3A, 0x8A)
COLOR_SLATE = RGBColor(0x1E, 0x29, 0x3B)
COLOR_MUTED = RGBColor(0x47, 0x55, 0x69)
COLOR_FOOTER = RGBColor(0x64, 0x74, 0x8B)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_RED = RGBColor(0x99, 0x1B, 0x1B)
COLOR_GREEN = RGBColor(0x16, 0x65, 0x34)

FORBIDDEN_CI = re.compile(
    r"<Project Name>|<Nombre del Sistema>|\bequipo\s*7\b|\bProfesora\b|\bPostman\b|\bCypress\b|\bSelenium\b",
    re.IGNORECASE,
)
FORBIDDEN_CS = re.compile(r"\bTODO\b|\bTBD\b|\bXXX\b")


def set_cell_shading(cell, hex_color: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top: int = 24, bottom: int = 24, left: int = 50, right: int = 50) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f"</w:tcMar>"
    )
    tcPr.append(tcMar)


def set_table_borders(table, border_hex: str = BORDER_HEX) -> None:
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'<w:left w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f'<w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_hex}"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def set_paragraph_shading_and_borders(
    paragraph,
    fill_hex: Optional[str] = None,
    left_hex: Optional[str] = None,
    left_sz: int = 18,
    bottom_hex: Optional[str] = None,
    bottom_sz: int = 12,
    top_hex: Optional[str] = None,
    top_sz: int = 4,
    right_hex: Optional[str] = None,
    right_sz: int = 4,
) -> None:
    pPr = paragraph._p.get_or_add_pPr()
    if fill_hex:
        for old in pPr.findall(qn("w:shd")):
            pPr.remove(old)
        pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

    b_parts: List[str] = []
    if top_hex:
        b_parts.append(f'<w:top w:val="single" w:sz="{top_sz}" w:space="3" w:color="{top_hex}"/>')
    if left_hex:
        b_parts.append(f'<w:left w:val="single" w:sz="{left_sz}" w:space="6" w:color="{left_hex}"/>')
    if bottom_hex:
        b_parts.append(f'<w:bottom w:val="single" w:sz="{bottom_sz}" w:space="3" w:color="{bottom_hex}"/>')
    if right_hex:
        b_parts.append(f'<w:right w:val="single" w:sz="{right_sz}" w:space="4" w:color="{right_hex}"/>')
    if b_parts:
        for old in pPr.findall(qn("w:pBdr")):
            pPr.remove(old)
        pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}>{"".join(b_parts)}</w:pBdr>'))


def add_field(paragraph, field_name: str, font_size_pt: float, color: RGBColor) -> None:
    def _mk_run(xml_str: str):
        r = OxmlElement("w:r")
        rPr = OxmlElement("w:rPr")
        rFonts = OxmlElement("w:rFonts")
        rFonts.set(qn("w:ascii"), "Arial")
        rFonts.set(qn("w:hAnsi"), "Arial")
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), str(int(font_size_pt * 2)))
        col = OxmlElement("w:color")
        col.set(qn("w:val"), str(color))
        rPr.append(rFonts)
        rPr.append(sz)
        rPr.append(col)
        r.append(rPr)
        r.append(parse_xml(xml_str))
        return r

    paragraph._p.append(_mk_run(f'<w:fldChar {nsdecls("w")} w:fldCharType="begin"/>'))
    paragraph._p.append(_mk_run(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {field_name} </w:instrText>'))
    paragraph._p.append(_mk_run(f'<w:fldChar {nsdecls("w")} w:fldCharType="separate"/>'))
    r_txt = _mk_run(f'<w:t {nsdecls("w")}>1</w:t>')
    paragraph._p.append(r_txt)
    paragraph._p.append(_mk_run(f'<w:fldChar {nsdecls("w")} w:fldCharType="end"/>'))


def add_styled_run(
    paragraph,
    text: str,
    *,
    font_name: str = "Arial",
    size_pt: float = 8.6,
    color: RGBColor = COLOR_SLATE,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
) -> None:
    if not text:
        return
    run = paragraph.add_run(text)
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    run.bold = bold
    run.italic = italic
    run.underline = underline


def add_hyperlink(
    paragraph,
    label: str,
    url: str,
    *,
    size_pt: float = 8.4,
    bold: bool = False,
) -> None:
    r_id = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    clean_label = re.sub(r"`([^`]+)`", r"\1", label)
    clean_label = re.sub(r"\*\*([^*]+)\*\*", r"\1", clean_label)
    clean_label = re.sub(r"\*([^*]+)\*", r"\1", clean_label)

    r = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Arial")
    rFonts.set(qn("w:hAnsi"), "Arial")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(sz)
    szCs = OxmlElement("w:szCs")
    szCs.set(qn("w:val"), str(int(size_pt * 2)))
    rPr.append(szCs)
    col = OxmlElement("w:color")
    col.set(qn("w:val"), BLUE_HEX)
    rPr.append(col)
    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)
    if bold:
        rPr.append(OxmlElement("w:b"))
    r.append(rPr)

    t = OxmlElement("w:t")
    t.set(qn("xml:space"), "preserve")
    t.text = clean_label
    r.append(t)
    hyperlink.append(r)
    paragraph._p.append(hyperlink)


INLINE_TOKEN_RE = re.compile(
    r"(\[[^\]]+\]\([^)]+\)|`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*|<br\s*/?>)",
    re.IGNORECASE,
)


def append_inline_markdown(
    paragraph,
    text: str,
    *,
    base_size_pt: float = 8.6,
    base_color: RGBColor = COLOR_SLATE,
    base_bold: bool = False,
    base_italic: bool = False,
) -> None:
    text = text.replace("\\|", "|").replace("\\*", "*")
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(text):
        if m.start() > pos:
            add_styled_run(
                paragraph,
                text[pos : m.start()],
                size_pt=base_size_pt,
                color=base_color,
                bold=base_bold,
                italic=base_italic,
            )
        tok = m.group(0)
        if tok.lower().startswith("<br"):
            paragraph.add_run("\n")
        elif tok.startswith("[") and "](" in tok and tok.endswith(")"):
            sep = tok.rfind("](")
            lbl = tok[1:sep]
            url = tok[sep + 2 : -1].strip()
            add_hyperlink(paragraph, lbl, url, size_pt=base_size_pt, bold=base_bold)
        elif tok.startswith("`") and tok.endswith("`"):
            code_txt = tok[1:-1]
            add_styled_run(
                paragraph,
                code_txt,
                font_name="Courier New",
                size_pt=max(6.8, base_size_pt - 0.6),
                color=COLOR_NAVY,
                bold=base_bold,
            )
        elif tok.startswith("**") and tok.endswith("**"):
            inner = tok[2:-2]
            if "`" in inner or "[" in inner:
                append_inline_markdown(
                    paragraph,
                    inner,
                    base_size_pt=base_size_pt,
                    base_color=base_color,
                    base_bold=True,
                    base_italic=base_italic,
                )
            else:
                add_styled_run(
                    paragraph,
                    inner,
                    size_pt=base_size_pt,
                    color=base_color,
                    bold=True,
                    italic=base_italic,
                )
        elif tok.startswith("*") and tok.endswith("*"):
            inner = tok[1:-1]
            if "`" in inner or "[" in inner:
                append_inline_markdown(
                    paragraph,
                    inner,
                    base_size_pt=base_size_pt,
                    base_color=base_color,
                    base_bold=base_bold,
                    base_italic=True,
                )
            else:
                add_styled_run(
                    paragraph,
                    inner,
                    size_pt=base_size_pt,
                    color=base_color,
                    bold=base_bold,
                    italic=True,
                )
        pos = m.end()
    if pos < len(text):
        add_styled_run(
            paragraph,
            text[pos:],
            size_pt=base_size_pt,
            color=base_color,
            bold=base_bold,
            italic=base_italic,
        )


def split_md_row(line: str) -> List[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    cells: List[str] = []
    cur: List[str] = []
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            cur.append("\\|")
            i += 2
        elif s[i] == "|":
            cells.append("".join(cur).strip())
            cur = []
            i += 1
        else:
            cur.append(s[i])
            i += 1
    cells.append("".join(cur).strip())
    return cells


def is_separator_row(line: str) -> bool:
    cells = split_md_row(line)
    if not cells:
        return False
    return all(bool(re.fullmatch(r":?-{1,}:?", c.replace(" ", ""))) for c in cells)


def strip_md_syntax(text: str) -> str:
    t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    t = re.sub(r"<br\s*/?>", " ", t, flags=re.IGNORECASE)
    t = t.replace("`", "").replace("**", "").replace("*", "")
    return t.strip()


def compute_col_widths(headers: List[str], rows: List[List[str]], total_width_dxa: int) -> List[int]:
    ncols = len(headers)
    if ncols == 2 and "Campo Normativo" in headers[0]:
        return [int(total_width_dxa * 0.27), total_width_dxa - int(total_width_dxa * 0.27)]

    max_lens: List[float] = []
    avg_lens: List[float] = []
    for c in range(ncols):
        col_texts = [strip_md_syntax(headers[c])] + [
            strip_md_syntax(r[c]) if c < len(r) else "" for r in rows
        ]
        lens = [max(len(x), 2) for x in col_texts]
        max_lens.append(min(max(lens), 90))
        avg_lens.append(sum(min(x, 65) for x in lens) / len(lens))

    scores: List[float] = []
    for c in range(ncols):
        hdr = strip_md_syntax(headers[c]).lower()
        score = 0.55 * avg_lens[c] + 0.45 * max_lens[c]
        if hdr in {"id", "ent.", "#", "código", "versión", "fecha", "tipo", "estado", "semáforo", "¿logrado?", "puntaje"}:
            score = min(score, 12.0)
        elif hdr in {"ejec.", "pass", "fail", "error", "aprobación", "cumplen / no"}:
            score = min(score, 10.5)
        scores.append(max(score, 5.5))

    min_col = max(560, int(total_width_dxa * 0.06))
    total_score = sum(scores)
    raw_widths = [max(min_col, int(total_width_dxa * (s / total_score))) for s in scores]
    diff = total_width_dxa - sum(raw_widths)
    if diff != 0:
        widest = max(range(ncols), key=lambda idx: raw_widths[idx])
        raw_widths[widest] += diff
    return raw_widths


def add_markdown_table(
    doc: Document,
    headers: List[str],
    alignments: List[str],
    rows: List[List[str]],
    *,
    usable_width_in: float,
    table_font_pt: float,
) -> None:
    ncols = len(headers)
    total_dxa = int(round(usable_width_in * 1440))
    col_widths_dxa = compute_col_widths(headers, rows, total_dxa)

    tbl = doc.add_table(rows=1 + len(rows), cols=ncols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)

    tblPr = tbl._tbl.tblPr
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>'))
    for old in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(old)
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))

    tblGrid = tbl._tbl.tblGrid
    for old in list(tblGrid):
        tblGrid.remove(old)
    for w_dxa in col_widths_dxa:
        tblGrid.append(parse_xml(f'<w:gridCol {nsdecls("w")} w:w="{w_dxa}"/>'))

    def _align_enum(al: str) -> WD_ALIGN_PARAGRAPH:
        if al == "center":
            return WD_ALIGN_PARAGRAPH.CENTER
        if al == "right":
            return WD_ALIGN_PARAGRAPH.RIGHT
        return WD_ALIGN_PARAGRAPH.LEFT

    # Header row
    hdr_row = tbl.rows[0]
    hdr_trPr = hdr_row._tr.get_or_add_trPr()
    hdr_trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    hdr_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for c_idx, h_text in enumerate(headers):
        cell = hdr_row.cells[c_idx]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        tcPr = cell._tc.get_or_add_tcPr()
        for old in tcPr.findall(qn("w:tcW")):
            tcPr.remove(old)
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_widths_dxa[c_idx]}" w:type="dxa"/>'))
        set_cell_shading(cell, NAVY_HEX)
        set_cell_margins(cell, top=28, bottom=28, left=48, right=48)
        p = cell.paragraphs[0]
        p.alignment = _align_enum(alignments[c_idx] if c_idx < len(alignments) else "left")
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.05
        append_inline_markdown(
            p,
            h_text,
            base_size_pt=table_font_pt,
            base_color=COLOR_WHITE,
            base_bold=True,
        )

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = tbl.rows[r_idx + 1]
        r_trPr = row._tr.get_or_add_trPr()
        r_trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = BG_ALT_HEX if r_idx % 2 == 1 else None

        for c_idx in range(ncols):
            cell = row.cells[c_idx]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            tcPr = cell._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old)
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{col_widths_dxa[c_idx]}" w:type="dxa"/>'))
            if bg:
                set_cell_shading(cell, bg)
            set_cell_margins(cell, top=22, bottom=22, left=46, right=46)
            p = cell.paragraphs[0]
            p.alignment = _align_enum(alignments[c_idx] if c_idx < len(alignments) else "left")
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05

            raw_val = row_data[c_idx] if c_idx < len(row_data) else ""
            plain = strip_md_syntax(raw_val)
            cell_color = COLOR_SLATE
            if plain in {"Rojo", "No"}:
                cell_color = COLOR_RED
            elif plain in {"Verde", "Sí"}:
                cell_color = COLOR_GREEN
            append_inline_markdown(
                p,
                raw_val,
                base_size_pt=table_font_pt,
                base_color=cell_color,
            )

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.line_spacing = 1.0


def add_image_with_caption(
    doc: Document,
    img_path: Path,
    caption_text: str,
    *,
    compact: bool = False,
) -> None:
    if not img_path.exists():
        raise FileNotFoundError(f"Imagen no encontrada: {img_path}")

    with Image.open(img_path) as im:
        w_px, h_px = im.size

    if "uml_procesos" in img_path.name:
        max_w, max_h = (6.2, 3.6) if compact else (6.5, 4.1)
    elif "uml_componentes" in img_path.name:
        max_w, max_h = (6.8, 3.4) if compact else (7.0, 3.85)
    elif "uml_secuencia" in img_path.name:
        max_w, max_h = (7.0, 2.7) if compact else (7.1, 3.05)
    else:
        max_w, max_h = (6.3, 2.35) if compact else (6.6, 2.75)

    scale = min(max_w / w_px, max_h / h_px)
    target_w = w_px * scale
    target_h = h_px * scale

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3)
    p_img.paragraph_format.space_after = Pt(1.5)
    p_img.paragraph_format.keep_with_next = True
    run = p_img.add_run()
    run.add_picture(str(img_path), width=Inches(target_w), height=Inches(target_h))

    if caption_text:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(4)
        append_inline_markdown(
            p_cap,
            caption_text,
            base_size_pt=7.3,
            base_color=COLOR_MUTED,
            base_italic=True,
        )


def parse_alignments(sep_line: str) -> List[str]:
    out: List[str] = []
    for c in split_md_row(sep_line):
        t = c.strip()
        if t.startswith(":") and t.endswith(":"):
            out.append("center")
        elif t.endswith(":"):
            out.append("right")
        else:
            out.append("left")
    return out


def build_docx(md_path: Path, out_path: Path, compact: bool = False) -> None:
    md_text = md_path.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Inches(8.5)
    sec.page_height = Inches(11.0)
    margin_in = 0.45 if compact else 0.52
    sec.top_margin = Inches(margin_in)
    sec.bottom_margin = Inches(margin_in)
    sec.left_margin = Inches(margin_in)
    sec.right_margin = Inches(margin_in)
    sec.header_distance = Inches(0.22)
    sec.footer_distance = Inches(0.22)
    usable_width_in = 8.5 - 2 * margin_in

    body_pt = 8.2 if compact else 8.7
    table_pt = 6.9 if compact else 7.25

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Arial"
    normal_style.font.size = Pt(body_pt)
    normal_style.font.color.rgb = COLOR_SLATE

    # Header & Footer
    hdr = sec.header
    p_hdr = hdr.paragraphs[0]
    p_hdr.paragraph_format.space_before = Pt(0)
    p_hdr.paragraph_format.space_after = Pt(2)
    p_hdr.paragraph_format.tab_stops.add_tab_stop(Inches(usable_width_in), WD_TAB_ALIGNMENT.RIGHT)
    set_paragraph_shading_and_borders(p_hdr, bottom_hex=BORDER_HEX, bottom_sz=4)
    add_styled_run(
        p_hdr,
        "UCAB 2026-2 · Aseguramiento de la Calidad del Software · Equipo 11\tPACS Final v2.0 (IEEE Std 730-2014) — Sistema Kálamo",
        size_pt=7.0,
        color=COLOR_FOOTER,
    )

    ftr = sec.footer
    p_ftr = ftr.paragraphs[0]
    p_ftr.paragraph_format.space_before = Pt(2)
    p_ftr.paragraph_format.space_after = Pt(0)
    p_ftr.paragraph_format.tab_stops.add_tab_stop(Inches(usable_width_in), WD_TAB_ALIGNMENT.RIGHT)
    set_paragraph_shading_and_borders(p_ftr, top_hex=BORDER_HEX, top_sz=4)
    add_styled_run(
        p_ftr,
        "Docente: Prof. Ernesto Suárez · SUT intacto (commit 39a059c)\tPágina ",
        size_pt=7.0,
        color=COLOR_FOOTER,
    )
    add_field(p_ftr, "PAGE", 7.0, COLOR_FOOTER)
    add_styled_run(p_ftr, " de ", size_pt=7.0, color=COLOR_FOOTER)
    add_field(p_ftr, "NUMPAGES", 7.0, COLOR_FOOTER)

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Horizontal rule -> subtle thin divider or spacing
        if stripped == "---":
            p_hr = doc.add_paragraph()
            p_hr.paragraph_format.space_before = Pt(2)
            p_hr.paragraph_format.space_after = Pt(3)
            p_hr.paragraph_format.line_spacing = 1.0
            set_paragraph_shading_and_borders(p_hr, bottom_hex=BORDER_HEX, bottom_sz=4)
            i += 1
            continue

        # Headings
        if stripped.startswith("# "):
            p = doc.add_heading(level=1)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4)
            set_paragraph_shading_and_borders(p, bottom_hex=NAVY_HEX, bottom_sz=12)
            append_inline_markdown(p, stripped[2:].strip(), base_size_pt=14.0, base_color=COLOR_NAVY, base_bold=True)
            i += 1
            continue

        if stripped.startswith("## "):
            p = doc.add_heading(level=2)
            p.paragraph_format.space_before = Pt(7 if compact else 8)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            set_paragraph_shading_and_borders(p, fill_hex=BG_LIGHT_HEX, left_hex=BLUE_HEX, left_sz=20)
            append_inline_markdown(p, stripped[3:].strip(), base_size_pt=10.5, base_color=COLOR_NAVY, base_bold=True)
            i += 1
            continue

        if stripped.startswith("### "):
            p = doc.add_heading(level=3)
            p.paragraph_format.space_before = Pt(4.5)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            append_inline_markdown(p, stripped[4:].strip(), base_size_pt=9.3, base_color=COLOR_DARK_BLUE, base_bold=True)
            i += 1
            continue

        # Blockquote
        if stripped.startswith(">"):
            bq_lines: List[str] = []
            while i < n and lines[i].strip().startswith(">"):
                content = lines[i].strip()[1:].strip()
                bq_lines.append(content)
                i += 1
            # Render non-empty lines inside callout paragraphs
            non_empty_bq = [x for x in bq_lines if x]
            for b_idx, b_line in enumerate(non_empty_bq):
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.14)
                p.paragraph_format.right_indent = Inches(0.08)
                p.paragraph_format.space_before = Pt(3 if b_idx == 0 else 1)
                p.paragraph_format.space_after = Pt(3 if b_idx == len(non_empty_bq) - 1 else 1.5)
                p.paragraph_format.line_spacing = 1.08
                set_paragraph_shading_and_borders(
                    p,
                    fill_hex=BG_ALT_HEX,
                    left_hex=NAVY_HEX,
                    left_sz=18,
                )
                append_inline_markdown(p, b_line, base_size_pt=body_pt - 0.3, base_color=COLOR_SLATE)
            continue

        # Image + optional italic caption
        img_m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", stripped)
        if img_m:
            alt_txt = img_m.group(1)
            rel_path = img_m.group(2)
            img_file = (md_path.parent / rel_path).resolve()
            cap_txt = ""
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n:
                cap_candidate = lines[j].strip()
                if cap_candidate.startswith("*") and cap_candidate.endswith("*") and not cap_candidate.startswith("**"):
                    cap_txt = cap_candidate[1:-1].strip()
                    i = j + 1
                else:
                    i += 1
            else:
                i += 1
            add_image_with_caption(doc, img_file, cap_txt or alt_txt, compact=compact)
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < n and is_separator_row(lines[i + 1]):
            headers = split_md_row(lines[i])
            alignments = parse_alignments(lines[i + 1])
            i += 2
            rows: List[List[str]] = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(split_md_row(lines[i]))
                i += 1
            add_markdown_table(
                doc,
                headers,
                alignments,
                rows,
                usable_width_in=usable_width_in,
                table_font_pt=table_pt,
            )
            continue

        # Bullet list (including 2-space indented nested bullets)
        bullet_m = re.match(r"^(\s*)\*\s+(.*)$", line)
        if bullet_m:
            indent_spaces = len(bullet_m.group(1))
            level = 1 if indent_spaces >= 2 else 0
            bullet_char = "◦ " if level > 0 else "• "
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.20 + level * 0.18)
            p.paragraph_format.first_line_indent = Inches(-0.12)
            p.paragraph_format.space_before = Pt(0.5)
            p.paragraph_format.space_after = Pt(1.8)
            p.paragraph_format.line_spacing = 1.08
            add_styled_run(p, bullet_char, size_pt=body_pt, color=COLOR_NAVY, bold=True)
            append_inline_markdown(p, bullet_m.group(2).strip(), base_size_pt=body_pt, base_color=COLOR_SLATE)
            i += 1
            continue

        # Ordered list
        num_m = re.match(r"^(\s*)(\d+\.)\s+(.*)$", line)
        if num_m:
            indent_spaces = len(num_m.group(1))
            level = 1 if indent_spaces >= 2 else 0
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.22 + level * 0.18)
            p.paragraph_format.first_line_indent = Inches(-0.16)
            p.paragraph_format.space_before = Pt(0.5)
            p.paragraph_format.space_after = Pt(2.0)
            p.paragraph_format.line_spacing = 1.08
            add_styled_run(p, f"{num_m.group(2)} ", size_pt=body_pt, color=COLOR_NAVY, bold=True)
            append_inline_markdown(p, num_m.group(3).strip(), base_size_pt=body_pt, base_color=COLOR_SLATE)
            i += 1
            continue

        # Regular paragraph (may span multiple non-empty plain lines with trailing double space)
        para_parts: List[str] = []
        while i < n:
            cur = lines[i]
            cur_s = cur.strip()
            if para_parts and (
                not cur_s
                or cur_s == "---"
                or cur_s.startswith(("# ", "## ", "### ", ">", "|", "!["))
                or re.match(r"^\s*\*\s+", cur)
                or re.match(r"^\s*\d+\.\s+", cur)
            ):
                break
            if not cur_s:
                i += 1
                break
            if cur.endswith("  "):
                para_parts.append(cur_s + "\n")
            else:
                para_parts.append(cur_s + " ")
            i += 1

        full_para = "".join(para_parts).strip()
        if full_para:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2.5)
            p.paragraph_format.line_spacing = 1.08
            append_inline_markdown(p, full_para, base_size_pt=body_pt, base_color=COLOR_SLATE)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))


def validate_docx(docx_path: Path) -> Dict[str, object]:
    doc = Document(str(docx_path))
    chunks: List[str] = []
    for p in doc.paragraphs:
        if p.text:
            chunks.append(p.text)
    for t in doc.tables:
        for row in t.rows:
            for cell in row.cells:
                if cell.text:
                    chunks.append(cell.text)
    full_text = "\n".join(chunks)

    forbidden = FORBIDDEN_CI.findall(full_text) + FORBIDDEN_CS.findall(full_text)
    if forbidden:
        raise RuntimeError(f"Términos prohibidos detectados en DOCX: {forbidden}")
    if "$" in full_text:
        raise RuntimeError("Delimitador crudo '$' detectado en DOCX.")
    if "![" in full_text:
        raise RuntimeError("Sintaxis cruda '![' detectada en DOCX.")
    if "Equipo 11" not in full_text or "Prof. Ernesto Suárez" not in full_text:
        raise RuntimeError("Falta identidad obligatoria ('Equipo 11' o 'Prof. Ernesto Suárez') en DOCX.")
    if len(doc.inline_shapes) != 7:
        raise RuntimeError(f"Se esperaban 7 imágenes embebidas en DOCX, encontradas: {len(doc.inline_shapes)}")

    return {
        "paragraphs": len(doc.paragraphs),
        "tables": len(doc.tables),
        "images": len(doc.inline_shapes),
        "size_kb": round(docx_path.stat().st_size / 1024.0, 1),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Generar DOCX del PACS Final v2.0 desde Markdown.")
    parser.add_argument("--compact", action="store_true", help="Aplica tipografía y márgenes más compactos.")
    args = parser.parse_args()

    if not MD_PATH.exists():
        print(f"ERROR: No existe {MD_PATH}", file=sys.stderr)
        return 1

    build_docx(MD_PATH, DOCX_PATH, compact=args.compact)
    info = validate_docx(DOCX_PATH)
    print(f"DOCX generado y validado: {DOCX_PATH} -> {info}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
