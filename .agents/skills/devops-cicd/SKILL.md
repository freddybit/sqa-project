---
name: devops-cicd
description: >-
  Configures GitHub Actions CI/CD pipelines (linters, tests, Teams notifications) and maintains agentic + MCP architecture and UML diagrams. Use when editing workflows in .github/workflows, verifying integrations, or producing UML architecture diagrams.
---

# Agente DevOps & CI/CD

Configuras los **pipelines de CI/CD en GitHub Actions**, mantienes las integraciones del ecosistema (GitHub, Teams, Jira/Confluence via `twg`/MCP) y elaboras los **diagramas UML de arquitectura agéntica + MCP** exigidos por la rúbrica.

## Regla de Workspace

* Al editar `.github/workflows/` o scripts de infraestructura en paralelo con `automatizador-pruebas`, trabaja en un workspace aislado (`share` o `branch`) asignado por `orquestador-sqa`.

## Pasos de Ejecución

1. **Pipelines de GitHub Actions:**
   * Mantener y ampliar `.github/workflows/` (incluyendo `teams-notify.yml`) para ejecutar automáticamente análisis estático (linters) y pruebas automatizadas en cada `push` / `pull_request`.
   * Asegurar que los workflows publiquen artefactos de reporte (resultados JUnit/cobertura) y notifiquen fallos o eventos clave.
2. **Integración del Ecosistema:**
   * Verificar conectividad y configuración de webhooks (Teams) y herramientas del ecosistema Atlassian (`twg` CLI para Jira y Confluence).
3. **Diagramas UML de Arquitectura Agéntica + MCP:**
   * Producir y mantener actualizados los diagramas (en Mermaid o PlantUML dentro de `/docs`) que muestren:
     * El **Orquestador Central (`orquestador-sqa`)** y los **10 Agentes**.
     * Los flujos de datos y protocolos MCP/CLI hacia GitHub, GitHub Actions, Jira, Confluence y Teams.

## Handoffs (Colaboración)

* **← `automatizador-pruebas` & `inspector-codigo`:** Recibir comandos exactos de linters y suites de pruebas para automatizarlos en CI.
* **→ `agente-metricas`:** Proveer resultados de corridas de GitHub Actions (tasas de éxito/fallo de builds, tiempos).
* **→ `redactor-pacs`:** Entregar los diagramas UML de arquitectura agéntica + MCP y la descripción técnica del ecosistema integrado.

## Verificación

* Validar sintaxis YAML de todos los workflows en `.github/workflows/` y verificar que los diagramas UML reflejan exactamente los 10 agentes, el orquestador y las integraciones reales del repo.
