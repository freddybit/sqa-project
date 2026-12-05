# Informe Estadístico de Métricas de Calidad SQA — Sistema Kálamo

---

## 1. Metadatos de Corte y Trazabilidad Auditable

| Campo | Valor Verificado |
| :--- | :--- |
| **Fecha y Hora Exacta de Corte** | `2026-12-05 19:08 -04:00` |
| **Sistema Bajo Evaluación** | Sistema Kálamo (Backend Spring Boot 3.5.7 / Java 21 + Frontend React 19.2.0) |
| **Característica ISO/IEC 25010** | Confiabilidad (*Madurez / Ausencia de fallos*, *Disponibilidad*, *Tolerancia a fallos*, *Recuperabilidad*) |
| **Marco Normativo** | IEEE Std 730-2014, ISO/IEC 25010, ISO/IEC/IEEE 29119-1:2022, ISO/IEC/IEEE 29148:2018, ISO/IEC/IEEE 42010:2022, ISO/IEC/IEEE 12207, ISO/IEC/IEEE 15289:2019 e IEEE Std 1061 |
| **Plan de Métricas Utilizado** | `Plan de Métricas - Proyecto Kalamo.pdf` (13 páginas, corte `05/12/2026`, Equipo SQA UCAB 2026-2) |
| **Archivos CSV Procesados (3)** | 1. `jira_issues_entrega2_pruebas_unitarias.csv` (`30` registros: `DEF-01`..`DEF-30`)<br>2. `jira_issues_entrega2_inspeccion_codigo.csv` (`22` registros: `AF-01`..`RE-04`)<br>3. `jira_metrics_consolidado_e1_e2_v2.csv` (`22` métricas: `9` E1 + `13` E2) |
| **Evidencia Automática Complementaria** | `sqa-metrics-summary.json` (`55` pruebas unitarias `PU-01`..`PU-55` + cobertura real Jest `coverage-summary.json`) |
| **Proyecto Jira Auditado (solo lectura)** | **`Equipo 11 SQA`** \| Clave: **`SCRUM`** \| URL: https://freddyfernandezat.atlassian.net/jira/software/projects/SCRUM/boards/1 |
| **Script Estadístico Reproducible** | `scripts_metricas/procesar_metricas_sqa.py` (`pandas`, `numpy`, `scipy`, `matplotlib`, `openpyxl`) |
| **Libro Maestro Excel Generado** | `entregables_metricas/Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx` (6 hojas con fórmulas dinámicas) |
| **Regla de Gobernanza Aplicada** | Cero modificaciones a código productivo y cero datos inventados; Jira permanecido intacto en esta fase (`Fase 2B` pausada). |

---

## 2. Resumen Ejecutivo del Estado de Calidad

> **DICTAMEN AL CORTE (`05/12/2026`): NO CONFORME — ALTO RIESGO DE CONFIABILIDAD**
>
> Sobre el catálogo consolidado de **22 métricas SQA** (`9` de Entrega 1 + `13` de Entrega 2):
> * **Rojo (Incumplimiento crítico):** **13 métricas (`59.09%`)** — abarcan el 100% de las métricas de **Producto** (`CEE`, `IDDP`, `INAR`, `CTF`, `ICCC-WT`, `ICCC-INS`, `TAPD`, `CCLC`, `TTFA`, `IDDP-C`) y las de resolución/densidad (`TERN-E1`, `DENS-NC`, `TERN-G`).
> * **Verde (Dentro de meta / control activo):** **6 métricas (`27.27%`)** — corresponden a gobernanza, trazabilidad y cumplimiento de cronograma (`TR-IA-E1`, `SPI-SQA-E1`, `DRE` pre-sistema, `ITBED`, `SPI-SQA-E2`, `ICEP` en batería unitaria `55/55`).
> * **Pendiente / En seguimiento:** **2 métricas (`9.09%`)** — `TR-IA-E2` (bitácora humana de Iteración 2 sin conteo cerrado) y `PEARSON-E2` (`0s` registrados en Worklogs de Jira `SCRUM`).
> * **N/A (Caso borde matemático):** **1 métrica (`4.55%`)** — `PEARSON-E1` (varianza nula $\text{Var}(X)=0$ por esfuerzo constante de `1.5 h`).

### Síntesis Cuantitativa de la Línea Base (Entrega 2)
* **Inspección de Código (`ICCC-INS`):** `0.00%` (`0/22` criterios conformes; `16` confirmados empíricamente en pruebas unitarias y `6` por inspección estática/Walkthrough).
* **Walkthrough de Confiabilidad (`ICCC-WT`):** `2.44%` Pasa puro (`1/41` celdas evaluables), `19.51%` sin falla (`8/41`) y **`80.49%` tasa de falla (`33/41`)**.
* **Pruebas Unitarias Aisladas (`TAPD`):** **`45.45%`** (`25 PASS`, `28 FAIL`, `2 ERROR` por `NullPointerException` en `PU-17` y `PU-37` → **`30` defectos confirmados**, `54.55%` tasa de fallo).
* **Densidad Ponderada en Código (`IDDP-C`):** **`17.43` puntos/módulo** (`122 pts / 7 módulos oficiales`, `6.05×` mayor que el `IDDP = 2.88` documental de Entrega 1; brecha `+16.43` respecto a la meta `<= 1.00`).
* **Cobertura de Código (`CCLC`):** Frontend `20.70%` Statements (`159/768`) y `9.57%` Branches (`38/397`); Backend `0.00%` medido por ausencia de `jacoco-maven-plugin` en `backend/pom.xml`.

---

## 3. Cuadro de Mando Integral de Métricas SQA (22 Indicadores)

### 3.1 Entrega 1 — Línea Base Histórica (Fase Estática Documental)

| ID | Nombre de la Métrica | Tipo | Fórmula Operacional | Valor Obtenido | Umbral Verde | Brecha vs. Meta | Semáforo | Interpretación Técnica |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `CEE` | Cobertura de Escenarios de Error | Producto | `(HU con error / 5) * 100` | **40.00%** (`2/5`) | `>= 90.00%` | `-50.00 pp` | **Rojo** | 60% de historias sin especificación de manejo de errores. |
| `IDDP` | Densidad de Defectos Ponderada (DAS) | Producto | `(5×2 + 3×4 + 1×1) / 8 vistas` | **2.88** (`23/8`) | `<= 0.50` | `+2.38` | **Rojo** | Alta concentración de fallas arquitectónicas en DAS. |
| `INAR` | Índice de No Ambigüedad de Requisitos | Producto | `(RS no ambiguos / 4) * 100` | **25.00%** (`1/4`) | `>= 95.00%` | `-70.00 pp` | **Rojo** | 75% de requisitos no funcionales resultaron inverificables. |
| `CTF` | Criterios de Tolerancia a Fallos (DAS) | Producto | `(Criterios TF en Sí / 4) * 100` | **0.00%** (`0/4`) | `100.00%` | `-100.00 pp` | **Rojo** | Ningún criterio de tolerancia a fallos definido en DAS. |
| `TERN-E1` | Eficacia en Resolución de NC (E1) | Proceso | `(NC cerradas / 26 confirmadas) * 100` | **0.00%** (`0/26`) | `100.00%` | `-100.00 pp` | **Rojo** | 26 NC confirmadas abiertas al cierre de E1 (7 rechazadas excluidas). |
| `TR-IA-E1` | Tasa de Rechazo de Hallazgos (E1) | Proceso | `(7 rechazadas / 33 propuestas) * 100` | **21.21%** (`7/33`) | `10% – 30%` | `0.00 pp` | **Verde** | Control crítico humano activo dentro de banda óptima. |
| `DENS-NC` | Densidad de NC por Artefacto (Global) | Proceso | `26 NC confirmadas / 34 págs.` | **0.76** NC/pág. | `<= 0.50` | `+0.26` | **Rojo** | Brief `0.50`, DAS `0.35`, **ERS `2.00` NC/pág.** (foco crítico). |
| `SPI-SQA-E1` | Desempeño de Cronograma SQA (Iter. 1) | Proyecto | `13 hitos ejecutados / 13 planificados` | **1.00** (`13/13`) | `>= 1.00` | `0.00` | **Verde** | Ejecución en plazo de toda la planificación E1. |
| `PEARSON-E1` | Correlación Esfuerzo vs. NC (Iter. 1) | Proyecto | `r(X_horas, Y_NC)` | **No calculable** | `>= 0.70` | `N/A` | **N/A** | Varianza nula ($\text{Var}(X)=0$, $X=1.5\text{ h}$ constante en 5 roles). |

### 3.2 Entrega 2 — Línea Base de Código y Pruebas Dinámicas (Corte `05/12/2026`)

| ID | Nombre de la Métrica | Tipo | Fórmula Operacional | Valor Obtenido | Umbral Verde | Brecha vs. Meta | Semáforo | Interpretación Técnica |
| :--- | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `ICCC-WT` | Cumplimiento Confiabilidad Walkthrough | Producto | `(1 Pasa / 41 evaluables) * 100` | **2.44%** (`1/41`) | `>= 85.00%` | `-82.56 pp` | **Rojo** | `80.49%` de celdas fallan (`33/41`); `19.51%` sin falla (`8/41`). |
| `ICCC-INS` | Cumplimiento Inspección de Código | Producto | `(0 Cumple / 22 criterios) * 100` | **0.00%** (`0/22`) | `>= 85.00%` | `-85.00 pp` | **Rojo** | `16/22` confirmados en PU y `6/22` en estática/Walkthrough. |
| `TAPD` | Tasa de Aprobación Pruebas Unitarias | Producto | `(25 PASS / 55 ejecutadas) * 100` | **45.45%** (`25/55`) | `>= 95.00%` | `-49.55 pp` | **Rojo** | `28 FAIL` + `2 ERROR` (`NPE` en `PU-17`, `PU-37`). |
| `CCLC` | Cobertura de Código en Lógica Crítica | Producto | `(Sentencias cubiertas / Totales) * 100` | **20.70%** (FE) / **0%** (BE) | `>= 70.00%` | `-49.30 pp` | **Rojo** | FE `159/768` Stmts (`9.57%` Branch); BE sin JaCoCo (`AF-01`). |
| `TTFA` | Tasa de Tolerancia a Fallos (Negativos) | Producto | `(10 PASS / 19 casos TF) * 100` | **52.63%** (`10/19`) | `100.00%` | `-47.37 pp` | **Rojo** | En capa HTTP (`@WebMvcTest`) y UI (`Jest`): **0.00% (`0/11`)**. |
| `IDDP-C` | Densidad Ponderada de Defectos en Código | Producto | `(5×16 + 3×14 + 1×0) / 7 módulos` | **17.43** (`122/7`) | `<= 1.00` | `+16.43` | **Rojo** | Riesgo extremo; ver nota técnica de 8 componentes abajo. |
| `TERN-G` | Eficacia en Resolución Global (E1+E2) | Proceso | `(0 cerrados / 89 confirmados) * 100` | **0.00%** (`0/89`) | `100.00%` | `-100.00 pp` | **Rojo** | `26 NC + 33 WT + 30 PU = 89` sin remediar en línea base. |
| `DRE` | Eficiencia Remoción Defectos (Pre-Sistema) | Proceso | `(89 pre-sistema / 89 ciclo) * 100` | **100.00%** (`89/89`) | `>= 85.00%` | `+15.00 pp` | **Verde** | Alta eficacia de detección temprana previa a pruebas de sistema. |
| `TR-IA-E2` | Tasa de Rechazo de Salidas IA (Iter. 2) | Proceso | `(Rechazados / Evaluados) * 100` | **Pendiente / En seguimiento** | `10% – 30%` | `Pendiente` | **Pendiente** | Sin bitácora cerrada del Escriba-Auditor; celdas listas en `.xlsx`. |
| `ITBED` | Trazabilidad Bidireccional Estática–Dinámica | Proceso | `(30 trazados a criterios / 30) * 100` | **100.00%** (`30/30`) | `100.00%` | `0.00 pp` | **Verde** | `100%` trazados a `AF/DI/TF/RE`; `60%` (`18/30`) a hallazgos `H-xx`. |
| `SPI-SQA-E2` | Desempeño de Cronograma SQA (Iter. 2) | Proyecto | `2 hitos al corte / 2 planificados` | **1.00** (`2/2`) | `>= 1.00` | `0.00` | **Verde** | Inspección y 55 PU al día; falta reflejar avances en Jira. |
| `ICEP` | Cobertura Ejecución Plan Pruebas (Unit.) | Proyecto | `(55 PU ejecutadas / 55 plan.) * 100` | **100.00%** (`55/55`) | `100.00%` | `0.00 pp` | **Verde** | `100%` batería unitaria ejecutada; Integración/E2E en ciclo siguiente. |
| `PEARSON-E2` | Correlación Esfuerzo vs. Defectos (Iter. 2) | Proyecto | `r(Worklogs_Jira_X, Defectos_Y)` | **Pendiente / En seguimiento** | `>= 0.70` | `Pendiente` | **Pendiente** | `0s` en Worklogs de Jira `SCRUM`; fórmulas protegidas listas en `.xlsx`. |

> **Nota Técnica sobre `IDDP-C` (7 módulos oficiales vs. 8 componentes CSV):** Siguiendo el criterio oficial del Plan de Métricas (págs. 4 y 9), `Seguridad` (`DEF-20`, `5 pts`) y `GlobalExceptionHandler` (`DEF-25`, `5 pts`) se agrupan en el módulo **`Seguridad/Dashboard/Advice` (`10 pts`)**, arrojando **`IDDP-C = 122 / 7 = 17.43 pts/módulo`**. Si se desagregan los **8 valores literales** de la columna `Components` en `jira_issues_entrega2_pruebas_unitarias.csv`, el promedio es **`122 / 8 = 15.25 pts/componente`** (permaneciendo igualmente en zona crítica **Rojo > 2.50**). Además, `DEF-14` (`Autor/Libro DTO`) figura en el CSV bajo `Components = Autor` (`3` defectos = `9 pts`).

---

## 4. Diagnóstico Estadístico Complementario

### 4.1 Densidad Comparada y Análisis de Pareto (80/20)

**A. Pareto por Módulo Oficial (7 módulos — `122` puntos ponderados):**

| Módulo Oficial (Plan) | Defectos | Críticos (×5) | Mayores (×3) | Puntos Ponderados | % del Riesgo | % Acumulado | Zona Pareto |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Préstamo** | 7 | 7 | 0 | **35** | 28.69% | **28.69%** | Vital Few (80%) |
| **Libro** | 6 | 2 | 4 | **22** | 18.03% | **46.72%** | Vital Few (80%) |
| **Usuario** | 5 | 2 | 3 | **19** | 15.57% | **62.30%** | Vital Few (80%) |
| **Frontend** | 5 | 1 | 4 | **17** | 13.93% | **76.23%** | Vital Few (80%) |
| **Editorial** | 2 | 2 | 0 | **10** | 8.20% | **84.43%** | Vital Few (80%) |
| Seguridad/Dashboard/Advice | 2 | 2 | 0 | 10 | 8.20% | 92.62% | Resto (20%) |
| Autor *(incl. DTO DEF-14)* | 3 | 0 | 3 | 9 | 7.38% | 100.00% | Resto (20%) |
| **Total** | **30** | **16** | **14** | **122** | **100.00%** | — | **IDDP-C = 17.43** |

* **Hallazgo Pareto por módulo:** Solo **4 módulos** (`Préstamo`, `Libro`, `Usuario`, `Frontend`) concentran **`93/122` puntos (`76.23%`)** y **`23/30` defectos (`76.67%`)**. Al sumar `Editorial` (`10` pts, ambos críticos), el bloque supera el umbral 80/20 con **`84.43%`**. En `Préstamo`, el **100% de sus defectos (`7/7`) son de severidad Crítica**.

**B. Pareto por Criterio Principal de Inspección (`AF / DI / TF / RE`):**
* Apenas **2 criterios** — **`AF-03`** (completitud de reglas de negocio: `8` defectos, `36` pts, `29.51%`) y **`AF-02`** (seguridad ante nulos: `6` defectos, `26` pts, `21.31%`) — explican el **`50.82%` (`62/122` pts)** de todo el riesgo ponderado del sistema.
* Sumando **`AF-04`** (validación de entradas: `11` pts) y **`TF-01`** (cobertura del manejo de excepciones: `11` pts), **4 criterios** acumulan el **`68.85%`** (`84/122` pts). Los primeros **7 criterios** (`AF-03, AF-02, AF-04, TF-01, DI-01, AF-05, AF-06`) alcanzan **`81.97%`**.

**C. Evolución de Densidad Documental (E1) vs. Código (E2):**
* En Entrega 1, el foco de no conformidades fue la **ERS** (`2.00 NC/pág.`, `16/26` NC) frente a Brief (`0.50`) y DAS (`0.35`). La falta de cierre de esas especificaciones ambiguas en préstamos, validaciones y manejo de excepciones se propagó directamente al código, multiplicando la densidad ponderada por **`6.05×`** (`IDDP = 2.88` → `IDDP-C = 17.43`).

### 4.2 Gráfico de Control Estadístico $p$

Evaluado sobre las **8 unidades de prueba unitaria** ($N = 55$, $D = 30$, línea central $\bar{p} = 0.5455$):

| Unidad de Prueba (Muestra $j$) | $n_j$ | $d_j$ | $p_j$ (%) | $\sigma_j$ | $LCI_{3\sigma}$ | $LCS_{3\sigma}$ | $LCS_{2\sigma}$ | Estado Estadístico |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `UsuarioServiceImplTest` | 10 | 2 | **20.00%** | 0.1575 | 7.31% | 100.00% | 86.04% | **Alerta inferior ($< LCI_{2\sigma} = 23.05\%$)** |
| `PrestamoServiceImplTest` | 16 | 7 | 43.75% | 0.1245 | 17.20% | 91.89% | 79.44% | Bajo control estadístico |
| `LibroServiceImplTest` | 10 | 5 | 50.00% | 0.1575 | 7.31% | 100.00% | 86.04% | Bajo control estadístico |
| `AutorServiceImplTest` | 4 | 2 | 50.00% | 0.2490 | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `EditorialServiceImplTest` | 2 | 1 | 50.00% | 0.3521 | 0.00% | 100.00% | 100.00% | Bajo control estadístico |
| `DtoBeanValidationUnitTest` | 2 | 2 | 100.00% | 0.3521 | 0.00% | 100.00% | 100.00% | Bajo control (muestra pequeña $n=2$) |
| `Controladores/Advice (@WebMvcTest)` | 6 | 6 | **100.00%** | 0.2033 | 0.00% | 100.00% | 95.20% | **Alerta superior (zona $2\sigma$–$3\sigma$)** |
| `Frontend React (Jest)` | 5 | 5 | **100.00%** | 0.2227 | 0.00% | 100.00% | 99.08% | **Alerta superior (zona $2\sigma$–$3\sigma$)** |

* **Interpretación técnica del Gráfico $p$:**
  1. Ninguna muestra excede $3\sigma$ (`0` puntos fuera de control clásico), lo cual **no significa calidad aceptable**: evidencia que la inmadurez es **sistémica** alrededor de una línea central críticamente elevada ($\bar{p} = 54.55\%$ de pruebas fallidas).
  2. Bajo el criterio de alerta temprana ($2\sigma$), destacan **2 focos de falla total (`100%`)** en las capas de frontera —**Controladores/Advice** (`6/6`) y **Frontend React** (`5/5`)— y **1 foco positivo** en `UsuarioServiceImplTest` (`20%` de fallo), el único servicio con validaciones de dominio mayormente implementadas.
  3. Por subcaracterística ISO/IEC 25010 ($\bar{p} = 54.55\%$), `Disponibilidad` (`100%`, $n=4$) y `Recuperabilidad` (`83.33%`, $n=6$) exhiben las proporciones más críticas, aunque sin romper $3\sigma$ por el tamaño reducido de submuestra.

### 4.3 Análisis de Correlación Lineal (Pearson $r$ y Spearman $\rho$)

1. **Referencia Metodológica Iteración 1 (`PEARSON-E1` — Caso Borde de Varianza Cero):**
   * En la Iteración 1, los 5 integrantes reportaron $X = [1.5, 1.5, 1.5, 1.5, 1.5]\text{ h}$. Con $\text{Var}(X) = 0.0000$ y $s_X = 0.0000$, el denominador de $r = \frac{\text{cov}(X,Y)}{s_X \cdot s_Y}$ es cero, tornando el coeficiente matemáticamente indeterminado.
2. **Estado Iteración 2 (`PEARSON-E2`):**
   * **Estado: `Pendiente / En seguimiento`**. La auditoría en vivo sobre Jira `SCRUM` confirmó **`0s` de Time Spent / Worklogs** en los 38 ítems existentes. La hoja `Correlacion_Esfuerzo` del `.xlsx` incluye la matriz de captura para los 5 roles con fórmulas `IF`/`STDEV.S`/`IFERROR` protegidas contra celdas vacías y varianza nula.
3. **Análisis Exploratorio Complementario (Datos Reales Observados — 8 Unidades de Prueba):**
   * Correlación entre **tamaño de suite ($n$)** y **defectos confirmados ($d$)**: Pearson **$r = 0.6674$** ($p = 0.0706$) y Spearman **$\rho = 0.7268$** ($p = 0.0411$, estadísticamente significativo a $\alpha = 0.05$), confirmando asociación positiva entre profundidad de pruebas diseñadas y defectos detectados.
   * Correlación entre **tamaño de suite ($n$)** y **tasa de fallo ($p_j$)**: Pearson **$r = -0.5047$** ($p = 0.2021$) y Spearman **$\rho = -0.5574$** ($p = 0.1512$), coherente con el hecho de que las suites de borde más compactas (`@WebMvcTest`, `Jest`, `DTO`) probaron directamente brechas estructurales (`100%` fallo).

### 4.4 Anomalías de Integridad Detectadas en los Datos Fuente
* **Trazabilidad `NC-09` en `DEF-07`:** El Plan de Métricas (pág. 6) clasifica `NC-09` entre las 7 NC rechazadas de E1, pero `DEF-07` en `jira_issues_entrega2_pruebas_unitarias.csv` la referencia en `Trazabilidad_E1 = NC-09`. El Escriba-Auditor debe verificar esta correspondencia antes de importar los CSV a Jira.
* **Código muerto roto en Frontend (`AF-05`):** Durante la recolección de cobertura Jest, Babel falló al parsear `frontend/src/page/common.js:36` (`SyntaxError`) y `frontend/src/page/prestamos.js:6` (`Unexpected reserved word 'await'`).

---

## 5. Detalle de Sincronización Pendiente en Jira (Proyecto `SCRUM`)

> **Estado:** Fase 2B pausada por instrucción del usuario. **No se aplicó ninguna modificación** en `https://freddyfernandezat.atlassian.net/jira/software/projects/SCRUM/boards/1` (`38` ítems actuales: `33 Por hacer`, `1 Generando`, `4 Aprobado`, `0 Bugs`, `0s` en Worklogs, `0` Componentes).

| Categoría | Tickets / Volumen | Estado Actual en Jira (`SCRUM`) | Acción Propuesta (Pendiente de Aprobación) | Impacto en Métricas |
| :--- | :--- | :--- | :--- | :--- |
| **Limpieza de tickets plantilla / huérfanos** | `SCRUM-3` (`Tarea 3`), `SCRUM-4` (`Subtarea 2.1`, `parent: null`), `SCRUM-7` (`SQA-999`) | `Generando` / `Por hacer` (`SCRUM-7` dentro de sprint activo `Fase dinamica`) | Retirar del sprint activo y transicionar a `Rechazado` (o archivar) | Evita sesgo en `SPI-SQA-E2` y métricas del tablero |
| **Tareas SQA ejecutadas desactualizadas** | `SCRUM-22`, `SCRUM-23`, `SCRUM-30`, `SCRUM-31`, `SCRUM-32`, `SCRUM-35` | `Por hacer` | Transicionar a `En revisión` o `Aprobado` (evidencia verificada en `feature/sqa-unit-tests-confiabilidad`) | Sincroniza avance real del sprint `Fase dinamica` |
| **Tareas de Métricas en progreso** | `SCRUM-14`, `SCRUM-37`, `SCRUM-38` | `Por hacer` | Transicionar a `Generando` / `En revisión` adjuntando este informe y el `.xlsx` | Refleja ejecución de Fases 3 y 4 |
| **Bugs de Pruebas Unitarias sin importar** | `30` defectos (`DEF-01`..`DEF-30` de `jira_issues_entrega2_pruebas_unitarias.csv`) | `0` Bugs existentes en `SCRUM` | Importar mapeando `Status=Por hacer`, `Sprint=Fase dinamica` y creando los `Components` en Jira | Habilita JQL en vivo de `TERN-G`, `IDDP-C`, `TAPD`, `TTFA`, `ITBED` |
| **Criterios de Inspección sin importar** | `22` criterios (`AF-01`..`RE-04` de `jira_issues_entrega2_inspeccion_codigo.csv`) | `0` ítems de inspección individual en `SCRUM` | Importar mapeando `Status=Por hacer`, `Sprint=Fase dinamica` y enlazar (`tests`/`blocks`) con `DEF-01..30` | Habilita JQL en vivo de `ICCC-INS` y `ITBED` |
| **Worklogs, Asignaciones y Dashboards** | `SCRUM-8`..`SCRUM-42` (`35` ítems) + Dashboards | 100% asignados a 1 integrante, `0s` en Worklog, `0` Due Dates, sin Dashboard SQA | Distribuir entre los 5 roles, registrar horas reales (`Time Spent`), fijar fechas límite (SLA) y crear Dashboard SQA con los 7 widgets JQL (ajustando `KAL` → `SCRUM`) | Desbloquea `PEARSON-E2`, control de SLA y monitoreo en tiempo real |

---

## 6. Plan de Acción y Alertas por Rol (Remediación hacia Cierre `14/12/2026`)

| Rol SQA | Alertas Activas (Rojo / Pendiente) | Acciones Concretas y Priorizadas | Criterio de Salida Verificable |
| :--- | :--- | :--- | :--- |
| **Líder General** | `TERN-G` (`0%`), `PEARSON-E2` (Pendiente), desincronización Jira `SCRUM` | 1. Aprobar la limpieza de `SCRUM-3/4/7`, la actualización de estados y la importación de los `52` Bugs de Entrega 2 en `SCRUM`.<br>2. Exigir registro individual de `Time Spent` a los 5 integrantes antes del `10/12/2026` para evitar nueva varianza nula.<br>3. Alinear en el PAC la clave real `SCRUM` (o unificarla con `KAL`) y priorizar la remediación por Pareto (Préstamo → Libro → Usuario → Frontend). | `SPI-SQA-E2 >= 1.00`, 5 Worklogs con $\text{Var}(X) > 0$, tablero Jira sincronizado. |
| **Líder Funcional** | `ICCC-WT` (`2.44%`), `TAPD` (`45.45%`), `AF-03` (`29.51%` del riesgo), `CEE`/`INAR` | 1. Coordinar la remediación de las reglas de negocio críticas en `PrestamoServiceImpl` (`DEF-01..04, 11, 22, 28`) y unicidad en `LibroServiceImpl` (`DEF-13`).<br>2. Verificar bloqueo de login para cuentas inactivas (`DEF-16`) y baja lógica de usuarios (`DEF-07`).<br>3. Diseñar y ejecutar el ciclo siguiente de pruebas de integración y caja negra para llevar `ICEP` a cobertura completa del plan. | `TAPD >= 95%` (`100%` en críticas), `ICCC-WT >= 85%`, `0` defectos críticos de negocio. |
| **Líder Tecnológico** | `IDDP-C` (`17.43`), `CCLC` (`20.70%` FE / `0%` BE), `TTFA` (`0%` API/UI), `AF-02`, `TF-02` | 1. Corregir los 2 `NullPointerException` de unboxing (`DEF-05`, `DEF-12`), `.get()` sin verificar (`DEF-10`) y `DashboardController` (`DEF-20`).<br>2. Activar `@ExceptionHandler(Exception.class)` con SLF4J en `GlobalExceptionHandler` (`DEF-25`), DTO `UsuarioResponse` sin `password` (`DEF-17`), `@Valid` + DTOs (`DEF-14, 15, 26`) y `Pageable` (`DEF-21`).<br>3. Habilitar `jacoco-maven-plugin`, `spring-boot-starter-actuator` y Flyway; corregir `api.js` (`timeout` + `REACT_APP_API_URL`), `optional chaining`, `isSubmitting` y banners no destructivos en React (`DEF-18, 19, 27, 29, 30`); eliminar código muerto roto (`common.js`, `prestamos.js`). | `CCLC >= 70%` (Backend + Frontend), `TTFA = 100%` (`0` HTTP 500), `IDDP-C <= 1.00`, CI en verde. |
| **Escriba / Escriba-Auditor** | `ICCC-INS` (`0%`), `TR-IA-E2` (Pendiente), inconsistencia `NC-09` en `DEF-07` | 1. Consolidar la bitácora de revisión humana de Iteración 2 (propuestas evaluadas vs. rechazadas) y cargar los dos valores en la hoja `Correlacion_Esfuerzo` para calcular `TR-IA-E2`.<br>2. Auditar y corregir la referencia `NC-09` en `DEF-07` antes de importar a Jira.<br>3. Re-ejecutar la verificación de los 22 criterios (`AF-01..RE-04`) tras los parches y publicar el anexo final en Confluence respetando el límite de 30 páginas del PACS. | `TR-IA-E2` medida dentro de `10%–30%`, `ICCC-INS >= 85%`, trazabilidad `ITBED = 100%` sin inconsistencias. |
