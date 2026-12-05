#!/usr/bin/env python3
"""Parser de métricas automáticas de Confiabilidad ISO/IEC 25010 para Sistema Kálamo.

Lee reportes XML de Maven Surefire (Ambientes A y B) y resultados JSON/cobertura de Jest
(Ambiente C), clasifica cada caso PU-01..PU-55 por capa arquitectónica y subcaracterística
de Confiabilidad ISO/IEC 25010, genera `sqa-metrics-summary.json`, imprime resumen Markdown
en consola y lo publica en `GITHUB_STEP_SUMMARY` cuando está disponible.

Usa exclusivamente la librería estándar de Python 3.
"""

from __future__ import annotations

import argparse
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


def parse_surefire(surefire_dir: str) -> List[Dict[str, Any]]:
    results: List[Dict[str, Any]] = []
    if not surefire_dir or not os.path.isdir(surefire_dir):
        return results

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

            match = PU_REGEX.search(method)
            if match:
                pu_id = match.group(1)
            else:
                pu_id = JAVA_METHOD_TO_PU.get((simple_class, method_clean), "")
            if not pu_id:
                continue

            duration_ms = round(float(tc.attrib.get("time", "0") or 0) * 1000.0, 2)
            failure_el = tc.find("failure")
            error_el = tc.find("error")
            skipped_el = tc.find("skipped")

            if error_el is not None:
                status = "ERROR"
                err_type = error_el.attrib.get("type", "")
                msg = error_el.attrib.get("message") or (error_el.text or "")
                message = clean_message(f"{err_type}: {msg}" if err_type else msg)
            elif failure_el is not None:
                status = "FAIL"
                msg = failure_el.attrib.get("message") or (failure_el.text or "")
                message = clean_message(msg)
            elif skipped_el is not None:
                status = "SKIPPED"
                message = clean_message(skipped_el.attrib.get("message", "Skipped"))
            else:
                status = "PASS"
                message = ""

            env_name = "Ambiente B" if "ControllerUnitTest" in simple_class else "Ambiente A"
            results.append(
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
    return results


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


def aggregate_group(cases: List[Dict[str, Any]], key: str, order: List[str]) -> Dict[str, Dict[str, Any]]:
    grouped: Dict[str, Dict[str, Any]] = {}
    for name in order:
        subset = [c for c in cases if c.get(key) == name]
        total = len(subset)
        passed = sum(1 for c in subset if c["status"] == "PASS")
        failed = sum(1 for c in subset if c["status"] == "FAIL")
        errors = sum(1 for c in subset if c["status"] == "ERROR")
        skipped = sum(1 for c in subset if c["status"] == "SKIPPED")
        defects = failed + errors
        grouped[name] = {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped,
            "confirmed_defects": defects,
            "pass_rate_pct": pct(passed, total),
            "defect_confirmation_rate_pct": pct(defects, total),
        }
    return grouped


def build_markdown(summary_data: Dict[str, Any]) -> str:
    meta = summary_data["metadata"]
    s = summary_data["summary"]
    lines: List[str] = [
        "## Métricas Automáticas SQA — Confiabilidad ISO/IEC 25010 (Sistema Kálamo)",
        "",
        f"- **Timestamp (UTC):** `{meta['timestamp_utc']}`",
        f"- **Rama:** `{meta['branch']}` | **Commit:** `{meta['commit_sha']}`",
        f"- **Marco Normativo:** {', '.join(meta['normative_framework'])}",
        "",
        "### Resumen General",
        "",
        "| Total | PASS | FAIL | ERROR | SKIPPED | Tasa Aprobación (%) | Defectos Confirmados (%) |",
        "| :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
        f"| **{s['total']}** | **{s['passed']}** | **{s['failed']}** | **{s['errors']}** | {s['skipped']} | **{s['pass_rate_pct']}%** | **{s['defect_confirmation_rate_pct']}%** |",
        "",
        "### Desglose por Capa Arquitectónica",
        "",
        "| Capa | Total | PASS | FAIL | ERROR | Aprobación (%) | Defectos (%) |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for layer, vals in summary_data["by_layer"].items():
        lines.append(
            f"| {layer} | {vals['total']} | {vals['passed']} | {vals['failed']} | {vals['errors']} | {vals['pass_rate_pct']}% | {vals['defect_confirmation_rate_pct']}% |"
        )

    lines.extend(
        [
            "",
            "### Desglose por Subcaracterística de Confiabilidad (ISO/IEC 25010)",
            "",
            "| Subcaracterística ISO/IEC 25010 | Total | PASS | FAIL | ERROR | Aprobación (%) | Defectos (%) |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        ]
    )
    for sub, vals in summary_data["by_iso25010_subcharacteristic"].items():
        lines.append(
            f"| {sub} | {vals['total']} | {vals['passed']} | {vals['failed']} | {vals['errors']} | {vals['pass_rate_pct']}% | {vals['defect_confirmation_rate_pct']}% |"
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
    parser = argparse.ArgumentParser(description="Genera métricas SQA ISO/IEC 25010 desde Surefire y Jest.")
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
        "--output",
        default="sqa-metrics-summary.json",
        help="Ruta del JSON consolidado de salida",
    )
    args = parser.parse_args()

    cases = parse_surefire(args.surefire_dir) + parse_jest(args.jest_results)
    cases.sort(key=lambda c: int(c["id"].split("-")[1]))

    total = len(cases)
    passed = sum(1 for c in cases if c["status"] == "PASS")
    failed = sum(1 for c in cases if c["status"] == "FAIL")
    errors = sum(1 for c in cases if c["status"] == "ERROR")
    skipped = sum(1 for c in cases if c["status"] == "SKIPPED")
    confirmed_defects_count = failed + errors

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
        for c in cases
        if c["status"] in ("FAIL", "ERROR")
    ]

    summary_data: Dict[str, Any] = {
        "metadata": {
            "timestamp_utc": timestamp_utc,
            "branch": branch,
            "commit_sha": commit_sha,
            "normative_framework": ["ISO/IEC 25010", "IEEE 730", "ISO/IEC/IEEE 29119"],
        },
        "summary": {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "skipped": skipped,
            "confirmed_defects": confirmed_defects_count,
            "pass_rate_pct": pct(passed, total),
            "defect_confirmation_rate_pct": pct(confirmed_defects_count, total),
        },
        "by_layer": aggregate_group(cases, "layer", LAYER_ORDER),
        "by_iso25010_subcharacteristic": aggregate_group(cases, "iso25010_subcharacteristic", SUBCHAR_ORDER),
        "frontend_coverage": parse_frontend_coverage(args.coverage_summary),
        "confirmed_defects": confirmed_defects,
        "cases": cases,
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
