# Plan de Aseguramiento de la Calidad del Software (PACS Final v2.0) — Sistema Kálamo

**Universidad Católica Andrés Bello (UCAB)** · Facultad de Ingeniería · Escuela de Ingeniería Informática  
**Asignatura:** Aseguramiento de la Calidad del Software (Semestre 2026-2) · **Docente:** Prof. Ernesto Suárez  
**Equipo Responsable:** Equipo 11 SQA · **Fecha de Emisión:** `2026-12-06` · **Versión:** `2.0` (Consolidado Final IEEE Std 730-2014)

---

## Ficha de Control Documental (ISO/IEC/IEEE 15289:2019 §7.6)

| Campo Normativo | Especificación Oficial Verificada |
| :--- | :--- |
| **Identificador y Documento Base** | `SQA-PACS-FINAL-011` · Evolución saneada y compactada de `Plantilla PAC - Equipo 11 v4.0` (`≤ 30 páginas`) |
| **Sistema Bajo Prueba (SUT)** | **Sistema Kálamo** ([`freddybit/Sistema-Kalamo`](https://github.com/freddybit/Sistema-Kalamo), rama `main`, commit `39a059c` — **intacto, 0 modificaciones**) |
| **Stack Tecnológico del SUT** | Backend: Java 21 + Spring Boot 3.5.7 + Spring Data JPA / Security + PostgreSQL 16 \| Frontend: React 19.2.0 + Axios 1.13.2 |
| **Repositorio SQA y Automatización** | [`freddybit/sqa-project`](https://github.com/freddybit/sqa-project) · Dashboard Live: [freddybit.github.io/sqa-project](https://freddybit.github.io/sqa-project/) |
| **Característica Objetivo (ISO 25010)** | **Confiabilidad** (*Madurez / Ausencia de fallos, Disponibilidad, Tolerancia a fallos y Recuperabilidad*) |
| **Marco Normativo Aplicado** | IEEE Std 730-2014, ISO/IEC/IEEE 29148:2018, 42010:2022, 29119-1/3/4, 15289:2019, 12207:2017, IEEE 1028, IEEE 1061, ISO/IEC 25010:2023, ISO/IEC 25059:2023 e ISO/IEC 42001:2023 |
| **Ecosistema Conectado** | Jira (`SCRUM`: 92 ítems / 89 activos, 53.5 h), Confluence (`3670018`, Anexos A–F), GitHub Actions (`#47735393833`), GitHub Pages, Teams, Google Drive |
| **Aprobación Humana del Equipo 11** | Freddy Fernández (Líder General), Carlos Pinto (Tester), Naykarid Villegas (Escriba-Auditor), Cristian Barrios (Métricas), Leonardo Chacón (DevOp) |

### Histórico de Revisiones

| Versión | Fecha | Responsable | Descripción del Cambio |
| :---: | :---: | :--- | :--- |
| `1.0` | `26/10/2026` | Freddy Fernández / Equipo 11 | Redacción inicial del PACS (Primer Avance `Plantilla PAC - Equipo 11 v4.0`) sobre Brief v1.3, ERS v1.3 y DAS v1.3. |
| `1.1` | `05/12/2026` | Equipo 11 | Ajuste preliminar en copia de trabajo `.docx` (corrección Verificación/Validación en §2.2, resumen de Walkthrough en §9.3 y enlaces a Planes de Métricas y Pruebas Unitarias). |
| `2.0` | `06/12/2026` | Equipo 11 (`redactor-pacs` + `auditor-iso`) | **PACS Final v2.0 (IEEE Std 730-2014):** aplicación de las 11 correcciones justificadas del Primer Avance (`C-01..C-11`), compactación sin duplicidades y consolidación integral de Fase Estática E2, Fase Dinámica (`85` casos), Arquitectura UML, Autoevaluación ISO 25010/IA, `23` KPIs, Conclusiones y Anexos A–F. |

---

## Propósito, Alcance, Dictamen Ejecutivo y Correcciones del Primer Avance

El propósito del Plan de Aseguramiento de la Calidad del Software (PACS) es consolidar la planificación, organización, dirección, ejecución, monitoreo, control y evaluación del aseguramiento de la calidad del **Sistema Kálamo** (plataforma web de gestión bibliotecaria de libros físicos y digitales en Venezuela en idioma español), conforme a **IEEE Std 730-2014 (§5.3.3)**. El alcance cubre de forma integrada la **Iteración 1** (Fase Estática documental sobre Brief v1.3, ERS v1.3 y DAS v1.3) y la **Iteración 2** (Fase Estática de código fuente, Auditoría ISO/IA, Fase Dinámica multinivel de `85` casos en CI/CD y monitoreo continuo de `23` KPIs). **Exclusión deliberada de no intrusión:** `freddybit/Sistema-Kalamo` (`commit 39a059c`) se mantuvo **100% intacto (`0` commits)** para garantizar objetividad; toda ejecución dinámica corrió sobre copias efímeras (`./sut` en CI y `/tmp/kalamo-sut-run` en local).

> **DICTAMEN DUAL DE ASEGURAMIENTO DE LA CALIDAD**
>
> 1. **Producto Evaluado (`Sistema-Kalamo`, commit `39a059c`):** **NO CONFORME — ALTO RIESGO DE CONFIABILIDAD.** En Fase Estática E2 incumplió el `100%` de los 22 criterios de inspección (`ICCC-INS = 0.00%`, `29` hallazgos `H-01..H-29`) y el Walkthrough arrojó `ICCC-WT = 2.44%` (`33/41` celdas en Falla). En Fase Dinámica (`85` casos ISO/IEC/IEEE 29119 ejecutados al `100%`), la tasa global de aprobación fue **`TAPD = 43.53%` (`37` PASS, `46` FAIL, `2` ERROR)**, confirmando **`32` defectos reales (`DEF-01..DEF-32`, `IDDP-C = 18.86` pts/módulo)** y una cobertura backend JaCoCo de **`60.36%`** (`405/671` líneas; meta `≥ 70.00%`).
> 2. **Proceso y Ecosistema SQA del Equipo 11:** **CONFORME Y AUDITADO (100% OPERATIVO).** El ecosistema agéntico (`1 + 10` agentes), el pipeline CI/CD de 5 jobs en GitHub Actions (`Run #47735393833`), la trazabilidad bidireccional (`ITBED = 100.00%`), la correlación esfuerzo-defectos (`PEARSON-E2 = 0.9193`, `p = 0.0272` sobre `53.5 h` en Jira `SCRUM`), el control humano sobre IA (`TR-IA-E1 = 21.21%`, `TR-IA-E2 = 21.05%`) y la autoevaluación (`ISO 25010 = 4.52/5`, `ISO 25059 = 4.71/5`, `ISO 42001 = 4.77/5`) alcanzan madurez plena con `0` KPIs pendientes.

| Dimensión Evaluada | Indicador Clave | Resultado Real | Umbral Objetivo | Estado |
| :--- | :--- | :---: | :---: | :---: |
| **Estática E1 (Brief/ERS/DAS)** | `CEE` / `CTF` / `INAR` / `TR-IA-E1` | `40%` / `0%` / `25%` / `21.21%` | `≥90%` / `100%` / `≥95%` / `10–30%` | SUT Rojo · IA Verde |
| **Estática E2 (Código SUT)** | `ICCC-INS` (22) / `ICCC-WT` (41) | **`0.00%`** (`29` H-xx) / **`2.44%`** (`33` Falla) | `≥ 85.00%` | **Rojo** |
| **Dinámica (85 Casos ISO 29119)** | `TAPD` (`55 PU + 20 PI + 10 PS`) | **`43.53%`** (`37/85` PASS; `32` DEF) | `≥ 95.00%` | **Rojo** |
| **Cobertura Código Real** | `CCLC-BACKEND` (JaCoCo) / `CCLC` (Jest) | **`60.36%`** (`405/671`) / **`20.70%`** | `≥ 70.00%` | **Rojo** |
| **Proceso y Gobernanza SQA** | `DRE` / `ITBED` / `TR-IA-E2` / `PEARSON-E2` | **`100%`** / **`100%`** / **`21.05%`** / **`0.9193`** | `≥85%` / `100%` / `10–30%` / `≥0.70` | **Verde** |
| **Autoevaluación Ecosistema** | ISO 25010 / ISO 25059 / ISO 42001 | **`4.52/5`** / **`4.71/5`** / **`4.77/5`** | `≥ 4.00 / 5.00` | **Verde** |

### Registro Formal de Correcciones Justificadas al Primer Avance (`C-01`–`C-11`)

En atención a la Sección 4 (*Integración del Primer Avance*) y la observación de auditoría `AUD-15289-04`, se documentan puntualmente las **11 correcciones sustanciales** ejecutadas sobre la base `Plantilla PAC - Equipo 11 v4.0` para sanear errores de forma, fondo y trazabilidad:

| ID | Deficiencia Detectada en Primer Avance (`PAC v4.0`) | Corrección Justificada en PACS Final (`v2.0`) | Evidencia / Norma |
| :-: | :--- | :--- | :--- |
| `C-01` | Portada con redacción `"de el"`, tabla de revisión con encabezados bilingües, pie heredado de plantilla externa (`2010`) y marcadores sin reemplazar en Propósito. | Saneamiento editorial completo en español formal, Ficha ISO 15289 §7.6, pie institucional UCAB 2026-2 y eliminación total de marcadores (`0` residuos). | `AUD-15289-04` / `audit_pre_entrega.py` |
| `C-02` | Identificación errónea de número de equipo y título de género del docente en §2.1 del borrador inicial. | Unificación estricta de identidad oficial como **Equipo 11** y **Prof. Ernesto Suárez** en todo el documento, PDF y Google Doc. | Portada, §2.1, `Guia_Exposicion_60min` |
| `C-03` | Inversión conceptual entre *Verificación* y *Validación* en §2.2, listas de chequeo y prosa transversal. | Corrección normativa estricta: **Verificación** (*cumplimiento frente a estándares/especificación*) vs. **Validación** (*idoneidad frente al negocio/usuario*). | IEEE 730, ISO 12207, §2.2 |
| `C-04` | Omisión de *Recuperabilidad* como 4ta subcaracterística y contradicción en *Disponibilidad* (`100%` en prosa vs. `≥ 95%` en tabla). | Incorporación explícita de las 4 subcaracterísticas de Confiabilidad, homologación única a `INAR ≥ 95.00%` y ampliación SMART `O1–O10`. | ISO/IEC 25010:2023, §1 |
| `C-05` | Duplicación de tablas de roles en §2.1 y §2.3 sin reflejar la evolución nominal ni el esfuerzo real. | Fusión en matriz única consolidada con evolución E1→E2 (`Tester`, `DevOp`, `Escriba-Auditor`), tickets `SCRUM` y worklogs (`53.5 h`). | Rúbrica §8, §2.3 |
| `C-06` | Sección §3 limitada a cuatro viñetas y marco §4 restringido a la fase estática inicial. | Estructuración ISO 15289 en §3 y ampliación normativa §4 con ISO 29119-1/3/4, ISO 15289, IEEE 1061, ISO 25059/42001, SOLID y Firefox 142+ en §4.4. | §3, §4, ISO 42001 |
| `C-07` | Fórmulas de §5 con sintaxis rota/incompleta y ausencia de métricas dinámicas e IA. | Normalización en notación matemática Unicode limpia, expansión a `23` KPIs sin pendientes y resolución de `PEARSON-E1` (`Var=0`) con `PEARSON-E2 = 0.9193`. | IEEE 1061, §5, §9.1 |
| `C-08` | Errata en entregable `SQA-1.3` (repetía texto de `SQA-1.2`) y cronograma detenido en `12/12` hitos de E1. | Corrección de `SQA-1.3` (*Listas de chequeo ERS refinadas*), actualización `SPI-SQA-E1 = 1.00 (13/13)` e integración de Iteración 2 (`SQA-2.1..2.5`, `1.00`). | §6.1, `resumen_estadistico` |
| `C-09` | Plan §7.1 con herramientas preliminares de prueba API/UI no adoptadas y cobertura unitaria genérica del `80%`. | Actualización al stack real en CI/CD (JUnit 5 + Mockito + `@WebMvcTest`, `@SpringBootTest` + PG16, Jest + RTL, Playwright + Chrome, JaCoCo CLI), técnicas ISO 29119-4 y meta `CCLC ≥ 70.00%`. | `.github/workflows/sqa-unit-tests.yml`, §7 |
| `C-10` | Flujo Jira §8 referido a prefijo preliminar sin pesos numéricos, sin estado vivo ni cierre de NC rechazadas E1. | Homologación total al tablero vivo `SCRUM` (`92` ítems, pesos `5/3/1`, etiqueta `sin-remediar-linea-base`), cierre `not planned` en GH (`7` NC) y depuración `BT-01` (`NC-09` en `SCRUM-49`). | Tablero Jira `SCRUM`, §8, §9.3 |
| `C-11` | Duplicación literal de tabla RNF entre §9.3 y §9.4 (con errata tipográfica en *Aprendizabilidad*) y falta de secciones finales. | Eliminación de redundancia, corrección ortográfica e integración de resultados reales E2 (§9), UML (§10), Autoevaluación (§11), Conclusiones (§12) y Anexos A–F (§13). | §9–§13, Anexos A–F Confluence |

---

## 1. Objetivos de Calidad

**Objetivo General Integrado:** Asegurar la **Confiabilidad** del Sistema Kálamo (*Madurez / Ausencia de fallos, Disponibilidad, Tolerancia a fallos y Recuperabilidad* bajo **ISO/IEC 25010:2023**) mediante la planificación, ejecución y auditoría sistemática de técnicas estáticas (inspección, walkthrough y auditoría normativa) y dinámicas multinivel (unitarias, integración sobre PostgreSQL 16 real y sistema E2E) soportadas por un ecosistema tecnológico automatizado (agentes `1+10` + MCP + CI/CD + monitoreo en vivo) que garantice trazabilidad bidireccional `100%` y gobernanza humana verificable de la IA.

### Matriz Consolidada de Objetivos SMART (`O1`–`O10`)

| ID | Dimensión / Subcaracterística | Objetivo SMART Consolidado (Iteración 1 + Iteración 2) | Indicador y Meta |
| :-: | :--- | :--- | :--- |
| `O1` | Madurez (ERS — E1) | Lograr que ≥ 90% de las HU de la ERS incluyan flujos alternos y manejo de errores en formato Dado-Cuando-Entonces al cierre E1. | `CEE ≥ 90.00%` |
| `O2` | Tolerancia a fallos (DAS — E1) | Verificar que el DAS especifique excepciones y control transaccional JPA/Hibernate con `0` NC críticas y `100%` de criterios TF conformes. | `CTF = 100%`, `IDDP ≤ 0.50` |
| `O3` | Disponibilidad (Req. Sup. — E1) | Garantizar no ambigüedad y verificabilidad en ≥ 95% de los requisitos suplementarios de disponibilidad y compatibilidad web. | `INAR ≥ 95.00%` |
| `O4` | Eficacia de Resolución (Proceso) | Cerrar el 100% de las NC y hallazgos confirmados tras corrección y re-inspección independiente (IEEE 730 Cláusula 5.5). | `TERN-E1 / TERN-G = 100%` |
| `O5` | Cumplimiento de Cronograma | Ejecutar el 100% de los hitos SQA planificados dentro del calendario oficial de Iteración 1 y 2. | `SPI-SQA ≥ 1.00` |
| `O6` | Confiabilidad en Código (Estática E2) | Evaluar 22 criterios `AF-01..RE-04` y 41 celdas de Walkthrough sobre `Sistema-Kalamo`, exigiendo ≥ 85% para aprobar conformidad del SUT. | `ICCC-INS ≥ 85%`, `ICCC-WT ≥ 85%` |
| `O7` | Verificación Dinámica (ISO 29119) | Diseñar y ejecutar al 100% una batería multinivel (unitaria, integración PG16, E2E Chrome) cubriendo Caja Blanca, Negra y Gris con meta SUT `TAPD ≥ 95%`, `CCLC ≥ 70%` y `TTFA = 100%`. | `ICEP = 100%`; SUT: `TAPD ≥ 95%`, `CCLC ≥ 70%` |
| `O8` | Trazabilidad y Gestión (Jira + GH) | Trazar bidireccionalmente el 100% de defectos (`DEF-01..32`) a criterios estáticos y Jira `SCRUM`, validando proporcionalidad esfuerzo-hallazgos (`r ≥ 0.70`). | `ITBED = 100%`, `PEARSON-E2 ≥ 0.70` |
| `O9` | Gobernanza de IA (ISO 25059/42001) | Someter el 100% de salidas IA a control humano auditable, manteniendo la tasa de rechazo en la banda saludable `10%–30%` (prevención de *automation bias*). | `TR-IA-E1/E2 ∈ [10%, 30%]` |
| `O10` | Madurez del Ecosistema (ISO 25010/IA) | Operar un ecosistema integrado con UML, MCP, CI/CD, GitHub Pages y Teams alcanzando puntaje ≥ 4.00/5.00 en autoevaluación ISO 25010 e IA. | Autoevaluación `≥ 4.00 / 5.00` |

---

## 2. Gestión

### 2.1 Organización e Independencia SQA (IEEE Std 730-2014 §4.1 y §5.3.6)

El aseguramiento de la calidad del Sistema Kálamo es ejecutado integralmente por los cinco integrantes del **Equipo 11**, con participación del docente evaluador **Prof. Ernesto Suárez** en las sesiones de revisión y defensa oral de 60 minutos. En estricto cumplimiento de **IEEE Std 730-2014 (§4.1 y §5.3.6)** e **ISO/IEC/IEEE 15289 (§10.17)**, el Equipo 11 opera con independencia organizativa y técnica respecto a los autores originales de `Sistema-Kalamo`. A nivel interno, la **Escriba y Auditora** (*Naykarid Villegas*) mantiene separación funcional respecto a la autoría de las pruebas automatizadas, los pipelines CI/CD y los scripts estadísticos, garantizando auditorías objetivas e imparciales.

### 2.2 Tareas y Responsabilidades (Verificación y Validación)

Corrigiendo la inversión conceptual presente en el borrador inicial (`C-03`) bajo **IEEE Std 730-2014** e **ISO/IEC/IEEE 12207:2017**:

* **Tarea 1 — Verificación (¿Construimos el producto correctamente según normas y especificaciones?):** Evalúa si los artefactos de trabajo (Brief v1.3, ERS v1.3, DAS v1.3 y código fuente en `Sistema-Kalamo`) satisfacen los requisitos sintácticos, semánticos, arquitectónicos y normativos mediante: (1) diseño y refinamiento de listas de chequeo e instrumento de 22 criterios; (2) inspección técnica de código (`AF-01..RE-04`, SOLID, complejidad ciclomática); (3) Walkthrough estructurado de confiabilidad (`44` celdas); (4) auditoría ISO 15289/29119 y bitácora IA (`BRH-01..38`); y (5) pruebas unitarias e integración automatizadas (`PU-01..55`, `PI-01..20`). *Responsables directos:* Tester (verificación funcional/dinámica), DevOp (arquitectura/infraestructura/CI) y Escriba-Auditora (normativa/trazabilidad).
* **Tarea 2 — Validación (¿Construimos el producto correcto para el dominio y usuario final?):** Confirma que el sistema y sus especificaciones responden a las necesidades operativas reales de la biblioteca en Venezuela (idioma español, gestión exclusiva de libros físicos y digitales, flujos reales de préstamo/devolución/catálogo) mediante: (1) alineación de HU y criterios Dado-Cuando-Entonces contra reglas de negocio del Brief; (2) ejecución de pruebas de sistema E2E en navegador real (`PS-01..10`) simulando operación bibliotecaria real; y (3) preparación del paquete integral para la defensa oral y evaluación final con **Prof. Ernesto Suárez**. *Responsables directos:* Líder General y Tester.

### 2.3 Matriz Consolidada de Responsabilidades por Rol (Evolución E1 → E2)

| Integrante | Rol E1 → Rol E2 (Rúbrica) | Responsabilidades Clave en E1 + E2 | Entregables a su Cargo | Jira `SCRUM` (Activos / Horas) |
| :--- | :--- | :--- | :--- | :---: |
| **Freddy Alejandro Fernández Tovar** | Líder General → **Líder General** | Planificación integral, dirección DAG del equipo y `orquestador-sqa`, gestión Jira `SCRUM`, monitoreo en vivo junto a Métricas, control de plazos y consolidación del PACS Final (`≤ 30` págs.). | PACS Final v2.0 (`.md`/`.pdf`/GDoc), Cronograma, `estado_linea_base_final.md`, Guía 60 min | `16` (`6` tareas, `5` DEF, `5` crit.) · **`8.5 h`** |
| **Carlos Enrique Pinto Abreu** | Líder Funcional → **Analista de Pruebas y Tester** | Comprensión del dominio Kálamo, listas ERS, casuística formal ISO 29119 (`85` casos Blanca/Negra/Gris), automatización y ejecución unitaria (`55` PU), integración PG16 (`20` PI) y sistema E2E (`10` PS). | `Especificacion_Casuistica_ISO29119`, `Informe_Resultados_Unitarias`, `Informe_Integral_Dinamicas`, suites JUnit/Jest/Playwright | `23` (`9` tareas, `12` DEF, `2` crit.) · **`14.5 h`** |
| **Naykarid Villegas** | Escriba → **Escriba y Auditor** | Interpretación de normas ISO/IEEE, inspección de código (`22` criterios / `29` H-xx), Walkthrough (`44` celdas) y matriz `ITBED = 100%`, auditoría ISO 15289/29119/IA (`TR-IA-E2`), publicación Confluence A–F y auditoría 30/30. | `Informe_Inspeccion_Codigo`, `Matriz_Trazabilidad`, `Informe_Auditoria_ISO_y_IA`, `Indice_Anexos`, Confluence A–F | `19` (`11` tareas, `4` DEF, `4` crit.) · **`9.5 h`** |
| **Cristian Alejandro Barrios Arnedo** | Líder de Métricas → **Líder de Métricas** | Definición operacional IEEE 1061, pipeline Python reproducible, Excel maestro (6 hojas), cálculo de `23` KPIs sin pendientes, Pareto 80/20, Gráfico *p*, `PEARSON-E2` y gráficos HD 200 DPI. | `Plan de Métricas`, `Libro_Maestro...xlsx`, `Informe_Estadistico_Metricas`, `resumen_estadistico.json`, Dashboard HTML, 5 PNGs | `12` (`5` tareas, `5` DEF, `2` crit.) · **`11.0 h`** |
| **Leonardo Enrique Chacón Agraz** | Líder Tecnológico → **DevOp** | Arquitectura UML ISO 42010 (`1+10` agentes + MCP + 6 procesos SQA), CI/CD 5 jobs en GitHub Actions, GitHub Pages, webhooks Teams, JaCoCo CLI y autoevaluación ISO 25010/25059/42001. | Infograma E1, `Arquitectura_Ecosistema_UML`, 3 UML SVG/PNG, `.github/workflows/sqa-unit-tests.yml`, `Autoevaluacion_ISO25010_IA` | `19` (`5` tareas, `6` DEF, `8` crit.) · **`10.0 h`** |

---

## 3. Documentación

Bajo **ISO/IEC/IEEE 15289:2019 (§7.6)**, se controla formalmente la línea base de artefactos del SUT evaluado y los productos de información SQA producidos por el Equipo 11:

| Categoría | Artefacto / Elemento Bajo Control | Ubicación / Versión Verificada | Uso en el Proceso SQA |
| :--- | :--- | :--- | :--- |
| **Artefactos del SUT (Intactos)** | Brief v1.3 (`6` págs.), ERS v1.3 (`8` págs.), DAS v1.3 (`20` págs.) | Línea base E1 (`34` págs. auditadas) | Base documental de verificación y validación en Iteración 1 (`33` NC evaluadas). |
| **Código Fuente SUT (Intacto)** | `freddybit/Sistema-Kalamo` (`46` Java main, `5` Java test, `34` FE, `pom.xml`, `application.yml`, `API.md`) | Rama `main`, commit **`39a059c`** (`0` cambios) | Objeto de inspección estática (`AF-01..RE-04`), Walkthrough y ejecución dinámica aislada. |
| **Entregable Principal SQA** | PACS Final v2.0 (MD, PDF Letter, DOCX y Google Doc reflejado) | `docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.*` + Drive | Documento maestro de gobierno IEEE 730 (`≤ 30` páginas) con consolidado E1+E2. |
| **Anexos Verificables E1 & E2** | Apéndices 1–3 y Excel E1 (Drive); Anexos A–F (Confluence `3670018`); Libro Excel E2, Dashboard HTML, Suites PU/PI/PS y Guía 60 min | Drive `Proyecto/`, Confluence `SCRUM`, `freddybit/sqa-project` | Evidencia detallada línea por línea, trazabilidad `100%`, logs CI/CD y soporte de defensa oral. |

---

## 4. Estándares y Guías

### 4.1 Estándares de Gobierno SQA y Ciclo de Vida
* **IEEE Std 730-2014:** Norma rectora del PACS; rige planificación, aseguramiento de producto (§5.4) y proceso (§5.5), independencia (§4.1, §5.3.6) y control de registros.
* **ISO/IEC/IEEE 12207:2017:** Define los procesos de verificación, validación y gestión de problemas a lo largo de las iteraciones estática y dinámica.
* **IEEE Std 1028-2008:** Metodología formal para inspecciones técnicas y Walkthroughs ejecutados en E1 y E2.
* **ISO/IEC/IEEE 15289:2019:** Estructura el contenido obligatorio de planes e informes SQA (§7.6, §10.17, §10.50, §10.62, §10.74), habilitando la delegación de anexos extensos.

### 4.2 Estándares para Requisitos, Arquitectura y Código
* **ISO/IEC/IEEE 29148:2018 + INVEST, 3 C's y BDD:** Evalúa completitud, no ambigüedad, verificabilidad y escenarios de error (*Dado–Cuando–Entonces*) en Brief y ERS.
* **ISO/IEC/IEEE 42010:2022 + OMG UML:** Audita vistas arquitectónicas, stakeholders y decisiones arquitectónicas (`ADR-SQA`) tanto en el DAS del SUT como en el ecosistema SQA.
* **Principios SOLID y Complejidad Ciclomática:** Criterios de construcción con calidad aplicados sobre los servicios Java (`SRP`, `LSP`, `DIP`, `ISP/OCP`) y medición de rutas de decisión `v(G)`.

### 4.3 Estándares de Pruebas, Calidad de Producto y Gobernanza de IA
* **ISO/IEC/IEEE 29119 (Partes 1, 3 y 4):** Estrategia basada en riesgos, trazabilidad *Test Basis ↔ Test Oracle*, informes y técnicas Caja Blanca, Caja Negra y Caja Gris.
* **IEEE Std 1061:** Operacionalización matemática y validación estadística de los 23 indicadores de producto, proceso y proyecto.
* **ISO/IEC 25010:2023 (SQuaRE):** Modela la **Confiabilidad** del SUT (*Madurez/Ausencia de fallos, Disponibilidad, Tolerancia a fallos, Recuperabilidad*) y las 9 características de autoevaluación del ecosistema.
* **ISO/IEC 25059:2023 e ISO/IEC 42001:2023:** Evalúan calidad funcional/en uso y sistema de gestión de IA, respaldados por el *Contrato de Confidencialidad y Uso Ético* y bitácora `BRH-01..38`.

### 4.4 Restricciones de Dominio Kálamo, Compatibilidad Web y Diseño
* **Dominio (Brief):** Idioma español formal obligatorio, operación en Venezuela, alcance exclusivo a libros físicos y digitales, y acceso 100% web.
* **Compatibilidad y Diseño:** Soporte web especificado para **Google Chrome 140+, Firefox 142+, Edge 140+ y Safari 25+**, arquitectura en capas y nomenclatura `UpperCamelCase`.

### 4.5 Resumen Visual de Estándares por Artefacto

| Artefacto / Frente | Estándares / Guías Aplicables | Aspectos Clave Verificados (E1 + E2) |
| :--- | :--- | :--- |
| **Brief y ERS (HU / Req. Sup.)** | ISO/IEC/IEEE 29148, INVEST, 3 C's, BDD, ISO 25010 | Reglas de negocio, escenarios de error Dado-Cuando-Entonces, precisión y no ambigüedad (`CEE`, `INAR`). |
| **DAS y Código Fuente SUT** | ISO/IEC/IEEE 42010, UML, IEEE 1028, SOLID, ISO 25010 | Vistas, transacciones JPA, excepciones, `22` criterios `AF-01..RE-04`, `44` celdas WT y complejidad `v(G)`. |
| **Suites y Evidencias Dinámicas** | ISO/IEC/IEEE 29119-1/3/4, IEEE 1061 | Casuística Blanca/Negra/Gris (`85` casos), cobertura JaCoCo/Jest (`CCLC`), `TAPD`, `TTFA`, `IDDP-C`. |
| **Proceso, Documentación e IA** | IEEE 730, ISO 12207, ISO 15289, ISO 25059, ISO 42001 | Independencia auditora, `ITBED = 100%`, `TR-IA-E1/E2`, bitácora `BRH-01..38` y autoevaluación ecosistema. |

---

## 5. Métricas

### 5.1 Marco Operacional IEEE 1061 y Fórmulas Clave (`23` KPIs)

Corrigiendo las fórmulas truncadas de `PAC v4.0` (`C-07`) bajo **IEEE Std 1061**, el cuadro de mando consolida **9 KPIs de Entrega 1** y **14 KPIs de Entrega 2** (`11` Producto, `7` Proceso, `5` Proyecto), todos con fuente verificable en `resumen_estadistico_2026-12-05.json` y `Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx`:

* **Métricas Estáticas Documentales (E1):**
  * `CEE = (N_HU_Error / N_HU_Total) × 100` *(Meta ≥ 90%)* · `IDDP = (5·NC_crít + 3·NC_may + 1·NC_men) / N_vistas` *(Meta ≤ 0.50)*
  * `INAR = (RS_NoAmb / RS_Total) × 100` *(Meta ≥ 95%)* · `CTF = (Criterios_TF_Conformes / Total_Criterios_TF) × 100` *(Meta 100%)*
  * `DENS-NC = Total_NC_Confirmadas / Páginas_Auditadas` *(Meta ≤ 0.50)* · `TERN-E1 = (NC_Cerradas / NC_Confirmadas) × 100` *(Meta 100%)*
* **Métricas de Código, Dinámicas y Producto (E2):**
  * `ICCC-INS = (Criterios_Cumplen / 22) × 100` *(Meta ≥ 85%)* · `ICCC-WT = (Celdas_Pasa / 41) × 100` *(Meta ≥ 85%)*
  * `TAPD = (Pruebas_PASS / Total_Ejecutadas) × 100` *(Meta ≥ 95%)* · `TTFA = (Negativos_Sin_HTTP500_Ni_CaidaUI / Total_Negativos) × 100` *(Meta 100%)*
  * `CCLC-BACKEND = (Líneas_Cubiertas_JaCoCo / Total_Líneas) × 100` y `CCLC = Statements_Jest_%` *(Meta ≥ 70%)*
  * `IDDP-C = (5·DEF_Crít + 3·DEF_May + 1·DEF_Men) / 7 módulos` *(Meta ≤ 1.00)*
* **Métricas de Proceso, Gobernanza IA y Proyecto (E1 + E2):**
  * `TERN-G = (Hallazgos_Cerrados / 91_Totales) × 100` *(Meta 100%)* · `DRE = (Hallazgos_Aislados_PreLib / Total_Hallazgos) × 100` *(Meta ≥ 85%)*
  * `ITBED = (DEF_Enlazados_Criterio_y_Jira / 32) × 100` *(Meta 100%)* · `TR-IA = (Ítems_IA_Rechazados / Total_Evaluados) × 100` *(Banda 10%–30%)*
  * `SPI-SQA = Hitos_Ejecutados / Hitos_Planificados` *(Meta ≥ 1.00)* · `ICEP = (Casos_Ejecutados / Planificados) × 100` *(Meta 100%)*

### 5.2 Análisis Estadístico Complementario (Densidad, Pareto 80/20, Gráfico *p* y Pearson)

1. **Comparación de Densidad E1 vs. E2:** Contrasta `DENS-NC` documental (`0.76 NC/pág.`) e `IDDP` (`2.88`) contra `IDDP-C` en código (`18.86`), evidenciando cómo las omisiones de especificación se amplificaron en implementación.
2. **Pareto 80/20 (`132` pts / `7` Módulos):** Clasifica el riesgo ponderado (`5C + 3M + 1m`) para identificar los módulos *Vital Few* (`≥ 80%` acumulado) y los criterios `AF..RE` que concentran el mayor impacto.
3. **Gráfico de Control Estadístico *p*:** Evalúa las `10` muestras dinámicas (`N = 85`) con límites variables `3σ` (`LCS_3σ` / `LCI_3σ`) y zona de alerta `2σ–3σ` para distinguir variabilidad aleatoria de inestabilidad estructural por capa.
4. **Correlación Esfuerzo vs. Defectos (`PEARSON-E2`):** Calcula `r = Σ(X_i − X̄)(Y_i − Ȳ) / √[Σ(X_i − X̄)² · Σ(Y_i − Ȳ)²]` y Spearman `ρ` sobre horas reales en Jira (`X`) frente a defectos detectados (`Y`). La meta `r ≥ 0.70` valida proporcionalidad entre esfuerzo y hallazgos, superando la indeterminación de E1 (`Var(X) = 0` por sesión conjunta uniforme de `1.5 h`).

---

## 6. Cronograma de SQA

### 6.1 Ciclo Iterativo y Cronograma Detallado (Iteración 1 + Iteración 2)

De acuerdo con **IEEE Std 730-2014 (§4.5)** e **ISO/IEC/IEEE 12207:2017**, el plan se organizó en dos iteraciones ejecutadas al 100% y una tercera etapa proyectada tras remediación del SUT: **(1) Iteración 1 (Fase Estática Documental E1):** `SQA-1.1..SQA-1.13` ejecutadas hasta el `26/10/2026`; **(2) Iteración 2 (Estática Código + Dinámica + Métricas + Ecosistema):** `SQA-2.1..SQA-2.5` ejecutadas entre noviembre y el `14/12/2026`; y **(3) Iteración 3 (Ciclo 2 de Regresión Post-Remediación y Defensa Oral):** ejecución automática vía `workflow_dispatch` cuando el SUT implemente las Olas 1–3 y exposición oral de 60 minutos.

| Código | Actividad SQA Ejecutada (Iteración 1 e Iteración 2) | Artefacto / Ámbito | Responsable | Periodo | Entregable Verificado |
| :--- | :--- | :--- | :--- | :---: | :--- |
| **`SQA-1.1–1.2`** | Planificación PACS v1.0 y despliegue base de Jira, Confluence y GitHub (`#4–#36`). | PACS + Ecosistema | Líder Gen., Escriba, DevOp | Sem. 1–2 | `PAC v4.0` + espacio compartido activo |
| **`SQA-1.3–1.5`** | Refinamiento de listas ISO 29148/42010 (`C-08`: listas ERS y DAS) + diseño de métricas E1. | ERS, DAS, Métricas | Tester, DevOp, Métricas | Sem. 2–4 | Listas chequeo ERS/DAS + matriz KPIs E1 |
| **`SQA-1.6–1.8`** | Inspección/Walkthrough `S-01..S-03` de Brief, ERS, DAS y Req. Suplementarios (`33` NC → `26` conf., `7` rech.). | Brief, ERS, DAS (`34` p.) | Equipo 11 completo | Sem. 4–5 | Registro NC, `INAR=25%`, `CEE=40%`, `CTF=0%` |
| **`SQA-1.9–1.13`** | Gestión NC en GH, métricas E1, Apéndices 1–3, PDF ≤ 30 p. y entrega M7 (`13/13` hitos). | Apéndices 1–3, M7 | Líder Gen. + Equipo 11 | Sem. 5–6 (`26/10`) | `Kalamo_SQA_Fase_Estatica.xlsx`, Ap. 1–3 |
| **`SQA-2.1`** | Inspección estática de código (`22` criterios `AF-01..RE-04` / `29` H-xx) y Walkthrough (`44` celdas) + `SCRUM-73..94`. | `Sistema-Kalamo` (`39a059c`) | Escriba-Auditor + Equipo | Sem. 7–11 | `Informe_Inspeccion_Codigo`, `Walkthrough.pdf`, `Matriz_Trazabilidad` |
| **`SQA-2.2`** | Diseño casuística ISO 29119 (`85` casos) y automatización PU (`55`), PI PG16 (`20`), E2E (`10`) + JaCoCo CLI (`SCRUM-43..72,95,96`). | Suites BE/FE/E2E + BD | Analista y Tester + DevOp | Sem. 10–12 | `Especificacion_Casuistica`, `Informe_Integral_Dinamicas`, `DEF-01..32` |
| **`SQA-2.3`** | Auditoría normativa ISO 15289/29119/25059/42001, saneamiento `BT-01` (`SCRUM-49`) y bitácora `BRH-01..38`. | 8 familias de artefactos | Escriba y Auditor | Sem. 12 | `Informe_Auditoria_ISO_y_IA` (`TR-IA-E2 = 21.05%`) |
| **`SQA-2.4`** | Pipeline Python, Excel Maestro 6 hojas, `23` KPIs (`0` pendientes), worklogs Jira (`53.5 h`), 5 PNGs y GitHub Pages. | Métricas y Dashboard | Líder de Métricas + Líder | Sem. 12 | `Libro_Maestro...xlsx`, `Informe_Estadistico`, `PEARSON-E2 = 0.9193` |
| **`SQA-2.5`** | Arquitectura UML (3 diagramas), CI/CD 5 jobs (`#47735393833`), Teams, Autoeval. 25010/IA, Confluence A–F, PACS v2.0 y Guía 60 min (`5/5` hitos). | Ecosistema + Cierre | DevOp, Escriba, Líder Gen. | Hasta `14/12` | Confluence `3670018`, PACS PDF/GDoc `≤ 30` p., Auditoría `30/30` |

### 6.2 Monitoreo, Control de Desviaciones y Umbrales `SPI-SQA`

El Líder General y el Líder de Métricas monitorean semanalmente `SPI-SQA = Hitos_Ejecutados / Hitos_Planificados`: **Zona Verde (`≥ 1.00`)** ejecución en plazo (alcanzada en ambas iteraciones: `1.00` con `13/13` y `5/5`); **Zona Amarilla (`0.85–0.99`)** reasignación interna de soporte; **Zona Roja (`< 0.85`)** sesión extraordinaria enfocada en hallazgos críticos.

---

## 7. Pruebas

### 7.1 Estrategia Multinivel y Técnicas ISO/IEC/IEEE 29119-4

Actualizando el plan preliminar (`C-09`) al stack real ejecutado en CI/CD (`.github/workflows/sqa-unit-tests.yml`) bajo **IEEE 730 (§5.4.4, §5.5.4)** e **ISO/IEC/IEEE 29119-1/3/4**, la estrategia combinó **85 casos trazables (`ICEP = 100.00%`)** cruzando las tres familias de enfoques:

| Nivel de Prueba | Alcance Técnico en Sistema Kálamo | Instrumentación Real (CI/CD + Local) | Criterio de Éxito (`O7`) |
| :--- | :--- | :--- | :--- |
| **Estática (E1 y E2)** | Brief/ERS/DAS (`34` p.), `46` Java + `34` FE, SOLID, `v(G)`, `44` celdas WT. | Listas ISO 29148/42010, Instrumento `22` criterios, `Walkthrough.pdf`, Jira `SCRUM-73..94`. | `ICCC-INS ≥ 85%`, `ICCC-WT ≥ 85%`, `TERN = 100%`. |
| **Unitaria (`55` PU)** | Amb. A (`44`): servicios/DTOs; Amb. B (`6`): `@WebMvcTest`; Amb. C (`5`): React/API. | JUnit 5, Mockito, Hibernate Validator, MockMvc, Jest + RTL (`-Duser.timezone=UTC`). | `TAPD ≥ 95%` (SUT), `CCLC ≥ 70%` (JaCoCo/Jest). |
| **Integración (`20` PI)** | Contratos HTTP, PostgreSQL 16 real, `UNIQUE`, `@Transactional`, `SecurityFilterChain`. | `@SpringBootTest(RANDOM_PORT)` + `TestRestTemplate` + Docker PG 16 + JaCoCo CLI `0.8.12`. | HTTP `200/201/400/404/409` JSON sin `302/500`, `TTFA = 100%`. |
| **Sistema E2E (`10` PS)** | Login, CRUDs completos, cascada libro, doble envío, error `409`/red en UI real. | Playwright `1.50` + Google Chrome headless sobre Spring `:8080` + build React `:3000`. | Flujos completos sin caída DOM ni rutas bloqueantes. |
| **Aceptación / Defensa** | Sustentación ante docente (`60` min) y Ciclo 2 futuro post-remediación. | `Guia_Exposicion_60min_Equipo11.md` + `workflow_dispatch` (`sut_ref`). | Defensa `30/30` y regresión verde tras Olas 1–3. |

* **Caja Blanca (*Estructural*):** Cobertura de sentencias, ramas y caminos en `PrestamoServiceImpl`, `LibroServiceImpl`, `UsuarioServiceImpl`, `AutorServiceImpl`, `EditorialServiceImpl`, verificación por reflexión de `@Transactional`, detección de unboxing `Long` nulo y medición real **JaCoCo (`CCLC-BACKEND`)**.
* **Caja Negra (*Especificación*):** Partición de Equivalencia (PE), Valores Límite (AVL: edad `17 vs 18` años en `PU-24/25`, `fechaFin < fechaInicio` en `PU-06/PI-03`, año `-500/2099` en `PU-39`), **Tabla de Decisión (6 reglas)** para creación de préstamo (`R1` válida `201`, `R2` usuario `404`, `R3` libro `404`, `R4` libro no disponible `409`, `R5` fecha inválida `400`, `R6` bloqueo doble envío UI) y **Transición de Estados (6 aristas)** del ciclo `Libro (DISPONIBLE / PRESTADO / MANTENIMIENTO) ↔ Préstamo (ACTIVO / DEVUELTO)`.
* **Caja Gris (*Informada por Arquitectura*):** `@WebMvcTest`, consultas SQL a `information_schema.table_constraints` (`PI-11/14`), verificación de `SecurityFilterChain` (`/error → /login`, `PI-10/12/13/19/20`), inspección de hashes BCrypt (`PI-18`), `route.abort` (`PS-08`) y latencia controlada de `350 ms` (`PS-07`).

### 7.2 Criterios de Aceptación, Suspensión y Hoja de Ruta de Remediación (Olas 1–3)

El cierre conforme del producto exige `100%` de casos críticos en `PASS`, `TERN-G = 100%` en críticos/mayores y `CCLC ≥ 70%`. Las pruebas dinámicas se suspenden si fallas de entorno o caída de PostgreSQL impiden ejecutar `> 25%` del catálogo (no ocurrió en ninguna corrida). **Plan de remediación recomendado al SUT (fuera de alteración directa):** **Ola 1 (Críticos):** lógica transaccional en `PrestamoServiceImpl`, guardias anti-NPE, `GlobalExceptionHandler` completo + `/error` en `SecurityConfig`, DTO `UsuarioResponse` y `@Valid`; **Ola 2 (Estabilidad):** `UNIQUE`/`@Version`/Flyway, contrato JSON unificado (`.mensaje`/`.message`), `isSubmitting`, `timeout`, `"Reintentar"`, `Pageable` y Actuator; **Ola 3 (Higiene):** purga de `12` archivos legacy muertos, sincronización de `API.md` y plan `pg_dump`/`pg_restore`.

---

## 8. Resolución de Problemas

### 8.1 Clasificación y Niveles de Severidad Ponderada

Conforme a **IEEE Std 730-2014 (§5.3.5, Anexo C)** e **ISO/IEC/IEEE 15289 (§10.36)**, toda no conformidad o defecto se pondera mediante `5·Crítica + 3·Mayor + 1·Menor`:

| Severidad (Peso) | Criterio de Impacto Técnico y Normativo (E1 + E2) | Atención Máxima |
| :--- | :--- | :---: |
| **Crítica (peso `5`)** | Viola restricciones del negocio, integridad transaccional ACID/JPA, seguridad/exposición de credenciales, redirección `/error → /login`, HTTP `500` o falta de escenarios de error en flujos principales. Bloquea liberación. | `≤ 24 horas` |
| **Mayor (peso `3`)** | Ambigüedad en requisitos suplementarios, degradación de diagnóstico/disponibilidad (sin `Pageable`, contrato JSON inconsistente, `deleteById` silencioso, destrucción de vista React ante `409`). | `≤ 48 horas` |
| **Menor (peso `1`)** | Higiene estructural, estilo, erratas o deuda de bajo riesgo inmediato (código legacy no empaquetado, nomenclatura, fechas dependientes de zona horaria). | `≤ 72 horas` |

### 8.2 Ciclo de Vida Operativo en Jira (`SCRUM`) y Trazabilidad

1. **Detección y Registro Unívoco (`C-10`):** En Entrega 1 las `26` NC confirmadas permanecen abiertas en GitHub Issues (`#4–#36`) y las `7` rechazadas se cerraron explícitamente como `CLOSED (not planned)` (`#12, 14, 21, 29, 30, 31, 35`). En Jira Cloud **`SCRUM`** se gestionan **`92` ítems totales (`89` activos `SCRUM-8..96` + `3` ítems plantilla `SCRUM-3/4/7` en `Rechazado`)**, con **`54` ítems tipo `Error`** (`DEF-01..30` en `SCRUM-43..72`, `22` criterios `AF-01..RE-04` en `SCRUM-73..94`, `DEF-31` en `SCRUM-95` y `DEF-32` en `SCRUM-96`), **`43` enlaces `Relates`** criterios↔defectos (`89` enlaces totales incluyendo `Blocks`) y **`18` worklogs reales (`53.5 h`)**.
2. **Mitigación de Workflow (`AUD-29119-02`) y Depuración `BT-01`:** Dado que el estado `Aprobado` del flujo *Team-Managed* en `SCRUM-43..72` carece de transición saliente vía API, se aplicó la etiqueta **`sin-remediar-linea-base`** para consultar por JQL con exactitud los `30` defectos unitarios junto a `SCRUM-95/96`, manteniendo `TERN-G = 0.00%` (`0/91`) al estar el SUT congelado. Asimismo, la auditoría depuró `SCRUM-49` (`DEF-07`), eliminando `NC-09` (rechazada en E1) y trazándolo correctamente a `NC-16` y `NC-21`.
3. **Subsanación y Re-inspección Independiente (Ciclo 2):** Al aplicar el equipo de desarrollo las Olas 1–3, un integrante distinto al autor validará el commit contra CI/CD antes de transicionar los tickets a *Cerrado*.

### 8.3 Mecanismo de Escalado y Resolución de Conflictos

Todo defecto crítico sin plan en `24 h` escala al **Líder General** (*Freddy Fernández*) para sesión de alineación de `30 min`. Las divergencias normativas sobre dominio/pruebas recaen en el **Tester** (*Carlos Pinto*), las técnicas/arquitectónicas en el **DevOp** (*Leonardo Chacón*) y las de estándares/documentación en la **Escriba-Auditora** (*Naykarid Villegas*), emitiendo el Líder General el dictamen de cierre si hay empate.

---

## 9. Registros de Calidad y Resultados Consolidados (E1 + E2)

### 9.1 Registros y Tablero Consolidado de Métricas (`23` KPIs — `0` Pendientes: `14` Rojo · `8` Verde · `1` N/A)

![Semáforo Consolidado de 23 KPIs SQA](../../entregables_metricas/graficos/semaforo_kpis_2026-12-05.png)

*Figura 9.1. Semáforo maestro de los 23 KPIs consolidados (Producto, Proceso y Proyecto) sin indicadores pendientes.*

| Ent. | ID | Métrica | Tipo | Valor Real | Umbral | Brecha | Semáforo | Interpretación Técnica Verificada |
| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| E1 | `CEE` | Cobertura Escenarios Error | Prod. | **40.00% (2/5)** | `≥ 90%` | `-50.00 pp` | **Rojo** | 60% de HU sin flujo alterno/error ni BDD. |
| E1 | `IDDP` | Densidad Defectos DAS | Prod. | **2.88 (23/8)** | `≤ 0.50` | `+2.38` | **Rojo** | 2 Crít, 4 May, 1 Men en 8 vistas. |
| E1 | `INAR` | No Ambigüedad Requisitos | Prod. | **25.00% (1/4)** | `≥ 95%` | `-70.00 pp` | **Rojo** | 75% de req. suplementarios ambiguos. |
| E1 | `CTF` | Tolerancia a Fallos DAS | Prod. | **0.00% (0/4)** | `100%` | `-100.00 pp` | **Rojo** | Sin excepciones ni transacciones en DAS. |
| E1 | `TERN-E1` | Resolución NC (E1) | Proc. | **0.00% (0/26)** | `100%` | `-100.00 pp` | **Rojo** | 26 NC abiertas (7 rechazadas excluidas). |
| E1 | `TR-IA-E1` | Rechazo Hallazgos IA (E1) | Proc. | **21.21% (7/33)** | `10–30%` | `0.00 pp` | **Verde** | Filtro crítico humano óptimo en E1. |
| E1 | `DENS-NC` | Densidad NC Documental | Proc. | **0.76 NC/pág.** | `≤ 0.50` | `+0.26` | **Rojo** | Brief `0.50` \| ERS `2.00` \| DAS `0.35`. |
| E1 | `SPI-SQA-E1` | Desempeño Cronograma E1 | Proy. | **1.00 (13/13)** | `≥ 1.00` | `0.00` | **Verde** | 100% de hitos E1 ejecutados en plazo. |
| E1 | `PEARSON-E1` | Esfuerzo vs. NC (E1) | Proy. | **No calculable** | `≥ 0.70` | `N/A` | **N/A** | Caso borde `Var(X)=0` (`X=1.5h` cte.). |
| E2 | `ICCC-WT` | Cumpl. Walkthrough | Prod. | **2.44% (1/41)** | `≥ 85%` | `-82.56 pp` | **Rojo** | Sin falla `19.51% (8/41)`; Falla `80.49%`. |
| E2 | `ICCC-INS` | Cumpl. Inspección Código | Prod. | **0.00% (0/22)** | `≥ 85%` | `-85.00 pp` | **Rojo** | `0/22` criterios; `29` hallazgos `H-01..29`. |
| E2 | `TAPD` | Aprobación Dinámica (85) | Prod. | **43.53% (37/85)** | `≥ 95%` | `-51.47 pp` | **Rojo** | PU `45.45%`, PI `35.00%`, E2E `50.00%`. |
| E2 | `CCLC` | Cobertura FE (Jest) | Prod. | **20.70% (159/768)** | `≥ 70%` | `-49.30 pp` | **Rojo** | Branches `9.57%`, Lines `20.64%`. |
| E2 | `CCLC-BACKEND` | Cobertura BE (JaCoCo) | Prod. | **60.36% (405/671)** | `≥ 70%` | `-9.64 pp` | **Rojo** | 70 pruebas BE (`50.37%` solo unitarias). |
| E2 | `TTFA` | Tolerancia Fallos (Neg.) | Prod. | **52.63% (10/19)** | `100%` | `-47.37 pp` | **Rojo** | Unitaria `52.63%`, API/UI `0.00%`. |
| E2 | `IDDP-C` | Densidad Ponderada Cód. | Prod. | **18.86 (132/7)** | `≤ 1.00` | `+17.86` | **Rojo** | `32` DEF (`8` comp: `16.50`; `30` PU: `17.43`). |
| E2 | `TERN-G` | Resolución Global (E1+E2) | Proc. | **0.00% (0/91)** | `100%` | `-100.00 pp` | **Rojo** | `26 NC + 33 WT + 32 DEF = 91` (SUT intacto). |
| E2 | `DRE` | Remoción Pre-Liberación | Proc. | **100.00% (91/91)** | `≥ 85%` | `+15.00 pp` | **Verde** | 91 fallas aisladas antes de producción. |
| E2 | `TR-IA-E2` | Rechazo Salidas IA (E2) | Proc. | **21.05% (8/38)** | `10–30%` | `0.00 pp` | **Verde** | Bitácora `BRH-01..38`; `TIH-IA = 31.58%`. |
| E2 | `ITBED` | Trazabilidad Est.–Din. | Proc. | **100.00% (32/32)** | `100%` | `0.00 pp` | **Verde** | 100% DEF enlazados a criterios y Jira. |
| E2 | `SPI-SQA-E2` | Desempeño Cronograma E2 | Proy. | **1.00 (5/5)** | `≥ 1.00` | `0.00` | **Verde** | Todas las fases y anexos completados. |
| E2 | `ICEP` | Ejecución Plan (85 casos) | Proy. | **100.00% (85/85)** | `100%` | `0.00 pp` | **Verde** | `55 PU + 20 PI + 10 PS` sin omisiones. |
| E2 | `PEARSON-E2` | Correlación Esfuerzo–DEF | Proy. | **0.9193 (r)** | `≥ 0.70` | `+0.2193` | **Verde** | `53.5 h` Jira (`18` worklogs); `p = 0.0272`. |

![Análisis de Pareto 80/20 sobre 32 Defectos](../../entregables_metricas/graficos/pareto_modulos_2026-12-05.png)

*Figura 9.2. Pareto 80/20 (`132` pts / `7` módulos): 5 módulos Vital Few acumulan `85.61%` del riesgo (`Préstamo` `26.52%`, `Libro` `16.67%`, `Seguridad/Advice` `15.15%`, `Usuario` `14.39%`, `Frontend` `12.88%`); `AF-03` + `AF-02` explican `46.97%`.*

![Comparativa de Tasa de Fallo por Subcaracterística ISO/IEC 25010](../../entregables_metricas/graficos/comparativa_subcaracteristicas_2026-12-05.png)

*Figura 9.3. Evolución de tasa de fallo por subcaracterística ISO/IEC 25010 entre Fase Estática (Walkthrough/Inspección) y Fase Dinámica.*

![Gráfico de Control Estadístico p Consolidado](../../entregables_metricas/graficos/grafico_p_confiabilidad_2026-12-05.png)

*Figura 9.4. Gráfico p consolidado (`N = 85`, `D = 48`, `p̄ = 56.47%`): ninguna muestra excede `3σ` (proceso de prueba estable), pero `Controladores/Advice` (`100%` fallo, supera `LCS_2σ = 96.95%`) y `UsuarioServiceImplTest` (`20%` fallo, cercano a `LCI_3σ = 9.44%`) muestran alertas `2σ–3σ`.*

* **Interpretación de `PEARSON-E2 = 0.9193`:** Contrastando los `18` worklogs reales de Jira `SCRUM` (`53.5 h`: Carlos `14.5 h / 11 DEF PU`, Cristian `11.0 h / 5`, Leonardo `10.0 h / 5`, Naykarid `9.5 h / 4`, Freddy `8.5 h / 5`; media `10.70 h`, `Var(X) = 5.3250`, `s_X = 2.3076`), Pearson frente a `DEF-01..30` arroja **`r = 0.9193` (`p = 0.0272 < 0.05`, Spearman `ρ = 0.6708`)** y con sensibilidad `32` DEF **`r = 0.9148` (`p = 0.0295`)**, confirmando proporcionalidad estadística real al `95%` de confianza.

### 9.2 Revisiones Estáticas (E1 Documental + E2 Inspección de Código)

1. **Entrega 1 (Sesiones `S-01` ERS, `S-02` DAS y `S-03` Brief del `24/10/2026`):** Se revisaron `34` páginas (`Brief` `6`, `ERS` `8`, `DAS` `20`). De `33` NC propuestas, el equipo confirmó **`26` (`78.79%`, GitHub `#4–#36`)** y rechazó **`7` (`TR-IA-E1 = 21.21%`)**: `ERS` presentó la mayor densidad (`2.00 NC/pág.`, `16` conf. / `3` rech., `LC-HU 57.8%`, `LC-RF 88.8%`, `LC-RNF 66.7%`); `DAS` acumuló `7` conf. / `3` rech. (`0.35 NC/pág.`, `LC-DAS 53.3%`, 2 Críticas: SQLite vs. PostgreSQL `NC-20` y sin transacciones `NC-21`); `Brief` sumó `3` conf. / `1` rech. (`0.50 NC/pág.`, `LC-Brief 37.5%`). Todas las debilidades documentales viajaron al código.
2. **Entrega 2 (Inspección Estática de Código — `22` Criterios `AF-01..RE-04` en `SCRUM-73..94`):** Evaluó `46` archivos Java de producción, `5` Java test, `pom.xml`, `application.yml`, `API.md`, `README.md` y `34` archivos Frontend. El resultado fue **`ICCC-INS = 0.00% (0/22)`**, consolidando **`29` hallazgos (`H-01..H-29`)** con **`113` pts ponderados**: **`15` Críticos (`51.72%`)**, **`12` Mayores (`41.38%`)** y **`2` Menores (`6.90%`)** (`17` Omisión, `9` Impl. Incorrecta, `3` Inconsistencia).

| Subcaracterística ISO 25010 | Criterios | Cumplen / No | Hallazgos Clave Verificados (`archivo:línea` en `Sistema-Kalamo`) |
| :--- | :---: | :---: | :--- |
| **Madurez / Ausencia de fallos** | `AF-01..06` (`6`) | `0` / `6` Crít. | `H-01/02` (4 stubs vacíos, sin JaCoCo); `H-03` (`PrestamoServiceImpl.java:40` `//Implementar la logica de negocio`, sin disponibilidad ni devolución); `H-04/07` (`LibroServiceImpl:67,132` NPE unboxing; `EditorialServiceImpl:33` `.get()`); `H-05/06/23` (borrado físico de usuarios, exposición hashes bcrypt, login con `activo=false`); `H-11/12/16` (`6` `@RequestBody` sin `@Valid`); `H-17/18/24` (legacy con `SyntaxError` y desfase `API.md`). |
| **Disponibilidad** | `DI-01..04` (`4`) | `0` / `4` (`DI-03` escaló) | `H-19` (`api.js:3-8` sin `timeout`, llamadas secuenciales); `H-15` (`findAll()` sin `Pageable` + `EAGER` N+1); `H-20` (sin `actuator/health` → `/login`, `DEF-32`); `H-21` (`application.yml` con clave en claro y `localhost` hardcodeado). |
| **Tolerancia a fallos** | `TF-01..08` (`8`) | `0` / `8` (`4C, 3M, 1m`) | `H-08/09/10/13/14/22` (`GlobalExceptionHandler.java:87-116` handlers comentados y `handleUnexpected` sin `@ExceptionHandler`, `/error` ausente en `SecurityConfig:51`, `deleteById` silencioso); `H-25` (`0` `@Transactional`, sin `UNIQUE` en `autores`/`libros`, `0` `@Version`); `H-26/27` (`.mensaje` vs `.message`, formularios sin `isSubmitting`, fechas UTC). |
| **Recuperabilidad** | `RE-01..04` (`4`) | `0` / `4` (`1C, 3M`) | `H-28` (`0` loggers SLF4J en backend; `Lista*.jsx` destruidas con `if (error) return <p>` sin `"Reintentar"` ni `ErrorBoundary`); `H-29` (`ddl-auto: update` sin Flyway y sin plan `pg_dump`/`pg_restore`). |

* **Diseño SOLID y Complejidad Ciclomática (JaCoCo):** Violaciones verificadas en **SRP** (`UsuarioController` mezcla auth y mutación; `LibroServiceImpl` duplica resolución), **LSP** (`findByIsbn` retorna siempre `Optional.empty()`), **DIP** (`@Autowired` en campo y entidades en `@RequestBody`) e **ISP/OCP** (`LibroServiceAdapter` muerto). Complejidad `v(G)`: `UsuarioServiceImpl = 46` (`24` no cubierta), `LibroServiceImpl = 36` (`25` no cubierta), `PrestamoServiceImpl = 18` (baja por omisión en `L40`).

### 9.3 Walkthrough de Confiabilidad, Análisis RNF y Trazabilidad (`ITBED = 100.00%`)

El Walkthrough (`docs/apendices/Walkthrough.pdf`) recorrió `11` aspectos técnicos × `4` subcaracterísticas = **`44` celdas (`41` evaluables + `3` No aplica)**: **`1` celda (`2.44%`, `ICCC-WT`)** en *Pasa* puro (`WT-12`, liberación de spinner en `finally`), **`7` (`17.07%`)** en *Pasa con observaciones* (`19.51%` sin falla = `8/41`) y **`33` (`80.49%`)** en **Falla**. Los **4 escenarios críticos (`WT-05` doble préstamo, `WT-16` NPE unboxing `LibroServiceImpl`, `WT-21` handlers comentados y `WT-41` doble envío UI)** fueron reproducidos al `100%` en Fase Dinámica.

* **Análisis Consolidado de RNF (`C-11`: tabla única depurada sin duplicación §9.3/§9.4):**

| RNF | Especificación (ERS) | Diseño en DAS (`§1.5.2–§2.1.3`) | Veredicto E1 + Verificación en Código E2 |
| :--- | :--- | :--- | :--- |
| **Adaptabilidad** | Chrome 140+, Firefox 142+, Edge 140+, Safari 25+. | Contenedores y árbol de componentes React (`base.css`, `layout.css`, `components.css`). | E1: No detalla adaptación responsiva (`NC-18` rech.). E2: SPA compila en Chrome headless (`PS-01..05`). |
| **Aprendizabilidad** | WCAG 3.2.3: `60%` navegación repetida en igual orden. | `Common` como layout global y `Routers`. | E1: Umbral `60%` incompatible con WCAG (`NC-15`). E2: Vistas destructivas ante `409` rompen usabilidad (`H-28`). |
| **Confidencialidad** | Solo el bibliotecario ejecuta el `100%` de las HU. | `SecurityConfig`, `AuthController`, `CustomUserDetailsService`, `RolUsuario`. | E1: Omite reglas por rol (`NC-16, 25`). E2: `/api/**` abierto sin auth (`DEF-32`) y exposición BCrypt (`DEF-17`). |
| **Modularidad** | Cambio de regla impacta `≤ 20%` de clases no relacionadas. | Capas `Controller/Service/Repository/Entity`, `LibroMapper`, `LibroServiceAdapter`. | E1: Inverificable en estática (`NC-17`). E2: `LibroServiceAdapter` muerto (`H-24`) y violaciones SRP/DIP. |

* **Matriz de Trazabilidad Bidireccional Completa (`ITBED = 100.00%`):** Conecta sin huérfanos las 5 capas `NC-01..33 ↔ AF-01..RE-04 (SCRUM-73..94) ↔ H-01..29 ↔ WT-01..41 ↔ PU-01..PS-10 (85) ↔ DEF-01..32 (SCRUM-43..72,95,96) ↔ CI/CD`. Se cerraron las brechas `BT-01` (depuración `NC-09` en `SCRUM-49` → `NC-16, 21`), `BT-02` (cobertura estática de `TF-03, TF-05, TF-08, RE-02, RE-04`) y `BT-05` (CI/CD `#47735393833`).

### 9.4 Auditoría Normativa (ISO 15289 / 29119) y Gobernanza de IA (`TR-IA-E2 = 21.05%`)

La auditoría independiente (*Naykarid Villegas*) verificó `8` familias de artefactos contra **ISO/IEC/IEEE 15289 (§7.6/§10)** e **ISO/IEC/IEEE 29119-1/3/4**, cerrando `AUD-15289-02/03/04` y `AUD-29119-01/03`, y dejando mitigadas `AUD-15289-01` y `AUD-29119-02`. Bajo **ISO/IEC 25059** e **ISO/IEC 42001**, la bitácora nominal **`BRH-01..38`** registró la revisión humana de los `38` casos propuestos por `disenador-casuistica` para Integración y Sistema:

| Métrica Gobernanza IA | Evaluados | Aceptados | Modificados (Criterio Técnico) | Rechazados (Justificación) | `TR-IA` | `TIH-IA` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Iteración 1 (`TR-IA-E1`)** | `33` NC | `26` (`78.79%`) | `0` | `7` (`NC-09,11,18,26,27,28,32`) | **`21.21%`** (**Verde**) | `21.21%` |
| **Iteración 2 (`TR-IA-E2`)** | **`38` Casos** | **`26` (`68.42%`)** | **`4` (`10.53%`: `PI-12, PI-20, PS-02, PS-07`)** | **`8` (`CP-RECH-01..08`)** | **`21.05%`** (**Verde**) | **`31.58%`** |

Las `4` modificaciones previnieron falsos positivos por `/error → /login` (`PI-12/20`), validación HTML5 `<input type="email">` (`PS-02`) y latencia de carrera (`PS-07`, `350 ms`). Los `8` rechazos (`CP-RECH-01..08`) purgaron pruebas sobre legacy muerto (`src/page/*`), endpoints inexistentes (`findByIsbn`, `PUT /prestamos/{id}`, `/v3/api-docs`), carga de `50.000` libros, hilos *flaky* (`TF-05`) y criterios netamente estáticos (`RE-02/04`).

### 9.5 Informes de Pruebas Dinámicas (`85` Casos — `TAPD = 43.53%`)

| Nivel y Ambiente de Prueba | IDs | Entorno Real Ejecutado | Ejec. | `PASS` | `FAIL` | `ERROR` | Aprobación |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: |
| **Unitarias BE — Servicios/DTOs (Amb. A)** | `PU-01..40,47..49,53` | JUnit 5 + Mockito (`-Duser.timezone=UTC`) | `44` | `25` | `17` | `2` | `56.82%` |
| **Unitarias BE — Web Slice (Amb. B)** | `PU-41..42,45..46,50..51` | `@WebMvcTest` + MockMvc + Security | `6` | `0` | `6` | `0` | `0.00%` |
| **Unitarias FE React (Amb. C)** | `PU-43..44,52,54..55` | Jest + React Testing Library | `5` | `0` | `5` | `0` | `0.00%` |
| *Subtotal Pruebas Unitarias* | `PU-01..PU-55` | *11 clases JUnit + 1 suite Jest* | **`55`** | **`25`** | **`28`** | **`2`** | **`45.45%`** |
| **Integración — API + PostgreSQL 16** | `PI-01..PI-20` | `@SpringBootTest(RANDOM_PORT)` + Docker PG 16 | **`20`** | **`7`** | **`13`** | **`0`** | **`35.00%`** |
| **Sistema E2E — Navegador Real** | `PS-01..PS-10` | Playwright `1.50` + Chrome headless (`28.6 s`) | **`10`** | **`5`** | **`5`** | **`0`** | **`50.00%`** |
| **TOTAL FASE DINÁMICA (`TAPD`)** | **`PU-01..PS-10`** | **Pipeline CI/CD `Run #47735393833`** | **`85`** | **`37`** | **`46`** | **`2`** | **`43.53%`** |

* **Defectos Confirmados (`32` DEF: `18` Crít., `12` May., `2` Men. = `132` pts):** `DEF-01..30` (`SCRUM-43..72`) validaron doble préstamo (`DEF-01/02`), fechas invertidas (`DEF-03`), devolución sin liberar libro (`DEF-04`), NPE unboxing (`DEF-05/12`), `deleteById` `204` (`DEF-06`), borrado físico (`DEF-07`), login `activo=false` (`DEF-16`), exposición hashes BCrypt `2a...` (`DEF-17`), sin `UNIQUE`/`@Transactional` (`DEF-24/28`), doble envío (`DEF-29`) y caída de vistas React ante `409` (`DEF-30`). Además, la integración/E2E descubrió **`DEF-31` (`SCRUM-95` — Crítica:** toda excepción no capturada en `/api/v1/**` reenvía a `/error` y al faltar en `SecurityConfig:51` responde `302 → /login` HTML) y **`DEF-32` (`SCRUM-96` — Crítica:** `/actuator/health` devuelve HTML de `/login` y `GET /api/v1/usuarios` sin auth devuelve `200 OK` por `.requestMatchers("/login", "/api/**").permitAll()`).
* **Cobertura Real (JaCoCo / Jest):** JaCoCo CLI (`0.8.12`, `0` cambios en `pom.xml`) midió **`50.37%` (`338/671` líneas)** solo en unitarias y **`60.36%` (`405/671` líneas; `40.76%` ramas `86/211`)** sumando las `20` de integración (`+9.99 pp`: `entity 100%`, `exception.dto 64.29%`, `service 58.84%`, `config 54.55%`, `exception 54.05%`, `controller 48.60%`). Jest alcanzó **`20.70%` (`159/768` Statements, `9.57%` Branches, `20.64%` Lines)** penalizado por `12` archivos legacy muertos.

---

## 10. Arquitectura UML del Ecosistema Tecnológico (Agentes `1+10` + MCP + CI/CD)

### 10.1 Decisiones Arquitectónicas (ISO 42010), Ecosistema `1 + 10` y Conectores MCP

Bajo **ISO/IEC/IEEE 42010:2022**, el ecosistema se rige por cuatro decisiones (`ADR-SQA`): **`ADR-01`** desacoplamiento estricto SQA vs. SUT (clonado efímero solo lectura); **`ADR-02`** arquitectura agéntica **`1 + 10`** (`orquestador-sqa` + Fase Estática: `inspector-codigo`, `walkthrough-trazabilidad`, `auditor-iso`; Dinámica/DevOps: `disenador-casuistica`, `automatizador-pruebas`, `devops-cicd`; Ecosistema/Métricas/Docs: `gestor-jira`, `agente-metricas`, `publicador-confluence`, `redactor-pacs`) con workspaces aislados (`inherit`/`share`/`branch`) y puertas humanas; **`ADR-03`** JaCoCo CLI no intrusivo; y **`ADR-04`** fuentes de verdad versionadas con recálculo automático en CI. La pasarela conecta vía **MCP / REST v3 / CLIs**: **GitHub (`gh`)**, **Atlassian Jira/Confluence (`twg`/REST v3 vía variable de entorno protegida)**, **Google Drive (`gdrive`)** y **Microsoft Teams (Adaptive Card 1.4 webhook)**.

### 10.2 Pipeline CI/CD en Tiempo Real y Monitoreo Continuo

El workflow `.github/workflows/sqa-unit-tests.yml` (verificado en **Run `#47735393833`**, `2m 59s`, `5/5` jobs en verde) ejecuta en cada `push`/`PR`: (1) `backend-unit-integration` (PG 16 + 50 PU + 20 PI + JaCoCo), (2) `frontend-unit` (5 PU Jest), (3) `system-e2e` (Spring `:8080` + build React `:3000` + Playwright Chrome `10` PS), (4) `metrics-and-publish` (`generate_metrics.py` + `procesar_metricas_sqa.py` + `generar_dashboard_sqa.py` + Adaptive Card Teams) y (5) `deploy-pages` hacia [`https://freddybit.github.io/sqa-project/`](https://freddybit.github.io/sqa-project/) para monitoreo en vivo por Líder General y Métricas.

### 10.3 Vistas UML de Arquitectura y Mapeo de los 6 Procesos de Gestión SQA

![Diagrama UML de Componentes y Despliegue del Ecosistema SQA](./diagramas/uml_componentes_despliegue_ecosistema.png)

*Figura 10.1. Vista de Componentes y Despliegue en 4 Capas (Gobernanza Humana, Agentes 1+10, Pasarela MCP/CLIs y CI/CD + Pages).*

![Diagrama UML de Secuencia End-to-End del Flujo SQA y CI/CD](./diagramas/uml_secuencia_flujo_sqa_cicd.png)

*Figura 10.2. Vista de Secuencia (21 pasos cronológicos: puertas de control humano en E1/E2, ejecución en CI/CD, métricas y publicación en Confluence).*

![Diagrama UML de Articulación con los 6 Procesos de Gestión SQA](./diagramas/uml_procesos_gestion_sqa.png)

*Figura 10.3. Vista de Procesos SQA: Planificación (Líder General), Ejecución (5 roles), Dirección (Líder General), Monitoreo (Líder General + Métricas), Control (Líder General + DevOp) y Evaluación (Escriba-Auditor).*

---

## 11. Reflexión y Autoevaluación del Ecosistema (ISO/IEC 25010:2023 + IA)

### 11.1 Autoevaluación del Ecosistema SQA bajo ISO/IEC 25010:2023 (`4.52 / 5.00`)

Evaluando el propio ecosistema tecnológico `freddybit/sqa-project` (escala `1–5`: *1 Inexistente, 2 Inicial, 3 Definido, 4 Gestionado, 5 Optimizado*), la media ponderada alcanza **`4.52 / 5.00` (`90.44%`)**:

| Característica ISO 25010:2023 | Puntaje | Evidencias Verificables | Brechas Honestas Identificadas |
| :--- | :---: | :--- | :--- |
| **1. Adecuación Funcional** | **4.8** | `1+10` agentes cubren 3 fases y 6 procesos; `85` pruebas, `23` KPIs, `6` anexos. | Widgets JQL en Jira UI requieren ajuste manual por límites *Team-Managed*. |
| **2. Eficiencia de Desempeño** | **4.3** | Jobs paralelos CI/CD + caché Maven/npm; unitarias `< 60 s`; integral `2m 59s`. | `system-e2e` recompila `./sut` desde cero al clonarse en limpio cada corrida. |
| **3. Compatibilidad** | **4.6** | Interoperabilidad real GitHub, Jira/Confluence, Drive, Teams, PG16, Chrome. | Dependencias de rutas locales eliminadas mediante `scripts_metricas/datos/`. |
| **4. Capacidad de Interacción** | **4.5** | Dashboard live con filtros, toggles Pareto/Pearson y 5 PNG HD (200 DPI). | Gráficos interactivos usan CDN `chart.js` (mitigado con PNGs estáticos). |
| **5. Confiabilidad** | **4.4** | Fallback determinista, `if: always()` en CI, `-Duser.timezone=UTC`, manejo `Var=0`. | `SCRUM-43..72` sin transición saliente desde `Aprobado` (mitigado con etiqueta). |
| **6. Seguridad** | **4.3** | Cero secretos en Git, `0` cambios en SUT, auditoría independiente (`auditor-iso`). | Sin escaneo SAST/gitleaks automático ni rotación periódica de tokens en CI. |
| **7. Mantenibilidad** | **4.6** | Skills/reglas modulares, scripts parametrizados, JaCoCo CLI no intrusivo. | Falta suite `pytest` dedicada para validar los parsers Python de métricas. |
| **8. Flexibilidad** | **4.5** | `sqa-unit-tests.yml` parametriza `sut_repo_url`/`sut_ref`; `requirements.txt`. | E2E hereda `REACT_APP_API_URL` (`localhost:8080`) por defecto del SUT. |
| **9. Protección (*Safety*)** | **4.7** | Aislamiento `./sut` + Docker efímero, protocolo workspaces, puertas humanas. | Scripts CLI carecen de bandera `--dry-run` global previo a escritura externa. |

### 11.2 Autoevaluación bajo Estándares de Sistemas con IA (`ISO 25059 = 4.71/5`, `ISO 42001 = 4.77/5`)

* **ISO/IEC 25059:2023 (`4.71 / 5.00` — `94.22%`):** Exactitud Funcional (`4.6`), Completitud (`4.8`), Controlabilidad (`4.9`), Transparencia (`4.7`, citas `archivo:línea` y `BRH-01..38`), Robustez (`4.4`), Seguridad IA (`4.6`), Efectividad (`4.8`), Ausencia de *Automation Bias* (`4.9`, `TR-IA-E1/E2` en `10–30%`) y Cobertura de Contexto (`4.7`).
* **ISO/IEC 42001:2023 (`4.77 / 5.00` — `95.43%`):** Cláusulas 4–10 (`4.6–4.9`): contrato ético, *Human-in-the-Loop*, aislamiento de workspaces, cero estimaciones inventadas y mejora continua E1→E2 (`PEARSON-E1` resuelto en `PEARSON-E2`).

### 11.3 FODA Crítico y Plan de Mejora Continua (`MC-01`–`MC-05`)

* **Fortalezas:** `ITBED = 100%`, `0` intrusión al SUT, gobernanza IA cuantificada (`21.05%`), monitoreo en vivo Pages + Teams. **Debilidades:** bloqueo de transición en workflow Jira `SCRUM`, ausencia de `pytest` sobre parsers y de SAST automatizado. **Oportunidades:** reutilización `1+10` vía `vars.SUT_REPO_URL` y validación del Ciclo 2 tras Olas 1–3. **Amenazas:** límites APIs Cloud y relajación humana futura. **Plan de Mejora:** (`MC-01`) transición de reapertura en Jira UI; (`MC-02`) completar 7 widgets JQL; (`MC-03`) job `pytest` + `gitleaks`; (`MC-04`) refresco nocturno `--live-jira`; (`MC-05`) Quality Gate bloqueante tras remediación del SUT.

---

## 12. Conclusiones Sustentadas (*¿Se lograron los objetivos planteados? ¿No? ¿Por qué?*) y Reflexión Crítica Final

### 12.1 Evaluación Objetiva por Objetivo (Producto vs. Proceso y Ecosistema)

| Objetivo | Ámbito | Meta Planificada | Resultado Medido | ¿Logrado? | Causa Raíz / Sustento Verificado |
| :-: | :--- | :--- | :--- | :---: | :--- |
| `O1–O3` | **Producto (E1 Docs)** | `CEE≥90%`, `CTF=100%`, `INAR≥95%` | `40%`, `0%`, `25%` | **No** | Plantilla E1 de ERS/DAS sin BDD ni política transaccional/excepciones (`26` NC). |
| `O4` | **Resolución SUT (`TERN`)** | `TERN = 100%` | `0.00%` (`0/26` E1; `0/91` Global) | **No** | **Por diseño de auditoría no intrusiva:** SUT congelado intacto (`0` cambios). |
| `O6` | **Producto (Código E2)** | `ICCC-INS ≥ 85%`, `ICCC-WT ≥ 85%` | `0.00%` (`0/22`), `2.44%` (`1/41`) | **No** | Las fallas documentales de E1 pasaron al código (`L40` pendiente, NPE, sin `@Valid`). |
| `O7` | **Producto (Dinámica SUT)** | `TAPD ≥ 95%`, `CCLC ≥ 70%` | `43.53%`, JaCoCo `60.36%`, Jest `20.7%` | **No** | `32` defectos reales (`DEF-01..32`) en lógica, BD y contratos + código legacy muerto. |
| `O5` | **Proceso (Cronograma)** | `SPI-SQA ≥ 1.00` | `1.00` (`E1: 13/13`, `E2: 5/5`) | **Sí** | Planificación DAG y dirección del Líder General cumplieron ambos cierres en fecha. |
| `O7b` | **Proceso (Ejecución Plan)** | `ICEP = 100%` | `100.00% (85/85)`, `DRE = 100%` | **Sí** | Automatización completa de `55 PU + 20 PI + 10 PS` en CI/CD con PG16/Chrome. |
| `O8` | **Proceso (Trazabilidad/KPI)** | `ITBED=100%`, `PEARSON ≥ 0.70` | `100.00% (32/32)`, `r = 0.9193` | **Sí** | Cadena cerrada `E1 ↔ AF/H/WT ↔ PU/PI/PS ↔ DEF/SCRUM ↔ CI/CD` + `53.5 h` Jira. |
| `O9` | **Gobernanza IA** | `TR-IA ∈ [10%, 30%]` | `21.21%` (E1) y `21.05%` (E2) | **Sí** | Validación nominal humana `BRH-01..38` eliminó falsos positivos y alucinaciones. |
| `O10` | **Ecosistema Tecnológico** | Autoeval. `≥ 4.00 / 5.00` | `4.52` (25010), `4.71` (25059), `4.77` (42001) | **Sí** | Integración real MCP + `1+10` agentes + CI/CD 5 jobs + Pages + Teams + Atlassian. |

### 12.2 Síntesis Conclusiva y Reflexión Crítica del Equipo 11

**Síntesis:** **Se lograron al 100% los objetivos del Proceso y Ecosistema SQA (`O5, O7b, O8, O9, O10`)**, demostrando rigor normativo, trazabilidad completa y monitoreo en vivo. **No se alcanzaron los umbrales de conformidad del Producto (`O1–O4, O6, O7`)** porque el Sistema Kálamo heredó omisiones críticas desde su ERS/DAS (`//Implementar la logica de negocio`, `0` `@Transactional`, manejadores comentados, ausencia de `@Valid` y desajuste `.mensaje`/`.message`) y se mantuvo inmutable para no falsificar la línea base. La conformidad del SUT queda habilitada al ejecutar las Olas 1–3 y revalidarlas en el Ciclo 2 automatizado.

1. **Los defectos documentales viajan al código:** Cada NC ignorada en E1 (`NC-02, 06, 16, 21, 22, 23, 25`) reapareció como falla reproducible en PostgreSQL 16 y Chrome (`DEF-01..04, 16, 17, 24, 25, 28, 31, 32`).
2. **Valor irremplazable de la estrategia multinivel:** Con mocks (`50.37%` JaCoCo) nunca habrían aflorado `DEF-31` (`/error → /login`) ni `DEF-32` (`/actuator/health` y exposición de usuarios), detectados únicamente al enfrentar Spring Boot real contra PostgreSQL 16 y Playwright.
3. **IA gobernada vs. automatización ciega:** Sin el filtro humano (`TR-IA-E2 = 21.05%`, `TIH-IA-E2 = 31.58%`), la suite habría probado código legacy muerto, endpoints inexistentes y oráculos vulnerables a falsos positivos (`PI-12/20`, `PS-02/07`).

---

## 13. Apéndices y Anexos Verificables

| Recurso / Anexo | Descripción y Alcance Verificado | Enlace Verificable en Vivo |
| :--- | :--- | :--- |
| **Raíz PACS Confluence (`3670018`)** | Índice maestro del PACS en Confluence Espacio `SCRUM`. | [Abrir PACS Raíz (3670018)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3670018/PACS+Sistema+K+lamo+UCAB+2026-2) |
| **Anexo A (`3702785`)** | Inspección Estática de Código (`22` criterios, `H-01..29`, SOLID, JaCoCo). | [Abrir Anexo A (3702785)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3702785/Anexo+A+Informe+de+Inspecci+n+Est+tica+ISO+15289+29148+42010) |
| **Anexo B (`3735553`)** | Walkthrough (`44` celdas) y Matriz de Trazabilidad Bidireccional `100%`. | [Abrir Anexo B (3735553)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3735553/Anexo+B+Informe+de+Walkthrough+y+Matriz+de+Trazabilidad) |
| **Anexo C (`3768321`)** | Auditoría ISO 15289/29119/25059/42001 y Bitácora `BRH-01..38` (`TR-IA-E2`). | [Abrir Anexo C (3768321)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3768321/Anexo+C+Informe+de+Auditor+a+ISO+y+Registro+de+Tasa+de+Rechazo+IA) |
| **Anexo D (`3801089`)** | Especificación ISO 29119 (`85` casos) + Informes Unitarias e Integrales. | [Abrir Anexo D (3801089)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3801089/Anexo+D+Especificaci+n+y+Evidencias+de+Pruebas+Din+micas+ISO+29119) |
| **Anexo E (`3833857`)** | Informe Estadístico (`23` KPIs), Pareto, Gráfico *p*, `PEARSON-E2` + 5 PNGs. | [Abrir Anexo E (3833857)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3833857/Anexo+E+Tablero+Detallado+de+M+tricas+Producto+Proceso+Proyecto) |
| **Anexo F (`4259841`)** | Arquitectura UML (`1+10` + MCP + CI/CD + 6 Procesos) y Autoeval. 25010/IA. | [Abrir Anexo F (4259841)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/4259841/Anexo+F+Arquitectura+UML+del+Ecosistema+Tecnol+gico+y+Autoevaluaci+n+ISO+IEC+25010+IA) |
| **Monitores en Vivo (Pages & CI)** | Dashboard Live (`23` KPIs) y GitHub Actions Run `#47735393833` (5 jobs). | [freddybit.github.io/sqa-project](https://freddybit.github.io/sqa-project/) \| [Run #47735393833](https://github.com/freddybit/sqa-project/actions/runs/47735393833) |
| **Jira `SCRUM` & GitHub** | `92` ítems (`89` activos), `33` Issues E1 (`#4–#36`), SUT intacto (`39a059c`). | [Jira SCRUM](https://freddyfernandezat.atlassian.net/jira/software/projects/SCRUM/boards/1) \| [GH Issues](https://github.com/freddybit/sqa-project/issues) \| [SUT Kálamo](https://github.com/freddybit/Sistema-Kalamo) |
| **PACS Final v2.0 (Google Drive)** | Reflejo oficial en Google Docs (`14` págs. `≤ 30`) y PDF (`18` págs.) en `Proyecto/`, preservando `PAC v4.0` base intacto. | [PACS Final v2.0 (Google Doc)](https://docs.google.com/document/d/1cJvVYwA4Exu16dOr4t9Gb7_Ix9IgNVUqWX4A_z6MIhQ/edit) \| [PACS Final PDF (Drive)](https://drive.google.com/file/d/19oIdmgkr4Ar6L8yqFEFoaWLjK9eekHRk/view?usp=sharing) |
| **Google Drive (E1 + Planes)** | Carpeta Drive, `Plantilla PAC v4.0` base, Apéndices 1–3, Excel E1, `Walkthrough.pdf`, Plan Métricas y Plan Unitarias. | [Carpeta SQA](https://drive.google.com/drive/folders/1nhqU1CIT6JW_ZdAqCBW9SZisIUVkO9-S) \| [PAC Base v4.0](https://docs.google.com/document/d/1GkQ6rycSqTBZRDHdnn1kE5vstSHhYTlEJzpheVU6qvo/edit) \| [Ap. 1](https://drive.google.com/file/d/1jwTxL1Z7YiqDCvVg7HrQCD9NxXIMaGWz/view?usp=sharing) \| [Ap. 3](https://drive.google.com/file/d/175kn8aAyOIqR5GGRRAWx3dqdXth55mCT/view?usp=sharing) \| [Excel E1](https://docs.google.com/spreadsheets/d/1h62Niftv2wouvegN0fH0V1_ZKrcHPYTa/edit) \| [Plan Métricas](https://docs.google.com/document/d/1Ve2j_Ka7qNh0Umq1oQrLQektn1PAfQ0wPawjcdBoIVs/edit) \| [Plan Unitarias](https://docs.google.com/document/d/1bzpZ_AOug3btwFc7ObelTO7AdrUat8YDzf_bgaxmUjY/edit) |
| **Repositorio SQA (Cierre)** | `PACS_Final_Sistema_Kalamo_Equipo11.md`/`.pdf`/`.docx`, Guía 60 min y Auditoría 30/30. | [freddybit/sqa-project](https://github.com/freddybit/sqa-project) \| [PACS DOCX](https://github.com/freddybit/sqa-project/blob/main/docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.docx) \| [Guía 60 min](https://github.com/freddybit/sqa-project/blob/main/docs/sqa/Guia_Exposicion_60min_Equipo11.md) \| [Auditoría 30/30](https://github.com/freddybit/sqa-project/blob/main/docs/sqa/Informe_Auditoria_PreEntrega_Rubrica_30_30.md) |
