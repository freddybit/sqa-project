# Informe Completo de Auditoría Normativa (ISO/IEC/IEEE 29119, 15289) y Gobernanza de IA (ISO/IEC 25059, 42001) — Sistema Kálamo

---

## 0. Metadatos de Control Documental y Certificación de Independencia (ISO/IEC/IEEE 15289:2019 §7.6 y §10.17)

| Campo Normativo | Valor Verificado |
| :--- | :--- |
| **Identificador del Documento** | `SQA-INF-AUD-003` |
| **Título** | Informe Completo de Auditoría ISO/IEC/IEEE 29119, ISO/IEC/IEEE 15289, Calidad de Uso de IA (ISO/IEC 25059 / ISO/IEC 42001) y Bitácora Auditable `TR-IA-E2` |
| **Versión / Estado** | `v2.0` — **Aprobado por Auditoría / Publicado en Anexo C (Confluence `3768321`)** |
| **Fecha de Emisión** | `2026-12-06` |
| **Organización Emisora** | Equipo 11 SQA — UCAB 2026-2 (Proyecto Final de Aseguramiento de la Calidad del Software) |
| **Sistema Bajo Prueba (SUT)** | Sistema Kálamo (`freddybit/Sistema-Kalamo`, commit `39a059c` — intacto, `0` modificaciones) |
| **Repositorio SQA Auditado** | `freddybit/sqa-project` |
| **Estándares Evaluados** | ISO/IEC/IEEE 15289:2019 (§7.6, §10.17, §10.50, §10.62, §10.74), ISO/IEC/IEEE 29119-1:2022 / 29119-3 / 29119-4, ISO/IEC 25059:2023 (Calidad de Sistemas con IA), ISO/IEC 42001:2023 (Gestión de IA), IEEE Std 730-2014 (§4.1, §5.3.6, §5.4, §5.5) e IEEE Std 1028-2008 |
| **Tickets Jira Asociados (`SCRUM`)** | `SCRUM-10`, `SCRUM-19`, `SCRUM-26`, `SCRUM-27`, `SCRUM-49`, `SCRUM-73` a `SCRUM-96` |
| **Auditora Responsable** | **Naykarid Villegas** (Rol: **Escriba y Auditor** \| Apoyo agéntico: `auditor-iso` bajo control humano) |

### Declaración Formal de Independencia del Auditor (ISO/IEC/IEEE 15289 §10.17 & IEEE Std 730 §4.1 / §5.3.6)

En cumplimiento de **IEEE Std 730-2014 (cláusulas 4.1 y 5.3.6)** e **ISO/IEC/IEEE 15289:2019 (cláusula 10.17)**, la auditoría de conformidad normativa y la validación de la bitácora de rechazo de salidas de IA fueron dirigidas por **Naykarid Villegas (Escriba y Auditor)** con independencia funcional respecto a:
1. Los autores originales del SUT (`freddybit/Sistema-Kalamo`), cuyo código permaneció intacto.
2. El diseño y codificación automatizada de las suites dinámicas (`automatizador-pruebas` / **Carlos Enrique Pinto Abreu**), los scripts estadísticos (`agente-metricas` / **Cristian Alejandro Barrios Arnedo**) y los workflows CI/CD (`devops-cicd` / **Leonardo Enrique Chacón Agraz**).
3. Los artefactos generados preliminarmente por los agentes de IA de `.agents/skills/`, garantizando separación objetiva entre quien genera el entregable y quien audita su conformidad documental, trazabilidad y veracidad contra el código real.

---

## 1. Resumen Ejecutivo y Triple Dictamen de Auditoría

| Eje Auditado | Alcance Verificado | Dictamen Oficial | Indicador Clave |
| :--- | :--- | :---: | :--- |
| **1. Proceso y Documentación SQA** *(ISO 15289 / ISO 29119 / IEEE 730)* | 8 familias de artefactos SQA de E1 y E2 (`Inspección`, `Walkthrough/Trazabilidad`, `Casuística 29119`, `Unitarias`, `Dinámicas Integrales`, `Métricas`, `Línea Base`, `PACS Final`). | **CONFORME (OBSERVACIONES RESUELTAS)** | `8/8` familias verificables; `AUD-15289-02/03/04` y `AUD-29119-01/03` cerradas; `AUD-29119-02` mitigada (`sin-remediar-linea-base`). |
| **2. Gobernanza y Calidad de Uso de IA** *(ISO/IEC 25059 / ISO/IEC 42001)* | Ecosistema agéntico (`orquestador-sqa` + 10 skills + reglas `.agents/rules/`) y **Bitácora Humana Iteración 2 (`BRH-01`–`BRH-38`)**. | **CONFORME (CONTROL HUMANO EFECTIVO)** | **`TR-IA-E2 = 21.05%` (`8 / 38`)** — **Verde** (dentro de banda `10%–30%`); intervención humana total **`31.58%` (`12 / 38`)**. |
| **3. Producto SUT (`Sistema-Kalamo`)** *(ISO/IEC 25010 — Confiabilidad)* | 22 criterios `AF..RE`, 41 celdas Walkthrough, 85 pruebas dinámicas (`PU + PI + PS`), cobertura JaCoCo/Jest. | **NO CONFORME (RIESGO CRÍTICO)** | `ICCC-INS = 0.00%`, `ICCC-WT = 2.44%`, `TAPD = 43.53%` (`37/85`; Unitarias `45.45%`, Int. `35.00%`, E2E `50.00%`), `CCLC-BACKEND = 60.36%`, `32` defectos confirmados. |

---

## 2. Alcance, Criterios y Catálogo de Artefactos Auditados

La auditoría evaluó el ciclo completo de aseguramiento (Fase Estática documental, Inspección y Walkthrough de código, Fase Dinámica y Métricas) verificando los siguientes **8 artefactos / repositorios de evidencia**:

| ID | Artefacto / Repositorio Auditado | Cláusula ISO 15289 Aplicable | Tickets Jira | Estado de Publicación (Confluence / Repo) |
| :---: | :--- | :---: | :---: | :--- |
| **`ART-01`** | [`docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md`](./Informe_Inspeccion_Codigo_Kalamo.md) + [`Instrumento...pdf`](../apendices/Instrumento%20de%20inspecci%C3%B3n%20de%20c%C3%B3digo%20%E2%80%94%20Confiabilidad%20%28Sistema%20K%C3%A1lamo%29.pdf) | §7.6, §10.50 | `SCRUM-8, 17, 22, 23, 73..94` | **Aprobado** — Anexo A (`3702785`) |
| **`ART-02`** | [`docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md`](./Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md) + [`Walkthrough.pdf`](../apendices/Walkthrough.pdf) | §7.6, §10.50 | `SCRUM-9, 18, 24, 25` | **Aprobado** — Anexo B (`3735553`) |
| **`ART-03`** | [`docs/sqa/Especificacion_Casuistica_ISO29119_Kalamo.md`](./Especificacion_Casuistica_ISO29119_Kalamo.md) | §7.6, §10.62 | `SCRUM-11, 28, 29, 30` | **Aprobado** — Anexo D (`3801089`) |
| **`ART-04`** | [`docs/sqa/evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md`](./evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md) | §7.6, §10.62, §10.74 | `SCRUM-12, 31, 43..72` | **Aprobado con Obs. (`AUD-15289-01`)** — Anexo D (`3801089`) |
| **`ART-05`** | [`docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md`](./evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md) + CSVs JaCoCo + `e2e-results.json` | §7.6, §10.62, §10.74 | `SCRUM-12, 32, 33, 95, 96` | **Aprobado** — Anexo D (`3801089`) |
| **`ART-06`** | [`entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md`](../../entregables_metricas/Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md) (`v2.0`) + Excel `.xlsx` + JSON + HTML | §7.6, §10.17 | `SCRUM-14, 37, 38` | **Aprobado (`AUD-15289-02` Resuelta)** — Anexo E (`3833857`) |
| **`ART-07`** | [`docs/sqa/estado_linea_base_final.md`](./estado_linea_base_final.md) + Jira `SCRUM-3..96` + GitHub Issues `#4..#36` | §7.6, §10.74 | `SCRUM-3..96` | **Aprobado** (soporte de gobernanza) |
| **`ART-08`** | Ecosistema Agéntico (`AGENTS.md`, `.agents/rules/*.md`, `.agents/skills/*/SKILL.md`, `.github/workflows/*.yml`) + [`PACS_Final_Sistema_Kalamo_Equipo11.md`](./PACS_Final_Sistema_Kalamo_Equipo11.md) | §7.3, §7.6 | `SCRUM-13, 16, 20, 34..36, 41, 42` | **Aprobado (`AUD-15289-04` Resuelta)** — Raíz `3670018` & Anexo F (`4259841`) |

---

## 3. Sección A — Auditoría de Conformidad ISO/IEC/IEEE 15289:2019

### 3.1 Verificación contra los 12 Elementos de Informe (§7.6) y Cláusulas Específicas (§10)

| Elemento Obligatorio ISO 15289 (§7.6 / §10) | `ART-01` Inspección | `ART-02` Trazabilidad | `ART-03` Casuística | `ART-04` Pruebas Unit. | `ART-05` Dinámicas | `ART-06` Métricas | `ART-07` Línea Base |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Fecha de emisión y estado (*Draft/Approved*)** | Cumple | Cumple | Cumple | Parcial (`sin estado`) | Cumple | Cumple | Cumple |
| **2. Alcance (*Scope*)** | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple |
| **3. Organización emisora** | Cumple | Cumple | Cumple | Parcial (implícita) | Cumple | Cumple | Cumple |
| **4. Contribuidores / Autores y Roles** | Cumple | Cumple | Cumple | Parcial (sin bloque roles) | Cumple | Cumple | Cumple |
| **5. Resumen ejecutivo (*Summary*)** | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple |
| **6. Introducción (propósito, audiencia)** | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple |
| **7. Contexto y supuestos (*Assumptions*)** | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple |
| **8. Cuerpo y métodos de análisis/prueba** | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple |
| **9. Conclusiones y recomendaciones** | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple (Plan §6) | Cumple |
| **10. Referencias y bibliografía** | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple | Cumple |
| **11. Glosario (si aplica)** | Cumple | N/A | N/A | N/A | N/A | N/A | N/A |
| **12. Historial de cambios (*Change History*)** | Cumple | Cumple | Parcial (versión única) | Omisión (`AUD-15289-01`) | Parcial (corte único) | Cumple (`v2.0` actualizado) | Cumple |
| **Cláusula §10 específica (§10.17 / §10.50 / §10.62 / §10.74)** | **Cumple (§10.50)** | **Cumple (§10.50)** | **Cumple (§10.62)** | **Parcial (§10.62)** | **Cumple (§10.62/10.74)** | **Cumple (§10.17)** | **Cumple (§10.74)** |

### 3.2 Observaciones Documentales Registradas bajo ISO/IEC/IEEE 15289

1. **`AUD-15289-01` (Menor — `ART-04`):** `Informe_Resultados_Pruebas_Unitarias_Kalamo.md:8-9` registra la ruta local Windows de captura (`c:\Users\Asus\Downloads\Sistema-Kalamo-main\...`) con nota `"sin directorio .git"`, y omite tabla de *Historial de cambios* y bloque formal de *Estado/Autores*. **Mitigación:** Complementado y trazado al commit oficial `39a059c` de `freddybit/Sistema-Kalamo` y a GitHub Actions runs `#47728760924` y `#47735393833` dentro de `ART-05` y `ART-02`.
2. **`AUD-15289-02` (Resuelta — `ART-06`):** En el Corte 1 (`2026-12-05`) el informe estadístico conservó `TR-IA-E2` y `PEARSON-E2` sin cálculo hasta disponer de datos fuente verificados. **Resolución verificada (`2026-12-06`):** Emisión de `Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md v2.0`, `resumen_estadistico_2026-12-05.json`, Excel y Dashboard HTML con **23 indicadores cerrados y 0 pendientes** (`PEARSON-E2 = 0.9193`, `TR-IA-E2 = 21.05%`, `CCLC-BACKEND = 60.36%`, `TAPD = 43.53%`), publicado en Anexo E (`3833857`).
3. **`AUD-15289-03` (Resuelta — PDFs base E2):** Los archivos `Instrumento de inspección de código — Confiabilidad (Sistema Kálamo).pdf` y `Walkthrough.pdf` constituyen instrumentos técnicos sin metadatos ISO 15289 §7.6. **Resolución:** Subsanado integralmente mediante la emisión de `ART-01` (`Informe_Inspeccion_Codigo_Kalamo.md`) y `ART-02` (`Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md`).
4. **`AUD-15289-04` (Resuelta — Saneamiento del borrador PACS E1 `Plantilla PAC v4.0`):** El borrador de Entrega 1 (`Plantilla PAC - Equipo 11 v4.0`, líneas `46, 74, 346-363`) presentaba marcadores de plantilla sin completar, una mención errónea de número de equipo en §2.1 y duplicación de tabla entre §9.3 y §9.4. **Resolución verificada:** Saneado íntegramente por `redactor-pacs` (**Freddy Fernández** + **Naykarid Villegas**) al ensamblar [`docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md`](./PACS_Final_Sistema_Kalamo_Equipo11.md) (`v2.0`, ≤ 30 páginas PDF, **Equipo 11** y **Prof. Ernesto Suárez**, `0` marcadores residuales).

---

## 4. Sección B — Auditoría de Conformidad ISO/IEC/IEEE 29119 (Partes 1, 3 y 4)

### 4.1 Lista de Verificación Normativa ISO/IEC/IEEE 29119

| Cláusula / Requisito ISO 29119 | Criterio Auditado | Evidencia Verificada en `sqa-project` | Resultado |
| :--- | :--- | :--- | :---: |
| **29119-1 §4.1.5 — Pruebas Estáticas vs. Dinámicas** | Separación clara y complementariedad entre inspecciones/walkthrough sin ejecución y pruebas dinámicas ejecutadas. | `Informe_Inspeccion_Codigo_Kalamo.md` + `Walkthrough.pdf` vs `Informe_Resultados_Pruebas_Unitarias_Kalamo.md` + `Informe_Integral_Pruebas_Dinamicas_Kalamo.md`. | **Cumple** |
| **29119-1 §4.1.9–4.1.10 — *Test Basis* y *Test Oracle*** | Todo caso de prueba trazado a una base verificable y con oráculo inequívoco. | `Especificacion_Casuistica_ISO29119_Kalamo.md §2`: los `85` casos (`PU-01..PS-10`) definen precondiciones, datos, resultado esperado exacto (status HTTP/JSON/DOM) y vínculo a `AF/DI/TF/RE` y `H-xx`. | **Cumple** |
| **29119-1 §4.2.2–4.2.3 — Estrategia Basada en Riesgos** | Priorización según criticidad de módulos y hallazgos estáticos. | Cobertura intensiva sobre `Préstamo` (`16` PU + `6` PI + `2` PS) y `Libro` (`10` PU + `6` PI + `2` PS), módulos que concentran el `46.72%` del riesgo Pareto unitario y `43.18%` del total (`132` pts). | **Cumple** |
| **29119-4 — Técnicas de Diseño de Casos de Prueba** | Aplicación documentada de técnicas basadas en especificación (Caja Negra), estructura (Caja Blanca) y arquitectura (Caja Gris). | Caja Blanca (ramas, `@Transactional`, unboxing, JaCoCo `CCLC-BACKEND`), Caja Negra (PE, AVL `17/18` años, fechas límite, TD 6 reglas préstamos, TE 6 transiciones) y Caja Gris (`@WebMvcTest`, `information_schema`, latencia `350 ms`, `route.abort`). | **Cumple** |
| **29119-1 §4.3.7 & 29119-3 — Control de Entorno e Informes** | Especificación exacta de ambiente, zona horaria y resultados reales. | Ambientes A/B/C aislados + PostgreSQL 16 Docker + Chrome headless, `-Duser.timezone=UTC`, logs Surefire/Playwright/JaCoCo reproducibles en CI/CD (`#47735393833`). | **Cumple** |
| **29119-1 §4.7 — Gestión de Incidentes y Defectos** | Trazabilidad completa de fallos a tickets y re-ejecución/regresión. | `32` defectos (`DEF-01..32`) en `SCRUM-43..72, 95, 96`. Observación operativa en workflow Jira (`AUD-29119-02`) mitigada con etiqueta y ciclo 2 de regresión planificado tras remediación del SUT. | **Parcial (Obs.)** |

### 4.2 Hallazgos y Observaciones bajo ISO/IEC/IEEE 29119

1. **`AUD-29119-01` (Cerrada — Depuración de `NC-09` en `DEF-07` / `SCRUM-49`):** El informe estadístico (`§4.4`) y `estado_linea_base_final.md:51` señalaron la inconsistencia de `NC-09` (rechazada en E1, `#12`) referenciada en el CSV fuente de `DEF-07`. **Verificación de Auditoría:** El ticket vivo `SCRUM-49` en Jira ya fue saneado (no menciona `NC-09` y enlaza a `SCRUM-75` y `SCRUM-91`), y en `Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md` queda formalmente trazado a `NC-16` y `NC-21`.
2. **`AUD-29119-02` (Menor / Mitigada — Flujo Jira `SCRUM-43..72`):** Los 30 tickets de defectos unitarios permanecieron en estado `Aprobado` sin transición de reapertura saliente en el workflow Team-Managed de `SCRUM`. **Mitigación verificada:** Uso de la etiqueta `sin-remediar-linea-base` para garantizar consulta JQL exacta (`TERN-G = 0.00%`); pendiente únicamente que el Líder General agregue la transición global en Jira UI.
3. **`AUD-29119-03` (Resuelta — Alcance Integral CI/CD):** Inicialmente `.github/workflows/sqa-unit-tests.yml` ejecutaba solo las `55` pruebas unitarias. **Resolución verificada (`2026-12-07T02:24Z`):** El pipeline integral de 5 jobs en **Run `#47735393833`** ejecutó con éxito en GitHub Actions las **`50` PU Backend + `20` PI PostgreSQL 16 + JaCoCo (`60.36%`) + `5` PU Frontend + `10` PS E2E Playwright Chrome + recálculo de `23` KPIs + Pages + Teams**.
4. **`AUD-29119-04` (Proceso / Abierta por diseño — Ciclo 2 de Regresión ISO 29119-1 §4.4.6):** Como la línea base actual audita `Sistema-Kalamo` intacto, la tasa de aprobación global es `43.53%` (`37/85`) y `TERN-G = 0.00%`. El retesting y regresión completa de las 85 pruebas queda condicionado a la aplicación de las Olas 1 y 2 sobre el SUT.

---

## 5. Sección C — Auditoría de Calidad de Uso de IA (ISO/IEC 25059:2023 e ISO/IEC 42001:2023)

En cumplimiento de las consideraciones del proyecto UCAB 2026-2 (*"toda información producida mediante herramientas de IA deberá ser revisada, validada y respaldada mediante evidencia verificable con apoyo en los estándares de calidad de uso y de sistemas con IA"*), se auditó el ecosistema agéntico (`orquestador-sqa` + 10 agentes en `.agents/skills/`) contra **ISO/IEC 25059:2023** (*Software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Quality model for AI systems*) e **ISO/IEC 42001:2023** (*Information technology — Artificial intelligence — Management system*).

### 5.1 Evaluación del Modelo de Calidad de Sistemas con IA — ISO/IEC 25059:2023

| Dimensión ISO/IEC 25059 | Característica / Subcaracterística | Evaluación en Ecosistema SQA (Sistema Kálamo) | Evidencia Verificada en Repositorio | Veredicto |
| :--- | :--- | :--- | :--- | :---: |
| **Calidad de Producto IA** | **Exactitud Funcional (*Functional Correctness*)** | Las salidas de los agentes (casos de prueba, scripts Python, hallazgos `H-xx`) se validan contra oráculos deterministas: compilación Maven/Jest, ejecución real sobre PostgreSQL 16/Chrome y verificación línea a línea en `Sistema-Kalamo`. Los errores de IA detectados (`8` casos rechazados y `4` modificados) se filtraron antes de ejecución. | `backend/src/test/**`, `e2e/tests/kalamo.e2e.spec.js`, `scripts_metricas/procesar_metricas_sqa.py`, `resumen_estadistico_2026-12-05.json` | **Conforme** |
| **Calidad de Producto IA** | **Completitud Funcional (*Functional Completeness*)** | Los 10 agentes especializados cubren las tres fases (Estática, Dinámica/CI-CD, Métricas/Documentación) sin brechas en los 22 criterios `AF..RE`, 41 celdas WT y 85 casos dinámicos. | `AGENTS.md`, `.agents/skills/*/SKILL.md` (11 skills totales) | **Conforme** |
| **Calidad de Producto IA** | **Controlabilidad por el Usuario (*User Controllability*)** | Ningún agente opera de forma autónoma sin puertas de control humano: Fase 2B de Jira fue pausada por instrucción del usuario hasta validación, el SUT se bloqueó en solo lectura (`0` commits en `Sistema-Kalamo`) y cada propuesta de casos pasa dictamen humano. | `.agents/rules/iso-standards-and-traceability.md §3`, `estado_linea_base_final.md`, pausa documentada en `Informe_Estadistico_Metricas §5` | **Conforme** |
| **Calidad de Producto IA** | **Transparencia y Explicabilidad (*Transparency / Explainability*)** | Cada hallazgo, caso de prueba, métrica y rechazo exige cita verificable (`archivo:línea`, fórmula operacional IEEE 1061, motivo técnico del rechazo). Prohibición explícita de alucinaciones o datos inventados. | `AGENTS.md`, `Especificacion_Casuistica_ISO29119_Kalamo.md §3`, `Informe_Inspeccion_Codigo_Kalamo.md §5–6` | **Conforme** |
| **Calidad de Producto IA** | **Robustez y Confiabilidad (*Robustness / Reliability*)** | Los scripts de métricas y parsers (`generate_metrics.py`, `procesar_metricas_sqa.py`) manejan casos borde matemáticos (varianza cero en `PEARSON-E1`, división por cero, XML ausentes) y las pruebas dinámicas fijan `-Duser.timezone=UTC` y latencia controlada (`350 ms`) para evitar *flakiness*. | `scripts/sqa/generate_metrics.py`, `scripts_metricas/procesar_metricas_sqa.py:198-237`, `e2e/tests/kalamo.e2e.spec.js` | **Conforme** |
| **Calidad de Producto IA** | **Seguridad y Protección (*Security / Safety*)** | Credenciales nunca expuestas en prompts ni repositorios (uso de variables/secretos GitHub Actions `SUT_TOKEN`, `TEAMS_WEBHOOK_URL` y entorno `$ATLASSIAN_API_TOKEN`); cumplimiento del contrato de confidencialidad y respeto al trabajo intelectual previo. | `.github/workflows/*.yml`, `CONTRATO DE CONFIDENCIALIDAD Y USO ÉTICO DE ARTEFACTOS TÉCNICOS` | **Conforme** |
| **Calidad en Uso IA** | **Efectividad y Eficiencia (*Effectiveness & Efficiency*)** | La colaboración humano-IA permitió diseñar y ejecutar 85 pruebas en 3 niveles, calcular 23 KPIs con gráficos y cruzar 92 ítems Jira (`89` activos) en una sola iteración manteniendo trazabilidad `ITBED = 100%`. | `Informe_Integral_Pruebas_Dinamicas_Kalamo.md`, `Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx` | **Conforme** |
| **Calidad en Uso IA** | **Ausencia de Riesgo (*Freedom from Risk — Automation Bias*)** | Mitigación directa del sesgo de automatización (*automation bias*) mediante revisión crítica obligatoria (`TR-IA-E1 = 21.21%` y `TR-IA-E2 = 21.05%`), evitando falsos positivos como `PI-12` y `PI-20` o pruebas de código muerto (`CP-RECH-02`). | Tabla `BRH-01..38` (§6.2) y `Registro_NC` (`Kalamo_SQA_Fase_Estatica.xlsx`) | **Conforme** |
| **Calidad en Uso IA** | **Cobertura de Contexto (*Context Coverage*)** | Adaptación contextual precisa a las restricciones académicas (UCAB 2026-2, límite 30 págs. PACS, no modificar el SUT, entorno PostgreSQL 16 + React 19 + Java 21). | `.agents/rules/orchestration-protocol.md`, `proyecto final sqa 2026-2.docx` | **Conforme** |

### 5.2 Evaluación del Sistema de Gestión de IA — ISO/IEC 42001:2023

| Cláusula / Control ISO/IEC 42001 | Requisito del Estándar | Evidencia de Implementación en `sqa-project` | Estado |
| :--- | :--- | :--- | :---: |
| **Cláusula 4 — Contexto y Partes Interesadas** | Determinar alcance, roles y límites éticos del uso de IA en el proyecto. | `AGENTS.md` (definición del ecosistema 1+10), `CONTRATO DE CONFIDENCIALIDAD Y USO ÉTICO` (Cláusulas 1–8) y rúbrica UCAB 2026-2. | **Cumple** |
| **Cláusula 5 — Liderazgo y Política de IA** | Compromiso y reglas obligatorias de gobernanza y supervisión humana. | `.agents/rules/iso-standards-and-traceability.md §3`: *"Ningún artefacto generado por IA se considera definitivo sin validación humana del equipo (5 integrantes)"*. | **Cumple** |
| **Cláusula 6 — Planificación y Riesgos de IA** | Identificar riesgos de alucinación, sesgo de confirmación y acoplamiento entre agentes. | `.agents/rules/orchestration-protocol.md §2` (aislamiento de workspaces), regla anti-alucinaciones en `Apéndice 1 pág. 2` y banda objetivo `10%–30%` para `TR-IA`. | **Cumple** |
| **Cláusula 7 — Soporte, Recursos y Competencias** | Documentación de roles, habilidades (*skills*) y herramientas conectadas (MCP/CLI). | 11 definiciones `SKILL.md` en `.agents/skills/`, 5 referencias ISO/IEEE en `.agents/references/`, CLI `twg` / API Atlassian / `gh` / `gdrive`. | **Cumple** |
| **Cláusula 8 — Operación (Anexo A.6 Ciclo de Vida & A.7 Datos)** | Control de entradas verificables, trazabilidad de artefactos y separación producción vs. prueba. | Datos fuente reales sin estimaciones ni invenciones (`Informe_Estadistico_Metricas §1`); ejecución en copias aisladas (`/tmp/kalamo-sut-run`, CI `./sut`). | **Cumple** |
| **Cláusula 9 — Evaluación del Desempeño (Anexo A.8 y A.9)** | Medición periódica del uso de IA, transparencia y revisión humana auditable. | Cálculo formal de `TR-IA-E1 = 21.21%` y **`TR-IA-E2 = 21.05%`**, más registro de `TIH-IA-E2 = 31.58%` auditado en este informe. | **Cumple** |
| **Cláusula 10 — Mejora Continua** | Corrección de brechas de gobernanza entre iteraciones (E1 → E2). | En E1 no se registró esfuerzo diferenciado (`PEARSON-E1 = N/A`); en E2 se corrigió exigiendo worklogs individuales (`PEARSON-E2 = 0.9193`) y bitácora nominal `BRH-01..38`. | **Cumple** |

---

## 6. Sección D — Bitácora Auditable de Revisión Humana de IA (Iteración 2) y Cálculo Oficial de `TR-IA-E2`

### 6.1 Fórmula Oficial, Resultado Homologado y Comparativa E1 vs. E2

Conforme a la definición operativa establecida en `Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx` (hoja `Correlacion_Esfuerzo`), `resumen_estadistico_2026-12-05.json:587-589`, `Especificacion_Casuistica_ISO29119_Kalamo.md §3` y `.agents/skills/auditor-iso/SKILL.md`:

$$\text{TR-IA-E2} = \frac{\text{Ítems propuestos por IA rechazados por el equipo humano}}{\text{Total de ítems propuestos por IA evaluados en la iteración}} \times 100 = \frac{8}{38} \times 100 = \mathbf{21.05\%}$$

$$\text{TIH-IA-E2 (Intervención Humana Total)} = \frac{\text{Modificados} + \text{Rechazados}}{\text{Total evaluados}} \times 100 = \frac{4 + 8}{38} \times 100 = \mathbf{31.58\%}$$

| Métrica de Gobernanza IA | Iteración 1 (`TR-IA-E1` — E1 Estática Documental) | Iteración 2 (`TR-IA-E2` — E2 Dinámica & Diseño 29119) | Variación (`E2 − E1`) | Banda Objetivo | Semáforo |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Total ítems propuestos por IA** | `33` NC (`NC-01`–`NC-33`) | **`38`** casos de prueba propuestos (`disenador-casuistica`) | `+5` ítems | — | — |
| **Aceptados sin cambios** | `26` (`78.79%`) | **`26`** (`68.42%`) | `-10.37 pp` | — | — |
| **Modificados con criterio técnico** | `0` *(ajustes absorbidos en sesión)* | **`4`** (`10.53%`) | `+10.53 pp` | — | — |
| **Rechazados con justificación técnica** | `7` (`NC-09, 11, 18, 26, 27, 28, 32`) | **`8`** (`CP-RECH-01`–`CP-RECH-08`) | `+1` ítem | — | — |
| **Tasa de Rechazo de IA (`TR-IA`)** | **`21.21%` (`7 / 33`)** | **`21.05%` (`8 / 38`)** | **`-0.16 pp`** | **`10.00% – 30.00%`** | **Verde** |
| **Tasa de Intervención Humana (`TIH-IA`)** | `21.21%` (`7 / 33`) | **`31.58%` (`12 / 38`)** | `+10.37 pp` | Control activo | **Verde** |

* **Interpretación del rango `10%–30%`:** Una tasa `< 10%` alerta sobre posible *automation bias* (aprobación acrítica sin revisión técnica), mientras una tasa `> 30%` revela prompts insuficientes o desalineación contextual de los agentes. El resultado **`21.05%`** demuestra consistencia sostenida entre iteraciones (`21.21% → 21.05%`) y criterio humano riguroso.

---

### 6.2 Tabla D.1 — Registro Nominal Completo de los 38 Ítems Evaluados en Iteración 2 (`BRH-01` a `BRH-38`)

| ID Bitácora | Ítem Propuesto por IA (`disenador-casuistica`) | Nivel / Módulo | Criterio / Base Técnica | Revisor(es) Humano(s) | Dictamen Humano | Código Final / Rechazo | Justificación Técnica Verificada |
| :---: | :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **`BRH-01`** | Crear préstamo válido en BD real y verificar `fechaDevolucionEsperada` | Integración / Préstamos | `AF-01, AF-03` \| `H-01` | Carlos Pinto, Naykarid Villegas | **Aceptado sin cambios** | `PI-01` | Valida camino base y sincronización de ambas columnas en `Prestamo.java:46-47`. |
| **`BRH-02`** | Doble préstamo consecutivo sobre mismo libro debe cambiar estado y rechazar el 2do | Integración / Préstamos | `AF-03` \| `H-03` \| `WT-05` | Carlos Pinto, Freddy Fernández | **Aceptado sin cambios** | `PI-02` | Prueba en vivo el escenario crítico `WT-05` sobre PostgreSQL 16 real. |
| **`BRH-03`** | Crear préstamo con fechas invertidas debe responder `400` sin persistir | Integración / Préstamos | `AF-03, AF-04` \| `H-03, H-11` | Carlos Pinto, Naykarid Villegas | **Aceptado sin cambios** | `PI-03` | Verifica ausencia de `@Valid` en `PrestamoController:30` y validación en servicio. |
| **`BRH-04`** | Marcar préstamo como devuelto y reintentar devolución (`200` luego `409`) | Integración / Préstamos | `AF-01, TF-01` | Carlos Pinto | **Aceptado sin cambios** | `PI-04` | Comprueba máquina de estados de devolución contra BD real. |
| **`BRH-05`** | Devolver préstamo debe restaurar `libros.estado = DISPONIBLE` en BD | Integración / Préstamos | `AF-03` \| `H-03` \| `WT-08` | Carlos Pinto, Naykarid Villegas | **Aceptado sin cambios** | `PI-05` | Confirma en PostgreSQL la desconexión entre `Prestamo` y `Libro` (`L110-121`). |
| **`BRH-06`** | Verificar `@Transactional` por reflexión y protección al borrar préstamo activo | Integración / Préstamos | `TF-04, RE-01` \| `H-05, H-25` | Carlos Pinto, Cristian Barrios | **Aceptado sin cambios** | `PI-06` | Combina Caja Blanca (reflexión) y Caja Gris (`DELETE` sobre registro activo). |
| **`BRH-07`** | CRUD completo relacional Autor → Editorial → Libro en PostgreSQL | Integración / Catálogo | `AF-01` \| `H-01` | Carlos Pinto | **Aceptado sin cambios** | `PI-07` | Valida integridad referencial en ruta feliz multi-entidad. |
| **`BRH-08`** | Eliminar libro referenciado por préstamo activo debe responder `409` por FK | Integración / Libros | `TF-04` \| `WT-32` | Carlos Pinto, Leonardo Chacón | **Aceptado sin cambios** | `PI-08` | Verifica comportamiento real de `DataIntegrityViolationException` en `LibroController:71`. |
| **`BRH-09`** | `DELETE /api/v1/libros/999999` inexistente debe responder `404` según `API.md` | Integración / Libros | `TF-01, AF-06` \| `H-13` | Carlos Pinto, Freddy Fernández | **Aceptado sin cambios** | `PI-09` | Detecta comportamiento silencioso de `deleteById` (`204`) en Spring Data JPA 3.x. |
| **`BRH-10`** | Crear libro pasando `editorialNombre` sin `editorialId` (unboxing NPE) | Integración / Libros | `AF-02, TF-02` \| `H-07` \| `WT-16` | Cristian Barrios, Carlos Pinto | **Aceptado sin cambios** | `PI-10` | Confirma en vivo el escenario crítico `WT-16` (`LibroServiceImpl.java:67`). |
| **`BRH-11`** | Consultar `information_schema.table_constraints` para verificar `UNIQUE` en `autores` y `libros` | Integración / Esquema BD | `TF-04` \| `H-25` \| `WT-30` | Cristian Barrios, Leonardo Chacón | **Aceptado sin cambios** | `PI-11` | Aserción determinista sobre catálogo de PostgreSQL 16 real. |
| **`BRH-12`** | `PUT /api/v1/editoriales/999999` inexistente (`status == 404`) | Integración / Editoriales | `AF-02, TF-01, TF-06` \| `H-04` | **Carlos Pinto, Naykarid Villegas** | **Modificado (criterio técnico)** | `PI-12` | Se agregó aserción obligatoria de `Content-Type: application/json`: `SecurityConfig` redirige `/error → /login` devolviendo `404`/`problem+json` sobre `/login`, lo cual causaba falso positivo si solo se validaba `status == 404`. |
| **`BRH-13`** | `POST /api/v1/libros` con `autorId=999999` debe responder `404` JSON | Integración / Advice | `TF-01, TF-02` \| `H-08` \| `WT-40` | Freddy Fernández, Carlos Pinto | **Aceptado sin cambios** | `PI-13` | Valida ausencia de `@ExceptionHandler(AutorNotFoundException.class)`. |
| **`BRH-14`** | Crear usuario y duplicar email (`201` luego `409`) + existencia de `uk_usuario_email` | Integración / Usuarios | `AF-01, TF-04` \| `WT-36` | Carlos Pinto | **Aceptado sin cambios** | `PI-14` | Valida restricción `uk_usuario_email` definida en `Usuario.java:8`. |
| **`BRH-15`** | Rechazo de contraseña sin dígitos y edad `16` años con `400 Bad Request` | Integración / Usuarios | `AF-03` \| `WT-34` | Carlos Pinto | **Aceptado sin cambios** | `PI-15` | Verifica reglas de negocio sí implementadas en `UsuarioServiceImpl.java:41-47`. |
| **`BRH-16`** | Login de usuario semilla `ana@kalamo.org` válido (`200`) e inválido (`401`) | Integración / Seguridad | `AF-01` | Freddy Fernández, Carlos Pinto | **Aceptado sin cambios** | `PI-16` | Valida integración real con `DataInitializer.java:34-42` y BCrypt. |
| **`BRH-17`** | Login de usuario con `activo=false` debe rechazar con `401` o `403` | Integración / Seguridad | `AF-03` \| `H-23` \| `WT-19` | Freddy Fernández, Naykarid Villegas | **Aceptado sin cambios** | `PI-17` | Evidencia falla real de seguridad en `UsuarioController.java:64-70`. |
| **`BRH-18`** | `GET /api/v1/usuarios` no debe exponer campo `"password"` ni hashes BCrypt | Integración / Seguridad | `AF-06` \| `H-06` | Freddy Fernández, Naykarid Villegas | **Aceptado sin cambios** | `PI-18` | Confirma serialización directa de entidad JPA `Usuario` con hash `$2a$...`. |
| **`BRH-19`** | `DELETE /api/v1/usuarios/{id}` con préstamo activo debe responder `409` | Integración / Advice | `TF-01, TF-02` \| `H-09` \| `WT-21` | Freddy Fernández, Carlos Pinto | **Aceptado sin cambios** | `PI-19` | Prueba en vivo el escenario crítico `WT-21` (handlers comentados `L87-103`). |
| **`BRH-20`** | Verificar `/actuator/health` (`status == 200`) y protección `/api/v1/usuarios` | Integración / Disponib. | `DI-03` \| `H-20, H-22` \| `WT-27` | **Leonardo Chacón, Naykarid Villegas** | **Modificado (criterio técnico)** | `PI-20` | Se exigió `status == 200` **y** JSON `"status":"UP"`, porque `TestRestTemplate` sigue `302 → /login` devolviendo `200 OK` HTML; sin esta corrección daba falso positivo en `DI-03`. |
| **`BRH-21`** | Login bibliotecario `ana@kalamo.org`, persistencia `localStorage` y logout en UI | Sistema (E2E) | `AF-01` \| `WT-19` | Carlos Pinto | **Aceptado sin cambios** | `PS-01` | Valida flujo E2E de autenticación y cierre de sesión en Chrome real. |
| **`BRH-22`** | Login inválido y rechazo de rol `USUARIO` usando semilla `email="user"` | Sistema (E2E) | `AF-03` | **Carlos Pinto, Naykarid Villegas** | **Modificado (criterio técnico)** | `PS-02` | Se sustituyó `"user"` por un usuario `USUARIO` con correo válido (`lector.e2e.*@kalamo.test`), porque `Login.jsx:48` usa `<input type="email">` y HTML5 bloqueaba el envío antes de llegar al backend. |
| **`BRH-23`** | CRUD completo de Autor en navegador (crear, listar, consultar detalle, eliminar) | Sistema (E2E) | `AF-01` | Carlos Pinto | **Aceptado sin cambios** | `PS-03` | Cubre flujo E2E completo de `ListaAutores.jsx` y `FormularioAutor.jsx`. |
| **`BRH-24`** | CRUD completo de Editorial y Libro en navegador | Sistema (E2E) | `AF-01` | Carlos Pinto | **Aceptado sin cambios** | `PS-04` | Verifica cascada de desplegables `#autorId` / `#editorialId` en `FormularioLibro.jsx`. |
| **`BRH-25`** | Ciclo de Préstamo en navegador (registrar préstamo y marcar devuelto) | Sistema (E2E) | `AF-01, AF-03` | Carlos Pinto | **Aceptado sin cambios** | `PS-05` | Valida flujo principal de `FormularioPrestamo.jsx` y `ListaPrestamos.jsx`. |
| **`BRH-26`** | Error HTTP `409` al eliminar libro con préstamo activo sin perder la vista | Sistema (E2E) | `RE-03` \| `H-28` \| `WT-04` | Leonardo Chacón, Carlos Pinto | **Aceptado sin cambios** | `PS-06` | Prueba en Chrome real la destrucción de vista en `ListaLibros.jsx:64`. |
| **`BRH-27`** | Doble clic rápido en *Guardar* de `FormularioPrestamo` sin control de red | Sistema (E2E) | `TF-07, AF-03` \| `H-27` \| `WT-41` | **Leonardo Chacón, Carlos Pinto** | **Modificado (criterio técnico)** | `PS-07` | Se inyectó latencia determinista de `350 ms` sobre `POST /api/v1/prestamos`; en `localhost` completaba en `<20 ms`, ocultando la condición de carrera de `WT-41`. |
| **`BRH-28`** | Fallo de red (`route.abort`) en `/autores` dentro de `FormularioLibro` | Sistema (E2E) | `DI-01, RE-03` \| `H-19, H-28` \| `WT-02` | Leonardo Chacón | **Aceptado sin cambios** | `PS-08` | Demuestra bloqueo de `/editoriales` y ausencia de botón `"Reintentar"`. |
| **`BRH-29`** | Contrato HTTP `409` al crear usuario con correo duplicado `ana@kalamo.org` | Sistema (E2E) | `TF-06` \| `H-26` \| `WT-25` | Naykarid Villegas, Leonardo Chacón | **Aceptado sin cambios** | `PS-09` | Verifica desajuste real `.mensaje` vs `.message` en `FormularioUsuario.jsx:68`. |
| **`BRH-30`** | Eliminar usuario con préstamo activo en `ListaUsuarios` sin romper la vista | Sistema (E2E) | `TF-01, RE-03` \| `H-09, H-22, H-28` | Freddy Fernández, Carlos Pinto | **Aceptado sin cambios** | `PS-10` | Evidencia redirección HTTP `302 → /login` desde el navegador. |
| **`BRH-31`** | Carga masiva E2E de `50.000` libros en navegador para probar paginación `DI-02` | Sistema (E2E) | `DI-02` \| `H-15` | **Naykarid Villegas, Carlos Pinto** | **Rechazado (justificación técnica)** | `CP-RECH-01` | Fuera de alcance funcional en entorno CI efímero; la ausencia de `Pageable` ya quedó demostrada determinísticamente en `PU-46` (`500` libros). |
| **`BRH-32`** | Ejecución E2E directa sobre `frontend/src/page/prestamos.js` y `common.js` | Sistema (E2E) | `AF-05` \| `H-17` \| `WT-09` | **Naykarid Villegas, Leonardo Chacón** | **Rechazado (justificación técnica)** | `CP-RECH-02` | Código legacy muerto no importado por `frontend/src/index.js` ni empaquetado por webpack; el `SyntaxError` (`L36`, `L6`) ya está probado por Jest y análisis estático. |
| **`BRH-33`** | Prueba de integración HTTP para `LibroService.findByIsbn` | Integración | `AF-06` \| `H-18` \| `WT-23` | **Naykarid Villegas, Carlos Pinto** | **Rechazado (justificación técnica)** | `CP-RECH-03` | No existe endpoint en `LibroController.java` y `LibroServiceImpl.java:159-162` siempre retorna `Optional.empty()` (defecto ya capturado estáticamente). |
| **`BRH-34`** | Prueba de concurrencia optimista con dos hilos editando `Usuario` (`@Version`) | Integración | `TF-05` \| `H-25` \| `WT-14` | **Naykarid Villegas, Cristian Barrios** | **Rechazado (justificación técnica)** | `CP-RECH-04` | Redundante frente a inspección determinista de `TF-05` (`0` `@Version` en todas las entidades) y propensa a *flakiness* por planificación de hilos. |
| **`BRH-35`** | Prueba dinámica de ejecución de migraciones Flyway/Liquibase en arranque | Integración | `RE-02` \| `H-29` \| `WT-29` | **Naykarid Villegas, Leonardo Chacón** | **Rechazado (justificación técnica)** | `CP-RECH-05` | `backend/pom.xml` no declara Flyway ni Liquibase y `application.yml:14` usa `ddl-auto: update`; es hallazgo estático de configuración, no prueba dinámica ejecutable. |
| **`BRH-36`** | Prueba automatizada de respaldo y restauración `pg_dump` / `pg_restore` de `kalamodb` | Sistema | `RE-04` \| `H-29` \| `WT-33` | **Naykarid Villegas, Freddy Fernández** | **Rechazado (justificación técnica)** | `CP-RECH-06` | `RE-04` audita la existencia de un procedimiento operativo documentado y probado por infraestructura, no una función del software Spring Boot/React. |
| **`BRH-37`** | Prueba E2E del flujo *Editar Préstamo* (`PUT /api/v1/prestamos/{id}`) | Sistema (E2E) | `AF-06` \| `H-18` \| `WT-23` | **Naykarid Villegas, Carlos Pinto** | **Rechazado (justificación técnica)** | `CP-RECH-07` | Aunque `api.js:78-87` define `editarPrestamo`, ni `ListaPrestamos.jsx` tiene botón de edición ni `PrestamoController.java` expone `PUT /{id}`. |
| **`BRH-38`** | Validación automática de contrato OpenAPI/Swagger (`/v3/api-docs`) | Integración | `AF-06` \| `H-18` | **Naykarid Villegas, Freddy Fernández** | **Rechazado (justificación técnica)** | `CP-RECH-08` | `backend/pom.xml` no incorpora `springdoc-openapi`; el contrato se contrasta directamente contra `backend/API.md` (`PU-42`, `PU-51`, `PI-09`). |

---

### 6.3 Tabla D.2 — Análisis de Riesgo Prevenido por las 12 Intervenciones Humanas (`8` Rechazos + `4` Modificaciones)

| Tipo de Intervención | Ítems | Riesgo Técnico / Metodológico Prevenido por la Revisión Humana |
| :--- | :--- | :--- |
| **Prevención de Falsos Positivos en Oráculo** | `PI-12`, `PI-20`, `PS-02` | Evitó reportar como "PASS" escenarios rotos por redirección implícita `/error → /login` (`SecurityConfig`) y evitó atribuir a un bug de Spring lo que era un bloqueo nativo de HTML5 `<input type="email">`. |
| **Eliminación de *Flakiness* y No Determinismo** | `PS-07`, `CP-RECH-01`, `CP-RECH-04` | La latencia controlada (`350 ms`) volvió 100% reproducible el doble envío en `FormularioPrestamo`; el rechazo de hilos concurrentes y carga de `50.000` registros evitó suites inestables en CI/CD. |
| **Purga de Alucinaciones de Alcance / Código Muerto** | `CP-RECH-02`, `CP-RECH-03`, `CP-RECH-07`, `CP-RECH-08` | Impidió invertir automatización en endpoints inexistentes (`PUT /prestamos/{id}`, `/v3/api-docs`, `findByIsbn`) o archivos JavaScript legacy que webpack nunca compila (`src/page/*`). |
| **Separación Correcta Estática vs. Dinámica** | `CP-RECH-05`, `CP-RECH-06` | Mantuvo la frontera normativa de ISO 29119: la ausencia de Flyway (`RE-02`) y de plan de respaldo (`RE-04`) se audita estáticamente, no mediante tests ficticios. |

---

### 6.4 Tabla D.3 — Registro Complementario de Controles Humanos (*Human-in-the-Loop*) en Otros Agentes de Iteración 2

Para transparencia total de auditoría, se documentan las **6 intervenciones humanas ejecutadas sobre el resto de los agentes** (`inspector-codigo`, `walkthrough-trazabilidad`, `agente-metricas`, `gestor-jira`, `automatizador-pruebas`). *Nota de gobernanza:* Estas acciones no alteran el denominador oficial congelado `38` (`TR-IA-E2 = 8/38 = 21.05%`) ya homologado en Excel/JSON/Dashboard, sino que evidencian supervisión continua transversal en todo el ecosistema:

| Agente SQA Supervisado | Decisión / Corrección Aplicada por el Equipo Humano | Evidencia Verificable |
| :--- | :--- | :--- |
| **`gestor-jira` + `automatizador-pruebas`** | Depuración de la referencia anómala `NC-09` en `DEF-07` (`SCRUM-49`) detectada durante la auditoría cruzada con E1. | `SCRUM-49` en Jira vivo + `Matriz_Trazabilidad §5 (BT-01)` |
| **`gestor-jira`** | Pausa obligatoria de escritura en Jira (`Fase 2B`) hasta aprobación del Líder General, seguida del cierre controlado de tickets plantilla `SCRUM-3/4/7` y redistribución equilibrada de worklogs (`53.5 h`, `PEARSON-E2 = 0.9193`). | `Informe_Estadistico_Metricas §5` + `estado_linea_base_final.md §2.2` |
| **`agente-metricas`** | Decisión metodológica de usar el denominador oficial de **7 módulos** para `IDDP-C` (`132/7 = 18.86` sobre `32` DEF; `122/7 = 17.43` en base unitaria 30 DEF; frente a 8 componentes literales del CSV `16.50`), y prohibición estricta de estimar/inventar `TR-IA-E2` o `PEARSON-E2` antes de contar con evidencia real. | `entregables_metricas/README.md` + `procesar_metricas_sqa.py:68-79` |
| **`automatizador-pruebas`** | Ejecución de JaCoCo vía CLI (`org.jacoco:jacoco-maven-plugin:0.8.12`) sin alterar `backend/pom.xml` del SUT (`0` cambios en `Sistema-Kalamo`). | `Informe_Integral_Pruebas_Dinamicas_Kalamo.md §2` |
| **`walkthrough-trazabilidad`** | Verificación manual de las 3 celdas `No aplica` (`Atributos/Clases/Interfaces × Disponibilidad`) y de la numeración exacta `WT-01..41` frente a Jira `SCRUM-73..94`. | `Walkthrough.pdf` + `Matriz_Trazabilidad §3` |
| **`inspector-codigo`** | Verificación directa línea a línea de cada cita en `freddybit/Sistema-Kalamo` (incluyendo confirmación de `11` DTOs en `exception/dto/`, conteos exactos de líneas y descarte de cualquier suposición no observada). | `Informe_Inspeccion_Codigo_Kalamo.md §4–6` |

---

### 6.5 Guía de Defensa Técnica del Escriba-Auditor (Exposición UCAB 2026-2)

Puntos clave verificables ante preguntas del profesor durante los 60 minutos de defensa oral:
1. **¿Cómo se garantiza que la IA no introdujo alucinaciones?** Toda afirmación en los informes posee una coordenada verificable (`archivo:línea` en `Sistema-Kalamo`, clave `SCRUM-xx` en Jira, issue `#x` en GitHub o artefacto `id` en GitHub Actions), y el script de auditoría valida automáticamente que cada archivo y número de línea existe en el repositorio real.
2. **¿Por qué `TR-IA-E2 = 21.05%` está en zona saludable?** Porque `8` de `38` propuestas (`21.05%`) fueron descartadas con razón técnica objetiva (ej. pruebas de código muerto en `src/page/` o endpoints inexistentes) y `4` más fueron corregidas (`31.58%` de intervención total), manteniéndose prácticamente idéntica a `TR-IA-E1 = 21.21%` (`7/33`) dentro de la banda `10%–30%`.
3. **¿Cómo se resolvió la anomalía `NC-09` / `DEF-07`?** Se detectó comparando `Registro_NC` (`Kalamo_SQA_Fase_Estatica.xlsx`) con el CSV unitario, se verificó en vivo que `SCRUM-49` no incluye `NC-09`, y se reasignó la trazabilidad oficial a `NC-16` y `NC-21`.

---

## 7. Dictamen de Publicación en Confluence y Plan de Cierre de Observaciones

| Anexo Confluence (`SCRUM`) | Page ID | Contenido Oficial Consolidado | Dictamen del Auditor (`auditor-iso`) |
| :--- | :---: | :--- | :---: |
| **Anexo A** | `3702785` | `Informe_Inspeccion_Codigo_Kalamo.md` + Instrumento 22 criterios + `H-01..H-29` | **APROBADO Y PUBLICADO (`v2`)** |
| **Anexo B** | `3735553` | `Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md` + `Walkthrough.pdf` (`44` celdas) | **APROBADO Y PUBLICADO (`v2`)** |
| **Anexo C** | `3768321` | `Informe_Auditoria_ISO_y_IA_Kalamo.md` (`v2.0` + Bitácora `TR-IA-E2 = 21.05%`) | **APROBADO Y PUBLICADO (`v3`)** |
| **Anexo D** | `3801089` | `Especificacion_Casuistica_ISO29119_Kalamo.md` + `Informe_Resultados_Pruebas_Unitarias_Kalamo.md` + `Informe_Integral_Pruebas_Dinamicas_Kalamo.md` | **APROBADO Y PUBLICADO (`v3`)** *(con nota de `AUD-15289-01`)* |
| **Anexo E** | `3833857` | `Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md` (`v2.0`) + `Libro_Maestro...xlsx` + `resumen_estadistico...json` + 5 gráficos | **APROBADO Y PUBLICADO (`v2`)** |
| **Anexo F** | `4259841` | `Arquitectura_Ecosistema_UML_Kalamo.md` + `Autoevaluacion_Ecosistema_ISO25010_IA.md` + 3 UML PNGs adjuntos | **APROBADO Y PUBLICADO (`v1`)** |

### Estado de Acciones Correctivas de Cierre Pre-Entrega (`14/12/2026`)

| ID Acción | Origen | Responsable | Acción Requerida | Estado |
| :---: | :---: | :--- | :--- | :---: |
| **`AC-01`** | `AUD-15289-04` | Freddy Fernández / Naykarid Villegas (`redactor-pacs`) | Saneamiento integral de marcadores de plantilla, número de equipo (`Equipo 11`), docente (**Prof. Ernesto Suárez**) y duplicación §9.3–§9.4 al ensamblar `PACS_Final_Sistema_Kalamo_Equipo11.md` y PDF `≤ 30 págs`. | **Cerrada (`v2.0`)** |
| **`AC-02`** | `AUD-15289-02` | Cristian Barrios (`agente-metricas`) | Consolidar en PACS final y Anexo E las cifras actualizadas al `06/12/2026` (`PEARSON-E2 = 0.9193`, `TR-IA-E2 = 21.05%`, `CCLC-BACKEND = 60.36%`, `23` KPIs sin pendientes). | **Cerrada (`v2.0`)** |
| **`AC-03`** | `AUD-29119-02` | Freddy Fernández | Añadir transición global de reapertura en el workflow Team-Managed de Jira `SCRUM` para mover `SCRUM-43..72` de `Aprobado` a `Por hacer`. *(Mitigado con etiqueta `sin-remediar-linea-base` para JQL exacto `TERN-G = 0.00%`.)* | **Pendiente Jira UI (Mitigada)** |
| **`AC-04`** | `AUD-29119-03` | Leonardo Chacón (`devops-cicd`) | Incorporar jobs de Integración (PostgreSQL 16) y E2E (Playwright) en GitHub Actions, configurar `vars.SUT_REPO_URL` y desplegar GitHub Pages + Teams. | **Cerrada (`run #47735393833`)** |
| **`AC-05`** | `SCRUM-39, 40` | Naykarid Villegas (`publicador-confluence`) | Sincronizar las versiones finales aprobadas en Confluence (`3670018`, Anexos A–F `3702785..4259841`). | **Cerrada (Anexos A–F publicados)** |

---

## 8. Referencias, Glosario e Historial de Cambios (ISO/IEC/IEEE 15289 §7.6)

### 8.1 Referencias

1. [`docs/estandares/pdf/ISO-IEC-IEEE-15289-2019-Lifecycle-Documentation.pdf`](../estandares/pdf/ISO-IEC-IEEE-15289-2019-Lifecycle-Documentation.pdf)
2. [`docs/estandares/pdf/ISO-IEC-IEEE-29119-1-2022-Software-Testing.pdf`](../estandares/pdf/ISO-IEC-IEEE-29119-1-2022-Software-Testing.pdf)
3. [`docs/estandares/pdf/IEEE-730-2014-SQA-Processes.pdf`](../estandares/pdf/IEEE-730-2014-SQA-Processes.pdf)
4. [`docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md`](./PACS_Final_Sistema_Kalamo_Equipo11.md)
5. [`docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md`](./Informe_Inspeccion_Codigo_Kalamo.md)
6. [`docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md`](./Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md)
7. [`docs/sqa/Especificacion_Casuistica_ISO29119_Kalamo.md`](./Especificacion_Casuistica_ISO29119_Kalamo.md)
8. [`docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md`](./evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md)
9. [`entregables_metricas/resumen_estadistico_2026-12-05.json`](../../entregables_metricas/resumen_estadistico_2026-12-05.json)

### 8.2 Glosario

* **`Automation Bias`:** Tendencia a aceptar acríticamente resultados generados por sistemas automatizados o de IA sin verificación independiente.
* **`TR-IA-E2`:** Tasa de Rechazo de salidas de IA en Iteración 2 (`Rechazados / Evaluados × 100 = 8/38 = 21.05%`).
* **`TIH-IA-E2`:** Tasa de Intervención Humana Total (`(Modificados + Rechazados) / Evaluados × 100 = 12/38 = 31.58%`).
* **`Flakiness`:** Comportamiento no determinista de una prueba que aprueba o falla sin cambios en el código bajo prueba.

### 8.3 Historial de Cambios

| Versión | Fecha | Autor(a) / Rol | Descripción del Cambio |
| :---: | :---: | :--- | :--- |
| `1.0` | `2026-12-06` | Naykarid Villegas (Escriba y Auditor) | Emisión formal de la auditoría ISO 15289 / ISO 29119 / ISO 25059 / ISO 42001 y Bitácora Auditable `BRH-01..BRH-38` validando `TR-IA-E2 = 21.05%`. |
| **`2.0`** | **`2026-12-06`** | **Naykarid Villegas (Escriba y Auditor)** | **Actualización de cierre pre-entrega: incorporación de Anexo F (`4259841`), homologación con `23` KPIs y `92` ítems Jira (`89` activos), cierre de `AUD-15289-02/04` y `AUD-29119-03` (`run #47735393833`) y verificación de `AC-01/02/04/05`.** |
