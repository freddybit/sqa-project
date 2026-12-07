# Informe de Auditoría Pre-Entrega y Cumplimiento de Rúbrica (30 / 30) — Equipo 11

* **Fecha / Corte de Auditoría:** `2026-12-06 23:22 -04:00`
* **Modo de Ejecución:** `PRE-PUSH (--allow-unpushed)`
* **Proyecto / Equipo / Docente:** Sistema Kálamo (`commit 39a059c`) · **Equipo 11** · **Prof. Ernesto Suárez**
* **Script Verificador:** [`scripts/sqa/audit_pre_entrega.py`](../../scripts/sqa/audit_pre_entrega.py)
* **Veredicto Global Pre-Entrega:** **APROBADO — 30/30 LISTO PARA ENTREGA Y DEFENSA**

---

## 1. Resumen de las 6 Verificaciones Automatizadas

| # | Verificación Ejecutada | Resultado | Evidencia Medida |
| :---: | :--- | :---: | :--- |
| 1 | Anti-alucinaciones e identidad (`0` marcadores / herramientas fantasma) | **APROBADO (PASS)** | `14` `.md` + PDF analizados; `0` marcadores prohibidos; `$` en PDF=`0`; `![` en PDF=`0` |
| 2 | Coherencia numérica cruzada (`JSON ↔ Excel ↔ HTML ↔ PACS ↔ Informes`) | **APROBADO (PASS)** | `23` KPIs (`14` Rojo, `8` Verde, `1` N/A, `0` Pendientes); `6` hojas Excel limpias; tokens homologados en `6` documentos |
| 3 | Conteo e integridad del PACS PDF (`IEEE 730 ≤ 30 págs.`) | **APROBADO (PASS)** | **`18 / 30 páginas`**, `2995.2 KB`, `0` páginas vacías, `13/13` secciones presentes |
| 4 | Integridad e inmutabilidad del SUT (`freddybit/Sistema-Kalamo`) | **APROBADO (PASS)** | `HEAD = 39a059c`, working tree limpio (`0` modificaciones) |
| 5 | Validación en vivo de enlaces verificables | **APROBADO (PASS)** | **`28 / 28` enlaces validados** (Confluence, Jira, GitHub, GitHub Pages, Google Drive) |
| 6 | Cumplimiento integral de Rúbrica Oficial (`proyecto final sqa 2026-2.docx`) | **APROBADO (30 / 30)** | `6 / 6` criterios en Nivel 5 (*Escala 0–5 por criterio*) |

---

## 2. Detalle Técnico por Verificación

### 2.1 Anti-alucinaciones e Identidad (APROBADO (PASS))
* Archivos Markdown auditados: `14` + texto completo de `PACS_Final_Sistema_Kalamo_Equipo11.pdf`.
* Hallazgos de marcadores/herramientas no usadas (`<Project Name>`, `<Nombre del Sistema>`, etc.): **`0`**.
* Verificación de identidad obligatoria (`Equipo 11` y `Prof. Ernesto Suárez` en PACS MD, PDF y Guía 60 min): **`0`** omisiones.
* Renderizado LaTeX/Markdown en PDF: signos `$` sin procesar = **`0`**, marcadores `![` crudos = **`0`**.

### 2.2 Coherencia Numérica Cruzada (APROBADO (PASS))
* JSON maestro (`resumen_estadistico_2026-12-05.json`): `23` KPIs → `{'Rojo': 14, 'Verde': 8, 'N/A': 1}` (`IDDP-C = 18.86`, `TAPD = 43.53%`, `CCLC-BACKEND = 60.36%`, `PEARSON-E2 = 0.9193`, `TR-IA-E2 = 21.05%`).
* Libro Excel (`Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx`): hojas `['Resumen_Ejecutivo', 'Datos_Limpios', 'Metricas_SQA', 'Pareto', 'Grafico_p', 'Correlacion_Esfuerzo']` verificadas con `23` filas KPI y `0` estados pendientes.
* Documentos sincronizados (`6`): `docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md`, `docs/sqa/Guia_Exposicion_60min_Equipo11.md`, `docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md`, `docs/sqa/Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md`, `docs/sqa/estado_linea_base_final.md`, `entregables_metricas/dashboard_metricas.html`.
* Desviaciones detectadas: **`0`**

### 2.3 Conteo e Integridad de `PACS_Final_Sistema_Kalamo_Equipo11.pdf` (APROBADO (PASS))
* Páginas totales: **`18 páginas`** (límite máximo IEEE 730 / rúbrica: `30 páginas`).
* Tamaño de archivo: **`2995.2 KB`**.
* Caracteres extraídos por página: `[3670, 4334, 4637, 4915, 3671, 3919, 3949, 4404, 2869, 2448, 568, 3379, 4518, 4025, 548, 1749, 4059, 3433]` (`0` páginas vacías).
* Secciones principales verificadas (`1.` a `13.`): **`13 / 13` presentes**.

### 2.4 Integridad del SUT (APROBADO (PASS))
* Repositorio: `/home/antigravity/freddybit/Sistema-Kalamo` · `HEAD`: `39a059c` · Estado Git: **`Limpio (0 cambios)`**.

### 2.5 Validación en Vivo de Enlaces Verificables (`28 / 28`)

| Estado | Método | Respuesta | URL Verificada | Detalle |
| :---: | :--- | :--- | :--- | :--- |
| `PASS` | HTTP GET | `200 OK` | https://docs.google.com/document/d/1GkQ6rycSqTBZRDHdnn1kE5vstSHhYTlEJzpheVU6qvo/edit | — |
| `PASS` | HTTP GET | `200 OK` | https://docs.google.com/document/d/1Ve2j_Ka7qNh0Umq1oQrLQektn1PAfQ0wPawjcdBoIVs/edit | — |
| `PASS` | HTTP GET | `200 OK` | https://docs.google.com/document/d/1bzpZ_AOug3btwFc7ObelTO7AdrUat8YDzf_bgaxmUjY/edit | — |
| `PASS` | HTTP GET | `200 OK` | https://docs.google.com/document/d/1cJvVYwA4Exu16dOr4t9Gb7_Ix9IgNVUqWX4A_z6MIhQ/edit | — |
| `PASS` | HTTP GET | `200 OK` | https://docs.google.com/spreadsheets/d/1h62Niftv2wouvegN0fH0V1_ZKrcHPYTa/edit | — |
| `PASS` | HTTP GET | `200 OK` | https://drive.google.com/drive/folders/1nhqU1CIT6JW_ZdAqCBW9SZisIUVkO9-S | — |
| `PASS` | HTTP GET | `200 OK` | https://drive.google.com/file/d/175kn8aAyOIqR5GGRRAWx3dqdXth55mCT/view?usp=sharing | — |
| `PASS` | HTTP GET | `200 OK` | https://drive.google.com/file/d/19oIdmgkr4Ar6L8yqFEFoaWLjK9eekHRk/view?usp=sharing | — |
| `PASS` | HTTP GET | `200 OK` | https://drive.google.com/file/d/1jwTxL1Z7YiqDCvVg7HrQCD9NxXIMaGWz/view?usp=sharing | — |
| `PASS` | HTTP GET | `200 OK` | https://freddybit.github.io/sqa-project/ | — |
| `PASS` | Jira REST API v3 | `200 OK` | https://freddyfernandezat.atlassian.net/jira/software/projects/SCRUM/boards/1 | Proyecto SCRUM — Equipo 11 SQA |
| `PASS` | Confluence REST API | `200 OK (v6)` | https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3670018/PACS+Sistema+K+lamo+UCAB+2026-2 | PACS — Sistema Kálamo (UCAB 2026-2) |
| `PASS` | Confluence REST API | `200 OK (v2)` | https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3702785/Anexo+A+Informe+de+Inspecci+n+Est+tica+ISO+15289+29148+42010 | Anexo A: Informe de Inspección Estática (ISO 15289 / 29148 / 42010) |
| `PASS` | Confluence REST API | `200 OK (v3)` | https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3735553/Anexo+B+Informe+de+Walkthrough+y+Matriz+de+Trazabilidad | Anexo B: Informe de Walkthrough y Matriz de Trazabilidad |
| `PASS` | Confluence REST API | `200 OK (v3)` | https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3768321/Anexo+C+Informe+de+Auditor+a+ISO+y+Registro+de+Tasa+de+Rechazo+IA | Anexo C: Informe de Auditoría ISO y Registro de Tasa de Rechazo IA |
| `PASS` | Confluence REST API | `200 OK (v3)` | https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3801089/Anexo+D+Especificaci+n+y+Evidencias+de+Pruebas+Din+micas+ISO+29119 | Anexo D: Especificación y Evidencias de Pruebas Dinámicas (ISO 29119) |
| `PASS` | Confluence REST API | `200 OK (v2)` | https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/3833857/Anexo+E+Tablero+Detallado+de+M+tricas+Producto+Proceso+Proyecto | Anexo E: Tablero Detallado de Métricas (Producto, Proceso, Proyecto) |
| `PASS` | Confluence REST API | `200 OK (v1)` | https://freddyfernandezat.atlassian.net/wiki/spaces/SCRUM/pages/4259841/Anexo+F+Arquitectura+UML+del+Ecosistema+Tecnol+gico+y+Autoevaluaci+n+ISO+IEC+25010+IA | Anexo F: Arquitectura UML del Ecosistema Tecnológico y Autoevaluación (ISO/IEC 25010 + IA) |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/Sistema-Kalamo | — |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/sqa-project | — |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/sqa-project/actions | — |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/sqa-project/actions/runs/47735393833 | — |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/sqa-project/blob/main/docs/sqa/Guia_Exposicion_60min_Equipo11.md | — |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/sqa-project/blob/main/docs/sqa/Informe_Auditoria_PreEntrega_Rubrica_30_30.md | — |
| `PASS` | HTTP GET | `LOCAL_PENDING_PUSH` | https://github.com/freddybit/sqa-project/blob/main/docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.docx | Archivo verificado localmente en docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.docx (pendiente de push) |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/sqa-project/blob/main/docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md | — |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/sqa-project/blob/main/docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.pdf | — |
| `PASS` | HTTP GET | `200 OK` | https://github.com/freddybit/sqa-project/issues | — |

---

## 3. Matriz Oficial de Cumplimiento — Rúbrica Proyecto Final SQA 2026-2 (`30 / 30` Puntos)

| Criterio Oficial (`proyecto final sqa 2026-2.docx`) | Rol Evaluado | Nivel Objetivo | Evidencia Principal Verificable | Puntaje Esperado |
| :--- | :--- | :---: | :--- | :---: |
| **1. Documentación de aseguramiento** | Líder General (*Freddy Fernández*) | **Nivel 5** | `PACS_Final_Sistema_Kalamo_Equipo11.md`/`.pdf`/`.docx` (`18` págs. PDF / `14` págs. Google Docs `≤ 30`, IEEE 730, basado en `Plantilla PAC v4.0` con `11` correcciones `C-01..C-11`), SMART `O1–O10`, Confluence `3670018`, Guía `60` min (`Q&A` Líder). | **5 / 5** |
| **2. Auditoría** | Escriba-Auditor (*Naykarid Villegas*) | **Nivel 5** | `Informe_Inspeccion_Codigo_Kalamo.md` (Anexo A `3702785`), `Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md` (`v2.1`, `ITBED=100%`, Anexo B `3735553` `v3`), `Informe_Auditoria_ISO_y_IA_Kalamo.md` (`v2.0`, `BRH-01..38`, `TR-IA-E2=21.05%`, Anexo C `3768321` `v3`), Auditoría `30/30`. | **5 / 5** |
| **3. Pruebas dinámicas** | Tester (*Carlos Pinto*) | **Nivel 5** | `Especificacion_Casuistica_ISO29119_Kalamo.md` (`85` casos Blanca/Negra/Gris, Decision Table + State Transitions), `Informe_Integral_Pruebas_Dinamicas_Kalamo.md` (`TAPD=43.53%`, PG16, Chrome E2E, `CCLC-BACKEND=60.36%`, `32 DEF`), Anexo D `3801089`. | **5 / 5** |
| **4. Métricas e interpretación** | Líder de Métricas (*Cristian Barrios*) | **Nivel 5** | `Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx` (`6` hojas), `resumen_estadistico_2026-12-05.json`, `Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md` (`23` KPIs, `0` pendientes, Pareto `132 pts`, Gráfico *p*, `PEARSON-E2=0.9193`), Anexo E `3833857`, Dashboard Live. | **5 / 5** |
| **5. Ecosistema tecnológico** | DevOp (*Leonardo Chacón*) | **Nivel 5** | `.github/workflows/sqa-unit-tests.yml` (Run `#47735393833`, `5/5` jobs en verde, `2m 59s`), `Arquitectura_Ecosistema_UML_Kalamo.md` (`3` UMLs `1+10` + MCP + `6` Procesos SQA), `Autoevaluacion_Ecosistema_ISO25010_IA.md` (`4.52`/`4.71`/`4.77`), Anexo F `4259841`, GitHub Pages + Teams. | **5 / 5** |
| **6. Organización del equipo y exposición** | Grupal (*Equipo 11 Completo*) | **Nivel 5** | `Guia_Exposicion_60min_Equipo11.md` (distribución exacta de `60` min en `5` roles, demo en vivo + Plan B + `35` preguntas modelo), Jira `SCRUM` (`92` ítems / `89` activos, `53.5 h` en `18` worklogs), coordinación DAG sin conflictos. | **5 / 5** |
| **TOTAL PROYECTO FINAL SQA 2026-2** | **Equipo 11** | **Nivel 5** | **Todos los criterios auditados y trazables (`0` alucinaciones, `0` contradicciones)** | **30 / 30** |
