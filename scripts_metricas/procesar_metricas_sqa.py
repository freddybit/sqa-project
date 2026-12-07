#!/usr/bin/env python3
"""Pipeline Estadístico y Generador de Libro Maestro SQA — Sistema Kálamo.

Ejecuta el análisis cuantitativo completo del Líder de Métricas SQA conforme a:
IEEE Std 730-2014, ISO/IEC 25010, ISO/IEC/IEEE 29119-1:2022, ISO/IEC/IEEE 29148,
ISO/IEC/IEEE 42010, ISO/IEC/IEEE 15289:2019, ISO/IEC 25059, ISO/IEC 42001 e IEEE Std 1061.

Entradas versionadas en el repositorio (cero rutas locales externas, cero datos inventados):
- scripts_metricas/datos/defectos_pruebas_dinamicas.csv (32 defectos DEF-01..DEF-32; SCRUM-43..72, 95, 96)
- scripts_metricas/datos/criterios_inspeccion_codigo.csv (22 criterios AF-01..RE-04; SCRUM-73..94)
- scripts_metricas/datos/worklogs_jira_scrum.json (53.5 h reales registradas en Jira SCRUM)
- scripts_metricas/datos/dynamic_tests_baseline.json (o sqa-metrics-summary.json generado en CI)
- docs/sqa/evidencias/jacoco_backend_unit_coverage.csv & jacoco_backend_total_coverage.csv
- e2e/e2e-results.json (Playwright E2E PS-01..PS-10)
- docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md (bitácora nominal BRH-01..38 -> TR-IA-E2)

Salidas en entregables_metricas/:
- Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx (6 hojas con fórmulas dinámicas + gráficos)
- resumen_estadistico_2026-12-05.json (resultados numéricos exactos y catálogo de 23 KPIs)
- graficos/pareto_modulos_2026-12-05.png
- graficos/grafico_p_confiabilidad_2026-12-05.png
- graficos/comparativa_subcaracteristicas_2026-12-05.png
"""

from __future__ import annotations

import argparse
import base64
import csv
import datetime
import json
import os
import re
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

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
# 1. CONFIGURACIÓN DE RUTAS Y PARÁMETROS NORMATIVOS
# ==============================================================================

CUTOFF_DATE = "2026-12-05"
DEFAULT_CUTOFF_TIMESTAMP = "2026-12-06 20:30 -04:00"

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(__file__).resolve().parent / "datos"

DEFAULT_CSV_DEF = DATA_DIR / "defectos_pruebas_dinamicas.csv"
DEFAULT_CSV_INS = DATA_DIR / "criterios_inspeccion_codigo.csv"
DEFAULT_WORKLOGS_JSON = DATA_DIR / "worklogs_jira_scrum.json"
DEFAULT_BASELINE_JSON = DATA_DIR / "dynamic_tests_baseline.json"
DEFAULT_JACOCO_UNIT_CSV = REPO_ROOT / "docs" / "sqa" / "evidencias" / "jacoco_backend_unit_coverage.csv"
DEFAULT_JACOCO_TOTAL_CSV = REPO_ROOT / "docs" / "sqa" / "evidencias" / "jacoco_backend_total_coverage.csv"
DEFAULT_E2E_JSON = REPO_ROOT / "e2e" / "e2e-results.json"
DEFAULT_AUDIT_MD = REPO_ROOT / "docs" / "sqa" / "Informe_Auditoria_ISO_y_IA_Kalamo.md"

OUT_DIR = REPO_ROOT / "entregables_metricas"
CHARTS_DIR = OUT_DIR / "graficos"
EXCEL_OUT = OUT_DIR / f"Libro_Maestro_Metricas_SQA_Kalamo_{CUTOFF_DATE}.xlsx"
STATS_JSON_OUT = OUT_DIR / f"resumen_estadistico_{CUTOFF_DATE}.json"

SEVERITY_WEIGHTS = {"Crítica": 5, "Mayor": 3, "Menor": 1}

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

WALKTHROUGH_DATA = [
    {"Subcaracteristica": "Madurez / Ausencia de fallos", "Evaluables": 11, "Pasa": 0, "Pasa_Obs": 2, "Falla": 9, "NA": 0},
    {"Subcaracteristica": "Disponibilidad", "Evaluables": 8, "Pasa": 0, "Pasa_Obs": 1, "Falla": 7, "NA": 3},
    {"Subcaracteristica": "Tolerancia a fallos", "Evaluables": 11, "Pasa": 0, "Pasa_Obs": 3, "Falla": 8, "NA": 0},
    {"Subcaracteristica": "Recuperabilidad", "Evaluables": 11, "Pasa": 1, "Pasa_Obs": 1, "Falla": 9, "NA": 0},
]

PU_UNITS_DEFAULT = [
    {"Unidad": "UsuarioServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 10, "pass": 8, "fail": 2, "error": 0},
    {"Unidad": "PrestamoServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 16, "pass": 9, "fail": 7, "error": 0},
    {"Unidad": "LibroServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 10, "pass": 5, "fail": 3, "error": 2},
    {"Unidad": "AutorServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 4, "pass": 2, "fail": 2, "error": 0},
    {"Unidad": "EditorialServiceImplTest", "Capa": "Servicios", "Ambiente": "Ambiente A", "n": 2, "pass": 1, "fail": 1, "error": 0},
    {"Unidad": "DtoBeanValidationUnitTest", "Capa": "Entidades/DTOs", "Ambiente": "Ambiente A", "n": 2, "pass": 0, "fail": 2, "error": 0},
    {"Unidad": "Controladores/Advice (@WebMvcTest)", "Capa": "Controladores/Advice", "Ambiente": "Ambiente B", "n": 6, "pass": 0, "fail": 6, "error": 0},
    {"Unidad": "Frontend React (Jest)", "Capa": "Frontend React", "Ambiente": "Ambiente C", "n": 5, "pass": 0, "fail": 5, "error": 0},
]

PU_SUBCHAR_DEFAULT = [
    {"Subcaracteristica": "Madurez / Ausencia de fallos", "n": 26, "pass": 14, "fail": 10, "error": 2},
    {"Subcaracteristica": "Disponibilidad", "n": 4, "pass": 0, "fail": 4, "error": 0},
    {"Subcaracteristica": "Tolerancia a fallos", "n": 19, "pass": 10, "fail": 9, "error": 0},
    {"Subcaracteristica": "Recuperabilidad", "n": 6, "pass": 1, "fail": 5, "error": 0},
]


# ==============================================================================
# 2. INGESTA Y VERIFICACIÓN DE FUENTES REALES
# ==============================================================================

def parse_audit_tr_ia_e2(audit_md_path: Path) -> Dict[str, Any]:
    """Extrae y verifica TR-IA-E2 directamente desde la tabla nominal BRH-01..38."""
    text = audit_md_path.read_text(encoding="utf-8")
    rows: List[Dict[str, str]] = []
    for line in text.splitlines():
        if re.match(r"^\|\s*\*\*`BRH-\d+`\*\*", line):
            cols = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
            if len(cols) >= 7:
                rows.append(
                    {
                        "id": re.sub(r"[`*]", "", cols[0]).strip(),
                        "verdict": re.sub(r"[*]", "", cols[5]).strip(),
                        "code": re.sub(r"[`*]", "", cols[6]).strip(),
                    }
                )
    if not rows:
        raise ValueError(f"No se pudo extraer la bitácora BRH-xx desde {audit_md_path}")

    evaluated = len(rows)
    accepted = sum(1 for r in rows if "Aceptado" in r["verdict"])
    modified = sum(1 for r in rows if "Modificado" in r["verdict"])
    rejected = sum(1 for r in rows if "Rechazado" in r["verdict"])
    if accepted + modified + rejected != evaluated:
        raise ValueError(
            f"Conteo inconsistente en bitácora BRH: {accepted}+{modified}+{rejected} != {evaluated}"
        )

    tr_pct = round((rejected / evaluated) * 100.0, 2)
    tih_pct = round(((modified + rejected) / evaluated) * 100.0, 2)
    return {
        "source_file": str(audit_md_path.relative_to(REPO_ROOT)),
        "evaluated": evaluated,
        "accepted": accepted,
        "modified": modified,
        "rejected": rejected,
        "tr_ia_e2_pct": tr_pct,
        "tih_ia_e2_pct": tih_pct,
        "rejected_codes": [r["code"] for r in rows if "Rechazado" in r["verdict"]],
        "modified_codes": [r["code"] for r in rows if "Modificado" in r["verdict"]],
    }


def parse_jacoco_csv(csv_path: Path) -> Dict[str, Any]:
    totals = {"lines_covered": 0, "lines_missed": 0, "branches_covered": 0, "branches_missed": 0, "classes": 0}
    packages: Dict[str, Dict[str, int]] = {}
    with open(csv_path, "r", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            pkg = row.get("PACKAGE", "").strip()
            lc = int(row.get("LINE_COVERED", 0) or 0)
            lm = int(row.get("LINE_MISSED", 0) or 0)
            bc = int(row.get("BRANCH_COVERED", 0) or 0)
            bm = int(row.get("BRANCH_MISSED", 0) or 0)
            totals["lines_covered"] += lc
            totals["lines_missed"] += lm
            totals["branches_covered"] += bc
            totals["branches_missed"] += bm
            totals["classes"] += 1
            p = packages.setdefault(pkg, {"lc": 0, "lm": 0, "bc": 0, "bm": 0, "classes": 0})
            p["lc"] += lc
            p["lm"] += lm
            p["bc"] += bc
            p["bm"] += bm
            p["classes"] += 1

    lt = totals["lines_covered"] + totals["lines_missed"]
    bt = totals["branches_covered"] + totals["branches_missed"]
    pkg_rows = []
    for pkg in sorted(packages.keys()):
        p = packages[pkg]
        plt_total = p["lc"] + p["lm"]
        pbt_total = p["bc"] + p["bm"]
        pkg_rows.append(
            {
                "package": pkg,
                "classes": p["classes"],
                "lines_covered": p["lc"],
                "lines_total": plt_total,
                "lines_pct": round(p["lc"] * 100.0 / plt_total, 2) if plt_total else 0.0,
                "branches_covered": p["bc"],
                "branches_total": pbt_total,
                "branches_pct": round(p["bc"] * 100.0 / pbt_total, 2) if pbt_total else None,
            }
        )
    return {
        "classes": totals["classes"],
        "lines_covered": totals["lines_covered"],
        "lines_total": lt,
        "lines_pct": round(totals["lines_covered"] * 100.0 / lt, 2) if lt else 0.0,
        "branches_covered": totals["branches_covered"],
        "branches_total": bt,
        "branches_pct": round(totals["branches_covered"] * 100.0 / bt, 2) if bt else 0.0,
        "by_package": pkg_rows,
    }


def parse_e2e_summary(e2e_json_path: Path) -> Dict[str, Any]:
    with open(e2e_json_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    cases: List[Dict[str, Any]] = []

    def walk(suites: List[Dict[str, Any]]) -> None:
        for s in suites:
            for spec in s.get("specs", []):
                title = spec.get("title", "")
                m = re.search(r"\b(PS-\d{2})\b", title)
                if not m:
                    continue
                res = ((spec.get("tests") or [{}])[0].get("results") or [{}])[0]
                st = (res.get("status") or ("passed" if spec.get("ok") else "failed")).lower()
                cases.append(
                    {
                        "id": m.group(1),
                        "title": title,
                        "status": "PASS" if st == "passed" else "FAIL",
                        "duration_ms": round(float(res.get("duration") or 0.0), 2),
                    }
                )
            walk(s.get("suites", []))

    walk(data.get("suites", []))
    cases.sort(key=lambda c: int(c["id"].split("-")[1]))
    total = len(cases)
    passed = sum(1 for c in cases if c["status"] == "PASS")
    failed = total - passed
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "errors": 0,
        "pass_rate_pct": round(passed * 100.0 / total, 2) if total else 0.0,
        "cases": cases,
    }


def load_worklogs(worklogs_path: Path, live_jira: bool = False) -> Dict[str, Any]:
    with open(worklogs_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    if live_jira:
        token = os.environ.get("ATLASSIAN_API_TOKEN", "").strip()
        user = os.environ.get("ATLASSIAN_USER_EMAIL", "freddyfernandez.at@gmail.com").strip()
        if token:
            try:
                req = urllib.request.Request(
                    "https://freddyfernandezat.atlassian.net/rest/api/3/search/jql",
                    data=json.dumps(
                        {
                            "jql": "project = SCRUM ORDER BY key ASC",
                            "maxResults": 100,
                            "fields": ["assignee", "timespent"],
                        }
                    ).encode("utf-8"),
                    headers={
                        "Authorization": "Basic " + base64.b64encode(f"{user}:{token}".encode()).decode(),
                        "Content-Type": "application/json",
                    },
                    method="POST",
                )
                with urllib.request.urlopen(req, timeout=12) as resp:
                    jira_payload = json.loads(resp.read().decode("utf-8"))
                hours_by_member: Dict[str, float] = {}
                for issue in jira_payload.get("issues", []):
                    fields = issue.get("fields", {})
                    ts = fields.get("timespent") or 0
                    assignee = (fields.get("assignee") or {}).get("displayName", "")
                    if assignee and ts > 0:
                        hours_by_member[assignee] = hours_by_member.get(assignee, 0.0) + (ts / 3600.0)
                if hours_by_member:
                    for role_entry in data["roles"]:
                        m_name = role_entry["member"]
                        if m_name in hours_by_member:
                            role_entry["hours"] = round(hours_by_member[m_name], 2)
                    data["total_hours"] = round(sum(r["hours"] for r in data["roles"]), 2)
                    data["live_jira_refreshed"] = True
            except Exception as exc:
                data["live_jira_warning"] = f"Fallback a snapshot local ({type(exc).__name__})"
    return data


def load_inputs(args: argparse.Namespace) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    df_def = pd.read_csv(args.defects_csv, encoding="utf-8-sig")
    df_ins = pd.read_csv(args.criteria_csv, encoding="utf-8-sig")

    for df in (df_def, df_ins):
        for col in df.select_dtypes(include=["object", "string"]).columns:
            df[col] = df[col].fillna("").astype(str).str.strip()

    df_def["Modulo_Oficial_7"] = df_def["Components"].map(OFFICIAL_MODULE_MAP).fillna(df_def["Components"])
    df_def["Peso_Severidad"] = df_def["Severidad"].map(SEVERITY_WEIGHTS).fillna(0).astype(int)
    df_def["Criterio_Principal"] = df_def["Criterio_Inspeccion"].apply(lambda s: s.split(",")[0].strip() if s else "Sin clasificar")
    df_def["Trazada_Hallazgo_H"] = df_def["Hallazgo_Inspeccion"].apply(lambda s: "No" if s in ("", "N/A") else "Sí")

    df_ins["Peso_Severidad"] = df_ins["Severidad"].map(SEVERITY_WEIGHTS).fillna(0).astype(int)

    with open(args.baseline_json, "r", encoding="utf-8") as fh:
        baseline = json.load(fh)

    sqa_path = Path(args.sqa_summary)
    if sqa_path.is_file():
        with open(sqa_path, "r", encoding="utf-8") as fh:
            sqa_json = json.load(fh)
    else:
        sqa_json = json.loads(json.dumps(baseline))

    # Merge baseline defaults where CI summary may not include them
    if not sqa_json.get("summary") or sqa_json["summary"].get("total", 0) == 0:
        sqa_json["summary"] = baseline["summary"]
    if not sqa_json.get("frontend_coverage"):
        sqa_json["frontend_coverage"] = baseline["frontend_coverage"]
    if not sqa_json.get("integration_summary") or sqa_json["integration_summary"].get("total", 0) == 0:
        sqa_json["integration_summary"] = baseline["integration_summary"]

    jacoco_unit = parse_jacoco_csv(Path(args.jacoco_unit_csv))
    jacoco_total = parse_jacoco_csv(Path(args.jacoco_total_csv))
    e2e_summary = parse_e2e_summary(Path(args.e2e_results))
    if not sqa_json.get("system_e2e_summary") or sqa_json["system_e2e_summary"].get("total", 0) == 0:
        sqa_json["system_e2e_summary"] = {
            k: e2e_summary[k] for k in ("total", "passed", "failed", "errors", "pass_rate_pct")
        }

    tr_ia_data = parse_audit_tr_ia_e2(Path(args.audit_md))
    worklogs_data = load_worklogs(Path(args.worklogs_json), live_jira=args.live_jira)

    return df_def, df_ins, sqa_json, baseline, jacoco_unit, jacoco_total, e2e_summary, tr_ia_data, worklogs_data


# ==============================================================================
# 3. PROCESAMIENTO ESTADÍSTICO (PARETO, GRÁFICO P, CORRELACIÓN, CATÁLOGO 23 KPIs)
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


def compute_correlations(df_units: pd.DataFrame, worklogs_data: Dict[str, Any]) -> Dict[str, Any]:
    x_e1 = np.array([1.5, 1.5, 1.5, 1.5, 1.5], dtype=float)
    var_x_e1 = float(np.var(x_e1, ddof=1))

    roles = worklogs_data["roles"]
    x_e2 = np.array([r["hours"] for r in roles], dtype=float)
    y_e2_unit = np.array([r["defects_unit"] for r in roles], dtype=float)
    y_e2_total = np.array([r["defects_total"] for r in roles], dtype=float)

    r_e2, p_e2 = stats.pearsonr(x_e2, y_e2_unit)
    rho_e2, rho_p_e2 = stats.spearmanr(x_e2, y_e2_unit)

    r_e2_tot, p_e2_tot = stats.pearsonr(x_e2, y_e2_total)
    rho_e2_tot, rho_p_e2_tot = stats.spearmanr(x_e2, y_e2_total)

    x_u = df_units["n"].to_numpy(dtype=float)
    y_u = (df_units["fail"] + df_units["error"]).to_numpy(dtype=float)
    r_val, r_p = stats.pearsonr(x_u, y_u)
    rho_val, rho_p = stats.spearmanr(x_u, y_u)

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
        "pearson_e2_r": round(float(r_e2), 4),
        "pearson_e2_status": f"Calculado ({worklogs_data['total_hours']:.1f} h en Worklogs Jira SCRUM; r = {r_e2:.4f} — Verde)",
        "pearson_e2": {
            "n_roles": len(roles),
            "total_hours": round(float(np.sum(x_e2)), 2),
            "mean_x": round(float(np.mean(x_e2)), 2),
            "var_x": round(float(np.var(x_e2, ddof=1)), 4),
            "sd_x": round(float(np.std(x_e2, ddof=1)), 4),
            "pearson_r": round(float(r_e2), 4),
            "pearson_p_value": round(float(p_e2), 4),
            "spearman_rho": round(float(rho_e2), 4),
            "spearman_p_value": round(float(rho_p_e2), 4),
            "roles": roles,
        },
        "pearson_e2_sensitivity_32def": {
            "pearson_r": round(float(r_e2_tot), 4),
            "pearson_p_value": round(float(p_e2_tot), 4),
            "spearman_rho": round(float(rho_e2_tot), 4),
            "spearman_p_value": round(float(rho_p_e2_tot), 4),
        },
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
    p_dyn: pd.DataFrame,
    df_pu_sub: pd.DataFrame,
    df_wt: pd.DataFrame,
    total_pts: int,
    dyn_total: int,
    dyn_defects: int,
    dyn_sub_pct: np.ndarray,
) -> Dict[str, Path]:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#CCCCCC", "axes.linewidth": 0.8})

    # 1) Gráfico de Pareto por Módulo Oficial (32 defectos = 132 pts)
    pareto_path = CHARTS_DIR / f"pareto_modulos_{CUTOFF_DATE}.png"
    fig, ax1 = plt.subplots(figsize=(8.6, 4.4), dpi=200)
    x_pos = np.arange(len(pareto_mod))
    colors = ["#C0392B" if z.startswith("Vital") else "#5D6D7E" for z in pareto_mod["Zona_Pareto"]]
    bars = ax1.bar(x_pos, pareto_mod["Puntos_Ponderados"], color=colors, width=0.58, alpha=0.92, label="Puntos Ponderados (5C+3M+1m)")
    ax1.set_ylabel("Puntos Ponderados de Severidad", color="#1F2937", fontweight="bold")
    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(pareto_mod["Modulo_Oficial_7"], rotation=20, ha="right")
    ax1.set_ylim(0, max(pareto_mod["Puntos_Ponderados"]) * 1.24)
    ax1.grid(axis="y", linestyle="--", alpha=0.35)
    for bar, pts, freq in zip(bars, pareto_mod["Puntos_Ponderados"], pareto_mod["Frecuencia"]):
        ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.8, f"{int(pts)} pts\n({int(freq)} def)", ha="center", va="bottom", fontsize=7.8, fontweight="bold")

    ax2 = ax1.twinx()
    ax2.plot(x_pos, pareto_mod["Pct_Acum_Puntos"] * 100.0, color="#1D4ED8", marker="o", linewidth=2.2, label="% Acumulado")
    ax2.axhline(80.0, color="#D97706", linestyle="--", linewidth=1.3, label="Umbral Pareto 80%")
    ax2.set_ylabel("% Acumulado de Riesgo Ponderado", color="#1D4ED8", fontweight="bold")
    ax2.set_ylim(0, 114)
    for x, pct_val in zip(x_pos, pareto_mod["Pct_Acum_Puntos"] * 100.0):
        ax2.text(x, pct_val + 2.8, f"{pct_val:.1f}%", color="#1E3A8A", ha="center", fontsize=7.8, fontweight="bold")

    ax1.set_title(f"Análisis de Pareto (80/20) — Densidad Ponderada por Módulo (7 Módulos Oficiales, {total_pts} pts / 32 DEF)", fontweight="bold", pad=12)
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="center right", frameon=True, fontsize=8)
    fig.tight_layout()
    fig.savefig(pareto_path)
    plt.close(fig)

    # 2) Gráfico de Control p consolidado (8 unidades PU + Integración PI + Sistema E2E PS = 85 casos)
    pchart_path = CHARTS_DIR / f"grafico_p_confiabilidad_{CUTOFF_DATE}.png"
    fig, ax = plt.subplots(figsize=(9.2, 4.5), dpi=200)
    x_idx = np.arange(len(p_dyn))
    p_bar = float(p_dyn["p_bar"].iloc[0])

    ax.step(x_idx, p_dyn["LCS_3sigma"] * 100, where="mid", color="#DC2626", linestyle="--", linewidth=1.4, label="LCS (3σ)")
    ax.step(x_idx, p_dyn["LCI_3sigma"] * 100, where="mid", color="#DC2626", linestyle="--", linewidth=1.4, label="LCI (3σ)")
    ax.step(x_idx, p_dyn["LCS_2sigma"] * 100, where="mid", color="#F59E0B", linestyle=":", linewidth=1.2, label="Zona Alerta (2σ)")
    ax.step(x_idx, p_dyn["LCI_2sigma"] * 100, where="mid", color="#F59E0B", linestyle=":", linewidth=1.2)
    ax.axhline(p_bar * 100, color="#059669", linestyle="-", linewidth=1.8, label=f"Línea Central p̄ = {p_bar*100:.2f}%")
    ax.plot(x_idx, p_dyn["p_j"] * 100, color="#1D4ED8", marker="o", linewidth=2.0, markersize=6, label="Proporción de fallo p_j (%)")

    for i, row in p_dyn.iterrows():
        color_pt = "#DC2626" if "Fuera" in row["Estado_Control"] else ("#D97706" if "Alerta" in row["Estado_Control"] else "#1D4ED8")
        ax.plot(i, row["p_j"] * 100, marker="o", markersize=8, color=color_pt)
        ax.text(i, min(107, row["p_j"] * 100 + 3.5), f"{row['p_j']*100:.1f}%\n(n={int(row['n'])})", ha="center", fontsize=7.2)

    short_labels = [
        "UsuarioSvc", "PrestamoSvc", "LibroSvc", "AutorSvc",
        "EditorialSvc", "DTO Valid.", "WebSlice", "Frontend",
        "Integración PI", "Sistema E2E",
    ]
    ax.set_xticks(x_idx)
    ax.set_xticklabels(short_labels[: len(p_dyn)], rotation=20, ha="right")
    ax.set_ylabel("Proporción de Pruebas Fallidas (%)")
    ax.set_ylim(-5, 120)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    ax.set_title(f"Gráfico de Control p Consolidado — Unitarias + Integración + E2E (N = {dyn_total} pruebas, D = {dyn_defects})", fontweight="bold", pad=10)
    ax.legend(loc="lower right", ncol=2, fontsize=7.8, frameon=True)
    fig.tight_layout()
    fig.savefig(pchart_path)
    plt.close(fig)

    # 3) Comparativa ISO/IEC 25010: Walkthrough vs. Unitarias vs. Dinámica Global (85 pruebas)
    comp_path = CHARTS_DIR / f"comparativa_subcaracteristicas_{CUTOFF_DATE}.png"
    fig, ax = plt.subplots(figsize=(8.4, 4.2), dpi=200)
    subs = ["Madurez", "Disponibilidad", "Tolerancia\na fallos", "Recuperabilidad"]
    x_s = np.arange(len(subs))
    width = 0.27
    wt_fail_pct = (df_wt["Falla"] / df_wt["Evaluables"] * 100.0).to_numpy()
    pu_fail_pct = ((df_pu_sub["fail"] + df_pu_sub["error"]) / df_pu_sub["n"] * 100.0).to_numpy()

    b1 = ax.bar(x_s - width, wt_fail_pct, width, label="Walkthrough Estático (33/41 = 80.5%)", color="#B91C1C", alpha=0.88)
    b2 = ax.bar(x_s, pu_fail_pct, width, label="Pruebas Unitarias (30/55 = 54.5%)", color="#2563EB", alpha=0.88)
    b3 = ax.bar(x_s + width, dyn_sub_pct, width, label=f"Dinámica Global PU+PI+PS ({dyn_defects}/{dyn_total} = {dyn_defects*100/dyn_total:.1f}%)", color="#EA580C", alpha=0.88)
    ax.axhline(15.0, color="#059669", linestyle="--", linewidth=1.3, label="Máx. fallo aceptable (15% / Meta ≥85%)")
    ax.set_xticks(x_s)
    ax.set_xticklabels(subs)
    ax.set_ylabel("Tasa de Fallo (%)")
    ax.set_ylim(0, 118)
    ax.grid(axis="y", linestyle="--", alpha=0.35)
    for b in list(b1) + list(b2) + list(b3):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.8, f"{b.get_height():.1f}%", ha="center", fontsize=7.5, fontweight="bold")
    ax.set_title("Confiabilidad ISO/IEC 25010 — Tasa de Fallo por Subcaracterística (Estática vs. Dinámica Integral)", fontweight="bold", pad=10)
    ax.legend(loc="upper right", fontsize=7.6, frameon=True)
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
    ws.conditional_formatting.add(cell_range, CellIsRule(operator="equal", formula=['"Verde"'], stopIfTrue=True, fill=FILL_GREEN, font=FONT_GREEN))
    ws.conditional_formatting.add(cell_range, CellIsRule(operator="equal", formula=['"Amarillo"'], stopIfTrue=True, fill=FILL_YELLOW, font=FONT_YELLOW))
    ws.conditional_formatting.add(cell_range, CellIsRule(operator="equal", formula=['"Rojo"'], stopIfTrue=True, fill=FILL_RED, font=FONT_RED))
    ws.conditional_formatting.add(cell_range, CellIsRule(operator="equal", formula=['"Pendiente / En seguimiento"'], stopIfTrue=True, fill=FILL_PENDING, font=FONT_PENDING))
    ws.conditional_formatting.add(cell_range, CellIsRule(operator="equal", formula=['"N/A"'], stopIfTrue=True, fill=FILL_PENDING, font=FONT_PENDING))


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
    df_def: pd.DataFrame,
    df_ins: pd.DataFrame,
    sqa_json: Dict[str, Any],
    jacoco_unit: Dict[str, Any],
    jacoco_total: Dict[str, Any],
    e2e_summary: Dict[str, Any],
    tr_ia_data: Dict[str, Any],
    worklogs_data: Dict[str, Any],
    pareto_mod: pd.DataFrame,
    pareto_raw: pd.DataFrame,
    pareto_crit: pd.DataFrame,
    p_dyn: pd.DataFrame,
    p_sub: pd.DataFrame,
    corr_stats: Dict[str, Any],
    chart_paths: Dict[str, Path],
    cutoff_timestamp: str,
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
    # HOJA 2: Datos_Limpios
    # ------------------------------------------------------------------
    style_banner(ws_dat, "A1:N1", f"DATOS LIMPIOS Y NORMALIZADOS — FUENTE ÚNICA DE VERDAD (ACTUALIZADO {cutoff_timestamp})")

    ws_dat["A2"] = "1. Catálogo de Defectos Confirmados en Fase Dinámica (DEF-01..DEF-32 | Unitarias + Integración + E2E | Jira SCRUM-43..72, 95, 96)"
    ws_dat["A2"].font = FONT_SUB
    def_headers = [
        "DEF_ID", "Prueba_Asociada", "Ambiente", "Components_CSV", "Modulo_Oficial_7",
        "Severidad", "Peso_Severidad", "Subcaracteristica_ISO25010", "Criterio_Inspeccion",
        "Criterio_Principal", "Hallazgo_Inspeccion", "Status_CSV", "Nivel_Origen", "Jira_Key",
    ]
    style_table_header(ws_dat, 3, def_headers)
    def_start = 4
    for idx, row in df_def.iterrows():
        r = def_start + idx
        vals = [
            row["DEF_ID"], row["Prueba_Asociada"], row["Ambiente"], row["Components"],
            row["Modulo_Oficial_7"], row["Severidad"],
            f'=IF(F{r}="Crítica",5,IF(F{r}="Mayor",3,IF(F{r}="Menor",1,0)))',
            row["Subcaracteristica_ISO25010"], row["Criterio_Inspeccion"],
            row["Criterio_Principal"], row["Hallazgo_Inspeccion"], row["Status"],
            row["Nivel_Origen"], row["Jira_Key"],
        ]
        for c_idx, v in enumerate(vals, start=1):
            cell = ws_dat.cell(row=r, column=c_idx, value=v)
            cell.font = FONT_BODY
            cell.border = BORDER_THIN
            if idx % 2 == 1:
                cell.fill = FILL_ZEBRA
            if c_idx in (1, 2, 3, 6, 7, 10, 11, 12, 13, 14):
                cell.alignment = Alignment(horizontal="center")
    def_end = def_start + len(df_def) - 1  # Row 35
    def_tot = def_end + 1  # Row 36

    ws_dat.cell(row=def_tot, column=1, value="TOTAL DEF").font = FONT_BOLD
    ws_dat.cell(row=def_tot, column=2, value=f"=COUNTA(A{def_start}:A{def_end})").font = FONT_BOLD
    ws_dat.cell(row=def_tot, column=6, value="Puntos:").font = FONT_BOLD
    ws_dat.cell(row=def_tot, column=7, value=f"=SUM(G{def_start}:G{def_end})").font = FONT_BOLD
    for c_idx in range(1, 15):
        ws_dat.cell(row=def_tot, column=c_idx).fill = FILL_TOTAL
        ws_dat.cell(row=def_tot, column=c_idx).border = BORDER_THIN

    # Tabla 2: 22 Criterios de Inspección de Código
    ins_title_row = def_tot + 2
    ins_hdr_row = ins_title_row + 1
    ins_start = ins_hdr_row + 1
    ws_dat.cell(row=ins_title_row, column=1, value="2. Instrumento de Inspección de Código (22 Criterios AF-01..RE-04 | Jira SCRUM-73..94)").font = FONT_SUB
    ins_headers = [
        "Criterio_ID", "Subcaracteristica_ISO25010", "Atributo", "Components_CSV",
        "Severidad", "Peso_Severidad", "Resultado_Auditoria", "Confirmado_En_PU",
        "Defectos_PU_Asociados", "Status_CSV", "Jira_Key",
    ]
    style_table_header(ws_dat, ins_hdr_row, ins_headers)
    for idx, row in df_ins.iterrows():
        r = ins_start + idx
        vals = [
            row["Criterio_ID"], row["Subcaracteristica_ISO25010"], row["Atributo"], row["Components"],
            row["Severidad"], f'=IF(E{r}="Crítica",5,IF(E{r}="Mayor",3,IF(E{r}="Menor",1,0)))',
            row["Resultado_Auditoria"], row["Confirmado_En_PU"], row["Defectos_PU_Asociados"],
            row["Status"], row["Jira_Key"],
        ]
        for c_idx, v in enumerate(vals, start=1):
            cell = ws_dat.cell(row=r, column=c_idx, value=v)
            cell.font = FONT_BODY
            cell.border = BORDER_THIN
            if idx % 2 == 1:
                cell.fill = FILL_ZEBRA
            if c_idx in (1, 5, 6, 7, 8, 10, 11):
                cell.alignment = Alignment(horizontal="center")
    ins_end = ins_start + len(df_ins) - 1
    ins_tot = ins_end + 1

    ws_dat.cell(row=ins_tot, column=1, value="TOTAL INS").font = FONT_BOLD
    ws_dat.cell(row=ins_tot, column=2, value=f"=COUNTA(A{ins_start}:A{ins_end})").font = FONT_BOLD
    ws_dat.cell(row=ins_tot, column=6, value=f"=SUM(F{ins_start}:F{ins_end})").font = FONT_BOLD
    ws_dat.cell(row=ins_tot, column=7, value=f'=COUNTIF(G{ins_start}:G{ins_end},"Cumple")').font = FONT_BOLD
    for c_idx in range(1, 12):
        ws_dat.cell(row=ins_tot, column=c_idx).fill = FILL_TOTAL
        ws_dat.cell(row=ins_tot, column=c_idx).border = BORDER_THIN

    # Tabla 3: Walkthrough
    wt_title_row = ins_tot + 2
    wt_hdr_row = wt_title_row + 1
    wt_start = wt_hdr_row + 1
    ws_dat.cell(row=wt_title_row, column=1, value="3. Matriz Consolidada de Walkthrough de Confiabilidad (44 celdas, 41 evaluables)").font = FONT_SUB
    wt_headers = ["Subcaracteristica", "Evaluables", "Pasa", "Pasa_con_Obs", "Falla", "N_A", "ICCC_WT_Puro", "Sin_Falla_Pct", "Tasa_Falla_Pct"]
    style_table_header(ws_dat, wt_hdr_row, wt_headers)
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
    wt_end = wt_start + len(WALKTHROUGH_DATA) - 1
    wt_tot = wt_end + 1
    ws_dat.cell(row=wt_tot, column=1, value="TOTAL WALKTHROUGH").font = FONT_BOLD
    for col_i, col_l in [(2, "B"), (3, "C"), (4, "D"), (5, "E"), (6, "F")]:
        ws_dat.cell(row=wt_tot, column=col_i, value=f"=SUM({col_l}{wt_start}:{col_l}{wt_end})").font = FONT_BOLD
    ws_dat.cell(row=wt_tot, column=7, value=f"=C{wt_tot}/B{wt_tot}").number_format = "0.00%"
    ws_dat.cell(row=wt_tot, column=8, value=f"=(C{wt_tot}+D{wt_tot})/B{wt_tot}").number_format = "0.00%"
    ws_dat.cell(row=wt_tot, column=9, value=f"=E{wt_tot}/B{wt_tot}").number_format = "0.00%"
    for c_idx in range(1, 10):
        ws_dat.cell(row=wt_tot, column=c_idx).fill = FILL_TOTAL
        ws_dat.cell(row=wt_tot, column=c_idx).border = BORDER_THIN
        ws_dat.cell(row=wt_tot, column=c_idx).font = FONT_BOLD

    # Tabla 4: Parámetros Verificados de Línea Base + Integración + E2E + JaCoCo
    p_title_row = wt_tot + 2
    p_hdr_row = p_title_row + 1
    p_start = p_hdr_row + 1
    ws_dat.cell(row=p_title_row, column=1, value="4. Parámetros Verificados (E1 + 85 Pruebas Dinámicas PU/PI/PS + Cobertura JaCoCo/Jest)").font = FONT_SUB
    style_table_header(ws_dat, p_hdr_row, ["Parametro", "Valor", "Fuente_Verificada"])

    u_sum = sqa_json["summary"]
    i_sum = sqa_json["integration_summary"]
    e_sum = sqa_json["system_e2e_summary"]
    cov = sqa_json["frontend_coverage"]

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
        ("E1_NC_Cerradas", 0, "GitHub Issues: 26 NC confirmadas abiertas"),
        ("E1_Paginas_Brief", 6, "Plan de Métricas p.6"),
        ("E1_Paginas_ERS", 8, "Plan de Métricas p.6"),
        ("E1_Paginas_DAS", 20, "Plan de Métricas p.6"),
        ("E1_NC_Brief", 3, "Plan de Métricas p.6"),
        ("E1_NC_ERS", 16, "Plan de Métricas p.6"),
        ("E1_NC_DAS", 7, "Plan de Métricas p.6"),
        ("E1_Hitos_Ejecutados", 13, "Plan de Métricas p.7"),
        ("E1_Hitos_Planificados", 13, "Plan de Métricas p.7"),
        ("E2_PU_Planificadas", 55, "Especificación ISO 29119 (PU-01..PU-55)"),
        ("E2_PU_Ejecutadas", u_sum["total"], "Suite PU ejecutada (Ambientes A, B, C)"),
        ("E2_PU_PASS", u_sum["passed"], "Suite PU ejecutada"),
        ("E2_PU_FAIL", u_sum["failed"], "Suite PU ejecutada"),
        ("E2_PU_ERROR", u_sum["errors"], "Suite PU ejecutada (NPE PU-17, PU-37)"),
        ("E2_PI_Planificadas", 20, "Especificación ISO 29119 (PI-01..PI-20)"),
        ("E2_PI_Ejecutadas", i_sum["total"], "Suite Integración API + PostgreSQL 16"),
        ("E2_PI_PASS", i_sum["passed"], "Suite Integración API + PostgreSQL 16"),
        ("E2_PI_FAIL", i_sum["failed"], "Suite Integración API + PostgreSQL 16"),
        ("E2_PS_Planificadas", 10, "Especificación ISO 29119 (PS-01..PS-10)"),
        ("E2_PS_Ejecutadas", e_sum["total"], "e2e/e2e-results.json (Playwright + Chrome)"),
        ("E2_PS_PASS", e_sum["passed"], "e2e/e2e-results.json (Playwright + Chrome)"),
        ("E2_PS_FAIL", e_sum["failed"], "e2e/e2e-results.json (Playwright + Chrome)"),
        ("E2_Modulos_Oficiales_IDDP_C", 7, "Plan de Métricas p.4 y p.9 (decisión aprobada)"),
        ("E2_Componentes_CSV_Desagregados", 8, "defectos_pruebas_dinamicas.csv"),
        ("E2_Frontend_Stmts_Covered", cov.get("statements", {}).get("covered", 159), "Jest coverage-summary.json"),
        ("E2_Frontend_Stmts_Total", cov.get("statements", {}).get("total", 768), "Jest coverage-summary.json"),
        ("E2_Frontend_Branches_Pct", round(cov.get("branches", {}).get("pct", 9.57) / 100.0, 4), "Jest coverage-summary.json"),
        ("E2_Backend_JaCoCo_Unit_Lines_Covered", jacoco_unit["lines_covered"], "jacoco_backend_unit_coverage.csv (50 PU)"),
        ("E2_Backend_JaCoCo_Lines_Covered", jacoco_total["lines_covered"], "jacoco_backend_total_coverage.csv (70 pruebas)"),
        ("E2_Backend_JaCoCo_Lines_Total", jacoco_total["lines_total"], "jacoco_backend_total_coverage.csv (44 clases)"),
        ("E2_Tolerancia_PU_PASS", 10, "sqa-metrics-summary (sub-tolerancia a fallos)"),
        ("E2_Tolerancia_PU_Total", 19, "sqa-metrics-summary (sub-tolerancia a fallos)"),
        ("E2_Tickets_Cerrados_Global", 0, "Jira SCRUM live: 0 defectos remediados en SUT intacto"),
        ("E2_Defectos_Escapados_Prod", 0, "Todos los 91 hallazgos/defectos detectados pre-liberación"),
        ("E2_Hitos_Ejecutados_Al_Corte", 5, "Estática + Dinámica PU/PI/PS + Auditoría + Métricas + DevOp/Confluence"),
        ("E2_Hitos_Planificados_Al_Corte", 5, "Hitos técnicos Fase 1–3 al corte"),
        ("E2_Worklogs_Totales_Horas", worklogs_data["total_hours"], "Jira SCRUM live (18 worklogs / 5 roles)"),
    ]
    param_row_map: Dict[str, int] = {}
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
    # HOJA 6: Correlacion_Esfuerzo (PEARSON-E2 = 0.9193 & TR-IA-E2 = 21.05%)
    # ------------------------------------------------------------------
    style_banner(ws_cor, "A1:G1", "CORRELACIÓN ESFUERZO VS. DEFECTOS (PEARSON / SPEARMAN) Y GOBERNANZA IA")

    ws_cor["A3"] = "1. Referencia Metodológica — Iteración 1 (PEARSON-E1: Caso Borde de Varianza Cero)"
    ws_cor["A3"].font = FONT_SUB
    style_table_header(ws_cor, 4, ["Integrante / Rol (E1)", "Esfuerzo X (horas)", "NC Confirmadas Y", "Observación"])
    roles_e1 = ["Líder General", "Líder Funcional", "Líder Tecnológico", "Líder de Métricas", "Escriba-Auditor"]
    for idx, role in enumerate(roles_e1):
        r = 5 + idx
        ws_cor.cell(row=r, column=1, value=role).font = FONT_BODY
        ws_cor.cell(row=r, column=2, value=1.5).number_format = "0.00"
        ws_cor.cell(row=r, column=3, value="").alignment = Alignment(horizontal="center")
        ws_cor.cell(row=r, column=4, value="Plan de Métricas pág. 7: X = 1,5 h constantes; varianza nula").font = FONT_NOTE
        for ci in range(1, 5):
            ws_cor.cell(row=r, column=ci).border = BORDER_THIN

    ws_cor.cell(row=10, column=1, value="Varianza muestral Var(X) / Desv. Est. s_X").font = FONT_BOLD
    ws_cor.cell(row=10, column=2, value="=VAR.S(B5:B9)").number_format = "0.0000"
    ws_cor.cell(row=10, column=3, value="=STDEV.S(B5:B9)").number_format = "0.0000"
    ws_cor.cell(row=10, column=4, value='=IF(STDEV.S(B5:B9)=0,"No calculable (Varianza de X = 0)","Calculable")').font = FONT_BOLD
    for ci in range(1, 5):
        ws_cor.cell(row=10, column=ci).fill = FILL_TOTAL
        ws_cor.cell(row=10, column=ci).border = BORDER_THIN

    ws_cor["A12"] = "2. Matriz Real Verificada — Iteración 2 (PEARSON-E2: 53.5 h en Worklogs Jira SCRUM vs. DEF-01..30)"
    ws_cor["A12"].font = FONT_SUB
    style_table_header(ws_cor, 13, ["Rol del Equipo SQA", "Horas Reales X (Worklog Jira)", "Defectos Confirmados Y (PU)", "Rango X (Spearman)", "Rango Y (Spearman)", "Estado de Captura", "Defectos Totales (incl. DEF-31/32)"])
    for idx, role_entry in enumerate(worklogs_data["roles"]):
        r = 14 + idx
        ws_cor.cell(row=r, column=1, value=f"{role_entry['role']} ({role_entry['member'].split()[0]})").font = FONT_BODY
        c_x = ws_cor.cell(row=r, column=2, value=float(role_entry["hours"]))
        c_x.number_format = "0.00"
        c_x.alignment = Alignment(horizontal="right")
        c_y = ws_cor.cell(row=r, column=3, value=int(role_entry["defects_unit"]))
        c_y.alignment = Alignment(horizontal="right")
        ws_cor.cell(row=r, column=4, value=f'=IF(ISNUMBER(B{r}),RANK.AVG(B{r},$B$14:$B$18),"")')
        ws_cor.cell(row=r, column=5, value=f'=IF(ISNUMBER(C{r}),RANK.AVG(C{r},$C$14:$C$18),"")')
        ws_cor.cell(row=r, column=6, value=f'=IF(AND(ISNUMBER(B{r}),ISNUMBER(C{r})),"Capturado Jira SCRUM","Pendiente Worklog Jira")').font = FONT_NOTE
        ws_cor.cell(row=r, column=7, value=int(role_entry["defects_total"])).alignment = Alignment(horizontal="right")
        for ci in range(1, 8):
            ws_cor.cell(row=r, column=ci).border = BORDER_THIN

    ws_cor.cell(row=19, column=1, value="Pearson r(X, Y) — PEARSON-E2").font = FONT_BOLD
    c_r = ws_cor.cell(
        row=19,
        column=2,
        value='=IF(OR(COUNT(B14:B18)<3,COUNT(C14:C18)<3),"Pendiente / En seguimiento",IF(OR(STDEV.S(B14:B18)=0,STDEV.S(C14:C18)=0),"No calculable (Varianza 0)",IFERROR(PEARSON(B14:B18,C14:C18),"Error")))',
    )
    c_r.font = FONT_BOLD
    c_r.number_format = "0.0000"
    ws_cor.cell(row=19, column=3, value="=SUM(B14:B18)").number_format = '0.0" h totales"'
    ws_cor.cell(row=19, column=4, value="Spearman ρ:").font = FONT_BOLD
    c_rho = ws_cor.cell(
        row=19,
        column=5,
        value='=IF(OR(COUNT(D14:D18)<3,COUNT(E14:E18)<3),"Pendiente",IFERROR(PEARSON(D14:D18,E14:E18),"No calculable"))',
    )
    c_rho.font = FONT_BOLD
    c_rho.number_format = "0.0000"
    ws_cor.cell(
        row=19,
        column=6,
        value='=IF(NOT(ISNUMBER(B19)),"Pendiente / En seguimiento",IF(B19>=0.7,"Verde",IF(B19>=0.4,"Amarillo","Rojo")))',
    ).font = FONT_BOLD
    c_rtot = ws_cor.cell(row=19, column=7, value="=PEARSON(B14:B18,G14:G18)")
    c_rtot.number_format = '"Sensib. 32 DEF: "0.0000'
    c_rtot.font = FONT_NOTE
    for ci in range(1, 8):
        ws_cor.cell(row=19, column=ci).fill = FILL_TOTAL
        ws_cor.cell(row=19, column=ci).border = BORDER_THIN
    apply_traffic_light_cf(ws_cor, "F19:F19")

    # Bloque 3: Bitácora TR-IA-E2 (desde Informe_Auditoria_ISO_y_IA_Kalamo.md)
    ws_cor["A21"] = f"3. Bitácora Auditable de Revisión Humana IA — TR-IA-E2 ({tr_ia_data['source_file']})"
    ws_cor["A21"].font = FONT_SUB
    style_table_header(ws_cor, 22, ["Indicador de Auditoría IA", "Valor Capturado", "Unidad", "Estado"])
    ws_cor.cell(row=23, column=1, value="Salidas / Casos de Prueba IA Evaluados (BRH-01..BRH-38)").font = FONT_BODY
    ws_cor.cell(row=23, column=2, value=int(tr_ia_data["evaluated"])).alignment = Alignment(horizontal="right")
    ws_cor.cell(row=23, column=3, value="ítems").font = FONT_NOTE
    ws_cor.cell(row=23, column=4, value='=IF(ISNUMBER(B23),"Auditado ISO 25059/42001","Pendiente")').font = FONT_NOTE
    ws_cor.cell(row=24, column=1, value="Salidas IA Rechazadas por Equipo Humano (CP-RECH-01..08)").font = FONT_BODY
    ws_cor.cell(row=24, column=2, value=int(tr_ia_data["rejected"])).alignment = Alignment(horizontal="right")
    ws_cor.cell(row=24, column=3, value="ítems").font = FONT_NOTE
    ws_cor.cell(row=24, column=4, value='=IF(ISNUMBER(B24),"Auditado ISO 25059/42001","Pendiente")').font = FONT_NOTE
    ws_cor.cell(row=25, column=1, value="TR-IA-E2 (%) = (Rechazados / Evaluados)").font = FONT_BOLD
    c_tr = ws_cor.cell(row=25, column=2, value='=IF(OR(NOT(ISNUMBER(B23)),NOT(ISNUMBER(B24)),B23<=0),"Pendiente",B24/B23)')
    c_tr.number_format = "0.00%"
    c_tr.font = FONT_BOLD
    ws_cor.cell(row=25, column=3, value="Rango control: 10% - 30%").font = FONT_NOTE
    ws_cor.cell(row=25, column=4, value='=IF(NOT(ISNUMBER(B25)),"Pendiente",IF(AND(B25>=0.1,B25<=0.3),"Verde",IF(B25>0.4,"Rojo","Amarillo")))').font = FONT_BOLD
    for r in (23, 24, 25):
        for ci in range(1, 5):
            ws_cor.cell(row=r, column=ci).border = BORDER_THIN
            if r == 25:
                ws_cor.cell(row=r, column=ci).fill = FILL_TOTAL
    apply_traffic_light_cf(ws_cor, "D25:D25")

    # Bloque 4: Análisis Exploratorio Real (8 Unidades PU)
    ws_cor["A27"] = "4. Análisis Exploratorio Complementario: Tamaño de Suite (n) vs. Defectos Confirmados (d) en 8 Unidades PU"
    ws_cor["A27"].font = FONT_SUB
    style_table_header(ws_cor, 28, ["Unidad de Prueba", "Casos Ejecutados (n)", "Defectos Confirmados (d)", "Tasa de Fallo (p_j)", "Rango n", "Rango d"])
    for idx, row in enumerate(PU_UNITS_DEFAULT):
        r = 29 + idx
        ws_cor.cell(row=r, column=1, value=row["Unidad"]).font = FONT_BODY
        ws_cor.cell(row=r, column=2, value=row["n"])
        ws_cor.cell(row=r, column=3, value=row["fail"] + row["error"])
        ws_cor.cell(row=r, column=4, value=f"=C{r}/B{r}").number_format = "0.00%"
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
    # HOJA 3: Metricas_SQA (23 KPIs dinámicos)
    # ------------------------------------------------------------------
    style_banner(ws_met, "A1:L1", "CUADRO DE MANDO INTEGRAL DE MÉTRICAS SQA — ENTREGA 1 + ENTREGA 2 (23 INDICADORES)")
    met_headers = [
        "Entrega", "ID_Metrica", "Nombre_Metrica", "Tipo", "Estandar / Subcaracteristica",
        "Formula_Operacional", "Valor_Calculado", "Umbral_Objetivo", "Brecha_vs_Meta",
        "Semaforo", "Fuente_Evidencia", "Observacion_Tecnica",
    ]
    style_table_header(ws_met, 3, met_headers)

    metrics_rows = [
        # --- ENTREGA 1 (9) ---
        ("Entrega 1 (Estática)", "CEE", "Cobertura de Escenarios de Error", "Producto", "ISO 25010 - Madurez", "(HU con error / HU totales) * 100", f"={P('E1_HU_Con_Error')}/{P('E1_HU_Totales')}", "0.00%", ">= 90.00%", "=G4-0.90", '=IF(G4>=0.9,"Verde",IF(G4>=0.7,"Amarillo","Rojo"))', "Plan de Métricas p.6 (LC-HU)", "2 de 5 HU con escenarios de error"),
        ("Entrega 1 (Estática)", "IDDP", "Índice de Densidad de Defectos Ponderada (DAS)", "Producto", "ISO 25010 / ISO 42010", "(5*Crít + 3*May + 1*Men) / 8 vistas", f"=(5*{P('E1_DAS_Criticas')}+3*{P('E1_DAS_Mayores')}+1*{P('E1_DAS_Menores')})/{P('E1_DAS_Vistas')}", "0.00", "<= 0.50", "=G5-0.50", '=IF(G5<=0.5,"Verde",IF(G5<=1.5,"Amarillo","Rojo"))', "Plan de Métricas p.6 (DAS)", "23 pts / 8 vistas; exceso +2.38 pts/vista"),
        ("Entrega 1 (Estática)", "INAR", "Índice de No Ambigüedad de Requisitos", "Producto", "ISO/IEC/IEEE 29148", "(RS no ambiguos / RS totales) * 100", f"={P('E1_RS_No_Ambiguos')}/{P('E1_RS_Totales')}", "0.00%", ">= 95.00%", "=G6-0.95", '=IF(G6>=0.95,"Verde",IF(G6>=0.8,"Amarillo","Rojo"))', "Plan de Métricas p.6 (LC-RNF)", "1 de 4 RS verificables sin ambigüedad"),
        ("Entrega 1 (Estática)", "CTF", "Criterios de Tolerancia a Fallos Aprobados (DAS)", "Producto", "ISO 25010 - Tolerancia a fallos", "(Criterios TF en Sí / 4) * 100", f"={P('E1_DAS_Criterios_TF_Si')}/{P('E1_DAS_Criterios_TF_Totales')}", "0.00%", "100.00%", "=G7-1.00", '=IF(G7>=1,"Verde",IF(G7>=0.75,"Amarillo","Rojo"))', "Plan de Métricas p.6 (LC-DAS)", "0 de 4 criterios TF conformes en DAS"),
        ("Entrega 1 (Estática)", "TERN-E1", "Tasa de Eficacia en Resolución de NC (Entrega 1)", "Proceso", "IEEE Std 730 Cláusula 5.5", "(NC cerradas / NC confirmadas) * 100", f"={P('E1_NC_Cerradas')}/{P('E1_NC_Confirmadas')}", "0.00%", "100.00%", "=G8-1.00", '=IF(G8>=1,"Verde",IF(G8>=0.85,"Amarillo","Rojo"))', "GitHub Issues (#4..#36)", "0/26 cerradas (7 rechazadas cerradas not planned)"),
        ("Entrega 1 (Estática)", "TR-IA-E1", "Tasa de Rechazo en Revisión de Hallazgos (E1)", "Proceso", "IEEE 1028 / Gobernanza IA", "(NC rechazadas / NC propuestas) * 100", f"={P('E1_NC_Rechazadas')}/{P('E1_NC_Propuestas')}", "0.00%", "10.00% - 30.00%", '=IF(AND(G9>=0.1,G9<=0.3),0,IF(G9<0.1,G9-0.1,G9-0.3))', '=IF(AND(G9>=0.1,G9<=0.3),"Verde",IF(G9>0.4,"Rojo","Amarillo"))', "Plan de Métricas p.6 (7/33 rechazadas)", "Control crítico humano activo en banda 10%-30%"),
        ("Entrega 1 (Estática)", "DENS-NC", "Densidad de NC por Artefacto Documental (Global)", "Proceso", "ISO/IEC/IEEE 15289", "NC confirmadas / Páginas auditadas (34)", f"={P('E1_NC_Confirmadas')}/({P('E1_Paginas_Brief')}+{P('E1_Paginas_ERS')}+{P('E1_Paginas_DAS')})", "0.00", "<= 0.50", "=G10-0.50", '=IF(G10<=0.5,"Verde",IF(G10<=0.75,"Amarillo","Rojo"))', "Plan de Métricas p.6 (26 NC / 34 págs)", "Brief 0.50 | ERS 2.00 (Crítico) | DAS 0.35"),
        ("Entrega 1 (Estática)", "SPI-SQA-E1", "Índice de Desempeño del Cronograma SQA (Iter. 1)", "Proyecto", "ISO/IEC/IEEE 12207", "Hitos ejecutados / Hitos planificados", f"={P('E1_Hitos_Ejecutados')}/{P('E1_Hitos_Planificados')}", "0.00", ">= 1.00", "=G11-1.00", '=IF(G11>=1,"Verde",IF(G11>=0.85,"Amarillo","Rojo"))', "Plan de Métricas p.7 (13/13 hitos)", "Cumplimiento total del cronograma E1"),
        ("Entrega 1 (Estática)", "PEARSON-E1", "Correlación Esfuerzo vs. NC Detectadas (Iter. 1)", "Proyecto", "Control Estadístico SQA", "r(Horas revisor X, NC confirmadas Y)", "=Correlacion_Esfuerzo!D10", "@", ">= 0.70", "N/A", "N/A", "Plan de Métricas p.7 (X=1.5h cte.)", "Varianza nula Var(X)=0; caso borde documentado"),
        # --- ENTREGA 2 (14) ---
        ("Entrega 2 (Código/Din.)", "ICCC-WT", "Índice de Cumplimiento de Confiabilidad en Walkthrough", "Producto", "ISO 25010 - Confiabilidad", "(Celdas Pasa / 41 evaluables) * 100", f"=Datos_Limpios!G{wt_tot}", "0.00%", ">= 85.00%", "=G13-0.85", '=IF(G13>=0.85,"Verde",IF(G13>=0.65,"Amarillo","Rojo"))', "Walkthrough.pdf / Matriz Trazabilidad", "1/41 Pasa (19.51% sin falla; 80.49% falla)"),
        ("Entrega 2 (Código/Din.)", "ICCC-INS", "Índice de Cumplimiento en Inspección de Código", "Producto", "ISO 25010 - Confiabilidad (22)", "(Criterios Cumple / 22 aplicables) * 100", f'=COUNTIF(Datos_Limpios!G{ins_start}:G{ins_end},"Cumple")/COUNTA(Datos_Limpios!A{ins_start}:A{ins_end})', "0.00%", ">= 85.00%", "=G14-0.85", '=IF(G14>=0.85,"Verde",IF(G14>=0.7,"Amarillo","Rojo"))', "Informe_Inspeccion_Codigo_Kalamo.md", "0/22 conformes (29 hallazgos H-01..H-29)"),
        ("Entrega 2 (Código/Din.)", "TAPD", "Tasa de Aprobación Global de Pruebas Dinámicas", "Producto", "ISO/IEC/IEEE 29119", "(PASS totales [37] / Ejecutadas [85]) * 100", f"=({P('E2_PU_PASS')}+{P('E2_PI_PASS')}+{P('E2_PS_PASS')})/({P('E2_PU_Ejecutadas')}+{P('E2_PI_Ejecutadas')}+{P('E2_PS_Ejecutadas')})", "0.00%", ">= 95.00%", "=G15-0.95", '=IF(G15>=0.95,"Verde",IF(G15>=0.8,"Amarillo","Rojo"))', "Informe_Integral_Pruebas_Dinamicas_Kalamo.md", "37/85 PASS (PU 45.45% | PI 35.00% | E2E 50.00%)"),
        ("Entrega 2 (Código/Din.)", "CCLC", "Cobertura de Código en Lógica Crítica (Frontend Jest)", "Producto", "ISO 25010 - Madurez (AF-01)", "(Sentencias cubiertas FE / Totales FE) * 100", f"={P('E2_Frontend_Stmts_Covered')}/{P('E2_Frontend_Stmts_Total')}", "0.00%", ">= 70.00%", "=G16-0.70", '=IF(G16>=0.7,"Verde","Rojo")', "Jest coverage-summary.json", "FE 20.70% Stmts (159/768), 9.57% Branch, 20.64% Lines"),
        ("Entrega 2 (Código/Din.)", "TTFA", "Tasa de Tolerancia a Fallos en Escenarios Negativos", "Producto", "ISO 25010 - Tolerancia a fallos", "(Casos negativos controlados / Total) * 100", f"={P('E2_Tolerancia_PU_PASS')}/{P('E2_Tolerancia_PU_Total')}", "0.00%", "100.00%", "=G17-1.00", '=IF(G17>=1,"Verde",IF(G17>=0.9,"Amarillo","Rojo"))', "Suite unitaria tolerancia a fallos", "Unitaria 52.63% (10/19) | Capa API/UI 0.00%"),
        ("Entrega 2 (Código/Din.)", "IDDP-C", "Índice de Densidad de Defectos Ponderada en Código", "Producto", "ISO 25010 / IEEE Std 1061", "(5*Crít + 3*May + 1*Men) / 7 módulos oficiales", f"=(5*COUNTIF(Datos_Limpios!F{def_start}:F{def_end},\"Crítica\")+3*COUNTIF(Datos_Limpios!F{def_start}:F{def_end},\"Mayor\")+1*COUNTIF(Datos_Limpios!F{def_start}:F{def_end},\"Menor\"))/{P('E2_Modulos_Oficiales_IDDP_C')}", "0.00", "<= 1.00", "=G18-1.00", '=IF(G18<=1,"Verde",IF(G18<=2.5,"Amarillo","Rojo"))', "defectos_pruebas_dinamicas.csv (DEF-01..32)", "32 DEF: 132/7 = 18.86 (8 comp: 16.50 | PU 30 DEF: 17.43)"),
        ("Entrega 2 (Código/Din.)", "TERN-G", "Tasa de Eficacia en Resolución de Hallazgos (Global E1+E2)", "Proceso", "IEEE Std 730 Cláusula 5.5", "(Cerrados E1+E2 / Confirmados [26+33+32]) * 100", f"={P('E2_Tickets_Cerrados_Global')}/({P('E1_NC_Confirmadas')}+Datos_Limpios!E{wt_tot}+COUNTA(Datos_Limpios!A{def_start}:A{def_end}))", "0.00%", "100.00%", "=G19-1.00", '=IF(G19>=1,"Verde",IF(G19>=0.85,"Amarillo","Rojo"))', "Jira SCRUM + GitHub Issues (91 confirmados)", "0/91 cerrados (SUT intacto en auditoría línea base)"),
        ("Entrega 2 (Código/Din.)", "DRE", "Eficiencia de Remoción de Defectos (Pre-Liberación)", "Proceso", "IEEE Std 730 / Proceso", "(Hallazgos+Defectos SQA) / (Total Ciclo) * 100", f"=({P('E1_NC_Confirmadas')}+Datos_Limpios!E{wt_tot}+COUNTA(Datos_Limpios!A{def_start}:A{def_end}))/({P('E1_NC_Confirmadas')}+Datos_Limpios!E{wt_tot}+COUNTA(Datos_Limpios!A{def_start}:A{def_end})+{P('E2_Defectos_Escapados_Prod')})", "0.00%", ">= 85.00%", "=G20-0.85", '=IF(G20>=0.85,"Verde",IF(G20>=0.7,"Amarillo","Rojo"))', "Ciclo Estático + Dinámico (91/91)", "91 defectos aislados en SQA vs 0 en producción"),
        ("Entrega 2 (Código/Din.)", "TR-IA-E2", "Tasa de Rechazo de Salidas y Hallazgos de IA (Iter. 2)", "Proceso", "ISO/IEC 25059 & 42001", "(Rechazados [8] / Evaluados [38]) * 100", "=Correlacion_Esfuerzo!B25", "0.00%", "10.00% - 30.00%", '=IF(ISNUMBER(G21),IF(AND(G21>=0.1,G21<=0.3),0,IF(G21<0.1,G21-0.1,G21-0.3)),"Pendiente")', "=Correlacion_Esfuerzo!D25", "Informe_Auditoria_ISO_y_IA_Kalamo.md (§6)", "8/38 rechazados = 21.05% (TIH-IA 12/38 = 31.58%)"),
        ("Entrega 2 (Código/Din.)", "ITBED", "Índice de Trazabilidad Bidireccional Estática–Dinámica", "Proceso", "ISO/IEC/IEEE 29119", "(Defectos trazados a criterios / 32) * 100", f'=COUNTIF(Datos_Limpios!I{def_start}:I{def_end},"<>")/COUNTA(Datos_Limpios!A{def_start}:A{def_end})', "0.00%", "100.00%", "=G22-1.00", '=IF(G22>=1,"Verde",IF(G22>=0.85,"Amarillo","Rojo"))', "Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md", "32/32 defectos trazados a AF/DI/TF/RE y Jira SCRUM"),
        ("Entrega 2 (Código/Din.)", "SPI-SQA-E2", "Índice de Desempeño del Cronograma SQA (Iter. 2)", "Proyecto", "ISO/IEC/IEEE 12207", "Hitos Iter. 2 completados / Planificados", f"={P('E2_Hitos_Ejecutados_Al_Corte')}/{P('E2_Hitos_Planificados_Al_Corte')}", "0.00", ">= 1.00", "=G23-1.00", '=IF(G23>=1,"Verde",IF(G23>=0.85,"Amarillo","Rojo"))', "estado_linea_base_final.md (5/5 hitos)", "Estática, Dinámica, Auditoría, Métricas y DevOp al día"),
        ("Entrega 2 (Código/Din.)", "ICEP", "Índice de Cobertura de Ejecución del Plan (85 Casos)", "Proyecto", "ISO/IEC/IEEE 29119", "(85 ejecutadas / 85 planificadas) * 100", f"=({P('E2_PU_Ejecutadas')}+{P('E2_PI_Ejecutadas')}+{P('E2_PS_Ejecutadas')})/({P('E2_PU_Planificadas')}+{P('E2_PI_Planificadas')}+{P('E2_PS_Planificadas')})", "0.00%", "100.00%", "=G24-1.00", '=IF(G24>=1,"Verde",IF(G24>=0.85,"Amarillo","Rojo"))', "Especificacion_Casuistica_ISO29119_Kalamo.md", "100% ejecutado: 55 PU + 20 PI + 10 PS"),
        ("Entrega 2 (Código/Din.)", "PEARSON-E2", "Correlación Esfuerzo Individual vs. Defectos (Iter. 2)", "Proyecto", "Control Estadístico SQA", "r(Horas Worklog X, Defectos Y)", "=Correlacion_Esfuerzo!B19", "0.0000", ">= 0.70", '=IF(ISNUMBER(G25),G25-0.70,"Pendiente")', "=Correlacion_Esfuerzo!F19", "Worklogs Jira SCRUM (53.5 h / 5 roles)", f"r = {corr_stats['pearson_e2_r']:.4f} (p = {corr_stats['pearson_e2']['pearson_p_value']:.4f}); Var(X) = {corr_stats['pearson_e2']['var_x']:.4f}"),
        ("Entrega 2 (Código/Din.)", "CCLC-BACKEND", "Cobertura de Código en Lógica Crítica (Backend JaCoCo)", "Producto", "ISO 25010 - Madurez (AF-01)", "(Líneas cubiertas JaCoCo / Totales) * 100", f"={P('E2_Backend_JaCoCo_Lines_Covered')}/{P('E2_Backend_JaCoCo_Lines_Total')}", "0.00%", ">= 70.00%", "=G26-0.70", '=IF(G26>=0.7,"Verde","Rojo")', "jacoco_backend_total_coverage.csv (405/671)", f"70 pruebas BE: {jacoco_total['lines_pct']:.2f}% líneas (PU solas: {jacoco_unit['lines_pct']:.2f}%)"),
    ]

    for idx, m in enumerate(metrics_rows):
        r = 4 + idx
        entrega, mid, nombre, tipo, est, form_txt, val_excel, num_fmt, meta_txt, brecha_excel, sem_excel, fuente, obs = m
        row_vals = [entrega, mid, nombre, tipo, est, form_txt, val_excel, meta_txt, brecha_excel, sem_excel, fuente, obs]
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

    apply_traffic_light_cf(ws_met, "J4:J26")

    ws_met["A28"] = "Nota Técnica IDDP-C (Gobernanza):"
    ws_met["A28"].font = FONT_SUB
    ws_met.merge_cells("B28:L28")
    ws_met["B28"] = (
        f"El indicador oficial IDDP-C sobre los 32 defectos confirmados (DEF-01..32) arroja 132/7 = 18.86 pts/módulo "
        f"(8 componentes CSV: 132/8 = 16.50). En línea base unitaria pura (30 DEF), el valor fue 122/7 = 17.43 pts/módulo."
    )
    ws_met["B28"].font = FONT_NOTE
    ws_met["B28"].alignment = Alignment(wrap_text=True)
    ws_met.row_dimensions[28].height = 30

    # ------------------------------------------------------------------
    # HOJA 4: Pareto (32 defectos = 132 pts)
    # ------------------------------------------------------------------
    style_banner(ws_par, "A1:I1", "ANÁLISIS DE PARETO (80/20) — CONCENTRACIÓN DE DEFECTOS Y RIESGO PONDERADO (32 DEFECTOS)")

    ws_par["A2"] = "1. Pareto por Módulo Oficial (7 Módulos del Plan — Puntos Ponderados 5C + 3M + 1m sobre DEF-01..32)"
    ws_par["A2"].font = FONT_SUB
    style_table_header(ws_par, 3, ["Modulo_Oficial_7", "Defectos_Total", "Criticos", "Mayores", "Puntos_Ponderados", "%_Puntos", "%_Acum_Puntos", "Zona_Pareto_80_20"])
    pm_start = 4
    pm_end = pm_start + len(pareto_mod) - 1
    pm_tot = pm_end + 1
    for idx, row in pareto_mod.iterrows():
        r = pm_start + idx
        ws_par.cell(row=r, column=1, value=row["Modulo_Oficial_7"]).font = FONT_BOLD
        ws_par.cell(row=r, column=2, value=f'=COUNTIF(Datos_Limpios!$E${def_start}:$E${def_end},A{r})')
        ws_par.cell(row=r, column=3, value=f'=COUNTIFS(Datos_Limpios!$E${def_start}:$E${def_end},A{r},Datos_Limpios!$F${def_start}:$F${def_end},"Crítica")')
        ws_par.cell(row=r, column=4, value=f'=COUNTIFS(Datos_Limpios!$E${def_start}:$E${def_end},A{r},Datos_Limpios!$F${def_start}:$F${def_end},"Mayor")')
        ws_par.cell(row=r, column=5, value=f'=SUMIF(Datos_Limpios!$E${def_start}:$E${def_end},A{r},Datos_Limpios!$G${def_start}:$G${def_end})')
        ws_par.cell(row=r, column=6, value=f"=E{r}/$E${pm_tot}").number_format = "0.00%"
        ws_par.cell(row=r, column=7, value=f"=SUM($F${pm_start}:F{r})").number_format = "0.00%"
        ws_par.cell(row=r, column=8, value=f'=IF(OR(G{r}<=0.80,AND(ROW()>{pm_start},G{r-1}<0.80)),"Vital Few (80%)","Resto (20%)")')
        for ci in range(1, 9):
            ws_par.cell(row=r, column=ci).border = BORDER_THIN
            if ci >= 2:
                ws_par.cell(row=r, column=ci).alignment = Alignment(horizontal="center")

    ws_par.cell(row=pm_tot, column=1, value="TOTAL (7 MÓDULOS)").font = FONT_BOLD
    for ci, col_l in [(2, "B"), (3, "C"), (4, "D"), (5, "E")]:
        ws_par.cell(row=pm_tot, column=ci, value=f"=SUM({col_l}{pm_start}:{col_l}{pm_end})").font = FONT_BOLD
    ws_par.cell(row=pm_tot, column=6, value=f"=SUM(F{pm_start}:F{pm_end})").number_format = "0.00%"
    ws_par.cell(row=pm_tot, column=7, value=f"=G{pm_end}").number_format = "0.00%"
    ws_par.cell(row=pm_tot, column=8, value=f"IDDP-C = E{pm_tot}/7 →").font = FONT_BOLD
    ws_par.cell(row=pm_tot, column=9, value=f"=E{pm_tot}/7").number_format = "0.00"
    for ci in range(1, 10):
        ws_par.cell(row=pm_tot, column=ci).fill = FILL_TOTAL
        ws_par.cell(row=pm_tot, column=ci).border = BORDER_THIN

    ws_par["A13"] = "2. Pareto por Criterio de Inspección Principal (AF / DI / TF / RE — 32 Defectos Confirmados)"
    ws_par["A13"].font = FONT_SUB
    style_table_header(ws_par, 14, ["Criterio_Principal", "Defectos", "Puntos_Ponderados", "%_Puntos", "%_Acum_Puntos", "Zona_Pareto_80_20"])
    pc_start = 15
    pc_end = pc_start + len(pareto_crit) - 1
    pc_tot = pc_end + 1
    for idx, row in pareto_crit.iterrows():
        r = pc_start + idx
        ws_par.cell(row=r, column=1, value=row["Criterio_Principal"]).font = FONT_BOLD
        ws_par.cell(row=r, column=2, value=f'=COUNTIF(Datos_Limpios!$J${def_start}:$J${def_end},A{r})')
        ws_par.cell(row=r, column=3, value=f'=SUMIF(Datos_Limpios!$J${def_start}:$J${def_end},A{r},Datos_Limpios!$G${def_start}:$G${def_end})')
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

    c8_hdr_row = pc_tot + 3
    ws_par.cell(row=c8_hdr_row - 1, column=1, value="3. Desagregación Técnica de los 8 Componentes del CSV (IDDP-C desagregado = 132 / 8 = 16.50)").font = FONT_SUB
    style_table_header(ws_par, c8_hdr_row, ["Component_CSV", "Defectos", "Puntos_Ponderados", "%_Puntos"])
    c8_start = c8_hdr_row + 1
    c8_end = c8_start + len(pareto_raw) - 1
    c8_tot = c8_end + 1
    for idx, row in pareto_raw.iterrows():
        r = c8_start + idx
        ws_par.cell(row=r, column=1, value=row["Components"]).font = FONT_BODY
        ws_par.cell(row=r, column=2, value=f'=COUNTIF(Datos_Limpios!$D${def_start}:$D${def_end},A{r})')
        ws_par.cell(row=r, column=3, value=f'=SUMIF(Datos_Limpios!$D${def_start}:$D${def_end},A{r},Datos_Limpios!$G${def_start}:$G${def_end})')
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
    img_pareto.width = 640
    img_pareto.height = 330
    ws_par.add_image(img_pareto, "H14")

    # ------------------------------------------------------------------
    # HOJA 5: Grafico_p (Consolidado 85 casos + Subcaracterísticas)
    # ------------------------------------------------------------------
    style_banner(ws_pch, "A1:J1", "GRÁFICO DE CONTROL ESTADÍSTICO p — CONSOLIDADO FASE DINÁMICA (N = 85 PRUEBAS)")

    ws_pch["A2"] = "1. Gráfico de Control p por Suite / Nivel de Prueba (8 Unidades PU + Integración PI + Sistema E2E PS)"
    ws_pch["A2"].font = FONT_SUB
    p_headers = ["Unidad_o_Nivel", "Tamano_n", "Fallos_d", "Proporcion_p_j", "p_barra", "Sigma_j", "LCI_3sigma", "LCS_3sigma", "LCS_2sigma", "Estado_Control"]
    style_table_header(ws_pch, 3, p_headers)
    pd_start = 4
    pd_end = pd_start + len(p_dyn) - 1
    pd_tot = pd_end + 1
    for idx, row in p_dyn.iterrows():
        r = pd_start + idx
        ws_pch.cell(row=r, column=1, value=row["Unidad"]).font = FONT_BOLD
        ws_pch.cell(row=r, column=2, value=int(row["n"]))
        ws_pch.cell(row=r, column=3, value=int(row["defectos"]))
        ws_pch.cell(row=r, column=4, value=f"=C{r}/B{r}").number_format = "0.00%"
        ws_pch.cell(row=r, column=5, value=f"=$C${pd_tot}/$B${pd_tot}").number_format = "0.00%"
        ws_pch.cell(row=r, column=6, value=f"=SQRT(E{r}*(1-E{r})/B{r})").number_format = "0.0000"
        ws_pch.cell(row=r, column=7, value=f"=MAX(0,E{r}-3*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=8, value=f"=MIN(1,E{r}+3*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=9, value=f"=MIN(1,E{r}+2*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=10, value=f'=IF(OR(D{r}>H{r},D{r}<G{r}),"Fuera de control (3σ)",IF(OR(D{r}>I{r},D{r}<MAX(0,E{r}-2*F{r})),"Alerta (zona 2σ–3σ)","Bajo control estadístico"))')
        for ci in range(1, 11):
            ws_pch.cell(row=r, column=ci).border = BORDER_THIN
            if ci >= 2:
                ws_pch.cell(row=r, column=ci).alignment = Alignment(horizontal="center")

    ws_pch.cell(row=pd_tot, column=1, value="TOTAL DINÁMICO / LÍNEA CENTRAL").font = FONT_BOLD
    ws_pch.cell(row=pd_tot, column=2, value=f"=SUM(B{pd_start}:B{pd_end})").font = FONT_BOLD
    ws_pch.cell(row=pd_tot, column=3, value=f"=SUM(C{pd_start}:C{pd_end})").font = FONT_BOLD
    ws_pch.cell(row=pd_tot, column=4, value=f"=C{pd_tot}/B{pd_tot}").number_format = "0.00%"
    ws_pch.cell(row=pd_tot, column=5, value=f"=D{pd_tot}").number_format = "0.00%"
    ws_pch.cell(row=pd_tot, column=10, value=f'=COUNTIF(J{pd_start}:J{pd_end},"Fuera*")&" fuera 3σ | "&COUNTIF(J{pd_start}:J{pd_end},"Alerta*")&" alerta 2σ"').font = FONT_BOLD
    for ci in range(1, 11):
        ws_pch.cell(row=pd_tot, column=ci).fill = FILL_TOTAL
        ws_pch.cell(row=pd_tot, column=ci).border = BORDER_THIN

    ps_title = pd_tot + 2
    ps_hdr = ps_title + 1
    ps_start = ps_hdr + 1
    ps_end = ps_start + len(p_sub) - 1
    ps_tot = ps_end + 1
    ws_pch.cell(row=ps_title, column=1, value="2. Gráfico de Control p por Subcaracterística ISO/IEC 25010 — Pruebas Unitarias (N = 55, D = 30)").font = FONT_SUB
    style_table_header(ws_pch, ps_hdr, p_headers)
    for idx, row in p_sub.iterrows():
        r = ps_start + idx
        ws_pch.cell(row=r, column=1, value=row["Subcaracteristica"]).font = FONT_BOLD
        ws_pch.cell(row=r, column=2, value=int(row["n"]))
        ws_pch.cell(row=r, column=3, value=int(row["defectos"]))
        ws_pch.cell(row=r, column=4, value=f"=C{r}/B{r}").number_format = "0.00%"
        ws_pch.cell(row=r, column=5, value=f"=$C${ps_tot}/$B${ps_tot}").number_format = "0.00%"
        ws_pch.cell(row=r, column=6, value=f"=SQRT(E{r}*(1-E{r})/B{r})").number_format = "0.0000"
        ws_pch.cell(row=r, column=7, value=f"=MAX(0,E{r}-3*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=8, value=f"=MIN(1,E{r}+3*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=9, value=f"=MIN(1,E{r}+2*F{r})").number_format = "0.00%"
        ws_pch.cell(row=r, column=10, value=f'=IF(OR(D{r}>H{r},D{r}<G{r}),"Fuera de control (3σ)",IF(OR(D{r}>I{r},D{r}<MAX(0,E{r}-2*F{r})),"Alerta (zona 2σ–3σ)","Bajo control estadístico"))')
        for ci in range(1, 11):
            ws_pch.cell(row=r, column=ci).border = BORDER_THIN
            if ci >= 2:
                ws_pch.cell(row=r, column=ci).alignment = Alignment(horizontal="center")

    ws_pch.cell(row=ps_tot, column=1, value="TOTAL PU ISO 25010").font = FONT_BOLD
    ws_pch.cell(row=ps_tot, column=2, value=f"=SUM(B{ps_start}:B{ps_end})").font = FONT_BOLD
    ws_pch.cell(row=ps_tot, column=3, value=f"=SUM(C{ps_start}:C{ps_end})").font = FONT_BOLD
    ws_pch.cell(row=ps_tot, column=4, value=f"=C{ps_tot}/B{ps_tot}").number_format = "0.00%"
    ws_pch.cell(row=ps_tot, column=5, value=f"=D{ps_tot}").number_format = "0.00%"
    for ci in range(1, 11):
        ws_pch.cell(row=ps_tot, column=ci).fill = FILL_TOTAL
        ws_pch.cell(row=ps_tot, column=ci).border = BORDER_THIN

    img_p = XLImage(str(chart_paths["pchart"]))
    img_p.width = 700
    img_p.height = 355
    ws_pch.add_image(img_p, f"A{ps_tot + 2}")

    # ------------------------------------------------------------------
    # HOJA 1: Resumen_Ejecutivo
    # ------------------------------------------------------------------
    style_banner(ws_res, "A1:H1", f"RESUMEN EJECUTIVO — LÍDER DE MÉTRICAS SQA (SISTEMA KÁLAMO | {cutoff_timestamp})")

    meta_rows = [
        ("Último Recálculo:", cutoff_timestamp, "Proyecto Jira Auditado:", "Equipo 11 SQA (SCRUM) — 92 ítems (89 activos) / 53.5 h"),
        ("Característica ISO 25010:", "Confiabilidad (4 Subcaracterísticas)", "Veredicto Global SUT:", "NO CONFORME (Alto Riesgo de Confiabilidad)"),
        ("Gobernanza IA & Esfuerzo:", f"TR-IA-E2 = {tr_ia_data['tr_ia_e2_pct']:.2f}% (Verde) | PEARSON-E2 = {corr_stats['pearson_e2_r']:.4f} (Verde)", "Cobertura Backend JaCoCo:", f"CCLC-BACKEND = {jacoco_total['lines_pct']:.2f}% ({jacoco_total['lines_covered']}/{jacoco_total['lines_total']})"),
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

    ws_res["A7"] = "1. Distribución Semafórica Consolidada (23 Métricas: Entrega 1 + Entrega 2 — 0 Pendientes)"
    ws_res["A7"].font = FONT_SUB
    style_table_header(ws_res, 8, ["Estado Semafórico", "Cantidad", "% del Catálogo", "Interpretación"])
    sem_summary = [
        ("Verde", '=COUNTIF(Metricas_SQA!J4:J26,"Verde")', "=B9/$B$14", "Dentro de meta / control activo (incluye TR-IA-E2 y PEARSON-E2)"),
        ("Amarillo", '=COUNTIF(Metricas_SQA!J4:J26,"Amarillo")', "=B10/$B$14", "Zona de alerta — requiere seguimiento"),
        ("Rojo", '=COUNTIF(Metricas_SQA!J4:J26,"Rojo")', "=B11/$B$14", "Incumplimiento crítico del SUT — requiere remediación"),
        ("Pendiente / En seguimiento", '=COUNTIF(Metricas_SQA!J4:J26,"Pendiente / En seguimiento")', "=B12/$B$14", "Todos los indicadores de E2 cerrados y calculados"),
        ("N/A", '=COUNTIF(Metricas_SQA!J4:J26,"N/A")', "=B13/$B$14", "Caso borde varianza cero histórico (PEARSON-E1)"),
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

    ws_res["A16"] = "2. Indicadores Críticos de Confiabilidad y Gobernanza — Entrega 2 (14 KPIs vinculados a Metricas_SQA)"
    ws_res["A16"].font = FONT_SUB
    style_table_header(ws_res, 17, ["Código", "Indicador Clave", "Valor Actual", "Umbral Verde", "Brecha", "Semáforo"])
    for idx, m_row in enumerate(range(13, 27), start=18):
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
    apply_traffic_light_cf(ws_res, "F18:F31")

    img_comp = XLImage(str(chart_paths["comparativa"]))
    img_comp.width = 660
    img_comp.height = 335
    ws_res.add_image(img_comp, "A33")

    for ws in (ws_res, ws_dat, ws_met, ws_par, ws_pch, ws_cor):
        ws.views.sheetView[0].showGridLines = True
        auto_fit_columns(ws)

    ws_met.column_dimensions["C"].width = 40
    ws_met.column_dimensions["F"].width = 36
    ws_met.column_dimensions["K"].width = 34
    ws_met.column_dimensions["L"].width = 44
    ws_res.column_dimensions["B"].width = 44

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    wb.save(EXCEL_OUT)


# ==============================================================================
# 6. CATÁLOGO DE MÉTRICAS CONSOLIDADO PARA JSON / HTML / MD
# ==============================================================================

def build_metrics_catalog(
    sqa_json: Dict[str, Any],
    jacoco_unit: Dict[str, Any],
    jacoco_total: Dict[str, Any],
    tr_ia_data: Dict[str, Any],
    corr_stats: Dict[str, Any],
    total_pts: int,
    total_def: int,
) -> List[Dict[str, Any]]:
    u_s = sqa_json["summary"]
    i_s = sqa_json["integration_summary"]
    e_s = sqa_json["system_e2e_summary"]
    dyn_total = u_s["total"] + i_s["total"] + e_s["total"]
    dyn_pass = u_s["passed"] + i_s["passed"] + e_s["passed"]
    tapd_pct = round(dyn_pass * 100.0 / dyn_total, 2)
    icep_pct = round(dyn_total * 100.0 / 85.0, 2)

    cov = sqa_json["frontend_coverage"]
    fe_pct = round(float(cov["statements"]["pct"]), 2)
    be_pct = round(float(jacoco_total["lines_pct"]), 2)
    iddp_c = round(total_pts / 7.0, 2)
    iddp_c_8 = round(total_pts / 8.0, 2)
    total_confirmed = 26 + 33 + total_def
    tr_pct = tr_ia_data["tr_ia_e2_pct"]
    r_e2 = corr_stats["pearson_e2_r"]

    return [
        {"entrega": "Entrega 1", "id": "CEE", "nombre": "Cobertura de Escenarios de Error", "tipo": "Producto", "valor": "40.00% (2/5)", "umbral": ">= 90.00%", "brecha": "-50.00 pp", "semaforo": "Rojo", "valor_num": 40.0, "umbral_num": 90.0, "nota": "60% de HU sin escenarios de error"},
        {"entrega": "Entrega 1", "id": "IDDP", "nombre": "Densidad de Defectos Ponderada (DAS)", "tipo": "Producto", "valor": "2.88 (23/8)", "umbral": "<= 0.50", "brecha": "+2.38", "semaforo": "Rojo", "valor_num": 2.88, "umbral_num": 0.50, "nota": "2 Crít, 4 May, 1 Men en 8 vistas"},
        {"entrega": "Entrega 1", "id": "INAR", "nombre": "Índice de No Ambigüedad de Requisitos", "tipo": "Producto", "valor": "25.00% (1/4)", "umbral": ">= 95.00%", "brecha": "-70.00 pp", "semaforo": "Rojo", "valor_num": 25.0, "umbral_num": 95.0, "nota": "75% de RS ambiguos/inverificables"},
        {"entrega": "Entrega 1", "id": "CTF", "nombre": "Criterios de Tolerancia a Fallos (DAS)", "tipo": "Producto", "valor": "0.00% (0/4)", "umbral": "100.00%", "brecha": "-100.00 pp", "semaforo": "Rojo", "valor_num": 0.0, "umbral_num": 100.0, "nota": "0 de 4 criterios TF conformes en DAS"},
        {"entrega": "Entrega 1", "id": "TERN-E1", "nombre": "Eficacia en Resolución de NC (E1)", "tipo": "Proceso", "valor": "0.00% (0/26)", "umbral": "100.00%", "brecha": "-100.00 pp", "semaforo": "Rojo", "valor_num": 0.0, "umbral_num": 100.0, "nota": "26 NC confirmadas abiertas (7 rechazadas not planned)"},
        {"entrega": "Entrega 1", "id": "TR-IA-E1", "nombre": "Tasa de Rechazo de Hallazgos (E1)", "tipo": "Proceso", "valor": "21.21% (7/33)", "umbral": "10% - 30%", "brecha": "0.00 pp", "semaforo": "Verde", "valor_num": 21.21, "umbral_num": 20.0, "nota": "Filtro crítico humano activo en banda óptima"},
        {"entrega": "Entrega 1", "id": "DENS-NC", "nombre": "Densidad de NC Documental (Global)", "tipo": "Proceso", "valor": "0.76 NC/pág.", "umbral": "<= 0.50", "brecha": "+0.26", "semaforo": "Rojo", "valor_num": 0.76, "umbral_num": 0.50, "nota": "Brief 0.50 | ERS 2.00 | DAS 0.35"},
        {"entrega": "Entrega 1", "id": "SPI-SQA-E1", "nombre": "Desempeño del Cronograma SQA (Iter. 1)", "tipo": "Proyecto", "valor": "1.00 (13/13)", "umbral": ">= 1.00", "brecha": "0.00", "semaforo": "Verde", "valor_num": 1.0, "umbral_num": 1.0, "nota": "100% hitos E1 en plazo"},
        {"entrega": "Entrega 1", "id": "PEARSON-E1", "nombre": "Correlación Esfuerzo vs. NC (Iter. 1)", "tipo": "Proyecto", "valor": "No calculable", "umbral": ">= 0.70", "brecha": "N/A", "semaforo": "N/A", "valor_num": None, "umbral_num": 0.70, "nota": "Caso borde Var(X)=0 (X=1.5h cte.)"},
        {"entrega": "Entrega 2", "id": "ICCC-WT", "nombre": "Cumplimiento Confiabilidad Walkthrough", "tipo": "Producto", "valor": "2.44% (1/41)", "umbral": ">= 85.00%", "brecha": "-82.56 pp", "semaforo": "Rojo", "valor_num": 2.44, "umbral_num": 85.0, "nota": "Sin falla: 19.51% (8/41) | Falla: 80.49% (33/41)"},
        {"entrega": "Entrega 2", "id": "ICCC-INS", "nombre": "Cumplimiento Inspección de Código", "tipo": "Producto", "valor": "0.00% (0/22)", "umbral": ">= 85.00%", "brecha": "-85.00 pp", "semaforo": "Rojo", "valor_num": 0.0, "umbral_num": 85.0, "nota": "0/22 criterios conformes; 29 hallazgos H-01..H-29"},
        {"entrega": "Entrega 2", "id": "TAPD", "nombre": "Tasa de Aprobación Global Dinámica (85)", "tipo": "Producto", "valor": f"{tapd_pct:.2f}% ({dyn_pass}/{dyn_total})", "umbral": ">= 95.00%", "brecha": f"{tapd_pct - 95.0:+.2f} pp", "semaforo": "Verde" if tapd_pct >= 95.0 else "Rojo", "valor_num": tapd_pct, "umbral_num": 95.0, "nota": f"PU {u_s['pass_rate_pct']:.2f}% ({u_s['passed']}/{u_s['total']}) | PI {i_s['pass_rate_pct']:.2f}% ({i_s['passed']}/{i_s['total']}) | E2E {e_s['pass_rate_pct']:.2f}% ({e_s['passed']}/{e_s['total']})"},
        {"entrega": "Entrega 2", "id": "CCLC", "nombre": "Cobertura de Código Frontend (Jest)", "tipo": "Producto", "valor": f"{fe_pct:.2f}% ({cov['statements']['covered']}/{cov['statements']['total']})", "umbral": ">= 70.00%", "brecha": f"{fe_pct - 70.0:+.2f} pp", "semaforo": "Verde" if fe_pct >= 70.0 else "Rojo", "valor_num": fe_pct, "umbral_num": 70.0, "nota": f"Statements {fe_pct:.2f}%, Branches {cov['branches']['pct']:.2f}%, Lines {cov['lines']['pct']:.2f}%"},
        {"entrega": "Entrega 2", "id": "TTFA", "nombre": "Tasa de Tolerancia a Fallos (Negativos)", "tipo": "Producto", "valor": "52.63% (10/19)", "umbral": "100.00%", "brecha": "-47.37 pp", "semaforo": "Rojo", "valor_num": 52.63, "umbral_num": 100.0, "nota": "Unitaria 52.63% (10/19) | Capa API/UI 0.00%"},
        {"entrega": "Entrega 2", "id": "IDDP-C", "nombre": "Densidad Ponderada de Defectos en Código", "tipo": "Producto", "valor": f"{iddp_c:.2f} ({total_pts}/7)", "umbral": "<= 1.00", "brecha": f"{iddp_c - 1.0:+.2f}", "semaforo": "Verde" if iddp_c <= 1.0 else "Rojo", "valor_num": iddp_c, "umbral_num": 1.0, "nota": f"32 DEF = {total_pts}/7 ({iddp_c:.2f}); 8 comp: {iddp_c_8:.2f}; base 30 DEF: 17.43"},
        {"entrega": "Entrega 2", "id": "TERN-G", "nombre": "Eficacia en Resolución Global (E1+E2)", "tipo": "Proceso", "valor": f"0.00% (0/{total_confirmed})", "umbral": "100.00%", "brecha": "-100.00 pp", "semaforo": "Rojo", "valor_num": 0.0, "umbral_num": 100.0, "nota": f"26 NC + 33 WT + {total_def} DEF = {total_confirmed} abiertos (SUT intacto)"},
        {"entrega": "Entrega 2", "id": "DRE", "nombre": "Eficiencia Remoción Defectos (Pre-Lib.)", "tipo": "Proceso", "valor": f"100.00% ({total_confirmed}/{total_confirmed})", "umbral": ">= 85.00%", "brecha": "+15.00 pp", "semaforo": "Verde", "valor_num": 100.0, "umbral_num": 85.0, "nota": f"{total_confirmed} defectos aislados en SQA vs 0 en producción"},
        {"entrega": "Entrega 2", "id": "TR-IA-E2", "nombre": "Tasa de Rechazo de Salidas IA (Iter. 2)", "tipo": "Proceso", "valor": f"{tr_pct:.2f}% ({tr_ia_data['rejected']}/{tr_ia_data['evaluated']})", "umbral": "10% - 30%", "brecha": "0.00 pp", "semaforo": "Verde" if 10.0 <= tr_pct <= 30.0 else "Amarillo", "valor_num": tr_pct, "umbral_num": 20.0, "nota": f"Bitácora BRH-01..38 auditada; TIH-IA = {tr_ia_data['tih_ia_e2_pct']:.2f}% (12/38)"},
        {"entrega": "Entrega 2", "id": "ITBED", "nombre": "Trazabilidad Bidireccional Estática–Dinámica", "tipo": "Proceso", "valor": f"100.00% ({total_def}/{total_def})", "umbral": "100.00%", "brecha": "0.00 pp", "semaforo": "Verde", "valor_num": 100.0, "umbral_num": 100.0, "nota": "100% DEF-01..32 trazados a criterios AF/DI/TF/RE y Jira SCRUM"},
        {"entrega": "Entrega 2", "id": "SPI-SQA-E2", "nombre": "Desempeño del Cronograma SQA (Iter. 2)", "tipo": "Proyecto", "valor": "1.00 (5/5)", "umbral": ">= 1.00", "brecha": "0.00", "semaforo": "Verde", "valor_num": 1.0, "umbral_num": 1.0, "nota": "Estática, Dinámica 85 casos, Auditoría, Métricas y DevOp al día"},
        {"entrega": "Entrega 2", "id": "ICEP", "nombre": "Cobertura Ejecución Plan Pruebas (85)", "tipo": "Proyecto", "valor": f"{icep_pct:.2f}% ({dyn_total}/85)", "umbral": "100.00%", "brecha": "0.00 pp", "semaforo": "Verde", "valor_num": icep_pct, "umbral_num": 100.0, "nota": "55 PU + 20 PI PostgreSQL + 10 PS Playwright Chrome"},
        {"entrega": "Entrega 2", "id": "PEARSON-E2", "nombre": "Correlación Esfuerzo vs. Defectos (Iter. 2)", "tipo": "Proyecto", "valor": f"{r_e2:.4f} (r)", "umbral": ">= 0.70", "brecha": f"{r_e2 - 0.70:+.4f}", "semaforo": "Verde" if r_e2 >= 0.70 else "Amarillo", "valor_num": round(r_e2 * 100.0, 2), "umbral_num": 70.0, "nota": f"53.5 h Jira SCRUM (18 worklogs); p={corr_stats['pearson_e2']['pearson_p_value']:.4f}; Var(X)={corr_stats['pearson_e2']['var_x']:.4f}"},
        {"entrega": "Entrega 2", "id": "CCLC-BACKEND", "nombre": "Cobertura de Código Backend (JaCoCo)", "tipo": "Producto", "valor": f"{be_pct:.2f}% ({jacoco_total['lines_covered']}/{jacoco_total['lines_total']})", "umbral": ">= 70.00%", "brecha": f"{be_pct - 70.0:+.2f} pp", "semaforo": "Verde" if be_pct >= 70.0 else "Rojo", "valor_num": be_pct, "umbral_num": 70.0, "nota": f"70 pruebas BE: {be_pct:.2f}% líneas ({jacoco_total['branches_pct']:.2f}% ramas); PU solas: {jacoco_unit['lines_pct']:.2f}%"},
    ]


# ==============================================================================
# 7. EJECUCIÓN PRINCIPAL
# ==============================================================================

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pipeline estadístico SQA Sistema Kálamo (sin rutas externas).")
    parser.add_argument("--defects-csv", default=str(DEFAULT_CSV_DEF))
    parser.add_argument("--criteria-csv", default=str(DEFAULT_CSV_INS))
    parser.add_argument("--worklogs-json", default=str(DEFAULT_WORKLOGS_JSON))
    parser.add_argument("--baseline-json", default=str(DEFAULT_BASELINE_JSON))
    parser.add_argument("--sqa-summary", default=str(REPO_ROOT / "sqa-metrics-summary.json"))
    parser.add_argument("--jacoco-unit-csv", default=str(DEFAULT_JACOCO_UNIT_CSV))
    parser.add_argument("--jacoco-total-csv", default=str(DEFAULT_JACOCO_TOTAL_CSV))
    parser.add_argument("--e2e-results", default=str(DEFAULT_E2E_JSON))
    parser.add_argument("--audit-md", default=str(DEFAULT_AUDIT_MD))
    parser.add_argument("--cutoff-timestamp", default=DEFAULT_CUTOFF_TIMESTAMP)
    parser.add_argument("--live-jira", action="store_true", help="Consulta worklogs en vivo desde Jira SCRUM si ATLASSIAN_API_TOKEN está definido")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    (
        df_def,
        df_ins,
        sqa_json,
        baseline,
        jacoco_unit,
        jacoco_total,
        e2e_summary,
        tr_ia_data,
        worklogs_data,
    ) = load_inputs(args)

    df_units = pd.DataFrame(PU_UNITS_DEFAULT)
    df_units["defectos"] = df_units["fail"] + df_units["error"]

    i_sum = sqa_json["integration_summary"]
    e_sum = sqa_json["system_e2e_summary"]
    df_dyn_p = pd.DataFrame(
        PU_UNITS_DEFAULT
        + [
            {"Unidad": "Integración (PI-01..20)", "Capa": "Integración API+BD", "Ambiente": "PostgreSQL 16", "n": i_sum["total"], "pass": i_sum["passed"], "fail": i_sum["failed"], "error": i_sum.get("errors", 0)},
            {"Unidad": "Sistema E2E (PS-01..10)", "Capa": "Sistema E2E", "Ambiente": "Playwright+Chrome", "n": e_sum["total"], "pass": e_sum["passed"], "fail": e_sum["failed"], "error": e_sum.get("errors", 0)},
        ]
    )
    df_dyn_p["defectos"] = df_dyn_p["fail"] + df_dyn_p["error"]

    df_pu_sub = pd.DataFrame(PU_SUBCHAR_DEFAULT)
    df_pu_sub["defectos"] = df_pu_sub["fail"] + df_pu_sub["error"]
    df_wt = pd.DataFrame(WALKTHROUGH_DATA)

    # 1. Pareto (32 defectos = 132 pts) + Referencia línea base unitaria (30 defectos = 122 pts)
    pareto_mod = compute_pareto(df_def, "Modulo_Oficial_7", "Peso_Severidad", "DEF_ID")
    pareto_raw = compute_pareto(df_def, "Components", "Peso_Severidad", "DEF_ID")
    pareto_crit = compute_pareto(df_def, "Criterio_Principal", "Peso_Severidad", "DEF_ID")
    df_def_unit = df_def[df_def["Nivel_Origen"] == "Unitaria"]
    pareto_unit_mod = compute_pareto(df_def_unit, "Modulo_Oficial_7", "Peso_Severidad", "DEF_ID")

    # 2. Gráficos de Control p
    p_units, p_bar_units = compute_p_chart(df_units, "Unidad", "n", "defectos")
    p_dyn, p_bar_dyn = compute_p_chart(df_dyn_p, "Unidad", "n", "defectos")
    p_sub, p_bar_sub = compute_p_chart(df_pu_sub, "Subcaracteristica", "n", "defectos")
    p_wt, p_bar_wt = compute_p_chart(df_wt, "Subcaracteristica", "Evaluables", "Falla")

    # 3. Correlaciones (PEARSON-E2 + Exploratorio)
    corr_stats = compute_correlations(df_units, worklogs_data)

    total_pts = int(df_def["Peso_Severidad"].sum())
    total_def = int(len(df_def))
    unit_pts = int(df_def_unit["Peso_Severidad"].sum())
    dyn_total = int(df_dyn_p["n"].sum())
    dyn_defects = int(df_dyn_p["defectos"].sum())

    dyn_by_sub = sqa_json.get("dynamic_by_iso25010_subcharacteristic")
    if dyn_by_sub:
        sub_order = ["Madurez / Ausencia de fallos", "Disponibilidad", "Tolerancia a fallos", "Recuperabilidad"]
        dyn_sub_pct = np.array([float(dyn_by_sub[s]["defect_confirmation_rate_pct"]) for s in sub_order], dtype=float)
    else:
        # Consolidado verificado PU (55) + PI (20) + PS (10) = 85 casos:
        # Madurez 16/40 (40.00%), Disponibilidad 6/6 (100.00%), Tolerancia 18/30 (60.00%), Recuperabilidad 8/9 (88.89%)
        dyn_sub_pct = np.array([40.00, 100.00, 60.00, 88.89], dtype=float)

    # 4. Gráficos PNG
    chart_paths = generate_charts(pareto_mod, p_dyn, df_pu_sub, df_wt, total_pts, dyn_total, dyn_defects, dyn_sub_pct)

    # 5. Libro Excel Maestro
    build_workbook(
        df_def=df_def,
        df_ins=df_ins,
        sqa_json=sqa_json,
        jacoco_unit=jacoco_unit,
        jacoco_total=jacoco_total,
        e2e_summary=e2e_summary,
        tr_ia_data=tr_ia_data,
        worklogs_data=worklogs_data,
        pareto_mod=pareto_mod,
        pareto_raw=pareto_raw,
        pareto_crit=pareto_crit,
        p_dyn=p_dyn,
        p_sub=p_sub,
        corr_stats=corr_stats,
        chart_paths=chart_paths,
        cutoff_timestamp=args.cutoff_timestamp,
    )

    # 6. Catálogo 23 KPIs y exportación JSON
    metrics_catalog = build_metrics_catalog(
        sqa_json=sqa_json,
        jacoco_unit=jacoco_unit,
        jacoco_total=jacoco_total,
        tr_ia_data=tr_ia_data,
        corr_stats=corr_stats,
        total_pts=total_pts,
        total_def=total_def,
    )

    u_sum = sqa_json["summary"]
    dyn_pass = u_sum["passed"] + i_sum["passed"] + e_sum["passed"]
    dyn_fail = u_sum["failed"] + i_sum["failed"] + e_sum["failed"]
    dyn_err = u_sum.get("errors", 0) + i_sum.get("errors", 0) + e_sum.get("errors", 0)

    summary_payload = {
        "cutoff_timestamp": args.cutoff_timestamp,
        "historical_baseline_cutoff": "2026-12-05 19:08 -04:00",
        "iddp_c_official_7_modules": round(total_pts / 7.0, 2),
        "iddp_c_raw_8_components": round(total_pts / 8.0, 2),
        "total_weighted_points": total_pts,
        "unit_baseline_30def_iddp_c_7_modules": round(unit_pts / 7.0, 2),
        "unit_baseline_30def_weighted_points": unit_pts,
        "metrics_catalog": metrics_catalog,
        "pareto_7_modules": pareto_mod.to_dict(orient="records"),
        "pareto_7_modules_unit_30def": pareto_unit_mod.to_dict(orient="records"),
        "pareto_8_components": pareto_raw.to_dict(orient="records"),
        "pareto_criteria": pareto_crit.to_dict(orient="records"),
        "p_chart_units": {"p_bar": round(p_bar_units, 4), "rows": p_units.to_dict(orient="records")},
        "p_chart_dynamic_consolidated": {"p_bar": round(p_bar_dyn, 4), "rows": p_dyn.to_dict(orient="records")},
        "p_chart_subcharacteristics_pu": {"p_bar": round(p_bar_sub, 4), "rows": p_sub.to_dict(orient="records")},
        "p_chart_walkthrough": {"p_bar": round(p_bar_wt, 4), "rows": p_wt.to_dict(orient="records")},
        "correlations": corr_stats,
        "dynamic_phase": {
            "total_dynamic_tests": dyn_total,
            "passed": dyn_pass,
            "failed": dyn_fail,
            "errors": dyn_err,
            "global_pass_rate_pct": round(dyn_pass * 100.0 / dyn_total, 2),
            "unit_tests": u_sum,
            "integration_tests": i_sum,
            "system_e2e_tests": e2e_summary,
            "total_confirmed_defects": total_def,
            "new_defects_jira": {"DEF-31": "SCRUM-95", "DEF-32": "SCRUM-96"},
        },
        "coverage": {
            "backend_jacoco_unit": jacoco_unit,
            "backend_jacoco_total": jacoco_total,
            "frontend_jest": sqa_json["frontend_coverage"],
        },
        "ai_governance": tr_ia_data,
        "generated_files": {
            "excel": str(EXCEL_OUT.relative_to(REPO_ROOT)),
            "charts": {k: str(v.relative_to(REPO_ROOT)) for k, v in chart_paths.items()},
        },
    }
    with open(STATS_JSON_OUT, "w", encoding="utf-8") as fh:
        json.dump(summary_payload, fh, indent=2, ensure_ascii=False)

    print("=== PROCESAMIENTO ESTADISTICO COMPLETADO ===")
    print(f"Excel generado: {EXCEL_OUT.relative_to(REPO_ROOT)}")
    print(f"JSON generado:  {STATS_JSON_OUT.relative_to(REPO_ROOT)}")
    print(f"Defectos: {total_def} ({total_pts} pts) | IDDP-C (7 mod): {total_pts/7:.2f} | Unit 30 DEF: {unit_pts/7:.2f}")
    print(f"PEARSON-E2: r = {corr_stats['pearson_e2_r']:.4f} (p = {corr_stats['pearson_e2']['pearson_p_value']:.4f})")
    print(f"TR-IA-E2:   {tr_ia_data['tr_ia_e2_pct']:.2f}% ({tr_ia_data['rejected']}/{tr_ia_data['evaluated']})")
    print(f"JaCoCo BE:  {jacoco_total['lines_pct']:.2f}% ({jacoco_total['lines_covered']}/{jacoco_total['lines_total']}) | Unit: {jacoco_unit['lines_pct']:.2f}%")
    sem_counts = {}
    for m in metrics_catalog:
        sem_counts[m["semaforo"]] = sem_counts.get(m["semaforo"], 0) + 1
    print(f"KPIs (23):  {sem_counts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
