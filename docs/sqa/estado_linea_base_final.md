# Estado de Línea Base — Bloque 1 (Proyecto Final SQA 2026-2)

* **Repositorio SQA:** `freddybit/sqa-project`
* **Sistema Bajo Prueba (SUT):** `freddybit/Sistema-Kalamo` *(intacto — cero modificaciones al código de producción)*
* **Fecha de Corte:** `2026-12-06`
* **Característica ISO/IEC 25010:** Confiabilidad (*Madurez/Ausencia de fallos, Disponibilidad, Tolerancia a fallos y Recuperabilidad*)
* **Estándares Aplicados:** IEEE Std 730-2014, ISO/IEC/IEEE 29119-1:2022, ISO/IEC/IEEE 15289:2019, ISO/IEC/IEEE 29148:2018, ISO/IEC/IEEE 42010:2022 e ISO/IEC 25010.

---

## 1. Unificación de Ramas (`main` ↔ `develop`)

Al iniciar el Bloque 1, `origin/main` (`65da831`, PR #37) y `origin/develop` (`b64ca65`, PR #38) divergían desde el commit común `5ab1aba` sin solapamiento de archivos (`0` archivos en conflicto):

| Rama de Origen | Contenido Exclusivo Incorporado | Estado tras Unificación |
| :--- | :--- | :--- |
| `main` (PR #37) | `.github/workflows/sqa-unit-tests.yml`, `.gitignore`, 11 clases JUnit (`backend/src/test/java/org/kalamo/backend/**`), `frontend/src/__tests__/confiabilidad.test.js`, `scripts/sqa/generate_metrics.py`, `docs/sqa/evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md` | Integrado y preservado |
| `develop` (PR #38) | `entregables_metricas/` (10 archivos: libro `.xlsx`, informe estadístico `.md`, `README.md`, `dashboard_metricas.html`, `resumen_estadistico_2026-12-05.json`, 5 gráficos `.png`) y `scripts_metricas/` (`procesar_metricas_sqa.py`, `generar_dashboard_sqa.py`) | Integrado vía merge controlado (`--no-ff`) sin conflictos |

**Resultado:** `.github/workflows/sqa-unit-tests.yml`, la suite de 55 pruebas unitarias, `entregables_metricas/` y `scripts_metricas/` conviven limpiamente en `main` y `develop` sin pérdida de archivos.

---

## 2. Estado de Tickets e Issues (GitHub Issues y Jira `SCRUM`)

### 2.1 GitHub Issues (`freddybit/sqa-project`)

* **Cierre de las 7 NC rechazadas de Entrega 1 (Sesión del `24/10/2026`):** Cerradas como `not planned` con comentario trazado a `Kalamo_SQA_Fase_Estatica.xlsx` (hoja `Registro_NC`) y PAC v4.0 (§9.2), manteniendo consistente `TR-IA-E1 = 7/33 = 21.21%`:

| Issue GitHub | ID NC | Artefacto | Sesión (`24/10/2026`) | Justificación Oficial Registrada | Estado |
| :---: | :---: | :---: | :---: | :--- | :---: |
| `#12` | `NC-09` | ERS | S-01 | Rechazada: Contexto de la épica, no criterio de la HU. | `CLOSED (not planned)` |
| `#14` | `NC-11` | ERS | S-01 | Rechazada: Redundancia que no impide entender ni probar la HU. | `CLOSED (not planned)` |
| `#21` | `NC-18` | ERS | S-01 | Rechazada: Las versiones mínimas ya hacen medible el requisito. | `CLOSED (not planned)` |
| `#29` | `NC-26` | DAS | S-02 | Rechazada: La plantilla institucional del DAS no exige esa sección. | `CLOSED (not planned)` |
| `#30` | `NC-27` | DAS | S-02 | Rechazada: La tabla de decisiones sigue la plantilla del curso. | `CLOSED (not planned)` |
| `#31` | `NC-28` | DAS | S-02 | Rechazada: El DAS provee enlace en alta resolución. | `CLOSED (not planned)` |
| `#35` | `NC-32` | Brief | S-03 | Rechazada: Restricción de alto nivel aceptable en el Brief. | `CLOSED (not planned)` |

* **NC confirmadas de Entrega 1:** Permanecen **`26` issues abiertas (`OPEN`)** (`#4`–`#11`, `#13`, `#15`–`#20`, `#22`–`#28`, `#32`–`#34`, `#36`), todas sin responsable asignado (`assignees: []`).
* **Hallazgos y defectos de Entrega 2 en GitHub:** `0` issues creados para `DEF-01`..`DEF-30`, `H-01`..`H-29` ni `AF-01`..`RE-04`.

### 2.2 Jira (`https://freddyfernandezat.atlassian.net` — Proyecto `SCRUM`)

> **Nota de conectividad en este entorno:** El CLI `twg` no está instalado en la VM y la consulta directa a la API REST de Jira con `$ATLASSIAN_API_TOKEN` devolvió `HTTP 401/403` (requiere el correo de cuenta Atlassian vinculado al token o sesión autenticada de `twg`). En cumplimiento de la regla de no inventar datos ni IDs, el estado de Jira se respalda en la auditoría verificada en vivo del `05/12/2026` documentada en `entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md`.

* **Inventario actual en Jira `SCRUM`:** `38` ítems (`33 Por hacer`, `1 Generando`, `4 Aprobado`), `0` Bugs, `0` Componentes, `0` Due Dates y **`0s` registrados en Worklogs (`Time Spent`)**.
* **Tickets faltantes por crear / importar:**
  * **30 Defectos de Pruebas Unitarias (`DEF-01` a `DEF-30`):** `30/30` pendientes por crear como `Bug` en Jira `SCRUM` (`16` Críticos, `14` Mayores; distribución: `Préstamo: 7`, `Libro: 6`, `Usuario: 5`, `Frontend: 5`, `Autor: 3`, `Editorial: 2`, `Seguridad/Dashboard/Advice: 2`).
    * *Anomalía previa a la importación:* `DEF-07` (`PU-29`) referencia `NC-09` en `Trazabilidad_E1`, pero `NC-09` fue rechazada en la sesión del `24/10/2026` (`#12`); el Escriba-Auditor debe corregir esa referencia antes de importar.
  * **29 Hallazgos Estáticos (`H-01` a `H-29`) y 22 Criterios de Inspección (`AF-01` a `RE-04`):** `0/29` hallazgos `H-xx` y `0/22` criterios `AF-01..RE-04` creados como tickets individuales en `SCRUM`. En el informe de pruebas unitarias se encuentran trazados `15` códigos `H-xx` (`H02, H03, H06, H07, H08, H09, H10, H11, H12, H13, H14, H15, H16, H23, H24`) vinculados a `18/30` defectos `DEF-xx`; los `14` códigos restantes del rango `H-01..H-29` requieren consolidar el listado fuente completo de inspección estática antes de su carga en Jira.
* **Limpieza y actualización de estado pendiente en Jira `SCRUM`:**
  * Retirar/rechazar `3` tickets plantilla o huérfanos: `SCRUM-3` (`Tarea 3`), `SCRUM-4` (`Subtarea 2.1`, sin padre) y `SCRUM-7` (`SQA-999`, en sprint activo `Fase dinamica`).
  * Transicionar `6` tareas de pruebas ya evidenciadas: `SCRUM-22`, `SCRUM-23`, `SCRUM-30`, `SCRUM-31`, `SCRUM-32`, `SCRUM-35`.
  * Transicionar `3` tareas de métricas en progreso/completadas: `SCRUM-14`, `SCRUM-37`, `SCRUM-38`.
* **Bloqueo de `PEARSON-E2` (Asignación a 5 roles + Worklogs):**
  * Los `35` ítems operativos (`SCRUM-8` a `SCRUM-42`) figuran asignados en su totalidad a **1 solo integrante** y registran **`0s` de esfuerzo (`Time Spent`)**.
  * **Acción para destrabar `PEARSON-E2`:** Redistribuir `SCRUM-8..SCRUM-42` (más los `DEF-01..30` y criterios/hallazgos a importar) entre los **5 integrantes/roles** y registrar **worklogs reales e individuales** con variación efectiva ($\text{Var}(X) > 0$) para evitar repetir la indeterminación matemática de `PEARSON-E1` ($X = 1.5\text{ h}$ constante).

---

## 3. Checklist de Evidencias por Rol (Proyecto Final SQA 2026-2)

### 3.1 Líder General — *Freddy Alejandro Fernández Tovar*
- [x] Unificación controlada de ramas `main` y `develop` en `freddybit/sqa-project` sin conflictos.
- [x] Plan de Aseguramiento de la Calidad base (`Plantilla PAC - Equipo 11 v4.0`) y objetivos SMART de Confiabilidad.
- [ ] Aprobar y ejecutar la limpieza (`SCRUM-3/4/7`), actualización de estados y carga de `DEF-01..30` + `AF-01..RE-04` / `H-01..29` en Jira `SCRUM`.
- [ ] Garantizar la redistribución de tickets a los 5 roles y el registro individual de Worklogs (`Time Spent`) para destrabar `PEARSON-E2`.
- [ ] Consolidar el PACS final (IEEE 730, máx. 30 páginas) integrando Primer Avance, Fase Estática, Fase Dinámica, Métricas y Autoevaluación ISO 25010.

### 3.2 Analista de Pruebas y Tester — *Carlos Pinto*
- [x] Suite automatizada de **55 pruebas unitarias** de Confiabilidad (`PU-01` a `PU-55`) en Ambientes A (44), B (6) y C (5).
- [x] Informe técnico de línea base (`docs/sqa/evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md`) con `25 PASS` (`45.45%`) y `30` defectos confirmados (`DEF-01` a `DEF-30`).
- [ ] Diseñar y ejecutar **pruebas de integración** (API REST + BD) y **pruebas de sistema / E2E** (caja negra/gris, ISO/IEC/IEEE 29119) para completar el alcance dinámico.
- [ ] Registrar horas reales (Worklogs) en sus tickets asignados de Jira `SCRUM`.

### 3.3 Escriba y Auditor — *Naykarid Villegas*
- [x] Cierre documentado como `not planned` de las **7 NC rechazadas de Entrega 1** en GitHub Issues (`#12, #14, #21, #29, #30, #31, #35`) con trazabilidad a la sesión del `24/10/2026`.
- [x] Instrumentos estáticos de Entrega 1 (`Kalamo_SQA_Fase_Estatica.xlsx`, Apéndice 1) y Entrega 2 (`docs/apendices/Walkthrough.pdf`, `docs/apendices/Instrumento de inspección de código — Confiabilidad (Sistema Kálamo).pdf`).
- [ ] Corregir la inconsistencia de trazabilidad `NC-09` en `DEF-07` antes de importar defectos a Jira.
- [ ] Consolidar el informe de auditoría ISO 29119 / ISO 15289 y cerrar la bitácora de revisión humana de Iteración 2 para calcular `TR-IA-E2`.
- [ ] Publicar los anexos verificables en Confluence y registrar sus Worklogs en Jira `SCRUM`.

### 3.4 Líder de Métricas — *Cristian Barrios*
- [x] Pipeline reproducible en Python (`scripts_metricas/procesar_metricas_sqa.py`, `generar_dashboard_sqa.py`) integrado en `main` y `develop`.
- [x] Libro maestro Excel (`entregables_metricas/Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx`), informe estadístico (`Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md`), dashboard HTML y 5 gráficos PNG (Pareto, Gráfico $p$, Semáforo de 22 KPIs, Densidad, Subcaracterísticas).
- [ ] Actualizar `PEARSON-E2`, `TR-IA-E2` y `CCLC` (Backend JaCoCo cuando se habilite) al cerrarse Worklogs y bitácora de auditoría.
- [ ] Configurar el Dashboard SQA en vivo en Jira `SCRUM` (7 widgets JQL ajustando `KAL` → `SCRUM`) y registrar sus Worklogs.

### 3.5 DevOp — *Leonardo Chacón*
- [x] Workflows de GitHub Actions integrados en `main` y `develop`: `.github/workflows/sqa-unit-tests.yml` y `.github/workflows/teams-notify.yml`.
- [x] Ecosistema agéntico documentado en `.agents/` (`orquestador-sqa` + 10 skills + reglas ISO/orquestación) y script `scripts/sqa/generate_metrics.py`.
- [ ] Configurar variable de repositorio `vars.SUT_REPO_URL` (apuntando a `https://github.com/freddybit/Sistema-Kalamo.git`) y verificar corrida verde/reporte automático de `sqa-unit-tests.yml` en GitHub Actions.
- [ ] Evidenciar la integración del ecosistema agéntico + MCP (diagrama UML actualizado + conectividad Atlassian/Jira/Confluence + Teams) y registrar sus Worklogs en Jira `SCRUM`.
