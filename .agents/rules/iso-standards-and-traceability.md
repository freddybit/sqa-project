# Estándares ISO/IEEE, Trazabilidad y Auditoría de IA

## 1. Marco Normativo Obligatorio

* **IEEE 730:** Estructura y contenido del Plan de Aseguramiento de la Calidad del Software (PACS), límite estricto de **30 páginas** en el documento principal; los informes extensos van como anexos en Confluence.
* **ISO/IEC/IEEE 29148:** Validación de requisitos (SRS): completitud, consistencia, no ambigüedad, verificabilidad y trazabilidad.
* **ISO/IEC/IEEE 42010:** Validación de arquitectura (DAS): vistas, puntos de vista, stakeholders y decisiones arquitectónicas.
* **ISO/IEC/IEEE 29119:** Diseño y documentación de pruebas (técnicas de caja blanca, negra y gris) e informes de ejecución/defectos.
* **ISO/IEC/IEEE 15289:** Estructura de productos de información del ciclo de vida (informes de inspección, walkthrough y auditoría).
* **ISO/IEC 25010:** Evaluación enfocada en las **1 o 2 características de calidad** seleccionadas para el sistema bajo prueba, más la autoevaluación del propio ecosistema SQA.

## 2. Regla de Trazabilidad Completa

Todo defecto o hallazgo debe mantener trazabilidad bidireccional:
`Requisito/Artefacto (Brief/SRS/DAS/Código) ↔ Hallazgo Estático ↔ Ticket Jira ↔ Caso de Prueba (ISO 29119) ↔ Evidencia en CI/CD / Confluence`

## 3. Revisión Humana y Tasa de Rechazo de IA (Requisito de Auditoría)

* Ningún artefacto generado por IA se considera definitivo sin **validación humana** del equipo (5 integrantes).
* Todo agente que genere análisis, casos de prueba, código o documentos debe registrar sus entregables en un formato auditable para que `auditor-iso` y `agente-metricas` calculen:
  * Artefactos/hallazgos propuestos por IA.
  * Artefactos/hallazgos aceptados, modificados o **rechazados** por el equipo humano (con justificación técnica).
