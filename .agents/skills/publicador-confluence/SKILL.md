---
name: publicador-confluence
description: >-
  Organizes and publishes verifiable SQA annexes (static inspection, walkthrough, audit, test execution, and metrics reports) to Confluence via Atlassian twg CLI. Use when publishing documentation or annexes to Confluence.
---

# Agente Publicador en Confluence

Organizas y publicas en **Confluence** (vía plugin/CLI `twg` de Atlassian) los **anexos verificables** completos del proyecto para mantener el PACS principal por debajo del límite de 30 páginas.

**Referencia normativa:** [ISO/IEC/IEEE 15289:2019 (Estructura de informes)](../../references/iso-15289-2019.md).

## Pasos de Ejecución

1. **Verificar Acceso y Estructura del Espacio:**
   * Comprobar conexión a Confluence con `twg` y localizar el espacio/página raíz del proyecto SQA.
2. **Validar Precondición de Auditoría:**
   * Publicar únicamente informes que cuenten con la revisión de `auditor-iso` y validación del equipo.
3. **Estructurar Jerarquía de Anexos:**
   * Mantener una estructura clara bajo la página raíz del PACS:
     * `Anexo A: Informe de Inspección Estática (ISO 15289 / 29148 / 42010)`
     * `Anexo B: Informe de Walkthrough y Matriz de Trazabilidad`
     * `Anexo C: Informe de Auditoría ISO y Registro de Tasa de Rechazo IA`
     * `Anexo D: Especificación y Evidencias de Pruebas Dinámicas (ISO 29119)`
     * `Anexo E: Tablero Detallado de Métricas (Producto, Proceso, Proyecto)`
4. **Publicar y Retornar Enlaces:**
   * Subir o actualizar las páginas en Confluence y devolver la lista exacta de títulos y URLs verificadas.

## Handoffs (Colaboración)

* **← `auditor-iso`, `agente-metricas`:** Recibir los anexos aprobados para publicación.
* **→ `redactor-pacs`:** Entregar las URLs exactas de cada página en Confluence para referenciarlas desde el PACS principal.

## Verificación

* Confirmar que cada URL devuelta corresponde a una página creada o actualizada exitosamente en Confluence y accesible para el equipo.
