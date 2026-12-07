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

### 2.2 Jira (`https://freddyfernandezat.atlassian.net` — Proyecto `SCRUM`: *Equipo 11 SQA*)

> **Sincronización ejecutada y verificada en vivo el `2026-12-06` vía API REST v3 de Jira** (cuenta vinculada `freddyfernandez.at@gmail.com`). *No se inventaron worklogs ni horas ficticias (`Time Spent = 0s` a la espera de registro humano real).*

* **Inventario actualizado en vivo en Jira `SCRUM`:** **`90` ítems** (`SCRUM-3`, `SCRUM-4`, `SCRUM-7` a `SCRUM-94`):
  * **Limpieza previa:** `SCRUM-3`, `SCRUM-4` y `SCRUM-7` en estado `Rechazado`.
  * **30 Defectos de Pruebas Unitarias (`DEF-01` a `DEF-30`):** Creados como tipo `Error` en **`SCRUM-43` a `SCRUM-72`**, redistribuidos entre los 5 roles y etiquetados con **`sin-remediar-linea-base`**.
    * **Nota de flujo de trabajo Jira:** El estado `Aprobado` en el workflow Team-Managed de `SCRUM` no tiene transiciones salientes (`transitions: []`), por lo que la API no permite reabrir `SCRUM-43..72` sin agregar primero una transición global/de reapertura en *Configuración del proyecto → Flujo de trabajo*. La etiqueta `sin-remediar-linea-base` permite filtrar con exactitud los 30 defectos abiertos por JQL para `TERN-G`.
    * **Trazabilidad `DEF-07` (`SCRUM-49`):** Pendiente de revisión por Escriba-Auditor para depurar cualquier referencia a `NC-09` (rechazada en E1, `#12`).
  * **22 Criterios de Inspección de Código (`AF-01` a `RE-04`):** **CREADOS** en Jira como tipo `Error` en **`SCRUM-73` a `SCRUM-94`** (estado inicial `Por hacer`, sprint `Fase dinamica`, prioridades según severidad) con **`38` enlaces de trazabilidad (`Relates`)** hacia `SCRUM-43`..`SCRUM-72`:
    * `AF-01..AF-06` → `SCRUM-73`..`SCRUM-78`
    * `DI-01..DI-04` → `SCRUM-79`..`SCRUM-82`
    * `TF-01..TF-08` → `SCRUM-83`..`SCRUM-90`
    * `RE-01..RE-04` → `SCRUM-91`..`SCRUM-94`
  * **29 Hallazgos Estáticos (`H-01` a `H-29`):** Los `15` códigos `H-xx` trazados en el informe de PU (`H02, H03, H06–H16, H23, H24`) ya quedan cubiertos por el enlace `SCRUM-73..94 ↔ SCRUM-43..72`; los `14` restantes del rango `H-01..H-29` requieren consolidar el listado fuente completo de inspección estática si se desean como tickets separados.

* **Redistribución aplicada entre los 5 integrantes/roles (`87` ítems activos `SCRUM-8..SCRUM-94`) y desbloqueo de `PEARSON-E2`:**
  1. **Líder General — `Freddy Alejandro Fernández Tovar`:** `16` tickets asignados (`6` tareas + `5` DEF + `5` criterios) — `0s` worklog.
  2. **Analista de Pruebas y Tester — `Carlos Enrique Pinto Abreu`:** `22` tickets asignados (`8` tareas + `11` DEF + `3` criterios) — `0s` worklog.
  3. **Escriba y Auditor — `Naykarid Villegas`:** `19` tickets asignados (`11` tareas + `4` DEF + `4` criterios) — `0s` worklog.
  4. **Líder de Métricas — `Cristian Alejandro Barrios Arnedo`:** `12` tickets asignados (`5` tareas + `5` DEF + `2` criterios) — `0s` worklog.
  5. **DevOp — `Leonardo Enrique Chacón Agraz`:** `18` tickets asignados (`5` tareas + `5` DEF + `8` criterios) — `0s` worklog.
  * **Único pendiente para destrabar `PEARSON-E2`:** Que los 5 integrantes registren sus **horas reales individuales (`Time Spent` / Worklogs)** en Jira `SCRUM` con variación efectiva ($\text{Var}(X) > 0$).

---

## 3. Checklist de Evidencias por Rol (Proyecto Final SQA 2026-2)

### 3.1 Líder General — *Freddy Alejandro Fernández Tovar*
- [x] Unificación controlada de ramas `main` y `develop` en `freddybit/sqa-project` sin conflictos.
- [x] Plan de Aseguramiento de la Calidad base (`Plantilla PAC - Equipo 11 v4.0`) y objetivos SMART de Confiabilidad.
- [x] Limpieza de tickets plantilla (`SCRUM-3/4/7`), carga de `DEF-01..30` (`SCRUM-43..72`) + `AF-01..RE-04` (`SCRUM-73..94`, 38 enlaces) y redistribución entre los 5 roles en Jira `SCRUM`.
- [ ] Habilitar transición de reapertura en el workflow de Jira `SCRUM` para pasar `SCRUM-43..72` de `Aprobado` a `Por hacer` (y añadir `Components` + `Due Dates`).
- [ ] Exigir registro individual de Worklogs (`Time Spent`) a los 5 roles para destrabar `PEARSON-E2`.
- [ ] Consolidar el PACS final (IEEE 730, máx. 30 páginas) integrando Primer Avance, Fase Estática, Fase Dinámica, Métricas y Autoevaluación ISO 25010.

### 3.2 Analista de Pruebas y Tester — *Carlos Enrique Pinto Abreu*
- [x] Suite automatizada de **55 pruebas unitarias** de Confiabilidad (`PU-01` a `PU-55`) en Ambientes A (44), B (6) y C (5).
- [x] Informe técnico de línea base (`docs/sqa/evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md`) con `25 PASS` (`45.45%`) y `30` defectos confirmados (`DEF-01` a `DEF-30`, trazados a `SCRUM-43..72`).
- [x] Tickets asignados en Jira `SCRUM` (`22` ítems: `SCRUM-11, 12, 28..33`, `11` DEF y `AF-01, AF-03, TF-04`).
- [ ] Diseñar y ejecutar **pruebas de integración** (API REST + BD) y **pruebas de sistema / E2E** (caja negra/gris, ISO/IEC/IEEE 29119) para completar el alcance dinámico.
- [ ] Registrar horas reales (Worklogs) en sus tickets asignados de Jira `SCRUM`.

### 3.3 Escriba y Auditor — *Naykarid Villegas*
- [x] Cierre documentado como `not planned` de las **7 NC rechazadas de Entrega 1** en GitHub Issues (`#12, #14, #21, #29, #30, #31, #35`) con trazabilidad a la sesión del `24/10/2026`.
- [x] Instrumentos estáticos de Entrega 1 (`Kalamo_SQA_Fase_Estatica.xlsx`, Apéndice 1) y Entrega 2 (`docs/apendices/Walkthrough.pdf`, `docs/apendices/Instrumento de inspección de código — Confiabilidad (Sistema Kálamo).pdf`).
- [x] Tickets asignados en Jira `SCRUM` (`19` ítems: `SCRUM-9, 10, 15, 18, 19, 24..27, 39, 40`, `4` DEF y `AF-04, TF-03, TF-05, TF-08`).
- [ ] Auditar la referencia `NC-09` en `DEF-07` (`SCRUM-49`) y consolidar el informe de auditoría ISO 29119 / ISO 15289 junto con la bitácora de revisión humana de Iteración 2 para calcular `TR-IA-E2`.
- [ ] Publicar los anexos verificables en Confluence y registrar sus Worklogs en Jira `SCRUM`.

### 3.4 Líder de Métricas — *Cristian Alejandro Barrios Arnedo*
- [x] Pipeline reproducible en Python (`scripts_metricas/procesar_metricas_sqa.py`, `generar_dashboard_sqa.py`) integrado en `main` y `develop`.
- [x] Libro maestro Excel (`entregables_metricas/Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx`), informe estadístico (`Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md`), dashboard HTML y 5 gráficos PNG (Pareto, Gráfico $p$, Semáforo de 22 KPIs, Densidad, Subcaracterísticas).
- [x] Tickets asignados en Jira `SCRUM` (`12` ítems: `SCRUM-14, 22, 23, 37, 38`, `5` DEF y `AF-02, DI-02`).
- [ ] Actualizar `PEARSON-E2`, `TR-IA-E2` y `CCLC` (Backend JaCoCo cuando se habilite) al cerrarse Worklogs y bitácora de auditoría.
- [ ] Configurar el Dashboard SQA en vivo en Jira `SCRUM` (7 widgets JQL ajustando `KAL` → `SCRUM`) y registrar sus Worklogs.

### 3.5 DevOp — *Leonardo Enrique Chacón Agraz*
- [x] Workflows de GitHub Actions integrados en `main` y `develop`: `.github/workflows/sqa-unit-tests.yml` y `.github/workflows/teams-notify.yml`.
- [x] Ecosistema agéntico documentado en `.agents/` (`orquestador-sqa` + 10 skills + reglas ISO/orquestación) y script `scripts/sqa/generate_metrics.py`.
- [x] Tickets asignados en Jira `SCRUM` (`18` ítems: `SCRUM-13, 20, 34, 35, 36`, `5` DEF y `DI-01, DI-03, DI-04, TF-06, TF-07, RE-01, RE-02, RE-03`).
- [ ] Configurar variable de repositorio `vars.SUT_REPO_URL` (apuntando a `https://github.com/freddybit/Sistema-Kalamo.git`) y verificar corrida y reporte automático de `sqa-unit-tests.yml` en GitHub Actions.
- [ ] Evidenciar la integración del ecosistema agéntico + MCP (diagrama UML actualizado + conectividad Atlassian/Jira/Confluence + Teams) y registrar sus Worklogs en Jira `SCRUM`.
