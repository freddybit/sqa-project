#!/usr/bin/env python3
"""Sincroniza en Confluence la raíz PACS (3670018 -> v5) y el Anexo C (3768321 -> v3).

No modifica los Anexos A (3702785), B (3735553), D (3801089), E (3833857) ni F (4259841)
para preservar intactos sus adjuntos PNG y versiones validadas.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict

import markdown
from pypdf import PdfReader

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import publish_confluence_annexes as p  # noqa: E402

REPO_ROOT = p.REPO_ROOT
AUDITORIA_MD = REPO_ROOT / "docs" / "sqa" / "Informe_Auditoria_ISO_y_IA_Kalamo.md"
MATRIZ_MD = REPO_ROOT / "docs" / "sqa" / "Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md"
PACS_PDF = REPO_ROOT / "docs" / "sqa" / "PACS_Final_Sistema_Kalamo_Equipo11.pdf"


def md_to_confluence_xhtml(md_text: str) -> str:
    """Convierte Markdown a XHTML válido para Confluence Storage Format."""
    raw_html = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists"],
        output_format="xhtml",
    )
    # Garantizar etiquetas auto-cerradas compatibles con XML estricto
    raw_html = re.sub(r"<hr\s*/?>", "<hr />", raw_html)
    raw_html = re.sub(r"<br\s*/?>", "<br />", raw_html)
    return raw_html


def build_anexo_c_xhtml() -> str:
    md_text = AUDITORIA_MD.read_text(encoding="utf-8")
    body_xhtml = md_to_confluence_xhtml(md_text)

    banner = p.info_macro(
        "<p><strong>Anexo C — Auditoría ISO (29119 / 15289 / 25059 / 42001) y Bitácora Auditable TR-IA-E2 = 21.05%</strong>. "
        "<strong>Versión / Dictamen:</strong> <code>v2.0 (Cerrado)</code> — Aprobado por <code>auditor-iso</code> "
        "(Naykarid Villegas — <code>2026-12-06</code>). "
        "<strong>Tickets Jira asociados:</strong> <strong>SCRUM-10, SCRUM-19, SCRUM-26, SCRUM-27, SCRUM-39</strong>. "
        f'<strong>Fuentes verificables en GitHub:</strong> '
        f'<a href="{p.GITHUB_BLOB}/docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md">'
        f'<code>docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md</code></a> · '
        f'<a href="{p.GITHUB_BLOB}/docs/sqa/Informe_Auditoria_PreEntrega_Rubrica_30_30.md">'
        f'<code>docs/sqa/Informe_Auditoria_PreEntrega_Rubrica_30_30.md</code></a>.</p>'
    )
    toc = '<ac:structured-macro ac:name="toc" ac:schema-version="1" ac:macro-id="2b07b857-c1bf-4b7f-b7e1-394f045b0833" /><hr />'
    return banner + toc + body_xhtml


def build_pacs_root_v5_xhtml(stats: Dict[str, Any], pdf_pages: int) -> str:
    anexo_f_id = "4259841"
    banner = p.info_macro(
        "<p><strong>Repositorio oficial del Plan de Aseguramiento de la Calidad del Software (PACS Final v2.0)</strong> "
        "y anexos verificables para <strong>Sistema Kálamo</strong> (UCAB 2026-2 — <strong>Equipo 11 SQA</strong> — "
        "Docente: <strong>Prof. Ernesto Suárez</strong>).</p>"
        "<p>Alineado con <strong>IEEE Std 730-2014</strong> (PACS ≤ 30 páginas), <strong>ISO/IEC/IEEE 29148:2018</strong> (SRS), "
        "<strong>ISO/IEC/IEEE 42010:2022</strong> (DAS/Arquitectura), <strong>ISO/IEC/IEEE 29119-1/3/4</strong> (Pruebas), "
        "<strong>ISO/IEC/IEEE 15289:2019</strong> (Documentación), <strong>IEEE Std 1028</strong>, <strong>IEEE Std 1061</strong>, "
        "<strong>ISO/IEC 25010:2023</strong> (Confiabilidad y Ecosistema), <strong>ISO/IEC 25059:2023</strong> e "
        "<strong>ISO/IEC 42001:2023</strong> (Gobernanza de IA).</p>"
    )

    final_section = (
        "<h2>Entregable Principal Final y Defensa Oral (Equipo 11)</h2>"
        "<table><thead><tr><th>Entregable Final</th><th>Alcance y Verificación</th><th>Enlace Directo (GitHub <code>main</code> / Drive)</th></tr></thead><tbody>"
        f'<tr><td><strong>PACS Final v2.0 (Markdown)</strong></td><td>Consolidado maestro IEEE Std 730-2014 basado en <code>Plantilla PAC - Equipo 11 v4.0</code> con 11 correcciones <code>C-01..C-11</code> (13 secciones, 23 KPIs, UML, ISO 25010/IA, Conclusiones y Anexos).</td>'
        f'<td><a href="{p.GITHUB_BLOB}/docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md"><code>docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md</code></a></td></tr>'
        f'<tr><td><strong>PACS Final v2.0 (PDF Exportado)</strong></td><td><strong>{pdf_pages} páginas exactas (≤ 30 límite)</strong>, 0 páginas vacías, 0 marcadores, listo para entrega oficial.</td>'
        f'<td><a href="{p.GITHUB_BLOB}/docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.pdf"><code>docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.pdf</code></a> · <a href="https://drive.google.com/file/d/19oIdmgkr4Ar6L8yqFEFoaWLjK9eekHRk/view?usp=sharing">PDF en Drive</a></td></tr>'
        f'<tr><td><strong>PACS Final v2.0 (DOCX &amp; Google Docs)</strong></td><td>Reflejo oficial en Google Drive (<strong>14 páginas ≤ 30</strong>) preservando <code>Plantilla PAC v4.0</code> original como línea base.</td>'
        f'<td><a href="{p.GITHUB_BLOB}/docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.docx"><code>docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.docx</code></a> · <a href="https://docs.google.com/document/d/1cJvVYwA4Exu16dOr4t9Gb7_Ix9IgNVUqWX4A_z6MIhQ/edit">Google Doc en Drive</a></td></tr>'
        f'<tr><td><strong>Guía de Exposición (60 min)</strong></td><td>Distribución cronometrada de 5 roles + guion demo en vivo (7 min) + Plan B + 35 preguntas difíciles del profesor.</td>'
        f'<td><a href="{p.GITHUB_BLOB}/docs/sqa/Guia_Exposicion_60min_Equipo11.md"><code>docs/sqa/Guia_Exposicion_60min_Equipo11.md</code></a></td></tr>'
        f'<tr><td><strong>Auditoría Pre-Entrega (30/30)</strong></td><td>Verificación automatizada anti-alucinaciones, coherencia numérica cruzada, validación de enlaces en vivo y rúbrica 30/30.</td>'
        f'<td><a href="{p.GITHUB_BLOB}/docs/sqa/Informe_Auditoria_PreEntrega_Rubrica_30_30.md"><code>docs/sqa/Informe_Auditoria_PreEntrega_Rubrica_30_30.md</code></a></td></tr>'
        "</tbody></table>"
    )

    annexes_table = (
        "<h2>Índice de Anexos Verificables (6 Anexos Publicados A–F)</h2>"
        "<table><thead><tr><th>Anexo</th><th>Contenido y Enlace Verificable</th><th>Tickets Jira</th><th>Estado</th></tr></thead><tbody>"
        f'<tr><td><strong>Anexo A</strong></td><td><a href="{p.CONFLUENCE_BASE}/spaces/{p.SPACE_KEY}/pages/{p.PAGE_ANEXO_A}">Anexo A: Informe de Inspección Estática (ISO 15289 / 29148 / 42010)</a><br />GitHub: <a href="{p.GITHUB_BLOB}/docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md"><code>docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md</code></a></td><td>SCRUM-8, 17, 39, 73..94</td><td>Publicado (v1.0 — 22 criterios, H-01..H-29; Aprobado)</td></tr>'
        f'<tr><td><strong>Anexo B</strong></td><td><a href="{p.CONFLUENCE_BASE}/spaces/{p.SPACE_KEY}/pages/{p.PAGE_ANEXO_B}">Anexo B: Informe de Walkthrough y Matriz de Trazabilidad</a><br />GitHub: <a href="{p.GITHUB_BLOB}/docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md"><code>docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md</code></a></td><td>SCRUM-9, 18, 24, 25, 39</td><td>Publicado (v2.1 — 44 celdas WT + Trazabilidad 100%, BT-01..05 cerradas; Aprobado)</td></tr>'
        f'<tr><td><strong>Anexo C</strong></td><td><a href="{p.CONFLUENCE_BASE}/spaces/{p.SPACE_KEY}/pages/{p.PAGE_ANEXO_C}">Anexo C: Informe de Auditoría ISO y Registro de Tasa de Rechazo IA</a><br />GitHub: <a href="{p.GITHUB_BLOB}/docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md"><code>docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md</code></a></td><td>SCRUM-10, 19, 26, 27, 39</td><td>Publicado v2.0 (Cerrado — Auditoría ISO + TR-IA-E2 = 21.05%, AC-01/02/04/05 y AUD-15289-02/04 cerrados)</td></tr>'
        f'<tr><td><strong>Anexo D</strong></td><td><a href="{p.CONFLUENCE_BASE}/spaces/{p.SPACE_KEY}/pages/{p.PAGE_ANEXO_D}">Anexo D: Especificación y Evidencias de Pruebas Dinámicas (ISO 29119)</a><br />GitHub: <a href="{p.GITHUB_BLOB}/docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md"><code>docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md</code></a></td><td>SCRUM-11, 12, 31..33, 40, 43..72, 95, 96</td><td>Publicado Integral (85 casos PU+PI+PS, TAPD = 43.53%, JaCoCo 60.36%, 32 DEF)</td></tr>'
        f'<tr><td><strong>Anexo E</strong></td><td><a href="{p.CONFLUENCE_BASE}/spaces/{p.SPACE_KEY}/pages/{p.PAGE_ANEXO_E}">Anexo E: Tablero Detallado de Métricas (Producto, Proceso, Proyecto)</a><br />GitHub: <a href="{p.GITHUB_BLOB}/entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md"><code>entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md</code></a></td><td>SCRUM-14, 37, 38, 40</td><td>Publicado v2.0 (23 KPIs, 0 Pendientes, PEARSON-E2 = 0.9193, 5 gráficos)</td></tr>'
        f'<tr><td><strong>Anexo F</strong></td><td><a href="{p.CONFLUENCE_BASE}/spaces/{p.SPACE_KEY}/pages/{anexo_f_id}">{p.e(p.TITLE_ANEXO_F)}</a><br />GitHub: <a href="{p.GITHUB_BLOB}/docs/sqa/Arquitectura_Ecosistema_UML_Kalamo.md"><code>docs/sqa/Arquitectura_Ecosistema_UML_Kalamo.md</code></a></td><td>SCRUM-13, 34, 35, 36, 96</td><td>Publicado v1.1 (3 diagramas UML + 6 Procesos SQA + Autoevaluación 25010/IA)</td></tr>'
        "</tbody></table>"
    )

    live_links = (
        "<h2>Enlaces en Tiempo Real del Ecosistema</h2><ul>"
        f'<li><strong>Dashboard de Métricas Live (GitHub Pages):</strong> <a href="{p.PAGES_URL}">{p.PAGES_URL}</a> (Corte: {p.e(stats["cutoff_timestamp"])} — 23 KPIs, 0 Pendientes)</li>'
        f'<li><strong>Tablero Jira SCRUM:</strong> <a href="{p.JIRA_URL}">Equipo 11 SQA (SCRUM)</a> (92 ítems totales: 89 activos <code>SCRUM-8..96</code> + 3 rechazados <code>SCRUM-3/4/7</code>; 43 enlaces <code>Relates</code> criterios↔defectos de 89 totales; 53.5 h en 18 worklogs)</li>'
        f'<li><strong>Repositorio SQA &amp; CI/CD:</strong> <a href="https://github.com/freddybit/sqa-project">freddybit/sqa-project</a> · <a href="https://github.com/freddybit/sqa-project/actions/runs/47735393833">GitHub Actions Run #47735393833 (5/5 jobs en verde, 2m 59s)</a></li>'
        f'<li><strong>Sistema Bajo Prueba (SUT Intacto):</strong> <a href="https://github.com/freddybit/Sistema-Kalamo">freddybit/Sistema-Kalamo</a> (commit <code>39a059c</code> — 0 modificaciones)</li>'
        f'<li><strong>Índice Consolidado y Línea Base en GitHub:</strong> <a href="{p.GITHUB_BLOB}/docs/sqa/Indice_Anexos_Verificables.md"><code>docs/sqa/Indice_Anexos_Verificables.md</code></a> · <a href="{p.GITHUB_BLOB}/docs/sqa/estado_linea_base_final.md"><code>docs/sqa/estado_linea_base_final.md</code></a></li>'
        "</ul>"
    )

    return banner + final_section + annexes_table + live_links


def build_anexo_b_xhtml() -> str:
    md_text = MATRIZ_MD.read_text(encoding="utf-8")
    body_xhtml = md_to_confluence_xhtml(md_text)

    banner = p.info_macro(
        "<p><strong>Anexo B — Walkthrough de Confiabilidad (44 Celdas) y Matriz de Trazabilidad Bidireccional Completa (<code>ITBED = 100.00%</code>)</strong>. "
        "<strong>Versión / Estado:</strong> <code>v2.1 (Cerrado)</code> — Validado por Naykarid Villegas &amp; Carlos Pinto (<code>2026-12-06</code>). "
        "<strong>Tickets Jira asociados:</strong> <strong>SCRUM-9, SCRUM-18, SCRUM-24, SCRUM-25, SCRUM-43..96</strong>. "
        f'<strong>Fuente verificable en GitHub:</strong> '
        f'<a href="{p.GITHUB_BLOB}/docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md">'
        f'<code>docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md</code></a>.</p>'
    )
    toc = '<ac:structured-macro ac:name="toc" ac:schema-version="1" ac:macro-id="3a91c120-5821-4d04-9f12-8a42c7e93b12" /><hr />'
    return banner + toc + body_xhtml


def main() -> int:
    parser = argparse.ArgumentParser(description="Sincronización final en Confluence (Raíz, Anexo B, Anexo C)")
    parser.add_argument(
        "--anexo-b-only",
        action="store_true",
        help="Actualiza únicamente Anexo B (3735553 -> v3) sin modificar Raíz ni Anexo C",
    )
    parser.add_argument(
        "--root-only",
        action="store_true",
        help="Actualiza únicamente Raíz PACS (3670018) sin modificar Anexos A-F",
    )
    args = parser.parse_args()

    token = os.environ.get("ATLASSIAN_API_TOKEN", "").strip()
    if not token:
        print("ERROR: Falta ATLASSIAN_API_TOKEN en variables de entorno.", file=sys.stderr)
        return 1
    email = os.environ.get("ATLASSIAN_USER_EMAIL", "freddyfernandez.at@gmail.com").strip()

    with open(p.STATS_JSON, "r", encoding="utf-8") as fh:
        stats = json.load(fh)
    pdf_pages = len(PdfReader(str(PACS_PDF)).pages)

    client = p.ConfluenceClient(email=email, token=token)

    if args.anexo_b_only:
        anexo_b_xhtml = build_anexo_b_xhtml()
        client.update_page(
            p.PAGE_ANEXO_B,
            "Anexo B: Informe de Walkthrough y Matriz de Trazabilidad",
            anexo_b_xhtml,
            message="Sincronización v2.1: Run #47735393833 (5/5 jobs), 23 KPIs (TAPD=43.53%, IDDP-C=18.86), Anexo F (4259841) y cierre BT-05",
        )
    elif args.root_only:
        pacs_root_xhtml = build_pacs_root_v5_xhtml(stats, pdf_pages)
        client.update_page(
            p.PAGE_PACS_ROOT,
            "PACS — Sistema Kálamo (UCAB 2026-2)",
            pacs_root_xhtml,
            message="Actualización Raíz PACS Final v2.0 (13 secciones basadas en Plantilla PAC v4.0, C-01..C-11, DOCX y reflejo en Google Drive)",
        )
    else:
        # 1. Actualizar Anexo C (3768321 -> v3)
        anexo_c_xhtml = build_anexo_c_xhtml()
        client.update_page(
            p.PAGE_ANEXO_C,
            "Anexo C: Informe de Auditoría ISO y Registro de Tasa de Rechazo IA",
            anexo_c_xhtml,
            message="Sincronización v2.0: homologación 23 KPIs/92 ítems Jira, cierre AUD-15289-02/04 y AC-01/02/04/05, referencia Anexo F",
        )

        # 2. Actualizar Raíz PACS (3670018)
        pacs_root_xhtml = build_pacs_root_v5_xhtml(stats, pdf_pages)
        client.update_page(
            p.PAGE_PACS_ROOT,
            "PACS — Sistema Kálamo (UCAB 2026-2)",
            pacs_root_xhtml,
            message="Actualización Raíz PACS Final v2.0 (13 secciones basadas en Plantilla PAC v4.0, C-01..C-11, DOCX y reflejo en Google Drive)",
        )

    # 3. Verificación de estado final de todas las páginas A-F + Raíz
    summary = {}
    for label, pid in [
        ("PACS_Raiz", p.PAGE_PACS_ROOT),
        ("Anexo_A", p.PAGE_ANEXO_A),
        ("Anexo_B", p.PAGE_ANEXO_B),
        ("Anexo_C", p.PAGE_ANEXO_C),
        ("Anexo_D", p.PAGE_ANEXO_D),
        ("Anexo_E", p.PAGE_ANEXO_E),
        ("Anexo_F", "4259841"),
    ]:
        pg = client.get_page(pid)
        summary[label] = {
            "id": pg["id"],
            "title": pg["title"],
            "version": pg["version"]["number"],
            "url": f"{p.CONFLUENCE_BASE}{pg['_links']['webui']}",
        }

    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
