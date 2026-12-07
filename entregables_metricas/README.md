# Cuadro de Mando de Métricas SQA — Sistema Kálamo (ISO/IEC 25010)

> **Fecha de corte:** `2026-12-05 19:08 -04:00` | **Veredicto:** **NO CONFORME (Alto Riesgo de Confiabilidad)** | **Jira Auditado:** `Equipo 11 SQA (SCRUM)` *(solo lectura; Fase 2B pausada)*

## Entregables Auditables en esta Carpeta

| Archivo | Descripción |
| :--- | :--- |
| [`dashboard_metricas.html`](./dashboard_metricas.html) | Dashboard interactivo autocontenido (filtros por entrega/tipo/semáforo, Pareto 80/20, Gráfico $p$, Densidad y Correlación) |
| [`Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx`](./Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx) | Libro Excel maestro con 6 hojas vinculadas (`527` fórmulas dinámicas), semáforos condicionales y gráficos incrustados |
| [`Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md`](./Informe_Estadistico_Metricas_SQA_Kalamo_2026-12-05.md) | Informe estadístico formal (IEEE 730 / ISO 25010 / ISO 29119 / IEEE 1061), sincronización pendiente en Jira y plan de acción por rol |
| [`resumen_estadistico_2026-12-05.json`](./resumen_estadistico_2026-12-05.json) | Salida numérica reproducible generada por `scripts_metricas/procesar_metricas_sqa.py` |

---

## 1. Semáforo de KPIs SQA (22 Indicadores: Entrega 1 + Entrega 2)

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
| Entrega 2 | `TAPD` | Tasa de Aprobación Pruebas Unitarias | **45.45% (25/55)** | `>= 95.00%` | `-49.55 pp` | **Rojo** |
| Entrega 2 | `CCLC` | Cobertura de Código en Lógica Crítica | **20.70% FE / 0% BE** | `>= 70.00%` | `-49.30 pp` | **Rojo** |
| Entrega 2 | `TTFA` | Tasa de Tolerancia a Fallos (Negativos) | **52.63% (10/19)** | `100.00%` | `-47.37 pp` | **Rojo** |
| Entrega 2 | `IDDP-C` | Densidad Ponderada de Defectos en Código | **17.43 (122/7)** | `<= 1.00` | `+16.43` | **Rojo** |
| Entrega 2 | `TERN-G` | Eficacia en Resolución Global (E1+E2) | **0.00% (0/89)** | `100.00%` | `-100.00 pp` | **Rojo** |
| Entrega 2 | `DRE` | Eficiencia Remoción Defectos (Pre-Sistema) | **100.00% (89/89)** | `>= 85.00%` | `+15.00 pp` | **Verde** |
| Entrega 2 | `TR-IA-E2` | Tasa de Rechazo de Salidas IA (Iter. 2) | **Pendiente / En seguimiento** | `10% - 30%` | `Pendiente` | **Pendiente / En seguimiento** |
| Entrega 2 | `ITBED` | Trazabilidad Bidireccional Estática–Dinámica | **100.00% (30/30)** | `100.00%` | `0.00 pp` | **Verde** |
| Entrega 2 | `SPI-SQA-E2` | Desempeño del Cronograma SQA (Iter. 2) | **1.00 (2/2)** | `>= 1.00` | `0.00` | **Verde** |
| Entrega 2 | `ICEP` | Cobertura Ejecución Plan Pruebas (Unit.) | **100.00% (55/55)** | `100.00%` | `0.00 pp` | **Verde** |
| Entrega 2 | `PEARSON-E2` | Correlación Esfuerzo vs. Defectos (Iter. 2) | **Pendiente / En seguimiento** | `>= 0.70` | `Pendiente` | **Pendiente / En seguimiento** |

> **Reglas de Gobernanza aplicadas:** `PEARSON-E2` y `TR-IA-E2` se mantienen explícitamente como **`Pendiente / En seguimiento`** (cero valores estimados o inventados). `IDDP-C` se calcula con el denominador oficial de **7 módulos** (`122 / 7 = 17.43`); desagregando los **8 componentes** literales del CSV resulta `122 / 8 = 15.25` (igualmente **Rojo > 2.50**).

---

## 2. Análisis de Pareto (80/20) — Riesgo Ponderado por Módulo

![Análisis de Pareto 80/20](./graficos/pareto_modulos_2026-12-05.png)

| Módulo Oficial (7) | Defectos | Puntos Ponderados (`5C+3M+1m`) | % del Riesgo | % Acumulado | Zona Pareto |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Préstamo** | 7 | **35** | 28.69% | **28.69%** | Vital Few (80%) |
| **Libro** | 6 | **22** | 18.03% | **46.72%** | Vital Few (80%) |
| **Usuario** | 5 | **19** | 15.57% | **62.30%** | Vital Few (80%) |
| **Frontend** | 5 | **17** | 13.93% | **76.23%** | Vital Few (80%) |
| **Editorial** | 2 | **10** | 8.20% | **84.43%** | Vital Few (80%) |
| **Seguridad/Dashboard/Advice** | 2 | **10** | 8.20% | **92.62%** | Resto (20%) |
| **Autor** | 3 | **9** | 7.38% | **100.00%** | Resto (20%) |

---

## 3. Gráfico de Control Estadístico $p$ ($N = 55$ pruebas, $D = 30$ defectos, $\bar{p} = 54.55\%$)

![Gráfico de Control p](./graficos/grafico_p_confiabilidad_2026-12-05.png)

| Unidad Auditada | $n_j$ | $d_j$ | $p_j$ (%) | $LCI_{3\sigma}$ | $LCS_{3\sigma}$ | $LCS_{2\sigma}$ | Estado Estadístico |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `UsuarioServiceImplTest` | 10 | 2 | **20.00%** | 7.31% | 100.00% | 86.04% | Alerta (zona 2σ–3σ) |
| `PrestamoServiceImplTest` | 16 | 7 | **43.75%** | 17.20% | 91.89% | 79.44% | Bajo control estadístico |
| `LibroServiceImplTest` | 10 | 5 | **50.00%** | 7.31% | 100.00% | 86.04% | Bajo control estadístico |
| `AutorServiceImplTest` | 4 | 2 | **50.00%** | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `EditorialServiceImplTest` | 2 | 1 | **50.00%** | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `DtoBeanValidationUnitTest` | 2 | 2 | **100.00%** | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `Controladores/Advice (@WebMvcTest)` | 6 | 6 | **100.00%** | 0.00% | 100.00% | 95.20% | Alerta (zona 2σ–3σ) |
| `Frontend React (Jest)` | 5 | 5 | **100.00%** | 0.00% | 100.00% | 99.08% | Alerta (zona 2σ–3σ) |

---

## 4. Comparativa de Densidad de Defectos y Subcaracterísticas ISO/IEC 25010

![Densidad de Defectos Comparada](./graficos/densidad_defectos_2026-12-05.png)

![Comparativa por Subcaracterística ISO 25010](./graficos/comparativa_subcaracteristicas_2026-12-05.png)

---

## 5. Correlación Esfuerzo vs. Hallazgos y Gobernanza

* **`PEARSON-E1` (Referencia histórica):** `No calculable (Varianza de X = 0; esfuerzo constante 1.5 h por los 5 integrantes)` ($\text{Var}(X) = 0.0$).
* **`PEARSON-E2` (Iteración 2):** **`Pendiente / En seguimiento`** (`0s` registrados en Worklogs de Jira `SCRUM` al corte `05/12/2026`).
* **`TR-IA-E2` (Gobernanza IA):** **`Pendiente / En seguimiento`** (a la espera del cierre de la bitácora del Escriba-Auditor).
* **Análisis exploratorio real (8 unidades de prueba, tamaño de suite $n$ vs. defectos $d$):** Pearson $r = 0.6674$ ($p = 0.0706$) · Spearman $\rho = 0.7268$ ($p = 0.0411$).

---

### Reproducción del Pipeline

```bash
python scripts_metricas/procesar_metricas_sqa.py
python scripts_metricas/generar_dashboard_sqa.py
```
