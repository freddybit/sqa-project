#!/usr/bin/env python3
"""Exportador PDF Editorial del PACS Final (IEEE Std 730-2014) — Equipo 11 SQA.

Convierte `docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md` a PDF profesional
en formato Carta (Letter) usando Python-Markdown + Google Chrome headless
(vía Playwright) y valida estrictamente con `pypdf` que:
  1. `page_count <= 30` (falla con código 1 si supera las 30 páginas).
  2. Ninguna página está vacía.
  3. No existen delimitadores crudos `$` ni `![` en el texto extraído.
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path
from typing import List

import markdown
from playwright.sync_api import sync_playwright
from pypdf import PdfReader


REPO_ROOT = Path(__file__).resolve().parent.parent.parent
MD_PATH = REPO_ROOT / "docs" / "sqa" / "PACS_Final_Sistema_Kalamo_Equipo11.md"
PDF_PATH = REPO_ROOT / "docs" / "sqa" / "PACS_Final_Sistema_Kalamo_Equipo11.pdf"
CHROME_PATH = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")
MAX_PAGES = 30

CSS_TEMPLATE = """
@page {
  size: letter;
  margin: 14mm 14mm 16mm 14mm;
}

* {
  box-sizing: border-box;
}

body {
  font-family: "Liberation Sans", "DejaVu Sans", "Segoe UI", Arial, sans-serif;
  font-size: 9.3pt;
  line-height: 1.42;
  color: #1e293b;
  margin: 0;
  padding: 0;
}

h1 {
  font-size: 16.5pt;
  color: #0f2a4a;
  border-bottom: 3px solid #0f2a4a;
  padding-bottom: 6px;
  margin: 0 0 8px 0;
  letter-spacing: -0.01em;
}

h2 {
  font-size: 12pt;
  color: #0f2a4a;
  border-left: 4px solid #1d4ed8;
  background: #f1f5f9;
  padding: 4px 8px;
  margin: 14px 0 6px 0;
  break-after: avoid;
  page-break-after: avoid;
}

h3 {
  font-size: 9.8pt;
  color: #1e3a8a;
  margin: 9px 0 4px 0;
  break-after: avoid;
  page-break-after: avoid;
}

p {
  margin: 4px 0 6px 0;
  text-align: justify;
}

ul, ol {
  margin: 3px 0 6px 0;
  padding-left: 16px;
}

li {
  margin-bottom: 2.5px;
}

hr {
  border: 0;
  border-top: 1px solid #cbd5e1;
  margin: 8px 0;
}

blockquote {
  background: #f8fafc;
  border-left: 4px solid #0f2a4a;
  border-top: 1px solid #e2e8f0;
  border-right: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
  border-radius: 3px;
  padding: 6px 10px;
  margin: 6px 0 8px 0;
  break-inside: avoid;
  page-break-inside: avoid;
}

blockquote p {
  margin: 2px 0;
}

table {
  width: 100%;
  border-collapse: collapse;
  margin: 5px 0 8px 0;
  font-size: 7.85pt;
  line-height: 1.28;
}

thead {
  display: table-header-group;
}

tr {
  break-inside: avoid;
  page-break-inside: avoid;
}

th {
  background: #0f2a4a;
  color: #ffffff;
  font-weight: 700;
  text-align: left;
  padding: 3.5px 5px;
  border: 1px solid #0f2a4a;
}

td {
  padding: 3px 5px;
  border: 1px solid #cbd5e1;
  vertical-align: top;
  overflow-wrap: break-word;
  word-break: normal;
}

tbody tr:nth-child(even) {
  background: #f8fafc;
}

code {
  font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
  font-size: 7.4pt;
  background: #f1f5f9;
  color: #0f172a;
  padding: 0.5px 3px;
  border-radius: 2px;
  overflow-wrap: anywhere;
}

a {
  color: #1d4ed8;
  text-decoration: none;
  overflow-wrap: anywhere;
}

figure.img-block {
  margin: 6px 0 8px 0;
  padding: 5px;
  border: 1px solid #cbd5e1;
  border-radius: 4px;
  background: #ffffff;
  text-align: center;
  break-inside: avoid;
  page-break-inside: avoid;
}

figure.img-block img {
  max-width: 100%;
  max-height: 82mm;
  width: auto;
  height: auto;
  display: block;
  margin: 0 auto;
}

figure.img-block.uml-wide img {
  max-height: 112mm;
}

figure.img-block.uml-tall img {
  max-height: 140mm;
}

figure.img-block figcaption {
  font-size: 7.5pt;
  color: #475569;
  font-style: italic;
  margin-top: 3px;
}

.badge-rojo {
  display: inline-block;
  background: #fee2e2;
  color: #991b1b;
  border: 1px solid #fca5a5;
  border-radius: 3px;
  padding: 0 4px;
  font-weight: 700;
  font-size: 7pt;
}

.badge-verde {
  display: inline-block;
  background: #dcfce7;
  color: #166534;
  border: 1px solid #86efac;
  border-radius: 3px;
  padding: 0 4px;
  font-weight: 700;
  font-size: 7pt;
}

.badge-na {
  display: inline-block;
  background: #e2e8f0;
  color: #334155;
  border: 1px solid #cbd5e1;
  border-radius: 3px;
  padding: 0 4px;
  font-weight: 700;
  font-size: 7pt;
}
"""


def resolve_images_and_captions(html_body: str, md_dir: Path) -> str:
    """Convierte rutas relativas de imagen a file:// verificadas y agrupa figura+caption."""

    def _replace_img(match: re.Match[str]) -> str:
        attrs = match.group(1)
        src_m = re.search(r'src="([^"]+)"', attrs)
        alt_m = re.search(r'alt="([^"]*)"', attrs)
        if not src_m:
            return match.group(0)
        raw_src = src_m.group(1)
        alt_text = alt_m.group(1) if alt_m else ""
        if raw_src.startswith(("http://", "https://", "file://")):
            return match.group(0)
        resolved = (md_dir / raw_src).resolve()
        if not resolved.exists():
            raise FileNotFoundError(f"Imagen referenciada en PACS no encontrada: {resolved}")
        cls = "img-block"
        if "uml_procesos" in resolved.name:
            cls += " uml-tall"
        elif "uml_" in resolved.name:
            cls += " uml-wide"
        return (
            f'<figure class="{cls}">'
            f'<img src="{resolved.as_uri()}" alt="{alt_text}" />'
            f"</figure>"
        )

    # First replace <p><img ...></p> + optional <p><em>Figura...</em></p>
    pattern_with_cap = re.compile(
        r'<p>\s*(<img\s+[^>]+/?>)\s*</p>\s*(?:<p>\s*<em>(.*?)</em>\s*</p>)?',
        re.IGNORECASE | re.DOTALL,
    )

    def _replace_block(match: re.Match[str]) -> str:
        img_tag = match.group(1)
        cap_text = match.group(2)
        src_m = re.search(r'src="([^"]+)"', img_tag)
        alt_m = re.search(r'alt="([^"]*)"', img_tag)
        if not src_m:
            return match.group(0)
        raw_src = src_m.group(1)
        alt_text = alt_m.group(1) if alt_m else ""
        resolved = (md_dir / raw_src).resolve()
        if not resolved.exists():
            raise FileNotFoundError(f"Imagen referenciada en PACS no encontrada: {resolved}")
        cls = "img-block"
        if "uml_procesos" in resolved.name:
            cls += " uml-tall"
        elif "uml_" in resolved.name:
            cls += " uml-wide"
        caption = cap_text or alt_text
        cap_html = f"<figcaption>{caption}</figcaption>" if caption else ""
        return (
            f'<figure class="{cls}">'
            f'<img src="{resolved.as_uri()}" alt="{alt_text}" />'
            f"{cap_html}</figure>"
        )

    html_body = pattern_with_cap.sub(_replace_block, html_body)
    html_body = re.sub(r'<img\s+([^>]+)/?>', _replace_img, html_body)

    # Subtle status pill styling in table cells
    html_body = re.sub(
        r'<td>\s*<strong>Rojo</strong>\s*</td>',
        '<td><span class="badge-rojo">Rojo</span></td>',
        html_body,
    )
    html_body = re.sub(
        r'<td>\s*<strong>Verde</strong>\s*</td>',
        '<td><span class="badge-verde">Verde</span></td>',
        html_body,
    )
    html_body = re.sub(
        r'<td>\s*<strong>N/A</strong>\s*</td>',
        '<td><span class="badge-na">N/A</span></td>',
        html_body,
    )
    return html_body


def build_html_document(md_text: str, md_dir: Path) -> str:
    raw_html = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="html5",
    )
    processed_html = resolve_images_and_captions(raw_html, md_dir)
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8" />
  <title>PACS Final v2.0 — Sistema Kálamo (Equipo 11 SQA · UCAB 2026-2)</title>
  <style>{CSS_TEMPLATE}</style>
</head>
<body>
{processed_html}
</body>
</html>
"""


def validate_pdf(pdf_path: Path) -> int:
    reader = PdfReader(str(pdf_path))
    num_pages = len(reader.pages)
    empty_pages: List[int] = []
    dollar_pages: List[int] = []
    md_img_pages: List[int] = []
    char_counts: List[int] = []

    for idx, page in enumerate(reader.pages, start=1):
        txt = (page.extract_text() or "").strip()
        char_counts.append(len(txt))
        if len(txt) < 25:
            empty_pages.append(idx)
        if "$" in txt:
            dollar_pages.append(idx)
        if "![" in txt:
            md_img_pages.append(idx)

    print(f"Páginas generadas: {num_pages} (límite máximo: {MAX_PAGES})")
    print(f"Caracteres por página: {char_counts}")

    if empty_pages:
        raise RuntimeError(f"Páginas vacías detectadas en PDF: {empty_pages}")
    if dollar_pages:
        raise RuntimeError(f"Delimitadores crudos '$' detectados en páginas: {dollar_pages}")
    if md_img_pages:
        raise RuntimeError(f"Sintaxis cruda '![' detectada en páginas: {md_img_pages}")
    if num_pages > MAX_PAGES:
        raise RuntimeError(f"El PDF excede el límite estricto de {MAX_PAGES} páginas ({num_pages}).")

    return num_pages


def main() -> int:
    if not MD_PATH.exists():
        print(f"ERROR: No existe {MD_PATH}", file=sys.stderr)
        return 1

    md_text = MD_PATH.read_text(encoding="utf-8")
    full_html = build_html_document(md_text, MD_PATH.parent)

    tmp_html = Path("/tmp/pacs_final_equipo11.html")
    tmp_html.write_text(full_html, encoding="utf-8")

    header_html = (
        '<div style="width:100%;font-size:7pt;color:#64748b;padding:0 13mm;'
        'display:flex;justify-content:space-between;border-bottom:0.5px solid #cbd5e1;">'
        '<span>UCAB 2026-2 · Aseguramiento de la Calidad del Software · Equipo 11</span>'
        '<span>PACS Final v2.0 (IEEE Std 730-2014) — Sistema Kálamo</span>'
        '</div>'
    )
    footer_html = (
        '<div style="width:100%;font-size:7pt;color:#64748b;padding:0 13mm;'
        'display:flex;justify-content:space-between;border-top:0.5px solid #cbd5e1;">'
        '<span>Docente: Prof. Ernesto Suárez · SUT intacto (commit 39a059c)</span>'
        '<span>Página <span class="pageNumber"></span> de <span class="totalPages"></span></span>'
        '</div>'
    )

    with sync_playwright() as p:
        browser = p.chromium.launch(
            executable_path=CHROME_PATH,
            headless=True,
            args=["--no-sandbox", "--disable-gpu", "--allow-file-access-from-files"],
        )
        page = browser.new_page()
        page.goto(tmp_html.as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(PDF_PATH),
            format="Letter",
            print_background=True,
            display_header_footer=True,
            header_template=header_html,
            footer_template=footer_html,
            margin={
                "top": "16mm",
                "bottom": "16mm",
                "left": "13mm",
                "right": "13mm",
            },
        )
        browser.close()

    pages = validate_pdf(PDF_PATH)
    size_kb = PDF_PATH.stat().st_size / 1024.0
    print(f"PDF generado correctamente: {pages} páginas (<= {MAX_PAGES}) | {size_kb:.1f} KB -> {PDF_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
