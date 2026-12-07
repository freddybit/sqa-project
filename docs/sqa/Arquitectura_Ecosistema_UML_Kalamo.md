# Arquitectura UML del Ecosistema Tecnológico, Agéntico y CI/CD — Sistema Kálamo

---

## 0. Metadatos de Control Documental (ISO/IEC/IEEE 42010:2022 & ISO/IEC/IEEE 15289:2019 §7.6)

| Campo Normativo | Valor Verificado |
| :--- | :--- |
| **Identificador del Documento** | `SQA-ARQ-UML-004` |
| **Título** | Descripción Arquitectónica UML del Ecosistema Tecnológico SQA (Agentes + MCP + CI/CD + 6 Procesos de Gestión) |
| **Versión / Estado** | `v1.0` — **Entregable Oficial DevOp / Anexo F Confluence & Referencia PACS (IEEE 730)** |
| **Fecha de Emisión** | `2026-12-06` |
| **Organización Emisora** | Equipo 11 SQA — UCAB 2026-2 (Proyecto Final de Aseguramiento de la Calidad del Software) |
| **Repositorios Articulados** | • **Ecosistema SQA:** `freddybit/sqa-project` (suites, scripts, workflows, métricas, documentación)<br>• **Sistema Bajo Prueba (SUT):** `freddybit/Sistema-Kalamo` (`commit 39a059c` — intacto, `0` modificaciones) |
| **Estándares Aplicados** | ISO/IEC/IEEE 42010:2022 (Vistas, Puntos de Vista, Stakeholders y Decisiones Arquitectónicas), ISO/IEC/IEEE 15289:2019 (§7.6), IEEE Std 730-2014, ISO/IEC 25010:2023, ISO/IEC 25059:2023 e ISO/IEC 42001:2023 |
| **Tickets Jira Asociados (`SCRUM`)** | `SCRUM-13`, `SCRUM-34`, `SCRUM-35`, `SCRUM-36`, `SCRUM-96` |
| **Autor / Rol Responsable** | **Leonardo Enrique Chacón Agraz** (Rol: **DevOp** \| Apoyo agéntico: `devops-cicd`) |

---

## 1. Propósito, Stakeholders y Decisiones Arquitectónicas (ISO/IEC/IEEE 42010)

Este documento describe la arquitectura tecnológica integral que soporta el proceso de Aseguramiento de la Calidad del Software (SQA) sobre el **Sistema Kálamo**. Su objetivo es evidenciar cómo se articulan:
1. El **ecosistema agéntico** (`orquestador-sqa` + `10` agentes especializados en `.agents/`).
2. Los **servidores y conectores MCP / REST / CLI** (GitHub, Atlassian Jira/Confluence, Google Drive, Microsoft Teams).
3. El **pipeline CI/CD en tiempo real** (GitHub Actions: pruebas unitarias, integración sobre PostgreSQL 16, E2E con Playwright, recálculo automático de métricas, despliegue en GitHub Pages y notificaciones a Microsoft Teams).
4. Los **6 procesos de gestión SQA** exigidos en la rúbrica: *planificación, ejecución, dirección, monitoreo, control y evaluación*.

### Decisiones Arquitectónicas Clave (`ADR-SQA`)

| ID | Decisión Arquitectónica | Justificación Técnica y Normativa | Evidencia en Repositorio |
| :-: | :--- | :--- | :--- |
| **`ADR-01`** | **Desacoplamiento estricto SQA vs. SUT** | Todas las pruebas (`55` PU, `20` PI, `10` PS), agentes y pipelines residen en `freddybit/sqa-project` y clonan `freddybit/Sistema-Kalamo` en sandbox efímero (`./sut` en CI, `/tmp/kalamo-sut-run` en local), garantizando `0` alteraciones productivas. | `.github/workflows/sqa-unit-tests.yml`, `git status` limpio en `Sistema-Kalamo` |
| **`ADR-02`** | **Arquitectura Agéntica `1 + 10` con Puertas Humanas** | Separación de responsabilidades en 3 frentes (`Estática`, `Dinámica/CI-CD`, `Ecosistema/Métricas/PACS`) coordinados por `orquestador-sqa` con validación humana obligatoria (`TR-IA-E1 = 21.21%`, `TR-IA-E2 = 21.05%`) bajo ISO/IEC 25059 y 42001. | `AGENTS.md`, `.agents/skills/*/SKILL.md`, `.agents/rules/*.md` |
| **`ADR-03`** | **Instrumentación JaCoCo vía CLI sin tocar `pom.xml`** | La meta `AF-01` exigía medir `CCLC` en backend; se invoca `org.jacoco:jacoco-maven-plugin:0.8.12:prepare-agent test report` por línea de comandos sobre `./sut` para preservar la integridad del SUT. | `.github/workflows/sqa-unit-tests.yml`, `docs/sqa/evidencias/jacoco_backend_*.csv` |
| **`ADR-04`** | **Fuentes de Verdad Versionadas + Recálculo Automático en CI** | Se eliminaron rutas locales externas (`C:\Users\Asus\Downloads`) versionando `scripts_metricas/datos/` y ejecutando `generate_metrics.py` → `procesar_metricas_sqa.py` → `generar_dashboard_sqa.py` en cada corrida de CI para publicar `GitHub Pages`. | `scripts_metricas/datos/*`, `.github/workflows/sqa-unit-tests.yml` |

---

## 2. Vista 1 — Diagrama UML de Componentes y Despliegue del Ecosistema

Representa las **cuatro capas arquitectónicas** del ecosistema: Gobernanza Humana (`5` roles), Ecosistema Agéntico (`1 + 10` skills y reglas), Pasarela MCP/CLIs y Entorno CI/CD + GitHub Pages.

![Diagrama UML de Componentes y Despliegue](./diagramas/uml_componentes_despliegue_ecosistema.png)

* **Exportación Vectorial HD:** [`docs/sqa/diagramas/uml_componentes_despliegue_ecosistema.svg`](./diagramas/uml_componentes_despliegue_ecosistema.svg)
* **Exportación PNG Alta Resolución:** [`docs/sqa/diagramas/uml_componentes_despliegue_ecosistema.png`](./diagramas/uml_componentes_despliegue_ecosistema.png)

<details>
<summary>Código fuente Mermaid reproducible (Vista de Componentes y Despliegue)</summary>

```mermaid
flowchart TB
    classDef human fill:#EFF6FF,stroke:#1D4ED8,stroke-width:2px,color:#1E3A8A,font-weight:bold
    classDef orch fill:#FEF3C7,stroke:#D97706,stroke-width:2.5px,color:#78350F,font-weight:bold
    classDef agent fill:#ECFDF5,stroke:#059669,stroke-width:1.8px,color:#064E3B
    classDef mcp fill:#F3E8FF,stroke:#7C3AED,stroke-width:2px,color:#4C1D95,font-weight:bold
    classDef cicd fill:#FFF7ED,stroke:#EA580C,stroke-width:1.8px,color:#7C2D12
    classDef ext fill:#F1F5F9,stroke:#475569,stroke-width:1.8px,color:#0F172A

    subgraph CAPA1["CAPA 1 — GOBERNANZA HUMANA (Equipo 11 SQA · 5 Roles · Control Human-in-the-Loop)"]
        direction TB
        subgraph ROLES5["Equipo Humano Responsable"]
            direction LR
            H_LG["«Role» Líder General\nFreddy Fernández\nPlanificación · Dirección · Monitoreo · Control"]:::human
            H_TE["«Role» Analista y Tester\nCarlos Pinto\nCasuística ISO 29119 · 85 Pruebas"]:::human
            H_DO["«Role» DevOp\nLeonardo Chacón\nCI/CD · Pages · MCP · UML · Autoeval."]:::human
            H_LM["«Role» Líder de Métricas\nCristian Barrios\n23 KPIs · Excel · Pareto · Pearson"]:::human
            H_EA["«Role» Escriba y Auditor\nNaykarid Villegas\nAuditoría ISO 29119/15289 · Rechazo IA"]:::human
        end
        GATE_H["«Control Gate» Revisión Humana Obligatoria (TR-IA-E1 = 21.21% | TR-IA-E2 = 21.05%)"]:::orch
        H_LG & H_TE & H_DO & H_LM & H_EA --> GATE_H
    end

    subgraph CAPA2["CAPA 2 — ECOSISTEMA AGÉNTICO SQA (.agents/skills + .agents/rules + .agents/references)"]
        direction TB
        ORCH["«Coordinator Agent» orquestador-sqa\nDAG de Fases · Workspaces Aislados · Handoffs\nReglas: orchestration-protocol.md & iso-standards-and-traceability.md"]:::orch

        subgraph FRENTES["10 Agentes Especializados en 3 Frentes Operativos"]
            direction LR
            subgraph F_EST["Frente 1 — Fase Estática (3 Agentes)"]
                direction TB
                A1["«Agent» inspector-codigo\n22 criterios AF–RE · 29 H-01..29"]:::agent
                A2["«Agent» walkthrough-trazabilidad\n44 celdas WT · Matriz Bidireccional"]:::agent
                A3["«Agent» auditor-iso\nISO 29119/15289/25059 · TR-IA-E2=21.05%"]:::agent
            end
            subgraph F_DIN["Frente 2 — Dinámica y DevOps (3 Agentes)"]
                direction TB
                A4["«Agent» disenador-casuistica\nISO 29119-4 (Blanca / Negra / Gris)"]:::agent
                A5["«Agent» automatizador-pruebas\n55 PU + 20 PI + 10 PS + JaCoCo 60.36%"]:::agent
                A6["«Agent» devops-cicd\nGitHub Actions + Pages + MCP + UML"]:::agent
            end
            subgraph F_ECO["Frente 3 — Ecosistema, Métricas y Docs (4 Agentes)"]
                direction TB
                A7["«Agent» gestor-jira\n92 ítems · 38 enlaces · 53.5 h Worklogs"]:::agent
                A8["«Agent» agente-metricas\n23 KPIs · Excel · JSON · Pareto · Gráfico p"]:::agent
                A9["«Agent» publicador-confluence\nAnexos A–F + Índice PACS 3670018"]:::agent
                A10["«Agent» redactor-pacs\nPACS IEEE 730 (máx. 30 págs.)"]:::agent
            end
        end
        ORCH --> F_EST & F_DIN & F_ECO
    end

    subgraph CAPA3["CAPA 3 — SERVIDORES MCP, CLIs Y PASARELA DE INTEGRACIONES"]
        direction LR
        M_GH["«MCP / CLI» GitHub (gh)\nfreddybit/sqa-project & Sistema-Kalamo"]:::mcp
        M_ATL["«MCP / REST v3 / twg» Atlassian\nJira SCRUM & Confluence Wiki"]:::mcp
        M_GD["«MCP / CLI» Google Drive (gdrive)\nPlantilla PAC v4.0 & Apéndices E1"]:::mcp
        M_TM["«HTTPS Webhook» Microsoft Teams\nAdaptive Cards Automáticas"]:::mcp
    end

    subgraph CAPA4["CAPA 4 — INFRAESTRUCTURA CI/CD Y DESPLIEGUE CONTINUO"]
        direction LR
        subgraph SUT_NODE["«Sandbox» SUT Inmutable (0 cambios prod)"]
            direction TB
            SUT_CODE["freddybit/Sistema-Kalamo\ncommit 39a059c (clonado ./sut)"]:::ext
            PG16[("«Docker Service» PostgreSQL 16\nlocalhost:5432/kalamodb")]:::ext
        end
        subgraph GHA["«Pipeline» GitHub Actions (sqa-unit-tests.yml — 5 Jobs)"]
            direction LR
            J1["Job 1: Backend\n50 PU + 20 PI\nJaCoCo 60.36%"]:::cicd
            J2["Job 2: Frontend\n5 PU Jest\nCov. 20.70%"]:::cicd
            J3["Job 3: System E2E\nSpring :8080 + React :3000\nPlaywright 10 PS"]:::cicd
            J4["Job 4: Métricas\ngenerate_metrics.py\nprocesar + dashboard\nTeams Card"]:::cicd
            J5["Job 5: Deploy Live\nGitHub Pages\nfreddybit.github.io/sqa-project"]:::cicd
            J1 & J2 & J3 --> J4 --> J5
        end
        SUT_NODE --> J1 & J3
    end

    GATE_H -->|"Orquestación Controlada"| ORCH
    F_EST -->|"Criterios y Evidencia E1/E2"| M_GD & M_ATL
    F_DIN -->|"Suites, JaCoCo y Workflows"| M_GH
    F_ECO -->|"Tickets, Worklogs, Anexos"| M_ATL & M_GD
    M_GH --> GHA
    J4 --> M_TM
    J5 -->|"Telemetría en Tiempo Real (23 KPIs · Semáforos)"| TELEM["«Live Feedback» Monitoreo Continuo hacia Capa 1 (Líder General y Líder de Métricas)"]:::human
```

</details>

---

## 3. Vista 2 — Diagrama UML de Secuencia (Flujo End-to-End, Gates IA y CI/CD)

Muestra la interacción cronológica exacta (`21` pasos) desde la planificación del ciclo SQA y la revisión humana de propuestas de IA en Fases Estática y Dinámica hasta la ejecución paralela en GitHub Actions, recálculo de `entregables_metricas/`, despliegue en GitHub Pages, notificación a Teams y publicación en Confluence.

![Diagrama UML de Secuencia End-to-End](./diagramas/uml_secuencia_flujo_sqa_cicd.png)

* **Exportación Vectorial HD:** [`docs/sqa/diagramas/uml_secuencia_flujo_sqa_cicd.svg`](./diagramas/uml_secuencia_flujo_sqa_cicd.svg)
* **Exportación PNG Alta Resolución:** [`docs/sqa/diagramas/uml_secuencia_flujo_sqa_cicd.png`](./diagramas/uml_secuencia_flujo_sqa_cicd.png)

---

## 4. Vista 3 — Diagrama UML de Mapeo de los 6 Procesos de Gestión SQA

Visualiza cómo el ecosistema tecnológico no opera como un conjunto de herramientas aisladas, sino como un soporte estructurado a los **6 procesos de gestión SQA** exigidos en la rúbrica (`proyecto final sqa 2026-2.docx` §7 y §13).

![Diagrama UML de Mapeo de los 6 Procesos SQA](./diagramas/uml_procesos_gestion_sqa.png)

* **Exportación Vectorial HD:** [`docs/sqa/diagramas/uml_procesos_gestion_sqa.svg`](./diagramas/uml_procesos_gestion_sqa.svg)
* **Exportación PNG Alta Resolución:** [`docs/sqa/diagramas/uml_procesos_gestion_sqa.png`](./diagramas/uml_procesos_gestion_sqa.png)

---

## 5. Catálogo Detallado del Ecosistema Agéntico (`1 + 10`) y Protocolo MCP

### 5.1 Orquestador y 10 Agentes Especializados (`.agents/skills/`)

| Frente | ID / Skill | Rol Humano Asociado | Modo Workspace (`orchestration-protocol.md`) | Entradas y Herramientas | Entregables Verificables Producidos |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **0. Coordinación** | `orquestador-sqa` | Líder General | `inherit` | `AGENTS.md`, `.agents/rules/*.md` | DAG de fases, asignación de dependencias y handoffs |
| **1. Estática** | `inspector-codigo` | Escriba-Auditor + Inspectores | `inherit` (solo lectura SUT) | Brief, ERS, DAS, `Sistema-Kalamo` | `Informe_Inspeccion_Codigo_Kalamo.md` (`22` criterios, `29` H-xx) |
| **1. Estática** | `walkthrough-trazabilidad` | Escriba-Auditor + Tester | `inherit` | `Walkthrough.pdf`, tickets Jira | `Matriz_Trazabilidad_Estatica_Dinamica_Kalamo.md` (`100%`) |
| **1. Estática** | `auditor-iso` | Escriba y Auditor | `inherit` | Informes SQA, bitácora IA | `Informe_Auditoria_ISO_y_IA_Kalamo.md` (`TR-IA-E2 = 21.05%`) |
| **2. Dinámica** | `disenador-casuistica` | Analista y Tester | `share` / `branch` | Criterios `AF..RE`, ISO 29119-4 | `Especificacion_Casuistica_ISO29119_Kalamo.md` (`85` casos) |
| **2. Dinámica** | `automatizador-pruebas` | Analista y Tester | `share` / `branch` | JUnit 5, Jest, Playwright, JaCoCo | `55` PU + `20` PI + `10` PS + CSVs JaCoCo + `Informe_Integral...md` |
| **2. Dinámica** | `devops-cicd` | DevOp | `share` / `branch` | GitHub Actions, MCP, Chrome/Mermaid | `sqa-unit-tests.yml`, `teams-notify.yml`, UML PNG/SVG, Autoevaluación |
| **3. Ecosistema** | `gestor-jira` | Líder General | `inherit` (API Jira) | REST API v3 / `twg` (`SCRUM`) | `92` ítems totales (`89` activos), `43` enlaces `Relates` criterios↔defectos (`89` totales), `53.5 h` Worklogs |
| **3. Ecosistema** | `agente-metricas` | Líder de Métricas | `inherit` | `sqa-metrics-summary`, CSVs, Jira, JaCoCo | `23` KPIs, Excel Maestro, JSON, `5` PNGs, Dashboard HTML, Informe |
| **3. Ecosistema** | `publicador-confluence` | Escriba-Auditor + DevOp | `inherit` (API Confluence) | REST API Confluence / `twg` | `PACS (3670018)` + Anexos `A–F` con adjuntos PNG verificados |
| **3. Ecosistema** | `redactor-pacs` | Líder General | `share` / `branch` | Anexos Confluence, Métricas, UML | PACS Final IEEE 730 (`docs/sqa/PACS_Final_Sistema_Kalamo_Equipo11.md` / `.pdf`, `≤ 30` páginas) |

### 5.2 Conectores MCP, REST APIs, CLIs y Seguridad de Credenciales

| Integración / Conector | Protocolo / CLI | Destino Real Conectado | Operaciones Automatizadas | Controles de Seguridad |
| :--- | :--- | :--- | :--- | :--- |
| **GitHub** | MCP GitHub + `gh` CLI | `freddybit/sqa-project` & `freddybit/Sistema-Kalamo` | Lectura inmutable del SUT, issues `#4–#36`, PRs, GitHub Actions, GitHub Pages | `GITHUB_TOKEN` con permisos mínimos (`contents:read`, `pages:write`, `id-token:write`) y `secrets.SUT_TOKEN` |
| **Atlassian Jira & Confluence** | MCP Atlassian / `twg` / REST v3 | `freddyfernandezat.atlassian.net` (`SCRUM`, `3670018`) | Sincronización de `92` ítems (`89` activos), `43` enlaces `Relates` criterios↔defectos (`89` totales), `18` worklogs (`53.5 h`), publicación y adjuntos de Anexos `A–F` | Autenticación vía variable de entorno `$ATLASSIAN_API_TOKEN` nunca versionada ni impresa |
| **Google Drive** | MCP Drive / `gdrive` CLI | Carpeta SQA `1nhqU1CIT6JW_ZdAqCBW9SZisIUVkO9-S` | Consulta de `Plantilla PAC v4.0`, Apéndices `1–3`, `proyecto final sqa 2026-2.docx` | Acceso solo lectura (`gdrive readonly`) para preservar línea base E1 |
| **Microsoft Teams** | Webhook HTTPS (Adaptive Card 1.4) | Canal oficial Equipo 11 SQA | Notificación automática en cada corrida de CI con KPIs calculados y enlace al Dashboard en vivo | URL almacenada exclusivamente en `secrets.TEAMS_WEBHOOK_URL` |

---

## 6. Arquitectura del Pipeline CI/CD en Tiempo Real (`.github/workflows/sqa-unit-tests.yml`)

El pipeline automatiza la ejecución integral en cada `push`, `pull_request` o `workflow_dispatch` (última corrida integral verificada: **Run `#47735393833`**, `2m 59s`, `5/5` jobs en verde):

1. **`backend-unit-integration`:** Levanta servicio Docker `postgres:16-alpine` (`kalamodb`), clona `Sistema-Kalamo` en `./sut`, inyecta los `14` archivos de prueba Java (`service`, `validation`, `controller`, `integration`), ejecuta las `50` pruebas unitarias + `20` de integración con `jacoco-maven-plugin:0.8.12` vía CLI y sube Surefire XMLs y CSVs JaCoCo.
2. **`frontend-unit`:** Clona `./sut`, inyecta `confiabilidad.test.js`, ejecuta `npm ci` y Jest `--coverage` (`5` PU + cobertura React) y sube `sqa-frontend-coverage`.
3. **`system-e2e`:** Levanta `postgres:16-alpine`, compila y arranca Spring Boot (`:8080`) + build de producción React (`:3000`, `CI=false`), ejecuta las `10` pruebas E2E (`PS-01..PS-10`) con Playwright + Chrome headless y sube `e2e-results.json`.
4. **`metrics-and-publish`:** Descarga los artefactos de los 3 jobs paralelos, ejecuta `scripts/sqa/generate_metrics.py` (Step Summary en GitHub), recalcula `entregables_metricas/` ejecutando `procesar_metricas_sqa.py` + `generar_dashboard_sqa.py`, empaqueta `_site/` (Dashboard HTML + PNGs + Excel + JSON + Diagramas UML) y envía la **Adaptive Card con KPIs reales** a Microsoft Teams.
5. **`deploy-pages`:** Despliega `_site/` en **GitHub Pages** (`https://freddybit.github.io/sqa-project/`) mediante `actions/deploy-pages@v4`, habilitando monitoreo continuo en línea para el Líder General y el Líder de Métricas.

---

## 7. Matriz de Articulación con los 6 Procesos de Gestión SQA (Rúbrica §7 y §13)

| Proceso de Gestión SQA | Rol Responsable (Rúbrica) | Agentes & Conectores Articulados | Mecanismo Operativo en el Ecosistema | Evidencia Verificable |
| :--- | :--- | :--- | :--- | :--- |
| **1. Planificación** | **Líder General** (*Freddy Fernández*) | `orquestador-sqa`, `disenador-casuistica`, `gdrive`, Jira `SCRUM` | Definición de objetivos SMART de Confiabilidad, alcance `85` pruebas ISO 29119 y sprint `Fase dinamica`. | `PACS_Final_Sistema_Kalamo_Equipo11.md`, `Especificacion_Casuistica_ISO29119_Kalamo.md`, `SCRUM-8..42` |
| **2. Ejecución** | **Todos los 5 Roles** (*Equipo 11*) | `inspector-codigo`, `walkthrough-trazabilidad`, `automatizador-pruebas`, `devops-cicd`, `publicador-confluence`, `redactor-pacs` | Aplicación paralela de inspección/walkthrough, ejecución de `85` pruebas en 3 ambientes + JaCoCo, publicación en Confluence. | `Informe_Inspeccion_Codigo_Kalamo.md`, `Informe_Integral_Pruebas_Dinamicas_Kalamo.md`, Anexos `A–F` |
| **3. Dirección** | **Líder General** (*Freddy Fernández*) | `orquestador-sqa`, `gestor-jira`, `redactor-pacs` | Coordinación DAG de fases, aislamiento de workspaces (`share`/`branch`), distribución de `89` tickets activos (`92` totales) y `53.5 h` entre 5 roles. | `.agents/rules/orchestration-protocol.md`, `estado_linea_base_final.md` |
| **4. Monitoreo** | **Líder General** + **Líder de Métricas** (*Cristian Barrios*) | `agente-metricas`, `devops-cicd`, GitHub Pages, Microsoft Teams | Recálculo automático en CI/CD de los `23` KPIs, publicación en vivo en GitHub Pages, Pareto, Gráfico $p$, `PEARSON-E2 = 0.9193` y alertas Teams. | `https://freddybit.github.io/sqa-project/`, `Libro_Maestro...xlsx`, `Informe_Estadistico...md` |
| **5. Control** | **Líder General** + **DevOp** (*Leonardo Chacón*) | `devops-cicd`, `gestor-jira`, `auditor-iso`, GitHub Actions | Inmutabilidad verificada del SUT (`0` cambios), cartas de control $p$ (`2σ/3σ`), tag `sin-remediar-linea-base`, saneamiento `DEF-07` (`SCRUM-49`), gates CI (`#47735393833`). | `.github/workflows/sqa-unit-tests.yml`, `Matriz_Trazabilidad...md` |
| **6. Evaluación** | **Escriba y Auditor** (*Naykarid Villegas*) | `auditor-iso`, `agente-metricas`, `devops-cicd` | Auditoría independiente ISO 29119/15289, control humano IA bajo ISO 25059/42001 (`TR-IA-E2 = 21.05%`), autoevaluación ISO 25010 y plan de mejora. | `Informe_Auditoria_ISO_y_IA_Kalamo.md`, `Autoevaluacion_Ecosistema_ISO25010_IA.md` |

---

### Historial de Cambios
| Versión | Fecha | Responsable | Descripción |
| :---: | :---: | :--- | :--- |
| `1.0` | `2026-12-06` | Leonardo Enrique Chacón Agraz (`devops-cicd`) | Creación de arquitectura UML completa (Componentes/Despliegue, Secuencia, 6 Procesos SQA) con exportaciones PNG/SVG y trazabilidad ISO 42010/15289. |
| `1.1` | `2026-12-06` | Leonardo Enrique Chacón Agraz (`devops-cicd`) | Homologación de inventario Jira (`92` totales / `89` activos, `43` enlaces `Relates` criterios↔defectos) y citación del Run integral `#47735393833`. |
