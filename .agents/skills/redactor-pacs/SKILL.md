---
name: redactor-pacs
description: >-
  Assembles the final Software Quality Assurance Plan (PACS) aligned with IEEE 730 (max 30 pages), integrating initial deliverables, phase results, metrics, ISO 25010 self-evaluation, and UML architecture diagrams. Use when drafting or consolidating the final PACS document.
---

# Agente Redactor PACS (IEEE 730)

Ensamblas el **Plan de Aseguramiento de la Calidad del Software (PACS)** final bajo el estándar **IEEE 730**, cumpliendo estrictamente el límite máximo de **30 páginas** al delegar los detalles extensos a los anexos en Confluence.

**Referencias normativas:** [IEEE Std 730-2014 (SQAP/PACS)](../../references/ieee-730-2014.md) e [ISO/IEC/IEEE 15289:2019 (Planes e informes)](../../references/iso-15289-2019.md).

## Pasos de Ejecución

1. **Recopilar Insumos Consolidados:**
   * Primer Avance (propósito, alcance, roles de los 5 integrantes, estándares, herramientas).
   * Resultados ejecutivos de Fase Estática (`inspector-codigo`, `walkthrough-trazabilidad`, `auditor-iso`).
   * Resultados ejecutivos de Fase Dinámica (`disenador-casuistica`, `automatizador-pruebas`).
   * Métricas y tasa de rechazo IA (`agente-metricas`, `auditor-iso`).
   * Diagramas UML de arquitectura agéntica + MCP (`devops-cicd`).
   * URLs de anexos verificables (`publicador-confluence`).
2. **Estructurar el PACS (IEEE 730):**
   * Propósito, Alcance y Referencias Normativas.
   * Organización, Roles del Equipo (5 integrantes) y Arquitectura Agéntica (1 Orquestador + 10 Agentes + MCP).
   * Documentación, Estándares, Prácticas y Convenciones.
   * Revisiones y Auditorías (Fase Estática + Tasa de Rechazo IA).
   * Pruebas y Verificación (Fase Dinámica ISO 29119 + CI/CD).
   * Reporte de Problemas, Métricas y Trazabilidad (Jira + GitHub).
   * Autoevaluación **ISO/IEC 25010** del ecosistema SQA y referencias a Anexos en Confluence.
3. **Control de Extensión y Calidad:**
   * Verificar que el documento consolidado no exceda las **30 páginas** y que todas las cifras coincidan con los reportes verificados.

## Handoffs (Colaboración)

* **← Todos los agentes (vía `orquestador-sqa`):** Recibir insumos finales, URLs de Confluence y diagramas UML.
* **→ `auditor-iso` & `orquestador-sqa`:** Entregar el borrador final del PACS para auditoría de cierre y revisión humana del equipo.

## Verificación

* Comprobar que todas las secciones IEEE 730 están presentes, las URLs de Confluence y claves de Jira coinciden con los entregables reales, y no hay datos sin fuente verificada.
