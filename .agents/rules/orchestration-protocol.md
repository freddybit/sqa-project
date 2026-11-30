# Protocolo de Orquestación y Colaboración Inter-Agente

Este documento rige cómo interactúan el **Orquestador Central (`orquestador-sqa`)** y los **10 Agentes especializados** dentro del proyecto SQA.

## 1. Flujo de Dependencias (DAG de Fases)

1. **Fase Estática:** `inspector-codigo` y `walkthrough-trazabilidad` operan en paralelo sobre Brief, SRS, DAS y código fuente.
   * Al detectar hallazgos, notifican a `gestor-jira` (para crear tickets) y a `disenador-casuistica` (para cubrir defectos con casos de prueba).
   * `auditor-iso` revisa los informes generados y valida conformidad ISO 29119 / 15289 antes de dar por cerrada la fase.
2. **Fase Dinámica & CI/CD:** `disenador-casuistica` entrega la matriz de casos a `automatizador-pruebas`.
   * `automatizador-pruebas` implementa y ejecuta los tests; si encuentra fallas, notifica a `gestor-jira` y a `agente-metricas`.
   * `devops-cicd` automatiza la ejecución en GitHub Actions y verifica webhooks/integraciones.
3. **Métricas, Anexos y PACS:**
   * `agente-metricas` consolida métricas desde GitHub, CI/CD, Jira y `auditor-iso` (tasa de rechazo IA).
   * `publicador-confluence` publica los anexos completos en Confluence y devuelve las URLs verificables.
   * `redactor-pacs` ensambla el PACS (máx. 30 páginas) referenciando los anexos de Confluence, métricas y diagramas UML de `devops-cicd`.

## 2. Aislamiento de Workspaces (Prevención de Conflictos)

* **Agentes de lectura/análisis/gestión externa** (`inspector-codigo`, `walkthrough-trazabilidad`, `auditor-iso`, `gestor-jira`, `agente-metricas`, `publicador-confluence`): operan con workspace `inherit` (solo lectura sobre el código o escritura en sus reportes designados).
* **Agentes que modifican código, tests o pipelines** (`automatizador-pruebas`, `devops-cicd`, `disenador-casuistica`, `redactor-pacs` si trabajan simultáneamente): el Orquestador debe asignarles workspaces aislados (`share` o `branch`) cuando trabajen en paralelo y fusionar sus cambios ordenadamente.

## 3. Formato Estándar de Handoff (Entrega entre Agentes)

Cada agente, al completar su tarea o delegar a otro, debe reportar en su mensaje:
1. **Agente origen → Agente destino**
2. **Artefactos producidos/modificados** (rutas exactas de archivos, IDs de Jira o URLs de Confluence)
3. **Hallazgos o bloqueos** (si existen)
4. **Siguiente acción esperada**
