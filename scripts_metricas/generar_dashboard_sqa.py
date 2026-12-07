#!/usr/bin/env python3
"""Generador Automático del Dashboard SQA, Gráficos HD, README e Informe Estadístico.

Consume exclusivamente los resultados reales y auditados producidos por
`scripts_metricas/procesar_metricas_sqa.py` (`entregables_metricas/resumen_estadistico_2026-12-05.json`)
y genera automáticamente:
1. Gráficos HD adicionales (200 DPI) en `entregables_metricas/graficos/`:
   - `densidad_defectos_2026-12-05.png`
   - `semaforo_kpis_2026-12-05.png`
2. Dashboard Interactivo autocontenido (GitHub Pages): `entregables_metricas/dashboard_metricas.html`
3. Vista Nativa Ejecutiva para GitHub: `entregables_metricas/README.md`
4. Informe Estadístico Formal ISO/IEC/IEEE 15289: `entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md`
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
REPORT_OUT = OUT_DIR / f"Informe_Estadistico_Metricas_SQA_Kalamo_{CUTOFF_DATE}.md"

PAGES_URL = "https://freddybit.github.io/sqa-project/"
JIRA_URL = "https://freddyfernandezat.atlassian.net/jira/software/projects/SCRUM/boards/1"
CONFLUENCE_PACS_URL = "https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3670018"
GITHUB_REPO_URL = "https://github.com/freddybit/sqa-project"

E1_DENSITY = [
    {"artefacto": "Brief (6 págs)", "nc": 3, "densidad": 0.50},
    {"artefacto": "ERS (8 págs)", "nc": 16, "densidad": 2.00},
    {"artefacto": "DAS (20 págs)", "nc": 7, "densidad": 0.35},
    {"artefacto": "Global E1 (34 págs)", "nc": 26, "densidad": 0.76},
]


def generate_additional_hd_charts(stats_data: Dict[str, Any]) -> Dict[str, Path]:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9.5, "axes.edgecolor": "#CBD5E1", "axes.linewidth": 0.8})

    metrics = stats_data["metrics_catalog"]
    iddp_c = stats_data["iddp_c_official_7_modules"]
    iddp_c_8 = stats_data["iddp_c_raw_8_components"]
    total_pts = stats_data["total_weighted_points"]
    total_def = stats_data["dynamic_phase"]["total_confirmed_defects"]

    # 1) Densidad de Defectos Comparada (E1 Documental + E2 7 Módulos Oficiales con 32 DEF)
    dens_path = CHARTS_DIR / f"densidad_defectos_{CUTOFF_DATE}.png"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.7), dpi=200)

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

    mods = stats_data["pareto_7_modules"]
    m_labels = [m["Modulo_Oficial_7"] for m in mods]
    m_pts = [m["Puntos_Ponderados"] for m in mods]
    m_freq = [m["Frecuencia"] for m in mods]
    m_colors = ["#B91C1C" if p >= iddp_c else "#EA580C" for p in m_pts]
    y_pos = np.arange(len(m_labels))
    b2 = ax2.barh(y_pos, m_pts, color=m_colors, height=0.6, alpha=0.9)
    ax2.invert_yaxis()
    ax2.axvline(iddp_c, color="#1D4ED8", linestyle="-.", linewidth=1.6, label=f"IDDP-C Oficial ({total_def} DEF) = {iddp_c:.2f}")
    ax2.axvline(1.00, color="#059669", linestyle="--", linewidth=1.3, label="Umbral Verde (<= 1.00)")
    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(m_labels)
    ax2.set_xlabel("Puntos Ponderados de Riesgo (5×Crít + 3×May + 1×Men)")
    ax2.set_xlim(0, 44)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    for bar, pts, freq in zip(b2, m_pts, m_freq):
        ax2.text(bar.get_width() + 0.6, bar.get_y() + bar.get_height() / 2, f"{int(pts)} pts ({int(freq)} def.)", va="center", fontsize=8.2, fontweight="bold")
    ax2.set_title(f"Entrega 2 — Riesgo Ponderado ({total_def} DEF = {total_pts} pts)", fontweight="bold", pad=10)
    ax2.legend(loc="lower right", fontsize=8)

    fig.suptitle(f"Comparativa de Densidad de Defectos — E1 vs. E2 (IDDP-C = {iddp_c:.2f} | 8 comp. CSV = {iddp_c_8:.2f} | Base 30 PU = 17.43)", fontweight="bold", fontsize=11.0, y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(dens_path)
    plt.close(fig)

    # 2) Semáforo de KPIs SQA (23 métricas: 14 Rojo, 8 Verde, 0 Pendiente, 1 N/A)
    sem_path = CHARTS_DIR / f"semaforo_kpis_{CUTOFF_DATE}.png"
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.8, 5.0), dpi=200, gridspec_kw={"width_ratios": [1.0, 1.55]})

    raw_counts = {
        "Rojo": sum(1 for m in metrics if m["semaforo"] == "Rojo"),
        "Verde": sum(1 for m in metrics if m["semaforo"] == "Verde"),
        "Amarillo": sum(1 for m in metrics if m["semaforo"] == "Amarillo"),
        "Pendiente": sum(1 for m in metrics if m["semaforo"].startswith("Pendiente")),
        "N/A": sum(1 for m in metrics if m["semaforo"] == "N/A"),
    }
    counts = {k: v for k, v in raw_counts.items() if v > 0}
    palette = {"Rojo": "#DC2626", "Verde": "#16A34A", "Amarillo": "#EAB308", "Pendiente": "#64748B", "N/A": "#94A3B8"}
    total_kpis = len(metrics)
    labels_pie = [f"{k}\n({v} | {v/total_kpis*100:.1f}%)" for k, v in counts.items()]
    colors_pie = [palette[k] for k in counts.keys()]
    ax1.pie(
        list(counts.values()),
        labels=labels_pie,
        colors=colors_pie,
        startangle=135,
        wedgeprops={"width": 0.45, "edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 8.6, "fontweight": "bold"},
    )
    ax1.text(0, 0, f"{total_kpis}\nMétricas\nSQA", ha="center", va="center", fontsize=11, fontweight="bold", color="#1E293B")
    ax1.set_title("Distribución Semafórica (E1 + E2 | 0 Pendientes)", fontweight="bold", pad=10)

    e2_ids = ["ICCC-INS", "ICCC-WT", "TERN-G", "CCLC", "TAPD", "TTFA", "CCLC-BACKEND", "TR-IA-E2", "PEARSON-E2", "DRE", "ITBED", "ICEP"]
    e2_items = [next(m for m in metrics if m["id"] == mid) for mid in e2_ids]
    y_k = np.arange(len(e2_items))
    vals_k = [float(m["valor_num"]) for m in e2_items]
    metas_k = [float(m["umbral_num"]) for m in e2_items]
    cols_k = ["#16A34A" if m["semaforo"] == "Verde" else ("#EAB308" if m["semaforo"] == "Amarillo" else "#DC2626") for m in e2_items]

    ax2.barh(y_k, metas_k, color="#E2E8F0", height=0.64, label="Umbral Meta Verde (%)")
    ax2.barh(y_k, vals_k, color=cols_k, height=0.44, alpha=0.92, label="Valor Real Medido (%)")
    ax2.set_yticks(y_k)
    ax2.set_yticklabels([m["id"] for m in e2_items], fontweight="bold", fontsize=8.5)
    ax2.set_xlabel("Escala Porcentual (% / r×100 para PEARSON-E2)")
    ax2.set_xlim(0, 122)
    ax2.grid(axis="x", linestyle="--", alpha=0.35)
    for idx, (m, val, meta) in enumerate(zip(e2_items, vals_k, metas_k)):
        lbl = f"r={val/100:.4f} / 0.70" if m["id"] == "PEARSON-E2" else (f"{val:.2f}% (10-30%)" if m["id"] == "TR-IA-E2" else f"{val:.1f}% / {meta:.0f}%")
        ax2.text(max(val, meta) + 1.5, idx, lbl, va="center", fontsize=7.8, fontweight="bold", color="#1E293B")
    ax2.set_title("Entrega 2 — Valor Real vs. Meta Verde (KPIs clave + IA + JaCoCo)", fontweight="bold", pad=10)
    ax2.legend(loc="lower right", fontsize=8)

    fig.suptitle(f"Cuadro de Mando Semafórico SQA — Sistema Kálamo ({stats_data['cutoff_timestamp']})", fontweight="bold", fontsize=11.3, y=0.99)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(sem_path)
    plt.close(fig)

    return {"densidad": dens_path, "semaforo": sem_path}


def generate_html_dashboard(stats_data: Dict[str, Any]) -> None:
    metrics = stats_data["metrics_catalog"]
    dyn = stats_data["dynamic_phase"]
    cov = stats_data["coverage"]
    ai = stats_data["ai_governance"]
    corr = stats_data["correlations"]

    payload = {
        "cutoff_timestamp": stats_data["cutoff_timestamp"],
        "historical_baseline_cutoff": stats_data["historical_baseline_cutoff"],
        "jira_project": "Equipo 11 SQA (SCRUM) — 92 ítems (89 activos) / 53.5 h en Worklogs",
        "iddp_c_official": stats_data["iddp_c_official_7_modules"],
        "iddp_c_raw_8": stats_data["iddp_c_raw_8_components"],
        "unit_baseline_iddp_c": stats_data["unit_baseline_30def_iddp_c_7_modules"],
        "total_weighted_points": stats_data["total_weighted_points"],
        "metrics": metrics,
        "e1_density": E1_DENSITY,
        "pareto_7_modules": stats_data["pareto_7_modules"],
        "pareto_8_components": stats_data["pareto_8_components"],
        "pareto_criteria": stats_data["pareto_criteria"],
        "p_chart_dynamic": stats_data["p_chart_dynamic_consolidated"],
        "p_chart_units": stats_data["p_chart_units"],
        "p_chart_sub": stats_data["p_chart_subcharacteristics_pu"],
        "correlations": corr,
        "dynamic_phase": dyn,
        "coverage": cov,
        "ai_governance": ai,
    }
    json_blob = json.dumps(payload, ensure_ascii=False)

    be_tot = cov["backend_jacoco_total"]
    be_unit = cov["backend_jacoco_unit"]
    fe = cov["frontend_jest"]

    pkg_rows_list = []
    for p in be_tot["by_package"]:
        br_pct_str = f"{p['branches_pct']:.2f}%" if p["branches_pct"] is not None else "—"
        pkg_rows_list.append(
            f"<tr><td><code>{p['package']}</code></td><td>{p['classes']}</td>"
            f"<td>{p['lines_covered']} / {p['lines_total']}</td>"
            f"<td><strong>{p['lines_pct']:.2f}%</strong></td>"
            f"<td>{p['branches_covered']} / {p['branches_total']} ({br_pct_str})</td></tr>"
        )
    pkg_rows_html = "\n".join(pkg_rows_list)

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
    a {{ color: var(--blue); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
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
      background: rgba(15, 23, 42, 0.72);
      border: 1px solid var(--border);
      padding: 4px 11px;
      border-radius: 999px;
    }}
    .nav-links {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 12px;
    }}
    .nav-btn {{
      background: rgba(56, 189, 248, 0.14);
      border: 1px solid rgba(56, 189, 248, 0.45);
      color: #bae6fd;
      padding: 5px 12px;
      border-radius: 6px;
      font-size: 0.8rem;
      font-weight: 600;
    }}
    main {{
      max-width: 1420px;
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
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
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
    .stat-box .val {{ font-size: 1.58rem; font-weight: 800; margin-top: 4px; }}
    .stat-box .sub {{ font-size: 0.79rem; color: var(--muted); margin-top: 3px; }}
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
    .kpi-val {{ font-size: 1.22rem; font-weight: 800; }}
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
      border-left: 3px solid var(--blue);
      padding: 10px 14px;
      border-radius: 6px;
      font-size: 0.83rem;
      color: #e2e8f0;
      margin-top: 12px;
    }}
    .corr-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 12px;
      margin-bottom: 14px;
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
        <div class="subtitle">Monitor en Tiempo Real · Confiabilidad (ISO/IEC 25010) · ISO/IEC/IEEE 29119 · ISO/IEC 25059 &amp; 42001 · IEEE 730</div>
      </div>
      <div class="verdict">VEREDICTO SUT: NO CONFORME · ECOSISTEMA SQA: 100% OPERATIVO</div>
    </div>
    <div class="meta-strip">
      <span class="meta-pill">Actualizado: {stats_data['cutoff_timestamp']}</span>
      <span class="meta-pill">85 Pruebas Dinámicas ({dyn['passed']} PASS / {dyn['failed']} FAIL / {dyn['errors']} ERR)</span>
      <span class="meta-pill">CCLC Backend JaCoCo: {be_tot['lines_pct']:.2f}% ({be_tot['lines_covered']}/{be_tot['lines_total']})</span>
      <span class="meta-pill">TR-IA-E2: {ai['tr_ia_e2_pct']:.2f}% ({ai['rejected']}/{ai['evaluated']}) · Verde</span>
      <span class="meta-pill">PEARSON-E2: r = {corr['pearson_e2_r']:.4f} ({corr['pearson_e2']['total_hours']:.1f} h) · Verde</span>
      <span class="meta-pill">IDDP-C (32 DEF): {stats_data['iddp_c_official_7_modules']:.2f}</span>
    </div>
    <div class="nav-links">
      <a class="nav-btn" href="{GITHUB_REPO_URL}" target="_blank" rel="noopener">GitHub Repo SQA</a>
      <a class="nav-btn" href="{GITHUB_REPO_URL}/actions" target="_blank" rel="noopener">GitHub Actions CI/CD</a>
      <a class="nav-btn" href="{JIRA_URL}" target="_blank" rel="noopener">Tablero Jira SCRUM</a>
      <a class="nav-btn" href="{CONFLUENCE_PACS_URL}" target="_blank" rel="noopener">Confluence PACS (Anexos A–F)</a>
      <a class="nav-btn" href="./resumen_estadistico_2026-12-05.json" target="_blank" rel="noopener">JSON Estadístico</a>
      <a class="nav-btn" href="./Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx" target="_blank" rel="noopener">Excel Maestro (.xlsx)</a>
    </div>
  </header>

  <main>
    <section>
      <div class="summary-strip" id="summary-strip"></div>
    </section>

    <section>
      <h2>1. Cuadro de Mando de KPIs con Semáforos y Brecha vs. Umbral (23 Indicadores)</h2>
      <div class="filters">
        <select id="f-entrega">
          <option value="ALL">Todas las Entregas (23)</option>
          <option value="Entrega 1">Entrega 1 — Fase Estática (9)</option>
          <option value="Entrega 2">Entrega 2 — Código, Dinámica e IA (14)</option>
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
          <option value="Amarillo">Amarillo</option>
          <option value="N/A">N/A</option>
        </select>
      </div>
      <div class="kpi-grid" id="kpi-grid"></div>
    </section>

    <section>
      <h2>2. Fase Dinámica Integral (85 Casos) y Cobertura JaCoCo / Jest</h2>
      <div class="charts-grid">
        <div class="panel">
          <div class="panel-header">
            <h3>Resultados por Nivel de Prueba ISO/IEC/IEEE 29119 (85 Casos)</h3>
          </div>
          <div class="canvas-wrap" style="height:260px;"><canvas id="chart-levels"></canvas></div>
          <div style="overflow-x:auto;margin-top:12px;">
            <table>
              <thead><tr><th>Nivel</th><th>Ejecutadas</th><th>PASS</th><th>FAIL</th><th>ERROR</th><th>Aprobación</th></tr></thead>
              <tbody>
                <tr><td><strong>Unitarias (PU-01..55)</strong></td><td>{dyn['unit_tests']['total']}</td><td>{dyn['unit_tests']['passed']}</td><td>{dyn['unit_tests']['failed']}</td><td>{dyn['unit_tests']['errors']}</td><td><strong>{dyn['unit_tests']['pass_rate_pct']:.2f}%</strong></td></tr>
                <tr><td><strong>Integración PostgreSQL (PI-01..20)</strong></td><td>{dyn['integration_tests']['total']}</td><td>{dyn['integration_tests']['passed']}</td><td>{dyn['integration_tests']['failed']}</td><td>{dyn['integration_tests'].get('errors',0)}</td><td><strong>{dyn['integration_tests']['pass_rate_pct']:.2f}%</strong></td></tr>
                <tr><td><strong>Sistema E2E Playwright (PS-01..10)</strong></td><td>{dyn['system_e2e_tests']['total']}</td><td>{dyn['system_e2e_tests']['passed']}</td><td>{dyn['system_e2e_tests']['failed']}</td><td>{dyn['system_e2e_tests'].get('errors',0)}</td><td><strong>{dyn['system_e2e_tests']['pass_rate_pct']:.2f}%</strong></td></tr>
                <tr style="background:rgba(56,189,248,0.12);"><td><strong>TOTAL FASE DINÁMICA</strong></td><td><strong>{dyn['total_dynamic_tests']}</strong></td><td><strong>{dyn['passed']}</strong></td><td><strong>{dyn['failed']}</strong></td><td><strong>{dyn['errors']}</strong></td><td><strong>{dyn['global_pass_rate_pct']:.2f}%</strong></td></tr>
              </tbody>
            </table>
          </div>
        </div>

        <div class="panel">
          <div class="panel-header">
            <h3>Cobertura Real Backend (JaCoCo) y Frontend (Jest)</h3>
          </div>
          <div class="corr-grid">
            <div class="stat-box">
              <div class="label">CCLC-BACKEND (Unit + Int)</div>
              <div class="val" style="color:#f97316;">{be_tot['lines_pct']:.2f}%</div>
              <div class="sub">{be_tot['lines_covered']}/{be_tot['lines_total']} líneas · {be_tot['branches_pct']:.2f}% ramas (PU solas: {be_unit['lines_pct']:.2f}%)</div>
            </div>
            <div class="stat-box">
              <div class="label">CCLC Frontend (Jest)</div>
              <div class="val" style="color:#ef4444;">{fe['statements']['pct']:.2f}%</div>
              <div class="sub">{fe['statements']['covered']}/{fe['statements']['total']} Stmts · {fe['branches']['pct']:.2f}% Branches</div>
            </div>
          </div>
          <div style="overflow-x:auto;">
            <table>
              <thead><tr><th>Paquete Backend (JaCoCo)</th><th>Clases</th><th>Líneas</th><th>% CCLC</th><th>Ramas</th></tr></thead>
              <tbody>{pkg_rows_html}</tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <section>
      <h2>3. Análisis Estadístico Visual (Pareto 80/20, Control p, Densidad y PEARSON-E2 / IA)</h2>
      <div id="offline-banner" class="note-box" style="display:none;">
        Chart.js no pudo cargarse (modo sin conexión). Los datos numéricos exactos siguen visibles en las tarjetas, tablas y gráficos PNG en <code>entregables_metricas/graficos/</code>.
      </div>
      <div class="charts-grid">
        <div class="panel">
          <div class="panel-header">
            <h3>Análisis de Pareto (80/20) — Riesgo Ponderado ({stats_data['total_weighted_points']} pts / 32 DEF)</h3>
            <div>
              <button class="toggle-btn active" id="btn-par-mod" onclick="renderPareto('modules')">7 Módulos Oficiales</button>
              <button class="toggle-btn" id="btn-par-crit" onclick="renderPareto('criteria')">Criterios AF/DI/TF/RE</button>
            </div>
          </div>
          <div class="canvas-wrap"><canvas id="chart-pareto"></canvas></div>
          <div class="note-box">
            <strong>Lectura 80/20 (32 DEF):</strong> Al integrar <code>DEF-31</code> y <code>DEF-32</code> (ambos críticos), <em>Seguridad/Dashboard/Advice</em> asciende al 3.er lugar (20 pts). Junto a <em>Préstamo</em> (35), <em>Libro</em> (22), <em>Usuario</em> (19) y <em>Frontend</em> (17) concentran el <strong>85.61%</strong> del riesgo ponderado.
          </div>
        </div>

        <div class="panel">
          <div class="panel-header">
            <h3>Gráfico de Control p Consolidado (N = {dyn['total_dynamic_tests']} pruebas, p̄ = 56.47%)</h3>
          </div>
          <div class="canvas-wrap"><canvas id="chart-p"></canvas></div>
          <div class="note-box">
            <strong>Control Estadístico:</strong> Ningún punto rompe 3σ (inmadurez sistémica centrada en 56.47%). Las capas frontera <em>WebSlice</em> (100%), <em>Frontend</em> (100%) e <em>Integración PI</em> (65%) permanecen sobre la línea central, mientras <em>UsuarioServiceImplTest</em> (20%) destaca en alerta inferior positiva (&lt; 2σ).
          </div>
        </div>

        <div class="panel">
          <div class="panel-header">
            <h3>Densidad Comparada — Entrega 1 (NC/pág.) vs. Entrega 2 (Puntos por Módulo)</h3>
          </div>
          <div class="canvas-wrap"><canvas id="chart-density"></canvas></div>
          <div class="note-box">
            <strong>Evolución IDDP-C:</strong> De <strong>2.88</strong> en DAS (E1) a <strong>17.43</strong> en línea base PU (30 DEF) y <strong>{stats_data['iddp_c_official_7_modules']:.2f}</strong> al incorporar los 2 defectos arquitectónicos de integración (<strong>132 pts / 7 módulos</strong>; 8 componentes CSV: {stats_data['iddp_c_raw_8_components']:.2f}).
          </div>
        </div>

        <div class="panel">
          <div class="panel-header">
            <h3>Correlación Real PEARSON-E2 (r = {corr['pearson_e2_r']:.4f}) &amp; Gobernanza IA (TR-IA-E2 = {ai['tr_ia_e2_pct']:.2f}%)</h3>
            <div>
              <button class="toggle-btn active" id="btn-corr-jira" onclick="renderCorr('jira')">Worklogs Jira (53.5 h)</button>
              <button class="toggle-btn" id="btn-corr-units" onclick="renderCorr('units')">Suites PU (n vs d)</button>
            </div>
          </div>
          <div class="corr-grid">
            <div class="stat-box">
              <div class="label">PEARSON-E2 (Worklogs Jira)</div>
              <div class="val" style="font-size:1.15rem;color:#4ade80;">r = {corr['pearson_e2_r']:.4f} (Verde)</div>
              <div class="sub">53.5 h / 5 roles · p = {corr['pearson_e2']['pearson_p_value']:.4f} · Var(X) = {corr['pearson_e2']['var_x']:.2f}</div>
            </div>
            <div class="stat-box">
              <div class="label">TR-IA-E2 (Auditoría IA)</div>
              <div class="val" style="font-size:1.15rem;color:#4ade80;">{ai['tr_ia_e2_pct']:.2f}% ({ai['rejected']}/{ai['evaluated']})</div>
              <div class="sub">Banda 10%–30% · TIH-IA: {ai['tih_ia_e2_pct']:.2f}% ({ai['modified']} mod. + {ai['rejected']} rech.)</div>
            </div>
          </div>
          <div class="canvas-wrap" style="height:215px;"><canvas id="chart-corr"></canvas></div>
          <div class="note-box">
            <strong>Validación Estadística y Humana:</strong> <code>PEARSON-E2</code> supera el umbral <code>&gt;= 0.70</code> (<code>r = 0.9193</code>; sensibilidad 32 DEF: <code>r = {corr['pearson_e2_sensitivity_32def']['pearson_r']:.4f}</code>) frente a <code>PEARSON-E1</code> indeterminado (Var=0). En gobernanza IA, <code>TR-IA-E2 = 21.05%</code> mantiene consistencia con E1 (<code>21.21%</code>) evitando <em>automation bias</em>.
          </div>
        </div>
      </div>
    </section>

    <section>
      <h2>4. Tabla Maestra de los 23 Indicadores (Gobernanza y Brechas)</h2>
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
    Generado automáticamente por <code>scripts_metricas/generar_dashboard_sqa.py</code> · Datos auditados (0 cambios al SUT) · Corte {stats_data['cutoff_timestamp']}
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
      const d = SQA_DATA.dynamic_phase;
      const be = SQA_DATA.coverage.backend_jacoco_total;
      const ai = SQA_DATA.ai_governance;
      const r = SQA_DATA.correlations.pearson_e2_r;

      const items = [
        {{ label: 'Catálogo SQA (0 Pend.)', val: m.length + ' KPIs', sub: verde + ' Verde · ' + rojo + ' Rojo · ' + na + ' N/A · ' + pend + ' Pend.', color: '#38bdf8' }},
        {{ label: 'TAPD Global (85 Casos)', val: d.global_pass_rate_pct.toFixed(2) + '%', sub: d.passed + ' PASS · ' + d.failed + ' FAIL · ' + d.errors + ' ERR', color: '#ef4444' }},
        {{ label: 'CCLC Backend (JaCoCo)', val: be.lines_pct.toFixed(2) + '%', sub: be.lines_covered + '/' + be.lines_total + ' líneas (Meta >= 70%)', color: '#f97316' }},
        {{ label: 'IDDP-C Oficial (32 DEF)', val: SQA_DATA.iddp_c_official.toFixed(2), sub: SQA_DATA.total_weighted_points + ' pts / 7 mód. (30 PU: ' + SQA_DATA.unit_baseline_iddp_c.toFixed(2) + ')', color: '#ef4444' }},
        {{ label: 'TR-IA-E2 (Auditoría IA)', val: ai.tr_ia_e2_pct.toFixed(2) + '%', sub: ai.rejected + '/' + ai.evaluated + ' rechazados · TIH ' + ai.tih_ia_e2_pct.toFixed(2) + '%', color: '#22c55e' }},
        {{ label: 'PEARSON-E2 (Jira 53.5h)', val: 'r = ' + r.toFixed(4), sub: 'Verde (Meta >= 0.70) · p = 0.0272', color: '#22c55e' }},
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

    function renderLevels() {{
      if (typeof Chart === 'undefined') return;
      const d = SQA_DATA.dynamic_phase;
      new Chart(document.getElementById('chart-levels'), {{
        type: 'bar',
        data: {{
          labels: ['Unitarias (55)', 'Integración PG16 (20)', 'Sistema E2E (10)'],
          datasets: [
            {{ label: 'PASS', data: [d.unit_tests.passed, d.integration_tests.passed, d.system_e2e_tests.passed], backgroundColor: 'rgba(34, 197, 94, 0.85)' }},
            {{ label: 'FAIL', data: [d.unit_tests.failed, d.integration_tests.failed, d.system_e2e_tests.failed], backgroundColor: 'rgba(239, 68, 68, 0.85)' }},
            {{ label: 'ERROR', data: [d.unit_tests.errors, d.integration_tests.errors || 0, d.system_e2e_tests.errors || 0], backgroundColor: 'rgba(249, 115, 22, 0.9)' }}
          ]
        }},
        options: {{
          responsive: true,
          maintainAspectRatio: false,
          plugins: {{ legend: {{ labels: {{ color: '#cbd5e1' }} }} }},
          scales: {{
            x: {{ stacked: true, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }},
            y: {{ stacked: true, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }}, title: {{ display: true, text: 'Casos de Prueba', color: '#cbd5e1' }} }}
          }}
        }}
      }});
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
      const rows = SQA_DATA.p_chart_dynamic.rows;
      const labels = ['UsuarioSvc','PrestamoSvc','LibroSvc','AutorSvc','EditorialSvc','DTO Valid.','WebSlice','Frontend','Integración PI','Sistema E2E'];
      const pj = rows.map(r => +(r.p_j * 100).toFixed(2));
      const pbar = rows.map(r => +(r.p_bar * 100).toFixed(2));
      const lcs3 = rows.map(r => +(r.LCS_3sigma * 100).toFixed(2));
      const lci3 = rows.map(r => +(r.LCI_3sigma * 100).toFixed(2));
      const lcs2 = rows.map(r => +(r.LCS_2sigma * 100).toFixed(2));
      const ptColors = rows.map(r => r.Estado_Control.includes('Alerta') ? '#eab308' : '#38bdf8');

      new Chart(document.getElementById('chart-p'), {{
        type: 'line',
        data: {{
          labels: labels.slice(0, rows.length),
          datasets: [
            {{ label: 'p_j (%)', data: pj, borderColor: '#38bdf8', backgroundColor: ptColors, pointRadius: 6, borderWidth: 2.2 }},
            {{ label: 'Línea Central p̄ (56.47%)', data: pbar, borderColor: '#22c55e', pointRadius: 0, borderWidth: 1.8 }},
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
            {{ label: 'Puntos Ponderados E2 (32 DEF)', data: mods.map(m => m.Puntos_Ponderados), backgroundColor: mods.map(m => m.Puntos_Ponderados >= SQA_DATA.iddp_c_official ? 'rgba(239,68,68,0.85)' : 'rgba(249,115,22,0.85)') }},
            {{ type: 'line', label: 'IDDP-C Oficial (' + SQA_DATA.iddp_c_official.toFixed(2) + ')', data: mods.map(() => SQA_DATA.iddp_c_official), borderColor: '#38bdf8', borderDash: [5, 4], pointRadius: 0, borderWidth: 2 }},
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

    let corrChart = null;
    function renderCorr(mode) {{
      if (typeof Chart === 'undefined') return;
      document.getElementById('btn-corr-jira').classList.toggle('active', mode === 'jira');
      document.getElementById('btn-corr-units').classList.toggle('active', mode === 'units');
      if (corrChart) corrChart.destroy();

      if (mode === 'jira') {{
        const roles = SQA_DATA.correlations.pearson_e2.roles;
        corrChart = new Chart(document.getElementById('chart-corr'), {{
          type: 'scatter',
          data: {{
            datasets: [{{
              label: 'Roles SQA (X = Horas Worklog Jira, Y = Defectos DEF-01..30 | r = 0.9193)',
              data: roles.map(r => ({{ x: r.hours, y: r.defects_unit, name: r.role + ' (' + r.member.split(' ')[0] + ')' }})),
              backgroundColor: '#22c55e',
              pointRadius: 7
            }}]
          }},
          options: {{
            responsive: true,
            maintainAspectRatio: false,
            plugins: {{
              legend: {{ labels: {{ color: '#cbd5e1' }} }},
              tooltip: {{ callbacks: {{ label: ctx => `${{ctx.raw.name}}: ${{ctx.raw.x}}h, ${{ctx.raw.y}} defectos` }} }}
            }},
            scales: {{
              x: {{ title: {{ display: true, text: 'Horas Reales en Worklogs Jira (h)', color: '#cbd5e1' }}, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }},
              y: {{ title: {{ display: true, text: 'Defectos Confirmados (Y)', color: '#cbd5e1' }}, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }}
            }}
          }}
        }});
      }} else {{
        const rows = SQA_DATA.p_chart_units.rows;
        corrChart = new Chart(document.getElementById('chart-corr'), {{
          type: 'scatter',
          data: {{
            datasets: [{{
              label: 'Unidades PU (X = casos n, Y = defectos d | r = 0.6674, ρ = 0.7268)',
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
              tooltip: {{ callbacks: {{ label: ctx => `${{ctx.raw.name}}: n=${{ctx.raw.x}}, d=${{ctx.raw.y}}` }} }}
            }},
            scales: {{
              x: {{ title: {{ display: true, text: 'Tamaño de Suite (n)', color: '#cbd5e1' }}, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }},
              y: {{ title: {{ display: true, text: 'Defectos Confirmados (d)', color: '#cbd5e1' }}, ticks: {{ color: '#cbd5e1' }}, grid: {{ color: 'rgba(148,163,184,0.12)' }} }}
            }}
          }}
        }});
      }}
    }}

    renderSummary();
    renderMetrics();
    ['f-entrega', 'f-tipo', 'f-semaforo'].forEach(id => document.getElementById(id).addEventListener('change', renderMetrics));

    if (typeof Chart === 'undefined') {{
      document.getElementById('offline-banner').style.display = 'block';
    }} else {{
      renderLevels();
      renderPareto('modules');
      renderPChart();
      renderDensity();
      renderCorr('jira');
    }}
  </script>
</body>
</html>
"""
    HTML_OUT.write_text(html, encoding="utf-8")


def generate_github_readme(stats_data: Dict[str, Any]) -> None:
    metrics = stats_data["metrics_catalog"]
    mods = stats_data["pareto_7_modules"]
    p_rows = stats_data["p_chart_dynamic_consolidated"]["rows"]
    corr = stats_data["correlations"]
    dyn = stats_data["dynamic_phase"]
    cov = stats_data["coverage"]
    ai = stats_data["ai_governance"]

    lines: List[str] = [
        "# Cuadro de Mando de Métricas SQA — Sistema Kálamo (ISO/IEC 25010)",
        "",
        f"> **Última actualización:** `{stats_data['cutoff_timestamp']}` (Línea base unitaria histórica: `{stats_data['historical_baseline_cutoff']}`) | **Veredicto SUT:** **NO CONFORME (Alto Riesgo de Confiabilidad)** | **Dashboard en vivo (GitHub Pages):** [freddybit.github.io/sqa-project]({PAGES_URL})",
        "",
        "## Entregables Auditables en esta Carpeta",
        "",
        "| Archivo / Recurso | Descripción |",
        "| :--- | :--- |",
        f"| **Dashboard en Vivo** ([GitHub Pages]({PAGES_URL})) | Despliegue continuo automático tras cada ejecución del pipeline CI/CD |",
        "| [`dashboard_metricas.html`](./dashboard_metricas.html) | Dashboard interactivo autocontenido (23 KPIs sin pendientes, 85 pruebas, JaCoCo, Pareto, Gráfico $p$, `PEARSON-E2`, `TR-IA-E2`) |",
        f"| [`Libro_Maestro_Metricas_SQA_Kalamo_{CUTOFF_DATE}.xlsx`](./Libro_Maestro_Metricas_SQA_Kalamo_{CUTOFF_DATE}.xlsx) | Libro Excel maestro con 6 hojas vinculadas por fórmulas dinámicas, semáforos condicionales y gráficos incrustados |",
        f"| [`Informe_Estadistico_Metricas_SQA_Kalamo_{CUTOFF_DATE}.md`](./Informe_Estadistico_Metricas_SQA_Kalamo_{CUTOFF_DATE}.md) | Informe estadístico formal (ISO/IEC/IEEE 15289 / IEEE 730 / ISO 25010 / IEEE 1061) con evolución cronológica completa |",
        f"| [`resumen_estadistico_{CUTOFF_DATE}.json`](./resumen_estadistico_{CUTOFF_DATE}.json) | Salida numérica reproducible generada por `scripts_metricas/procesar_metricas_sqa.py` |",
        "",
        "---",
        "",
        "## 1. Semáforo Consolidado de KPIs SQA (23 Indicadores — 0 Pendientes)",
        "",
        f"![Semáforo de KPIs SQA](./graficos/semaforo_kpis_{CUTOFF_DATE}.png)",
        "",
        "| Entrega | ID | Indicador | Valor Real | Umbral Verde | Brecha | Semáforo |",
        "| :--- | :---: | :--- | :---: | :---: | :---: | :---: |",
    ]
    for m in metrics:
        lines.append(f"| {m['entrega']} | `{m['id']}` | {m['nombre']} | **{m['valor']}** | `{m['umbral']}` | `{m['brecha']}` | **{m['semaforo']}** |")

    lines.extend([
        "",
        "---",
        "",
        "## 2. Consolidado de Fase Dinámica (85 Pruebas) y Cobertura JaCoCo / Jest",
        "",
        f"- **Pruebas Unitarias (`PU-01`..`PU-55`):** `{dyn['unit_tests']['passed']}/{dyn['unit_tests']['total']}` PASS (**`{dyn['unit_tests']['pass_rate_pct']:.2f}%`**), `{dyn['unit_tests']['failed']}` FAIL, `{dyn['unit_tests']['errors']}` ERROR (`30` defectos `DEF-01..30`).",
        f"- **Pruebas de Integración PostgreSQL 16 (`PI-01`..`PI-20`):** `{dyn['integration_tests']['passed']}/{dyn['integration_tests']['total']}` PASS (**`{dyn['integration_tests']['pass_rate_pct']:.2f}%`**), `{dyn['integration_tests']['failed']}` FAIL.",
        f"- **Pruebas de Sistema E2E Playwright (`PS-01`..`PS-10`):** `{dyn['system_e2e_tests']['passed']}/{dyn['system_e2e_tests']['total']}` PASS (**`{dyn['system_e2e_tests']['pass_rate_pct']:.2f}%`**), `{dyn['system_e2e_tests']['failed']}` FAIL.",
        f"- **Total Fase Dinámica (`TAPD`):** `{dyn['passed']}/{dyn['total_dynamic_tests']}` PASS (**`{dyn['global_pass_rate_pct']:.2f}%`**) — **`{dyn['total_confirmed_defects']}` defectos reales confirmados** (`DEF-01`..`DEF-32`, trazados a `SCRUM-43..72, 95, 96`).",
        f"- **Cobertura Backend JaCoCo (`CCLC-BACKEND`):** **`{cov['backend_jacoco_total']['lines_pct']:.2f}%`** (`{cov['backend_jacoco_total']['lines_covered']}/{cov['backend_jacoco_total']['lines_total']}` líneas; `{cov['backend_jacoco_total']['branches_pct']:.2f}%` ramas) con 70 pruebas BE (`{cov['backend_jacoco_unit']['lines_pct']:.2f}%` solo unitarias).",
        f"- **Cobertura Frontend Jest (`CCLC`):** **`{cov['frontend_jest']['statements']['pct']:.2f}%`** Statements (`{cov['frontend_jest']['statements']['covered']}/{cov['frontend_jest']['statements']['total']}`), `{cov['frontend_jest']['branches']['pct']:.2f}%` Branches.",
        "",
        "---",
        "",
        "## 3. Análisis de Pareto (80/20) — 32 Defectos (`132` pts Ponderados)",
        "",
        f"![Análisis de Pareto 80/20](./graficos/pareto_modulos_{CUTOFF_DATE}.png)",
        "",
        "| Módulo Oficial (7) | Defectos | Puntos Ponderados (`5C+3M+1m`) | % del Riesgo | % Acumulado | Zona Pareto |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for mod in mods:
        lines.append(
            f"| **{mod['Modulo_Oficial_7']}** | {mod['Frecuencia']} | **{mod['Puntos_Ponderados']}** | {mod['Pct_Puntos']*100:.2f}% | **{mod['Pct_Acum_Puntos']*100:.2f}%** | {mod['Zona_Pareto']} |"
        )

    lines.extend([
        "",
        "---",
        "",
        f"## 4. Gráfico de Control Estadístico $p$ Consolidado ($N = {dyn['total_dynamic_tests']}$ pruebas, $\\bar{{p}} = {stats_data['p_chart_dynamic_consolidated']['p_bar']*100:.2f}\\%$)",
        "",
        f"![Gráfico de Control p](./graficos/grafico_p_confiabilidad_{CUTOFF_DATE}.png)",
        "",
        "| Unidad / Nivel | $n_j$ | $d_j$ | $p_j$ (%) | $LCI_{3\\sigma}$ | $LCS_{3\\sigma}$ | $LCS_{2\\sigma}$ | Estado Estadístico |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ])
    for row in p_rows:
        lines.append(
            f"| `{row['Unidad']}` | {row['n']} | {row['defectos']} | **{row['p_j']*100:.2f}%** | {row['LCI_3sigma']*100:.2f}% | {row['LCS_3sigma']*100:.2f}% | {row['LCS_2sigma']*100:.2f}% | {row['Estado_Control']} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 5. Densidad de Defectos, Subcaracterísticas ISO 25010, Correlación y Gobernanza IA",
        "",
        f"![Densidad de Defectos Comparada](./graficos/densidad_defectos_{CUTOFF_DATE}.png)",
        "",
        f"![Comparativa por Subcaracterística ISO 25010](./graficos/comparativa_subcaracteristicas_{CUTOFF_DATE}.png)",
        "",
        f"- **`PEARSON-E1` (Referencia histórica E1):** `No calculable` ($X=1.5\\text{{ h}}$ constante, $\\text{{Var}}(X) = 0$).",
        f"- **`PEARSON-E2` (Worklogs reales Jira `SCRUM`, `{corr['pearson_e2']['total_hours']:.1f} h` / 5 roles):** **$r = {corr['pearson_e2_r']:.4f}$** ($p = {corr['pearson_e2']['pearson_p_value']:.4f}$, $\\text{{Var}}(X) = {corr['pearson_e2']['var_x']:.4f}$, **Verde** $\\ge 0.70$; sensibilidad sobre 32 DEF: $r = {corr['pearson_e2_sensitivity_32def']['pearson_r']:.4f}$).",
        f"- **`TR-IA-E2` (Bitácora `BRH-01..38` auditada):** **`{ai['tr_ia_e2_pct']:.2f}%`** (`{ai['rejected']}/{ai['evaluated']}` rechazados, **Verde** en banda `10%–30%`; intervención total `TIH-IA-E2 = {ai['tih_ia_e2_pct']:.2f}%`).",
        f"- **Exploratorio (8 unidades PU, $n$ vs. $d$):** Pearson $r = {corr['exploratory_suite_size_vs_defects']['pearson_r']:.4f}$ ($p = {corr['exploratory_suite_size_vs_defects']['pearson_p_value']:.4f}$) · Spearman $\\rho = {corr['exploratory_suite_size_vs_defects']['spearman_rho']:.4f}$ ($p = {corr['exploratory_suite_size_vs_defects']['spearman_p_value']:.4f}$).",
        "",
        "### Reproducción del Pipeline",
        "",
        "```bash",
        "python3 scripts_metricas/procesar_metricas_sqa.py",
        "python3 scripts_metricas/generar_dashboard_sqa.py",
        "```",
    ])
    README_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def generate_statistical_report(stats_data: Dict[str, Any]) -> None:
    metrics = stats_data["metrics_catalog"]
    e1_metrics = [m for m in metrics if m["entrega"] == "Entrega 1"]
    e2_metrics = [m for m in metrics if m["entrega"] == "Entrega 2"]
    mods = stats_data["pareto_7_modules"]
    crit = stats_data["pareto_criteria"]
    p_rows = stats_data["p_chart_dynamic_consolidated"]["rows"]
    corr = stats_data["correlations"]
    p_e2 = corr["pearson_e2"]
    dyn = stats_data["dynamic_phase"]
    cov = stats_data["coverage"]
    be_tot = cov["backend_jacoco_total"]
    be_unit = cov["backend_jacoco_unit"]
    fe = cov["frontend_jest"]
    ai = stats_data["ai_governance"]

    rojo = sum(1 for m in metrics if m["semaforo"] == "Rojo")
    verde = sum(1 for m in metrics if m["semaforo"] == "Verde")
    na = sum(1 for m in metrics if m["semaforo"] == "N/A")

    lines: List[str] = [
        "# Informe Estadístico Integral de Métricas de Calidad SQA — Sistema Kálamo",
        "",
        "---",
        "",
        "## 0. Metadatos de Control Documental (ISO/IEC/IEEE 15289:2019 §7.6 y §10.17)",
        "",
        "| Campo Normativo | Valor Verificado |",
        "| :--- | :--- |",
        "| **Identificador del Documento** | `SQA-INF-MET-004` |",
        "| **Título** | Informe Estadístico Consolidado de Métricas SQA (Producto, Proceso, Proyecto, JaCoCo, `TR-IA-E2` y `PEARSON-E2`) |",
        "| **Versión / Estado** | `v2.0` — **Actualizado e Integrado (0 KPIs Pendientes) / Anexo E Confluence (`3833857`)** |",
        "| **Línea Temporal de Cortes** | **Corte 1 (Línea Base Unitaria):** `2026-12-05 19:08 -04:00` (`13` Rojo, `6` Verde, `2` Pendientes, `1` N/A)<br>**Corte 2 (Cierre Integral Dinámico + Jira + IA):** `" + stats_data["cutoff_timestamp"] + f"` (`{rojo}` Rojo, `{verde}` Verde, `0` Pendientes, `{na}` N/A) |",
        "| **Sistema Bajo Evaluación (SUT)** | Sistema Kálamo (`freddybit/Sistema-Kalamo`, commit `39a059c` — Spring Boot 3.5.7 / Java 21 + PostgreSQL 16 + React 19.2.0 — **intacto**) |",
        "| **Característica ISO/IEC 25010** | Confiabilidad (*Madurez / Ausencia de fallos*, *Disponibilidad*, *Tolerancia a fallos*, *Recuperabilidad*) |",
        "| **Marco Normativo** | IEEE Std 730-2014, ISO/IEC 25010:2023, ISO/IEC/IEEE 29119-1:2022, ISO/IEC/IEEE 29148:2018, ISO/IEC/IEEE 42010:2022, ISO/IEC/IEEE 12207, ISO/IEC/IEEE 15289:2019, ISO/IEC 25059:2023, ISO/IEC 42001:2023 e IEEE Std 1061 |",
        "| **Fuentes Versionadas Procesadas** | `scripts_metricas/datos/defectos_pruebas_dinamicas.csv` (`32` DEF), `criterios_inspeccion_codigo.csv` (`22` criterios), `worklogs_jira_scrum.json` (`53.5 h`), `jacoco_backend_*.csv`, `e2e/e2e-results.json`, `Informe_Auditoria_ISO_y_IA_Kalamo.md` |",
        "| **Proyecto Jira (`SCRUM`)** | [`Equipo 11 SQA (SCRUM)`](" + JIRA_URL + ") — `92` ítems totales (`89` activos `SCRUM-8..96` + `3` rechazados `SCRUM-3/4/7`), `18` worklogs (`53.5 h`), `43` enlaces `Relates` criterios↔defectos (`89` enlaces totales) |",
        "| **Dashboard en Vivo (GitHub Pages)** | [" + PAGES_URL + "](" + PAGES_URL + ") |",
        "| **Autor / Rol Responsable** | **Cristian Alejandro Barrios Arnedo** (Rol: **Líder de Métricas** \\| Apoyo agéntico: `agente-metricas`) |",
        "",
        "> **Trazabilidad Histórica (`AUD-15289-02` Resuelta):** El Corte 1 (`2026-12-05`) mantuvo explícitamente `TR-IA-E2` y `PEARSON-E2` como *Pendiente / En seguimiento* y `CCLC-BACKEND = 0%` por ausencia de datos fuente verificados. En el Corte 2 (`2026-12-06`), tras cerrar la auditoría nominal `BRH-01..38`, registrar `53.5 h` en Worklogs de Jira `SCRUM`, ejecutar las `20` pruebas de integración sobre PostgreSQL 16 + `10` E2E en Chrome real y recolectar cobertura JaCoCo vía CLI, el presente informe consolida los **23 indicadores sin datos faltantes ni estimaciones inventadas**.",
        "",
        "---",
        "",
        "## 1. Resumen Ejecutivo del Estado de Calidad",
        "",
        f"> **DICTAMEN DEL SUT: NO CONFORME — ALTO RIESGO DE CONFIABILIDAD** | **MADUREZ DE MEDICIÓN SQA: 100% CERRADA (0 PENDIENTES)**",
        ">",
        f"> Sobre el catálogo consolidado de **23 métricas SQA** (`9` de Entrega 1 + `14` de Entrega 2):",
        f"> * **Rojo (Incumplimiento crítico del SUT):** **`{rojo}` métricas (`{rojo/len(metrics)*100:.2f}%`)** — abarcan las métricas de Producto (`CEE`, `IDDP`, `INAR`, `CTF`, `ICCC-WT`, `ICCC-INS`, `TAPD`, `CCLC`, `CCLC-BACKEND`, `TTFA`, `IDDP-C`) y resolución/densidad (`TERN-E1`, `DENS-NC`, `TERN-G`).",
        f"> * **Verde (Meta cumplida / Gobernanza y Proceso SQA):** **`{verde}` métricas (`{verde/len(metrics)*100:.2f}%`)** — `TR-IA-E1`, `SPI-SQA-E1`, `DRE`, **`TR-IA-E2` (`{ai['tr_ia_e2_pct']:.2f}%`)**, `ITBED` (`100%`), `SPI-SQA-E2` (`1.00`), `ICEP` (`100%` sobre `85` casos) y **`PEARSON-E2` (`r = {corr['pearson_e2_r']:.4f}`)**.",
        f"> * **Pendiente / En seguimiento:** **`0` métricas (`0.00%`)**.",
        f"> * **N/A (Caso borde matemático histórico E1):** **`{na}` métrica (`{na/len(metrics)*100:.2f}%`)** — `PEARSON-E1` (varianza nula $\\text{{Var}}(X)=0$).",
        "",
        "### Síntesis Cuantitativa de Entrega 2 (Fase Estática + Dinámica Completa)",
        f"* **Inspección de Código (`ICCC-INS`):** `0.00%` (`0/22` criterios conformes; `29` hallazgos verificados `H-01`..`H-29`).",
        f"* **Walkthrough de Confiabilidad (`ICCC-WT`):** `2.44%` Pasa puro (`1/41` evaluables), `19.51%` sin falla (`8/41`) y `80.49%` falla (`33/41`).",
        f"* **Batería Dinámica Completa (`TAPD` — 85 Casos):** **`{dyn['global_pass_rate_pct']:.2f}%`** (`{dyn['passed']}` PASS, `{dyn['failed']}` FAIL, `{dyn['errors']}` ERROR): Unitarias `{dyn['unit_tests']['pass_rate_pct']:.2f}%` (`25/55`), Integración PostgreSQL 16 `{dyn['integration_tests']['pass_rate_pct']:.2f}%` (`7/20`) y Sistema E2E Chrome `{dyn['system_e2e_tests']['pass_rate_pct']:.2f}%` (`5/10`).",
        f"* **Cobertura Real Backend JaCoCo (`CCLC-BACKEND`):** **`{be_tot['lines_pct']:.2f}%`** (`{be_tot['lines_covered']}/{be_tot['lines_total']}` líneas; `{be_tot['branches_pct']:.2f}%` ramas) al ejecutar 70 pruebas BE (`{be_unit['lines_pct']:.2f}%` con las 50 unitarias solas). Meta `AF-01 >= 70.00%` (**Rojo**).",
        f"* **Densidad Ponderada en Código (`IDDP-C`):** **`{stats_data['iddp_c_official_7_modules']:.2f}` pts/módulo** (`132 pts / 7 módulos` sobre `32` defectos `DEF-01..32`; en 8 componentes CSV: `{stats_data['iddp_c_raw_8_components']:.2f}`; línea base unitaria 30 DEF: `17.43`).",
        f"* **Gobernanza IA (`TR-IA-E2`):** **`{ai['tr_ia_e2_pct']:.2f}%`** (`{ai['rejected']}/{ai['evaluated']}` casos propuestos rechazados en `BRH-01..38`, **Verde** en banda `10%–30%`; intervención total `TIH-IA-E2 = {ai['tih_ia_e2_pct']:.2f}%`).",
        f"* **Correlación Esfuerzo vs. Defectos (`PEARSON-E2`):** **$r = {corr['pearson_e2_r']:.4f}$** ($p = {p_e2['pearson_p_value']:.4f}$, **Verde** $\\ge 0.70$) sobre `53.5 h` reales registradas en `18` worklogs de Jira `SCRUM`.",
        "",
        "---",
        "",
        "## 2. Cuadro de Mando Integral de Métricas SQA (23 Indicadores)",
        "",
        "### 2.1 Entrega 1 — Línea Base Histórica (Fase Estática Documental)",
        "",
        "| ID | Nombre de la Métrica | Tipo | Valor Obtenido | Umbral Verde | Brecha | Semáforo | Interpretación Técnica |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for m in e1_metrics:
        lines.append(f"| `{m['id']}` | {m['nombre']} | {m['tipo']} | **{m['valor']}** | `{m['umbral']}` | `{m['brecha']}` | **{m['semaforo']}** | {m['nota']} |")

    lines.extend([
        "",
        "### 2.2 Entrega 2 — Código, Dinámica Integral (85 Pruebas), JaCoCo, Gobernanza IA y Worklogs Jira",
        "",
        "| ID | Nombre de la Métrica | Tipo | Valor Obtenido | Umbral Verde | Brecha | Semáforo | Interpretación Técnica |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |",
    ])
    for m in e2_metrics:
        lines.append(f"| `{m['id']}` | {m['nombre']} | {m['tipo']} | **{m['valor']}** | `{m['umbral']}` | `{m['brecha']}` | **{m['semaforo']}** | {m['nota']} |")

    lines.extend([
        "",
        "---",
        "",
        "## 3. Cobertura Real Backend (JaCoCo `CCLC-BACKEND`) y Resultados Dinámicos (85 Casos)",
        "",
        "| Nivel de Prueba | Ejecutadas | PASS | FAIL | ERROR | Tasa Aprobación | Tasa Fallo |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        f"| **Unitarias (`PU-01`–`PU-55`)** | {dyn['unit_tests']['total']} | {dyn['unit_tests']['passed']} | {dyn['unit_tests']['failed']} | {dyn['unit_tests']['errors']} | **{dyn['unit_tests']['pass_rate_pct']:.2f}%** | {dyn['unit_tests']['defect_confirmation_rate_pct']:.2f}% |",
        f"| **Integración PostgreSQL 16 (`PI-01`–`PI-20`)** | {dyn['integration_tests']['total']} | {dyn['integration_tests']['passed']} | {dyn['integration_tests']['failed']} | {dyn['integration_tests'].get('errors', 0)} | **{dyn['integration_tests']['pass_rate_pct']:.2f}%** | {100-dyn['integration_tests']['pass_rate_pct']:.2f}% |",
        f"| **Sistema E2E Playwright (`PS-01`–`PS-10`)** | {dyn['system_e2e_tests']['total']} | {dyn['system_e2e_tests']['passed']} | {dyn['system_e2e_tests']['failed']} | {dyn['system_e2e_tests'].get('errors', 0)} | **{dyn['system_e2e_tests']['pass_rate_pct']:.2f}%** | {100-dyn['system_e2e_tests']['pass_rate_pct']:.2f}% |",
        f"| **TOTAL FASE DINÁMICA** | **{dyn['total_dynamic_tests']}** | **{dyn['passed']}** | **{dyn['failed']}** | **{dyn['errors']}** | **{dyn['global_pass_rate_pct']:.2f}%** | **{100-dyn['global_pass_rate_pct']:.2f}%** |",
        "",
        "### Desglose de Cobertura Backend JaCoCo por Paquete Java (`44` Clases)",
        "",
        "| Paquete Java | Clases | Líneas Cubiertas / Total | `CCLC-BACKEND` (%) | Ramas Cubiertas / Total |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for pkg in be_tot["by_package"]:
        br_txt = f"{pkg['branches_covered']} / {pkg['branches_total']} ({pkg['branches_pct']:.2f}%)" if pkg["branches_pct"] is not None else "0 / 0 (—)"
        lines.append(f"| `{pkg['package']}` | {pkg['classes']} | {pkg['lines_covered']} / {pkg['lines_total']} | **{pkg['lines_pct']:.2f}%** | {br_txt} |")
    lines.append(f"| **TOTAL BACKEND** | **{be_tot['classes']}** | **{be_tot['lines_covered']} / {be_tot['lines_total']}** | **{be_tot['lines_pct']:.2f}%** | **{be_tot['branches_covered']} / {be_tot['branches_total']} ({be_tot['branches_pct']:.2f}%)** |")
    lines.append(f"\n* **Cobertura Frontend Jest (`CCLC`):** `{fe['statements']['pct']:.2f}%` Statements (`{fe['statements']['covered']}/{fe['statements']['total']}`), `{fe['branches']['pct']:.2f}%` Branches (`{fe['branches']['covered']}/{fe['branches']['total']}`), `{fe['functions']['pct']:.2f}%` Functions (`{fe['functions']['covered']}/{fe['functions']['total']}`), `{fe['lines']['pct']:.2f}%` Lines (`{fe['lines']['covered']}/{fe['lines']['total']}`).")

    lines.extend([
        "",
        "---",
        "",
        "## 4. Diagnóstico Estadístico (Pareto 80/20, Gráfico $p$, `PEARSON-E2` y `TR-IA-E2`)",
        "",
        "### 4.1 Análisis de Pareto (80/20) sobre los 32 Defectos Confirmados (`132` Puntos Ponderados)",
        "",
        "| Módulo Oficial (Plan) | Defectos | Puntos Ponderados | % del Riesgo | % Acumulado | Zona Pareto |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for mod in mods:
        lines.append(f"| **{mod['Modulo_Oficial_7']}** | {mod['Frecuencia']} | **{mod['Puntos_Ponderados']}** | {mod['Pct_Puntos']*100:.2f}% | **{mod['Pct_Acum_Puntos']*100:.2f}%** | {mod['Zona_Pareto']} |")
    lines.append(f"\n* **Concentración por criterio (`AF/DI/TF/RE`):** `AF-03` (`{crit[0]['Puntos_Ponderados']}` pts) y `AF-02` (`{crit[1]['Puntos_Ponderados']}` pts) explican el **`{(crit[0]['Puntos_Ponderados']+crit[1]['Puntos_Ponderados'])/stats_data['total_weighted_points']*100:.2f}%`** del riesgo ponderado total.")

    lines.extend([
        "",
        "### 4.2 Gráfico de Control Estadístico $p$ Consolidado ($N = 85$ pruebas, $D = 48$ fallos, $\\bar{p} = 56.47\\%$)",
        "",
        "| Unidad / Nivel (Muestra $j$) | $n_j$ | $d_j$ | $p_j$ (%) | $\\sigma_j$ | $LCI_{3\\sigma}$ | $LCS_{3\\sigma}$ | $LCS_{2\\sigma}$ | Estado Estadístico |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ])
    for row in p_rows:
        lines.append(
            f"| `{row['Unidad']}` | {row['n']} | {row['defectos']} | **{row['p_j']*100:.2f}%** | {row['sigma_j']:.4f} | {row['LCI_3sigma']*100:.2f}% | {row['LCS_3sigma']*100:.2f}% | {row['LCS_2sigma']*100:.2f}% | {row['Estado_Control']} |"
        )

    lines.extend([
        "",
        "### 4.3 Cálculo Real de Correlación Esfuerzo vs. Defectos (`PEARSON-E2`)",
        "",
        "| Rol del Equipo SQA | Integrante | Tickets con Worklog | Horas Reales ($X$) | Defectos PU ($Y$) | Defectos Totales (`+DEF-31/32`) |",
        "| :--- | :--- | :--- | :---: | :---: | :---: |",
    ])
    for r in p_e2["roles"]:
        tks = ", ".join(f"`{k}`" for k in r["worklog_tickets"])
        lines.append(f"| **{r['role']}** | {r['member']} | {tks} | **{r['hours']:.1f} h** | {r['defects_unit']} | {r['defects_total']} |")
    lines.extend([
        f"| **Total / Estadísticos** | **5 Roles** | **18 Worklogs Jira `SCRUM`** | **`{p_e2['total_hours']:.1f} h`** (Media `{p_e2['mean_x']:.2f} h`, $\\text{{Var}}(X)={p_e2['var_x']:.4f}$) | **30 DEF** | **32 DEF** |",
        "",
        f"* **Resultado Oficial `PEARSON-E2` ($X$ vs. `DEF-01..30`):** **$r = {p_e2['pearson_r']:.4f}$** ($p = {p_e2['pearson_p_value']:.4f} < 0.05$, Spearman $\\rho = {p_e2['spearman_rho']:.4f}$) → **Verde** (`>= 0.70`).",
        f"* **Sensibilidad incluyendo `DEF-31` y `DEF-32` ($Y_{{\\text{{total}}}}$):** **$r = {corr['pearson_e2_sensitivity_32def']['pearson_r']:.4f}$** ($p = {corr['pearson_e2_sensitivity_32def']['pearson_p_value']:.4f}$), confirmando la robustez de la correlación positiva entre esfuerzo invertido y defectos descubiertos.",
        f"* **Contraste metodológico vs. Iteración 1 (`PEARSON-E1`):** En E1 el esfuerzo reportado fue constante ($1.5\\text{{ h}}$, $\\text{{Var}}(X)=0$), imposibilitando el cálculo. La exigencia de worklogs reales por tarea en Jira `SCRUM` resolvió completamente la brecha.",
        "",
        "### 4.4 Gobernanza y Control Humano de IA (`TR-IA-E2`)",
        "",
        f"* **Fuente auditada:** [`docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md`](../docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md) (Tabla nominal `BRH-01`..`BRH-38`).",
        f"* **Cálculo exacto:** $\\text{{TR-IA-E2}} = \\frac{{{ai['rejected']}}}{{{ai['evaluated']}}} \\times 100 = \\mathbf{{{ai['tr_ia_e2_pct']:.2f}\\%}}$ (**Verde**, dentro de banda óptima `10%–30%`), con `{ai['accepted']}` aceptados sin cambios (`68.42%`), `{ai['modified']}` modificados (`PI-12, PI-20, PS-02, PS-07`) y `{ai['rejected']}` rechazados (`CP-RECH-01..08`) para una **Tasa de Intervención Humana Total** `TIH-IA-E2 = 31.58%` (`12/38`).",
        "",
        "---",
        "",
        "## 5. Estado de Sincronización en Jira (`SCRUM`) y Automatización en Tiempo Real",
        "",
        "* **Inventario Jira `SCRUM` verificado en vivo:** `92` ítems totales (`89` activos `SCRUM-8..96` + `3` plantilla `SCRUM-3/4/7` cerrados como `Rechazado`), **`54` defectos/criterios tipo `Error`** (`DEF-01..30` en `SCRUM-43..72`, `AF-01..RE-04` en `SCRUM-73..94`, `DEF-31` en `SCRUM-95`, `DEF-32` en `SCRUM-96`), `43` enlaces `Relates` criterios↔defectos (`89` enlaces totales), `5` responsables balanceados y `53.5 h` registradas.",
        "* **Automatización CI/CD:** El pipeline `.github/workflows/sqa-unit-tests.yml` ejecuta las 85 pruebas (`PU + PI + PS`), recalcula automáticamente `entregables_metricas/`, despliega este Dashboard en GitHub Pages y notifica vía Adaptive Card a Microsoft Teams.",
        "",
        "### Historial de Cambios",
        "| Versión | Fecha | Responsable | Descripción |",
        "| :---: | :---: | :--- | :--- |",
        "| `1.0` | `2026-12-05` | Cristian Barrios (`agente-metricas`) | Corte inicial de línea base unitaria (`22` KPIs; `TR-IA-E2` y `PEARSON-E2` en Pendiente). |",
        "| `2.0` | `2026-12-06` | Cristian Barrios (`agente-metricas`) + Leonardo Chacón (`devops-cicd`) | Recálculo integral post-Integración/E2E (`85` pruebas, `32` DEF), cobertura JaCoCo `CCLC-BACKEND = 60.36%`, cierre de `TR-IA-E2 = 21.05%` y `PEARSON-E2 = 0.9193`, y publicación en tiempo real vía GitHub Pages. |",
    ])
    REPORT_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    with open(STATS_JSON, "r", encoding="utf-8") as fh:
        stats_data = json.load(fh)

    charts = generate_additional_hd_charts(stats_data)
    generate_html_dashboard(stats_data)
    generate_github_readme(stats_data)
    generate_statistical_report(stats_data)

    print("=== DASHBOARD Y ENTREGABLES DE METRICAS GENERADOS ===")
    for k, v in charts.items():
        print(f"Grafico {k}: {v.relative_to(REPO_ROOT)}")
    print(f"HTML Dashboard:    {HTML_OUT.relative_to(REPO_ROOT)}")
    print(f"README GitHub:     {README_OUT.relative_to(REPO_ROOT)}")
    print(f"Informe Estad.:    {REPORT_OUT.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
