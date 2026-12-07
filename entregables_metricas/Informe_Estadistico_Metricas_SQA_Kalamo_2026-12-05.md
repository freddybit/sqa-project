# Informe Estadístico Integral de Métricas de Calidad SQA — Sistema Kálamo

---

## 0. Metadatos de Control Documental (ISO/IEC/IEEE 15289:2019 §7.6 y §10.17)

| Campo Normativo | Valor Verificado |
| :--- | :--- |
| **Identificador del Documento** | `SQA-INF-MET-004` |
| **Título** | Informe Estadístico Consolidado de Métricas SQA (Producto, Proceso, Proyecto, JaCoCo, `TR-IA-E2` y `PEARSON-E2`) |
| **Versión / Estado** | `v2.0` — **Actualizado e Integrado (0 KPIs Pendientes) / Anexo E Confluence (`3833857`)** |
| **Línea Temporal de Cortes** | **Corte 1 (Línea Base Unitaria):** `2026-12-05 19:08 -04:00` (`13` Rojo, `6` Verde, `2` Pendientes, `1` N/A)<br>**Corte 2 (Cierre Integral Dinámico + Jira + IA):** `2026-12-06 20:30 -04:00` (`14` Rojo, `8` Verde, `0` Pendientes, `1` N/A) |
| **Sistema Bajo Evaluación (SUT)** | Sistema Kálamo (`freddybit/Sistema-Kalamo`, commit `39a059c` — Spring Boot 3.5.7 / Java 21 + PostgreSQL 16 + React 19.2.0 — **intacto**) |
| **Característica ISO/IEC 25010** | Confiabilidad (*Madurez / Ausencia de fallos*, *Disponibilidad*, *Tolerancia a fallos*, *Recuperabilidad*) |
| **Marco Normativo** | IEEE Std 730-2014, ISO/IEC 25010:2023, ISO/IEC/IEEE 29119-1:2022, ISO/IEC/IEEE 29148:2018, ISO/IEC/IEEE 42010:2022, ISO/IEC/IEEE 12207, ISO/IEC/IEEE 15289:2019, ISO/IEC 25059:2023, ISO/IEC 42001:2023 e IEEE Std 1061 |
| **Fuentes Versionadas Procesadas** | `scripts_metricas/datos/defectos_pruebas_dinamicas.csv` (`32` DEF), `criterios_inspeccion_codigo.csv` (`22` criterios), `worklogs_jira_scrum.json` (`53.5 h`), `jacoco_backend_*.csv`, `e2e/e2e-results.json`, `Informe_Auditoria_ISO_y_IA_Kalamo.md` |
| **Proyecto Jira (`SCRUM`)** | [`Equipo 11 SQA (SCRUM)`](https://freddyfernandezat.atlassian.net/jira/software/projects/SCRUM/boards/1) — `92` ítems totales (`89` activos `SCRUM-8..96` + `3` rechazados `SCRUM-3/4/7`), `18` worklogs (`53.5 h`), `43` enlaces `Relates` criterios↔defectos (`89` enlaces totales) |
| **Dashboard en Vivo (GitHub Pages)** | [https://freddybit.github.io/sqa-project/](https://freddybit.github.io/sqa-project/) |
| **Autor / Rol Responsable** | **Cristian Alejandro Barrios Arnedo** (Rol: **Líder de Métricas** \| Apoyo agéntico: `agente-metricas`) |

> **Trazabilidad Histórica (`AUD-15289-02` Resuelta):** El Corte 1 (`2026-12-05`) mantuvo explícitamente `TR-IA-E2` y `PEARSON-E2` como *Pendiente / En seguimiento* y `CCLC-BACKEND = 0%` por ausencia de datos fuente verificados. En el Corte 2 (`2026-12-06`), tras cerrar la auditoría nominal `BRH-01..38`, registrar `53.5 h` en Worklogs de Jira `SCRUM`, ejecutar las `20` pruebas de integración sobre PostgreSQL 16 + `10` E2E en Chrome real y recolectar cobertura JaCoCo vía CLI, el presente informe consolida los **23 indicadores sin datos faltantes ni estimaciones inventadas**.

---

## 1. Resumen Ejecutivo del Estado de Calidad

> **DICTAMEN DEL SUT: NO CONFORME — ALTO RIESGO DE CONFIABILIDAD** | **MADUREZ DE MEDICIÓN SQA: 100% CERRADA (0 PENDIENTES)**
>
> Sobre el catálogo consolidado de **23 métricas SQA** (`9` de Entrega 1 + `14` de Entrega 2):
> * **Rojo (Incumplimiento crítico del SUT):** **`14` métricas (`60.87%`)** — abarcan las métricas de Producto (`CEE`, `IDDP`, `INAR`, `CTF`, `ICCC-WT`, `ICCC-INS`, `TAPD`, `CCLC`, `CCLC-BACKEND`, `TTFA`, `IDDP-C`) y resolución/densidad (`TERN-E1`, `DENS-NC`, `TERN-G`).
> * **Verde (Meta cumplida / Gobernanza y Proceso SQA):** **`8` métricas (`34.78%`)** — `TR-IA-E1`, `SPI-SQA-E1`, `DRE`, **`TR-IA-E2` (`21.05%`)**, `ITBED` (`100%`), `SPI-SQA-E2` (`1.00`), `ICEP` (`100%` sobre `85` casos) y **`PEARSON-E2` (`r = 0.9193`)**.
> * **Pendiente / En seguimiento:** **`0` métricas (`0.00%`)**.
> * **N/A (Caso borde matemático histórico E1):** **`1` métrica (`4.35%`)** — `PEARSON-E1` (varianza nula $\text{Var}(X)=0$).

### Síntesis Cuantitativa de Entrega 2 (Fase Estática + Dinámica Completa)
* **Inspección de Código (`ICCC-INS`):** `0.00%` (`0/22` criterios conformes; `29` hallazgos verificados `H-01`..`H-29`).
* **Walkthrough de Confiabilidad (`ICCC-WT`):** `2.44%` Pasa puro (`1/41` evaluables), `19.51%` sin falla (`8/41`) y `80.49%` falla (`33/41`).
* **Batería Dinámica Completa (`TAPD` — 85 Casos):** **`43.53%`** (`37` PASS, `46` FAIL, `2` ERROR): Unitarias `45.45%` (`25/55`), Integración PostgreSQL 16 `35.00%` (`7/20`) y Sistema E2E Chrome `50.00%` (`5/10`).
* **Cobertura Real Backend JaCoCo (`CCLC-BACKEND`):** **`60.36%`** (`405/671` líneas; `40.76%` ramas) al ejecutar 70 pruebas BE (`50.37%` con las 50 unitarias solas). Meta `AF-01 >= 70.00%` (**Rojo**).
* **Densidad Ponderada en Código (`IDDP-C`):** **`18.86` pts/módulo** (`132 pts / 7 módulos` sobre `32` defectos `DEF-01..32`; en 8 componentes CSV: `16.50`; línea base unitaria 30 DEF: `17.43`).
* **Gobernanza IA (`TR-IA-E2`):** **`21.05%`** (`8/38` casos propuestos rechazados en `BRH-01..38`, **Verde** en banda `10%–30%`; intervención total `TIH-IA-E2 = 31.58%`).
* **Correlación Esfuerzo vs. Defectos (`PEARSON-E2`):** **$r = 0.9193$** ($p = 0.0272$, **Verde** $\ge 0.70$) sobre `53.5 h` reales registradas en `18` worklogs de Jira `SCRUM`.

---

## 2. Cuadro de Mando Integral de Métricas SQA (23 Indicadores)

### 2.1 Entrega 1 — Línea Base Histórica (Fase Estática Documental)

| ID | Nombre de la Métrica | Tipo | Valor Obtenido | Umbral Verde | Brecha | Semáforo | Interpretación Técnica |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `CEE` | Cobertura de Escenarios de Error | Producto | **40.00% (2/5)** | `>= 90.00%` | `-50.00 pp` | **Rojo** | 60% de HU sin escenarios de error |
| `IDDP` | Densidad de Defectos Ponderada (DAS) | Producto | **2.88 (23/8)** | `<= 0.50` | `+2.38` | **Rojo** | 2 Crít, 4 May, 1 Men en 8 vistas |
| `INAR` | Índice de No Ambigüedad de Requisitos | Producto | **25.00% (1/4)** | `>= 95.00%` | `-70.00 pp` | **Rojo** | 75% de RS ambiguos/inverificables |
| `CTF` | Criterios de Tolerancia a Fallos (DAS) | Producto | **0.00% (0/4)** | `100.00%` | `-100.00 pp` | **Rojo** | 0 de 4 criterios TF conformes en DAS |
| `TERN-E1` | Eficacia en Resolución de NC (E1) | Proceso | **0.00% (0/26)** | `100.00%` | `-100.00 pp` | **Rojo** | 26 NC confirmadas abiertas (7 rechazadas not planned) |
| `TR-IA-E1` | Tasa de Rechazo de Hallazgos (E1) | Proceso | **21.21% (7/33)** | `10% - 30%` | `0.00 pp` | **Verde** | Filtro crítico humano activo en banda óptima |
| `DENS-NC` | Densidad de NC Documental (Global) | Proceso | **0.76 NC/pág.** | `<= 0.50` | `+0.26` | **Rojo** | Brief 0.50 | ERS 2.00 | DAS 0.35 |
| `SPI-SQA-E1` | Desempeño del Cronograma SQA (Iter. 1) | Proyecto | **1.00 (13/13)** | `>= 1.00` | `0.00` | **Verde** | 100% hitos E1 en plazo |
| `PEARSON-E1` | Correlación Esfuerzo vs. NC (Iter. 1) | Proyecto | **No calculable** | `>= 0.70` | `N/A` | **N/A** | Caso borde Var(X)=0 (X=1.5h cte.) |

### 2.2 Entrega 2 — Código, Dinámica Integral (85 Pruebas), JaCoCo, Gobernanza IA y Worklogs Jira

| ID | Nombre de la Métrica | Tipo | Valor Obtenido | Umbral Verde | Brecha | Semáforo | Interpretación Técnica |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `ICCC-WT` | Cumplimiento Confiabilidad Walkthrough | Producto | **2.44% (1/41)** | `>= 85.00%` | `-82.56 pp` | **Rojo** | Sin falla: 19.51% (8/41) | Falla: 80.49% (33/41) |
| `ICCC-INS` | Cumplimiento Inspección de Código | Producto | **0.00% (0/22)** | `>= 85.00%` | `-85.00 pp` | **Rojo** | 0/22 criterios conformes; 29 hallazgos H-01..H-29 |
| `TAPD` | Tasa de Aprobación Global Dinámica (85) | Producto | **43.53% (37/85)** | `>= 95.00%` | `-51.47 pp` | **Rojo** | PU 45.45% (25/55) | PI 35.00% (7/20) | E2E 50.00% (5/10) |
| `CCLC` | Cobertura de Código Frontend (Jest) | Producto | **20.70% (159/768)** | `>= 70.00%` | `-49.30 pp` | **Rojo** | Statements 20.70%, Branches 9.57%, Lines 20.64% |
| `TTFA` | Tasa de Tolerancia a Fallos (Negativos) | Producto | **52.63% (10/19)** | `100.00%` | `-47.37 pp` | **Rojo** | Unitaria 52.63% (10/19) | Capa API/UI 0.00% |
| `IDDP-C` | Densidad Ponderada de Defectos en Código | Producto | **18.86 (132/7)** | `<= 1.00` | `+17.86` | **Rojo** | 32 DEF = 132/7 (18.86); 8 comp: 16.50; base 30 DEF: 17.43 |
| `TERN-G` | Eficacia en Resolución Global (E1+E2) | Proceso | **0.00% (0/91)** | `100.00%` | `-100.00 pp` | **Rojo** | 26 NC + 33 WT + 32 DEF = 91 abiertos (SUT intacto) |
| `DRE` | Eficiencia Remoción Defectos (Pre-Lib.) | Proceso | **100.00% (91/91)** | `>= 85.00%` | `+15.00 pp` | **Verde** | 91 defectos aislados en SQA vs 0 en producción |
| `TR-IA-E2` | Tasa de Rechazo de Salidas IA (Iter. 2) | Proceso | **21.05% (8/38)** | `10% - 30%` | `0.00 pp` | **Verde** | Bitácora BRH-01..38 auditada; TIH-IA = 31.58% (12/38) |
| `ITBED` | Trazabilidad Bidireccional Estática–Dinámica | Proceso | **100.00% (32/32)** | `100.00%` | `0.00 pp` | **Verde** | 100% DEF-01..32 trazados a criterios AF/DI/TF/RE y Jira SCRUM |
| `SPI-SQA-E2` | Desempeño del Cronograma SQA (Iter. 2) | Proyecto | **1.00 (5/5)** | `>= 1.00` | `0.00` | **Verde** | Estática, Dinámica 85 casos, Auditoría, Métricas y DevOp al día |
| `ICEP` | Cobertura Ejecución Plan Pruebas (85) | Proyecto | **100.00% (85/85)** | `100.00%` | `0.00 pp` | **Verde** | 55 PU + 20 PI PostgreSQL + 10 PS Playwright Chrome |
| `PEARSON-E2` | Correlación Esfuerzo vs. Defectos (Iter. 2) | Proyecto | **0.9193 (r)** | `>= 0.70` | `+0.2193` | **Verde** | 53.5 h Jira SCRUM (18 worklogs); p=0.0272; Var(X)=5.3250 |
| `CCLC-BACKEND` | Cobertura de Código Backend (JaCoCo) | Producto | **60.36% (405/671)** | `>= 70.00%` | `-9.64 pp` | **Rojo** | 70 pruebas BE: 60.36% líneas (40.76% ramas); PU solas: 50.37% |

---

## 3. Cobertura Real Backend (JaCoCo `CCLC-BACKEND`) y Resultados Dinámicos (85 Casos)

| Nivel de Prueba | Ejecutadas | PASS | FAIL | ERROR | Tasa Aprobación | Tasa Fallo |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Unitarias (`PU-01`–`PU-55`)** | 55 | 25 | 28 | 2 | **45.45%** | 54.55% |
| **Integración PostgreSQL 16 (`PI-01`–`PI-20`)** | 20 | 7 | 13 | 0 | **35.00%** | 65.00% |
| **Sistema E2E Playwright (`PS-01`–`PS-10`)** | 10 | 5 | 5 | 0 | **50.00%** | 50.00% |
| **TOTAL FASE DINÁMICA** | **85** | **37** | **46** | **2** | **43.53%** | **56.47%** |

### Desglose de Cobertura Backend JaCoCo por Paquete Java (`44` Clases)

| Paquete Java | Clases | Líneas Cubiertas / Total | `CCLC-BACKEND` (%) | Ramas Cubiertas / Total |
| :--- | :---: | :---: | :---: | :---: |
| `org.kalamo.backend` | 1 | 1 / 3 | **33.33%** | 0 / 0 (—) |
| `org.kalamo.backend.config` | 3 | 36 / 66 | **54.55%** | 3 / 6 (50.00%) |
| `org.kalamo.backend.controller` | 7 | 52 / 107 | **48.60%** | 4 / 10 (40.00%) |
| `org.kalamo.backend.entity` | 4 | 65 / 65 | **100.00%** | 0 / 0 (—) |
| `org.kalamo.backend.exception` | 17 | 40 / 74 | **54.05%** | 0 / 0 (—) |
| `org.kalamo.backend.exception.dto` | 4 | 18 / 28 | **64.29%** | 0 / 0 (—) |
| `org.kalamo.backend.service` | 8 | 193 / 328 | **58.84%** | 79 / 195 (40.51%) |
| **TOTAL BACKEND** | **44** | **405 / 671** | **60.36%** | **86 / 211 (40.76%)** |

* **Cobertura Frontend Jest (`CCLC`):** `20.70%` Statements (`159/768`), `9.57%` Branches (`38/397`), `14.13%` Functions (`13/92`), `20.64%` Lines (`154/746`).

---

## 4. Diagnóstico Estadístico (Pareto 80/20, Gráfico $p$, `PEARSON-E2` y `TR-IA-E2`)

### 4.1 Análisis de Pareto (80/20) sobre los 32 Defectos Confirmados (`132` Puntos Ponderados)

| Módulo Oficial (Plan) | Defectos | Puntos Ponderados | % del Riesgo | % Acumulado | Zona Pareto |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Préstamo** | 7 | **35** | 26.52% | **26.52%** | Vital Few (80%) |
| **Libro** | 6 | **22** | 16.67% | **43.18%** | Vital Few (80%) |
| **Seguridad/Dashboard/Advice** | 4 | **20** | 15.15% | **58.33%** | Vital Few (80%) |
| **Usuario** | 5 | **19** | 14.39% | **72.73%** | Vital Few (80%) |
| **Frontend** | 5 | **17** | 12.88% | **85.61%** | Vital Few (80%) |
| **Editorial** | 2 | **10** | 7.58% | **93.18%** | Resto (20%) |
| **Autor** | 3 | **9** | 6.82% | **100.00%** | Resto (20%) |

* **Concentración por criterio (`AF/DI/TF/RE`):** `AF-03` (`36` pts) y `AF-02` (`26` pts) explican el **`46.97%`** del riesgo ponderado total.

### 4.2 Gráfico de Control Estadístico $p$ Consolidado ($N = 85$ pruebas, $D = 48$ fallos, $\bar{p} = 56.47\%$)

| Unidad / Nivel (Muestra $j$) | $n_j$ | $d_j$ | $p_j$ (%) | $\sigma_j$ | $LCI_{3\sigma}$ | $LCS_{3\sigma}$ | $LCS_{2\sigma}$ | Estado Estadístico |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `UsuarioServiceImplTest` | 10 | 2 | **20.00%** | 0.1568 | 9.44% | 100.00% | 87.83% | Alerta (zona 2σ–3σ) |
| `PrestamoServiceImplTest` | 16 | 7 | **43.75%** | 0.1239 | 19.29% | 93.66% | 81.26% | Bajo control estadístico |
| `LibroServiceImplTest` | 10 | 5 | **50.00%** | 0.1568 | 9.44% | 100.00% | 87.83% | Bajo control estadístico |
| `AutorServiceImplTest` | 4 | 2 | **50.00%** | 0.2479 | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `EditorialServiceImplTest` | 2 | 1 | **50.00%** | 0.3506 | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `DtoBeanValidationUnitTest` | 2 | 2 | **100.00%** | 0.3506 | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `Controladores/Advice (@WebMvcTest)` | 6 | 6 | **100.00%** | 0.2024 | 0.00% | 100.00% | 96.95% | Alerta (zona 2σ–3σ) |
| `Frontend React (Jest)` | 5 | 5 | **100.00%** | 0.2217 | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `Integración (PI-01..20)` | 20 | 13 | **65.00%** | 0.1109 | 23.21% | 89.73% | 78.64% | Bajo control estadístico |
| `Sistema E2E (PS-01..10)` | 10 | 5 | **50.00%** | 0.1568 | 9.44% | 100.00% | 87.83% | Bajo control estadístico |

### 4.3 Cálculo Real de Correlación Esfuerzo vs. Defectos (`PEARSON-E2`)

| Rol del Equipo SQA | Integrante | Tickets con Worklog | Horas Reales ($X$) | Defectos PU ($Y$) | Defectos Totales (`+DEF-31/32`) |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Líder General** | Freddy Alejandro Fernández Tovar | `SCRUM-8`, `SCRUM-16`, `SCRUM-17`, `SCRUM-21` | **8.5 h** | 5 | 5 |
| **Analista de Pruebas y Tester** | Carlos Enrique Pinto Abreu | `SCRUM-11`, `SCRUM-12`, `SCRUM-31`, `SCRUM-32` | **14.5 h** | 11 | 12 |
| **DevOp** | Leonardo Enrique Chacón Agraz | `SCRUM-13`, `SCRUM-34`, `SCRUM-35` | **10.0 h** | 5 | 6 |
| **Líder de Métricas** | Cristian Alejandro Barrios Arnedo | `SCRUM-14`, `SCRUM-37`, `SCRUM-38` | **11.0 h** | 5 | 5 |
| **Escriba y Auditor** | Naykarid Villegas | `SCRUM-9`, `SCRUM-10`, `SCRUM-24`, `SCRUM-26` | **9.5 h** | 4 | 4 |
| **Total / Estadísticos** | **5 Roles** | **18 Worklogs Jira `SCRUM`** | **`53.5 h`** (Media `10.70 h`, $\text{Var}(X)=5.3250$) | **30 DEF** | **32 DEF** |

* **Resultado Oficial `PEARSON-E2` ($X$ vs. `DEF-01..30`):** **$r = 0.9193$** ($p = 0.0272 < 0.05$, Spearman $\rho = 0.6708$) → **Verde** (`>= 0.70`).
* **Sensibilidad incluyendo `DEF-31` y `DEF-32` ($Y_{\text{total}}$):** **$r = 0.9148$** ($p = 0.0295$), confirmando la robustez de la correlación positiva entre esfuerzo invertido y defectos descubiertos.
* **Contraste metodológico vs. Iteración 1 (`PEARSON-E1`):** En E1 el esfuerzo reportado fue constante ($1.5\text{ h}$, $\text{Var}(X)=0$), imposibilitando el cálculo. La exigencia de worklogs reales por tarea en Jira `SCRUM` resolvió completamente la brecha.

### 4.4 Gobernanza y Control Humano de IA (`TR-IA-E2`)

* **Fuente auditada:** [`docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md`](../docs/sqa/Informe_Auditoria_ISO_y_IA_Kalamo.md) (Tabla nominal `BRH-01`..`BRH-38`).
* **Cálculo exacto:** $\text{TR-IA-E2} = \frac{8}{38} \times 100 = \mathbf{21.05\%}$ (**Verde**, dentro de banda óptima `10%–30%`), con `26` aceptados sin cambios (`68.42%`), `4` modificados (`PI-12, PI-20, PS-02, PS-07`) y `8` rechazados (`CP-RECH-01..08`) para una **Tasa de Intervención Humana Total** `TIH-IA-E2 = 31.58%` (`12/38`).

---

## 5. Estado de Sincronización en Jira (`SCRUM`) y Automatización en Tiempo Real

* **Inventario Jira `SCRUM` verificado en vivo:** `92` ítems totales (`89` activos `SCRUM-8..96` + `3` plantilla `SCRUM-3/4/7` cerrados como `Rechazado`), **`54` defectos/criterios tipo `Error`** (`DEF-01..30` en `SCRUM-43..72`, `AF-01..RE-04` en `SCRUM-73..94`, `DEF-31` en `SCRUM-95`, `DEF-32` en `SCRUM-96`), `43` enlaces `Relates` criterios↔defectos (`89` enlaces totales), `5` responsables balanceados y `53.5 h` registradas.
* **Automatización CI/CD:** El pipeline `.github/workflows/sqa-unit-tests.yml` ejecuta las 85 pruebas (`PU + PI + PS`), recalcula automáticamente `entregables_metricas/`, despliega este Dashboard en GitHub Pages y notifica vía Adaptive Card a Microsoft Teams.

### Historial de Cambios
| Versión | Fecha | Responsable | Descripción |
| :---: | :---: | :--- | :--- |
| `1.0` | `2026-12-05` | Cristian Barrios (`agente-metricas`) | Corte inicial de línea base unitaria (`22` KPIs; `TR-IA-E2` y `PEARSON-E2` en Pendiente). |
| `2.0` | `2026-12-06` | Cristian Barrios (`agente-metricas`) + Leonardo Chacón (`devops-cicd`) | Recálculo integral post-Integración/E2E (`85` pruebas, `32` DEF), cobertura JaCoCo `CCLC-BACKEND = 60.36%`, cierre de `TR-IA-E2 = 21.05%` y `PEARSON-E2 = 0.9193`, y publicación en tiempo real vía GitHub Pages. |
