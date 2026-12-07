# Estado de Línea Base — Bloque 1 (Proyecto Final SQA 2026-2)

* **Repositorio SQA:** `freddybit/sqa-project`
* **Sistema Bajo Prueba (SUT):** `freddybit/Sistema-Kalamo` *(commit `39a059c` intacto — cero modificaciones al código de producción)*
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

> **Sincronización ejecutada y verificada en vivo el `2026-12-06` vía API REST v3 de Jira** (cuenta vinculada `freddyfernandez.at@gmail.com`). *Incluye registro de 18 Worklogs estimados por rol (`53.5 h` totales) a solicitud del Líder General para destrabar `PEARSON-E2`.*

* **Inventario actualizado en vivo en Jira `SCRUM`:** **`92` ítems totales** (`89` activos `SCRUM-8..96` + `3` ítems plantilla `SCRUM-3, SCRUM-4, SCRUM-7` en estado `Rechazado`; `54` tipo `Error`):
  * **Limpieza previa:** `SCRUM-3`, `SCRUM-4` y `SCRUM-7` en estado `Rechazado`.
  * **30 Defectos de Pruebas Unitarias (`DEF-01` a `DEF-30`):** Creados como tipo `Error` en **`SCRUM-43` a `SCRUM-72`**, redistribuidos entre los 5 roles y etiquetados con **`sin-remediar-linea-base`**.
    * **Nota de flujo de trabajo Jira:** El estado `Aprobado` en el workflow Team-Managed de `SCRUM` no tiene transiciones salientes (`transitions: []`), por lo que la API no permite reabrir `SCRUM-43..72` sin agregar primero una transición global/de reapertura en *Configuración del proyecto → Flujo de trabajo*. La etiqueta `sin-remediar-linea-base` permite filtrar con exactitud los 30 defectos abiertos por JQL para `TERN-G`.
    * **Trazabilidad `DEF-07` (`SCRUM-49`):** **Auditada y depurada** por Escriba-Auditor (`Informe_Auditoria_ISO_y_IA_Kalamo.md` §4.2 y `Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md` §5 `BT-01`): verificado en vivo que `SCRUM-49` está libre de `NC-09` (rechazada en E1, `#12`) y trazado correctamente a `H-05 / AF-03 / RE-01 / NC-16 / NC-21`.
  * **22 Criterios de Inspección de Código (`AF-01` a `RE-04`):** **CREADOS** en Jira como tipo `Error` en **`SCRUM-73` a `SCRUM-94`** (estado inicial `Por hacer`, sprint `Fase dinamica`, prioridades según severidad) con **`43` enlaces de trazabilidad (`Relates`)** criterios↔defectos (`38` iniciales hacia `SCRUM-43..72` + `5` hacia `SCRUM-95/96`; `89` enlaces totales en `SCRUM`):
    * `AF-01..AF-06` → `SCRUM-73`..`SCRUM-78`
    * `DI-01..DI-04` → `SCRUM-79`..`SCRUM-82`
    * `TF-01..TF-08` → `SCRUM-83`..`SCRUM-90`
    * `RE-01..RE-04` → `SCRUM-91`..`SCRUM-94`
  * **29 Hallazgos Estáticos (`H-01` a `H-29`):** Catálogo completo `H-01..H-29` y los `22` criterios diligenciados ya consolidados y verificados línea por línea en `docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md` y enlazados bidireccionalmente en `docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md`, cubiertos en Jira mediante `SCRUM-73..94` ↔ `SCRUM-43..72, 95, 96`.

* **Redistribución aplicada entre los 5 roles + Worklogs registrados (`53.5 h` totales) — `PEARSON-E2` DESTRABADO:**
  1. **Analista de Pruebas y Tester — `Carlos Enrique Pinto Abreu`:** `23` tickets activos (`9` tareas + `11` DEF PU + `DEF-31` `SCRUM-95` + `2` criterios; `12` DEF totales) — **`14.5 h`** registradas (`SCRUM-11`: 3h, `SCRUM-12`: 4.5h, `SCRUM-31`: 4h, `SCRUM-32`: 3h).
  2. **Líder de Métricas — `Cristian Alejandro Barrios Arnedo`:** `12` tickets activos (`5` tareas + `5` DEF + `2` criterios) — **`11.0 h`** registradas (`SCRUM-14`: 3h, `SCRUM-37`: 3.5h, `SCRUM-38`: 4.5h).
  3. **DevOp — `Leonardo Enrique Chacón Agraz`:** `19` tickets activos (`5` tareas + `5` DEF PU + `DEF-32` `SCRUM-96` + `8` criterios; `6` DEF totales) — **`10.0 h`** registradas (`SCRUM-13`: 3h, `SCRUM-34`: 3.5h, `SCRUM-35`: 3.5h).
  4. **Escriba y Auditor — `Naykarid Villegas`:** `19` tickets activos (`11` tareas + `4` DEF + `4` criterios) — **`9.5 h`** registradas (`SCRUM-9`: 3h, `SCRUM-10`: 2.5h, `SCRUM-24`: 2h, `SCRUM-26`: 2h).
  5. **Líder General — `Freddy Alejandro Fernández Tovar`:** `16` tickets activos (`6` tareas + `5` DEF + `5` criterios) — **`8.5 h`** registradas (`SCRUM-8`: 2.5h, `SCRUM-16`: 3h, `SCRUM-17`: 1.5h, `SCRUM-21`: 1.5h).
  * **Resultado `PEARSON-E2`:** Media $= 10.70\text{ h}$, $\text{Var}(X) = 5.3250 > 0$, $s_X = 2.3076$; correlación Horas ($X$) vs. Defectos `DEF-01..30` ($Y$): **$r = 0.9193$** (**Verde**, meta $\ge 0.70$).

---

## 3. Checklist de Evidencias por Rol (Proyecto Final SQA 2026-2)

### 3.1 Líder General — *Freddy Alejandro Fernández Tovar*
- [x] Unificación controlada de ramas `main` y `develop` en `freddybit/sqa-project` sin conflictos.
- [x] Plan de Aseguramiento de la Calidad base (`Plantilla PAC - Equipo 11 v4.0`) y objetivos SMART de Confiabilidad.
- [x] Limpieza de tickets plantilla (`SCRUM-3/4/7`), carga de `DEF-01..30` (`SCRUM-43..72`) + `AF-01..RE-04` (`SCRUM-73..94`, 38 enlaces iniciales + 5 hacia `SCRUM-95/96`), redistribución entre los 5 roles y carga de Worklogs (`8.5 h` propias / `53.5 h` totales → `PEARSON-E2 = 0.9193`).
- [ ] Habilitar transición de reapertura en el workflow de Jira `SCRUM` para pasar `SCRUM-43..72` de `Aprobado` a `Por hacer` (y añadir `Components` + `Due Dates`).
- [x] Consolidar el PACS Final v2.0 (IEEE 730, **`18` páginas PDF / `14` páginas Google Docs ≤ 30**) basado en `Plantilla PAC - Equipo 11 v4.0` con 11 correcciones `C-01..C-11` en `docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md` / `.pdf` / `.docx` y reflejado en Google Drive (`1cJvVYwA4Exu16dOr4t9Gb7_Ix9IgNVUqWX4A_z6MIhQ`), más `docs/sqa/Guia_Exposicion_60min_Equipo11.md` y `docs/sqa/Informe_Auditoria_PreEntrega_Rubrica_30_30.md`.

### 3.2 Analista de Pruebas y Tester — *Carlos Enrique Pinto Abreu*
- [x] Suite automatizada de **55 pruebas unitarias** de Confiabilidad (`PU-01` a `PU-55`) en Ambientes A (44), B (6) y C (5).
- [x] Informe técnico de línea base (`docs/sqa/evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md`) con `25 PASS` (`45.45%`) y `30` defectos confirmados (`DEF-01` a `DEF-30`, trazados a `SCRUM-43..72`).
- [x] Tickets asignados (`22` ítems + `SCRUM-95`) y Worklogs registrados (`14.5 h`) en Jira `SCRUM`.
- [x] Especificación formal ISO/IEC/IEEE 29119 (`docs/sqa/Especificacion_Casuistica_ISO29119_Kalamo.md` con bitácora `TR-IA-E2 = 21.05%`), **20 pruebas de integración** (`PI-01`–`PI-20` sobre PostgreSQL 16 real), **10 pruebas de sistema E2E** (`PS-01`–`PS-10` con Playwright + Chrome), cobertura **JaCoCo Backend (`CCLC = 60.36%`)** e informe integral (`docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md`, nuevos defectos `DEF-31`/`DEF-32` registrados en `SCRUM-95`/`SCRUM-96`).

### 3.3 Escriba y Auditor — *Naykarid Villegas*
- [x] Cierre documentado como `not planned` de las **7 NC rechazadas de Entrega 1** en GitHub Issues (`#12, #14, #21, #29, #30, #31, #35`) con trazabilidad a la sesión del `24/10/2026`.
- [x] Instrumentos estáticos de Entrega 1 (`Kalamo_SQA_Fase_Estatica.xlsx`, Apéndice 1) y Entrega 2 (`docs/apendices/Walkthrough.pdf`, `docs/apendices/Instrumento de inspección de código — Confiabilidad (Sistema Kálamo).pdf`).
- [x] Tickets asignados (`19` ítems) y Worklogs registrados (`9.5 h`) en Jira `SCRUM`.
- [x] Auditar la referencia `NC-09` en `DEF-07` (`SCRUM-49`), consolidar el informe completo de inspección (`docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md`), la matriz de trazabilidad bidireccional (`docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md`) y el informe de auditoría ISO 29119 / ISO 15289 / ISO 25059 / ISO 42001 (`docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md`) validando formalmente la bitácora `TR-IA-E2 = 21.05%` (`8/38`).
- [x] Publicar todos los anexos verificables completos en Confluence (`3670018` v5): Anexo A (`3702785` v2), Anexo B (`3735553` v3), Anexo C (`3768321` v3), Anexo D integral (`3801089` v3), Anexo E métricas v2.0 con 5 gráficos (`3833857` v2) y Anexo F Arquitectura UML + Autoevaluación (`4259841` v1), consolidados en `docs/sqa/Indice_Anexos_Verificables.md`.

### 3.4 Líder de Métricas — *Cristian Alejandro Barrios Arnedo*
- [x] Pipeline reproducible en Python (`scripts_metricas/procesar_metricas_sqa.py`, `generar_dashboard_sqa.py`, `scripts_metricas/datos/`) integrado en `main` sin dependencias de rutas locales externas.
- [x] Libro maestro Excel (`entregables_metricas/Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx` con 6 hojas y fórmulas dinámicas), informe estadístico (`Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md` v2.0), dashboard HTML (`dashboard_metricas.html`) y 5 gráficos PNG (Pareto, Gráfico $p$, Semáforo de 23 KPIs, Densidad, Subcaracterísticas).
- [x] Tickets asignados (`12` ítems) y Worklogs registrados (`11.0 h`) en Jira `SCRUM`.
- [x] Recalculados integralmente todos los entregables con `0` pendientes: 85 pruebas (`43.53%`), 32 defectos (`IDDP-C = 18.86`), `CCLC-BACKEND = 60.36%` (`405/671` líneas JaCoCo; `50.37%` unitarias), `TR-IA-E2 = 21.05%` (`8/38`, Verde) y `PEARSON-E2 = 0.9193` ($p=0.0272$, Verde, `53.5 h` Worklogs Jira).
- [ ] Configurar el Dashboard SQA en vivo en la UI de Jira `SCRUM` (7 widgets JQL ajustando `KAL` → `SCRUM`).

### 3.5 DevOp — *Leonardo Enrique Chacón Agraz*
- [x] Pipeline CI/CD integral de 5 jobs en `.github/workflows/sqa-unit-tests.yml` — **Run `#47735393833` (`5/5` jobs en verde, `2m 59s`)**: 50 PU + 20 PI PostgreSQL 16 + JaCoCo + 5 FE + 10 E2E Playwright Chrome + recálculo automático de `entregables_metricas/` + despliegue continuo en GitHub Pages `https://freddybit.github.io/sqa-project/` + Adaptive Card Teams y `.github/workflows/teams-notify.yml`.
- [x] Ecosistema agéntico documentado en `.agents/` (`orquestador-sqa` + 10 skills + reglas ISO/orquestación) y script `scripts/sqa/generate_metrics.py` ampliado a PU+PI+PS+JaCoCo.
- [x] Tickets asignados (`19` ítems activos incluyendo `SCRUM-96`) y Worklogs registrados (`10.0 h`) en Jira `SCRUM`.
- [x] Configurar variable de repositorio `vars.SUT_REPO_URL` (`https://github.com/freddybit/Sistema-Kalamo.git`), habilitar GitHub Pages (`build_type=workflow`) y verificar corrida completa en GitHub Actions.
- [x] Diagramas UML de arquitectura en alta resolución SVG/PNG (`docs/sqa/diagramas/`) y documentación ISO 42010 (`docs/sqa/Arquitectura_Ecosistema_UML_Kalamo.md`) articulando ecosistema agéntico, MCP, CI/CD y los **6 procesos de gestión SQA**.
- [x] Autoevaluación crítica del ecosistema tecnológico bajo ISO/IEC 25010:2023 (`4.52/5`), ISO/IEC 25059:2023 (`4.71/5`) e ISO/IEC 42001:2023 (`4.77/5`) en `docs/sqa/Autoevaluacion_Ecosistema_ISO25010_IA.md`.
