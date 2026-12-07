#!/usr/bin/env python3
"""Parser de métricas automáticas de Confiabilidad ISO/IEC 25010 para Sistema Kálamo.

Lee reportes XML de Maven Surefire (Unitarias Ambientes A/B e Integración PostgreSQL),
resultados JSON/cobertura de Jest (Ambiente C), reportes CSV de JaCoCo (Unitario y Total)
y resultados JSON de Playwright E2E (Sistema PS-01..PS-10).

Genera `sqa-metrics-summary.json`, imprime resumen Markdown en consola y lo publica en
`GITHUB_STEP_SUMMARY` cuando está disponible.

Usa exclusivamente la librería estándar de Python 3.
"""

from __future__ import annotations

import argparse
import csv
import datetime
import glob
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple


# Mapeo determinista (ClaseSimple, metodo) -> ID PU-XX para reportes Surefire XML
JAVA_METHOD_TO_PU: Dict[Tuple[str, str], str] = {
    # PrestamoServiceImplTest (16)
    ("PrestamoServiceImplTest", "crearPrestamo_datosValidos_guardaPrestamo"): "PU-01",
    ("PrestamoServiceImplTest", "crearPrestamo_usuarioInexistente_lanzaExcepcion"): "PU-02",
    ("PrestamoServiceImplTest", "crearPrestamo_libroInexistente_lanzaExcepcion"): "PU-03",
    ("PrestamoServiceImplTest", "crearPrestamo_libroYaPrestado_esRechazado"): "PU-04",
    ("PrestamoServiceImplTest", "crearPrestamo_datosValidos_cambiaLibroAPrestado"): "PU-05",
    ("PrestamoServiceImplTest", "crearPrestamo_fechaFinAnteriorAInicio_lanzaFechaInvalida"): "PU-06",
    ("PrestamoServiceImplTest", "marcarComoDevuelto_prestamoActivo_quedaDevuelto"): "PU-07",
    ("PrestamoServiceImplTest", "marcarComoDevuelto_yaDevuelto_lanzaExcepcion"): "PU-08",
    ("PrestamoServiceImplTest", "marcarComoDevuelto_prestamoActivo_libroVuelveADisponible"): "PU-09",
    ("PrestamoServiceImplTest", "actualizarFechaDevolucion_fechaNoPosterior_lanzaFechaInvalida"): "PU-10",
    ("PrestamoServiceImplTest", "actualizarFechaDevolucion_prestamoDevuelto_lanzaExcepcion"): "PU-11",
    ("PrestamoServiceImplTest", "actualizarFechaDevolucion_fechaValida_actualizaAmbasFechas"): "PU-12",
    ("PrestamoServiceImplTest", "eliminarPrestamo_idInexistente_lanzaExcepcion"): "PU-13",
    ("PrestamoServiceImplTest", "crearPrestamo_libroEnMantenimiento_esRechazado"): "PU-36",
    ("PrestamoServiceImplTest", "fechasNulasIgualesOPasadas_lanzanExcepcionControladaDeDominio"): "PU-47",
    ("PrestamoServiceImplTest", "eliminarPrestamo_prestamoActivo_impideBorradoDestructivoOLiberaLibro"): "PU-53",
    # LibroServiceImplTest (10)
    ("LibroServiceImplTest", "saveLibro_autorYEditorialPorId_guardaLibro"): "PU-14",
    ("LibroServiceImplTest", "saveLibro_autorInexistente_lanzaExcepcion"): "PU-15",
    ("LibroServiceImplTest", "saveLibro_libroDuplicado_lanzaExcepcion"): "PU-16",
    ("LibroServiceImplTest", "saveLibro_editorialSoloPorNombre_guardaLibro"): "PU-17",
    ("LibroServiceImplTest", "updateLibro_idInexistente_lanzaExcepcion"): "PU-18",
    ("LibroServiceImplTest", "findLibroById_idInexistente_lanzaExcepcion"): "PU-19",
    ("LibroServiceImplTest", "deleteLibro_idInexistente_lanzaExcepcion"): "PU-20",
    ("LibroServiceImplTest", "updateLibro_editorialSoloPorNombre_guardaSinNpe"): "PU-37",
    ("LibroServiceImplTest", "updateLibro_tituloYAutorDuplicadosEnOtroId_lanzaExcepcion"): "PU-38",
    ("LibroServiceImplTest", "saveLibro_autorDuplicadoEnBd_manejaConflictoSinExponerExcepcionInfraestructura"): "PU-49",
    # UsuarioServiceImplTest (10)
    ("UsuarioServiceImplTest", "crearUsuario_datosValidos_guardaUsuario"): "PU-21",
    ("UsuarioServiceImplTest", "crearUsuario_correoRegistrado_lanzaExcepcion"): "PU-22",
    ("UsuarioServiceImplTest", "crearUsuario_passwordSinNumero_lanzaExcepcion"): "PU-23",
    ("UsuarioServiceImplTest", "crearUsuario_menorDeEdad_lanzaExcepcion"): "PU-24",
    ("UsuarioServiceImplTest", "crearUsuario_cumple18Hoy_esAceptado"): "PU-25",
    ("UsuarioServiceImplTest", "crearUsuario_datosFaltantes_lanzaExcepcion"): "PU-26",
    ("UsuarioServiceImplTest", "crearUsuario_rolInvalido_lanzaExcepcion"): "PU-27",
    ("UsuarioServiceImplTest", "eliminarUsuario_conPrestamosPendientes_lanzaExcepcion"): "PU-28",
    ("UsuarioServiceImplTest", "eliminarUsuario_sinPrestamos_haceBajaLogica"): "PU-29",
    ("UsuarioServiceImplTest", "findById_idInexistente_lanzaExcepcion"): "PU-30",
    # AutorServiceImplTest (4)
    ("AutorServiceImplTest", "crearAutor_nombreDuplicado_lanzaExcepcion"): "PU-31",
    ("AutorServiceImplTest", "actualizarAutor_nombreDeOtroAutor_lanzaExcepcion"): "PU-32",
    ("AutorServiceImplTest", "findById_idInexistente_lanzaExcepcion"): "PU-33",
    ("AutorServiceImplTest", "actualizarYEliminarAutor_idInexistente_lanzanAutorNotFoundException"): "PU-48",
    # EditorialServiceImplTest (2)
    ("EditorialServiceImplTest", "updateEditorial_soloNombre_conservaPais"): "PU-34",
    ("EditorialServiceImplTest", "updateEditorial_idInexistente_lanzaEditorialNotFound"): "PU-35",
    # DtoBeanValidationUnitTest (2)
    ("DtoBeanValidationUnitTest", "beanValidation_autorYLibroFechasYAniosInvalidos_generaViolaciones"): "PU-39",
    ("DtoBeanValidationUnitTest", "beanValidation_usuarioEmailSinArroba_generaViolacion"): "PU-40",
    # Web Slice Controllers (6)
    ("UsuarioControllerUnitTest", "loginUsuario_usuarioInactivo_rechazaCon401O403"): "PU-41",
    ("UsuarioControllerUnitTest", "listarYObtenerUsuario_noExponePasswordNiMutaEntidad"): "PU-42",
    ("DashboardControllerUnitTest", "dashboard_sinAuthentication_noLanzaNpeYResponde302O401"): "PU-45",
    ("LibroControllerUnitTest", "listarLibros_conParametrosPaginacion_retornaPaginaAcotada"): "PU-46",
    ("GlobalExceptionHandlerControllerUnitTest", "globalExceptionHandler_traduceExcepcionesConContratoJsonUnico"): "PU-50",
    ("EditorialYPrestamoControllerUnitTest", "postEditorialConIdYPostPrestamoVacio_protegenIntegridadYValidanEntrada"): "PU-51",
}

LAYER_ORDER = [
    "Servicios",
    "Entidades/DTOs",
    "Controladores/Advice",
    "Frontend React",
]

SUBCHAR_ORDER = [
    "Madurez / Ausencia de fallos",
    "Disponibilidad",
    "Tolerancia a fallos",
    "Recuperabilidad",
]

SUBCHAR_MAP: Dict[str, str] = {}
for _n in [1, 4, 5, 7, 14, 16, 17, 21, 22, 23, 24, 25, 26, 27, 30, 31, 32, 34, 35, 36, 37, 38, 39, 40, 41, 42]:
    SUBCHAR_MAP[f"PU-{_n:02d}"] = "Madurez / Ausencia de fallos"
for _n in [43, 44, 45, 46]:
    SUBCHAR_MAP[f"PU-{_n:02d}"] = "Disponibilidad"
for _n in [2, 3, 6, 8, 10, 11, 13, 15, 18, 19, 20, 28, 33, 47, 48, 49, 50, 51, 52]:
    SUBCHAR_MAP[f"PU-{_n:02d}"] = "Tolerancia a fallos"
for _n in [9, 12, 29, 53, 54, 55]:
    SUBCHAR_MAP[f"PU-{_n:02d}"] = "Recuperabilidad"

PI_SUBCHAR_MAP: Dict[str, str] = {
    "PI-01": "Madurez / Ausencia de fallos",
    "PI-02": "Madurez / Ausencia de fallos",
    "PI-03": "Tolerancia a fallos",
    "PI-04": "Madurez / Ausencia de fallos",
    "PI-05": "Recuperabilidad",
    "PI-06": "Tolerancia a fallos",
    "PI-07": "Madurez / Ausencia de fallos",
    "PI-08": "Tolerancia a fallos",
    "PI-09": "Tolerancia a fallos",
    "PI-10": "Madurez / Ausencia de fallos",
    "PI-11": "Tolerancia a fallos",
    "PI-12": "Tolerancia a fallos",
    "PI-13": "Tolerancia a fallos",
    "PI-14": "Madurez / Ausencia de fallos",
    "PI-15": "Madurez / Ausencia de fallos",
    "PI-16": "Madurez / Ausencia de fallos",
    "PI-17": "Madurez / Ausencia de fallos",
    "PI-18": "Madurez / Ausencia de fallos",
    "PI-19": "Tolerancia a fallos",
    "PI-20": "Disponibilidad",
}

PS_SUBCHAR_MAP: Dict[str, str] = {
    "PS-01": "Madurez / Ausencia de fallos",
    "PS-02": "Tolerancia a fallos",
    "PS-03": "Madurez / Ausencia de fallos",
    "PS-04": "Madurez / Ausencia de fallos",
    "PS-05": "Madurez / Ausencia de fallos",
    "PS-06": "Recuperabilidad",
    "PS-07": "Tolerancia a fallos",
    "PS-08": "Disponibilidad",
    "PS-09": "Tolerancia a fallos",
    "PS-10": "Recuperabilidad",
}

LAYER_MAP: Dict[str, str] = {}
for _n in list(range(1, 39)) + [47, 48, 49, 53]:
    LAYER_MAP[f"PU-{_n:02d}"] = "Servicios"
for _n in [39, 40]:
    LAYER_MAP[f"PU-{_n:02d}"] = "Entidades/DTOs"
for _n in [41, 42, 45, 46, 50, 51]:
    LAYER_MAP[f"PU-{_n:02d}"] = "Controladores/Advice"
for _n in [43, 44, 52, 54, 55]:
    LAYER_MAP[f"PU-{_n:02d}"] = "Frontend React"

PU_REGEX = re.compile(r"\b(PU-\d{2})\b")
PI_REGEX = re.compile(r"\bpi(\d{2})_", re.IGNORECASE)
PS_REGEX = re.compile(r"\b(PS-\d{2})\b")


def get_git_info() -> Tuple[str, str]:
    branch = os.environ.get("GITHUB_REF_NAME", "").strip()
    commit = os.environ.get("GITHUB_SHA", "").strip()
    if not branch:
        try:
            branch = subprocess.check_output(
                ["git", "rev-parse", "--abbrev-ref", "HEAD"],
                stderr=subprocess.DEVNULL,
                text=True,
            ).strip()
        except Exception:
            branch = "unknown"
    if not commit:
        try:
            commit = subprocess.check_output(
                ["git", "rev-parse", "HEAD"],
                stderr=subprocess.DEVNULL,
                text=True,
            ).strip()
        except Exception:
            commit = "unknown"
    return branch, commit


def pct(part: int, total: int) -> float:
    return round((part / total) * 100.0, 2) if total > 0 else 0.0


def clean_message(text: Optional[str], max_len: int = 500) -> str:
    if not text:
        return ""
    compact = re.sub(r"\s+", " ", text).strip()
    if len(compact) > max_len:
        return compact[: max_len - 3] + "..."
    return compact


def _extract_tc_status(tc: ET.Element) -> Tuple[str, str]:
    failure_el = tc.find("failure")
    error_el = tc.find("error")
    skipped_el = tc.find("skipped")

    if error_el is not None:
        err_type = error_el.attrib.get("type", "")
        msg = error_el.attrib.get("message") or (error_el.text or "")
        return "ERROR", clean_message(f"{err_type}: {msg}" if err_type else msg)
    if failure_el is not None:
        msg = failure_el.attrib.get("message") or (failure_el.text or "")
        return "FAIL", clean_message(msg)
    if skipped_el is not None:
        return "SKIPPED", clean_message(skipped_el.attrib.get("message", "Skipped"))
    return "PASS", ""


def parse_surefire(surefire_dir: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    unit_results: List[Dict[str, Any]] = []
    integration_results: List[Dict[str, Any]] = []
    if not surefire_dir or not os.path.isdir(surefire_dir):
        return unit_results, integration_results

    pattern = os.path.join(surefire_dir, "TEST-*.xml")
    for xml_path in sorted(glob.glob(pattern)):
        basename = os.path.basename(xml_path)
        if "BackendApplicationTests" in basename:
            continue

        tree = ET.parse(xml_path)
        root = tree.getroot()
        for tc in root.findall("testcase"):
            classname = tc.attrib.get("classname", "")
            simple_class = classname.rsplit(".", 1)[-1]
            method = tc.attrib.get("name", "")
            method_clean = method.split("(")[0].strip()
            duration_ms = round(float(tc.attrib.get("time", "0") or 0) * 1000.0, 2)
            status, message = _extract_tc_status(tc)

            pi_match = PI_REGEX.search(method_clean)
            if "IntegrationTest" in simple_class and pi_match:
                pi_id = f"PI-{int(pi_match.group(1)):02d}"
                integration_results.append(
                    {
                        "id": pi_id,
                        "environment": "Integración PostgreSQL 16",
                        "suite": simple_class,
                        "test_name": method_clean,
                        "layer": "Integración API + BD",
                        "iso25010_subcharacteristic": PI_SUBCHAR_MAP.get(pi_id, "Madurez / Ausencia de fallos"),
                        "status": status,
                        "duration_ms": duration_ms,
                        "failure_message": message,
                    }
                )
                continue

            match = PU_REGEX.search(method)
            if match:
                pu_id = match.group(1)
            else:
                pu_id = JAVA_METHOD_TO_PU.get((simple_class, method_clean), "")
            if not pu_id:
                continue

            env_name = "Ambiente B" if "ControllerUnitTest" in simple_class else "Ambiente A"
            unit_results.append(
                {
                    "id": pu_id,
                    "environment": env_name,
                    "suite": simple_class,
                    "test_name": method_clean,
                    "layer": LAYER_MAP.get(pu_id, "Servicios"),
                    "iso25010_subcharacteristic": SUBCHAR_MAP.get(pu_id, "Madurez / Ausencia de fallos"),
                    "status": status,
                    "duration_ms": duration_ms,
                    "failure_message": message,
                }
            )
    return unit_results, integration_results


def parse_jest(jest_results_path: str) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    if not jest_results_path or not os.path.isfile(jest_results_path):
        return results

    with open(jest_results_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    for suite in data.get("testResults", []):
        suite_name = os.path.basename(suite.get("name", "confiabilidad.test.js"))
        for assertion in suite.get("assertionResults", []):
            title = assertion.get("title", "") or assertion.get("fullName", "")
            match = PU_REGEX.search(title)
            if not match:
                continue
            pu_id = match.group(1)

            raw_status = (assertion.get("status") or "").lower()
            if raw_status == "passed":
                status = "PASS"
            elif raw_status == "failed":
                status = "FAIL"
            elif raw_status in ("pending", "skipped", "todo", "disabled"):
                status = "SKIPPED"
            else:
                status = "ERROR"

            duration_ms = round(float(assertion.get("duration") or 0.0), 2)
            failure_msgs = assertion.get("failureMessages") or []
            message = clean_message(" | ".join(failure_msgs)) if failure_msgs else ""

            results.append(
                {
                    "id": pu_id,
                    "environment": "Ambiente C",
                    "suite": suite_name,
                    "test_name": title,
                    "layer": LAYER_MAP.get(pu_id, "Frontend React"),
                    "iso25010_subcharacteristic": SUBCHAR_MAP.get(pu_id, "Disponibilidad"),
                    "status": status,
                    "duration_ms": duration_ms,
                    "failure_message": message,
                }
            )
    return results


def parse_playwright_e2e(e2e_results_path: str) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    if not e2e_results_path or not os.path.isfile(e2e_results_path):
        return results

    with open(e2e_results_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)

    def walk_suites(suites: List[Dict[str, Any]]) -> None:
        for suite in suites:
            for spec in suite.get("specs", []):
                title = spec.get("title", "")
                match = PS_REGEX.search(title)
                if not match:
                    continue
                ps_id = match.group(1)
                test_entry = (spec.get("tests") or [{}])[0]
                res_entry = (test_entry.get("results") or [{}])[0]
                raw_status = (res_entry.get("status") or ("passed" if spec.get("ok") else "failed")).lower()
                if raw_status == "passed":
                    status = "PASS"
                elif raw_status in ("skipped", "interrupted"):
                    status = "SKIPPED"
                elif raw_status in ("timedout", "failed"):
                    status = "FAIL"
                else:
                    status = "ERROR"

                duration_ms = round(float(res_entry.get("duration") or 0.0), 2)
                err_obj = res_entry.get("error") or {}
                err_msg = err_obj.get("message") or ""
                results.append(
                    {
                        "id": ps_id,
                        "environment": "Sistema E2E (Chrome + React + Spring + PG16)",
                        "suite": os.path.basename(spec.get("file", "kalamo.e2e.spec.js")),
                        "test_name": title,
                        "layer": "Sistema E2E",
                        "iso25010_subcharacteristic": PS_SUBCHAR_MAP.get(ps_id, "Madurez / Ausencia de fallos"),
                        "status": status,
                        "duration_ms": duration_ms,
                        "failure_message": clean_message(err_msg),
                    }
                )
            walk_suites(suite.get("suites", []))

    walk_suites(data.get("suites", []))
    results.sort(key=lambda c: int(c["id"].split("-")[1]))
    return results


def parse_frontend_coverage(coverage_summary_path: str) -> Optional[Dict[str, Any]]:
    if not coverage_summary_path or not os.path.isfile(coverage_summary_path):
        return None
    with open(coverage_summary_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    total = data.get("total")
    if not isinstance(total, dict):
        return None
    out: Dict[str, Any] = {}
    for key in ("statements", "branches", "functions", "lines"):
        metric = total.get(key) or {}
        out[key] = {
            "total": metric.get("total", 0),
            "covered": metric.get("covered", 0),
            "pct": metric.get("pct", 0.0),
        }
    return out


def parse_jacoco_csv(csv_path: str) -> Optional[Dict[str, Any]]:
    if not csv_path or not os.path.isfile(csv_path):
        return None

    totals = {
        "instructions_missed": 0,
        "instructions_covered": 0,
        "branches_missed": 0,
        "branches_covered": 0,
        "lines_missed": 0,
        "lines_covered": 0,
        "methods_missed": 0,
        "methods_covered": 0,
        "classes": 0,
    }
    packages: Dict[str, Dict[str, int]] = {}

    with open(csv_path, "r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            pkg = row.get("PACKAGE", "").strip()
            im = int(row.get("INSTRUCTION_MISSED", 0) or 0)
            ic = int(row.get("INSTRUCTION_COVERED", 0) or 0)
            bm = int(row.get("BRANCH_MISSED", 0) or 0)
            bc = int(row.get("BRANCH_COVERED", 0) or 0)
            lm = int(row.get("LINE_MISSED", 0) or 0)
            lc = int(row.get("LINE_COVERED", 0) or 0)
            mm = int(row.get("METHOD_MISSED", 0) or 0)
            mc = int(row.get("METHOD_COVERED", 0) or 0)

            totals["instructions_missed"] += im
            totals["instructions_covered"] += ic
            totals["branches_missed"] += bm
            totals["branches_covered"] += bc
            totals["lines_missed"] += lm
            totals["lines_covered"] += lc
            totals["methods_missed"] += mm
            totals["methods_covered"] += mc
            totals["classes"] += 1

            p = packages.setdefault(
                pkg,
                {"lines_covered": 0, "lines_missed": 0, "branches_covered": 0, "branches_missed": 0, "classes": 0},
            )
            p["lines_covered"] += lc
            p["lines_missed"] += lm
            p["branches_covered"] += bc
            p["branches_missed"] += bm
            p["classes"] += 1

    lines_total = totals["lines_covered"] + totals["lines_missed"]
    branches_total = totals["branches_covered"] + totals["branches_missed"]
    instr_total = totals["instructions_covered"] + totals["instructions_missed"]
    methods_total = totals["methods_covered"] + totals["methods_missed"]

    pkg_list = []
    for pkg_name in sorted(packages.keys()):
        p = packages[pkg_name]
        lt = p["lines_covered"] + p["lines_missed"]
        bt = p["branches_covered"] + p["branches_missed"]
        pkg_list.append(
            {
                "package": pkg_name,
                "classes": p["classes"],
                "lines_covered": p["lines_covered"],
                "lines_total": lt,
                "lines_pct": pct(p["lines_covered"], lt),
                "branches_covered": p["branches_covered"],
                "branches_total": bt,
                "branches_pct": pct(p["branches_covered"], bt) if bt > 0 else None,
            }
        )

    return {
        "classes": totals["classes"],
        "lines_covered": totals["lines_covered"],
        "lines_total": lines_total,
        "lines_pct": pct(totals["lines_covered"], lines_total),
        "branches_covered": totals["branches_covered"],
        "branches_total": branches_total,
        "branches_pct": pct(totals["branches_covered"], branches_total),
        "instructions_covered": totals["instructions_covered"],
        "instructions_total": instr_total,
        "instructions_pct": pct(totals["instructions_covered"], instr_total),
        "methods_covered": totals["methods_covered"],
        "methods_total": methods_total,
        "methods_pct": pct(totals["methods_covered"], methods_total),
        "by_package": pkg_list,
    }


def summarize_cases(cases: List[Dict[str, Any]]) -> Dict[str, Any]:
    total = len(cases)
    passed = sum(1 for c in cases if c["status"] == "PASS")
    failed = sum(1 for c in cases if c["status"] == "FAIL")
    errors = sum(1 for c in cases if c["status"] == "ERROR")
    skipped = sum(1 for c in cases if c["status"] == "SKIPPED")
    defects = failed + errors
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "errors": errors,
        "skipped": skipped,
        "confirmed_defects": defects,
        "pass_rate_pct": pct(passed, total),
        "defect_confirmation_rate_pct": pct(defects, total),
    }


def aggregate_group(cases: List[Dict[str, Any]], key: str, order: List[str]) -> Dict[str, Dict[str, Any]]:
    grouped: Dict[str, Dict[str, Any]] = {}
    for name in order:
        subset = [c for c in cases if c.get(key) == name]
        grouped[name] = summarize_cases(subset)
    return grouped


def build_markdown(summary_data: Dict[str, Any]) -> str:
    meta = summary_data["metadata"]
    s = summary_data["summary"]
    dyn = summary_data.get("dynamic_summary", {})
    lines: List[str] = [
        "## Métricas Automáticas SQA — Confiabilidad ISO/IEC 25010 (Sistema Kálamo)",
        "",
        f"- **Timestamp (UTC):** `{meta['timestamp_utc']}`",
        f"- **Rama:** `{meta['branch']}` | **Commit:** `{meta['commit_sha']}`",
        f"- **Marco Normativo:** {', '.join(meta['normative_framework'])}",
        "",
        "### Consolidado Dinámico por Nivel (ISO/IEC/IEEE 29119)",
        "",
        "| Nivel | Total | PASS | FAIL | ERROR | SKIPPED | Tasa Aprobación (%) | Tasa Fallo (%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        f"| **Pruebas Unitarias (PU-01..55)** | {s['total']} | {s['passed']} | {s['failed']} | {s['errors']} | {s['skipped']} | **{s['pass_rate_pct']}%** | {s['defect_confirmation_rate_pct']}% |",
    ]

    int_s = summary_data.get("integration_summary") or {}
    if int_s.get("total", 0) > 0:
        lines.append(
            f"| **Pruebas de Integración (PI-01..20)** | {int_s['total']} | {int_s['passed']} | {int_s['failed']} | {int_s['errors']} | {int_s['skipped']} | **{int_s['pass_rate_pct']}%** | {int_s['defect_confirmation_rate_pct']}% |"
        )
    e2e_s = summary_data.get("system_e2e_summary") or {}
    if e2e_s.get("total", 0) > 0:
        lines.append(
            f"| **Pruebas de Sistema E2E (PS-01..10)** | {e2e_s['total']} | {e2e_s['passed']} | {e2e_s['failed']} | {e2e_s['errors']} | {e2e_s['skipped']} | **{e2e_s['pass_rate_pct']}%** | {e2e_s['defect_confirmation_rate_pct']}% |"
        )
    if dyn.get("total", 0) > 0:
        lines.append(
            f"| **TOTAL FASE DINÁMICA** | **{dyn['total']}** | **{dyn['passed']}** | **{dyn['failed']}** | **{dyn['errors']}** | {dyn['skipped']} | **{dyn['pass_rate_pct']}%** | **{dyn['defect_confirmation_rate_pct']}%** |"
        )

    lines.extend(
        [
            "",
            "### Desglose Unitario por Capa Arquitectónica",
            "",
            "| Capa | Total | PASS | FAIL | ERROR | Aprobación (%) | Defectos (%) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for layer, vals in summary_data["by_layer"].items():
        lines.append(
            f"| {layer} | {vals['total']} | {vals['passed']} | {vals['failed']} | {vals['errors']} | {vals['pass_rate_pct']}% | {vals['defect_confirmation_rate_pct']}% |"
        )

    lines.extend(
        [
            "",
            "### Desglose Unitario por Subcaracterística de Confiabilidad (ISO/IEC 25010)",
            "",
            "| Subcaracterística ISO/IEC 25010 | Total | PASS | FAIL | ERROR | Aprobación (%) | Defectos (%) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for sub, vals in summary_data["by_iso25010_subcharacteristic"].items():
        lines.append(
            f"| {sub} | {vals['total']} | {vals['passed']} | {vals['failed']} | {vals['errors']} | {vals['pass_rate_pct']}% | {vals['defect_confirmation_rate_pct']}% |"
        )

    be_cov = summary_data.get("backend_coverage") or {}
    if be_cov:
        lines.extend(["", "### Cobertura Backend JaCoCo (`CCLC-BACKEND`)"])
        if be_cov.get("unit"):
            u = be_cov["unit"]
            lines.append(
                f"- **Solo Unitarias:** `{u['lines_pct']}%` líneas (`{u['lines_covered']}/{u['lines_total']}`), `{u['branches_pct']}%` ramas (`{u['branches_covered']}/{u['branches_total']}`)"
            )
        if be_cov.get("total"):
            t = be_cov["total"]
            lines.append(
                f"- **Unitarias + Integración:** `{t['lines_pct']}%` líneas (`{t['lines_covered']}/{t['lines_total']}`), `{t['branches_pct']}%` ramas (`{t['branches_covered']}/{t['branches_total']}`)"
            )

    cov = summary_data.get("frontend_coverage")
    if cov:
        lines.extend(
            [
                "",
                "### Cobertura Frontend (Jest)",
                "",
                f"- **Statements:** `{cov['statements']['pct']}%` ({cov['statements']['covered']}/{cov['statements']['total']})",
                f"- **Branches:** `{cov['branches']['pct']}%` ({cov['branches']['covered']}/{cov['branches']['total']})",
                f"- **Functions:** `{cov['functions']['pct']}%` ({cov['functions']['covered']}/{cov['functions']['total']})",
                f"- **Lines:** `{cov['lines']['pct']}%` ({cov['lines']['covered']}/{cov['lines']['total']})",
            ]
        )

    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Genera métricas SQA ISO/IEC 25010 desde Surefire, JaCoCo, Jest y Playwright.")
    parser.add_argument(
        "--surefire-dir",
        default=os.environ.get("SQA_SUREFIRE_DIR", os.path.join("backend", "target", "surefire-reports")),
        help="Directorio de reportes XML de Maven Surefire",
    )
    parser.add_argument(
        "--jest-results",
        default=os.environ.get("SQA_JEST_RESULTS", os.path.join("frontend", "coverage", "jest-results.json")),
        help="Ruta al archivo JSON generado por Jest (--json --outputFile)",
    )
    parser.add_argument(
        "--coverage-summary",
        default=os.environ.get("SQA_COVERAGE_SUMMARY", os.path.join("frontend", "coverage", "coverage-summary.json")),
        help="Ruta al archivo coverage-summary.json generado por Jest",
    )
    parser.add_argument(
        "--jacoco-unit-csv",
        default=os.environ.get("SQA_JACOCO_UNIT_CSV", ""),
        help="Ruta opcional al jacoco.csv de pruebas unitarias backend",
    )
    parser.add_argument(
        "--jacoco-total-csv",
        default=os.environ.get("SQA_JACOCO_TOTAL_CSV", ""),
        help="Ruta opcional al jacoco.csv consolidado (unitarias + integración) backend",
    )
    parser.add_argument(
        "--e2e-results",
        default=os.environ.get("SQA_E2E_RESULTS", ""),
        help="Ruta opcional a e2e-results.json de Playwright",
    )
    parser.add_argument(
        "--output",
        default="sqa-metrics-summary.json",
        help="Ruta del JSON consolidado de salida",
    )
    args = parser.parse_args()

    backend_unit, integration_cases = parse_surefire(args.surefire_dir)
    unit_cases = backend_unit + parse_jest(args.jest_results)
    unit_cases.sort(key=lambda c: int(c["id"].split("-")[1]))
    integration_cases.sort(key=lambda c: int(c["id"].split("-")[1]))
    e2e_cases = parse_playwright_e2e(args.e2e_results)

    unit_summary = summarize_cases(unit_cases)
    int_summary = summarize_cases(integration_cases)
    e2e_summary = summarize_cases(e2e_cases)
    all_dynamic = unit_cases + integration_cases + e2e_cases
    dyn_summary = summarize_cases(all_dynamic)

    branch, commit_sha = get_git_info()
    timestamp_utc = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    confirmed_defects = [
        {
            "id": c["id"],
            "environment": c["environment"],
            "layer": c["layer"],
            "iso25010_subcharacteristic": c["iso25010_subcharacteristic"],
            "suite": c["suite"],
            "test_name": c["test_name"],
            "status": c["status"],
            "duration_ms": c["duration_ms"],
            "message": c["failure_message"],
        }
        for c in unit_cases
        if c["status"] in ("FAIL", "ERROR")
    ]

    backend_coverage: Dict[str, Any] = {}
    jacoco_unit = parse_jacoco_csv(args.jacoco_unit_csv)
    jacoco_total = parse_jacoco_csv(args.jacoco_total_csv)
    if jacoco_unit:
        backend_coverage["unit"] = jacoco_unit
    if jacoco_total:
        backend_coverage["total"] = jacoco_total

    summary_data: Dict[str, Any] = {
        "metadata": {
            "timestamp_utc": timestamp_utc,
            "branch": branch,
            "commit_sha": commit_sha,
            "normative_framework": ["ISO/IEC 25010", "IEEE 730", "ISO/IEC/IEEE 29119", "ISO/IEC/IEEE 15289"],
        },
        "summary": unit_summary,
        "integration_summary": int_summary,
        "system_e2e_summary": e2e_summary,
        "dynamic_summary": dyn_summary,
        "by_layer": aggregate_group(unit_cases, "layer", LAYER_ORDER),
        "by_iso25010_subcharacteristic": aggregate_group(unit_cases, "iso25010_subcharacteristic", SUBCHAR_ORDER),
        "dynamic_by_iso25010_subcharacteristic": aggregate_group(all_dynamic, "iso25010_subcharacteristic", SUBCHAR_ORDER),
        "backend_coverage": backend_coverage or None,
        "frontend_coverage": parse_frontend_coverage(args.coverage_summary),
        "confirmed_defects": confirmed_defects,
        "cases": unit_cases,
        "integration_cases": integration_cases,
        "system_e2e_cases": e2e_cases,
    }

    with open(args.output, "w", encoding="utf-8") as fh:
        json.dump(summary_data, fh, indent=2, ensure_ascii=False)

    markdown = build_markdown(summary_data)
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    print(markdown)

    step_summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if step_summary:
        with open(step_summary, "a", encoding="utf-8") as fh:
            fh.write(markdown + "\n")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
