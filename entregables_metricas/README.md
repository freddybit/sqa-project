# Cuadro de Mando de Métricas SQA — Sistema Kálamo (ISO/IEC 25010)

> **Última actualización:** `2026-12-06 20:30 -04:00` (Línea base unitaria histórica: `2026-12-05 19:08 -04:00`) | **Veredicto SUT:** **NO CONFORME (Alto Riesgo de Confiabilidad)** | **Dashboard en vivo (GitHub Pages):** [freddybit.github.io/sqa-project](https://freddybit.github.io/sqa-project/)

## Entregables Auditables en esta Carpeta

| Archivo / Recurso | Descripción |
| :--- | :--- |
| **Dashboard en Vivo** ([GitHub Pages](https://freddybit.github.io/sqa-project/)) | Despliegue continuo automático tras cada ejecución del pipeline CI/CD |
| [`dashboard_metricas.html`](./dashboard_metricas.html) | Dashboard interactivo autocontenido (23 KPIs sin pendientes, 85 pruebas, JaCoCo, Pareto, Gráfico $p$, `PEARSON-E2`, `TR-IA-E2`) |
| [`Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx`](./Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx) | Libro Excel maestro con 6 hojas vinculadas por fórmulas dinámicas, semáforos condicionales y gráficos incrustados |
| [`Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md`](./Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md) | Informe estadístico formal (ISO/IEC/IEEE 15289 / IEEE 730 / ISO 25010 / IEEE 1061) con evolución cronológica completa |
| [`resumen_estadistico_2026-12-05.json`](./resumen_estadistico_2026-12-05.json) | Salida numérica reproducible generada por `scripts_metricas/procesar_metricas_sqa.py` |

---

## 1. Semáforo Consolidado de KPIs SQA (23 Indicadores — 0 Pendientes)

![Semáforo de KPIs SQA](./graficos/semaforo_kpis_2026-12-05.png)

| Entrega | ID | Indicador | Valor Real | Umbral Verde | Brecha | Semáforo |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: |
| Entrega 1 | `CEE` | Cobertura de Escenarios de Error | **40.00% (2/5)** | `>= 90.00%` | `-50.00 pp` | **Rojo** |
| Entrega 1 | `IDDP` | Densidad de Defectos Ponderada (DAS) | **2.88 (23/8)** | `<= 0.50` | `+2.38` | **Rojo** |
| Entrega 1 | `INAR` | Índice de No Ambigüedad de Requisitos | **25.00% (1/4)** | `>= 95.00%` | `-70.00 pp` | **Rojo** |
| Entrega 1 | `CTF` | Criterios de Tolerancia a Fallos (DAS) | **0.00% (0/4)** | `100.00%` | `-100.00 pp` | **Rojo** |
| Entrega 1 | `TERN-E1` | Eficacia en Resolución de NC (E1) | **0.00% (0/26)** | `100.00%` | `-100.00 pp` | **Rojo** |
| Entrega 1 | `TR-IA-E1` | Tasa de Rechazo de Hallazgos (E1) | **21.21% (7/33)** | `10% - 30%` | `0.00 pp` | **Verde** |
| Entrega 1 | `DENS-NC` | Densidad de NC Documental (Global) | **0.76 NC/pág.** | `<= 0.50` | `+0.26` | **Rojo** |
| Entrega 1 | `SPI-SQA-E1` | Desempeño del Cronograma SQA (Iter. 1) | **1.00 (13/13)** | `>= 1.00` | `0.00` | **Verde** |
| Entrega 1 | `PEARSON-E1` | Correlación Esfuerzo vs. NC (Iter. 1) | **No calculable** | `>= 0.70` | `N/A` | **N/A** |
| Entrega 2 | `ICCC-WT` | Cumplimiento Confiabilidad Walkthrough | **2.44% (1/41)** | `>= 85.00%` | `-82.56 pp` | **Rojo** |
| Entrega 2 | `ICCC-INS` | Cumplimiento Inspección de Código | **0.00% (0/22)** | `>= 85.00%` | `-85.00 pp` | **Rojo** |
| Entrega 2 | `TAPD` | Tasa de Aprobación Global Dinámica (85) | **43.53% (37/85)** | `>= 95.00%` | `-51.47 pp` | **Rojo** |
| Entrega 2 | `CCLC` | Cobertura de Código Frontend (Jest) | **20.70% (159/768)** | `>= 70.00%` | `-49.30 pp` | **Rojo** |
| Entrega 2 | `TTFA` | Tasa de Tolerancia a Fallos (Negativos) | **52.63% (10/19)** | `100.00%` | `-47.37 pp` | **Rojo** |
| Entrega 2 | `IDDP-C` | Densidad Ponderada de Defectos en Código | **18.86 (132/7)** | `<= 1.00` | `+17.86` | **Rojo** |
| Entrega 2 | `TERN-G` | Eficacia en Resolución Global (E1+E2) | **0.00% (0/91)** | `100.00%` | `-100.00 pp` | **Rojo** |
| Entrega 2 | `DRE` | Eficiencia Remoción Defectos (Pre-Lib.) | **100.00% (91/91)** | `>= 85.00%` | `+15.00 pp` | **Verde** |
| Entrega 2 | `TR-IA-E2` | Tasa de Rechazo de Salidas IA (Iter. 2) | **21.05% (8/38)** | `10% - 30%` | `0.00 pp` | **Verde** |
| Entrega 2 | `ITBED` | Trazabilidad Bidireccional Estática–Dinámica | **100.00% (32/32)** | `100.00%` | `0.00 pp` | **Verde** |
| Entrega 2 | `SPI-SQA-E2` | Desempeño del Cronograma SQA (Iter. 2) | **1.00 (5/5)** | `>= 1.00` | `0.00` | **Verde** |
| Entrega 2 | `ICEP` | Cobertura Ejecución Plan Pruebas (85) | **100.00% (85/85)** | `100.00%` | `0.00 pp` | **Verde** |
| Entrega 2 | `PEARSON-E2` | Correlación Esfuerzo vs. Defectos (Iter. 2) | **0.9193 (r)** | `>= 0.70` | `+0.2193` | **Verde** |
| Entrega 2 | `CCLC-BACKEND` | Cobertura de Código Backend (JaCoCo) | **60.36% (405/671)** | `>= 70.00%` | `-9.64 pp` | **Rojo** |

---

## 2. Consolidado de Fase Dinámica (85 Pruebas) y Cobertura JaCoCo / Jest

- **Pruebas Unitarias (`PU-01`..`PU-55`):** `25/55` PASS (**`45.45%`**), `28` FAIL, `2` ERROR (`30` defectos `DEF-01..30`).
- **Pruebas de Integración PostgreSQL 16 (`PI-01`..`PI-20`):** `7/20` PASS (**`35.00%`**), `13` FAIL.
- **Pruebas de Sistema E2E Playwright (`PS-01`..`PS-10`):** `5/10` PASS (**`50.00%`**), `5` FAIL.
- **Total Fase Dinámica (`TAPD`):** `37/85` PASS (**`43.53%`**) — **`32` defectos reales confirmados** (`DEF-01`..`DEF-32`, trazados a `SCRUM-43..72, 95, 96`).
- **Cobertura Backend JaCoCo (`CCLC-BACKEND`):** **`60.36%`** (`405/671` líneas; `40.76%` ramas) con 70 pruebas BE (`50.37%` solo unitarias).
- **Cobertura Frontend Jest (`CCLC`):** **`20.70%`** Statements (`159/768`), `9.57%` Branches.

---

## 3. Análisis de Pareto (80/20) — 32 Defectos (`132` pts Ponderados)

![Análisis de Pareto 80/20](./graficos/pareto_modulos_2026-12-05.png)

| Módulo Oficial (7) | Defectos | Puntos Ponderados (`5C+3M+1m`) | % del Riesgo | % Acumulado | Zona Pareto |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Préstamo** | 7 | **35** | 26.52% | **26.52%** | Vital Few (80%) |
| **Libro** | 6 | **22** | 16.67% | **43.18%** | Vital Few (80%) |
| **Seguridad/Dashboard/Advice** | 4 | **20** | 15.15% | **58.33%** | Vital Few (80%) |
| **Usuario** | 5 | **19** | 14.39% | **72.73%** | Vital Few (80%) |
| **Frontend** | 5 | **17** | 12.88% | **85.61%** | Vital Few (80%) |
| **Editorial** | 2 | **10** | 7.58% | **93.18%** | Resto (20%) |
| **Autor** | 3 | **9** | 6.82% | **100.00%** | Resto (20%) |

---

## 4. Gráfico de Control Estadístico $p$ Consolidado ($N = 85$ pruebas, $\bar{p} = 56.47\%$)

![Gráfico de Control p](./graficos/grafico_p_confiabilidad_2026-12-05.png)

| Unidad / Nivel | $n_j$ | $d_j$ | $p_j$ (%) | $LCI_{3\sigma}$ | $LCS_{3\sigma}$ | $LCS_{2\sigma}$ | Estado Estadístico |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `UsuarioServiceImplTest` | 10 | 2 | **20.00%** | 9.44% | 100.00% | 87.83% | Alerta (zona 2σ–3σ) |
| `PrestamoServiceImplTest` | 16 | 7 | **43.75%** | 19.29% | 93.66% | 81.26% | Bajo control estadístico |
| `LibroServiceImplTest` | 10 | 5 | **50.00%** | 9.44% | 100.00% | 87.83% | Bajo control estadístico |
| `AutorServiceImplTest` | 4 | 2 | **50.00%** | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `EditorialServiceImplTest` | 2 | 1 | **50.00%** | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `DtoBeanValidationUnitTest` | 2 | 2 | **100.00%** | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `Controladores/Advice (@WebMvcTest)` | 6 | 6 | **100.00%** | 0.00% | 100.00% | 96.95% | Alerta (zona 2σ–3σ) |
| `Frontend React (Jest)` | 5 | 5 | **100.00%** | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `Integración (PI-01..20)` | 20 | 13 | **65.00%** | 23.21% | 89.73% | 78.64% | Bajo control estadístico |
| `Sistema E2E (PS-01..10)` | 10 | 5 | **50.00%** | 9.44% | 100.00% | 87.83% | Bajo control estadístico |

---

## 5. Densidad de Defectos, Subcaracterísticas ISO 25010, Correlación y Gobernanza IA

![Densidad de Defectos Comparada](./graficos/densidad_defectos_2026-12-05.png)

![Comparativa por Subcaracterística ISO 25010](./graficos/comparativa_subcaracteristicas_2026-12-05.png)

- **`PEARSON-E1` (Referencia histórica E1):** `No calculable` ($X=1.5\text{ h}$ constante, $\text{Var}(X) = 0$).
- **`PEARSON-E2` (Worklogs reales Jira `SCRUM`, `53.5 h` / 5 roles):** **$r = 0.9193$** ($p = 0.0272$, $\text{Var}(X) = 5.3250$, **Verde** $\ge 0.70$; sensibilidad sobre 32 DEF: $r = 0.9148$).
- **`TR-IA-E2` (Bitácora `BRH-01..38` auditada):** **`21.05%`** (`8/38` rechazados, **Verde** en banda `10%–30%`; intervención total `TIH-IA-E2 = 31.58%`).
- **Exploratorio (8 unidades PU, $n$ vs. $d$):** Pearson $r = 0.6674$ ($p = 0.0706$) · Spearman $\rho = 0.7268$ ($p = 0.0411$).

### Reproducción del Pipeline

```bash
python3 scripts_metricas/procesar_metricas_sqa.py
python3 scripts_metricas/generar_dashboard_sqa.py
```
