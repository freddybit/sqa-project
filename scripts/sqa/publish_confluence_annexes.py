#!/usr/bin/env python3
"""Publicador Idempotente de Anexos SQA en Confluence (Anexos D, E, F y Raíz PACS 3670018).

Utiliza la API REST oficial de Confluence Cloud con validación estricta de XML/XHTML
antes de cada envío y carga automática de adjuntos PNG para gráficos y diagramas UML.
Requiere `ATLASSIAN_API_TOKEN` en el entorno y nunca imprime credenciales.
"""

from __future__ import annotations

import base64
import html
import json
import mimetypes
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


REPO_ROOT = Path(__file__).resolve().parent.parent.parent
STATS_JSON = REPO_ROOT / "entregables_metricas" / "resumen_estadistico_2026-12-05.json"
CHARTS_DIR = REPO_ROOT / "entregables_metricas" / "graficos"
DIAGRAMS_DIR = REPO_ROOT / "docs" / "sqa" / "diagramas"

CONFLUENCE_BASE = "https://freddyfernandezat.atlassian.net/wiki"
API_BASE = f"{CONFLUENCE_BASE}/rest/api/content"
SPACE_KEY = "SCRUM"

PAGE_PACS_ROOT = "3670018"
PAGE_ANEXO_A = "3702785"
PAGE_ANEXO_B = "3735553"
PAGE_ANEXO_C = "3768321"
PAGE_ANEXO_D = "3801089"
PAGE_ANEXO_E = "3833857"
TITLE_ANEXO_F = "Anexo F: Arquitectura UML del Ecosistema Tecnológico y Autoevaluación (ISO/IEC 25010 + IA)"

GITHUB_BLOB = "https://github.com/freddybit/sqa-project/blob/main"
PAGES_URL = "https://freddybit.github.io/sqa-project/"
JIRA_URL = "https://freddyfernandezat.atlassian.net/jira/software/projects/SCRUM/boards/1"


class ConfluenceClient:
    def __init__(self, email: str, token: str) -> None:
        raw = base64.b64encode(f"{email}:{token}".encode("utf-8")).decode("ascii")
        self.auth_header = f"Basic {raw}"

    def _request(self, method: str, url: str, data: Optional[bytes] = None, headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        hdrs = {
            "Authorization": self.auth_header,
            "Accept": "application/json",
        }
        if headers:
            hdrs.update(headers)
        req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw_resp = resp.read().decode("utf-8")
                return json.loads(raw_resp) if raw_resp else {}
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {exc.code} en {method} {url}: {err_body[:600]}") from exc

    def get_page(self, page_id: str) -> Dict[str, Any]:
        return self._request("GET", f"{API_BASE}/{page_id}?expand=version,space")

    def find_child_by_title(self, parent_id: str, title: str) -> Optional[Dict[str, Any]]:
        res = self._request("GET", f"{API_BASE}/{parent_id}/child/page?limit=50&expand=version")
        for item in res.get("results", []):
            if item.get("title") == title:
                return item
        return None

    @staticmethod
    def validate_storage_xhtml(xhtml_body: str, label: str) -> None:
        wrapped = (
            '<root xmlns:ac="http://atlassian.com/ac" '
            'xmlns:ri="http://atlassian.com/ri">'
            f"{xhtml_body}</root>"
        )
        try:
            ET.fromstring(wrapped)
        except ET.ParseError as exc:
            raise ValueError(f"XHTML inválido en {label}: {exc}") from exc

    def update_page(self, page_id: str, title: str, xhtml_body: str, message: str = "Actualización SQA") -> Dict[str, Any]:
        self.validate_storage_xhtml(xhtml_body, title)
        current = self.get_page(page_id)
        ver = int(current["version"]["number"]) + 1
        payload = {
            "id": page_id,
            "type": "page",
            "title": title,
            "space": {"key": current["space"]["key"]},
            "version": {"number": ver, "message": message},
            "body": {"storage": {"value": xhtml_body, "representation": "storage"}},
        }
        return self._request(
            "PUT",
            f"{API_BASE}/{page_id}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )

    def create_or_update_child(self, parent_id: str, title: str, xhtml_body: str, message: str = "Publicación SQA") -> Dict[str, Any]:
        self.validate_storage_xhtml(xhtml_body, title)
        existing = self.find_child_by_title(parent_id, title)
        if existing:
            return self.update_page(existing["id"], title, xhtml_body, message=message)
        payload = {
            "type": "page",
            "title": title,
            "ancestors": [{"id": parent_id}],
            "space": {"key": SPACE_KEY},
            "body": {"storage": {"value": xhtml_body, "representation": "storage"}},
        }
        return self._request(
            "POST",
            API_BASE,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )

    def upload_attachment(self, page_id: str, file_path: Path) -> None:
        filename = file_path.name
        existing_att_id: Optional[str] = None
        atts = self._request("GET", f"{API_BASE}/{page_id}/child/attachment?filename={urllib.parse.quote(filename)}")
        for item in atts.get("results", []):
            if item.get("title") == filename:
                existing_att_id = item["id"]
                break

        boundary = f"----SQAFormBoundary{uuid.uuid4().hex}"
        ctype = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        file_bytes = file_path.read_bytes()
        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
            f"Content-Type: {ctype}\r\n\r\n"
        ).encode("utf-8") + file_bytes + f"\r\n--{boundary}--\r\n".encode("utf-8")

        url = (
            f"{API_BASE}/{page_id}/child/attachment/{existing_att_id}/data"
            if existing_att_id
            else f"{API_BASE}/{page_id}/child/attachment"
        )
        self._request(
            "POST",
            url,
            data=body,
            headers={
                "Content-Type": f"multipart/form-data; boundary={boundary}",
                "X-Atlassian-Token": "nocheck",
            },
        )


def e(val: Any) -> str:
    return html.escape(str(val), quote=True)


def info_macro(inner_html: str, macro_type: str = "info") -> str:
    return (
        f'<ac:structured-macro ac:name="{macro_type}" ac:schema-version="1">'
        f"<ac:rich-text-body>{inner_html}</ac:rich-text-body>"
        f"</ac:structured-macro>"
    )


def img_macro(filename: str, width: int = 860) -> str:
    return (
        f'<p><ac:image ac:width="{width}">'
        f'<ri:attachment ri:filename="{e(filename)}" />'
        f"</ac:image></p>"
    )


def build_anexo_d_html(stats: Dict[str, Any]) -> str:
    dyn = stats["dynamic_phase"]
    cov = stats["coverage"]
    be_tot = cov["backend_jacoco_total"]
    be_unit = cov["backend_jacoco_unit"]
    fe = cov["frontend_jest"]

    pi_rows = [
        ("PI-01", "PrestamoIntegrationTest.pi01_crearPrestamoValido_persisteEnBdReal", "Madurez", "PASS", "0.268s", "201 Created; persistencia real en prestamos con devuelto=false.", "—"),
        ("PI-02", "PrestamoIntegrationTest.pi02_doblePrestamoMismoLibro_debeCambiarEstadoYRechazarSegundo", "Madurez", "FAIL", "0.142s", "Libro quedó DISPONIBLE; 2do préstamo respondió 201 CREATED.", "DEF-01, DEF-02"),
        ("PI-03", "PrestamoIntegrationTest.pi03_crearPrestamoFechasInvertidas_debeResponder400SinPersistir", "Tolerancia a fallos", "FAIL", "0.141s", "Respondió 201 CREATED y persistió fechaFin < fechaInicio.", "DEF-03"),
        ("PI-04", "PrestamoIntegrationTest.pi04_devolverPrestamoYReintento_responde200Luego409", "Madurez / Tolerancia", "PASS", "0.163s", "1ra devolución 200 OK; reintento 409 Conflict.", "—"),
        ("PI-05", "PrestamoIntegrationTest.pi05_devolverPrestamo_debeRestaurarLibroADisponibleEnBd", "Recuperabilidad", "FAIL", "0.119s", "libros.estado permaneció PRESTADO tras devolución.", "DEF-04"),
        ("PI-06", "PrestamoIntegrationTest.pi06_transaccionalidadYEliminarPrestamoActivo_debeProtegerEstadoLibro", "Tolerancia / Recup.", "FAIL", "0.170s", "Sin @Transactional; DELETE devolvió 204 dejando libro PRESTADO.", "DEF-28"),
        ("PI-07", "LibroAutorEditorialIntegrationTest.pi07_crudCompletoAutorEditorialLibro_persisteCorrectamente", "Madurez", "PASS", "0.264s", "Flujo completo Autor→Editorial→Libro en PostgreSQL 16 OK.", "—"),
        ("PI-08", "LibroAutorEditorialIntegrationTest.pi08_eliminarLibroConPrestamo_responde409PorIntegridadReferencial", "Tolerancia a fallos", "PASS", "1.254s", "FK PostgreSQL impidió borrado devolviendo 409 Conflict JSON.", "—"),
        ("PI-09", "LibroAutorEditorialIntegrationTest.pi09_eliminarLibroInexistente_debeResponder404", "Tolerancia a fallos", "FAIL", "0.040s", "DELETE /libros/999999 devolvió 204 NO_CONTENT en vez de 404.", "DEF-06"),
        ("PI-10", "LibroAutorEditorialIntegrationTest.pi10_crearLibroConEditorialPorNombre_debeResolverSinNpe", "Madurez / Tolerancia", "FAIL", "0.575s", "NPE redirigió /error → /login devolviendo 200 HTML.", "DEF-05 + DEF-31"),
        ("PI-11", "LibroAutorEditorialIntegrationTest.pi11_restriccionesUniqueEnPostgreSql_debenExistirParaAutoresYLibros", "Tolerancia a fallos", "FAIL", "0.096s", "information_schema confirmó 0 UNIQUE en autores y libros.", "DEF-24"),
        ("PI-12", "LibroAutorEditorialIntegrationTest.pi12_actualizarEditorialInexistente_debeResponder404", "Madurez / Tolerancia", "FAIL", "0.111s", "NoSuchElementException derivó /error → /login (problem+json).", "DEF-10 + DEF-31"),
        ("PI-13", "LibroAutorEditorialIntegrationTest.pi13_crearLibroAutorInexistente_debeResponder404", "Tolerancia a fallos", "FAIL", "0.121s", "AutorNotFoundException sin handler redirigió /error → /login.", "DEF-25 + DEF-31"),
        ("PI-14", "UsuarioYSeguridadIntegrationTest.pi14_crearUsuarioYDuplicado_responde201Luego409YExisteUnique", "Madurez / Tolerancia", "PASS", "0.202s", "201 → 409 Conflict; uk_usuario_email confirmada en BD.", "—"),
        ("PI-15", "UsuarioYSeguridadIntegrationTest.pi15_crearUsuarioInvalido_responde400", "Madurez", "PASS", "0.077s", "Password débil y edad 16 años rechazadas con 400.", "—"),
        ("PI-16", "UsuarioYSeguridadIntegrationTest.pi16_loginBibliotecarioSemilla_valido200EInvalido401", "Madurez", "PASS", "0.265s", "ana@kalamo.org válido 200 OK; clave inválida 401.", "—"),
        ("PI-17", "UsuarioYSeguridadIntegrationTest.pi17_loginUsuarioInactivo_debeRechazarCon401o403", "Madurez", "FAIL", "0.250s", "Usuario con activo=false autenticó con 200 OK.", "DEF-16"),
        ("PI-18", "UsuarioYSeguridadIntegrationTest.pi18_listarUsuarios_noDebeExponerPasswordHash", "Madurez", "FAIL", "0.084s", "GET /api/v1/usuarios expuso campo password ($2a$...).", "DEF-17"),
        ("PI-19", "UsuarioYSeguridadIntegrationTest.pi19_eliminarUsuarioConPrestamoActivo_debeResponder409", "Tolerancia a fallos", "FAIL", "0.206s", "Handler comentado provocó redirección /error → /login (404).", "DEF-25 + DEF-31"),
        ("PI-20", "UsuarioYSeguridadIntegrationTest.pi20_disponibilidadActuatorYProteccionApi", "Disponibilidad / Madurez", "FAIL", "0.125s", "/actuator/health ausente (HTML /login) y /api/v1/usuarios abierto 200 OK.", "DEF-32"),
    ]

    ps_rows = [
        ("PS-01", "Login bibliotecario (ana@kalamo.org), dashboard, localStorage y Logout", "Madurez / Disponibilidad", "PASS", "1,243 ms", "Acceso a panel, sesión persistida y limpiada en logout.", "—"),
        ("PS-02", "Login inválido y rechazo de rol USUARIO", "Madurez / Tolerancia", "PASS", "1,368 ms", "Mostró mensajes de rechazo de credenciales y de rol.", "—"),
        ("PS-03", "CRUD completo de Autor en navegador", "Madurez", "PASS", "1,592 ms", "Autor creado, listado, consultado y eliminado limpiamente.", "—"),
        ("PS-04", "CRUD completo de Editorial y Libro en navegador", "Madurez", "PASS", "2,571 ms", "Cascada Autor/Editorial en FormularioLibro y borrado OK.", "—"),
        ("PS-05", "Ciclo E2E de Préstamo (registrar y devolver)", "Madurez", "PASS", "1,767 ms", "Registro desde FormularioPrestamo y estado Devuelto.", "—"),
        ("PS-06", "Recuperabilidad UI tras HTTP 409 al eliminar libro con préstamo", "Recuperabilidad", "FAIL", "3,880 ms", "ListaLibros destruyó toda la tabla tras el error 409.", "DEF-30"),
        ("PS-07", "Doble clic rápido en Guardar de FormularioPrestamo (350 ms)", "Tolerancia / Recup.", "FAIL", "2,772 ms", "Botón Guardar permaneció habilitado provocando doble envío.", "DEF-29, DEF-01"),
        ("PS-08", "Error de red en /autores dentro de FormularioLibro", "Disponibilidad / Recup.", "FAIL", "1,225 ms", "Abortó carga de editoriales sin botón Reintentar.", "DEF-19"),
        ("PS-09", "Contrato HTTP 409 en FormularioUsuario (correo duplicado)", "Tolerancia / Recup.", "FAIL", "4,339 ms", "Frontend leyó .message en vez de .mensaje del backend.", "DEF-27"),
        ("PS-10", "Eliminación de usuario con préstamo activo en ListaUsuarios", "Tolerancia / Recup.", "FAIL", "1,609 ms", "DELETE respondió HTTP 302 → /login en lugar de 409.", "DEF-25 + DEF-31"),
    ]

    pi_html = "".join(
        f"<tr><td><code>{e(r[0])}</code></td><td><code>{e(r[1])}</code></td><td>{e(r[2])}</td>"
        f"<td><strong>{e(r[3])}</strong></td><td>{e(r[4])}</td><td>{e(r[5])}</td><td><strong>{e(r[6])}</strong></td></tr>"
        for r in pi_rows
    )
    ps_html = "".join(
        f"<tr><td><code>{e(r[0])}</code></td><td>{e(r[1])}</td><td>{e(r[2])}</td>"
        f"<td><strong>{e(r[3])}</strong></td><td>{e(r[4])}</td><td>{e(r[5])}</td><td><strong>{e(r[6])}</strong></td></tr>"
        for r in ps_rows
    )
    pkg_rows_d = []
    for p in be_tot["by_package"]:
        br_str = f"{p['branches_pct']:.2f}%" if p["branches_pct"] is not None else "—"
        pkg_rows_d.append(
            f"<tr><td><code>{e(p['package'])}</code></td><td>{p['classes']}</td><td>{p['lines_covered']} / {p['lines_total']}</td>"
            f"<td><strong>{p['lines_pct']:.2f}%</strong></td><td>{p['branches_covered']} / {p['branches_total']} ({br_str})</td></tr>"
        )
    pkg_html = "".join(pkg_rows_d)

    return (
        info_macro(
            "<p><strong>Anexo D — Especificación y Evidencias Integrales de Pruebas Dinámicas (ISO/IEC/IEEE 29119)</strong>. "
            "Tickets Jira asociados: <strong>SCRUM-11, SCRUM-12, SCRUM-31, SCRUM-32, SCRUM-33, SCRUM-40, SCRUM-43..72, SCRUM-95, SCRUM-96</strong>. "
            "SUT: <code>freddybit/Sistema-Kalamo</code> (commit <code>39a059c</code> — <strong>0 modificaciones a producción</strong>).</p>"
        )
        + "<h2>1. Resumen Ejecutivo y Veredicto de Fase Dinámica</h2>"
        + info_macro(
            f"<p><strong>VEREDICTO GLOBAL: NO CONFORME (RIESGO CRÍTICO DE CONFIABILIDAD)</strong></p>"
            f"<p>Ejecución real de <strong>{dyn['total_dynamic_tests']} casos automatizados</strong> en los 3 niveles ISO/IEC/IEEE 29119 "
            f"(55 Unitarias + 20 Integración sobre PostgreSQL 16 + 10 Sistema E2E con Playwright/Chrome): "
            f"<strong>{dyn['passed']} PASS ({dyn['global_pass_rate_pct']:.2f}%)</strong>, "
            f"<strong>{dyn['failed']} FAIL</strong> y <strong>{dyn['errors']} ERROR</strong>, confirmando "
            f"<strong>{dyn['total_confirmed_defects']} defectos reales</strong> (<code>DEF-01..DEF-32</code>).</p>",
            macro_type="warning",
        )
        + "<table><thead><tr><th>Nivel de Prueba</th><th>Rango IDs</th><th>Ejecutadas</th><th>PASS</th><th>FAIL</th><th>ERROR</th><th>Tasa Aprobación</th></tr></thead><tbody>"
        + f"<tr><td><strong>Unitarias — Backend + Frontend (Amb. A/B/C)</strong></td><td><code>PU-01..PU-55</code></td><td>{dyn['unit_tests']['total']}</td><td>{dyn['unit_tests']['passed']}</td><td>{dyn['unit_tests']['failed']}</td><td>{dyn['unit_tests']['errors']}</td><td><strong>{dyn['unit_tests']['pass_rate_pct']:.2f}%</strong></td></tr>"
        + f"<tr><td><strong>Integración — Spring Boot + PostgreSQL 16 Real</strong></td><td><code>PI-01..PI-20</code></td><td>{dyn['integration_tests']['total']}</td><td>{dyn['integration_tests']['passed']}</td><td>{dyn['integration_tests']['failed']}</td><td>{dyn['integration_tests'].get('errors',0)}</td><td><strong>{dyn['integration_tests']['pass_rate_pct']:.2f}%</strong></td></tr>"
        + f"<tr><td><strong>Sistema E2E — Playwright + Google Chrome</strong></td><td><code>PS-01..PS-10</code></td><td>{dyn['system_e2e_tests']['total']}</td><td>{dyn['system_e2e_tests']['passed']}</td><td>{dyn['system_e2e_tests']['failed']}</td><td>{dyn['system_e2e_tests'].get('errors',0)}</td><td><strong>{dyn['system_e2e_tests']['pass_rate_pct']:.2f}%</strong></td></tr>"
        + f"<tr><td><strong>TOTAL FASE DINÁMICA</strong></td><td><code>PU-01..PS-10</code></td><td><strong>{dyn['total_dynamic_tests']}</strong></td><td><strong>{dyn['passed']}</strong></td><td><strong>{dyn['failed']}</strong></td><td><strong>{dyn['errors']}</strong></td><td><strong>{dyn['global_pass_rate_pct']:.2f}%</strong></td></tr>"
        + "</tbody></table>"
        + "<h2>2. Cobertura Real de Código (Backend JaCoCo <code>CCLC-BACKEND</code> y Frontend Jest)</h2>"
        + f"<p>Medida vía CLI sin alterar <code>pom.xml</code> (<code>org.jacoco:jacoco-maven-plugin:0.8.12</code>): "
        + f"<strong>Solo Unitarias Backend (50 pruebas): {be_unit['lines_pct']:.2f}% líneas ({be_unit['lines_covered']}/{be_unit['lines_total']})</strong> | "
        + f"<strong>Unitarias + Integración (70 pruebas): {be_tot['lines_pct']:.2f}% líneas ({be_tot['lines_covered']}/{be_tot['lines_total']})</strong>, {be_tot['branches_pct']:.2f}% ramas ({be_tot['branches_covered']}/{be_tot['branches_total']}). "
        + f"<strong>Frontend Jest:</strong> {fe['statements']['pct']:.2f}% Statements ({fe['statements']['covered']}/{fe['statements']['total']}), {fe['branches']['pct']:.2f}% Branches.</p>"
        + "<table><thead><tr><th>Paquete Java</th><th>Clases</th><th>Líneas Cubiertas / Total</th><th>CCLC (%)</th><th>Ramas</th></tr></thead><tbody>"
        + pkg_html
        + "</tbody></table>"
        + "<h2>3. Resultados Detallados — Pruebas de Integración PostgreSQL 16 (<code>PI-01..PI-20</code>)</h2>"
        + "<table><thead><tr><th>ID</th><th>Clase / Método</th><th>Subcaracterística</th><th>Estado</th><th>Tiempo</th><th>Resultado Real</th><th>Defecto</th></tr></thead><tbody>"
        + pi_html
        + "</tbody></table>"
        + "<h2>4. Resultados Detallados — Pruebas de Sistema E2E Playwright (<code>PS-01..PS-10</code>)</h2>"
        + "<table><thead><tr><th>ID</th><th>Escenario E2E</th><th>Subcaracterística</th><th>Estado</th><th>Tiempo</th><th>Salida Real en Chrome</th><th>Defecto</th></tr></thead><tbody>"
        + ps_html
        + "</tbody></table>"
        + "<h2>5. Nuevos Defectos Críticos Descubiertos en Integración y E2E</h2>"
        + "<table><thead><tr><th>ID</th><th>Ticket Jira</th><th>Pruebas</th><th>Criterio</th><th>Severidad</th><th>Archivo Responsable</th><th>Descripción</th></tr></thead><tbody>"
        + "<tr><td><strong>DEF-31</strong></td><td><strong>SCRUM-95</strong></td><td>PI-10, 12, 13, 19, PS-10</td><td>TF-02, TF-06</td><td><strong>Crítica</strong></td><td><code>SecurityConfig.java:51</code> + <code>GlobalExceptionHandler.java:107</code></td><td>Excepciones no capturadas en <code>/api/v1/**</code> reenvían a <code>/error</code> y Spring Security redirige <code>302 → /login</code> rompiendo el contrato JSON REST.</td></tr>"
        + "<tr><td><strong>DEF-32</strong></td><td><strong>SCRUM-96</strong></td><td>PI-20</td><td>DI-03 + Seguridad</td><td><strong>Crítica</strong></td><td><code>pom.xml</code> + <code>SecurityConfig.java:51</code></td><td>Ausencia de <code>spring-boot-starter-actuator</code> (<code>/actuator/health</code> devuelve HTML login) y exposición abierta de <code>GET /api/v1/usuarios</code> sin autenticación.</td></tr>"
        + "</tbody></table>"
        + "<h2>6. Fuentes Verificables en GitHub</h2><ul>"
        + f'<li><a href="{GITHUB_BLOB}/docs/sqa/Especificacion_Casuistica_ISO29119_Kalamo.md">Especificación Casuística ISO/IEC/IEEE 29119 (<code>Especificacion_Casuistica_ISO29119_Kalamo.md</code>)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/docs/sqa/evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md">Informe de Línea Base Pruebas Unitarias (<code>PU-01..PU-55</code>)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md">Informe Integral de Pruebas Dinámicas (<code>85</code> casos + JaCoCo)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/e2e/e2e-results.json">Evidencia JSON Playwright E2E (<code>e2e/e2e-results.json</code>)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/docs/sqa/evidencias/jacoco_backend_total_coverage.csv">Cobertura JaCoCo Total CSV</a></li>'
        + "</ul>"
    )


def build_anexo_e_html(stats: Dict[str, Any]) -> str:
    metrics = stats["metrics_catalog"]
    mods = stats["pareto_7_modules"]
    p_rows = stats["p_chart_dynamic_consolidated"]["rows"]
    corr = stats["correlations"]
    p_e2 = corr["pearson_e2"]
    ai = stats["ai_governance"]
    dyn = stats["dynamic_phase"]
    be_tot = stats["coverage"]["backend_jacoco_total"]

    kpi_rows_html = "".join(
        f"<tr><td>{e(m['entrega'])}</td><td><code>{e(m['id'])}</code></td><td>{e(m['nombre'])}</td>"
        f"<td>{e(m['tipo'])}</td><td><strong>{e(m['valor'])}</strong></td><td><code>{e(m['umbral'])}</code></td>"
        f"<td><code>{e(m['brecha'])}</code></td><td><strong>{e(m['semaforo'])}</strong></td><td>{e(m['nota'])}</td></tr>"
        for m in metrics
    )
    par_rows_html = "".join(
        f"<tr><td><strong>{e(m['Modulo_Oficial_7'])}</strong></td><td>{m['Frecuencia']}</td><td><strong>{m['Puntos_Ponderados']}</strong></td>"
        f"<td>{m['Pct_Puntos']*100:.2f}%</td><td><strong>{m['Pct_Acum_Puntos']*100:.2f}%</strong></td><td>{e(m['Zona_Pareto'])}</td></tr>"
        for m in mods
    )
    p_rows_html = "".join(
        f"<tr><td><code>{e(r['Unidad'])}</code></td><td>{r['n']}</td><td>{r['defectos']}</td>"
        f"<td><strong>{r['p_j']*100:.2f}%</strong></td><td>{r['LCI_3sigma']*100:.2f}%</td><td>{r['LCS_3sigma']*100:.2f}%</td>"
        f"<td>{r['LCS_2sigma']*100:.2f}%</td><td>{e(r['Estado_Control'])}</td></tr>"
        for r in p_rows
    )
    wl_rows_html = "".join(
        f"<tr><td><strong>{e(r['role'])}</strong></td><td>{e(r['member'])}</td>"
        f"<td>{e(', '.join(r['worklog_tickets']))}</td><td><strong>{r['hours']:.1f} h</strong></td>"
        f"<td>{r['defects_unit']}</td><td>{r['defects_total']}</td></tr>"
        for r in p_e2["roles"]
    )

    return (
        info_macro(
            f"<p><strong>Anexo E — Tablero Detallado de Métricas SQA (Producto, Proceso, Proyecto)</strong>. "
            f"Tickets Jira: <strong>SCRUM-14, SCRUM-37, SCRUM-38, SCRUM-40</strong>. Corte actualizado: <strong>{e(stats['cutoff_timestamp'])}</strong> "
            f"(<code>0</code> KPIs pendientes). <a href=\"{PAGES_URL}\"><strong>Abrir Dashboard Interactivo en Vivo (GitHub Pages)</strong></a>.</p>"
        )
        + "<h2>1. Cuadro de Mando Integral de los 23 Indicadores (14 Rojo, 8 Verde, 0 Pendientes, 1 N/A)</h2>"
        + img_macro("semaforo_kpis_2026-12-05.png", width=880)
        + "<table><thead><tr><th>Entrega</th><th>ID</th><th>Indicador</th><th>Tipo</th><th>Valor Real</th><th>Meta</th><th>Brecha</th><th>Semáforo</th><th>Observación Técnica</th></tr></thead><tbody>"
        + kpi_rows_html
        + "</tbody></table>"
        + f"<h2>2. Análisis de Pareto (80/20) — 32 Defectos ({stats['total_weighted_points']} pts | IDDP-C = {stats['iddp_c_official_7_modules']:.2f})</h2>"
        + img_macro("pareto_modulos_2026-12-05.png", width=820)
        + "<table><thead><tr><th>Módulo Oficial (7)</th><th>Defectos</th><th>Puntos (5C+3M+1m)</th><th>% Riesgo</th><th>% Acumulado</th><th>Zona Pareto</th></tr></thead><tbody>"
        + par_rows_html
        + "</tbody></table>"
        + f"<h2>3. Gráfico de Control Estadístico p Consolidado (N = {dyn['total_dynamic_tests']} pruebas, p̄ = {stats['p_chart_dynamic_consolidated']['p_bar']*100:.2f}%)</h2>"
        + img_macro("grafico_p_confiabilidad_2026-12-05.png", width=860)
        + "<table><thead><tr><th>Unidad / Nivel</th><th>n</th><th>d</th><th>p_j (%)</th><th>LCI 3σ</th><th>LCS 3σ</th><th>LCS 2σ</th><th>Estado Estadístico</th></tr></thead><tbody>"
        + p_rows_html
        + "</tbody></table>"
        + "<h2>4. Densidad de Defectos, Subcaracterísticas ISO 25010 y Cobertura JaCoCo</h2>"
        + img_macro("densidad_defectos_2026-12-05.png", width=880)
        + img_macro("comparativa_subcaracteristicas_2026-12-05.png", width=820)
        + f"<p><strong>Cobertura Backend JaCoCo (<code>CCLC-BACKEND</code>):</strong> <strong>{be_tot['lines_pct']:.2f}%</strong> "
        + f"({be_tot['lines_covered']}/{be_tot['lines_total']} líneas; {be_tot['branches_pct']:.2f}% ramas). "
        + f"<strong>TAPD Global:</strong> {dyn['passed']}/{dyn['total_dynamic_tests']} PASS (<strong>{dyn['global_pass_rate_pct']:.2f}%</strong>).</p>"
        + f"<h2>5. Cálculo Real de PEARSON-E2 (r = {corr['pearson_e2_r']:.4f}) y TR-IA-E2 ({ai['tr_ia_e2_pct']:.2f}%)</h2>"
        + "<table><thead><tr><th>Rol SQA</th><th>Integrante</th><th>Tickets Worklog</th><th>Horas (X)</th><th>Defectos PU (Y)</th><th>Defectos Totales (+DEF-31/32)</th></tr></thead><tbody>"
        + wl_rows_html
        + "</tbody></table>"
        + f"<p><strong>PEARSON-E2:</strong> <strong>r = {p_e2['pearson_r']:.4f}</strong> (p = {p_e2['pearson_p_value']:.4f}, "
        + f"Spearman ρ = {p_e2['spearman_rho']:.4f}, Var(X) = {p_e2['var_x']:.4f} sobre {p_e2['total_hours']:.1f} h en Jira SCRUM → <strong>Verde</strong>). "
        + f"Sensibilidad con 32 defectos: r = {corr['pearson_e2_sensitivity_32def']['pearson_r']:.4f}.<br/>"
        + f"<strong>TR-IA-E2:</strong> <strong>{ai['tr_ia_e2_pct']:.2f}%</strong> ({ai['rejected']}/{ai['evaluated']} rechazados en bitácora <code>BRH-01..38</code>; "
        + f"intervención total <code>TIH-IA-E2 = {ai['tih_ia_e2_pct']:.2f}%</code> → <strong>Verde</strong>).</p>"
        + "<h2>6. Artefactos Verificables</h2><ul>"
        + f'<li><a href="{PAGES_URL}">Dashboard Interactivo Live (GitHub Pages)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md">Informe Estadístico Completo (v2.0)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/entregables_metricas/Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx">Libro Maestro Excel (6 hojas con fórmulas dinámicas)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/entregables_metricas/resumen_estadistico_2026-12-05.json">Resumen Estadístico JSON</a></li>'
        + "</ul>"
    )


def build_anexo_f_html() -> str:
    return (
        info_macro(
            "<p><strong>Anexo F — Arquitectura UML del Ecosistema Tecnológico (Agentes + MCP + CI/CD) y Autoevaluación (ISO/IEC 25010 + IA)</strong>. "
            "Tickets Jira: <strong>SCRUM-13, SCRUM-34, SCRUM-35, SCRUM-36, SCRUM-96</strong>. Autor: <strong>Leonardo Enrique Chacón Agraz (DevOp)</strong>.</p>"
        )
        + "<h2>1. Vista UML 1 — Componentes y Despliegue (Ecosistema Agéntico 1+10, MCP y CI/CD)</h2>"
        + img_macro("uml_componentes_despliegue_ecosistema.png", width=900)
        + "<h2>2. Vista UML 2 — Secuencia End-to-End (Fases, Gates IA, CI/CD, GitHub Pages y Confluence)</h2>"
        + img_macro("uml_secuencia_flujo_sqa_cicd.png", width=900)
        + "<h2>3. Vista UML 3 — Mapeo Explícito a los 6 Procesos de Gestión SQA (Rúbrica §7 y §13)</h2>"
        + img_macro("uml_procesos_gestion_sqa.png", width=780)
        + "<table><thead><tr><th>Proceso de Gestión SQA</th><th>Rol Responsable</th><th>Agentes y Conectores</th><th>Evidencia Verificable</th></tr></thead><tbody>"
        + "<tr><td><strong>1. Planificación</strong></td><td>Líder General (Freddy Fernández)</td><td><code>orquestador-sqa</code>, <code>disenador-casuistica</code>, <code>gdrive</code>, Jira</td><td>PAC v4.0, Objetivos SMART, Especificación ISO 29119 (85 casos)</td></tr>"
        + "<tr><td><strong>2. Ejecución</strong></td><td>Todos los 5 Roles (Equipo 11)</td><td><code>inspector-codigo</code>, <code>walkthrough-trazabilidad</code>, <code>automatizador-pruebas</code>, <code>devops-cicd</code>, <code>publicador-confluence</code>, <code>redactor-pacs</code></td><td>29 hallazgos H-xx, 44 celdas WT, 85 pruebas (PU+PI+PS), CI/CD 5 Jobs, Anexos A–F</td></tr>"
        + "<tr><td><strong>3. Dirección</strong></td><td>Líder General (Freddy Fernández)</td><td><code>orquestador-sqa</code>, <code>gestor-jira</code>, <code>redactor-pacs</code></td><td>92 ítems Jira en 5 roles, 38 enlaces Relates, 53.5 h Worklogs, Protocolo DAG</td></tr>"
        + "<tr><td><strong>4. Monitoreo</strong></td><td>Líder General + Líder de Métricas</td><td><code>agente-metricas</code>, <code>devops-cicd</code>, GitHub Pages, Teams</td><td>Dashboard Live GitHub Pages, 23 KPIs (0 Pendientes), JaCoCo 60.36%, PEARSON-E2 = 0.9193</td></tr>"
        + "<tr><td><strong>5. Control</strong></td><td>Líder General + DevOp</td><td><code>devops-cicd</code>, <code>gestor-jira</code>, <code>auditor-iso</code>, GitHub Actions</td><td>0 modificaciones en SUT, Gráfico p (2σ/3σ), Saneamiento DEF-07, etiqueta sin-remediar-linea-base</td></tr>"
        + "<tr><td><strong>6. Evaluación</strong></td><td>Escriba y Auditor (Naykarid Villegas)</td><td><code>auditor-iso</code>, <code>agente-metricas</code>, <code>devops-cicd</code></td><td>Auditoría ISO 29119/15289, TR-IA-E2 = 21.05% (ISO 25059/42001), Autoevaluación ISO 25010</td></tr>"
        + "</tbody></table>"
        + "<h2>4. Autoevaluación del Ecosistema SQA (ISO/IEC 25010:2023 + ISO/IEC 25059 + ISO/IEC 42001)</h2>"
        + "<table><thead><tr><th>Marco Evaluado</th><th>Puntaje Promedio</th><th>Principales Fortalezas Verificadas</th><th>Brechas y Plan de Mejora (MC-01..MC-05)</th></tr></thead><tbody>"
        + "<tr><td><strong>ISO/IEC 25010:2023 (9 Características)</strong></td><td><strong>4.52 / 5.00 (90.44%)</strong></td><td>Adecuación funcional (4.8), Protección/Aislamiento SUT (4.7), Compatibilidad MCP/REST (4.6), Mantenibilidad (4.6).</td><td>Transición global en workflow Jira UI (<code>MC-01</code>), SAST automático y <code>pytest</code> para scripts SQA (<code>MC-03</code>).</td></tr>"
        + "<tr><td><strong>ISO/IEC 25059:2023 (Calidad IA)</strong></td><td><strong>4.71 / 5.00 (94.22%)</strong></td><td>Controlabilidad humana (4.9), mitigación de <em>automation bias</em> (4.9; <code>TR-IA-E1 = 21.21%</code>, <code>TR-IA-E2 = 21.05%</code>), citas <code>archivo:línea</code>.</td><td>Sostener bitácoras nominales en Ciclo 2 tras remediación del SUT.</td></tr>"
        + "<tr><td><strong>ISO/IEC 42001:2023 (Gestión IA)</strong></td><td><strong>4.77 / 5.00 (95.43%)</strong></td><td>Reglas obligatorias de revisión humana (5 integrantes), bitácora <code>BRH-01..38</code>, mejora E1→E2 en <code>PEARSON-E2</code>.</td><td>Refresco en vivo de worklogs Jira en CI vía secret opcional (<code>MC-04</code>) y Quality Gates bloqueantes en Ciclo 2 (<code>MC-05</code>).</td></tr>"
        + "</tbody></table>"
        + "<h2>5. Documentos Fuente en GitHub</h2><ul>"
        + f'<li><a href="{GITHUB_BLOB}/docs/sqa/Arquitectura_Ecosistema_UML_Kalamo.md">Descripción Arquitectónica UML del Ecosistema (<code>Arquitectura_Ecosistema_UML_Kalamo.md</code>)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/docs/sqa/Autoevaluacion_Ecosistema_ISO25010_IA.md">Autoevaluación Completa ISO/IEC 25010 + IA (<code>Autoevaluacion_Ecosistema_ISO25010_IA.md</code>)</a></li>'
        + f'<li><a href="{GITHUB_BLOB}/.github/workflows/sqa-unit-tests.yml">Pipeline CI/CD GitHub Actions (<code>.github/workflows/sqa-unit-tests.yml</code>)</a></li>'
        + "</ul>"
    )


def build_pacs_root_html(anexo_f_id: str, stats: Dict[str, Any]) -> str:
    return (
        info_macro(
            "<p><strong>Repositorio oficial de anexos verificables del Plan de Aseguramiento de la Calidad del Software (PACS)</strong> "
            "para <strong>Sistema Kálamo</strong> (UCAB 2026-2 — Equipo 11 SQA).</p>"
            "<p>Alineado con <strong>IEEE 730</strong>, <strong>ISO/IEC/IEEE 29148</strong> (SRS), "
            "<strong>ISO/IEC/IEEE 42010</strong> (DAS/Arquitectura), <strong>ISO/IEC/IEEE 29119</strong> (Pruebas), "
            "<strong>ISO/IEC/IEEE 15289</strong> (Documentación), <strong>ISO/IEC 25010</strong> (Calidad — Confiabilidad), "
            "<strong>ISO/IEC 25059</strong> e <strong>ISO/IEC 42001</strong> (IA).</p>"
        )
        + "<h2>Índice de Anexos Verificables (6 Anexos Publicados)</h2>"
        + "<table><thead><tr><th>Anexo</th><th>Contenido y Enlace Verificable</th><th>Tickets Jira</th><th>Estado</th></tr></thead><tbody>"
        + f'<tr><td><strong>Anexo A</strong></td><td><a href="{CONFLUENCE_BASE}/spaces/{SPACE_KEY}/pages/{PAGE_ANEXO_A}">Anexo A: Informe de Inspección Estática (ISO 15289 / 29148 / 42010)</a><br />GitHub: <a href="{GITHUB_BLOB}/docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md"><code>docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md</code></a></td><td>SCRUM-8, 17, 39, 73..94</td><td>Publicado (v1.0 — 22 criterios, H-01..H-29; Aprobado)</td></tr>'
        + f'<tr><td><strong>Anexo B</strong></td><td><a href="{CONFLUENCE_BASE}/spaces/{SPACE_KEY}/pages/{PAGE_ANEXO_B}">Anexo B: Informe de Walkthrough y Matriz de Trazabilidad</a><br />GitHub: <a href="{GITHUB_BLOB}/docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md"><code>docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md</code></a></td><td>SCRUM-9, 18, 24, 25, 39</td><td>Publicado (v1.0 — 44 celdas WT + Trazabilidad 100%; Aprobado)</td></tr>'
        + f'<tr><td><strong>Anexo C</strong></td><td><a href="{CONFLUENCE_BASE}/spaces/{SPACE_KEY}/pages/{PAGE_ANEXO_C}">Anexo C: Informe de Auditoría ISO y Registro de Tasa de Rechazo IA</a><br />GitHub: <a href="{GITHUB_BLOB}/docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md"><code>docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md</code></a></td><td>SCRUM-10, 19, 26, 27, 39</td><td>Publicado (v1.0 — Auditoría ISO + TR-IA-E2 = 21.05%; Aprobado)</td></tr>'
        + f'<tr><td><strong>Anexo D</strong></td><td><a href="{CONFLUENCE_BASE}/spaces/{SPACE_KEY}/pages/{PAGE_ANEXO_D}">Anexo D: Especificación y Evidencias de Pruebas Dinámicas (ISO 29119)</a><br />GitHub: <a href="{GITHUB_BLOB}/docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md"><code>docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md</code></a></td><td>SCRUM-11, 12, 31..33, 40, 43..72, 95, 96</td><td>Publicado Integral (85 casos PU+PI+PS, JaCoCo 60.36%, 32 DEF)</td></tr>'
        + f'<tr><td><strong>Anexo E</strong></td><td><a href="{CONFLUENCE_BASE}/spaces/{SPACE_KEY}/pages/{PAGE_ANEXO_E}">Anexo E: Tablero Detallado de Métricas (Producto, Proceso, Proyecto)</a><br />GitHub: <a href="{GITHUB_BLOB}/entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md"><code>entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md</code></a></td><td>SCRUM-14, 37, 38, 40</td><td>Publicado v2.0 (23 KPIs, 0 Pendientes, PEARSON-E2 = 0.9193, 5 gráficos)</td></tr>'
        + f'<tr><td><strong>Anexo F</strong></td><td><a href="{CONFLUENCE_BASE}/spaces/{SPACE_KEY}/pages/{anexo_f_id}">{e(TITLE_ANEXO_F)}</a><br />GitHub: <a href="{GITHUB_BLOB}/docs/sqa/Arquitectura_Ecosistema_UML_Kalamo.md"><code>docs/sqa/Arquitectura_Ecosistema_UML_Kalamo.md</code></a></td><td>SCRUM-13, 34, 35, 36, 96</td><td>Publicado v1.0 (3 diagramas UML + 6 Procesos SQA + Autoevaluación 25010/IA)</td></tr>'
        + "</tbody></table>"
        + "<h2>Enlaces en Tiempo Real del Ecosistema</h2><ul>"
        + f'<li><strong>Dashboard de Métricas Live (GitHub Pages):</strong> <a href="{PAGES_URL}">{PAGES_URL}</a> (Corte: {e(stats["cutoff_timestamp"])})</li>'
        + f'<li><strong>Tablero Jira SCRUM:</strong> <a href="{JIRA_URL}">Equipo 11 SQA (SCRUM)</a></li>'
        + f'<li><strong>Repositorio SQA &amp; CI/CD:</strong> <a href="https://github.com/freddybit/sqa-project">freddybit/sqa-project</a> · <a href="https://github.com/freddybit/sqa-project/actions">GitHub Actions</a></li>'
        + '<li><strong>Sistema Bajo Prueba (SUT Intacto):</strong> <a href="https://github.com/freddybit/Sistema-Kalamo">freddybit/Sistema-Kalamo</a></li>'
        + f'<li><strong>Índice Consolidado en GitHub:</strong> <a href="{GITHUB_BLOB}/docs/sqa/Indice_Anexos_Verificables.md"><code>docs/sqa/Indice_Anexos_Verificables.md</code></a></li>'
        + "</ul>"
    )


def main() -> int:
    token = os.environ.get("ATLASSIAN_API_TOKEN", "").strip()
    if not token:
        print("ERROR: Falta ATLASSIAN_API_TOKEN en variables de entorno.", file=sys.stderr)
        return 1
    email = os.environ.get("ATLASSIAN_USER_EMAIL", "freddyfernandez.at@gmail.com").strip()

    with open(STATS_JSON, "r", encoding="utf-8") as fh:
        stats = json.load(fh)

    client = ConfluenceClient(email=email, token=token)

    # 1. Anexo D (3801089)
    res_d = client.update_page(
        PAGE_ANEXO_D,
        "Anexo D: Especificación y Evidencias de Pruebas Dinámicas (ISO 29119)",
        build_anexo_d_html(stats),
        message="Sincronización integral Fase Dinámica (85 casos PU+PI+PS, JaCoCo 60.36%, DEF-31/32)",
    )

    # 2. Anexo E (3833857) + adjuntar 5 gráficos PNG
    chart_files = [
        CHARTS_DIR / "semaforo_kpis_2026-12-05.png",
        CHARTS_DIR / "pareto_modulos_2026-12-05.png",
        CHARTS_DIR / "grafico_p_confiabilidad_2026-12-05.png",
        CHARTS_DIR / "densidad_defectos_2026-12-05.png",
        CHARTS_DIR / "comparativa_subcaracteristicas_2026-12-05.png",
    ]
    for cf in chart_files:
        client.upload_attachment(PAGE_ANEXO_E, cf)
    res_e = client.update_page(
        PAGE_ANEXO_E,
        "Anexo E: Tablero Detallado de Métricas (Producto, Proceso, Proyecto)",
        build_anexo_e_html(stats),
        message="Recálculo integral 23 KPIs (0 pendientes, PEARSON-E2=0.9193, TR-IA-E2=21.05%, JaCoCo 60.36%)",
    )

    # 3. Anexo F (crear o actualizar bajo 3670018) + adjuntar 3 diagramas UML PNG
    res_f = client.create_or_update_child(
        PAGE_PACS_ROOT,
        TITLE_ANEXO_F,
        build_anexo_f_html(),
        message="Publicación de Arquitectura UML (Componentes, Secuencia, 6 Procesos SQA) y Autoevaluación ISO 25010/IA",
    )
    anexo_f_id = res_f["id"]
    for df in [
        DIAGRAMS_DIR / "uml_componentes_despliegue_ecosistema.png",
        DIAGRAMS_DIR / "uml_secuencia_flujo_sqa_cicd.png",
        DIAGRAMS_DIR / "uml_procesos_gestion_sqa.png",
    ]:
        client.upload_attachment(anexo_f_id, df)

    # 4. Actualizar raíz PACS (3670018)
    res_root = client.update_page(
        PAGE_PACS_ROOT,
        "PACS — Sistema Kálamo (UCAB 2026-2)",
        build_pacs_root_html(anexo_f_id, stats),
        message="Actualización índice PACS con Anexos A–F y Dashboard GitHub Pages",
    )

    # Verificar todos los anexos A–F + Root
    pages_summary = {}
    for label, pid in [
        ("PACS_Raiz", PAGE_PACS_ROOT),
        ("Anexo_A", PAGE_ANEXO_A),
        ("Anexo_B", PAGE_ANEXO_B),
        ("Anexo_C", PAGE_ANEXO_C),
        ("Anexo_D", PAGE_ANEXO_D),
        ("Anexo_E", PAGE_ANEXO_E),
        ("Anexo_F", anexo_f_id),
    ]:
        pinfo = client.get_page(pid)
        pages_summary[label] = {
            "id": pinfo["id"],
            "title": pinfo["title"],
            "version": pinfo["version"]["number"],
            "url": f"{CONFLUENCE_BASE}{pinfo['_links']['webui']}",
        }

    out_path = Path("/tmp/confluence_publish_result.json")
    out_path.write_text(json.dumps(pages_summary, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(pages_summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
