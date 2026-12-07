# Autoevaluación del Ecosistema Tecnológico y Agéntico SQA (ISO/IEC 25010 + Estándares de IA)

---

## 0. Metadatos de Control Documental (ISO/IEC/IEEE 15289:2019 §7.6)

| Campo Normativo | Valor Verificado |
| :--- | :--- |
| **Identificador del Documento** | `SQA-INF-AEV-005` |
| **Título** | Autoevaluación Crítica del Ecosistema Tecnológico y Agéntico SQA bajo ISO/IEC 25010:2023, ISO/IEC 25059:2023 e ISO/IEC 42001:2023 |
| **Versión / Estado** | `v1.0` — **Entregable Oficial DevOp & Gobernanza / Anexo F (Confluence)** |
| **Fecha de Emisión** | `2026-12-06` |
| **Organización Emisora** | Equipo 11 SQA — UCAB 2026-2 |
| **Objeto Evaluado (Sujeto de Autoevaluación)** | **Ecosistema Tecnológico SQA** en `freddybit/sqa-project`: Ecosistema Agéntico (`orquestador-sqa` + 10 skills), conectores MCP/API/CLI (GitHub, Jira/Confluence, Google Drive, Teams), Pipeline CI/CD (`.github/workflows/`), Motor de Métricas (`scripts_metricas/`) y Dashboard en vivo (`GitHub Pages`). *(Nota: No evalúa al SUT `Sistema-Kalamo`, sino al propio sistema de aseguramiento de calidad construido por el equipo.)* |
| **Estándares Aplicados** | ISO/IEC 25010:2023 (9 características de calidad de producto), ISO/IEC 25059:2023 (Calidad de Sistemas con IA), ISO/IEC 42001:2023 (Sistema de Gestión de IA), ISO/IEC/IEEE 15289:2019 (§7.6), IEEE Std 730-2014 |
| **Tickets Jira Asociados (`SCRUM`)** | `SCRUM-13`, `SCRUM-34`, `SCRUM-35`, `SCRUM-36`, `SCRUM-96` |
| **Autor Principal y Validación** | **Leonardo Enrique Chacón Agraz** (Rol: **DevOp** \| Apoyo agéntico: `devops-cicd`) \| **Revisión de Auditoría:** Naykarid Villegas (`auditor-iso`) |

---

## 1. Propósito, Alcance y Rúbrica de Madurez (Escala 1–5)

En cumplimiento de la Sección §9 (*"Reflexión sobre el ecosistema orientada por una autoevaluación sustentada en las características de calidad de producto"*) y §13 (*"El líder de tecnología, ahora Devop, debe autoevaluar su ecosistema con base en la ISO/IEC/IEEE 25010 y también con base ahora en las de IA para poder incorporar agentes"*) de `proyecto final sqa 2026-2.docx`, se ejecuta una autoevaluación empírica, trazable y autocrítica del ecosistema tecnológico implementado.

### Escala de Puntuación Objetiva (1 a 5)

| Puntaje | Nivel de Madurez | Criterio Operacional |
| :---: | :--- | :--- |
| **5** | **Optimizado** | Automatización completa end-to-end, evidencia verificable sin brechas operativas y monitoreo continuo en tiempo real. |
| **4** | **Gestionado y Medido** | Operación automatizada y trazable en el repositorio/ecosistema, con brechas menores acotadas y documentadas. |
| **3** | **Definido** | Estandarizado documentalmente y funcional, aunque requiere pasos manuales o ajustes parciales entre herramientas. |
| **2** | **Inicial / Parcial** | Herramientas conectadas de forma aislada, con automatización incompleta o ausencia de verificación sistemática. |
| **1** | **Inexistente / Ad-hoc** | Sin evidencia reproducible o proceso puramente manual sin trazabilidad. |

---

## 2. Autoevaluación bajo ISO/IEC 25010:2023 (9 Características de Producto)

La siguiente matriz evalúa las **9 características vigentes de ISO/IEC 25010:2023** (*Adecuación Funcional, Eficiencia de Desempeño, Compatibilidad, Capacidad de Interacción, Confiabilidad, Seguridad, Mantenibilidad, Flexibilidad y Protección*) sobre la infraestructura SQA real:

| # | Característica ISO/IEC 25010:2023 | Subcaracterísticas Evaluadas | Puntaje (1–5) | Evidencias Verificables en `sqa-project` | Brechas Honestas Identificadas |
| :-: | :--- | :--- | :---: | :--- | :--- |
| **1** | **Adecuación Funcional** | Completitud, Corrección y Pertinencia funcional | **4.8 / 5.0** | • Los `1 + 10` agentes en `.agents/skills/` cubren las 3 fases (Estática, Dinámica, Métricas/PACS) y los `6` procesos de gestión SQA.<br>• `85` pruebas automatizadas (`55` PU + `20` PI + `10` PS), `23` KPIs sin pendientes (`0` estimaciones) y `6` anexos en Confluence (`3670018`, A–F). | • La creación de dashboards visuales dentro de la UI de Jira (`7` widgets JQL) requiere configuración manual por limitación de la API pública de Jira Team-Managed. |
| **2** | **Eficiencia de Desempeño** | Comportamiento temporal, Utilización de recursos y Capacidad | **4.3 / 5.0** | • Jobs paralelos en GitHub Actions (`backend-unit-integration`, `frontend-unit`, `system-e2e`) reducen el ciclo completo.<br>• Caché Maven (`pom.xml`) y npm (`package-lock.json`); ejecución unitaria completa en `< 60 s` (`run #47728760924`) y pipeline integral de 5 jobs en `2m 59s` (`run #47735393833`). | • El Job 3 (`system-e2e`) compila `Sistema-Kalamo` desde cero en cada corrida (~2–3 min) porque el SUT es clonado en limpio sin caché de artefacto compilado. |
| **3** | **Compatibilidad** | Coexistencia e Interoperabilidad | **4.6 / 5.0** | • Interoperabilidad probada entre `GitHub` (`gh`), `Atlassian REST v3` (`Jira SCRUM` + `Confluence`), `Google Drive` (`gdrive`), `Microsoft Teams` (Adaptive Cards 1.4), `PostgreSQL 16` y `Playwright/Chrome`.<br>• Coexistencia total sobre Linux Ubuntu 24.04 y runners GitHub sin modificar `Sistema-Kalamo`. | • En el Corte 1 (`05/12`), `procesar_metricas_sqa.py` dependía de rutas Windows (`C:\Users\Asus\Downloads`); brecha **resuelta** en v2.0 mediante `scripts_metricas/datos/`. |
| **4** | **Capacidad de Interacción** *(Usabilidad)* | Reconocibilidad de idoneidad, Operabilidad, Protección contra errores de usuario, Estética | **4.5 / 5.0** | • `dashboard_metricas.html` publicado en `GitHub Pages` con filtros por entrega/tipo/semáforo, toggle Pareto (módulos/criterios), toggle Pearson (Worklogs vs. suites), tablas y contraste oscuro accesible.<br>• Libro Excel maestro con formato condicional semafórico y `5` gráficos HD (200 DPI). | • El dashboard HTML depende de CDN (`chart.js`) para los gráficos interactivos dinámicos (mitigado con banner offline y los 5 PNG estáticos en `entregables_metricas/graficos/`). |
| **5** | **Confiabilidad** | Madurez, Disponibilidad, Tolerancia a fallos y Recuperabilidad | **4.4 / 5.0** | • `procesar_metricas_sqa.py` maneja varianza cero (`PEARSON-E1`) y fallos de red Jira con fallback determinista al snapshot versionado.<br>• Pipeline CI/CD usa `if: always()` para generar métricas y subir evidencias incluso cuando las pruebas sobre el SUT fallan (`48/85` fallos esperados).<br>• `-Duser.timezone=UTC` elimina flakiness por zona horaria. | • En Jira `SCRUM`, los 30 defectos `SCRUM-43..72` quedaron bloqueados en estado `Aprobado` por ausencia de transición saliente en el workflow Team-Managed (mitigado con la etiqueta `sin-remediar-linea-base`). |
| **6** | **Seguridad** | Confidencialidad, Integridad, No repudio, Responsabilidad y Autenticidad | **4.3 / 5.0** | • Cero secretos en Git: uso estricto de `secrets.TEAMS_WEBHOOK_URL`, `secrets.SUT_TOKEN`, `$ATLASSIAN_API_TOKEN` vía proxy seguro y `git status` limpio en `Sistema-Kalamo`.<br>• Inmutabilidad del SUT verificada (`0` commits propios en `freddybit/Sistema-Kalamo`).<br>• Independencia de auditoría (`auditor-iso` vs. `automatizador-pruebas`). | • No se ha habilitado todavía un workflow automático de escaneo SAST/Secret-Scanning (ej. CodeQL o Gitleaks) ni rotación automatizada de tokens en cada sprint. |
| **7** | **Mantenibilidad** | Modularidad, Reusabilidad, Analizabilidad, Capacidad de modificación y Capacidad de prueba | **4.6 / 5.0** | • Arquitectura desacoplada en `.agents/skills/<agente>/SKILL.md`, `.agents/rules/*.md` y scripts parametrizados por CLI (`generate_metrics.py`, `procesar_metricas_sqa.py`, `generar_dashboard_sqa.py`, `render_uml_diagrams.py`, `publish_confluence_annexes.py`).<br>• JaCoCo aplicado vía CLI sin alterar `pom.xml`. | • Faltan pruebas unitarias (`pytest`) que validen automáticamente los propios scripts Python de métricas ante esquemas XML/CSV malformados. |
| **8** | **Flexibilidad** *(Portabilidad)* | Adaptabilidad, Instalabilidad y Reemplazabilidad | **4.5 / 5.0** | • `sqa-unit-tests.yml` acepta `sut_repo_url` y `sut_ref` vía `workflow_dispatch` o `vars.SUT_REPO_URL`, permitiendo auditar cualquier rama o commit del SUT.<br>• `requirements.txt` y `e2e/package-lock.json` garantizan reproducibilidad entre entorno local y GitHub Actions. | • El arranque del frontend en E2E asume `REACT_APP_API_URL` por defecto (`localhost:8080`, heredado de `api.js` del SUT), limitando despliegue E2E contra hosts remotos sin proxy reverso. |
| **9** | **Protección** *(Safety)* | Restricción operacional, Prevención de riesgos y Recuperación segura | **4.7 / 5.0** | • Aislamiento estricto de ejecución: copia en `./sut` (CI) o `/tmp/kalamo-sut-run` (local) + base de datos PostgreSQL efímera en contenedor Docker (`kalamodb`).<br>• Reglas de aislamiento de workspaces (`orchestration-protocol.md §2`) evitan sobrescritura concurrente entre agentes.<br>• Puertas humanas obligatorias (`Gate E1/E2`). | • No existe validación automatizada de *dry-run* antes de escrituras masivas en Jira/Confluence dentro de los scripts CLI (mitigado por validación XHTML previa en `publish_confluence_annexes.py` y pausas humanas). |

**Promedio Global ISO/IEC 25010 del Ecosistema SQA:** **`4.52 / 5.00` (`90.44%` — Nivel Gestionado y Medido hacia Optimizado)**

---

## 3. Autoevaluación bajo Estándares de Sistemas con IA (ISO/IEC 25059 e ISO/IEC 42001)

### 3.1 Calidad de Producto y de Uso de IA — ISO/IEC 25059:2023

| Dimensión | Característica ISO/IEC 25059 | Puntaje (1–5) | Evidencia Verificada en el Ecosistema | Brecha / Riesgo Residual |
| :--- | :--- | :---: | :--- | :--- |
| **Producto IA** | **Exactitud Funcional** | **4.6** | Todo caso/hallazgo propuesto por IA se contrasta contra oráculos deterministas: compilación real, PostgreSQL 16, Chrome headless y citas `archivo:línea`. Errores de IA (`8` rechazados, `4` modificados) interceptados pre-ejecución. | Posibles falsos negativos en módulos del SUT sin pruebas explícitas aún (Frontend legacy muerto). |
| **Producto IA** | **Completitud Funcional** | **4.8** | `11` skills (`1` orquestador + `10` agentes) cubren integralmente los `22` criterios `AF..RE`, `41` celdas WT, `85` pruebas, `23` KPIs, UML y PACS IEEE 730. | `redactor-pacs` integrado en `PACS_Final_Sistema_Kalamo_Equipo11.md` (`≤ 30 págs` PDF). |
| **Producto IA** | **Controlabilidad por el Usuario** | **4.9** | Puertas *Human-in-the-Loop* activas: Fase 2B en Jira pausada hasta aprobación humana, rechazo explícito de `7/33` NC (E1) y `8/38` casos (E2), `0` modificaciones permitidas sobre `Sistema-Kalamo`. | Dependencia de disciplina humana para no aprobar por fatiga de revisión en lotes grandes. |
| **Producto IA** | **Transparencia y Explicabilidad** | **4.7** | Cada artefacto registra trazabilidad (`SCRUM-xx`, `archivo:línea`, fórmula IEEE 1061, justificación nominal de rechazo en `BRH-01..38`). Regla anti-alucinación estricta en `AGENTS.md`. | Los prompts base de skills podrían versionar hashes de conversación/sesión para auditoría forense automatizada. |
| **Producto IA** | **Robustez y Confiabilidad** | **4.4** | Scripts Python toleran `Var(X)=0` (`PEARSON-E1`), salidas faltantes y fallback offline; pruebas fijan UTC y latencia determinista (`350 ms`). | Validación de entradas en scripts aún sin suite `pytest` dedicada. |
| **Producto IA** | **Seguridad y Protección IA** | **4.6** | Tokens nunca impresos en logs/prompts (`$ATLASSIAN_API_TOKEN`, GitHub Secrets); respeto íntegro a autoría previa (`CONTRATO DE CONFIDENCIALIDAD`). | Falta política automática de detección de PII/secretos en commits mediante `pre-commit` o GitHub Action. |
| **Calidad en Uso IA** | **Efectividad y Eficiencia** | **4.8** | Aceleración verificable manteniendo rigor: `85` pruebas en 3 niveles, `23` KPIs, `92` ítems Jira (`89` activos) con `43` enlaces `Relates` criterios↔defectos (`89` totales) y `6` anexos Confluence trazados con `ITBED = 100%`. | Curva inicial de aprendizaje de los 5 integrantes sobre MCP/CLIs requirió coordinación de `orquestador-sqa`. |
| **Calidad en Uso IA** | **Ausencia de Riesgo (*Automation Bias*)** | **4.9** | Mitigación cuantificada: **`TR-IA-E1 = 21.21%` (`7/33`)** y **`TR-IA-E2 = 21.05%` (`8/38`)**, más `TIH-IA-E2 = 31.58%` (`12/38`), manteniendo la tasa dentro de la banda saludable `10%–30%`. | Requiere sostener la revisión nominal en Ciclo 2 si el equipo remedia el SUT y regenera casuística. |
| **Calidad en Uso IA** | **Cobertura de Contexto** | **4.7** | Adaptación exacta a contexto UCAB 2026-2 (SUT Spring Boot 3.5.7 / React 19 / PostgreSQL 16, límite 30 págs PACS, Jira `SCRUM`). | Cambios futuros de stack en el SUT requerirían actualizar `AGENTS.md` y `.agents/skills/`. |

**Promedio Global ISO/IEC 25059:2023:** **`4.71 / 5.00` (`94.22%`)**

### 3.2 Sistema de Gestión de IA — ISO/IEC 42001:2023 (Evolución E1 → E2)

| Cláusula ISO/IEC 42001 | Control Evaluado | Puntaje (1–5) | Evolución Verificada (Iteración 1 → Iteración 2) |
| :--- | :--- | :---: | :--- |
| **Cláusula 4 — Contexto y Alcance** | Delimitación de roles humanos (5) vs. agentes (1+10) | **4.8** | Consolidado en `AGENTS.md` y `CONTRATO DE CONFIDENCIALIDAD Y USO ÉTICO`. |
| **Cláusula 5 — Liderazgo y Política IA** | Mandato de revisión humana obligatoria | **4.9** | Regla formal `.agents/rules/iso-standards-and-traceability.md §3` aplicada en todas las fases. |
| **Cláusula 6 — Planificación y Riesgos IA** | Mitigación de alucinaciones, *flakiness* y conflictos | **4.6** | Aislamiento de workspaces + banda de control `10%–30%` para `TR-IA` + saneamiento `DEF-07` (`NC-09`). |
| **Cláusula 7 — Soporte y Competencias** | Documentación de skills, normas y conectores MCP | **4.7** | `11` skills, `5` guías ISO/IEEE en `.agents/references/` y scripts reproducibles sin rutas locales. |
| **Cláusula 8 — Operación (A.6 / A.7)** | Integridad de datos fuente y separación SUT vs. SQA | **4.8** | Cero estimaciones inventadas (`05/12` mantuvo pendientes hasta contar con worklogs y `BRH` reales). |
| **Cláusula 9 — Evaluación del Desempeño** | Auditoría independiente y métricas de uso de IA | **4.9** | De conteo simple (`TR-IA-E1 = 21.21%`) a bitácora nominal individualizada `BRH-01..38` (`TR-IA-E2 = 21.05%`). |
| **Cláusula 10 — Mejora Continua** | Cierre de brechas entre iteraciones | **4.7** | **E1→E2:** Se corrigió `PEARSON-E1` (Var=0) exigiendo worklogs reales (`PEARSON-E2 = 0.9193`), se integró JaCoCo (`60.36%`) y se automatizó Pages + Teams. |

**Promedio Global ISO/IEC 42001:2023:** **`4.77 / 5.00` (`95.43%`)**

---

## 4. Análisis Crítico del Ecosistema (FODA)

| Fortalezas (Internas) | Debilidades (Internas) |
| :--- | :--- |
| 1. **Trazabilidad total (`ITBED = 100%`)** sin ítems huérfanos entre requisitos, hallazgos, casos ISO 29119, tickets Jira `SCRUM`, CI/CD y Confluence.<br>2. **Cero intrusión al SUT:** Pruebas en 3 niveles y JaCoCo ejecutados sin alterar producción ni `pom.xml`.<br>3. **Gobernanza IA medible y defendible:** `TR-IA-E1 = 21.21%` y `TR-IA-E2 = 21.05%` con bitácora nominal `BRH-01..38`.<br>4. **Monitoreo automatizado en vivo:** GitHub Actions recalcula `entregables_metricas/`, despliega `GitHub Pages` y notifica a `Teams`. | 1. **Workflow Team-Managed en Jira `SCRUM`:** El estado `Aprobado` carece de transición saliente hacia `Por hacer` (`SCRUM-43..72`), obligando a filtrar defectos abiertos mediante la etiqueta `sin-remediar-linea-base`.<br>2. **Falta de pruebas unitarias propias (`pytest`)** sobre los parsers Python (`generate_metrics.py`, `procesar_metricas_sqa.py`).<br>3. **Falta de SAST automatizado en CI** (ej. CodeQL / Gitleaks) sobre el repositorio SQA y el SUT. |

| Oportunidades (Externas) | Amenazas (Externas) |
| :--- | :--- |
| 1. **Ciclo 2 de Remediación en `Sistema-Kalamo`:** Cuando el equipo de desarrollo aplique las Olas 1 y 2, el mismo pipeline validará automáticamente la subida de `TAPD` (`43.53% → ≥95%`) y `CCLC-BACKEND` (`60.36% → ≥70%`).<br>2. **Reutilización institucional (UCAB):** La arquitectura `1+10` con MCP y GitHub Pages es portable vía `vars.SUT_REPO_URL` a cualquier proyecto Spring Boot + React. | 1. **Cambios en límites/permisos de APIs externas** (Atlassian Cloud rate limits o expiración de tokens OAuth/API).<br>2. **Sesgo de automatización (*automation bias*)** si en futuros ciclos se relaja la revisión humana de propuestas de IA por exceso de confianza en los agentes. |

---

## 5. Plan de Mejora Continua Priorizado del Ecosistema

| Horizonte | ID | Brecha Atendida | Acción Técnica Concreta | Responsable | Criterio de Verificación |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Corto Plazo** *(Antes de entrega `14/12/2026`)* | **`MC-01`** | Flujo Jira `SCRUM-43..72` sin transición saliente (`AUD-29119-02`) | Agregar transición global hacia `Por hacer` en *Configuración del proyecto → Flujo de trabajo* de Jira `SCRUM` y añadir `Due Dates`. | Líder General (`Freddy Fernández`) | `SCRUM-43..72` en estado `Por hacer` en JQL vivo. |
| **Corto Plazo** | **`MC-02`** | Dashboard Jira (7 widgets JQL) y cierre PACS `≤ 30 págs` | Configurar los 7 widgets JQL en Jira ajustando `KAL → SCRUM` (PACS final IEEE 730 y PDF `≤ 30 págs` ya completados y validados en `AC-01`). | Líder de Métricas + `redactor-pacs` | Captura verificada de Dashboard Jira + PACS PDF `≤ 30 págs` (Completado). |
| **Mediano Plazo** *(Ciclo 2)* | **`MC-03`** | Ausencia de SAST y pruebas unitarias de los scripts SQA | Incorporar job `gitleaks`/`codeql` y suite `pytest` para validar parsers `generate_metrics.py` y `procesar_metricas_sqa.py` en cada PR. | DevOp (`devops-cicd`) | Job `sqa-self-check` en verde en GitHub Actions. |
| **Mediano Plazo** | **`MC-04`** | Refresco en vivo de worklogs Jira desde GitHub Actions | Configurar secret opcional `ATLASSIAN_API_TOKEN` en GitHub Actions para ejecutar `procesar_metricas_sqa.py --live-jira` en cada corrida nocturna. | DevOp + Líder de Métricas | `live_jira_refreshed: true` en artefacto JSON de CI. |
| **Largo Plazo** | **`MC-05`** | Regresión continua tras remediación del SUT | Habilitar Quality Gate bloqueante (`exit 1` si `TAPD < 95%` o `CCLC < 70%`) una vez aplicadas las Olas 1 y 2 sobre `Sistema-Kalamo`. | Equipo 11 SQA | Semáforo global del SUT en Verde tras regresión. |

---

## 6. Conclusión de la Autoevaluación

El ecosistema tecnológico construido alcanza una madurez consolidada de **`4.52 / 5.00` bajo ISO/IEC 25010**, **`4.71 / 5.00` bajo ISO/IEC 25059** y **`4.77 / 5.00` bajo ISO/IEC 42001**, demostrando con evidencia reproducible que **la calidad del sistema de aseguramiento SQA es alta, trazable y auditada**, precisamente porque fue capaz de exponer de manera objetiva y sin sesgos (`TR-IA-E2 = 21.05%`, `ITBED = 100%`) las `32` fallas críticas del sistema bajo prueba (`Sistema-Kalamo`) sin alterar una sola línea de su código productivo.

---

### Historial de Cambios
| Versión | Fecha | Responsable | Descripción |
| :---: | :---: | :--- | :--- |
| `1.0` | `2026-12-06` | Leonardo Enrique Chacón Agraz (`devops-cicd`) | Emisión inicial completa de la autoevaluación bajo ISO/IEC 25010:2023, ISO/IEC 25059:2023 e ISO/IEC 42001:2023. |
