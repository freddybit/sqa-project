# SQA Project — Ecosistema Agéntico (UCAB 2026-2)

Este repositorio implementa el ecosistema integrado de **Aseguramiento de la Calidad del Software (SQA)** y la ejecución de las fases estática, dinámica, métricas y documentación del **PACS (Plan de Aseguramiento de la Calidad del Software)**, alineado con los estándares **IEEE 730**, **ISO/IEC/IEEE 29148** (SRS), **ISO/IEC/IEEE 42010** (DAS), **ISO/IEC/IEEE 29119** (Pruebas), **ISO/IEC/IEEE 15289** (Documentación) e **ISO/IEC 25010** (Calidad).

## 1. Ecosistema Conectado

* **Código y CI/CD:** GitHub (`sqa-project`) + GitHub Actions (`.github/workflows/teams-notify.yml` y pipelines de QA).
* **Gestión de Defectos y Trazabilidad:** Jira (vía plugin/CLI `twg` de Atlassian).
* **Repositorio de Anexos e Informes:** Confluence (vía plugin/CLI `twg` de Atlassian).
* **Notificaciones:** Microsoft Teams (webhook configurado en GitHub Actions).

---

## 2. Arquitectura Agéntica: 1 Orquestador + 10 Agentes

La operación del proyecto se divide en **1 Orquestador Central** y **10 Agentes especializados** organizados en tres frentes. Cada agente cuenta con una skill dedicada en `.agents/skills/<nombre>/SKILL.md`.

### 0. Orquestador Central
| ID / Skill | Rol | Responsabilidad Principal |
| :--- | :--- | :--- |
| `orquestador-sqa` | **Orquestador Central (Coordinador SQA)** | Controla el plan maestro, gestiona dependencias entre fases (`Estática → Dinámica → Métricas → PACS`), asigna workspaces aislados y consolida entregas. |

### Fase Estática (3 Agentes)
| ID / Skill | Rol | Responsabilidad Principal |
| :--- | :--- | :--- |
| `inspector-codigo` | **Agente Inspector de Código** | Analiza código, Brief, SRS y DAS con herramientas estáticas y tablas de especificaciones (SOLID, complejidad, buenas prácticas). |
| `walkthrough-trazabilidad` | **Agente de Walkthrough & Trazabilidad** | Recorre módulos y artefactos críticos mapeando la trazabilidad `Primer Avance ↔ Hallazgos Estáticos ↔ Casos de Prueba`. |
| `auditor-iso` | **Agente Auditor (ISO 29119 / 15289)** | Audita conformidad de informes con las normas ISO y registra la **tasa de rechazo/corrección humana** sobre lo producido por IA. |

### Fase Dinámica y CI/CD (3 Agentes)
| ID / Skill | Rol | Responsabilidad Principal |
| :--- | :--- | :--- |
| `disenador-casuistica` | **Agente Diseñador de Casuística** | Diseña casos de prueba (caja blanca, negra y gris; ISO 29119) cruzando tablas de especificaciones, características ISO 25010 y hallazgos estáticos. |
| `automatizador-pruebas` | **Agente Automatizador de Pruebas** | Implementa y ejecuta pruebas unitarias, de integración y de sistema sobre el código real, capturando evidencias y fallas. |
| `devops-cicd` | **Agente DevOps & CI/CD** | Configura workflows en GitHub Actions (linters, tests, notificaciones Teams) y mantiene la arquitectura agéntica + MCP y diagramas UML. |

### Ecosistema, Métricas y Documentación (4 Agentes)
| ID / Skill | Rol | Responsabilidad Principal |
| :--- | :--- | :--- |
| `gestor-jira` | **Agente Gestor de Jira** | Crea, clasifica, enlaza y actualiza tickets en Jira por cada hallazgo estático o falla dinámica, manteniendo trazabilidad completa. |
| `agente-metricas` | **Agente de Métricas** | Extrae datos de GitHub, CI/CD y Jira para calcular métricas de producto (ISO 25010), proceso y proyecto con tablas y gráficos. |
| `publicador-confluence` | **Agente Publicador en Confluence** | Estructura y publica en Confluence los anexos verificables (informes completos de inspección, walkthrough, auditoría y ejecución de pruebas). |
| `redactor-pacs` | **Agente Redactor PACS (IEEE 730)** | Ensambla el PACS final (máx. 30 páginas) integrando Primer Avance, resultados, métricas, autoevaluación ISO 25010 y diagramas UML. |

---

## 3. Reglas de Operación y Colaboración

* Las reglas detalladas de coordinación, aislamiento de workspaces y flujo de mensajes entre agentes se encuentran en [orchestration-protocol.md](./.agents/rules/orchestration-protocol.md).
* Los lineamientos de normas ISO/IEEE, trazabilidad obligatoria y registro de revisión humana (tasa de rechazo de IA) se encuentran en [iso-standards-and-traceability.md](./.agents/rules/iso-standards-and-traceability.md).
* Para ejecutar el equipo completo en paralelo con tablero compartido, utiliza `/teamwork` indicando el objetivo de la fase; para flujos secuenciales o lotes específicos, invoca al `orquestador-sqa`.
