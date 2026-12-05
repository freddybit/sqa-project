#!/usr/bin/env python3
"""Pipeline Estadístico y Generador de Libro Maestro SQA — Sistema Kálamo.

Ejecuta el análisis cuantitativo completo del Líder de Métricas SQA conforme a:
IEEE Std 730-2014, ISO/IEC 25010, ISO/IEC/IEEE 29119-1:2022, ISO/IEC/IEEE 29148,
ISO/IEC/IEEE 42010, ISO/IEC/IEEE 12207 e IEEE Std 1061.

Entradas verificadas (cero datos inventados):
- jira_issues_entrega2_pruebas_unitarias.csv (30 defectos DEF-01..DEF-30)
- jira_issues_entrega2_inspeccion_codigo.csv (22 criterios AF-01..RE-04)
- jira_metrics_consolidado_e1_e2_v2.csv (22 indicadores E1 + E2)
- sqa-metrics-summary.json (55 pruebas unitarias PU-01..PU-55 + cobertura Jest)
- Constantes verificadas del Plan de Métricas - Proyecto Kalamo.pdf (E1 y Walkthrough)

Salidas en entregables_metricas/:
- Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx (6 hojas con fórmulas dinámicas + gráficos)
- resumen_estadistico_2026-12-05.json (resultados numéricos exactos para trazabilidad del informe)
- graficos/pareto_modulos_2026-12-05.png
- graficos/grafico_p_confiabilidad_2026-12-05.png
- graficos/comparativa_subcaracteristicas_2026-12-05.png
"""

from __future__ import annotations

import datetime
import json
import math
import os
from pathlib import Path
from typing import Any, Dict, List, Tuple

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd
from scipy import stats


# ==============================================================================
# 1. CONFIGURACIÓN DE RUTAS Y FECHA DE CORTE
# ==============================================================================

CUTOFF_DATE = "2026-12-05"
CUTOFF_TIMESTAMP = "2026-12-05 19:08 -04:00"

REPO_ROOT = Path(__file__).resolve().parent.parent
DOWNLOADS_DIR = Path(r"C:\Users\Asus\Downloads")

CSV_PU = DOWNLOADS_DIR / "jira_issues_entrega2_pruebas_unitarias.csv"
CSV_INS = DOWNLOADS_DIR / "jira_issues_entrega2_inspeccion_codigo.csv"
CSV_MET = DOWNLOADS_DIR / "jira_metrics_consolidado_e1_e2_v2.csv"
JSON_SQA = REPO_ROOT / "sqa-metrics-summary.json"

OUT_DIR = REPO_ROOT / "entregables_metricas"
CHARTS_DIR = OUT_DIR / "graficos"
EXCEL_OUT = OUT_DIR / f"Libro_Maestro_Metricas_SQA_Kalamo_{CUTOFF_DATE}.xlsx"
STATS_JSON_OUT = OUT_DIR / f"resumen_estadistico_{CUTOFF_DATE}.json"

# Pesos oficiales según Plan de Métricas (IEEE 1061 / IDDP / IDDP-C)
SEVERITY_WEIGHTS = {"Crítica": 5, "Mayor": 3, "Menor": 1}

# Agrupación oficial de 7 módulos (Plan de Métricas p.4 y p.9):
# Seguridad + GlobalExceptionHandler -> Seguridad/Dashboard/Advice
OFFICIAL_MODULE_MAP = {
    "Préstamo": "Préstamo",
    "Libro": "Libro",
    "Usuario": "Usuario",
    "Frontend": "Frontend",
    "Editorial": "Editorial",
    "Autor": "Autor",
    "Seguridad": "Seguridad/Dashboard/Advice",
    "GlobalExceptionHandler": "Seguridad/Dashboard/Advice",
}

# Datos verificados de Entrega 1 (Plan de Métricas p.6-7)
E1_ARTIFACTS = [
    {"Artefacto": "Brief", "Paginas": 6, "Vistas": 0, "NC_Propuestas": None, "NC_Confirmadas": 3, "Criticas": None, "Mayores": None, "Menores": None, "Densidad_NC_Pag": 0.50},
    {"Artefacto": "ERS", "Paginas": 8, "Vistas": 0, "NC_Propuestas": None, "NC_Confirmadas": 16, "Criticas": None, "Mayores": None, "Menores": None, "Densidad_NC_Pag": 2.00},
    {"Artefacto": "DAS", "Paginas": 20, "Vistas": 8, "NC_Propuestas": None, "NC_Confirmadas": 7, "Criticas": 2, "Mayores": 4, "Menores": 1, "Densidad_NC_Pag": 0.35},
]

# Datos verificados de Walkthrough Entrega 2 (Plan de Métricas p.7)
WALKTHROUGH_DATA = [
    {"Subcaracteristica": "Madurez / Ausencia de fallos", "Evaluables": 11, "Pasa": 0, "Pasa_Obs": 2, "Falla": 9, "NA": 0},
    {"Subcaracteristica": "Disponibilidad", "Evaluables": 8, "Pasa": 0, "Pasa_Obs": 1, "Falla": 7, "NA": 3},
    {"Subcaracteristica": "Tolerancia a fallos", "Evaluables": 11, "Pasa": 0, "Pasa_Obs": 3, "Falla": 8, "NA": 0},
    {"Subcaracteristica": "Recuperabilidad", "Evaluables": 11, "Pasa": 1, "Pasa_Obs": 1, "Falla": 9, "NA": 0},
]

# Unidades de prueba reales (55 pruebas unitarias, Plan p.8 y sqa-metrics-summary.json)
PU_UNITS_DATA = [
    {"Unidad": "UsuarioServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 10, "pass": 8, "fail": 2, "error": 0},
    {"Unidad": "PrestamoServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 16, "pass": 9, "fail": 7, "error": 0},
    {"Unidad": "LibroServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 10, "pass": 5, "fail": 3, "error": 2},
    {"Unidad": "AutorServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 4, "pass": 2, "fail": 2, "error": 0},
    {"Unidad": "EditorialServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 2, "pass": 1, "fail": 1, "error": 0},
    {"Unidad": "DtoBeanValidationUnitTest", "Capa": "Entidades/DTOs", "Ambiente": "Ambiente A", "n": 2, "pass": 0, "fail": 2, "error": 0},
    {"Unidad": "Controladores/Advice (@WebMvcTest)", "Capa": "Controladores/Advice", "Ambiente": "Ambiente B", "n": 6, "pass": 0, "fail": 6, "error": 0},
    {"Unidad": "Frontend React (Jest)", "Capa": "Frontend React", "Ambiente": "Ambiente C", "n": 5, "pass": 0, "fail": 5, "error": 0},
]

PU_SUBCHAR_DATA = [
    {"Subcaracteristica": "Madurez / Ausencia de fallos", "n": 26, "pass": 14, "fail": 10, "error": 2},
    {"Subcaracteristica": "Disponibilidad", "n": 4, "pass": 0, "fail": 4, "error": 0},
    {"Subcaracteristica": "Tolerancia a fallos", "n": 19, "pass": 10, "fail": 9, "error": 0},
    {"Subcaracteristica": "Recuperabilidad", "n": 6, "pass": 1, "fail": 5, "error": 0},
]


# ==============================================================================
# 2. INGESTA Y LIMPIEZA DE DATOS
# ==============================================================================

def load_inputs() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    df_pu = pd.read_csv(CSV_PU, encoding="utf-8-sig")
    df_ins = pd.read_csv(CSV_INS, encoding="utf-8-sig")
    df_met = pd.read_csv(CSV_MET, encoding="utf-8-sig")

    for df in (df_pu, df_ins, df_met):
        for col in df.select_dtypes(include=["object", "string"]).columns:
            df[col] = df[col].fillna("").astype(str).str.strip()

    df_pu["Modulo_Oficial_7"] = df_pu["Components"].map(OFFICIAL_MODULE_MAP).fillna(df_pu["Components"])
    df_pu["Peso_Severidad"] = df_pu["Severidad"].map(SEVERITY_WEIGHTS).fillna(0).astype(int)
    df_pu["Criterio_Principal"] = df_pu["Criterio_Inspeccion"].apply(lambda s: s.split(",")[0].strip() if s else "Sin clasificar")
    df_pu["Trazada_Hallazgo_H"] = df_pu["Hallazgo_Inspeccion"].apply(lambda s: "No" if s in ("", "N/A") else "Sí")

    df_ins["Peso_Severidad"] = df_ins["Severidad"].map(SEVERITY_WEIGHTS).fillna(0).astype(int)

    with open(JSON_SQA, "r", encoding="utf-8") as fh:
        sqa_json = json.load(fh)

    return df_pu, df_ins, df_met, sqa_json


# ==============================================================================
# 3. PROCESAMIENTO ESTADÍSTICO (PARETO, GRÁFICO P, CORRELACIÓN, DENSIDAD)
# ==============================================================================

def compute_p_chart(df: pd.DataFrame, label_col: str, n_col: str, d_col: str) -> Tuple[pd.DataFrame, float]:
    out = df[[label_col, n_col, d_col]].copy()
    total_n = int(out[n_col].sum())
    total_d = int(out[d_col].sum())
    p_bar = total_d / total_n if total_n > 0 else 0.0
    out["p_j"] = out[d_col] / out[n_col]
    out["p_bar"] = p_bar
    out["sigma_j"] = np.sqrt(p_bar * (1.0 - p_bar) / out[n_col])
    out["LCI_3sigma"] = np.maximum(0.0, p_bar - 3.0 * out["sigma_j"])
    out["LCS_3sigma"] = np.minimum(1.0, p_bar + 3.0 * out["sigma_j"])
    out["LCI_2sigma"] = np.maximum(0.0, p_bar - 2.0 * out["sigma_j"])
    out["LCS_2sigma"] = np.minimum(1.0, p_bar + 2.0 * out["sigma_j"])

    def classify_point(row: pd.Series) -> str:
        if row["p_j"] > row["LCS_3sigma"] or row["p_j"] < row["LCI_3sigma"]:
            return "Fuera de control (3σ)"
        if row["p_j"] > row["LCS_2sigma"] or row["p_j"] < row["LCI_2sigma"]:
            return "Alerta (zona 2σ–3σ)"
        return "Bajo control estadístico"

    out["Estado_Control"] = out.apply(classify_point, axis=1)
    return out, p_bar


def compute_pareto(df: pd.DataFrame, group_col: str, value_col: str, count_col: str) -> pd.DataFrame:
    agg = (
        df.groupby(group_col, as_index=False)
        .agg(Frecuencia=(count_col, "count"), Puntos_Ponderados=(value_col, "sum"))
        .sort_values(by=["Puntos_Ponderados", "Frecuencia", group_col], ascending=[False, False, True])
        .reset_index(drop=True)
    )
    total_pts = agg["Puntos_Ponderados"].sum()
    total_freq = agg["Frecuencia"].sum()
    agg["Pct_Puntos"] = agg["Puntos_Ponderados"] / total_pts if total_pts > 0 else 0.0
    agg["Pct_Acum_Puntos"] = agg["Pct_Puntos"].cumsum()
    agg["Pct_Frecuencia"] = agg["Frecuencia"] / total_freq if total_freq > 0 else 0.0
    agg["Pct_Acum_Frecuencia"] = agg["Pct_Frecuencia"].cumsum()
    agg["Zona_Pareto"] = agg["Pct_Acum_Puntos"].apply(lambda v: "Vital Few (<= 80%)" if v <= 0.8001 else "Trivial Many (> 80%)")
    # Ensure the threshold-crossing item that completes 80% is clearly labeled
    crossed = False
    zonas = []
    for v in agg["Pct_Acum_Puntos"]:
        if not crossed:
            zonas.append("Vital Few (80%)")
            if v >= 0.80:
                crossed = True
        else:
            zonas.append("Resto (20%)")
    agg["Zona_Pareto"] = zonas
    return agg


def compute_correlations(df_units: pd.DataFrame) -> Dict[str, Any]:
    # Caso borde Iteración 1: X constante = 1.5 h (varianza cero)
    x_e1 = np.array([1.5, 1.5, 1.5, 1.5, 1.5], dtype=float)
    var_x_e1 = float(np.var(x_e1, ddof=1))

    # Análisis exploratorio real: tamaño de suite (n) vs defectos confirmados (fail + error) en las 8 unidades
    x_u = df_units["n"].to_numpy(dtype=float)
    y_u = (df_units["fail"] + df_units["error"]).to_numpy(dtype=float)
    r_val, r_p = stats.pearsonr(x_u, y_u)
    rho_val, rho_p = stats.spearmanr(x_u, y_u)

    # También correlación entre tamaño de suite (n) y tasa de fallo (p_j)
    p_u = y_u / x_u
    r_rate, r_rate_p = stats.pearsonr(x_u, p_u)
    rho_rate, rho_rate_p = stats.spearmanr(x_u, p_u)

    return {
        "pearson_e1_edge_case": {
            "x_hours": x_e1.tolist(),
            "mean_x": float(np.mean(x_e1)),
            "var_x": var_x_e1,
            "sd_x": float(np.std(x_e1, ddof=1)),
            "r": None,
            "status": "No calculable (Varianza de X = 0; esfuerzo constante 1.5 h por los 5 integrantes)",
        },
        "pearson_e2_status": "Pendiente / En seguimiento (0s registrados en Worklogs de Jira SCRUM al corte 05/12/2026)",
        "exploratory_suite_size_vs_defects": {
            "n_units": int(len(df_units)),
            "pearson_r": round(float(r_val), 4),
            "pearson_p_value": round(float(r_p), 4),
            "spearman_rho": round(float(rho_val), 4),
            "spearman_p_value": round(float(rho_p), 4),
        },
        "exploratory_suite_size_vs_fail_rate": {
            "pearson_r": round(float(r_rate), 4),
            "pearson_p_value": round(float(r_rate_p), 4),
            "spearman_rho": round(float(rho_rate), 4),
            "spearman_p_value": round(float(rho_rate_p), 4),
        },
    }


# ==============================================================================
# 4. GENERACIÓN DE GRÁFICOS MATPLOTLIB
# ==============================================================================

def generate_charts(
    pareto_mod: pd.DataFrame,
    p_units: pd.DataFrame,
    df_pu_sub: pd.DataFrame,
    df_wt: pd.DataFrame,
) -> Dict[str, Path]:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#CCCCCC", "axes.linewidth": 0.8})

    # 1) Gráfico de Pareto por Módulo Oficial (7 módulos, puntos ponderados)
    pareto_path = CHARTS_DIR / f"pareto_modulos_{CUTOFF_DATE}.png"
    fig, ax1 = plt.subplots(figsize=(8.2, 4.3), dpi=200)
    x_pos = np.arange(len(pareto_mod))
    colors = ["#C0392B" if z.startswith("Vital") else "#5D6D7E" for z in pareto_mod["Zona_Pareto"]]
    bars = ax1.bar(x_pos, pareto_mod["Puntos_Ponderados"], color=colors, width=0.58, alpha=0.92, label="Puntos Ponderados (5C+3M+1m)")
    ax1.set_ylabel("Puntos Ponderados de Severidad", color="#1F2937", fontweight="bold")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(pareto_mod["Modulo_Oficial_7"], rotation=22, ha="right")
    ax1.set_ylim(0, max(pareto_mod["Puntos_Ponderados"]) * 1.22)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    for bar, pts, freq in zip(bars, pareto_mod["Puntos_Ponderados"], pareto_mod["Frecuencia"]):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.8, f"{int(pts)} pts\n({int(freq)} def)", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    ax2 = ax1.twinx()
    ax2.plot(x_pos, pareto_mod["Pct_Acum_Puntos"] * 100.0, color="#1D4ED8", marker="o", linewidth=2.2, label="% Acumulado")
    ax2.axhline(80.0, color="#D97706", linestyle="--", linewidth=1.3, label="Umbral Pareto 80%")
    ax2.set_ylabel("% Acumulado de Riesgo Ponderado", color="#1D4ED8", fontweight="bold")
    ax2.set_ylim(0, 112)
    for x, pct_val in zip(x_pos, pareto_mod["Pct_Acum_Puntos"] * 100.0):
        ax2.text(x, pct_val + 2.8, f"{pct_val:.1f}%", color="#1E3A8A", ha="center", fontsize=7.8, fontweight="bold")

    ax1.set_title("Análisis de Pareto (80/20) — Densidad Ponderada por Módulo (7 Módulos Oficiales, 122 pts)", fontweight="bold", pad=12)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="center right", frameon=True, fontsize=8)
    fig.tight_layout()
    fig.savefig(pareto_path)
    plt.close(fig)

    # 2) Gráfico de Control p (8 Unidades de Prueba Unitaria, N=55, D=30)
    pchart_path = CHARTS_DIR / f"grafico_p_confiabilidad_{CUTOFF_DATE}.png"
    fig, ax = plt.subplots(figsize=(8.6, 4.4), dpi=200)
    x_idx = np.arange(len(p_units))
    p_bar = float(p_units["p_bar"].iloc[0])

    ax.step(x_idx, p_units["LCS_3sigma"] * 100, where="mid", color="#DC2626", linestyle="--", linewidth=1.4, label="LCS (3σ)")
    ax.step(x_idx, p_units["LCI_3sigma"] * 100, where="mid", color="#DC2626", linestyle="--", linewidth=1.4, label="LCI (3σ)")
    ax.step(x_idx, p_units["LCS_2sigma"] * 100, where="mid", color="#F59E0B", linestyle=":", linewidth=1.2, label="Zona Alerta (2σ)")
    ax.step(x_idx, p_units["LCI_2sigma"] * 100, where="mid", color="#F59E0B", linestyle=":", linewidth=1.2)
    ax.axhline(p_bar * 100, color="#059669", linestyle="-", linewidth=1.8, label=f"Línea Central p̄ = {p_bar*100:.2f}%")
    ax.plot(x_idx, p_units["p_j"] * 100, color="#1D4ED8", marker="o", linewidth=2.0, markersize=6, label="Proporción de fallo p_j (%)")

    for i, row in p_units.iterrows():
        color_pt = "#DC2626" if "Fuera" in row["Estado_Control"] else ("#D97706" if "Alerta" in row["Estado_Control"] else "#1D4ED8")
        ax.plot(i, row["p_j"] * 100, marker="o", markersize=8, color=color_pt)
        ax.text(i, min(106, row["p_j"] * 100 + 3.5), f"{row['p_j']*100:.1f}%\n(n={int(row['n'])})", ha="center", fontsize=7.4)

    short_labels = [
        "UsuarioSvc", "PrestamoSvc", "LibroSvc", "AutorSvc",
        "EditorialSvc", "DTO Valid.", "WebSlice", "Frontend"
    ]
    ax.set_xticks(x_idx)
    ax.set_xticklabels(short_labels, rotation=18, ha="right")
    ax.set_ylabel("Proporción de Pruebas Fallidas (%)")
    ax.set_ylim(-5, 118)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_title("Gráfico de Control p — Proporción de Defectos por Unidad Auditada (N = 55 pruebas, D = 30)", fontweight="bold", pad=10)
    ax.legend(loc="lower right", ncol=2, fontsize=7.8, frameon=True)
    fig.tight_layout()
    fig.savefig(pchart_path)
    plt.close(fig)

    # 3) Comparativa ISO/IEC 25010: Tasa de Fallo Walkthrough vs. Pruebas Unitarias
    comp_path = CHARTS_DIR / f"comparativa_subcaracteristicas_{CUTOFF_DATE}.png"
    fig, ax = plt.subplots(figsize=(8.0, 4.1), dpi=200)
    subs = ["Madurez", "Disponibilidad", "Tolerancia\na fallos", "Recuperabilidad"]
    x_s = np.arange(len(subs))
    width = 0.34
    wt_fail_pct = (df_wt["Falla"] / df_wt["Evaluables"] * 100.0).to_numpy()
    pu_fail_pct = ((df_pu_sub["fail"] + df_pu_sub["error"]) / df_pu_sub["n"] * 100.0).to_numpy()

    b1 = ax.bar(x_s - width / 2, wt_fail_pct, width, label="Tasa de Falla Walkthrough (33/41 = 80.5%)", color="#B91C1C", alpha=0.88)
    b2 = ax.bar(x_s + width / 2, pu_fail_pct, width, label="Tasa de Fallo Pruebas Unitarias (30/55 = 54.5%)", color="#2563EB", alpha=0.88)
    ax.axhline(15.0, color="#059669", linestyle="--", linewidth=1.3, label="Máx. fallo aceptable (15% / Meta ≥85%)")
    ax.set_xticks(x_s)
    ax.set_xticklabels(subs)
    ax.set_ylabel("Tasa de Fallo (%)")
    ax.set_ylim(0, 116)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    for b in list(b1) + list(b2):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 2.0, f"{b.get_height():.1f}%", ha="center", fontsize=8, fontweight="bold")
    ax.set_title("Confiabilidad ISO/IEC 25010 — Tasa de Fallo por Subcaracterística (Walkthrough vs. Pruebas Unitarias)", fontweight="bold", pad=10)
    ax.legend(loc="upper right", fontsize=8, frameon=True)
    fig.tight_layout()
    fig.savefig(comp_path)
    plt.close(fig)

    return {"pareto": pareto_path, "pchart": pchart_path, "comparativa": comp_path}


# ==============================================================================
# 5. CONSTRUCCIÓN DEL LIBRO MAESTRO EXCEL CON FÓRMULAS DINÁMICAS
# ==============================================================================

FONT_TITLE = Font(name="Calibri", size=14, bold=True, color="FFFFFF")
FONT_SUB = Font(name="Calibri", size=11, bold=True, color="1F3864")
FONT_HDR = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
FONT_BODY = Font(name="Calibri", size=10, color="111827")
FONT_BOLD = Font(name="Calibri", size=10, bold=True, color="111827")
FONT_NOTE = Font(name="Calibri", size=9, italic=True, color="4B5563")

FILL_NAVY = PatternFill("solid", fgColor="1F3864")
FILL_BLUE = PatternFill("solid", fgColor="2F5597")
FILL_SUBHDR = PatternFill("solid", fgColor="D9E1F2")
FILL_ZEBRA = PatternFill("solid", fgColor="F8FAFC")
FILL_TOTAL = PatternFill("solid", fgColor="E2EFDA")
FILL_INPUT = PatternFill("solid", fgColor="FFFBEB")

FILL_GREEN = PatternFill("solid", fgColor="C6EFCE")
FONT_GREEN = Font(name="Calibri", size=10, bold=True, color="006100")
FILL_YELLOW = PatternFill("solid", fgColor="FFEB9C")
FONT_YELLOW = Font(name="Calibri", size=10, bold=True, color="9C6500")
FILL_RED = PatternFill("solid", fgColor="FFC7CE")
FONT_RED = Font(name="Calibri", size=10, bold=True, color="9C0006")
FILL_PENDING = PatternFill("solid", fgColor="E5E7EB")
FONT_PENDING = Font(name="Calibri", size=10, bold=True, color="374151")

THIN_SIDE = Side(style="thin", color="CBD5E1")
BORDER_THIN = Border(left=THIN_SIDE, right=THIN_SIDE, top=THIN_SIDE, bottom=THIN_SIDE)


def style_banner(ws, cell_range: str, text: str) -> None:
    ws.merge_cells(cell_range)
    top_left = ws[cell_range.split(":")[0]]
    top_left.value = text
    top_left.font = FONT_TITLE
    top_left.fill = FILL_NAVY
    top_left.alignment = Alignment(horizontal="left", vertical="center", indent=1)
    ws.row_dimensions[top_left.row].height = 28


def style_table_header(ws, row: int, headers: List[str], start_col: int = 1) -> None:
    ws.row_dimensions[row].height = 24
    for idx, h in enumerate(headers, start=start_col):
        c = ws.cell(row=row, column=idx, value=h)
        c.font = FONT_HDR
        c.fill = FILL_BLUE
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = BORDER_THIN


def apply_traffic_light_cf(ws, cell_range: str) -> None:
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(operator="equal", formula=['"Verde"'], stopIfTrue=True, fill=FILL_GREEN, font=FONT_GREEN),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(operator="equal", formula=['"Amarillo"'], stopIfTrue=True, fill=FILL_YELLOW, font=FONT_YELLOW),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(operator="equal", formula=['"Rojo"'], stopIfTrue=True, fill=FILL_RED, font=FONT_RED),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(operator="equal", formula=['"Pendiente / En seguimiento"'], stopIfTrue=True, fill=FILL_PENDING, font=FONT_PENDING),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(operator="equal", formula=['"En curso"'], stopIfTrue=True, fill=FILL_YELLOW, font=FONT_YELLOW),
    )
    ws.conditional_formatting.add(
        cell_range,
        CellIsRule(operator="equal", formula=['"N/A"'], stopIfTrue=True, fill=FILL_PENDING, font=FONT_PENDING),
    )


def auto_fit_columns(ws, min_w: int = 10, max_w: int = 44) -> None:
    for col in ws.columns:
        col_letter = get_column_letter(col[0].column)
        max_len = min_w
        for cell in col:
            val = cell.value
            if val is None:
                continue
            s = str(val)
            if s.startswith("="):
                continue
            longest_line = max((len(line) for line in s.splitlines()), default=0)
            if longest_line > max_len:
                max_len = longest_line
        ws.column_dimensions[col_letter].width = min(max_w, max_len + 3)


def build_workbook(
    df_pu: pd.DataFrame,
    df_ins: pd.DataFrame,
    sqa_json: Dict[str, Any],
    pareto_mod: pd.DataFrame,
    pareto_raw: pd.DataFrame,
    pareto_crit: pd.DataFrame,
    p_units: pd.DataFrame,
    p_sub: pd.DataFrame,
    p_wt: pd.DataFrame,
    corr_stats: Dict[str, Any],
    chart_paths: Dict[str, Path],
) -> None:
    wb = openpyxl.Workbook()
    ws_res = wb.active
    ws_res.title = "Resumen_Ejecutivo"
    ws_dat = wb.create_sheet("Datos_Limpios")
    ws_met = wb.create_sheet("Metricas_SQA")
    ws_par = wb.create_sheet("Pareto")
    ws_pch = wb.create_sheet("Grafico_p")
    ws_cor = wb.create_sheet("Correlacion_Esfuerzo")

    # ------------------------------------------------------------------
    # HOJA 2: Datos_Limpios (se construye primero para conocer rangos exactos)
    # ------------------------------------------------------------------
    style_banner(ws_dat, "A1:L1", "DATOS LIMPIOS Y NORMALIZADOS — FUENTE ÚNICA DE VERDAD (CORTE 05/12/2026)")

    # Tabla 1: 30 Defectos Confirmados de Pruebas Unitarias (Filas 4..33)
    ws_dat["A2"] = "1. Catálogo de Defectos Confirmados en Pruebas Unitarias (jira_issues_entrega2_pruebas_unitarias.csv — 30 registros)"
    ws_dat["A2"].font = FONT_SUB
    pu_headers = [
        "DEF_ID", "Prueba_Unitaria", "Ambiente", "Components_CSV", "Modulo_Oficial_7",
        "Severidad", "Peso_Severidad", "Subcaracteristica_ISO25010", "Criterio_Inspeccion",
        "Criterio_Principal", "Hallazgo_Inspeccion", "Status_CSV"
    ]
    style_table_header(ws_dat, 3, pu_headers)
    pu_start = 4
    for idx, row in df_pu.iterrows():
        r = pu_start + idx
        vals = [
            row["DEF_ID"], row["Prueba_Unitaria"], row["Ambiente"], row["Components"],
            row["Modulo_Oficial_7"], row["Severidad"],
            f'=IF(F{r}="Crítica",5,IF(F{r}="Mayor",3,IF(F{r}="Menor",1,0)))',
            row["Subcaracteristica_ISO25010"], row["Criterio_Inspeccion"],
            row["Criterio_Principal"], row["Hallazgo_Inspeccion"], row["Status"],
        ]
        for c_idx, v in enumerate(vals, start=1):
            cell = ws_dat.cell(row=r, column=c_idx, value=v)
            cell.font = FONT_BODY
            cell.border = BORDER_THIN
            if idx % 2 == 1:
                cell.fill = FILL_ZEBRA
            if c_idx in (1, 2, 3, 6, 7, 10, 11, 12):
                cell.alignment = Alignment(horizontal="center")
    pu_end = pu_start + len(df_pu) - 1  # Row 33

    # Fila total tabla 1 (Row 34)
    ws_dat.cell(row=34, column=1, value="TOTAL DEF").font = FONT_BOLD
    ws_dat.cell(row=34, column=2, value=f"=COUNTA(A{pu_start}:A{pu_end})").font = FONT_BOLD
    ws_dat.cell(row=34, column=6, value="Puntos:").font = FONT_BOLD
    ws_dat.cell(row=34, column=7, value=f"=SUM(G{pu_start}:G{pu_end})").font = FONT_BOLD
    for c_idx in range(1, 13):
        ws_dat.cell(row=34, column=c_idx).fill = FILL_TOTAL
        ws_dat.cell(row=34, column=c_idx).border = BORDER_THIN

    # Tabla 2: 22 Criterios de Inspección de Código (Filas 38..59)
    ws_dat["A36"] = "2. Instrumento de Inspección de Código (jira_issues_entrega2_inspeccion_codigo.csv — 22 criterios)"
    ws_dat["A36"].font = FONT_SUB
    ins_headers = [
        "Criterio_ID", "Subcaracteristica_ISO25010", "Atributo", "Components_CSV",
        "Severidad", "Peso_Severidad", "Resultado_Auditoria", "Confirmado_En_PU",
        "Defectos_PU_Asociados", "Status_CSV"
    ]
    style_table_header(ws_dat, 37, ins_headers)
    ins_start = 38
    for idx, row in df_ins.iterrows():
        r = ins_start + idx
        vals = [
            row["Criterio_ID"], row["Subcaracteristica_ISO25010"], row["Atributo"], row["Components"],
            row["Severidad"], f'=IF(E{r}="Crítica",5,IF(E{r}="Mayor",3,IF(E{r}="Menor",1,0)))',
            row["Resultado_Auditoria"], row["Confirmado_En_PU"], row["Defectos_PU_Asociados"], row["Status"],
        ]
        for c_idx, v in enumerate(vals, start=1):
            cell = ws_dat.cell(row=r, column=c_idx, value=v)
            cell.font = FONT_BODY
            cell.border = BORDER_THIN
            if idx % 2 == 1:
                cell.fill = FILL_ZEBRA
            if c_idx in (1, 5, 6, 7, 8, 10):
                cell.alignment = Alignment(horizontal="center")
    ins_end = ins_start + len(df_ins) - 1  # Row 59

    ws_dat.cell(row=60, column=1, value="TOTAL INS").font = FONT_BOLD
    ws_dat.cell(row=60, column=2, value=f"=COUNTA(A{ins_start}:A{ins_end})").font = FONT_BOLD
    ws_dat.cell(row=60, column=6, value=f"=SUM(F{ins_start}:F{ins_end})").font = FONT_BOLD
    ws_dat.cell(row=60, column=7, value=f'=COUNTIF(G{ins_start}:G{ins_end},"Cumple")').font = FONT_BOLD
    for c_idx in range(1, 11):
        ws_dat.cell(row=60, column=c_idx).fill = FILL_TOTAL
        ws_dat.cell(row=60, column=c_idx).border = BORDER_THIN

    # Tabla 3: Walkthrough (Plan de Métricas p.7) — Filas 64..67, Total 68
    ws_dat["A62"] = "3. Matriz Consolidada de Walkthrough de Confiabilidad (Plan de Métricas pág. 7 — 44 celdas, 41 evaluables)"
    ws_dat["A62"].font = FONT_SUB
    wt_headers = ["Subcaracteristica", "Evaluables", "Pasa", "Pasa_con_Obs", "Falla", "N_A", "ICCC_WT_Puro", "Sin_Falla_Pct", "Tasa_Falla_Pct"]
    style_table_header(ws_dat, 63, wt_headers)
    wt_start = 64
    for idx, row in enumerate(WALKTHROUGH_DATA):
        r = wt_start + idx
        vals = [
            row["Subcaracteristica"], row["Evaluables"], row["Pasa"], row["Pasa_Obs"], row["Falla"], row["NA"],
            f"=C{r}/B{r}", f"=(C{r}+D{r})/B{r}", f"=E{r}/B{r}",
        ]
        for c_idx, v in enumerate(vals, start=1):
            cell = ws_dat.cell(row=r, column=c_idx, value=v)
            cell.font = FONT_BODY
            cell.border = BORDER_THIN
            if c_idx >= 7:
                cell.number_format = "0.00%"
    wt_end = 67
    ws_dat.cell(row=68, column=1, value="TOTAL WALKTHROUGH").font = FONT_BOLD
    for col_i, col_l in [(2, "B"), (3, "C"), (4, "D"), (5, "E"), (6, "F")]:
        ws_dat.cell(row=68, column=col_i, value=f"=SUM({col_l}{wt_start}:{col_l}{wt_end})").font = FONT_BOLD
    ws_dat.cell(row=68, column=7, value="=C68/B68").number_format = "0.00%"
    ws_dat.cell(row=68, column=8, value="=(C68+D68)/B68").number_format = "0.00%"
    ws_dat.cell(row=68, column=9, value="=E68/B68").number_format = "0.00%"
    for c_idx in range(1, 10):
        ws_dat.cell(row=68, column=c_idx).fill = FILL_TOTAL
        ws_dat.cell(row=68, column=c_idx).border = BORDER_THIN
        ws_dat.cell(row=68, column=c_idx).font = FONT_BOLD

    # Tabla 4: Parámetros Verificados de Línea Base (Entrega 1 + Pruebas Unitarias + Cobertura Jest) — Filas 71..89
    ws_dat["A70"] = "4. Parámetros Base Verificados (Entrega 1 Plan pág. 6 + Ejecución 55 PU + Cobertura Jest)"
    ws_dat["A70"].font = FONT_SUB
    style_table_header(ws_dat, 71, ["Parametro", "Valor", "Fuente_Verificada"])
    cov = sqa_json.get("frontend_coverage", {})
    params = [
        ("E1_HU_Con_Error", 2, "Plan de Métricas p.6 (LC-HU)"),
        ("E1_HU_Totales", 5, "Plan de Métricas p.6 (LC-HU)"),
        ("E1_DAS_Criticas", 2, "Plan de Métricas p.6 (Registro_NC DAS)"),
        ("E1_DAS_Mayores", 4, "Plan de Métricas p.6 (Registro_NC DAS)"),
        ("E1_DAS_Menores", 1, "Plan de Métricas p.6 (Registro_NC DAS)"),
        ("E1_DAS_Vistas", 8, "Plan de Métricas p.6 (DAS)"),
        ("E1_RS_No_Ambiguos", 1, "Plan de Métricas p.6 (LC-RNF)"),
        ("E1_RS_Totales", 4, "Plan de Métricas p.6 (LC-RNF)"),
        ("E1_DAS_Criterios_TF_Si", 0, "Plan de Métricas p.6 (LC-DAS)"),
        ("E1_DAS_Criterios_TF_Totales", 4, "Plan de Métricas p.6 (LC-DAS)"),
        ("E1_NC_Propuestas", 33, "Plan de Métricas p.6 (NC-01..NC-33)"),
        ("E1_NC_Confirmadas", 26, "Plan de Métricas p.6 (excluye 7 rechazadas)"),
        ("E1_NC_Rechazadas", 7, "Plan de Métricas p.6 (NC-09,11,18,26,27,28,32)"),
        ("E1_NC_Cerradas", 0, "Plan de Métricas p.7 (cierre E1)"),
        ("E1_Paginas_Brief", 6, "Plan de Métricas p.6"),
        ("E1_Paginas_ERS", 8, "Plan de Métricas p.6"),
        ("E1_Paginas_DAS", 20, "Plan de Métricas p.6"),
        ("E1_NC_Brief", 3, "Plan de Métricas p.6"),
        ("E1_NC_ERS", 16, "Plan de Métricas p.6"),
        ("E1_NC_DAS", 7, "Plan de Métricas p.6"),
        ("E1_Hitos_Ejecutados", 13, "Plan de Métricas p.7"),
        ("E1_Hitos_Planificados", 13, "Plan de Métricas p.7"),
        ("E2_PU_Planificadas", 55, "Informe Técnico PU (PU-01..PU-55)"),
        ("E2_PU_Ejecutadas", sqa_json["summary"]["total"], "sqa-metrics-summary.json"),
        ("E2_PU_PASS", sqa_json["summary"]["passed"], "sqa-metrics-summary.json"),
        ("E2_PU_FAIL", sqa_json["summary"]["failed"], "sqa-metrics-summary.json"),
        ("E2_PU_ERROR", sqa_json["summary"]["errors"], "sqa-metrics-summary.json"),
        ("E2_Modulos_Oficiales_IDDP_C", 7, "Plan de Métricas p.4 y p.9 (decisión aprobada)"),
        ("E2_Componentes_CSV_Desagregados", 8, "jira_issues_entrega2_pruebas_unitarias.csv"),
        ("E2_Frontend_Stmts_Covered", cov.get("statements", {}).get("covered", 159), "Jest coverage-summary.json"),
        ("E2_Frontend_Stmts_Total", cov.get("statements", {}).get("total", 768), "Jest coverage-summary.json"),
        ("E2_Frontend_Branches_Pct", cov.get("branches", {}).get("pct", 9.57) / 100.0, "Jest coverage-summary.json"),
        ("E2_Tolerancia_PU_PASS", 10, "sqa-metrics-summary.json (sub-tolerancia)"),
        ("E2_Tolerancia_PU_Total", 19, "sqa-metrics-summary.json (sub-tolerancia)"),
        ("E2_Tickets_Cerrados_Global", 0, "Auditoría Jira SCRUM 05/12/2026 (0 Bugs cerrados)"),
        ("E2_Defectos_Sistema", 0, "Fase pre-sistema (aún no ejecutadas pruebas sistema)"),
        ("E2_Hitos_Ejecutados_Al_Corte", 2, "Plan de Métricas / CSV consolidado (Estática Código + PU al día)"),
        ("E2_Hitos_Planificados_Al_Corte", 2, "Plan de Métricas / CSV consolidado al 05/12/2026"),
    ]
    param_row_map: Dict[str, int] = {}
    p_start = 72
    for idx, (k, v, src) in enumerate(params):
        r = p_start + idx
        param_row_map[k] = r
        ws_dat.cell(row=r, column=1, value=k).font = FONT_BOLD
        c_val = ws_dat.cell(row=r, column=2, value=v)
        c_val.font = FONT_BODY
        c_val.alignment = Alignment(horizontal="right")
        ws_dat.cell(row=r, column=3, value=src).font = FONT_NOTE
        for ci in range(1, 4):
            ws_dat.cell(row=r, column=ci).border = BORDER_THIN

    def P(name: str) -> str:
        return f"Datos_Limpios!$B${param_row_map[name]}"

    # ------------------------------------------------------------------
    # HOJA 6: Correlacion_Esfuerzo (se llena antes de Metricas_SQA para vincular PEARSON-E2 y TR-IA-E2)
    # ------------------------------------------------------------------
    style_banner(ws_cor, "A1:G1", "CORRELACIÓN ESFUERZO VS. DEFECTOS (PEARSON / SPEARMAN) Y GOBERNANZA IA")

    # Bloque 1: Referencia Histórica Iteración 1 (varianza cero)
    ws_cor["A3"] = "1. Referencia Metodológica — Iteración 1 (PEARSON-E1: Caso Borde de Varianza Cero)"
    ws_cor["A3"].font = FONT_SUB
    style_table_header(ws_cor, 4, ["Integrante / Rol (E1)", "Esfuerzo X (horas)", "NC Confirmadas Y", "Observación"])
    roles_5 = ["Líder General", "Líder Funcional", "Líder Tecnológico", "Líder de Métricas", "Escriba-Auditor"]
    for idx, role in enumerate(roles_5):
        r = 5 + idx
        ws_cor.cell(row=r, column=1, value=role).font = FONT_BODY
        ws_cor.cell(row=r, column=2, value=1.5).number_format = "0.00"
        ws_cor.cell(row=r, column=3, value="").alignment = Alignment(horizontal="center")
        ws_cor.cell(row=r, column=4, value="Plan de Métricas pág. 7: X = 1,5 h constantes; Y no desagregado en CSV local (26 NC totales)").font = FONT_NOTE
        for ci in range(1, 5):
            ws_cor.cell(row=r, column=ci).border = BORDER_THIN

    ws_cor.cell(row=10, column=1, value="Varianza muestral Var(X) / Desv. Est. s_X").font = FONT_BOLD
    ws_cor.cell(row=10, column=2, value="=VAR.S(B5:B9)").number_format = "0.0000"
    ws_cor.cell(row=10, column=3, value="=STDEV.S(B5:B9)").number_format = "0.0000"
    ws_cor.cell(row=10, column=4, value='=IF(STDEV.S(B5:B9)=0,"No calculable (Varianza de X = 0)","Calculable")').font = FONT_BOLD
    for ci in range(1, 5):
        ws_cor.cell(row=10, column=ci).fill = FILL_TOTAL
        ws_cor.cell(row=10, column=ci).border = BORDER_THIN

    # Bloque 2: Captura Operativa Iteración 2 (PEARSON-E2) — celdas listas, protegidas
    ws_cor["A12"] = "2. Matriz de Captura Operativa — Iteración 2 (PEARSON-E2: Pendiente de Worklogs en Jira SCRUM)"
    ws_cor["A12"].font = FONT_SUB
    style_table_header(ws_cor, 13, ["Rol del Equipo SQA", "Horas Reales X (Worklog Jira)", "Defectos Confirmados Y", "Rango X (Spearman)", "Rango Y (Spearman)", "Estado de Captura"])
    for idx, role in enumerate(roles_5):
        r = 14 + idx
        ws_cor.cell(row=r, column=1, value=role).font = FONT_BODY
        for ci in (2, 3):
            c = ws_cor.cell(row=r, column=ci, value=None)
            c.fill = FILL_INPUT
            c.alignment = Alignment(horizontal="right")
        ws_cor.cell(row=r, column=4, value=f'=IF(ISNUMBER(B{r}),RANK.AVG(B{r},$B$14:$B$18),"")')
        ws_cor.cell(row=r, column=5, value=f'=IF(ISNUMBER(C{r}),RANK.AVG(C{r},$C$14:$C$18),"")')
        ws_cor.cell(row=r, column=6, value=f'=IF(AND(ISNUMBER(B{r}),ISNUMBER(C{r})),"Capturado","Pendiente Worklog Jira")').font = FONT_NOTE
        for ci in range(1, 7):
            ws_cor.cell(row=r, column=ci).border = BORDER_THIN

    ws_cor.cell(row=19, column=1, value="Pearson r(X, Y) — PEARSON-E2").font = FONT_BOLD
    ws_cor.cell(
        row=19,
        column=2,
        value='=IF(OR(COUNT(B14:B18)<3,COUNT(C14:C18)<3),"Pendiente / En seguimiento",IF(OR(STDEV.S(B14:B18)=0,STDEV.S(C14:C18)=0),"No calculable (Varianza 0)",IFERROR(PEARSON(B14:B18,C14:C18),"Error")))',
    ).font = FONT_BOLD
    ws_cor.cell(row=19, column=3, value="Umbral Verde: >= 0.70").font = FONT_NOTE
    ws_cor.cell(row=19, column=4, value="Spearman ρ:").font = FONT_BOLD
    ws_cor.cell(
        row=19,
        column=5,
        value='=IF(OR(COUNT(D14:D18)<3,COUNT(E14:E18)<3),"Pendiente / En seguimiento",IFERROR(PEARSON(D14:D18,E14:E18),"No calculable"))',
    ).font = FONT_BOLD
    ws_cor.cell(
        row=19,
        column=6,
        value='=IF(NOT(ISNUMBER(B19)),"Pendiente / En seguimiento",IF(B19>=0.7,"Verde",IF(B19>=0.4,"Amarillo","Rojo")))',
    ).font = FONT_BOLD
    for ci in range(1, 7):
        ws_cor.cell(row=19, column=ci).fill = FILL_TOTAL
        ws_cor.cell(row=19, column=ci).border = BORDER_THIN
    apply_traffic_light_cf(ws_cor, "F19:F19")

    # Bloque 3: Captura Operativa TR-IA-E2 (Gobernanza IA)
    ws_cor["A21"] = "3. Bitácora de Captura Operativa — Tasa de Rechazo IA Iteración 2 (TR-IA-E2)"
    ws_cor["A21"].font = FONT_SUB
    style_table_header(ws_cor, 22, ["Indicador de Auditoría IA", "Valor Capturado", "Unidad", "Estado"])
    ws_cor.cell(row=23, column=1, value="Salidas / Hallazgos de IA Evaluados (Iter. 2)").font = FONT_BODY
    ws_cor.cell(row=23, column=2, value=None).fill = FILL_INPUT
    ws_cor.cell(row=23, column=3, value="ítems").font = FONT_NOTE
    ws_cor.cell(row=23, column=4, value='=IF(ISNUMBER(B23),"Capturado","Pendiente bitácora Escriba-Auditor")').font = FONT_NOTE
    ws_cor.cell(row=24, column=1, value="Salidas / Hallazgos de IA Rechazados por Equipo Humano (Iter. 2)").font = FONT_BODY
    ws_cor.cell(row=24, column=2, value=None).fill = FILL_INPUT
    ws_cor.cell(row=24, column=3, value="ítems").font = FONT_NOTE
    ws_cor.cell(row=24, column=4, value='=IF(ISNUMBER(B24),"Capturado","Pendiente bitácora Escriba-Auditor")').font = FONT_NOTE
    ws_cor.cell(row=25, column=1, value="TR-IA-E2 (%) = (Rechazados / Evaluados)").font = FONT_BOLD
    ws_cor.cell(
        row=25,
        column=2,
        value='=IF(OR(NOT(ISNUMBER(B23)),NOT(ISNUMBER(B24)),B23<=0),"Pendiente / En seguimiento",IFERROR(B24/B23,"Pendiente / En seguimiento"))',
    ).number_format = "0.00%"
    ws_cor.cell(row=25, column=3, value="Rango control: 10% - 30%").font = FONT_NOTE
    ws_cor.cell(
        row=25,
        column=4,
        value='=IF(NOT(ISNUMBER(B25)),"Pendiente / En seguimiento",IF(AND(B25>=0.1,B25<=0.3),"Verde",IF(B25>0.4,"Rojo","Amarillo")))',
    ).font = FONT_BOLD
    for r in (23, 24, 25):
        for ci in range(1, 5):
            ws_cor.cell(row=r, column=ci).border = BORDER_THIN
            if r == 25:
                ws_cor.cell(row=r, column=ci).fill = FILL_TOTAL
    apply_traffic_light_cf(ws_cor, "D25:D25")

    # Bloque 4: Análisis Exploratorio Real (Tamaño de Suite vs Defectos en 8 unidades)
    ws_cor["A27"] = "4. Análisis Exploratorio Real (Datos Observados): Tamaño de Suite (n) vs. Defectos Confirmados (d) en 8 Unidades"
    ws_cor["A27"].font = FONT_SUB
    style_table_header(ws_cor, 28, ["Unidad de Prueba", "Casos Ejecutados (n)", "Defectos Confirmados (d)", "Tasa de Fallo (p_j)", "Rango n", "Rango d"])
    for idx, row in enumerate(PU_UNITS_DATA):
        r = 29 + idx
        ws_cor.cell(row=r, column=1, value=row["Unidad"]).font = FONT_BODY
        ws_cor.cell(row=r, column=2, value=row["n"])
        ws_cor.cell(row=r, column=3, value=row["fail"] + row["error"])
        c_p = ws_cor.cell(row=r, column=4, value=f"=C{r}/B{r}")
        c_p.number_format = "0.00%"
        ws_cor.cell(row=r, column=5, value=f"=RANK.AVG(B{r},$B$29:$B$36)")
        ws_cor.cell(row=r, column=6, value=f"=RANK.AVG(C{r},$C$29:$C$36)")
        for ci in range(1, 7):
            ws_cor.cell(row=r, column=ci).border = BORDER_THIN
    ws_cor.cell(row=37, column=1, value="Pearson r(n, d) / p-valor (SciPy)").font = FONT_BOLD
    ws_cor.cell(row=37, column=2, value="=PEARSON(B29:B36,C29:C36)").number_format = "0.0000"
    ws_cor.cell(row=37, column=3, value=corr_stats["exploratory_suite_size_vs_defects"]["pearson_p_value"]).number_format = "0.0000"
    ws_cor.cell(row=37, column=4, value="Spearman ρ(n, d):").font = FONT_BOLD
    ws_cor.cell(row=37, column=5, value="=PEARSON(E29:E36,F29:F36)").number_format = "0.0000"
    ws_cor.cell(row=37, column=6, value=f"p={corr_stats['exploratory_suite_size_vs_defects']['spearman_p_value']}").font = FONT_NOTE
    for ci in range(1, 7):
        ws_cor.cell(row=37, column=ci).fill = FILL_TOTAL
        ws_cor.cell(row=37, column=ci).border = BORDER_THIN

    # ------------------------------------------------------------------
    # HOJA 3: Metricas_SQA (Cuadro de Mando Integral — 22 métricas con fórmulas)
    # ------------------------------------------------------------------
    style_banner(ws_met, "A1:L1", "CUADRO DE MANDO INTEGRAL DE MÉTRICAS SQA — ENTREGA 1 + ENTREGA 2 (22 INDICADORES)")
    met_headers = [
        "Entrega", "ID_Metrica", "Nombre_Metrica", "Tipo", "Estandar / Subcaracteristica",
        "Formula_Operacional", "Valor_Calculado", "Umbral_Objetivo", "Brecha_vs_Meta",
        "Semaforo", "Fuente_Evidencia", "Observacion_Tecnica"
    ]
    style_table_header(ws_met, 3, met_headers)

    # Definición dinámica de las 22 filas (Rows 4..25)
    # Cada tupla: (Entrega, ID, Nombre, Tipo, Estandar, Formula_Txt, Excel_Val, NumFmt, Meta_Num, Meta_Txt, Brecha_Excel, Sem_Excel, Fuente, Obs)
    metrics_rows = [
        # --- ENTREGA 1 (9) ---
        (
            "Entrega 1 (Estática)", "CEE", "Cobertura de Escenarios de Error", "Producto", "ISO 25010 - Madurez",
            "(HU con error / HU totales) * 100",
            f"={P('E1_HU_Con_Error')}/{P('E1_HU_Totales')}", "0.00%", 0.90, ">= 90.00%",
            "=G4-0.90", '=IF(G4>=0.9,"Verde",IF(G4>=0.7,"Amarillo","Rojo"))',
            "Plan de Métricas p.6 (LC-HU)", "2 de 5 HU con escenarios de error"
        ),
        (
            "Entrega 1 (Estática)", "IDDP", "Índice de Densidad de Defectos Ponderada (DAS)", "Producto", "ISO 25010 / ISO 42010",
            "(5*Crít + 3*May + 1*Men) / 8 vistas",
            f"=(5*{P('E1_DAS_Criticas')}+3*{P('E1_DAS_Mayores')}+1*{P('E1_DAS_Menores')})/{P('E1_DAS_Vistas')}", "0.00", 0.50, "<= 0.50",
            "=G5-0.50", '=IF(G5<=0.5,"Verde",IF(G5<=1.5,"Amarillo","Rojo"))',
            "Plan de Métricas p.6 (DAS)", "23 pts / 8 vistas; exceso +2.38 pts/vista"
        ),
        (
            "Entrega 1 (Estática)", "INAR", "Índice de No Ambigüedad de Requisitos", "Producto", "ISO/IEC/IEEE 29148",
            "(RS no ambiguos / RS totales) * 100",
            f"={P('E1_RS_No_Ambiguos')}/{P('E1_RS_Totales')}", "0.00%", 0.95, ">= 95.00%",
            "=G6-0.95", '=IF(G6>=0.95,"Verde",IF(G6>=0.8,"Amarillo","Rojo"))',
            "Plan de Métricas p.6 (LC-RNF)", "1 de 4 RS verificables sin ambigüedad"
        ),
        (
            "Entrega 1 (Estática)", "CTF", "Criterios de Tolerancia a Fallos Aprobados (DAS)", "Producto", "ISO 25010 - Tolerancia a fallos",
            "(Criterios TF en Sí / 4) * 100",
            f"={P('E1_DAS_Criterios_TF_Si')}/{P('E1_DAS_Criterios_TF_Totales')}", "0.00%", 1.00, "100.00%",
            "=G7-1.00", '=IF(G7>=1,"Verde",IF(G7>=0.75,"Amarillo","Rojo"))',
            "Plan de Métricas p.6 (LC-DAS)", "0 de 4 criterios TF conformes en DAS"
        ),
        (
            "Entrega 1 (Estática)", "TERN-E1", "Tasa de Eficacia en Resolución de NC (Entrega 1)", "Proceso", "IEEE Std 730 Cláusula 5.5",
            "(NC cerradas / NC confirmadas) * 100",
            f"={P('E1_NC_Cerradas')}/{P('E1_NC_Confirmadas')}", "0.00%", 1.00, "100.00%",
            "=G8-1.00", '=IF(G8>=1,"Verde",IF(G8>=0.85,"Amarillo","Rojo"))',
            "Plan de Métricas p.7 (excluye 7 rechazadas)", "0/26 cerradas al cierre E1"
        ),
        (
            "Entrega 1 (Estática)", "TR-IA-E1", "Tasa de Rechazo en Revisión de Hallazgos (E1)", "Proceso", "IEEE 1028 / Gobernanza IA",
            "(NC rechazadas / NC propuestas) * 100",
            f"={P('E1_NC_Rechazadas')}/{P('E1_NC_Propuestas')}", "0.00%", 0.20, "10.00% - 30.00%",
            '=IF(AND(G9>=0.1,G9<=0.3),0,IF(G9<0.1,G9-0.1,G9-0.3))',
            '=IF(AND(G9>=0.1,G9<=0.3),"Verde",IF(G9>0.4,"Rojo","Amarillo"))',
            "Plan de Métricas p.6 (7/33 rechazadas)", "Dentro del rango de control activo humano"
        ),
        (
            "Entrega 1 (Estática)", "DENS-NC", "Densidad de NC por Artefacto Documental (Global)", "Proceso", "ISO/IEC/IEEE 15289",
            "NC confirmadas / Páginas auditadas (34)",
            f"={P('E1_NC_Confirmadas')}/({P('E1_Paginas_Brief')}+{P('E1_Paginas_ERS')}+{P('E1_Paginas_DAS')})", "0.00", 0.50, "<= 0.50",
            "=G10-0.50", '=IF(G10<=0.5,"Verde",IF(G10<=0.75,"Amarillo","Rojo"))',
            "Plan de Métricas p.6 (26 NC / 34 págs)", "Brief 0.50 | ERS 2.00 (Crítico) | DAS 0.35"
        ),
        (
            "Entrega 1 (Estática)", "SPI-SQA-E1", "Índice de Desempeño del Cronograma SQA (Iter. 1)", "Proyecto", "ISO/IEC/IEEE 12207",
            "Hitos ejecutados / Hitos planificados",
            f"={P('E1_Hitos_Ejecutados')}/{P('E1_Hitos_Planificados')}", "0.00", 1.00, ">= 1.00",
            "=G11-1.00", '=IF(G11>=1,"Verde",IF(G11>=0.85,"Amarillo","Rojo"))',
            "Plan de Métricas p.7 (13/13 hitos)", "Cumplimiento total del cronograma E1"
        ),
        (
            "Entrega 1 (Estática)", "PEARSON-E1", "Correlación Esfuerzo vs. NC Detectadas (Iter. 1)", "Proyecto", "Control Estadístico SQA",
            "r(Horas revisor X, NC confirmadas Y)",
            "=Correlacion_Esfuerzo!D10", "@", 0.70, ">= 0.70",
            "N/A", '"N/A"',
            "Plan de Métricas p.7 (X=1.5h cte.)", "Varianza nula Var(X)=0; caso borde documentado"
        ),
        # --- ENTREGA 2 (13) ---
        (
            "Entrega 2 (Código/Din.)", "ICCC-WT", "Índice de Cumplimiento de Confiabilidad en Walkthrough", "Producto", "ISO 25010 - Confiabilidad",
            "(Celdas Pasa / 41 evaluables) * 100",
            "=Datos_Limpios!G68", "0.00%", 0.85, ">= 85.00%",
            "=G13-0.85", '=IF(G13>=0.85,"Verde",IF(G13>=0.65,"Amarillo","Rojo"))',
            "Plan de Métricas p.7 (1/41 Pasa)", "Sin falla (Pasa+Obs): 19.51% | Falla: 80.49%"
        ),
        (
            "Entrega 2 (Código/Din.)", "ICCC-INS", "Índice de Cumplimiento en Inspección de Código", "Producto", "ISO 25010 - Confiabilidad (22)",
            "(Criterios Cumple / 22 aplicables) * 100",
            f'=COUNTIF(Datos_Limpios!G{ins_start}:G{ins_end},"Cumple")/COUNTA(Datos_Limpios!A{ins_start}:A{ins_end})', "0.00%", 0.85, ">= 85.00%",
            "=G14-0.85", '=IF(G14>=0.85,"Verde",IF(G14>=0.7,"Amarillo","Rojo"))',
            "jira_issues_entrega2_inspeccion_codigo.csv", "0/22 conformes (16 conf. PU + 6 estática/WT)"
        ),
        (
            "Entrega 2 (Código/Din.)", "TAPD", "Tasa de Aprobación de Pruebas Dinámicas (Unitarias)", "Producto", "ISO/IEC/IEEE 29119",
            "(PASS [25] / Ejecutadas [55]) * 100",
            f"={P('E2_PU_PASS')}/{P('E2_PU_Ejecutadas')}", "0.00%", 0.95, ">= 95.00%",
            "=G15-0.95", '=IF(G15>=0.95,"Verde",IF(G15>=0.8,"Amarillo","Rojo"))',
            "sqa-metrics-summary.json (Surefire + Jest)", "25 PASS, 28 FAIL, 2 ERROR (30 defectos)"
        ),
        (
            "Entrega 2 (Código/Din.)", "CCLC", "Cobertura de Código en Lógica Crítica (Frontend Jest)", "Producto", "ISO 25010 - Madurez (AF-01)",
            "(Sentencias cubiertas / Totales) * 100",
            f"={P('E2_Frontend_Stmts_Covered')}/{P('E2_Frontend_Stmts_Total')}", "0.00%", 0.70, ">= 70.00%",
            "=G16-0.70", '=IF(G16>=0.7,"Verde",IF(G16>=0.5,"Amarillo","Rojo"))',
            "Jest coverage-summary.json / pom.xml", "Frontend: 20.70% Stmts (9.57% Branch) | Backend: 0% sin JaCoCo"
        ),
        (
            "Entrega 2 (Código/Din.)", "TTFA", "Tasa de Tolerancia a Fallos en Escenarios Negativos", "Producto", "ISO 25010 - Tolerancia a fallos",
            "(Casos negativos controlados / Total) * 100",
            f"={P('E2_Tolerancia_PU_PASS')}/{P('E2_Tolerancia_PU_Total')}", "0.00%", 1.00, "100.00%",
            "=G17-1.00", '=IF(G17>=1,"Verde",IF(G17>=0.9,"Amarillo","Rojo"))',
            "sqa-metrics-summary.json (10/19)", "Unitaria 52.63% (10/19) | Capa API/UI: 0.00% (0/11)"
        ),
        (
            "Entrega 2 (Código/Din.)", "IDDP-C", "Índice de Densidad de Defectos Ponderada en Código", "Producto", "ISO 25010 / IEEE Std 1061",
            "(5*Crít + 3*May + 1*Men) / 7 módulos oficiales",
            f"=(5*COUNTIF(Datos_Limpios!F{pu_start}:F{pu_end},\"Crítica\")+3*COUNTIF(Datos_Limpios!F{pu_start}:F{pu_end},\"Mayor\")+1*COUNTIF(Datos_Limpios!F{pu_start}:F{pu_end},\"Menor\"))/{P('E2_Modulos_Oficiales_IDDP_C')}",
            "0.00", 1.00, "<= 1.00",
            "=G18-1.00", '=IF(G18<=1,"Verde",IF(G18<=2.5,"Amarillo","Rojo"))',
            "jira_issues_entrega2_pruebas_unitarias.csv", "122 pts / 7 módulos = 17.43 (8 comp. CSV: 15.25)"
        ),
        (
            "Entrega 2 (Código/Din.)", "TERN-G", "Tasa de Eficacia en Resolución de Hallazgos (Global E1+E2)", "Proceso", "IEEE Std 730 Cláusula 5.5",
            "(Cerrados E1+E2 / Confirmados [26+33+30]) * 100",
            f"={P('E2_Tickets_Cerrados_Global')}/({P('E1_NC_Confirmadas')}+Datos_Limpios!E68+COUNTA(Datos_Limpios!A{pu_start}:A{pu_end}))",
            "0.00%", 1.00, "100.00%",
            "=G19-1.00", '=IF(G19>=1,"Verde",IF(G19>=0.85,"Amarillo","Rojo"))',
            "Consolidado E1(26)+WT(33)+PU(30)=89 | Jira SCRUM", "0/89 en línea base (cero modif. prod. en auditoría)"
        ),
        (
            "Entrega 2 (Código/Din.)", "DRE", "Eficiencia de Remoción de Defectos (Pre-Sistema)", "Proceso", "IEEE Std 730 / Proceso",
            "(Estática + Unitarias) / (Total Ciclo) * 100",
            f"=({P('E1_NC_Confirmadas')}+Datos_Limpios!E68+COUNTA(Datos_Limpios!A{pu_start}:A{pu_end}))/({P('E1_NC_Confirmadas')}+Datos_Limpios!E68+COUNTA(Datos_Limpios!A{pu_start}:A{pu_end})+{P('E2_Defectos_Sistema')})",
            "0.00%", 0.85, ">= 85.00%",
            "=G20-0.85", '=IF(G20>=0.85,"Verde",IF(G20>=0.7,"Amarillo","Rojo"))',
            "89 defectos aislados antes de sistema", "100% pre-sistema (pendiente fase sistema/E2E)"
        ),
        (
            "Entrega 2 (Código/Din.)", "TR-IA-E2", "Tasa de Rechazo de Salidas y Hallazgos de IA (Iter. 2)", "Proceso", "Gobernanza IA / Escriba-Auditor",
            "(Salidas IA rechazadas / Evaluadas) * 100",
            "=Correlacion_Esfuerzo!B25", "0.00%", 0.20, "10.00% - 30.00%",
            '=IF(ISNUMBER(G21),IF(AND(G21>=0.1,G21<=0.3),0,IF(G21<0.1,G21-0.1,G21-0.3)),"Pendiente")',
            "=Correlacion_Esfuerzo!D25",
            "Bitácora Escriba-Auditor (hoja Correlacion_Esfuerzo)", "Pendiente captura real en bitácora (sin estimar)"
        ),
        (
            "Entrega 2 (Código/Din.)", "ITBED", "Índice de Trazabilidad Bidireccional Estática–Dinámica", "Proceso", "ISO/IEC/IEEE 29119",
            "(Defectos PU trazados a criterios / 30) * 100",
            f'=COUNTIF(Datos_Limpios!I{pu_start}:I{pu_end},"<>")/COUNTA(Datos_Limpios!A{pu_start}:A{pu_end})',
            "0.00%", 1.00, "100.00%",
            "=G22-1.00", '=IF(G22>=1,"Verde",IF(G22>=0.85,"Amarillo","Rojo"))',
            "jira_issues_entrega2_pruebas_unitarias.csv", "100% a criterios AF/DI/TF/RE (30/30); 60% a H-xx (18/30)"
        ),
        (
            "Entrega 2 (Código/Din.)", "SPI-SQA-E2", "Índice de Desempeño del Cronograma SQA (Iter. 2)", "Proyecto", "ISO/IEC/IEEE 12207",
            "Hitos Iter. 2 completados / Planificados al corte",
            f"={P('E2_Hitos_Ejecutados_Al_Corte')}/{P('E2_Hitos_Planificados_Al_Corte')}", "0.00", 1.00, ">= 1.00",
            "=G23-1.00", '=IF(G23>=1,"Verde",IF(G23>=0.85,"Amarillo","Rojo"))',
            "Cronograma corte 05/12/2026 (cierre 14/12)", "Entregables técnicos al día; sincronización Jira pendiente"
        ),
        (
            "Entrega 2 (Código/Din.)", "ICEP", "Índice de Cobertura de Ejecución del Plan de Pruebas (Unit.)", "Proyecto", "ISO/IEC/IEEE 29119",
            "(PU ejecutadas [55] / PU planificadas [55]) * 100",
            f"={P('E2_PU_Ejecutadas')}/{P('E2_PU_Planificadas')}", "0.00%", 1.00, "100.00%",
            "=G24-1.00", '=IF(G24>=1,"Verde",IF(G24>=0.85,"Amarillo","Rojo"))',
            "Informe Técnico PU (55/55 ejecutadas)", "100% batería unitaria; Integración y E2E en ciclo siguiente"
        ),
        (
            "Entrega 2 (Código/Din.)", "PEARSON-E2", "Correlación Esfuerzo Individual vs. Defectos (Iter. 2)", "Proyecto", "Control Estadístico SQA",
            "r(Horas individuales X, Defectos confirmados Y)",
            "=Correlacion_Esfuerzo!B19", "0.0000", 0.70, ">= 0.70",
            '=IF(ISNUMBER(G25),G25-0.70,"Pendiente")',
            "=Correlacion_Esfuerzo!F19",
            "Worklogs Jira SCRUM (hoja Correlacion_Esfuerzo)", "Pendiente registro de horas individuales (0s en Jira)"
        ),
    ]

    for idx, m in enumerate(metrics_rows):
        r = 4 + idx
        entrega, mid, nombre, tipo, est, form_txt, val_excel, num_fmt, _meta_num, meta_txt, brecha_excel, sem_excel, fuente, obs = m
        row_vals = [entrega, mid, nombre, tipo, est, form_txt, val_excel, meta_txt, brecha_excel, sem_excel if sem_excel != '"N/A"' else "N/A", fuente, obs]
        for ci, v in enumerate(row_vals, start=1):
            cell = ws_met.cell(row=r, column=ci, value=v)
            cell.font = FONT_BOLD if ci in (2, 7, 10) else FONT_BODY
            cell.border = BORDER_THIN
            if idx % 2 == 1:
                cell.fill = FILL_ZEBRA
            if ci in (2, 4, 7, 8, 9, 10):
                cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            else:
                cell.alignment = Alignment(vertical="center", wrap_text=True)
            if ci == 7 and num_fmt != "@":
                cell.number_format = num_fmt
            if ci == 9 and isinstance(v, str) and v.startswith("="):
                cell.number_format = "+0.00%;-0.00%;0.00%" if "%" in num_fmt else "+0.00;-0.00;0.00"
        ws_met.row_dimensions[r].height = 24

    apply_traffic_light_cf(ws_met, "J4:J25")

    # Nota técnica sobre IDDP-C (7 vs 8 módulos)
    ws_met["A27"] = "Nota Técnica IDDP-C (Gobernanza):"
    ws_met["A27"].font = FONT_SUB
    ws_met.merge_cells("B27:L27")
    ws_met["B27"] = (
        f"El valor oficial IDDP-C usa el denominador de 7 módulos del Plan de Métricas (agrupando Seguridad + GlobalExceptionHandler en Seguridad/Dashboard/Advice: 122/7 = 17.43). "
        f"Desagregando los 8 componentes individuales del CSV (jira_issues_entrega2_pruebas_unitarias.csv), el índice es 122/8 = 15.25 pts/componente (igualmente en semáforo Rojo > 2.50)."
    )
    ws_met["B27"].font = FONT_NOTE
    ws_met["B27"].alignment = Alignment(wrap_text=True)
    ws_met.row_dimensions[27].height = 30

    # ------------------------------------------------------------------
    # HOJA 4: Pareto (80/20 dinámico con fórmulas SUMIF/COUNTIF + Gráfico)
    # ------------------------------------------------------------------
    style_banner(ws_par, "A1:I1", "ANÁLISIS DE PARETO (80/20) — CONCENTRACIÓN DE DEFECTOS Y RIESGO PONDERADO")

    # Tabla A: Pareto por 7 Módulos Oficiales (Rows 4..10, Total 11)
    ws_par["A2"] = "1. Pareto por Módulo Oficial (7 Módulos del Plan de Métricas — Puntos Ponderados 5C + 3M + 1m)"
    ws_par["A2"].font = FONT_SUB
    par_headers = ["Modulo_Oficial_7", "Defectos_Total", "Criticos", "Mayores", "Puntos_Ponderados", "%_Puntos", "%_Acum_Puntos", "Zona_Pareto_80_20"]
    style_table_header(ws_par, 3, par_headers)
    pm_start = 4
    for idx, row in pareto_mod.iterrows():
        r = pm_start + idx
        mod = row["Modulo_Oficial_7"]
        ws_par.cell(row=r, column=1, value=mod).font = FONT_BOLD
        ws_par.cell(row=r, column=2, value=f'=COUNTIF(Datos_Limpios!$E${pu_start}:$E${pu_end},A{r})')
        ws_par.cell(row=r, column=3, value=f'=COUNTIFS(Datos_Limpios!$E${pu_start}:$E${pu_end},A{r},Datos_Limpios!$F${pu_start}:$F${pu_end},"Crítica")')
        ws_par.cell(row=r, column=4, value=f'=COUNTIFS(Datos_Limpios!$E${pu_start}:$E${pu_end},A{r},Datos_Limpios!$F${pu_start}:$F${pu_end},"Mayor")')
        ws_par.cell(row=r, column=5, value=f'=SUMIF(Datos_Limpios!$E${pu_start}:$E${pu_end},A{r},Datos_Limpios!$G${pu_start}:$G${pu_end})')
        c_pct = ws_par.cell(row=r, column=6, value=f"=E{r}/$E$11")
        c_pct.number_format = "0.00%"
        c_acm = ws_par.cell(row=r, column=7, value=f"=SUM($F${pm_start}:F{r})")
        c_acm.number_format = "0.00%"
        ws_par.cell(row=r, column=8, value=f'=IF(OR(G{r}<=0.80,AND(ROW()>{pm_start},G{r-1}<0.80)),"Vital Few (80%)","Resto (20%)")')
        for ci in range(1, 9):
            ws_par.cell(row=r, column=ci).border = BORDER_THIN
            if ci >= 2:
                ws_par.cell(row=r, column=ci).alignment = Alignment(horizontal="center")

    ws_par.cell(row=11, column=1, value="TOTAL (7 MÓDULOS)").font = FONT_BOLD
    for ci, col_l in [(2, "B"), (3, "C"), (4, "D"), (5, "E")]:
        ws_par.cell(row=11, column=ci, value=f"=SUM({col_l}4:{col_l}10)").font = FONT_BOLD
    ws_par.cell(row=11, column=6, value="=SUM(F4:F10)").number_format = "0.00%"
    ws_par.cell(row=11, column=7, value="=G10").number_format = "0.00%"
    ws_par.cell(row=11, column=8, value="IDDP-C = E11/7 →").font = FONT_BOLD
    ws_par.cell(row=11, column=9, value="=E11/7").number_format = "0.00"
    for ci in range(1, 10):
        ws_par.cell(row=11, column=ci).fill = FILL_TOTAL
        ws_par.cell(row=11, column=ci).border = BORDER_THIN

    # Tabla B: Pareto por Criterio de Inspección Principal (Rows 14..26)
    ws_par["A13"] = "2. Pareto por Criterio de Inspección Principal (AF / DI / TF / RE — 30 Defectos Confirmados)"
    ws_par["A13"].font = FONT_SUB
    style_table_header(ws_par, 14, ["Criterio_Principal", "Defectos", "Puntos_Ponderados", "%_Puntos", "%_Acum_Puntos", "Zona_Pareto_80_20"])
    pc_start = 15
    pc_end = pc_start + len(pareto_crit) - 1
    pc_tot = pc_end + 1
    for idx, row in pareto_crit.iterrows():
        r = pc_start + idx
        ws_par.cell(row=r, column=1, value=row["Criterio_Principal"]).font = FONT_BOLD
        ws_par.cell(row=r, column=2, value=f'=COUNTIF(Datos_Limpios!$J${pu_start}:$J${pu_end},A{r})')
        ws_par.cell(row=r, column=3, value=f'=SUMIF(Datos_Limpios!$J${pu_start}:$J${pu_end},A{r},Datos_Limpios!$G${pu_start}:$G${pu_end})')
        ws_par.cell(row=r, column=4, value=f"=C{r}/$C${pc_tot}").number_format = "0.00%"
        ws_par.cell(row=r, column=5, value=f"=SUM($D${pc_start}:D{r})").number_format = "0.00%"
        ws_par.cell(row=r, column=6, value=f'=IF(OR(E{r}<=0.80,AND(ROW()>{pc_start},E{r-1}<0.80)),"Vital Few (80%)","Resto (20%)")')
        for ci in range(1, 7):
            ws_par.cell(row=r, column=ci).border = BORDER_THIN
            if ci >= 2:
                ws_par.cell(row=r, column=ci).alignment = Alignment(horizontal="center")
    ws_par.cell(row=pc_tot, column=1, value="TOTAL CRITERIOS").font = FONT_BOLD
    ws_par.cell(row=pc_tot, column=2, value=f"=SUM(B{pc_start}:B{pc_end})").font = FONT_BOLD
    ws_par.cell(row=pc_tot, column=3, value=f"=SUM(C{pc_start}:C{pc_end})").font = FONT_BOLD
    ws_par.cell(row=pc_tot, column=4, value=f"=SUM(D{pc_start}:D{pc_end})").number_format = "0.00%"
    ws_par.cell(row=pc_tot, column=5, value=f"=E{pc_end}").number_format = "0.00%"
    for ci in range(1, 7):
        ws_par.cell(row=pc_tot, column=ci).fill = FILL_TOTAL
        ws_par.cell(row=pc_tot, column=ci).border = BORDER_THIN

    # Tabla C: Desagregación técnica de 8 Componentes CSV (Rows pc_tot+3..)
    c8_hdr_row = pc_tot + 3
    ws_par.cell(row=c8_hdr_row - 1, column=1, value="3. Desagregación Técnica de los 8 Componentes del CSV (Nota IDDP-C: 122 / 8 = 15.25)").font = FONT_SUB
    style_table_header(ws_par, c8_hdr_row, ["Component_CSV", "Defectos", "Puntos_Ponderados", "%_Puntos"])
    c8_start = c8_hdr_row + 1
    c8_end = c8_start + len(pareto_raw) - 1
    c8_tot = c8_end + 1
    for idx, row in pareto_raw.iterrows():
        r = c8_start + idx
        ws_par.cell(row=r, column=1, value=row["Components"]).font = FONT_BODY
        ws_par.cell(row=r, column=2, value=f'=COUNTIF(Datos_Limpios!$D${pu_start}:$D${pu_end},A{r})')
        ws_par.cell(row=r, column=3, value=f'=SUMIF(Datos_Limpios!$D${pu_start}:$D${pu_end},A{r},Datos_Limpios!$G${pu_start}:$G${pu_end})')
        ws_par.cell(row=r, column=4, value=f"=C{r}/$C${c8_tot}").number_format = "0.00%"
        for ci in range(1, 5):
            ws_par.cell(row=r, column=ci).border = BORDER_THIN
    ws_par.cell(row=c8_tot, column=1, value="TOTAL (8 COMPONENTES) / Promedio").font = FONT_BOLD
    ws_par.cell(row=c8_tot, column=2, value=f"=SUM(B{c8_start}:B{c8_end})").font = FONT_BOLD
    ws_par.cell(row=c8_tot, column=3, value=f"=SUM(C{c8_start}:C{c8_end})").font = FONT_BOLD
    ws_par.cell(row=c8_tot, column=4, value=f"=C{c8_tot}/8").number_format = "0.00"
    for ci in range(1, 5):
        ws_par.cell(row=c8_tot, column=ci).fill = FILL_TOTAL
        ws_par.cell(row=c8_tot, column=ci).border = BORDER_THIN

    img_pareto = XLImage(str(chart_paths["pareto"]))
    img_pareto.width = 620
    img_pareto.height = 325
    ws_par.add_image(img_pareto, "H14")

    # ------------------------------------------------------------------
    # HOJA 5: Grafico_p (Control Estadístico de Proporción p + Gráfico)
    # ------------------------------------------------------------------
    style_banner(ws_pch, "A1:J1", "GRÁFICO DE CONTROL ESTADÍSTICO p — PROPORCIÓN DE DEFECTOS (LÍMITES VARIABLES 2σ Y 3σ)")

    # Tabla 1: 8 Unidades de Prueba Unitaria (Rows 4..11, Total 12)
    ws_pch["A2"] = "1. Gráfico de Control p por Unidad de Prueba Unitaria (N = 55 pruebas, D = 30 defectos)"
    ws_pch["A2"].font = FONT_SUB
    p_headers = ["Unidad_Muestra", "Tamano_n", "Defectos_d", "Proporcion_p_j", "p_barra", "Sigma_j", "LCI_3sigma", "LCS_3sigma", "LCS_2sigma", "Estado_Control"]
    style_table_header(ws_pch, 3, p_headers)
    for idx, row in p_units.iterrows():
        r = 4 + idx
        ws_pch.cell(row=r, column=1, value=row["Unidad"]).font = FONT_BOLD
        ws_pch.cell(row=r, column=2, value=int(row["n"]))
        ws_pch.cell(row=r, column=3, value=int(row["defectos"]))
        ws_pch.cell(row=r, column=4, value=f"=C{r}/B{r}").number_format = "0.00%"
        ws_pch.cell(row=r, column=5, value="=$C$12/$B$12").number_format = "0.00%"
        ws_pch.cell(row=r, column=6, value=f"=SQRT(E{r}*(1-E{r})/B{r})").number_format = "0.0000"
        ws_pch.cell(row=r, column=7, value=f"=MAX(0,E{r}-3*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=8, value=f"=MIN(1,E{r}+3*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=9, value=f"=MIN(1,E{r}+2*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=10, value=f'=IF(OR(D{r}>H{r},D{r}<G{r}),"Fuera de control (3σ)",IF(OR(D{r}>I{r},D{r}<MAX(0,E{r}-2*F{r})),"Alerta (zona 2σ–3σ)","Bajo control estadístico"))')
        for ci in range(1, 11):
            ws_pch.cell(row=r, column=ci).border = BORDER_THIN
            if ci >= 2:
                ws_pch.cell(row=r, column=ci).alignment = Alignment(horizontal="center")

    ws_pch.cell(row=12, column=1, value="TOTAL / LÍNEA CENTRAL").font = FONT_BOLD
    ws_pch.cell(row=12, column=2, value="=SUM(B4:B11)").font = FONT_BOLD
    ws_pch.cell(row=12, column=3, value="=SUM(C4:C11)").font = FONT_BOLD
    ws_pch.cell(row=12, column=4, value="=C12/B12").number_format = "0.00%"
    ws_pch.cell(row=12, column=5, value="=D12").number_format = "0.00%"
    ws_pch.cell(row=12, column=10, value='=COUNTIF(J4:J11,"Fuera*")&" fuera 3σ | "&COUNTIF(J4:J11,"Alerta*")&" alerta 2σ"').font = FONT_BOLD
    for ci in range(1, 11):
        ws_pch.cell(row=12, column=ci).fill = FILL_TOTAL
        ws_pch.cell(row=12, column=ci).border = BORDER_THIN

    # Tabla 2: Subcaracterísticas ISO 25010 en Pruebas Unitarias (Rows 16..19, Total 20)
    ws_pch["A14"] = "2. Gráfico de Control p por Subcaracterística ISO/IEC 25010 — Pruebas Unitarias (N = 55, D = 30)"
    ws_pch["A14"].font = FONT_SUB
    style_table_header(ws_pch, 15, p_headers)
    for idx, row in p_sub.iterrows():
        r = 16 + idx
        ws_pch.cell(row=r, column=1, value=row["Subcaracteristica"]).font = FONT_BOLD
        ws_pch.cell(row=r, column=2, value=int(row["n"]))
        ws_pch.cell(row=r, column=3, value=int(row["defectos"]))
        ws_pch.cell(row=r, column=4, value=f"=C{r}/B{r}").number_format = "0.00%"
        ws_pch.cell(row=r, column=5, value="=$C$20/$B$20").number_format = "0.00%"
        ws_pch.cell(row=r, column=6, value=f"=SQRT(E{r}*(1-E{r})/B{r})").number_format = "0.0000"
        ws_pch.cell(row=r, column=7, value=f"=MAX(0,E{r}-3*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=8, value=f"=MIN(1,E{r}+3*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=9, value=f"=MIN(1,E{r}+2*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=10, value=f'=IF(OR(D{r}>H{r},D{r}<G{r}),"Fuera de control (3σ)",IF(OR(D{r}>I{r},D{r}<MAX(0,E{r}-2*F{r})),"Alerta (zona 2σ–3σ)","Bajo control estadístico"))')
        for ci in range(1, 11):
            ws_pch.cell(row=r, column=ci).border = BORDER_THIN
            if ci >= 2:
                ws_pch.cell(row=r, column=ci).alignment = Alignment(horizontal="center")

    ws_pch.cell(row=20, column=1, value="TOTAL PU ISO 25010").font = FONT_BOLD
    ws_pch.cell(row=20, column=2, value="=SUM(B16:B19)").font = FONT_BOLD
    ws_pch.cell(row=20, column=3, value="=SUM(C16:C19)").font = FONT_BOLD
    ws_pch.cell(row=20, column=4, value="=C20/B20").number_format = "0.00%"
    ws_pch.cell(row=20, column=5, value="=D20").number_format = "0.00%"
    for ci in range(1, 11):
        ws_pch.cell(row=20, column=ci).fill = FILL_TOTAL
        ws_pch.cell(row=20, column=ci).border = BORDER_THIN

    img_p = XLImage(str(chart_paths["pchart"]))
    img_p.width = 680
    img_p.height = 350
    ws_pch.add_image(img_p, "A22")

    # ------------------------------------------------------------------
    # HOJA 1: Resumen_Ejecutivo (vinculada dinámicamente a Metricas_SQA)
    # ------------------------------------------------------------------
    style_banner(ws_res, "A1:H1", "RESUMEN EJECUTIVO — LÍDER DE MÉTRICAS SQA (SISTEMA KÁLAMO | CORTE 05/12/2026)")

    meta_rows = [
        ("Fecha y Hora de Corte:", CUTOFF_TIMESTAMP, "Proyecto Jira Auditado:", "Equipo 11 SQA (SCRUM) — sin modificar"),
        ("Característica ISO 25010:", "Confiabilidad (4 Subcaracterísticas)", "Veredicto Global:", "NO CONFORME (Alto Riesgo de Confiabilidad)"),
        ("Regla de Gobernanza:", "Cero modificaciones a código productivo", "Datos Pendientes:", "PEARSON-E2 (Worklogs) y TR-IA-E2 (Bitácora)"),
    ]
    for idx, (k1, v1, k2, v2) in enumerate(meta_rows, start=3):
        ws_res.cell(row=idx, column=1, value=k1).font = FONT_BOLD
        ws_res.merge_cells(start_row=idx, start_column=2, end_row=idx, end_column=4)
        ws_res.cell(row=idx, column=2, value=v1).font = FONT_BODY
        ws_res.cell(row=idx, column=5, value=k2).font = FONT_BOLD
        ws_res.merge_cells(start_row=idx, start_column=6, end_row=idx, end_column=8)
        c_v2 = ws_res.cell(row=idx, column=6, value=v2)
        c_v2.font = FONT_RED if "NO CONFORME" in v2 else FONT_BODY
        if "NO CONFORME" in v2:
            c_v2.fill = FILL_RED
        for ci in range(1, 9):
            ws_res.cell(row=idx, column=ci).border = BORDER_THIN

    # Distribución Semafórica (dinámica desde Metricas_SQA!J4:J25)
    ws_res["A7"] = "1. Distribución Semafórica Consolidada (22 Métricas: Entrega 1 + Entrega 2)"
    ws_res["A7"].font = FONT_SUB
    style_table_header(ws_res, 8, ["Estado Semafórico", "Cantidad", "% del Catálogo", "Interpretación"])
    sem_summary = [
        ("Verde", '=COUNTIF(Metricas_SQA!J4:J25,"Verde")', "=B9/$B$14", "Dentro de meta / control activo"),
        ("Amarillo", '=COUNTIF(Metricas_SQA!J4:J25,"Amarillo")', "=B10/$B$14", "Zona de alerta — requiere seguimiento"),
        ("Rojo", '=COUNTIF(Metricas_SQA!J4:J25,"Rojo")', "=B11/$B$14", "Incumplimiento crítico — bloquea cierre"),
        ("Pendiente / En seguimiento", '=COUNTIF(Metricas_SQA!J4:J25,"Pendiente / En seguimiento")', "=B12/$B$14", "Sin datos fuente aún (PEARSON-E2, TR-IA-E2)"),
        ("N/A", '=COUNTIF(Metricas_SQA!J4:J25,"N/A")', "=B13/$B$14", "Caso borde varianza cero (PEARSON-E1)"),
    ]
    for idx, (st, f_cnt, f_pct, desc) in enumerate(sem_summary, start=9):
        ws_res.cell(row=idx, column=1, value=st).font = FONT_BOLD
        ws_res.cell(row=idx, column=2, value=f_cnt).alignment = Alignment(horizontal="center")
        c_p = ws_res.cell(row=idx, column=3, value=f_pct)
        c_p.number_format = "0.00%"
        c_p.alignment = Alignment(horizontal="center")
        ws_res.merge_cells(start_row=idx, start_column=4, end_row=idx, end_column=8)
        ws_res.cell(row=idx, column=4, value=desc).font = FONT_BODY
        for ci in range(1, 9):
            ws_res.cell(row=idx, column=ci).border = BORDER_THIN
    ws_res.cell(row=14, column=1, value="TOTAL MÉTRICAS").font = FONT_BOLD
    ws_res.cell(row=14, column=2, value="=SUM(B9:B13)").font = FONT_BOLD
    ws_res.cell(row=14, column=3, value="=SUM(C9:C13)").number_format = "0.00%"
    for ci in range(1, 9):
        ws_res.cell(row=14, column=ci).fill = FILL_TOTAL
        ws_res.cell(row=14, column=ci).border = BORDER_THIN
    apply_traffic_light_cf(ws_res, "A9:A13")

    # KPIs Clave Entrega 2 (enlazados a Metricas_SQA)
    ws_res["A16"] = "2. Indicadores Críticos de Confiabilidad — Línea Base Entrega 2 (Vinculados a Metricas_SQA)"
    ws_res["A16"].font = FONT_SUB
    style_table_header(ws_res, 17, ["Código", "Indicador Clave", "Valor Actual", "Umbral Verde", "Brecha", "Semáforo"])
    key_rows = [13, 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 21, 25]
    for idx, m_row in enumerate(key_rows, start=18):
        ws_res.cell(row=idx, column=1, value=f"=Metricas_SQA!B{m_row}").font = FONT_BOLD
        ws_res.cell(row=idx, column=2, value=f"=Metricas_SQA!C{m_row}").font = FONT_BODY
        c_v = ws_res.cell(row=idx, column=3, value=f"=Metricas_SQA!G{m_row}")
        c_v.font = FONT_BOLD
        c_v.alignment = Alignment(horizontal="center")
        c_v.number_format = ws_met.cell(row=m_row, column=7).number_format
        ws_res.cell(row=idx, column=4, value=f"=Metricas_SQA!H{m_row}").alignment = Alignment(horizontal="center")
        c_b = ws_res.cell(row=idx, column=5, value=f"=Metricas_SQA!I{m_row}")
        c_b.alignment = Alignment(horizontal="center")
        c_b.number_format = ws_met.cell(row=m_row, column=9).number_format
        ws_res.cell(row=idx, column=6, value=f"=Metricas_SQA!J{m_row}").alignment = Alignment(horizontal="center")
        for ci in range(1, 7):
            ws_res.cell(row=idx, column=ci).border = BORDER_THIN
    apply_traffic_light_cf(ws_res, "F18:F30")

    img_comp = XLImage(str(chart_paths["comparativa"]))
    img_comp.width = 640
    img_comp.height = 330
    ws_res.add_image(img_comp, "A32")

    # Ajustes de visualización y autofit en todas las hojas
    for ws in (ws_res, ws_dat, ws_met, ws_par, ws_pch, ws_cor):
        ws.views.sheetView[0].showGridLines = True
        auto_fit_columns(ws)

    # Anchos específicos recomendados para lectura cómoda
    ws_met.column_dimensions["C"].width = 38
    ws_met.column_dimensions["F"].width = 36
    ws_met.column_dimensions["K"].width = 32
    ws_met.column_dimensions["L"].width = 40
    ws_res.column_dimensions["B"].width = 42

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(EXCEL_OUT)


# ==============================================================================
# 6. EJECUCIÓN PRINCIPAL
# ==============================================================================

def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df_pu, df_ins, df_met, sqa_json = load_inputs()

    df_units = pd.DataFrame(PU_UNITS_DATA)
    df_units["defectos"] = df_units["fail"] + df_units["error"]

    df_pu_sub = pd.DataFrame(PU_SUBCHAR_DATA)
    df_pu_sub["defectos"] = df_pu_sub["fail"] + df_pu_sub["error"]

    df_wt = pd.DataFrame(WALKTHROUGH_DATA)

    # 1. Pareto
    pareto_mod = compute_pareto(df_pu, "Modulo_Oficial_7", "Peso_Severidad", "DEF_ID")
    pareto_raw = compute_pareto(df_pu, "Components", "Peso_Severidad", "DEF_ID")
    pareto_crit = compute_pareto(df_pu, "Criterio_Principal", "Peso_Severidad", "DEF_ID")

    # 2. Gráfico de control p
    p_units, p_bar_units = compute_p_chart(df_units, "Unidad", "n", "defectos")
    p_sub, p_bar_sub = compute_p_chart(df_pu_sub, "Subcaracteristica", "n", "defectos")
    p_wt, p_bar_wt = compute_p_chart(df_wt, "Subcaracteristica", "Evaluables", "Falla")

    # 3. Correlaciones
    corr_stats = compute_correlations(df_units)

    # 4. Gráficos
    chart_paths = generate_charts(pareto_mod, p_units, df_pu_sub, df_wt)

    # 5. Libro Excel Maestro
    build_workbook(
        df_pu=df_pu,
        df_ins=df_ins,
        sqa_json=sqa_json,
        pareto_mod=pareto_mod,
        pareto_raw=pareto_raw,
        pareto_crit=pareto_crit,
        p_units=p_units,
        p_sub=p_sub,
        p_wt=p_wt,
        corr_stats=corr_stats,
        chart_paths=chart_paths,
    )

    # 6. Exportar JSON con resultados exactos del procesamiento estadístico
    total_pts = int(df_pu["Peso_Severidad"].sum())
    summary_payload = {
        "cutoff_timestamp": CUTOFF_TIMESTAMP,
        "iddp_c_official_7_modules": round(total_pts / 7.0, 2),
        "iddp_c_raw_8_components": round(total_pts / 8.0, 2),
        "total_weighted_points": total_pts,
        "pareto_7_modules": pareto_mod.to_dict(orient="records"),
        "pareto_8_components": pareto_raw.to_dict(orient="records"),
        "pareto_criteria": pareto_crit.to_dict(orient="records"),
        "p_chart_units": {
            "p_bar": round(p_bar_units, 4),
            "rows": p_units.to_dict(orient="records"),
        },
        "p_chart_subcharacteristics_pu": {
            "p_bar": round(p_bar_sub, 4),
            "rows": p_sub.to_dict(orient="records"),
        },
        "p_chart_walkthrough": {
            "p_bar": round(p_bar_wt, 4),
            "rows": p_wt.to_dict(orient="records"),
        },
        "correlations": corr_stats,
        "generated_files": {
            "excel": str(EXCEL_OUT),
            "charts": {k: str(v) for k, v in chart_paths.items()},
        },
    }
    with open(STATS_JSON_OUT, "w", encoding="utf-8") as fh:
        json.dump(summary_payload, fh, indent=2, ensure_ascii=False)

    print("=== PROCESAMIENTO ESTADISTICO COMPLETADO ===")
    print(f"Excel generado: {EXCEL_OUT}")
    print(f"Total puntos ponderados DEF-01..30: {total_pts} | IDDP-C (7 mod): {total_pts/7:.2f} | (8 comp CSV): {total_pts/8:.2f}")
    print("\n--- Pareto 7 Modulos Oficiales ---")
    print(pareto_mod[["Modulo_Oficial_7", "Frecuencia", "Puntos_Ponderados", "Pct_Puntos", "Pct_Acum_Puntos", "Zona_Pareto"]].to_string(index=False))
    print("\n--- Pareto Criterios Principales (Top 8) ---")
    print(pareto_crit.head(8)[["Criterio_Principal", "Frecuencia", "Puntos_Ponderados", "Pct_Acum_Puntos", "Zona_Pareto"]].to_string(index=False))
    print("\n--- Grafico p (8 Unidades PU) ---")
    print(p_units[["Unidad", "n", "defectos", "p_j", "sigma_j", "LCI_3sigma", "LCS_3sigma", "LCS_2sigma", "Estado_Control"]].to_string(index=False))
    print("\n--- Grafico p (Subcaracteristicas PU) ---")
    print(p_sub[["Subcaracteristica", "n", "defectos", "p_j", "LCI_3sigma", "LCS_3sigma", "Estado_Control"]].to_string(index=False))
    print("\n--- Correlaciones ---")
    print(json.dumps(corr_stats, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
