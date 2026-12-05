#!/usr/bin/env python3
"""Generador Automático del Dashboard SQA (HTML Interactivo + Gráficos HD + README GitHub).

Consume exclusivamente los resultados reales y auditados producidos por
`scripts_metricas/procesar_metricas_sqa.py` (`entregables_metricas/resumen_estadistico_2026-12-05.json`)
y genera automáticamente:
1. Gráficos HD (200 DPI) en `entregables_metricas/graficos/`:
   - `pareto_modulos_2026-12-05.png`
   - `grafico_p_confiabilidad_2026-12-05.png`
   - `densidad_defectos_2026-12-05.png`
   - `semaforo_kpis_2026-12-05.png`
   - `comparativa_subcaracteristicas_2026-12-05.png`
2. Dashboard Interactivo autocontenido: `entregables_metricas/dashboard_metricas.html`
3. Vista Nativa Ejecutiva para GitHub: `entregables_metricas/README.md`

Reglas de gobernanza:
- Cero datos inventados: PEARSON-E2 y TR-IA-E2 explícitamente "Pendiente / En seguimiento".
- IDDP-C calculado con denominador oficial de 7 módulos (17.43), conservando nota técnica de 8 componentes (15.25).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


CUTOFF_DATE = "2026-12-05"
REPO_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = REPO_ROOT / "entregables_metricas"
CHARTS_DIR = OUT_DIR / "graficos"
STATS_JSON = OUT_DIR / f"resumen_estadistico_{CUTOFF_DATE}.json"
HTML_OUT = OUT_DIR / "dashboard_metricas.html"
README_OUT = OUT_DIR / "README.md"


# Catálogo consolidado verificado de las 22 métricas (alineado 1:1 con Libro Maestro .xlsx e Informe .md)
METRICS_CATALOG: List[Dict[str, Any]] = [
    {"entrega": "Entrega 1", "id": "CEE", "nombre": "Cobertura de Escenarios de Error", "tipo": "Producto", "valor": "40.00% (2/5)", "umbral": ">= 90.00%", "brecha": "-50.00 pp", "semaforo": "Rojo", "valor_num": 40.0, "umbral_num": 90.0, "nota": "60% de HU sin escenarios de error"},
    {"entrega": "Entrega 1", "id": "IDDP", "nombre": "Densidad de Defectos Ponderada (DAS)", "tipo": "Producto", "valor": "2.88 (23/8)", "umbral": "<= 0.50", "brecha": "+2.38", "semaforo": "Rojo", "valor_num": 2.88, "umbral_num": 0.50, "nota": "2 Crít, 4 May, 1 Men en 8 vistas"},
    {"entrega": "Entrega 1", "id": "INAR", "nombre": "Índice de No Ambigüedad de Requisitos", "tipo": "Producto", "valor": "25.00% (1/4)", "umbral": ">= 95.00%", "brecha": "-70.00 pp", "semaforo": "Rojo", "valor_num": 25.0, "umbral_num": 95.0, "nota": "75% de RS ambiguos/inverificables"},
    {"entrega": "Entrega 1", "id": "CTF", "nombre": "Criterios de Tolerancia a Fallos (DAS)", "tipo": "Producto", "valor": "0.00% (0/4)", "umbral": "100.00%", "brecha": "-100.00 pp", "semaforo": "Rojo", "valor_num": 0.0, "umbral_num": 100.0, "nota": "0 de 4 criterios TF conformes en DAS"},
    {"entrega": "Entrega 1", "id": "TERN-E1", "nombre": "Eficacia en Resolución de NC (E1)", "tipo": "Proceso", "valor": "0.00% (0/26)", "umbral": "100.00%", "brecha": "-100.00 pp", "semaforo": "Rojo", "valor_num": 0.0, "umbral_num": 100.0, "nota": "Excluye 7 NC rechazadas en sesión"},
    {"entrega": "Entrega 1", "id": "TR-IA-E1", "nombre": "Tasa de Rechazo de Hallazgos (E1)", "tipo": "Proceso", "valor": "21.21% (7/33)", "umbral": "10% - 30%", "brecha": "0.00 pp", "semaforo": "Verde", "valor_num": 21.21, "umbral_num": 20.0, "nota": "Filtro crítico humano activo"},
    {"entrega": "Entrega 1", "id": "DENS-NC", "nombre": "Densidad de NC Documental (Global)", "tipo": "Proceso", "valor": "0.76 NC/pág.", "umbral": "<= 0.50", "brecha": "+0.26", "semaforo": "Rojo", "valor_num": 0.76, "umbral_num": 0.50, "nota": "Brief 0.50 | ERS 2.00 | DAS 0.35"},
    {"entrega": "Entrega 1", "id": "SPI-SQA-E1", "nombre": "Desempeño del Cronograma SQA (Iter. 1)", "tipo": "Proyecto", "valor": "1.00 (13/13)", "umbral": ">= 1.00", "brecha": "0.00", "semaforo": "Verde", "valor_num": 1.0, "umbral_num": 1.0, "nota": "100% hitos E1 en plazo"},
    {"entrega": "Entrega 1", "id": "PEARSON-E1", "nombre": "Correlación Esfuerzo vs. NC (Iter. 1)", "tipo": "Proyecto", "valor": "No calculable", "umbral": ">= 0.70", "brecha": "N/A", "semaforo": "N/A", "valor_num": None, "umbral_num": 0.70, "nota": "Caso borde Var(X)=0 (X=1.5h cte.)"},
    {"entrega": "Entrega 2", "id": "ICCC-WT", "nombre": "Cumplimiento Confiabilidad Walkthrough", "tipo": "Producto", "valor": "2.44% (1/41)", "umbral": ">= 85.00%", "brecha": "-82.56 pp", "semaforo": "Rojo", "valor_num": 2.44, "umbral_num": 85.0, "nota": "Sin falla: 19.51% | Falla: 80.49%"},
    {"entrega": "Entrega 2", "id": "ICCC-INS", "nombre": "Cumplimiento Inspección de Código", "tipo": "Producto", "valor": "0.00% (0/22)", "umbral": ">= 85.00%", "brecha": "-85.00 pp", "semaforo": "Rojo", "valor_num": 0.0, "umbral_num": 85.0, "nota": "16 conf. PU + 6 estática/WT"},
    {"entrega": "Entrega 2", "id": "TAPD", "nombre": "Tasa de Aprobación Pruebas Unitarias", "tipo": "Producto", "valor": "45.45% (25/55)", "umbral": ">= 95.00%", "brecha": "-49.55 pp", "semaforo": "Rojo", "valor_num": 45.45, "umbral_num": 95.0, "nota": "28 FAIL + 2 ERROR (NPE)"},
    {"entrega": "Entrega 2", "id": "CCLC", "nombre": "Cobertura de Código en Lógica Crítica", "tipo": "Producto", "valor": "20.70% FE / 0% BE", "umbral": ">= 70.00%", "brecha": "-49.30 pp", "semaforo": "Rojo", "valor_num": 20.70, "umbral_num": 70.0, "nota": "FE 9.57% Branch; BE sin JaCoCo"},
    {"entrega": "Entrega 2", "id": "TTFA", "nombre": "Tasa de Tolerancia a Fallos (Negativos)", "tipo": "Producto", "valor": "52.63% (10/19)", "umbral": "100.00%", "brecha": "-47.37 pp", "semaforo": "Rojo", "valor_num": 52.63, "umbral_num": 100.0, "nota": "Capa HTTP/UI: 0.00% (0/11)"},
    {"entrega": "Entrega 2", "id": "IDDP-C", "nombre": "Densidad Ponderada de Defectos en Código", "tipo": "Producto", "valor": "17.43 (122/7)", "umbral": "<= 1.00", "brecha": "+16.43", "semaforo": "Rojo", "valor_num": 17.43, "umbral_num": 1.0, "nota": "Oficial 7 mód. (8 comp. CSV: 15.25)"},
    {"entrega": "Entrega 2", "id": "TERN-G", "nombre": "Eficacia en Resolución Global (E1+E2)", "tipo": "Proceso", "valor": "0.00% (0/89)", "umbral": "100.00%", "brecha": "-100.00 pp", "semaforo": "Rojo", "valor_num": 0.0, "umbral_num": 100.0, "nota": "26 NC + 33 WT + 30 PU en línea base"},
    {"entrega": "Entrega 2", "id": "DRE", "nombre": "Eficiencia Remoción Defectos (Pre-Sistema)", "tipo": "Proceso", "valor": "100.00% (89/89)", "umbral": ">= 85.00%", "brecha": "+15.00 pp", "semaforo": "Verde", "valor_num": 100.0, "umbral_num": 85.0, "nota": "89 defectos aislados antes de sistema"},
    {"entrega": "Entrega 2", "id": "TR-IA-E2", "nombre": "Tasa de Rechazo de Salidas IA (Iter. 2)", "tipo": "Proceso", "valor": "Pendiente / En seguimiento", "umbral": "10% - 30%", "brecha": "Pendiente", "semaforo": "Pendiente / En seguimiento", "valor_num": None, "umbral_num": 20.0, "nota": "Sin bitácora cerrada (cero estimación)"},
    {"entrega": "Entrega 2", "id": "ITBED", "nombre": "Trazabilidad Bidireccional Estática–Dinámica", "tipo": "Proceso", "valor": "100.00% (30/30)", "umbral": "100.00%", "brecha": "0.00 pp", "semaforo": "Verde", "valor_num": 100.0, "umbral_num": 100.0, "nota": "100% criterios AF/DI/TF/RE; 60% H-xx"},
    {"entrega": "Entrega 2", "id": "SPI-SQA-E2", "nombre": "Desempeño del Cronograma SQA (Iter. 2)", "tipo": "Proyecto", "valor": "1.00 (2/2)", "umbral": ">= 1.00", "brecha": "0.00", "semaforo": "Verde", "valor_num": 1.0, "umbral_num": 1.0, "nota": "Entregables técnicos al día al 05/12"},
    {"entrega": "Entrega 2", "id": "ICEP", "nombre": "Cobertura Ejecución Plan Pruebas (Unit.)", "tipo": "Proyecto", "valor": "100.00% (55/55)", "umbral": "100.00%", "brecha": "0.00 pp", "semaforo": "Verde", "valor_num": 100.0, "umbral_num": 100.0, "nota": "55/55 PU; Integración/E2E siguiente"},
    {"entrega": "Entrega 2", "id": "PEARSON-E2", "nombre": "Correlación Esfuerzo vs. Defectos (Iter. 2)", "tipo": "Proyecto", "valor": "Pendiente / En seguimiento", "umbral": ">= 0.70", "brecha": "Pendiente", "semaforo": "Pendiente / En seguimiento", "valor_num": None, "umbral_num": 0.70, "nota": "0s en Worklogs Jira SCRUM (sin inventar)"},
]

E1_DENSITY = [
    {"artefacto": "Brief (6 págs)", "nc": 3, "densidad": 0.50},
    {"artefacto": "ERS (8 págs)", "nc": 16, "densidad": 2.00},
    {"artefacto": "DAS (20 págs)", "nc": 7, "densidad": 0.35},
    {"artefacto": "Global E1 (34 págs)", "nc": 26, "densidad": 0.76},
]


def generate_additional_hd_charts(stats_data: Dict[str, Any]) -> Dict[str, Path]:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9.5, "axes.edgecolor": "#CBD5E1", "axes.linewidth": 0.8})

    # 1) Densidad de Defectos Comparada (E1 Documental + E2 Módulos Oficiales IDDP-C)
    dens_path = CHARTS_DIR / f"densidad_defectos_{CUTOFF_DATE}.png"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=200)

    # Panel izquierdo: E1 NC/página
    e1_labels = [d["artefacto"] for d in E1_DENSITY]
    e1_vals = [d["densidad"] for d in E1_DENSITY]
    e1_colors = ["#059669" if v <= 0.50 else "#DC2626" for v in e1_vals]
    b1 = ax1.bar(np.arange(len(e1_labels)), e1_vals, color=e1_colors, width=0.55, alpha=0.9)
    ax1.axhline(0.50, color="#059669", linestyle="--", linewidth=1.4, label="Umbral Verde (<= 0.50 NC/pág.)")
    ax1.set_xticks(np.arange(len(e1_labels)))
    ax1.set_xticklabels(e1_labels, rotation=16, ha="right")
    ax1.set_ylabel("NC Confirmadas / Página")
    ax1.set_ylim(0, 2.45)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    for bar, d in zip(b1, E1_DENSITY):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.06, f"{d['densidad']:.2f}\n({d['nc']} NC)", ha="center", fontsize=8.2, fontweight="bold")
    ax1.set_title("Entrega 1 — Densidad Documental (NC / página)", fontweight="bold", pad=10)
    ax1.legend(loc="upper right", fontsize=8)

    # Panel derecho: E2 Puntos ponderados por los 7 módulos oficiales
    mods = stats_data["pareto_7_modules"]
    m_labels = [m["Modulo_Oficial_7"] for m in mods]
    m_pts = [m["Puntos_Ponderados"] for m in mods]
    m_freq = [m["Frecuencia"] for m in mods]
    m_colors = ["#B91C1C" if p >= 17 else "#EA580C" for p in m_pts]
    y_pos = np.arange(len(m_labels))
    b2 = ax2.barh(y_pos, m_pts, color=m_colors, height=0.6, alpha=0.9)
    ax2.invert_yaxis()
    ax2.axvline(17.43, color="#1D4ED8", linestyle="-.", linewidth=1.6, label="IDDP-C Oficial (7 mód.) = 17.43")
    ax2.axvline(1.00, color="#059669", linestyle="--", linewidth=1.3, label="Umbral Verde (<= 1.00)")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(m_labels)
    ax2.set_xlabel("Puntos Ponderados de Riesgo (5×Crít + 3×May + 1×Men)")
    ax2.set_xlim(0, 42)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    for bar, pts, freq in zip(b2, m_pts, m_freq):
        ax2.text(bar.get_width() + 0.6, bar.get_y() + bar.get_height() / 2, f"{int(pts)} pts ({int(freq)} def.)", va="center", fontsize=8.2, fontweight="bold")
    ax2.set_title("Entrega 2 — Riesgo Ponderado por Módulo (7 Módulos Oficiales)", fontweight="bold", pad=10)
    ax2.legend(loc="lower right", fontsize=8)

    fig.suptitle("Comparativa de Densidad de Defectos — Entrega 1 vs. Entrega 2 (IDDP-C = 17.43 | 8 comp. CSV = 15.25)", fontweight="bold", fontsize=11.5, y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(dens_path)
    plt.close(fig)

    # 2) Semáforo de KPIs SQA (Distribución de 22 métricas + Brecha porcentual E2)
    sem_path = CHARTS_DIR / f"semaforo_kpis_{CUTOFF_DATE}.png"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.6), dpi=200, gridspec_kw={"width_ratios": [1.0, 1.45]})

    counts = {
        "Rojo": sum(1 for m in METRICS_CATALOG if m["semaforo"] == "Rojo"),
        "Verde": sum(1 for m in METRICS_CATALOG if m["semaforo"] == "Verde"),
        "Pendiente": sum(1 for m in METRICS_CATALOG if m["semaforo"].startswith("Pendiente")),
        "N/A": sum(1 for m in METRICS_CATALOG if m["semaforo"] == "N/A"),
    }
    labels_pie = [f"{k}\n({v} | {v/22*100:.1f}%)" for k, v in counts.items()]
    colors_pie = ["#DC2626", "#16A34A", "#64748B", "#94A3B8"]
    wedges, texts = ax1.pie(
        list(counts.values()),
        labels=labels_pie,
        colors=colors_pie,
        startangle=135,
        wedgeprops={"width": 0.45, "edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 8.5, "fontweight": "bold"},
    )
    ax1.text(0, 0, "22\nMétricas\nSQA", ha="center", va="center", fontsize=11, fontweight="bold", color="#1E293B")
    ax1.set_title("Distribución Semafórica Consolidada (E1 + E2)", fontweight="bold", pad=10)

    # Panel derecho: KPIs porcentuales clave de Entrega 2 vs Meta Verde
    e2_pct_ids = ["ICCC-INS", "ICCC-WT", "TERN-G", "CCLC", "TAPD", "TTFA", "DRE", "ITBED", "ICEP"]
    e2_items = [next(m for m in METRICS_CATALOG if m["id"] == mid) for mid in e2_pct_ids]
    y_k = np.arange(len(e2_items))
    vals_k = [m["valor_num"] for m in e2_items]
    metas_k = [m["umbral_num"] for m in e2_items]
    cols_k = ["#16A34A" if m["semaforo"] == "Verde" else "#DC2626" for m in e2_items]

    ax2.barh(y_k, metas_k, color="#E2E8F0", height=0.62, label="Umbral Meta Verde (%)")
    bars_k = ax2.barh(y_k, vals_k, color=cols_k, height=0.42, alpha=0.92, label="Valor Real Medido (%)")
    ax2.set_yticks(y_k)
    ax2.set_yticklabels([m["id"] for m in e2_items], fontweight="bold")
    ax2.set_xlabel("Porcentaje (%)")
    ax2.set_xlim(0, 118)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    for idx, (val, meta) in enumerate(zip(vals_k, metas_k)):
        ax2.text(max(val, meta) + 1.5, idx, f"{val:.1f}% / {meta:.0f}%", va="center", fontsize=8, fontweight="bold", color="#1E293B")
    ax2.set_title("Entrega 2 — Valor Real vs. Umbral Verde (KPIs %)", fontweight="bold", pad=10)
    ax2.legend(loc="lower right", fontsize=8)

    fig.suptitle("Cuadro de Mando Semafórico SQA — Sistema Kálamo (Corte 05/12/2026)", fontweight="bold", fontsize=11.5, y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(sem_path)
    plt.close(fig)

    return {"densidad": dens_path, "semaforo": sem_path}


def generate_html_dashboard(stats_data: Dict[str, Any]) -> None:
    payload = {
        "cutoff_timestamp": stats_data["cutoff_timestamp"],
        "jira_project": "Equipo 11 SQA (SCRUM) — Solo lectura (Fase 2B pausada)",
        "iddp_c_official": stats_data["iddp_c_official_7_modules"],
        "iddp_c_raw_8": stats_data["iddp_c_raw_8_components"],
        "total_weighted_points": stats_data["total_weighted_points"],
        "metrics": METRICS_CATALOG,
        "e1_density": E1_DENSITY,
        "pareto_7_modules": stats_data["pareto_7_modules"],
        "pareto_8_components": stats_data["pareto_8_components"],
        "pareto_criteria": stats_data["pareto_criteria"],
        "p_chart_units": stats_data["p_chart_units"],
        "p_chart_sub": stats_data["p_chart_subcharacteristics_pu"],
        "correlations": stats_data["correlations"],
    }
    json_blob = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Dashboard de Métricas SQA — Sistema Kálamo (ISO/IEC 25010)</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.4/dist/chart.umd.min.js"></script>
  <style>
    :root {{
      --bg: #0f172a;
      --surface: #1e293b;
      --surface-alt: #26334a;
      --border: #334155;
      --text: #f1f5f9;
      --muted: #94a3b8;
      --green: #22c55e;
      --green-bg: rgba(34, 197, 94, 0.16);
      --yellow: #eab308;
      --yellow-bg: rgba(234, 179, 8, 0.16);
      --red: #ef4444;
      --red-bg: rgba(239, 68, 68, 0.18);
      --pending: #94a3b8;
      --pending-bg: rgba(148, 163, 184, 0.18);
      --blue: #38bdf8;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }}
    header {{
      background: linear-gradient(135deg, #0b1325 0%, #1e3a5f 100%);
      border-bottom: 1px solid var(--border);
      padding: 24px 32px;
    }}
    .header-top {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
    }}
    h1 {{ margin: 0; font-size: 1.55rem; }}
    .subtitle {{ color: #cbd5e1; font-size: 0.92rem; margin-top: 4px; }}
    .verdict {{
      background: var(--red-bg);
      border: 1px solid var(--red);
      color: #fecaca;
      padding: 8px 14px;
      border-radius: 8px;
      font-weight: 700;
      font-size: 0.88rem;
    }}
    .meta-strip {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 14px;
      font-size: 0.82rem;
      color: #cbd5e1;
    }}
    .meta-pill {{
      background: rgba(15, 23, 42, 0.65);
      border: 1px solid var(--border);
      padding: 4px 10px;
      border-radius: 999px;
    }}
    main {{
      max-width: 1400px;
      margin: 0 auto;
      padding: 24px 24px 48px;
    }}
    section {{ margin-bottom: 28px; }}
    h2 {{
      font-size: 1.15rem;
      margin: 0 0 12px;
      color: #e2e8f0;
      border-left: 4px solid var(--blue);
      padding-left: 10px;
    }}
    .summary-strip {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
      gap: 14px;
      margin-bottom: 22px;
    }}
    .stat-box {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 16px;
    }}
    .stat-box .label {{ color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; }}
    .stat-box .val {{ font-size: 1.65rem; font-weight: 800; margin-top: 4px; }}
    .stat-box .sub {{ font-size: 0.8rem; color: var(--muted); margin-top: 2px; }}
    .filters {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-bottom: 14px;
      align-items: center;
    }}
    select, button.toggle-btn {{
      background: var(--surface);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 7px 12px;
      font-size: 0.85rem;
      cursor: pointer;
    }}
    button.toggle-btn.active {{
      background: #1d4ed8;
      border-color: #3b82f6;
      font-weight: 600;
    }}
    .kpi-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 12px;
    }}
    .kpi-card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 13px 15px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }}
    .kpi-head {{ display: flex; justify-content: space-between; align-items: center; gap: 8px; }}
    .kpi-id {{ font-weight: 800; color: var(--blue); font-size: 0.9rem; }}
    .kpi-name {{ font-size: 0.85rem; color: #e2e8f0; min-height: 36px; }}
    .kpi-val {{ font-size: 1.25rem; font-weight: 800; }}
    .kpi-meta {{ display: flex; justify-content: space-between; font-size: 0.78rem; color: var(--muted); }}
    .kpi-note {{ font-size: 0.76rem; color: #94a3b8; border-top: 1px dashed var(--border); padding-top: 6px; }}
    .badge {{
      display: inline-block;
      padding: 2px 9px;
      border-radius: 999px;
      font-size: 0.73rem;
      font-weight: 700;
      white-space: nowrap;
    }}
    .b-Verde {{ background: var(--green-bg); color: #86efac; border: 1px solid var(--green); }}
    .b-Amarillo {{ background: var(--yellow-bg); color: #fde047; border: 1px solid var(--yellow); }}
    .b-Rojo {{ background: var(--red-bg); color: #fca5a5; border: 1px solid var(--red); }}
    .b-Pendiente {{ background: var(--pending-bg); color: #cbd5e1; border: 1px solid var(--pending); }}
    .b-NA {{ background: var(--pending-bg); color: #cbd5e1; border: 1px solid var(--pending); }}
    .charts-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(520px, 1fr));
      gap: 18px;
    }}
    .panel {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 18px;
    }}
    .panel-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 10px;
    }}
    .panel h3 {{ margin: 0; font-size: 1rem; color: #f8fafc; }}
    .canvas-wrap {{ position: relative; height: 320px; width: 100%; }}
    .note-box {{
      background: var(--surface-alt);
      border-left: 3px solid var(--yellow);
      padding: 10px 14px;
      border-radius: 6px;
      font-size: 0.83rem;
      color: #e2e8f0;
      margin-top: 12px;
    }}
    .corr-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 14px;
      margin-bottom: 16px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 0.83rem;
      background: var(--surface);
      border-radius: 10px;
      overflow: hidden;
    }}
    th, td {{
      padding: 9px 10px;
      border-bottom: 1px solid var(--border);
      text-align: left;
    }}
    th {{ background: #172554; color: #e2e8f0; font-weight: 700; }}
    tr:hover td {{ background: rgba(56, 189, 248, 0.06); }}
    footer {{
      text-align: center;
      color: var(--muted);
      font-size: 0.8rem;
      margin-top: 24px;
      padding-top: 16px;
      border-top: 1px solid var(--border);
    }}
    @media (max-width: 640px) {{
      .charts-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <header>
    <div class="header-top">
      <div>
        <h1>Dashboard de Métricas SQA — Sistema Kálamo</h1>
        <div class="subtitle">Evaluación Cuantitativa de Confiabilidad (ISO/IEC 25010) · IEEE 730 · ISO/IEC/IEEE 29119 · IEEE 1061</div>
      </div>
      <div class="verdict">VEREDICTO: NO CONFORME (ALTO RIESGO DE CONFIABILIDAD)</div>
    </div>
    <div class="meta-strip">
      <span class="meta-pill">Corte: {stats_data['cutoff_timestamp']}</span>
      <span class="meta-pill">Jira: Equipo 11 SQA (SCRUM) — Sin modificar</span>
      <span class="meta-pill">IDDP-C Oficial: 17.43 (7 módulos) · 8 comp. CSV: 15.25</span>
      <span class="meta-pill">PEARSON-E2 &amp; TR-IA-E2: Pendiente / En seguimiento</span>
    </div>
  </header>

  <main>
    <section>
      <div class="summary-strip" id="summary-strip"></div>
    </section>

    <section>
      <h2>1. Cuadro de Mando de KPIs con Semáforos y Brecha vs. Umbral</h2>
      <div class="filters">
        <select id="f-entrega">
          <option value="ALL">Todas las Entregas (22)</option>
          <option value="Entrega 1">Entrega 1 — Fase Estática (9)</option>
          <option value="Entrega 2">Entrega 2 — Código y Dinámica (13)</option>
        </select>
        <select id="f-tipo">
          <option value="ALL">Todos los Tipos</option>
          <option value="Producto">Producto</option>
          <option value="Proceso">Proceso</option>
          <option value="Proyecto">Proyecto</option>
        </select>
        <select id="f-semaforo">
          <option value="ALL">Todos los Semáforos</option>
          <option value="Rojo">Rojo</option>
          <option value="Verde">Verde</option>
          <option value="Pendiente / En seguimiento">Pendiente / En seguimiento</option>
          <option value="N/A">N/A</option>
        </select>
      </div>
      <div class="kpi-grid" id="kpi-grid"></div>
    </section>

    <section>
      <h2>2. Análisis Estadístico Visual (Pareto 80/20, Control p y Densidad de Defectos)</h2>
      <div id="offline-banner" class="note-box" style="display:none;">
        Chart.js no pudo cargarse (modo sin conexión). Los datos numéricos exactos siguen visibles en las tarjetas, la tabla maestra y los gráficos PNG en <code>entregables_metricas/graficos/</code>.
      </div>
      <div class="charts-grid">
        <div class="panel">
          <div class="panel-header">
            <h3>Análisis de Pareto (80/20) — Riesgo Ponderado (122 pts)</h3>
            <div>
              <button class="toggle-btn active" id="btn-par-mod" onclick="renderPareto('modules')">7 Módulos Oficiales</button>
              <button class="toggle-btn" id="btn-par-crit" onclick="renderPareto('criteria')">Criterios AF/DI/TF/RE</button>
            </div>
          </div>
          <div class="canvas-wrap"><canvas id="chart-pareto"></canvas></div>
          <div class="note-box">
            <strong>Lectura 80/20:</strong> Los 4 módulos principales (<em>Préstamo, Libro, Usuario, Frontend</em>) concentran <strong>76.23%</strong> (93/122 pts), y al incluir <em>Editorial</em> alcanzan <strong>84.43%</strong>. Por criterio, solo <code>AF-03</code> + <code>AF-02</code> explican el <strong>50.82%</strong> del riesgo.
          </div>
        </div>

        <div class="panel">
          <div class="panel-header">
            <h3>Gráfico de Control p — Proporción de Fallo por Unidad (N = 55, p̄ = 54.55%)</h3>
          </div>
          <div class="canvas-wrap"><canvas id="chart-p"></canvas></div>
          <div class="note-box">
            <strong>Control Estadístico:</strong> <code>0</code> puntos exceden 3σ (inmadurez sistémica centrada en 54.55%), pero <strong>3 unidades activan alerta 2σ–3σ</strong>: <em>Controladores/Advice</em> (100%) y <em>Frontend React</em> (100%) en límite superior crítico, y <em>UsuarioServiceImplTest</em> (20%) en límite inferior positivo.
          </div>
        </div>

        <div class="panel">
          <div class="panel-header">
            <h3>Densidad Comparada — Entrega 1 (NC/pág.) vs. Entrega 2 (Puntos por Módulo)</h3>
          </div>
          <div class="canvas-wrap"><canvas id="chart-density"></canvas></div>
          <div class="note-box">
            <strong>Nota Técnica IDDP-C:</strong> El indicador oficial usa <strong>7 módulos</strong> agrupando <code>Seguridad</code> + <code>GlobalExceptionHandler</code> en <em>Seguridad/Dashboard/Advice</em> (<strong>122 / 7 = 17.43</strong>; 6.05× vs. IDDP E1 = 2.88). Desagregando los 8 componentes del CSV resulta <strong>122 / 8 = 15.25</strong> (igualmente Rojo &gt; 2.50).
          </div>
        </div>

        <div class="panel">
          <div class="panel-header">
            <h3>Correlación — Panel Metodológico (PEARSON-E1/E2) y Exploratorio Real</h3>
          </div>
          <div class="corr-grid">
            <div class="stat-box">
              <div class="label">PEARSON-E1 (Histórico)</div>
              <div class="val" style="font-size:1.1rem;color:#cbd5e1;">No calculable (Var = 0)</div>
              <div class="sub">X = 1.5 h constantes en los 5 roles → s_X = 0 (indeterminado).</div>
            </div>
            <div class="stat-box">
              <div class="label">PEARSON-E2 &amp; TR-IA-E2</div>
              <div class="val" style="font-size:1.1rem;color:#fde047;">Pendiente / En seguimiento</div>
              <div class="sub">0s en Worklogs Jira SCRUM y bitácora IA E2 sin cierre.</div>
            </div>
          </div>
          <div class="canvas-wrap" style="height:215px;"><canvas id="chart-corr"></canvas></div>
          <div class="note-box">
            <strong>Exploratorio Real (8 unidades PU, n vs. d):</strong> Pearson <strong>r = 0.6674</strong> (p = 0.0706) · Spearman <strong>ρ = 0.7268</strong> (p = 0.0411, significativo α = 0.05). No sustituye a <code>PEARSON-E2</code>.
          </div>
        </div>
      </div>
    </section>

    <section>
      <h2>3. Tabla Maestra de los 22 Indicadores (Gobernanza y Brechas)</h2>
      <div style="overflow-x:auto;">
        <table>
          <thead>
            <tr>
              <th>Entrega</th>
              <th>ID</th>
              <th>Métrica</th>
              <th>Tipo</th>
              <th>Valor Medido</th>
              <th>Umbral Verde</th>
              <th>Brecha</th>
              <th>Semáforo</th>
              <th>Observación Técnica</th>
            </tr>
          </thead>
          <tbody id="metrics-tbody"></tbody>
        </table>
      </div>
    </section>
  </main>

  <footer>
    Generado automáticamente por <code>scripts_metricas/generar_dashboard_sqa.py</code> · Datos auditados sin modificaciones al código productivo ni a Jira SCRUM · Corte {stats_data['cutoff_timestamp']}
  </footer>

  <script>
    const SQA_DATA = {json_blob};

    function badgeClass(sem) {{
      if (sem === 'Verde') return 'b-Verde';
      if (sem === 'Amarillo') return 'b-Amarillo';
      if (sem === 'Rojo') return 'b-Rojo';
      if (sem === 'N/A') return 'b-NA';
      return 'b-Pendiente';
    }}

    function renderSummary() {{
      const m = SQA_DATA.metrics;
      const rojo = m.filter(x => x.semaforo === 'Rojo').length;
      const verde = m.filter(x => x.semaforo === 'Verde').length;
      const pend = m.filter(x => x.semaforo.startsWith('Pendiente')).length;
      const na = m.filter(x => x.semaforo === 'N/A').length;
      const items = [
        {{ label: 'Catálogo SQA', val: m.length, sub: '9 Entrega 1 · 13 Entrega 2', color: '#38bdf8' }},
        {{ label: 'Semáforo Rojo', val: rojo + ' (' + (rojo/m.length*100).toFixed(1) + '%)', sub: '100% métricas Producto en Rojo', color: '#ef4444' }},
        {{ label: 'Semáforo Verde', val: verde + ' (' + (verde/m.length*100).toFixed(1) + '%)', sub: 'Gobernanza, DRE, ITBED y SPI', color: '#22c55e' }},
        {{ label: 'Pendiente / N/A', val: pend + ' / ' + na, sub: 'PEARSON-E2, TR-IA-E2 / PEARSON-E1', color: '#eab308' }},
        {{ label: 'IDDP-C Oficial (7 mód.)', val: SQA_DATA.iddp_c_official.toFixed(2), sub: '122 pts / 7 mód. (8 comp.: 15.25)', color: '#f97316' }},
        {{ label: 'TAPD Unitarias (55 PU)', val: '45.45%', sub: '25 PASS · 28 FAIL · 2 ERROR', color: '#ef4444' }},
      ];
      document.getElementById('summary-strip').innerHTML = items.map(i => `
        <div class="stat-box">
          <div class="label">${{i.label}}</div>
          <div class="val" style="color:${{i.color}}">${{i.val}}</div>
          <div class="sub">${{i.sub}}</div>
        </div>
      `).join('');
    }}

    function renderMetrics() {{
      const fEnt = document.getElementById('f-entrega').value;
      const fTipo = document.getElementById('f-tipo').value;
      const fSem = document.getElementById('f-semaforo').value;
      const filtered = SQA_DATA.metrics.filter(m =>
        (fEnt === 'ALL' || m.entrega === fEnt) &&
        (fTipo === 'ALL' || m.tipo === fTipo) &&
        (fSem === 'ALL' || m.semaforo === fSem)
      );

      document.getElementById('kpi-grid').innerHTML = filtered.map(m => `
        <div class="kpi-card">
          <div class="kpi-head">
            <span class="kpi-id">${{m.id}} · ${{m.entrega}}</span>
            <span class="badge ${{badgeClass(m.semaforo)}}">${{m.semaforo}}</span>
          </div>
          <div class="kpi-name">${{m.nombre}}</div>
          <div class="kpi-val">${{m.valor}}</div>
          <div class="kpi-meta">
            <span>Meta: <strong>${{m.umbral}}</strong></span>
            <span>Brecha: <strong>${{m.brecha}}</strong></span>
          </div>
          <div class="kpi-note">${{m.nota}}</div>
        </div>
      `).join('');

      document.getElementById('metrics-tbody').innerHTML = filtered.map(m => `
        <tr>
          <td>${{m.entrega}}</td>
          <td><strong>${{m.id}}</strong></td>
          <td>${{m.nombre}}</td>
          <td>${{m.tipo}}</td>
          <td><strong>${{m.valor}}</strong></td>
          <td>${{m.umbral}}</td>
          <td>${{m.brecha}}</td>
          <td><span class="badge ${{badgeClass(m.semaforo)}}">${{m.semaforo}}</span></td>
          <td>${{m.nota}}</td>
        </tr>
      `).join('');
    }}

    let paretoChart = null;
    function renderPareto(mode) {{
      if (typeof Chart === 'undefined') return;
      document.getElementById('btn-par-mod').classList.toggle('active', mode === 'modules');
      document.getElementById('btn-par-crit').classList.toggle('active', mode === 'criteria');
      const rows = mode === 'modules' ? SQA_DATA.pareto_7_modules : SQA_DATA.pareto_criteria;
      const labels = rows.map(r => mode === 'modules' ? r.Modulo_Oficial_7 : r.Criterio_Principal);
      const pts = rows.map(r => r.Puntos_Ponderados);
      const cum = rows.map(r => +(r.Pct_Acum_Puntos * 100).toFixed(2));
      const colors = rows.map(r => r.Zona_Pareto.startsWith('Vital') ? 'rgba(239, 68, 68, 0.85)' : 'rgba(100, 116, 139, 0.75)');

      if (paretoChart) paretoChart.destroy();
      paretoChart = new Chart(document.getElementById('chart-pareto'), {{
        data: {{
          labels,
          datasets: [
            {{ type: 'bar', label: 'Puntos Ponderados', data: pts, backgroundColor: colors, yAxisID: 'y' }},
            {{ type: 'line', label: '% Acumulado', data: cum, borderColor: '#38bdf8', backgroundColor: '#38bdf8', borderWidth: 2.5, tension: 0.15, yAxisID: 'y1' }},
            {{ type: 'line', label: 'Corte 80%', data: labels.map(() => 80), borderColor: '#eab308', borderDash: [6, 4], pointRadius: 0, borderWidth: 1.5, yAxisID: 'y1' }}
          ]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{ legend: {{ labels: {{ color: '#cbd5e1' }} }} }},
          scales: {{
            x: {{ ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }},
            y: {{ position: 'left', ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }}, title: {{ display: true, text: 'Puntos (5C+3M+1m)', color: '#cbd5e1' }} }},
            y1: {{ position: 'right', min: 0, max: 110, ticks: {{ color: '#38bdf8' }}, grid: {{ drawOnChartArea: false }}, title: {{ display: true, text: '% Acumulado', color: '#38bdf8' }} }}
          }}
        }}
      }});
    }}

    function renderPChart() {{
      if (typeof Chart === 'undefined') return;
      const rows = SQA_DATA.p_chart_units.rows;
      const labels = ['UsuarioSvc','PrestamoSvc','LibroSvc','AutorSvc','EditorialSvc','DTO Valid.','WebSlice','Frontend'];
      const pj = rows.map(r => +(r.p_j * 100).toFixed(2));
      const pbar = rows.map(r => +(r.p_bar * 100).toFixed(2));
      const lcs3 = rows.map(r => +(r.LCS_3sigma * 100).toFixed(2));
      const lci3 = rows.map(r => +(r.LCI_3sigma * 100).toFixed(2));
      const lcs2 = rows.map(r => +(r.LCS_2sigma * 100).toFixed(2));
      const ptColors = rows.map(r => r.Estado_Control.includes('Alerta') ? '#eab308' : '#38bdf8');

      new Chart(document.getElementById('chart-p'), {{
        type: 'line',
        data: {{
          labels,
          datasets: [
            {{ label: 'p_j (%)', data: pj, borderColor: '#38bdf8', backgroundColor: ptColors, pointRadius: 6, borderWidth: 2.2 }},
            {{ label: 'Línea Central p̄ (54.55%)', data: pbar, borderColor: '#22c55e', pointRadius: 0, borderWidth: 1.8 }},
            {{ label: 'LCS (3σ)', data: lcs3, borderColor: '#ef4444', borderDash: [6, 4], stepped: 'middle', pointRadius: 0, borderWidth: 1.4 }},
            {{ label: 'LCI (3σ)', data: lci3, borderColor: '#ef4444', borderDash: [6, 4], stepped: 'middle', pointRadius: 0, borderWidth: 1.4 }},
            {{ label: 'Alerta (2σ)', data: lcs2, borderColor: '#eab308', borderDash: [3, 3], stepped: 'middle', pointRadius: 0, borderWidth: 1.3 }}
          ]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{ legend: {{ labels: {{ color: '#cbd5e1' }} }} }},
          scales: {{
            x: {{ ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }},
            y: {{ min: 0, max: 112, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }}, title: {{ display: true, text: 'Proporción de Fallo (%)', color: '#cbd5e1' }} }}
          }}
        }}
      }});
    }}

    function renderDensity() {{
      if (typeof Chart === 'undefined') return;
      const mods = SQA_DATA.pareto_7_modules;
      new Chart(document.getElementById('chart-density'), {{
        type: 'bar',
        data: {{
          labels: mods.map(m => m.Modulo_Oficial_7),
          datasets: [
            {{ label: 'Puntos Ponderados E2 (5C+3M+1m)', data: mods.map(m => m.Puntos_Ponderados), backgroundColor: mods.map(m => m.Puntos_Ponderados >= 17 ? 'rgba(239,68,68,0.85)' : 'rgba(249,115,22,0.85)') }},
            {{ type: 'line', label: 'IDDP-C Oficial (17.43)', data: mods.map(() => 17.43), borderColor: '#38bdf8', borderDash: [5, 4], pointRadius: 0, borderWidth: 2 }},
            {{ type: 'line', label: 'IDDP E1 DAS (2.88)', data: mods.map(() => 2.88), borderColor: '#eab308', borderDash: [3, 3], pointRadius: 0, borderWidth: 1.8 }}
          ]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{ legend: {{ labels: {{ color: '#cbd5e1' }} }} }},
          scales: {{
            x: {{ ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }},
            y: {{ ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }}, title: {{ display: true, text: 'Puntos Ponderados', color: '#cbd5e1' }} }}
          }}
        }}
      }});
    }}

    function renderCorr() {{
      if (typeof Chart === 'undefined') return;
      const rows = SQA_DATA.p_chart_units.rows;
      new Chart(document.getElementById('chart-corr'), {{
        type: 'scatter',
        data: {{
          datasets: [{{
            label: 'Unidades PU (X = casos n, Y = defectos d)',
            data: rows.map(r => ({{ x: r.n, y: r.defectos, name: r.Unidad }})),
            backgroundColor: '#38bdf8',
            pointRadius: 6
          }}]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{
            legend: {{ labels: {{ color: '#cbd5e1' }} }},
            tooltip: {{
              callbacks: {{
                label: ctx => `${{ctx.raw.name}}: n=${{ctx.raw.x}}, d=${{ctx.raw.y}}`
              }}
            }}
          }},
          scales: {{
            x: {{ title: {{ display: true, text: 'Tamaño de Suite (n)', color: '#cbd5e1' }}, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }},
            y: {{ title: {{ display: true, text: 'Defectos Confirmados (d)', color: '#cbd5e1' }}, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }}
          }}
        }}
      }});
    }}

    renderSummary();
    renderMetrics();
    ['f-entrega', 'f-tipo', 'f-semaforo'].forEach(id => document.getElementById(id).addEventListener('change', renderMetrics));

    if (typeof Chart === 'undefined') {{
      document.getElementById('offline-banner').style.display = 'block';
    }} else {{
      renderPareto('modules');
      renderPChart();
      renderDensity();
      renderCorr();
    }}
  </script>
</body>
</html>
"""
    HTML_OUT.write_text(html, encoding="utf-8")


def generate_github_readme(stats_data: Dict[str, Any]) -> None:
    mods = stats_data["pareto_7_modules"]
    p_rows = stats_data["p_chart_units"]["rows"]
    corr = stats_data["correlations"]

    lines: List[str] = [
        "# Cuadro de Mando de Métricas SQA — Sistema Kálamo (ISO/IEC 25010)",
        "",
        f"> **Fecha de corte:** `{stats_data['cutoff_timestamp']}` | **Veredicto:** **NO CONFORME (Alto Riesgo de Confiabilidad)** | **Jira Auditado:** `Equipo 11 SQA (SCRUM)` *(solo lectura; Fase 2B pausada)*",
        "",
        "## Entregables Auditables en esta Carpeta",
        "",
        "| Archivo | Descripción |",
        "| :--- | :--- |",
        "| [`dashboard_metricas.html`](./dashboard_metricas.html) | Dashboard interactivo autocontenido (filtros por entrega/tipo/semáforo, Pareto 80/20, Gráfico $p$, Densidad y Correlación) |",
        f"| [`Libro_Maestro_Metricas_SQA_Kalamo_{CUTOFF_DATE}.xlsx`](./Libro_Maestro_Metricas_SQA_Kalamo_{CUTOFF_DATE}.xlsx) | Libro Excel maestro con 6 hojas vinculadas (`527` fórmulas dinámicas), semáforos condicionales y gráficos incrustados |",
        f"| [`Informe_Estadistico_Metricas_SQA_Kalamo_{CUTOFF_DATE}.md`](./Informe_Estadistico_Metricas_SQA_Kalamo_{CUTOFF_DATE}.md) | Informe estadístico formal (IEEE 730 / ISO 25010 / ISO 29119 / IEEE 1061), sincronización pendiente en Jira y plan de acción por rol |",
        f"| [`resumen_estadistico_{CUTOFF_DATE}.json`](./resumen_estadistico_{CUTOFF_DATE}.json) | Salida numérica reproducible generada por `scripts_metricas/procesar_metricas_sqa.py` |",
        "",
        "---",
        "",
        "## 1. Semáforo de KPIs SQA (22 Indicadores: Entrega 1 + Entrega 2)",
        "",
        f"![Semáforo de KPIs SQA](./graficos/semaforo_kpis_{CUTOFF_DATE}.png)",
        "",
        "| Entrega | ID | Indicador | Valor Real | Umbral Verde | Brecha | Semáforo |",
        "| :--- | :---: | :--- | :---: | :---: | :---: | :---: |",
    ]
    for m in METRICS_CATALOG:
        lines.append(f"| {m['entrega']} | `{m['id']}` | {m['nombre']} | **{m['valor']}** | `{m['umbral']}` | `{m['brecha']}` | **{m['semaforo']}** |")

    lines.extend([
        "",
        "> **Reglas de Gobernanza aplicadas:** `PEARSON-E2` y `TR-IA-E2` se mantienen explícitamente como **`Pendiente / En seguimiento`** (cero valores estimados o inventados). `IDDP-C` se calcula con el denominador oficial de **7 módulos** (`122 / 7 = 17.43`); desagregando los **8 componentes** literales del CSV resulta `122 / 8 = 15.25` (igualmente **Rojo > 2.50**).",
        "",
        "---",
        "",
        "## 2. Análisis de Pareto (80/20) — Riesgo Ponderado por Módulo",
        "",
        f"![Análisis de Pareto 80/20](./graficos/pareto_modulos_{CUTOFF_DATE}.png)",
        "",
        "| Módulo Oficial (7) | Defectos | Puntos Ponderados (`5C+3M+1m`) | % del Riesgo | % Acumulado | Zona Pareto |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for m in mods:
        lines.append(
            f"| **{m['Modulo_Oficial_7']}** | {int(m['Frecuencia'])} | **{int(m['Puntos_Ponderados'])}** | {m['Pct_Puntos']*100:.2f}% | **{m['Pct_Acum_Puntos']*100:.2f}%** | {m['Zona_Pareto']} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 3. Gráfico de Control Estadístico $p$ ($N = 55$ pruebas, $D = 30$ defectos, $\\bar{p} = 54.55\\%$)",
        "",
        f"![Gráfico de Control p](./graficos/grafico_p_confiabilidad_{CUTOFF_DATE}.png)",
        "",
        "| Unidad Auditada | $n_j$ | $d_j$ | $p_j$ (%) | $LCI_{3\\sigma}$ | $LCS_{3\\sigma}$ | $LCS_{2\\sigma}$ | Estado Estadístico |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ])
    for r in p_rows:
        lines.append(
            f"| `{r['Unidad']}` | {int(r['n'])} | {int(r['defectos'])} | **{r['p_j']*100:.2f}%** | {r['LCI_3sigma']*100:.2f}% | {r['LCS_3sigma']*100:.2f}% | {r['LCS_2sigma']*100:.2f}% | {r['Estado_Control']} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 4. Comparativa de Densidad de Defectos y Subcaracterísticas ISO/IEC 25010",
        "",
        f"![Densidad de Defectos Comparada](./graficos/densidad_defectos_{CUTOFF_DATE}.png)",
        "",
        f"![Comparativa por Subcaracterística ISO 25010](./graficos/comparativa_subcaracteristicas_{CUTOFF_DATE}.png)",
        "",
        "---",
        "",
        "## 5. Correlación Esfuerzo vs. Hallazgos y Gobernanza",
        "",
        f"* **`PEARSON-E1` (Referencia histórica):** `{corr['pearson_e1_edge_case']['status']}` ($\\text{{Var}}(X) = {corr['pearson_e1_edge_case']['var_x']}$).",
        f"* **`PEARSON-E2` (Iteración 2):** **`Pendiente / En seguimiento`** (`0s` registrados en Worklogs de Jira `SCRUM` al corte `05/12/2026`).",
        "* **`TR-IA-E2` (Gobernanza IA):** **`Pendiente / En seguimiento`** (a la espera del cierre de la bitácora del Escriba-Auditor).",
        f"* **Análisis exploratorio real (8 unidades de prueba, tamaño de suite $n$ vs. defectos $d$):** Pearson $r = {corr['exploratory_suite_size_vs_defects']['pearson_r']}$ ($p = {corr['exploratory_suite_size_vs_defects']['pearson_p_value']}$) · Spearman $\\rho = {corr['exploratory_suite_size_vs_defects']['spearman_rho']}$ ($p = {corr['exploratory_suite_size_vs_defects']['spearman_p_value']}$).",
        "",
        "---",
        "",
        "### Reproducción del Pipeline",
        "",
        "```bash",
        "python scripts_metricas/procesar_metricas_sqa.py",
        "python scripts_metricas/generar_dashboard_sqa.py",
        "```",
        "",
    ])
    README_OUT.write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    if not STATS_JSON.is_file():
        raise FileNotFoundError(f"No se encontró {STATS_JSON}. Ejecute primero scripts_metricas/procesar_metricas_sqa.py")
    with STATS_JSON.open("r", encoding="utf-8") as fh:
        stats_data = json.load(fh)

    charts = generate_additional_hd_charts(stats_data)
    generate_html_dashboard(stats_data)
    generate_github_readme(stats_data)

    print("=== DASHBOARD SQA GENERADO EXITOSAMENTE ===")
    print(f"HTML Interactivo: {HTML_OUT} ({HTML_OUT.stat().st_size} bytes)")
    print(f"README GitHub:    {README_OUT} ({README_OUT.stat().st_size} bytes)")
    for k, p in charts.items():
        print(f"Grafico HD ({k}): {p} ({p.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
