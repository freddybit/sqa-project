# Plan de Aseguramiento de la Calidad del Software (PACS Final) — Sistema Kálamo

**Universidad Católica Andrés Bello (UCAB)** · Facultad de Ingeniería · Escuela de Ingeniería Informática  
**Asignatura:** Aseguramiento de la Calidad del Software (Semestre 2026-2) · **Docente:** Prof. Ernesto Suárez  
**Equipo Responsable:** Equipo 11 SQA · **Fecha de Emisión:** 2026-12-06 · **Versión:** 2.0 (Consolidado Final IEEE Std 730-2014)

---

## Ficha de Control Documental (ISO/IEC/IEEE 15289:2019 §7.6)

| Campo Normativo | Especificación Oficial Verificada |
| :--- | :--- |
| **Identificador del Entregable** | `SQA-PACS-FINAL-011` (`docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md` / `.pdf`) |
| **Sistema Bajo Prueba (SUT)** | **Sistema Kálamo** ([`freddybit/Sistema-Kalamo`](https://github.com/freddybit/Sistema-Kalamo), rama `main`, commit `39a059c` — **intacto, 0 modificaciones**) |
| **Stack Tecnológico del SUT** | Backend: Java 21 + Spring Boot 3.5.7 + Spring Data JPA / Security + PostgreSQL 16 \| Frontend: React 19.2.0 + Axios 1.13.2 |
| **Repositorio SQA y Automatización** | [`freddybit/sqa-project`](https://github.com/freddybit/sqa-project) · Dashboard Live: [freddybit.github.io/sqa-project](https://freddybit.github.io/sqa-project/) |
| **Característica Objetivo (ISO 25010)** | **Confiabilidad** (*Madurez / Ausencia de fallos, Disponibilidad, Tolerancia a fallos y Recuperabilidad*) |
| **Marco Normativo Aplicado** | IEEE Std 730-2014, ISO/IEC/IEEE 29148:2018, 42010:2022, 29119-1/3/4, 15289:2019, 12207:2017, IEEE 1028, IEEE 1061, ISO/IEC 25010:2023, ISO/IEC 25059:2023 e ISO/IEC 42001:2023 |
| **Ecosistema Conectado** | Jira (`SCRUM`: 92 ítems / 89 activos, 53.5 h), Confluence (`3670018`, Anexos A–F), GitHub Actions (`#47735393833`), GitHub Pages, Teams, Drive |
| **Aprobación Humana del Equipo 11** | Freddy Fernández (Líder General), Carlos Pinto (Tester), Naykarid Villegas (Escriba-Auditor), Cristian Barrios (Métricas), Leonardo Chacón (DevOp) |

### Historial de Revisiones del PACS

| Versión | Fecha | Responsable | Resumen del Cambio |
| :---: | :---: | :--- | :--- |
| `1.0` | `2026-10-26` | Freddy Fernández / Equipo 11 | Primer Avance (`Plantilla PAC - Equipo 11 v4.0`): Fase Estática sobre Brief v1.3, ERS v1.3 y DAS v1.3. |
| `2.0` | `2026-12-06` | Equipo 11 (`redactor-pacs` + `auditor-iso`) | **PACS Final IEEE Std 730-2014:** saneamiento integral del Primer Avance, incorporación de Fase Estática de código (E2), Fase Dinámica (85 casos), Arquitectura UML, Autoevaluación ISO 25010/IA, 23 KPIs, conclusiones y anexos verificables. |

---

## Resumen Ejecutivo

> **DICTAMEN DUAL DE ASEGURAMIENTO DE LA CALIDAD**
>
> 1. **Producto Evaluado (`Sistema-Kalamo`, commit `39a059c`):** **NO CONFORME — ALTO RIESGO DE CONFIABILIDAD.** El sistema bajo prueba (SUT) se auditó en estado inmutable (`0` archivos modificados). En Fase Estática E2 incumplió el `100%` de los 22 criterios de inspección (`ICCC-INS = 0.00%`, 29 hallazgos `H-01..H-29`) y el Walkthrough arrojó `ICCC-WT = 2.44%` (`33/41` celdas en falla). En Fase Dinámica (85 casos ejecutados al `100%` bajo ISO/IEC/IEEE 29119), la tasa global de aprobación fue **`TAPD = 43.53%` (`37` PASS, `46` FAIL, `2` ERROR)**, confirmando **`32` defectos reales (`DEF-01..DEF-32`, `IDDP-C = 18.86` pts/módulo)** y una cobertura backend JaCoCo de **`60.36%`** (`405/671` líneas; meta `≥ 70.00%`).
> 2. **Proceso y Ecosistema SQA del Equipo 11:** **CONFORME Y AUDITADO (100% OPERATIVO).** El ecosistema agéntico (`1 + 10` agentes), el pipeline CI/CD de 5 jobs en GitHub Actions (`Run #47735393833`), la trazabilidad bidireccional (`ITBED = 100.00%`), la correlación esfuerzo-defectos (`PEARSON-E2 = 0.9193`, `p = 0.0272` sobre `53.5 h` en Jira `SCRUM`), el control humano sobre IA (`TR-IA-E1 = 21.21%`, `TR-IA-E2 = 21.05%`) y la autoevaluación (`ISO 25010 = 4.52/5`, `ISO 25059 = 4.71/5`, `ISO 42001 = 4.77/5`) alcanzan madurez plena con `0` KPIs pendientes.

| Dimensión Evaluada | Indicador Clave | Resultado Real | Umbral Objetivo | Estado |
| :--- | :--- | :---: | :---: | :---: |
| **Estática E1 (Brief/ERS/DAS)** | `CEE` / `CTF` / `INAR` / `TR-IA-E1` | `40%` / `0%` / `25%` / `21.21%` | `≥90%` / `100%` / `≥95%` / `10–30%` | SUT Rojo · IA Verde |
| **Estática E2 (Código SUT)** | `ICCC-INS` (22) / `ICCC-WT` (41) | **`0.00%`** (`29` H-xx) / **`2.44%`** (`33` Falla) | `≥ 85.00%` | **Rojo (Crítico)** |
| **Dinámica (85 Casos ISO 29119)** | `TAPD` (`55 PU + 20 PI + 10 PS`) | **`43.53%`** (`37/85` PASS; `32` DEF) | `≥ 95.00%` | **Rojo (Crítico)** |
| **Cobertura Código Real** | `CCLC-BACKEND` (JaCoCo) / `CCLC` (Jest) | **`60.36%`** (`405/671`) / **`20.70%`** | `≥ 70.00%` | **Rojo** |
| **Proceso y Gobernanza SQA** | `DRE` / `ITBED` / `TR-IA-E2` / `PEARSON-E2` | **`100%`** / **`100%`** / **`21.05%`** / **`0.9193`** | `≥85%` / `100%` / `10–30%` / `≥0.70` | **Verde (Óptimo)** |
| **Autoevaluación Ecosistema** | ISO 25010 / ISO 25059 / ISO 42001 | **`4.52/5`** / **`4.71/5`** / **`4.77/5`** | `≥ 4.00 / 5.00` | **Verde (Gestionado)** |

---

## 1. Plan de Aseguramiento de la Calidad Actualizado (IEEE Std 730-2014)

### 1.1 Propósito, Alcance y Regla de No Intrusión
Este Plan de Aseguramiento de la Calidad del Software (PACS) formaliza la planificación, organización, dirección, ejecución, monitoreo, control y evaluación del aseguramiento de la calidad del **Sistema Kálamo** (gestión web bibliotecaria de libros físicos y digitales para Venezuela en idioma español, desarrollado en Spring Boot 3.5.7 / Java 21, PostgreSQL 16 y React 19.2.0). Conforme a **IEEE Std 730-2014 (§5.3.3)**, el alcance cubre dos ciclos iterativos completos:

* **Iteración 1 (Entrega 1 — Fase Estática Documental):** Verificación y validación de Brief v1.3, Especificación de Requisitos de Software (ERS v1.3) y Documento de Arquitectura de Software (DAS v1.3) mediante listas de chequeo refinadas e ISO/IEC/IEEE 29148 y 42010.
* **Iteración 2 (Entrega 2 — Fase Estática de Código, Fase Dinámica, Métricas y Ecosistema):** Inspección estática de 22 criterios sobre 46 archivos Java de producción + 34 archivos Frontend, Walkthrough de 44 celdas, auditoría normativa ISO 15289/29119/25059/42001, diseño y ejecución automatizada de **85 casos de prueba** (unitarias, integración sobre PostgreSQL 16 real y sistema E2E con Playwright + Chrome) e instrumentación continua de métricas en tiempo real.
* **Exclusión deliberada (Línea Base Intacta):** El código fuente del SUT (`freddybit/Sistema-Kalamo`, commit `39a059c`) permanece **100% inmutable** (`0` commits propios) para preservar la objetividad de la auditoría; toda suite se inyecta sobre copias efímeras aisladas (`./sut` en CI, `/tmp/kalamo-sut-run` en local). Asimismo, la remediación del código fuente (Olas 1–3) y la consiguiente iteración de regresión (Ciclo 2) se dejan especificadas como hoja de ruta accionable fuera de la modificación directa del SUT.

### 1.2 Integración y Saneamiento Documentado del Primer Avance
En cumplimiento de la Sección 4 (*Integración del Primer Avance*) y las observaciones de auditoría (`AUD-15289-02/04`), el equipo consolidó e hizo trazables los productos de la Entrega 1 corrigiendo las deficiencias detectadas en el borrador inicial (`Plantilla PAC - Equipo 11 v4.0`):

| ID | Aspecto del Primer Avance (`PAC v4.0`) | Mejora Sustancial Ejecutada en PACS Final (`v2.0`) | Evidencia Verificable |
| :-: | :--- | :--- | :--- |
| `M-01` | Marcadores de plantilla residuales y referencia errónea al número de equipo y al título docente en portada/§2.1. | Saneamiento editorial completo: unificación estricta como **Equipo 11** y **Prof. Ernesto Suárez**, verificada por script anti-alucinaciones (`0` marcadores). | Este documento + `Informe_Auditoria_PreEntrega_Rubrica_30_30.md` |
| `M-02` | Duplicación de la tabla de Walkthrough y Análisis RNF entre las subsecciones §9.3 y §9.4. | Eliminación de redundancia y migración de la matriz completa de `44` celdas (`WT-01..41` + 3 N/A) al Anexo B trazado al código real. | [`Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md`](./Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md) |
| `M-03` | Plan preliminar de pruebas (§7.1) con herramientas de prueba manual/API que no fueron adoptadas en la implementación final. | Actualización al stack real ejecutado en CI/CD: JUnit 5 + Mockito + `@WebMvcTest`, `@SpringBootTest` + `TestRestTemplate` sobre PostgreSQL 16 Docker, Jest + RTL y Playwright + Google Chrome. | `.github/workflows/sqa-unit-tests.yml` + `Especificacion_Casuistica_ISO29119_Kalamo.md` |
| `M-04` | Identificador de proyecto Jira preliminar frente al espacio real de trabajo y evolución de roles E1→E2. | Homologación total al proyecto vivo **`SCRUM`** en Atlassian Cloud y actualización nominal de roles (`Líder Funcional → Tester`, `Líder Tecnológico → DevOp`, `Escriba → Escriba-Auditor`). | Tablero Jira `SCRUM` + Tabla §1.4 |
| `M-05` | `PEARSON-E1` no calculable por esfuerzo constante (`1.5 h` iguales en sesión conjunta, `Var(X) = 0`). | Exigencia de registro granular de esfuerzo real por tarea en Jira (`18` worklogs = `53.5 h`, `Var(X) = 5.3250`) logrando **`PEARSON-E2 = 0.9193`**. | `scripts_metricas/datos/worklogs_jira_scrum.json` |
| `M-06` | `7` No Conformidades rechazadas en E1 (`NC-09, 11, 18, 26, 27, 28, 32`) aún sin estado cerrado trazable en GitHub. | Cierre documentado como `CLOSED (not planned)` en GitHub Issues (`#12, 14, 21, 29, 30, 31, 35`) y depuración de `NC-09` en `DEF-07` (`SCRUM-49`, brecha `BT-01`). | GitHub Issues `#4–#36` + `Matriz_Trazabilidad §5` |
| `M-07` | Uso de herramientas de IA en E1 documentado por conteo simple (`TR-IA-E1 = 21.21%`) sin estándar de gestión IA. | Incorporación formal de arquitectura agéntica `1 + 10` con UML, MCP y gobernanza bajo **ISO/IEC 25059** e **ISO/IEC 42001** más bitácora nominal `BRH-01..38` (`TR-IA-E2 = 21.05%`). | `Informe_Auditoria_ISO_y_IA_Kalamo.md §5–6` |
| `M-08` | Objetivos SMART formulados únicamente para revisión documental estática (O1–O5). | Ampliación coherente con 5 objetivos operacionales de Fase Dinámica, Métricas, Ecosistema e IA (O6–O10) evaluados con umbrales cuantitativos al cierre. | Tabla §1.3 y §7 |

### 1.3 Objetivos de Calidad SMART Actualizados (Estática + Dinámica + Ecosistema)

**Objetivo General Integrado:** Asegurar la **Confiabilidad** del Sistema Kálamo (*Madurez, Disponibilidad, Tolerancia a fallos y Recuperabilidad* bajo ISO/IEC 25010:2023) mediante la planificación, ejecución y auditoría sistemática de técnicas estáticas (inspección, walkthrough y auditoría normativa) y dinámicas multinivel (unitarias, integración con BD real y sistema E2E) soportadas por un ecosistema tecnológico automatizado (agentes + MCP + CI/CD + monitoreo en tiempo real) que garantice trazabilidad bidireccional `100%` y gobernanza humana verificable sobre la IA.

| ID | Dimensión / Subcaracterística | Objetivo SMART Consolidado (E1 + E2) | Indicador y Meta |
| :-: | :--- | :--- | :--- |
| `O1` | Madurez (ERS — E1) | Lograr que ≥ 90% de las HU especifiquen escenarios alternos y manejo de errores en formato Dado-Cuando-Entonces al cierre E1. | `CEE ≥ 90.00%` |
| `O2` | Tolerancia a fallos (DAS — E1) | Verificar que el DAS defina excepciones y control transaccional JPA/Hibernate con `0` NC críticas y `100%` de criterios TF conformes. | `CTF = 100%`, `IDDP ≤ 0.50` |
| `O3` | Disponibilidad (Req. Sup. — E1) | Garantizar no ambigüedad y verificabilidad en ≥ 95% de los requisitos suplementarios de disponibilidad y compatibilidad web. | `INAR ≥ 95.00%` |
| `O4` | Eficacia de Resolución (Proceso) | Cerrar el 100% de las NC/hallazgos confirmados tras corrección y re-inspección independiente (IEEE 730 Cláusula 5.5). | `TERN-E1 / TERN-G = 100%` |
| `O5` | Cumplimiento de Cronograma | Ejecutar el 100% de los hitos SQA planificados dentro del calendario oficial de Iteración 1 y 2. | `SPI-SQA ≥ 1.00` |
| `O6` | Confiabilidad en Código (Estática E2) | Evaluar 22 criterios `AF-01..RE-04` y 41 celdas de Walkthrough sobre `Sistema-Kalamo`, alcanzando ≥ 85% de cumplimiento para aprobar conformidad del SUT. | `ICCC-INS ≥ 85%`, `ICCC-WT ≥ 85%` |
| `O7` | Verificación Dinámica (ISO 29119) | Diseñar y ejecutar al 100% una batería multinivel (unitaria, integración PG16, sistema E2E) cubriendo Caja Blanca, Negra y Gris con meta SUT `TAPD ≥ 95%` y `CCLC ≥ 70%`. | `ICEP = 100%`; SUT: `TAPD ≥ 95%`, `CCLC ≥ 70%` |
| `O8` | Trazabilidad y Gestión (Jira + Confluence) | Trazar bidireccionalmente el 100% de defectos (`DEF-01..32`) a criterios estáticos y tickets Jira, validando proporcionalidad esfuerzo-hallazgos (`r ≥ 0.70`). | `ITBED = 100%`, `PEARSON-E2 ≥ 0.70` |
| `O9` | Gobernanza de IA (ISO 25059/42001) | Someter el 100% de propuestas de IA a control humano auditable, manteniendo la tasa de rechazo en la banda saludable `10%–30%` (prevención de *automation bias*). | `TR-IA-E1/E2 ∈ [10%, 30%]` |
| `O10` | Madurez del Ecosistema (ISO 25010/IA) | Operar un ecosistema integrado con CI/CD, GitHub Pages y Teams alcanzando puntaje ≥ 4.00/5.00 en autoevaluación ISO 25010 e IA. | Autoeval. `≥ 4.00 / 5.00` |

### 1.4 Organización, Independencia SQA y Roles del Equipo 11
En cumplimiento de **IEEE Std 730-2014 (§4.1 y §5.3.6)**, el Equipo 11 opera con independencia organizativa y técnica respecto a los autores del SUT (`Sistema-Kalamo`). Asimismo, el rol de **Escriba y Auditor** mantiene separación funcional respecto a la autoría de los scripts de prueba, métricas y pipelines para garantizar auditoría objetiva e imparcial.

| Integrante | Rol E1 → Rol E2 (Rúbrica) | Responsabilidades Clave en PACS Final | Tickets Activos (`SCRUM`) | Horas Jira (`Worklogs`) |
| :--- | :--- | :--- | :---: | :---: |
| **Freddy Alejandro Fernández Tovar** | Líder General → **Líder General** | Planificación integral, dirección DAG del equipo y agentes, gestión Jira (`SCRUM`), monitoreo continuo junto a Métricas y consolidación del PACS final (≤ 30 págs.). | `16` (`6` tareas, `5` DEF, `5` crit.) | `8.5 h` (`SCRUM-8,16,17,21`) |
| **Carlos Enrique Pinto Abreu** | Líder Funcional → **Analista de Pruebas y Tester** | Casuística formal ISO 29119 (`85` casos: Blanca/Negra/Gris), automatización e informe de pruebas unitarias (`55` PU), integración PG16 (`20` PI) y sistema E2E (`10` PS). | `23` (`9` tareas, `12` DEF, `2` crit.) | `14.5 h` (`SCRUM-11,12,31,32`) |
| **Naykarid Villegas** | Escriba → **Escriba y Auditor** | Conformidad ISO 15289/29119, inspección (`22` criterios/`29` H-xx), Walkthrough y matriz `ITBED = 100%`, auditoría IA (`TR-IA-E2`), publicación Confluence A–F. | `19` (`11` tareas, `4` DEF, `4` crit.) | `9.5 h` (`SCRUM-9,10,24,26`) |
| **Cristian Alejandro Barrios Arnedo** | Líder de Métricas → **Líder de Métricas** | Definición operacional IEEE 1061, pipeline Python, Excel maestro, `23` KPIs en tiempo real, Pareto, Gráfico *p*, `PEARSON-E2` y gráficos HD. | `12` (`5` tareas, `5` DEF, `2` crit.) | `11.0 h` (`SCRUM-14,37,38`) |
| **Leonardo Enrique Chacón Agraz** | Líder Tecnológico → **DevOp** | Arquitectura UML (`1+10` agentes + MCP), CI/CD de 5 jobs en GitHub Actions, GitHub Pages, webhooks Teams, JaCoCo vía CLI y autoevaluación ISO 25010/IA. | `19` (`5` tareas, `6` DEF, `8` crit.) | `10.0 h` (`SCRUM-13,34,35`) |

### 1.5 Documentación Gestionada y Marco Normativo
Bajo **ISO/IEC/IEEE 15289:2019**, el documento principal (`≤ 30` páginas) concentra el gobierno PACS, síntesis ejecutiva, resultados, arquitectura, métricas, autoevaluación y conclusiones, delegando las evidencias extensas (tablas de `29` hallazgos línea por línea, `44` celdas de Walkthrough, especificación de `85` casos y bitácora nominal `BRH-01..38`) a los Anexos A–F publicados en Confluence (`3670018`) y versionados en GitHub.

* **Estándares rectores:** **IEEE Std 730-2014** (PACS), **ISO/IEC/IEEE 29148:2018** (calidad de requisitos, `INVEST`, BDD), **ISO/IEC/IEEE 42010:2022** (descripción arquitectónica y puntos de vista), **ISO/IEC/IEEE 29119-1/3/4** (estrategia basada en riesgos, técnicas Caja Blanca/Negra/Gris e informes de pruebas), **ISO/IEC/IEEE 15289:2019** (estructura de productos de información), **IEEE Std 1028-2008** (inspecciones y walkthroughs), **IEEE Std 1061** (métricas de calidad), **ISO/IEC 25010:2023** (modelo de calidad producto/ecosistema), **ISO/IEC 25059:2023** e **ISO/IEC 42001:2023** (calidad y gestión de IA).

### 1.6 Cronograma SQA Consolidado (Iteración 1 e Iteración 2)
El seguimiento temporal mediante `SPI-SQA = Hitos Ejecutados / Hitos Planificados` mantuvo desempeño **Verde (`1.00`)** en ambas iteraciones:

| Fase / Iteración | Actividades Planificadas y Ejecutadas | Periodo | Hitos (`SPI-SQA`) | Entregables Clave |
| :--- | :--- | :---: | :---: | :--- |
| **Iteración 1 (Fase Estática E1)** | `SQA-1.1` a `SQA-1.13`: PACS v1.0, despliegue base, listas ISO 29148/42010, inspección Brief/ERS/DAS (`33` NC), métricas E1, Apéndices 1–3 y entrega M7. | Semanas 1–6 (`hasta 26/10/2026`) | `13 / 13` (**`1.00`**) | `Plantilla PAC v4.0`, Apéndices 1–3, `Kalamo_SQA_Fase_Estatica.xlsx`, GitHub `#4–#36` |
| **Iteración 2 (Estática Código + Dinámica + Cierre)** | `SQA-2.1` a `SQA-2.5`: (1) Inspección `22` criterios + Walkthrough `44` celdas; (2) Diseño 29119 + `85` pruebas + JaCoCo; (3) Auditoría ISO/IA `BRH-01..38`; (4) Métricas `23` KPIs + Pages; (5) UML + Autoevaluación + Confluence + PACS Final + Guía Defensa `60 min`. | Semanas 7–13 (`hasta 14/12/2026`) | `5 / 5` (**`1.00`**) | Anexos A–F (`3702785..4259841`), Dashboard Live, Libro Excel, PACS PDF `≤ 30 págs.`, Guía 60 min |

### 1.7 Gestión de Defectos, Severidad y Ciclo de Vida en Jira (`SCRUM`)
* **Escala de Severidad Homologada:** **Crítica** (peso `5`, fallo de flujo principal, HTTP 500, corrupción de datos o brecha de seguridad; atención `≤ 24 h`), **Mayor** (peso `3`, degradación de flujo secundario, diagnóstico o disponibilidad; atención `≤ 48 h`) y **Menor** (peso `1`, higiene estructural, estilo o riesgo bajo; atención `≤ 72 h`).
* **Flujo Operativo y Mitigación de Workflow:** En Jira Cloud `SCRUM` se inventariaron **`92` ítems totales (`89` activos `SCRUM-8..96` + `3` ítems plantilla `SCRUM-3/4/7` en estado `Rechazado`)**, con **`54` ítems tipo `Error`** (`DEF-01..30` en `SCRUM-43..72`, criterios `AF-01..RE-04` en `SCRUM-73..94`, `DEF-31` en `SCRUM-95` y `DEF-32` en `SCRUM-96`), **`43` enlaces `Relates`** criterios↔defectos (`89` enlaces totales incluyendo `Blocks`) y **`18` worklogs (`53.5 h`)**. Debido a que el flujo *Team-Managed* dejó `SCRUM-43..72` en `Aprobado` sin transición saliente hacia `Por hacer` (`AUD-29119-02`), el equipo aplicó la etiqueta **`sin-remediar-linea-base`** para consultar por JQL con exactitud los `30` defectos abiertos de PU junto a `SCRUM-95/96`, preservando `TERN-G = 0.00%` (`0/91` resueltos dado que el SUT es inmutable).

---

## 2. Resultados Generales de Fase Estática (Entrega 1 + Entrega 2)

### 2.1 Entrega 1 — Revisión Estática Documental (Brief v1.3, ERS v1.3, DAS v1.3)
En las sesiones `S-01` (ERS), `S-02` (DAS) y `S-03` (Brief) del `24/10/2026` se evaluaron `34` páginas de documentación frente a **ISO/IEC/IEEE 29148** e **ISO/IEC/IEEE 42010**. De `33` No Conformidades (`NC-01..NC-33`) propuestas con apoyo de IA, el Equipo 11 confirmó **`26` (`78.79%`, abiertas en GitHub Issues `#4–#36`)** y rechazó **`7` (`TR-IA-E1 = 21.21%`)** cerradas como `CLOSED (not planned)` (`#12/NC-09`, `#14/NC-11`, `#21/NC-18`, `#29/NC-26`, `#30/NC-27`, `#31/NC-28`, `#35/NC-32`).

| Artefacto E1 | Páginas | NC Propuestas | Confirmadas | Rechazadas | Densidad (`NC/pág.`) | Hallazgos Críticos / Estructurales Heredados al Código |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Brief v1.3** | `6` | `4` | `3` | `1` (`NC-32`) | `0.50` | Backlog omite rol `Usuario` (`NC-31`), objetivos no medibles (`NC-30`), erratas (`NC-33`). |
| **ERS v1.3** | `8` | `19` | `16` | `3` (`NC-09,11,18`) | **`2.00`** *(Mayor foco)* | Sin formato Dado-Cuando-Entonces (`NC-01`), sin escenarios de error en Préstamo/Libro/Editorial (`NC-02..04`), `CEE = 40% (2/5)`, `INAR = 25% (1/4)`. |
| **DAS v1.3** | `20` | `10` | `7` | `3` (`NC-26,27,28`) | `0.35` | **2 Críticas:** SQLite vs PostgreSQL (`NC-20`) y ausencia de control transaccional (`NC-21`); sin vista de datos (`NC-23`), sin política de excepciones (`NC-22`), `CTF = 0% (0/4)`, `IDDP = 2.88`. |
| **Total E1** | **`34`** | **`33`** | **`26`** | **`7`** (`21.21%`) | **`0.76`** | **`TERN-E1 = 0.00% (0/26)`** — las debilidades de ERS/DAS se materializaron literalmente en el código. |

### 2.2 Entrega 2 — Inspección Estática de Código Fuente (`Sistema-Kalamo`)
La inspección bajo **IEEE Std 1028-2008** e **ISO/IEC/IEEE 29119-1 (§4.1.5)** examinó la totalidad del código real del SUT (`46` archivos Java en `backend/src/main`, `5` archivos en `backend/src/test`, `pom.xml`, `application.yml`, `API.md`, `README.md` y `34` archivos Frontend React/legacy) aplicando los **`22` criterios (`AF-01` a `RE-04`)** del instrumento oficial de Confiabilidad, trazados en Jira `SCRUM-73..94`.

* **Resultado Global (`ICCC-INS`):** **`0 / 22` criterios conformes (`0.00%`, Rojo; meta `≥ 85.00%`)**, consolidando **`29` hallazgos técnicos verificados (`H-01` a `H-29`)** con **`113` puntos ponderados**: **`15` Críticos (`51.72%`)**, **`12` Mayores (`41.38%`)** y **`2` Menores (`6.90%`)**; distribuidos por naturaleza en **`17` por Omisión (`58.62%`)**, **`9` por Implementación Incorrecta (`31.03%`)** y **`3` por Inconsistencia (`10.34%`)**.

| Subcaracterística ISO 25010 | Criterios | Cumplen | No Cumplen | Hallazgos Clave Verificados (`archivo:línea` en `Sistema-Kalamo`) |
| :--- | :---: | :---: | :---: | :--- |
| **Madurez / Ausencia de fallos** | `AF-01..AF-06` (`6`) | `0` | `6` (**Críticos**) | `H-01/02` (4 stubs de prueba vacíos, sin JaCoCo); `H-03` (`PrestamoServiceImpl.java:40` `//Implementar la logica de negocio`, sin disponibilidad ni devolución de estado); `H-04/07` (`LibroServiceImpl.java:67,132` unboxing NPE `Long` nulo; `EditorialServiceImpl:33` `.get()`); `H-05/06/23` (borrado físico de usuarios, exposición de hashes bcrypt, login con `activo=false`); `H-11/12/16` (6 `@RequestBody` sin `@Valid`, Mass Assignment de `Editorial`); `H-17/18/24` (código legacy con `SyntaxError` y desfase `API.md` vs `/api/v1/libros`). |
| **Disponibilidad** | `DI-01..DI-04` (`4`) | `0` | `4` (`DI-03` escaló a Crít.) | `H-19` (`api.js:3-8` sin `timeout`, llamadas secuenciales bloqueantes); `H-15` (`findAll()` sin `Pageable` + `EAGER` N+1); `H-20` (ausencia de `actuator/health` → `/login`, `DEF-32`); `H-21` (`application.yml` con clave en claro y `localhost` hardcodeado). |
| **Tolerancia a fallos** | `TF-01..TF-08` (`8`) | `0` | `8` (`4` Crít., `3` May., `1` Men.) | `H-08/09/10/13/14/22` (`GlobalExceptionHandler.java:87-116` con handlers comentados y `handleUnexpected` sin `@ExceptionHandler`, ausencia de `/error` en `SecurityConfig:51`, `deleteById` silencioso); `H-25` (`0` `@Transactional`, sin `UNIQUE` en `autores`/`libros`, `0` `@Version`); `H-26/27` (3 formatos de error incompatibles `.mensaje` vs `.message`, formularios sin `isSubmitting`, fechas dependientes de UTC). |
| **Recuperabilidad** | `RE-01..RE-04` (`4`) | `0` | `4` (`1` Crít., `3` May.) | `H-28` (`0` loggers SLF4J en todo el backend; vistas `Lista*.jsx` destruidas con `if (error) return <p>` sin `"Reintentar"` ni `ErrorBoundary`); `H-29` (`ddl-auto: update` sin Flyway dejando columna huérfana `fecha_devolucion_esperada` y sin plan `pg_dump`/`pg_restore`). |

* **Hallazgos de Diseño SOLID y Complejidad Ciclomática (JaCoCo):** El análisis estático comprobó incumplimientos en **SRP** (`UsuarioController` ejecuta autenticación y muta entidades; `LibroServiceImpl` mezcla lógica y resolución duplicada), **LSP** (`LibroService.findByIsbn` retorna siempre `Optional.empty()`), **DIP** (inyección por campo `@Autowired` y entidades JPA en `@RequestBody`) y **ISP/OCP parcial** (`LibroServiceAdapter` muerto frente a `@Primary`). La complejidad ciclomática medida sobre bytecode alcanzó `v(G) = 46` en `UsuarioServiceImpl` (`24` no cubierta) y `v(G) = 36` en `LibroServiceImpl` (`25` no cubierta), mientras `PrestamoServiceImpl` obtuvo `v(G) = 18` artificialmente baja por omitir sus reglas de negocio (`L40`).

### 2.3 Walkthrough de Confiabilidad y Trazabilidad Bidireccional (`ITBED = 100.00%`)
* **Walkthrough (`docs/apendices/Walkthrough.pdf`):** Evaluó 11 aspectos técnicos × 4 subcaracterísticas = **`44` celdas (`41` evaluables + `3` No aplica)**. Solo **`1` celda (`2.44%`, `ICCC-WT`)** resultó en *Pasa* puro (`WT-12`, liberación de spinner en `finally`), **`7` (`17.07%`)** en *Pasa con observaciones* (`19.51%` sin falla = `8/41`) y **`33` (`80.49%`)** en **Falla**. Los **4 escenarios críticos priorizados (`WT-05` doble préstamo, `WT-16` NPE unboxing `LibroServiceImpl`, `WT-21` handlers comentados/inactivos y `WT-41` doble envío en UI)** fueron reproducidos y confirmados al `100%` en la Fase Dinámica.
* **Trazabilidad Bidireccional Completa (`Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md`):** Conecta sin ítems huérfanos las 5 capas `NC-01..33 ↔ AF-01..RE-04 (SCRUM-73..94) ↔ H-01..29 ↔ WT-01..41 ↔ PU-01..PS-10 (85 casos) ↔ DEF-01..32 (SCRUM-43..72, 95, 96) ↔ CI/CD`, alcanzando **`ITBED = 100.00% (32/32)`**. Durante la auditoría cruzada se detectó y resolvió la brecha **`BT-01`**: un CSV preliminar asociaba `NC-09` (rechazada en E1, `#12`) a `DEF-07` (`SCRUM-49`); tras verificar Jira en vivo, `SCRUM-49` quedó libre de `NC-09` y trazado correctamente a `NC-16` y `NC-21`. Además, la brecha `BT-02` documentó la cobertura estática/Walkthrough de los 5 criterios no ejecutables dinámicamente (`TF-03, TF-05, TF-08, RE-02, RE-04`) y `BT-05` cerró la integración completa en CI/CD (`#47735393833`).

### 2.4 Auditoría Normativa ISO 15289 / 29119 y Control Humano de IA (`TR-IA-E2 = 21.05%`)
La auditoría independiente conducida por la Escriba-Auditora (*Naykarid Villegas*) verificó `8` familias de artefactos SQA contra los 12 requisitos de **ISO/IEC/IEEE 15289 (§7.6/§10)** y **ISO/IEC/IEEE 29119-1/3/4**, cerrando las observaciones documentales (`AUD-15289-02/03/04`, `AUD-29119-01/03`) y dejando mitigada `AUD-29119-02` (`sin-remediar-linea-base`). En materia de gobernanza IA (**ISO/IEC 25059** e **ISO/IEC 42001**), la bitácora nominal **`BRH-01`–`BRH-38`** registró el dictamen humano sobre los `38` casos propuestos por `disenador-casuistica` para Integración y Sistema:

| Métrica Gobernanza IA | Evaluados | Aceptados | Modificados con Criterio Técnico | Rechazados con Justificación | Tasa de Rechazo (`TR-IA`) | Intervención (`TIH-IA`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Iteración 1 (`TR-IA-E1`)** | `33` NC | `26` (`78.79%`) | `0` | `7` (`NC-09,11,18,26,27,28,32`) | **`21.21%`** (**Verde**) | `21.21%` |
| **Iteración 2 (`TR-IA-E2`)** | **`38` Casos** | **`26` (`68.42%`)** | **`4` (`10.53%`: `PI-12, PI-20, PS-02, PS-07`)** | **`8` (`CP-RECH-01..08`)** | **`21.05%`** (**Verde**) | **`31.58%` (`12/38`)** |

* **Valor del Control Humano (`TR-IA-E2`):** Las `4` modificaciones previnieron falsos positivos por redirección implícita `/error → /login` (`PI-12`, `PI-20`), bloqueo HTML5 `<input type="email">` (`PS-02`) y no determinismo temporal (`PS-07`, latencia `350 ms`). Los `8` rechazos (`CP-RECH-01..08`) descartaron pruebas sobre código legacy muerto (`src/page/*`), endpoints inexistentes (`findByIsbn`, `PUT /prestamos/{id}`, `/v3/api-docs`), carga masiva fuera de alcance (`50.000` libros), hilos propensos a *flakiness* (`TF-05`) y hallazgos puramente estáticos (`RE-02`, `RE-04`).

---

## 3. Resultados Generales de Fase Dinámica (ISO/IEC/IEEE 29119)

### 3.1 Estrategia Multinivel y Técnicas ISO/IEC/IEEE 29119-4
La suite automatizada evaluó **Confiabilidad** mediante **`85` casos trazables (`ICEP = 100.00%`)** cruzando las tres familias de enfoques exigidas:

* **Caja Blanca (*Estructural*):** Cobertura de sentencias, decisiones/ramas y caminos independientes sobre servicios Java (`PrestamoServiceImpl`, `LibroServiceImpl`, `UsuarioServiceImpl`, `AutorServiceImpl`, `EditorialServiceImpl`), verificación por reflexión de `@Transactional`, detección de unboxing de `Long` nulo y medición real **JaCoCo (`CCLC-BACKEND`)**.
* **Caja Negra (*Especificación*):** Partición de equivalencia (PE), Análisis de Valores Límite (AVL: edad `17 vs 18` años en `PU-24/25`, `fechaFin < fechaInicio` en `PU-06/PI-03`, año `-500/2099` en `PU-39`), **Tabla de Decisión (6 reglas)** para creación de préstamo (`R1` válida `201`, `R2` usuario `404`, `R3` libro `404`, `R4` libro no disponible `409`, `R5` fecha inválida `400`, `R6` bloqueo doble envío UI) y **Transición de Estados (6 transiciones)** del ciclo `Libro (DISPONIBLE / PRESTADO / MANTENIMIENTO) ↔ Préstamo (ACTIVO / DEVUELTO)`.
* **Caja Gris (*Informada por Arquitectura*):** `@WebMvcTest` en controladores/advice, consultas sobre `information_schema.table_constraints` en PostgreSQL 16 (`PI-11/14`), inspección de `SecurityFilterChain` (`/error → /login`, `PI-10/12/13/19/20`), verificación de serialización de hashes bcrypt (`PI-18`), inyección de fallo de red (`route.abort`, `PS-08`) y latencia controlada (`350 ms`, `PS-07`) en Playwright.

### 3.2 Tablero Consolidado de Ejecución Dinámica (`85` Casos — `TAPD = 43.53%`)

| Nivel y Ambiente de Prueba | Rango de IDs | Herramienta y Entorno Real | Ejecutadas | `PASS` | `FAIL` | `ERROR` | Aprobación | Fallo |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Unitarias Backend — Servicios y DTOs (Amb. A)** | `PU-01..40, 47..49, 53` | JUnit 5 + Mockito (`-Duser.timezone=UTC`) | `44` | `25` | `17` | `2` | `56.82%` | `43.18%` |
| **Unitarias Backend — Web Slice (Amb. B)** | `PU-41..42, 45..46, 50..51` | `@WebMvcTest` + MockMvc + Spring Security | `6` | `0` | `6` | `0` | `0.00%` | `100.00%` |
| **Unitarias Frontend React (Amb. C)** | `PU-43..44, 52, 54..55` | Jest + React Testing Library (`npm test`) | `5` | `0` | `5` | `0` | `0.00%` | `100.00%` |
| *Subtotal Pruebas Unitarias* | `PU-01..PU-55` | *11 clases JUnit + 1 suite Jest* | **`55`** | **`25`** | **`28`** | **`2`** | **`45.45%`** | **`54.55%`** |
| **Integración — API REST + PostgreSQL 16** | `PI-01..PI-20` | `@SpringBootTest(RANDOM_PORT)` + Docker PG 16 | **`20`** | **`7`** | **`13`** | **`0`** | **`35.00%`** | **`65.00%`** |
| **Sistema E2E — Navegador Real** | `PS-01..PS-10` | Playwright `1.50` + Chrome headless (`28.6 s`) | **`10`** | **`5`** | **`5`** | **`0`** | **`50.00%`** | **`50.00%`** |
| **TOTAL FASE DINÁMICA (`TAPD`)** | **`PU-01..PS-10`** | **Pipeline CI/CD `Run #47735393833` (5 jobs)** | **`85`** | **`37`** | **`46`** | **`2`** | **`43.53%`** | **`56.47%`** |

### 3.3 Síntesis de los `32` Defectos Confirmados y Nuevos Hallazgos Críticos (`DEF-31` y `DEF-32`)
Las `48` pruebas fallidas (`46` FAIL + `2` ERROR) confirmaron **`32` defectos reproducibles (`18` Críticos, `12` Mayores, `2` Menores = `132` puntos ponderados)**:

* **`DEF-01` a `DEF-30` (`SCRUM-43..72`):** Validados primero en línea base unitaria (`PU-01..55`) y reconfirmados en PostgreSQL 16 y Chrome: doble préstamo sobre libro prestado (`DEF-01/02`), fechas invertidas persistidas (`DEF-03`), devolución sin liberar libro (`DEF-04`), `NullPointerException` por unboxing en `LibroServiceImpl` (`DEF-05/12`), `deleteById` devolviendo `204` (`DEF-06`), borrado físico de usuario (`DEF-07`), retornos `null`/`.get()` sin guardia (`DEF-08/09/10`), login con `activo=false` (`DEF-16`), exposición de hash bcrypt en `GET /usuarios` (`DEF-17`), listas sin paginación (`DEF-21`), ausencia de `UNIQUE` en `autores`/`libros` (`DEF-24`), ausencia de `@Transactional` (`DEF-28`), doble envío en formularios (`DEF-29`) y destrucción de vistas React ante HTTP `409` (`DEF-30`).
* **`DEF-31` (`SCRUM-95` — Crítica, descubierto en `PI-10, 12, 13, 19` y `PS-10`):** Toda excepción no capturada en `/api/v1/**` reenvía a `/error`; como `SecurityConfig.java:51` omite `/error` en `permitAll()`, Spring Security responde `302 → /login` HTML (o `404` sobre `/login`) destruyendo el contrato REST.
* **`DEF-32` (`SCRUM-96` — Crítica, descubierto en `PI-20`):** `GET /actuator/health` devuelve HTML de `/login` por falta de `spring-boot-starter-actuator` (`DI-03`), mientras `GET /api/v1/usuarios` sin autenticación responde `200 OK` exponiendo datos y hashes por `.requestMatchers("/login", "/api/**").permitAll()`.

### 3.4 Cobertura Real de Código (JaCoCo / Jest) y Hoja de Ruta de Remediación en 3 Olas
Mediante ejecución CLI de `org.jacoco:jacoco-maven-plugin:0.8.12` (sin alterar `backend/pom.xml`), el Backend alcanzó **`50.37%` (`338/671` líneas)** solo con unitarias y **`60.36%` (`405/671` líneas; `40.76%` ramas `86/211`)** al sumar las `20` pruebas de integración (`+9.99 pp` de ganancia). Por paquete: `entity` `100.00%` (`65/65`), `exception.dto` `64.29%` (`18/28`), `service` `58.84%` (`193/328`), `config` `54.55%` (`36/66`), `exception` `54.05%` (`40/74`), `controller` `48.60%` (`52/107`) y raíz `33.33%` (`1/3`). En Frontend, Jest (`CCLC`) obtuvo **`20.70%` Statements (`159/768`), `9.57%` Branches (`38/397`) y `20.64%` Lines** debido a `12` archivos legacy muertos (con `SyntaxError` en `page/common.js` y `page/prestamos.js`). **Plan de remediación recomendado al SUT:** **Ola 1 (Críticos):** lógica transaccional en `PrestamoServiceImpl`, guardias de nulos, `GlobalExceptionHandler` completo + `/error` en `SecurityConfig`, DTO `UsuarioResponse` y `@Valid`; **Ola 2 (Estabilidad):** `UNIQUE`/`@Version`/Flyway, contrato JSON unificado, `isSubmitting`, `timeout`, `"Reintentar"`, `Pageable` y Actuator; **Ola 3 (Higiene):** depurar código muerto/legacy, sincronizar `API.md` y documentar respaldos `pg_dump`/`pg_restore`.

---

## 4. Arquitectura UML del Ecosistema Tecnológico (Agentes + MCP + CI/CD)

### 4.1 Decisiones Arquitectónicas (ISO 42010), Ecosistema `1 + 10` y Conectores MCP
Siguiendo **ISO/IEC/IEEE 42010:2022**, la arquitectura del ecosistema se rige por cuatro decisiones (`ADR-SQA`): **`ADR-01`** desacoplamiento estricto SQA vs. SUT (clonado efímero en solo lectura); **`ADR-02`** orquestación agéntica **`1 + 10`** (`orquestador-sqa` + 3 agentes en Fase Estática: `inspector-codigo`, `walkthrough-trazabilidad`, `auditor-iso`; 3 en Dinámica/DevOps: `disenador-casuistica`, `automatizador-pruebas`, `devops-cicd`; 4 en Ecosistema/Métricas/Docs: `gestor-jira`, `agente-metricas`, `publicador-confluence`, `redactor-pacs`) con aislamiento de workspaces (`inherit`/`share`/`branch`) y puertas humanas obligatorias; **`ADR-03`** instrumentación JaCoCo vía CLI sin tocar el SUT; y **`ADR-04`** fuentes de verdad versionadas con recálculo automático en CI. La pasarela de integraciones conecta vía **MCP / REST v3 / CLIs**: **GitHub (`gh`)**, **Atlassian Jira y Confluence (`twg`/REST v3 con autenticación vía variable de entorno protegida)**, **Google Drive (`gdrive readonly`)** y **Microsoft Teams (Adaptive Card 1.4 webhook)**.

### 4.2 Pipeline CI/CD en Tiempo Real y Monitoreo Continuo
El workflow `.github/workflows/sqa-unit-tests.yml` (verificado en **Run `#47735393833`**, `2m 59s`, `5/5` jobs en verde) automatiza en cada `push`/`PR`: (1) `backend-unit-integration` (PG 16 + 50 PU + 20 PI + JaCoCo), (2) `frontend-unit` (5 PU Jest + coverage), (3) `system-e2e` (Spring `:8080` + build React `:3000` + Playwright Chrome 10 PS), (4) `metrics-and-publish` (`generate_metrics.py` + `procesar_metricas_sqa.py` + `generar_dashboard_sqa.py` + Adaptive Card Teams) y (5) `deploy-pages` hacia [`https://freddybit.github.io/sqa-project/`](https://freddybit.github.io/sqa-project/) para monitoreo en vivo por el Líder General y Líder de Métricas.

### 4.3 Vistas UML de Arquitectura y Mapeo de los 6 Procesos de Gestión SQA

![Diagrama UML de Componentes y Despliegue del Ecosistema SQA](./diagramas/uml_componentes_despliegue_ecosistema.png)

*Figura 4.1. Vista de Componentes y Despliegue (4 Capas: Gobernanza Humana, Agentes 1+10, MCP/CLIs y CI/CD + Pages).*

![Diagrama UML de Secuencia End-to-End del Flujo SQA y CI/CD](./diagramas/uml_secuencia_flujo_sqa_cicd.png)

*Figura 4.2. Vista de Secuencia (21 pasos cronológicos: puertas de control humano en Fase Estática/Dinámica, ejecución en CI/CD, métricas y publicación en Confluence).*

![Diagrama UML de Articulación con los 6 Procesos de Gestión SQA](./diagramas/uml_procesos_gestion_sqa.png)

*Figura 4.3. Vista de Procesos SQA: Planificación (Líder General), Ejecución (5 roles), Dirección (Líder General), Monitoreo (Líder General + Métricas), Control (Líder General + DevOp) y Evaluación (Escriba-Auditor).*

---

## 5. Reflexión y Autoevaluación del Ecosistema (ISO/IEC 25010 + IA)

### 5.1 Autoevaluación del Ecosistema SQA bajo ISO/IEC 25010:2023 (`4.52 / 5.00`)
Evaluando el propio ecosistema tecnológico construido en `freddybit/sqa-project` (escala `1–5`: *1 Inexistente, 2 Inicial, 3 Definido, 4 Gestionado y Medido, 5 Optimizado*), la media ponderada alcanza **`4.52 / 5.00` (`90.44%`)**:

| Característica ISO 25010:2023 | Puntaje | Evidencias Verificables | Brechas Honestas Identificadas |
| :--- | :---: | :--- | :--- |
| **1. Adecuación Funcional** | **4.8** | `1+10` agentes cubren 3 fases y 6 procesos; `85` pruebas, `23` KPIs, `6` anexos. | Widgets JQL en Jira UI requieren ajuste manual por límites de API *Team-Managed*. |
| **2. Eficiencia de Desempeño** | **4.3** | Jobs paralelos CI/CD + caché Maven/npm; unitarias `< 60 s`; integral `2m 59s`. | `system-e2e` recompila `./sut` desde cero al ser clonado en limpio en cada corrida. |
| **3. Compatibilidad** | **4.6** | Interoperabilidad real GitHub, Jira/Confluence, Drive, Teams, PG16, Chrome. | Se eliminaron dependencias de rutas locales Windows mediante `scripts_metricas/datos/`. |
| **4. Capacidad de Interacción** | **4.5** | Dashboard live con filtros, toggles Pareto/Pearson y 5 PNG HD (200 DPI). | Gráficos interactivos dependen de CDN `chart.js` (mitigado con PNGs estáticos). |
| **5. Confiabilidad** | **4.4** | Fallback determinista, `if: always()` en CI, `-Duser.timezone=UTC`, manejo `Var=0`. | `SCRUM-43..72` sin transición saliente desde `Aprobado` (mitigado con etiqueta). |
| **6. Seguridad** | **4.3** | Cero secretos en Git, `0` cambios en SUT, auditoría independiente (`auditor-iso`). | Sin escaneo SAST/gitleaks automático ni rotación periódica de tokens en CI. |
| **7. Mantenibilidad** | **4.6** | Skills/reglas modulares, scripts parametrizados, JaCoCo CLI no intrusivo. | Falta suite `pytest` dedicada para validar los parsers Python de métricas. |
| **8. Flexibilidad** | **4.5** | `sqa-unit-tests.yml` acepta `sut_repo_url`/`sut_ref` parametrizados; `requirements.txt`. | E2E asume `REACT_APP_API_URL` por defecto (`localhost:8080`) heredado del SUT. |
| **9. Protección (*Safety*)** | **4.7** | Aislamiento `./sut` + Docker efímero, protocolo workspaces, puertas humanas. | Scripts CLI carecen de bandera `--dry-run` global previo a escritura externa. |

### 5.2 Autoevaluación bajo Estándares de Sistemas con IA (`ISO 25059 = 4.71/5`, `ISO 42001 = 4.77/5`)
* **ISO/IEC 25059:2023 (`4.71 / 5.00` — `94.22%`):** Exactitud Funcional (`4.6`, oráculos deterministas PG16/Chrome), Completitud (`4.8`), Controlabilidad por el Usuario (`4.9`, pausas obligatorias y `0` cambios al SUT), Transparencia/Explicabilidad (`4.7`, citas `archivo:línea` y `BRH-01..38`), Robustez (`4.4`), Seguridad IA (`4.6`), Efectividad/Eficiencia (`4.8`), Ausencia de Riesgo / *Automation Bias* (`4.9`, `TR-IA-E1/E2` en banda `10–30%`) y Cobertura de Contexto (`4.7`).
* **ISO/IEC 42001:2023 (`4.77 / 5.00` — `95.43%`):** Cláusulas 4–10 entre `4.6` y `4.9`: contrato ético de confidencialidad, mandato estricto *Human-in-the-Loop*, aislamiento de workspaces, integridad de datos sin estimaciones inventadas (`05/12` conservó pendientes hasta contar con evidencia real) y mejora continua E1→E2 (`PEARSON-E1` resuelto en `PEARSON-E2`).

### 5.3 FODA Crítico y Plan de Mejora Continua (`MC-01`–`MC-05`)
* **Fortalezas:** `ITBED = 100%`, `0` intrusión al SUT, gobernanza IA cuantificada (`21.05%`), monitoreo en vivo Pages + Teams. **Debilidades:** bloqueo de transición en workflow Jira `SCRUM`, falta de `pytest` sobre parsers y de SAST automatizado. **Oportunidades:** reutilización de la arquitectura `1+10` vía `vars.SUT_REPO_URL` y validación automática del Ciclo 2 cuando el SUT remedie las Olas 1–3. **Amenazas:** límites/expiración de APIs Cloud y potencial relajación de revisión humana en lotes futuros. **Plan de Mejora (`MC-01..MC-05`):** (`MC-01`) añadir transición de reapertura en Jira UI; (`MC-02`) completar los 7 widgets JQL en Jira UI; (`MC-03`) añadir job `pytest` + `gitleaks` en CI; (`MC-04`) refresco nocturno `--live-jira` vía secret; (`MC-05`) activar Quality Gate bloqueante tras remediación del SUT.

---

## 6. Cuadro de Mando de Métricas Consolidadas e Interpretación Estadística

### 6.1 Catálogo Integral de los 23 KPIs SQA (`0` Pendientes: `14` Rojo · `8` Verde · `1` N/A)

![Semáforo Consolidado de 23 KPIs SQA](../../entregables_metricas/graficos/semaforo_kpis_2026-12-05.png)

| Ent. | ID | Métrica | Tipo | Valor Real | Umbral | Brecha | Semáforo | Interpretación Técnica |
| :-: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| E1 | `CEE` | Cobertura Escenarios Error | Prod. | **40.00% (2/5)** | `≥ 90%` | `-50.00 pp` | **Rojo** | 60% de HU sin flujo alterno/error. |
| E1 | `IDDP` | Densidad Defectos DAS | Prod. | **2.88 (23/8)** | `≤ 0.50` | `+2.38` | **Rojo** | 2 Crít, 4 May, 1 Men en 8 vistas. |
| E1 | `INAR` | No Ambigüedad Requisitos | Prod. | **25.00% (1/4)** | `≥ 95%` | `-70.00 pp` | **Rojo** | 75% de req. suplementarios ambiguos. |
| E1 | `CTF` | Tolerancia a Fallos DAS | Prod. | **0.00% (0/4)** | `100%` | `-100.00 pp` | **Rojo** | Sin excepciones ni transacciones en DAS. |
| E1 | `TERN-E1` | Resolución NC (E1) | Proc. | **0.00% (0/26)** | `100%` | `-100.00 pp` | **Rojo** | 26 NC abiertas (7 rechazadas excluidas). |
| E1 | `TR-IA-E1` | Rechazo Hallazgos IA (E1) | Proc. | **21.21% (7/33)** | `10–30%` | `0.00 pp` | **Verde** | Control crítico humano óptimo en E1. |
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

### 6.2 Pareto 80/20 (`132` pts / `7` Módulos) y Comparativa de Densidad y Subcaracterísticas

![Análisis de Pareto 80/20 sobre 32 Defectos](../../entregables_metricas/graficos/pareto_modulos_2026-12-05.png)

* **Pareto 80/20 (Principio de Vital Few):** Los `32` defectos (`132` pts ponderados `5C+3M+1m` sobre `7` módulos → `IDDP-C = 18.86`) se concentran en **5 módulos vitales (`85.61%` del riesgo)**: **Préstamo (`7` DEF, `35` pts, `26.52%`)**, **Libro (`6` DEF, `22` pts, `16.67%`)**, **Seguridad/Dashboard/Advice (`4` DEF, `20` pts, `15.15%`)**, **Usuario (`5` DEF, `19` pts, `14.39%`)** y **Frontend (`5` DEF, `17` pts, `12.88%`)**, frente a Editorial (`10` pts, `7.58%`) y Autor (`9` pts, `6.82%`). Por criterio estático, `AF-03` (`36` pts) y `AF-02` (`26` pts) explican el **`46.97%`** del riesgo ponderado total.

![Comparativa de Tasa de Fallo por Subcaracterística ISO/IEC 25010 (Estática vs. Dinámica)](../../entregables_metricas/graficos/comparativa_subcaracteristicas_2026-12-05.png)

### 6.3 Gráfico de Control Estadístico *p* Consolidado (`N = 85`, `p̄ = 56.47%`)

![Gráfico de Control Estadístico p Consolidado](../../entregables_metricas/graficos/grafico_p_confiabilidad_2026-12-05.png)

Evaluando las `10` muestras dinámicas (`8` suites unitarias + `Integración 20` + `Sistema E2E 10`, total `N = 85`, `D = 48` fallos, proporción central `p̄ = 56.47%`), ninguna muestra excede los límites `3σ` (confirmando un proceso de prueba estadísticamente estable sin sesgo instrumental), pero emergen **dos señales de alerta en zona `2σ–3σ`**: `Controladores/Advice (@WebMvcTest)` (`p = 100.00%`, `6/6` fallas, superando `LCS_2σ = 96.95%`, lo que confirma fragilidad sistémica en validación HTTP y manejo global de excepciones) y `UsuarioServiceImplTest` (`p = 20.00%`, `2/10` fallas, cercano a `LCI_3σ = 9.44%`, siendo el módulo con mayor madurez relativa en reglas de dominio).

### 6.4 Correlación Esfuerzo vs. Defectos (`PEARSON-E2 = 0.9193`) y Gobernanza IA (`TR-IA-E2 = 21.05%`)
Contrastando las horas reales registradas en `18` worklogs de Jira `SCRUM` (`53.5 h` totales: Carlos `14.5 h / 11 DEF PU`, Cristian `11.0 h / 5`, Leonardo `10.0 h / 5`, Naykarid `9.5 h / 4`, Freddy `8.5 h / 5`; media `10.70 h`, `Var(X) = 5.3250`, `s_X = 2.3076`), la correlación de Pearson frente a `DEF-01..30` alcanza **`r = 0.9193` (`p = 0.0272 < 0.05`, Spearman `ρ = 0.6708`)**, superando holgadamente la meta `≥ 0.70` (**Verde**). El análisis de sensibilidad incluyendo `DEF-31` y `DEF-32` (`32` DEF totales) arroja **`r = 0.9148` (`p = 0.0295`)**, confirmando que la distribución de esfuerzo técnico explica proporcionalmente el descubrimiento de defectos y subsana la indeterminación de E1 (`PEARSON-E1 = N/A`). En gobernanza IA, la estabilidad entre **`TR-IA-E1 = 21.21%` (`7/33`)** y **`TR-IA-E2 = 21.05%` (`8/38`)** (con `TIH-IA-E2 = 31.58%`) valida estadísticamente un filtro humano activo que evita tanto la aprobación acrítica (`< 10%`) como la desalineación contextual (`> 30%`).

---

## 7. Conclusiones Sustentadas (*¿Se lograron los objetivos planteados? ¿No? ¿Por qué?*)

La respuesta técnica exige distinguir estrictamente entre **el sistema bajo prueba (`Sistema-Kalamo`)** y **el proceso/ecosistema SQA ejecutado por el Equipo 11**:

| Objetivo | Ámbito | Meta Planificada | Resultado Medido | ¿Logrado? | Causa Raíz / Sustento Verificado |
| :-: | :--- | :--- | :--- | :---: | :--- |
| `O1–O3` | **Producto (E1 Docs)** | `CEE≥90%`, `CTF=100%`, `INAR≥95%` | `40%`, `0%`, `25%` | **No** | Plantilla E1 de ERS/DAS sin BDD ni política transaccional/excepciones (`26` NC). |
| `O4` | **Resolución SUT (`TERN`)** | `TERN = 100%` | `0.00%` (`0/26` E1; `0/91` Global) | **No** | **Por diseño de auditoría no intrusiva:** el SUT se congeló intacto (`0` cambios). |
| `O6` | **Producto (Código E2)** | `ICCC-INS ≥ 85%`, `ICCC-WT ≥ 85%` | `0.00%` (`0/22`), `2.44%` (`1/41`) | **No** | Las fallas documentales de E1 pasaron al código (`L40` pendiente, NPE, sin `@Valid`). |
| `O7` | **Producto (Dinámica SUT)** | `TAPD ≥ 95%`, `CCLC ≥ 70%` | `43.53%`, JaCoCo `60.36%`, Jest `20.7%` | **No** | `32` defectos reales (`DEF-01..32`) en lógica, BD y contratos + código legacy muerto. |
| `O5` | **Proceso (Cronograma)** | `SPI-SQA ≥ 1.00` | `1.00` (`E1: 13/13`, `E2: 5/5`) | **Sí** | Planificación DAG y coordinación del Líder General cumplieron ambos cierres a tiempo. |
| `O7b` | **Proceso (Ejecución Plan)** | `ICEP = 100%` | `100.00% (85/85)`, `DRE = 100%` | **Sí** | Automatización completa de `55 PU + 20 PI + 10 PS` en CI/CD con PostgreSQL 16/Chrome. |
| `O8` | **Proceso (Trazabilidad/KPI)** | `ITBED=100%`, `PEARSON ≥ 0.70` | `100.00% (32/32)`, `r = 0.9193` | **Sí** | Cadena cerrada `E1 ↔ AF/H/WT ↔ PU/PI/PS ↔ DEF/SCRUM ↔ CI/CD` + `53.5 h` Jira. |
| `O9` | **Gobernanza IA** | `TR-IA ∈ [10%, 30%]` | `21.21%` (E1) y `21.05%` (E2) | **Sí** | Validación nominal humana `BRH-01..38` eliminó falsos positivos y alucinaciones. |
| `O10` | **Ecosistema Tecnológico** | Autoeval. `≥ 4.00 / 5.00` | `4.52` (25010), `4.71` (25059), `4.77` (42001) | **Sí** | Integración real MCP + `1+10` agentes + CI/CD 5 jobs + GitHub Pages + Teams + Jira/Confluence. |

**Síntesis Conclusiva:** **Sí se lograron al 100% los objetivos del Proceso y Ecosistema SQA (`O5, O7b, O8, O9, O10`)**, demostrando la capacidad del Equipo 11 para planificar, automatizar, medir y auditar con rigor normativo e integración en tiempo real. **No se alcanzaron los umbrales de conformidad del Producto (`O1–O4, O6, O7`)** porque el Sistema Kálamo heredó omisiones críticas desde sus especificaciones (`//Implementar la logica de negocio`, `0` `@Transactional`, manejadores comentados, ausencia de `@Valid` y desajuste `.mensaje`/`.message`) y permaneció intacto durante la auditoría para no falsificar la línea base. El cumplimiento pleno del SUT queda técnicamente habilitado mediante la ejecución secuencial de las Olas 1–3 y su validación automática en el Ciclo 2 del pipeline ya operativo.

---

## 8. Reflexión Crítica Final y Lista de Anexos con Enlaces Verificables

### 8.1 Reflexión Crítica del Equipo 11
1. **La calidad no se inyecta al final; los defectos documentales viajan al código:** La comparación E1→E2 probó empíricamente que cada NC ignorada en ERS/DAS (`NC-02, 06, 16, 21, 22, 23, 25`) reapareció como falla crítica verificable en PostgreSQL 16 y Chrome (`DEF-01..04, 16, 17, 24, 25, 28, 31, 32`).
2. **El valor irremplazable de la arquitectura multinivel:** Si el equipo se hubiera limitado a pruebas unitarias con mocks (`50.37%` JaCoCo), nunca habría descubierto `DEF-31` (`/error → /login` en `SecurityConfig`) ni `DEF-32` (`/actuator/health` y exposición abierta de usuarios), evidenciados únicamente al enfrentar Spring Boot real contra PostgreSQL 16 y Playwright.
3. **Inteligencia Artificial gobernada vs. automatización ciega:** La IA multiagente aceleró drásticamente el diseño de casuística, parsers de métricas y documentación; sin embargo, sin el filtro humano (`TR-IA-E2 = 21.05%`, `TIH-IA-E2 = 31.58%`), las suites habrían incluido pruebas sobre código legacy muerto, endpoints fantasma y oráculos vulnerables a falsos positivos (`PI-12`, `PI-20`, `PS-02`, `PS-07`).

### 8.2 Lista Oficial de Anexos y Evidencias con Enlaces Verificables

| Recurso / Anexo | Descripción y Alcance | Enlace Verificable en Vivo |
| :--- | :--- | :--- |
| **Raíz PACS Confluence (`3670018`)** | Índice maestro en Atlassian Confluence Espacio `SCRUM` (`v5`). | [Abrir PACS Raíz (3670018)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3670018/PACS+Sistema+K+lamo+UCAB+2026-2) |
| **Anexo A (`3702785`)** | Inspección Estática de Código (`22` criterios, `H-01..29`, SOLID, JaCoCo). | [Abrir Anexo A (3702785)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3702785/Anexo+A+Informe+de+Inspecci+n+Est+tica+ISO+15289+29148+42010) |
| **Anexo B (`3735553`)** | Walkthrough (`44` celdas) y Matriz de Trazabilidad Bidireccional `100%`. | [Abrir Anexo B (3735553)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3735553/Anexo+B+Informe+de+Walkthrough+y+Matriz+de+Trazabilidad) |
| **Anexo C (`3768321`)** | Auditoría ISO 15289/29119/25059/42001 y Bitácora `BRH-01..38` (`TR-IA-E2`). | [Abrir Anexo C (3768321)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3768321/Anexo+C+Informe+de+Auditor+a+ISO+y+Registro+de+Tasa+de+Rechazo+IA) |
| **Anexo D (`3801089`)** | Especificación ISO 29119 (`85` casos) + Informes Unitarias e Integrales. | [Abrir Anexo D (3801089)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3801089/Anexo+D+Especificaci+n+y+Evidencias+de+Pruebas+Din+micas+ISO+29119) |
| **Anexo E (`3833857`)** | Informe Estadístico (`23` KPIs), Pareto, Gráfico *p*, `PEARSON-E2` + 5 PNGs. | [Abrir Anexo E (3833857)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3833857/Anexo+E+Tablero+Detallado+de+M+tricas+Producto+Proceso+Proyecto) |
| **Anexo F (`4259841`)** | Arquitectura UML (`1+10` + MCP + CI/CD + 6 Procesos) y Autoevaluación 25010/IA. | [Abrir Anexo F (4259841)](https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/4259841/Anexo+F+Arquitectura+UML+del+Ecosistema+Tecnol+gico+y+Autoevaluaci+n+ISO+IEC+25010+IA) |
| **Dashboard en Vivo (GitHub Pages)** | Monitoreo continuo en tiempo real (`23` KPIs, filtros, Pareto, Pearson). | [freddybit.github.io/sqa-project](https://freddybit.github.io/sqa-project/) |
| **GitHub Actions CI/CD** | Run integral `#47735393833` (5 jobs: PU + PI + FE + E2E + Métricas + Pages). | [Run #47735393833 — Actions](https://github.com/freddybit/sqa-project/actions/runs/47735393833) |
| **Tablero Jira `SCRUM` & Issues GH** | `92` ítems Jira (`SCRUM-3..96`) + `33` Issues E1 (`#4–#36`). | [Jira SCRUM](https://freddyfernandezat.atlassian.net/jira/software/projects/SCRUM/boards/1) \| [GH Issues](https://github.com/freddybit/sqa-project/issues) |
| **Primer Avance (Google Drive)** | `Plantilla PAC v4.0`, Apéndices 1–3, `Kalamo_SQA_Fase_Estatica.xlsx`, `Walkthrough.pdf`. | [Carpeta SQA Drive](https://drive.google.com/drive/folders/1nhqU1CIT6JW_ZdAqCBW9SZisIUVkO9-S) \| [Apéndice 1](https://drive.google.com/file/d/1jwTxL1Z7YiqDCvVg7HrQCD9NxXIMaGWz/view?usp=sharing) \| [Apéndice 3](https://drive.google.com/file/d/175kn8aAyOIqR5GGRRAWx3dqdXth55mCT/view?usp=sharing) \| [Excel E1](https://docs.google.com/spreadsheets/d/1h62Niftv2wouvegN0fH0V1_ZKrcHPYTa/edit) |
| **Repositorio SQA y Libro Excel E2** | `Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx`, suites y scripts. | [freddybit/sqa-project](https://github.com/freddybit/sqa-project) \| [Guía 60 min](https://github.com/freddybit/sqa-project/blob/main/docs/sqa/Guia_Exposicion_60min_Equipo11.md) \| [Auditoría 30/30](https://github.com/freddybit/sqa-project/blob/main/docs/sqa/Informe_Auditoria_PreEntrega_Rubrica_30_30.md) |
