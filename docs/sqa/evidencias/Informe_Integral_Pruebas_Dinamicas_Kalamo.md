# Informe Integral de Pruebas Dinámicas de Confiabilidad — Sistema Kálamo

* **Proyecto:** Proyecto Final SQA 2026-2 (UCAB) — Fase Dinámica Completa (Unitarias + Integración + Sistema/E2E + Cobertura JaCoCo)
* **Sistema Bajo Prueba (SUT):** Sistema Kálamo (`freddybit/Sistema-Kalamo` — Spring Boot 3.5.7 / Java 21 + PostgreSQL 16 + React 19.2.0)
* **Repositorio de Evidencias y Suites SQA:** `freddybit/sqa-project`
* **Regla de Integridad Verificada:** **Cero modificaciones al código fuente o configuración productiva del SUT** (`git status` en `freddybit/Sistema-Kalamo` limpio; todas las suites se inyectaron y ejecutaron sobre copia aislada en `/tmp/kalamo-sut-run`).
* **Fecha de Ejecución:** `2026-12-06` (Unitarias línea base: `2026-12-05`; Integración, JaCoCo y E2E: `2026-12-07T01:08–01:15Z`, JVM fijada a `-Duser.timezone=UTC`)
* **Marco Normativo:** ISO/IEC/IEEE 29119-1/3/4, ISO/IEC/IEEE 15289, ISO/IEC 25010 (**Confiabilidad**: *Madurez, Disponibilidad, Tolerancia a fallos y Recuperabilidad*) e IEEE Std 730-2014.
* **Especificación de Casuística Trazada:** [Especificacion_Casuistica_ISO29119_Kalamo.md](../Especificacion_Casuistica_ISO29119_Kalamo.md)

---

## 1. Resumen Ejecutivo y Veredicto Global

> **VEREDICTO FINAL FASE DINÁMICA: NO CONFORME (RIESGO CRÍTICO DE CONFIABILIDAD)**
>
> Sobre un total de **85 casos de prueba automatizados** ejecutados en vivo en los tres niveles exigidos por ISO/IEC/IEEE 29119 (Unitarias, Integración con PostgreSQL 16 real y Sistema E2E con Playwright + Chrome real), **37 pruebas aprobaron (`43.53%`)** y **48 fallaron (`56.47%`: 46 `FAIL` + 2 `ERROR`)**, confirmando **32 defectos reales** (`DEF-01`–`DEF-30` de línea base unitaria revalidados en entorno real + **2 nuevos defectos críticos de integración/arquitectura `DEF-31` y `DEF-32`**).
>
> Asimismo, la cobertura real de líneas de código en backend medida con **JaCoCo (`CCLC`)** sin modificar `pom.xml` alcanzó **`50.37%`** con pruebas unitarias y **`60.36%`** al sumar las pruebas de integración (`58.84%` en `org.kalamo.backend.service`), permaneciendo **por debajo de la meta mínima de `70.00%` (`AF-01`)**.

### 1.1 Tablero Consolidado por Nivel de Prueba (85 Casos)

| Nivel de Prueba | Suite / Artefacto | Ejecutadas | `PASS` | `FAIL` | `ERROR` | `SKIP` | Tasa Aprobación | Tasa Fallo |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Unitarias — Backend Servicios & DTOs (Amb. A)** | `*ServiceImplTest`, `DtoBeanValidationUnitTest` | 44 | 25 | 17 | 2 | 0 | `56.82%` | `43.18%` |
| **Unitarias — Backend Web Slice (Amb. B)** | `*ControllerUnitTest` (`@WebMvcTest`) | 6 | 0 | 6 | 0 | 0 | `0.00%` | `100.00%` |
| **Unitarias — Frontend React (Amb. C)** | `confiabilidad.test.js` (Jest + RTL) | 5 | 0 | 5 | 0 | 0 | `0.00%` | `100.00%` |
| *Subtotal Pruebas Unitarias (`PU-01`–`PU-55`)* | *11 clases JUnit + 1 suite Jest* | **55** | **25** | **28** | **2** | **0** | **`45.45%`** | **`54.55%`** |
| **Integración — Backend API + PostgreSQL 16 Real** | `org.kalamo.backend.integration.*` (`PI-01`–`PI-20`) | **20** | **7** | **13** | **0** | **0** | **`35.00%`** | **`65.00%`** |
| **Sistema (E2E) — React + Spring Boot + PostgreSQL** | `e2e/tests/kalamo.e2e.spec.js` (`PS-01`–`PS-10`) | **10** | **5** | **5** | **0** | **0** | **`50.00%`** | **`50.00%`** |
| **TOTAL FASE DINÁMICA (`PU-01`–`PS-10`)** | **Todas las suites ejecutadas** | **85** | **37** | **46** | **2** | **0** | **`43.53%`** | **`56.47%`** |

### 1.2 Entorno Real de Ejecución (Integración, JaCoCo y E2E)

| Parámetro | Valor Real Capturado |
| :--- | :--- |
| **SO / Arquitectura** | Ubuntu 24.04 Linux (`kernel 6.18.65`, `amd64`) |
| **Java / Maven** | OpenJDK `21.0.13` / Apache Maven `3.9.15` (`-Duser.timezone=UTC`) |
| **Base de Datos Real** | PostgreSQL `16-alpine` (Docker `kalamo-pg-sqa`, `localhost:5432/kalamodb`) |
| **Cobertura Backend** | `org.jacoco:jacoco-maven-plugin:0.8.12` (ejecutado vía CLI sin alterar `pom.xml`) |
| **Node.js / Frontend** | Node `v22.23.5` / npm `12.2.2` / Build de producción React `19.2.0` (`94.05 kB` JS gzipped) |
| **Navegador E2E** | Playwright `^1.50.0` + Google Chrome (`/usr/bin/google-chrome`, headless, 1 worker) |

---

## 2. Cobertura Real de Código Backend (JaCoCo — `CCLC`) y Frontend

Ejecución sin modificar `pom.xml` mediante:
```bash
mvn clean org.jacoco:jacoco-maven-plugin:0.8.12:prepare-agent test \
  org.jacoco:jacoco-maven-plugin:0.8.12:report \
  -Dtest="*ServiceImplTest,*ValidationUnitTest,*ControllerUnitTest,org.kalamo.backend.integration.*IntegrationTest" \
  -Duser.timezone=UTC -Dmaven.test.failure.ignore=true
```

### 2.1 Comparativa Global de Cobertura Backend (44 Clases Analizadas)

| Alcance de Ejecución | Líneas (`CCLC`) | Ramas (`Branch`) | Instrucciones | Métodos | Meta `AF-01` (`≥ 70%`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Solo Unitarias Backend (50 pruebas)** | `338 / 671` (**`50.37%`**) | `79 / 211` (`37.44%`) | `1,316 / 2,721` (`48.36%`) | `115 / 214` (`53.74%`) | **No cumple** |
| **Unitarias + Integración Backend (70 pruebas)** | `405 / 671` (**`60.36%`**) | `86 / 211` (`40.76%`) | `1,567 / 2,721` (`57.59%`) | `141 / 214` (`65.89%`) | **No cumple** |
| **Ganancia por Integración (+20 pruebas)** | **`+9.99 pp`** (`+67` líneas) | `+3.32 pp` | `+9.23 pp` | `+12.15 pp` | — |

### 2.2 Desglose Real por Paquete Java (Unitarias + Integración — 70 Pruebas)

| Paquete Java | Líneas Cubiertas / Total | `CCLC` (%) | Ramas Cubiertas / Total | Branch (%) | Evidencia CSV |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `org.kalamo.backend` | `1 / 3` | `33.33%` | `0 / 0` | — | [jacoco_backend_total_coverage.csv](./jacoco_backend_total_coverage.csv) |
| `org.kalamo.backend.config` | `36 / 66` | `54.55%` | `3 / 6` | `50.00%` | [jacoco_backend_total_coverage.csv](./jacoco_backend_total_coverage.csv) |
| `org.kalamo.backend.controller` | `52 / 107` | `48.60%` | `4 / 10` | `40.00%` | [jacoco_backend_total_coverage.csv](./jacoco_backend_total_coverage.csv) |
| `org.kalamo.backend.entity` | `65 / 65` | **`100.00%`** | `0 / 0` | — | [jacoco_backend_total_coverage.csv](./jacoco_backend_total_coverage.csv) |
| `org.kalamo.backend.exception` | `40 / 74` | `54.05%` | `0 / 0` | — | [jacoco_backend_total_coverage.csv](./jacoco_backend_total_coverage.csv) |
| `org.kalamo.backend.exception.dto` | `18 / 28` | `64.29%` | `0 / 0` | — | [jacoco_backend_total_coverage.csv](./jacoco_backend_total_coverage.csv) |
| `org.kalamo.backend.service` | `193 / 328` | `58.84%` | `79 / 195` | `40.51%` | [jacoco_backend_total_coverage.csv](./jacoco_backend_total_coverage.csv) |
| **Total Backend (`backend`)** | **`405 / 671`** | **`60.36%`** | **`86 / 211`** | **`40.76%`** | **+ [jacoco_backend_unit_coverage.csv](./jacoco_backend_unit_coverage.csv)** |

* **Cobertura Frontend (Jest `--coverage`, línea base):** `20.70%` Statements | `9.57%` Branches | `14.13%` Functions | `20.64%` Lines (con `2` archivos legacy rotos por `SyntaxError`: `page/common.js` y `page/prestamos.js`).

---

## 3. Resultados Detallados — Pruebas de Integración (`PI-01` a `PI-20`)

Ejecución real contra Spring Boot 3.5.7 (`@SpringBootTest(RANDOM_PORT)`) + PostgreSQL 16 (`13.76 s` acumulados en 3 clases): **`7 PASS (35.00%)`**, **`13 FAIL (65.00%)`**, **`0 ERROR`**.

| ID | Clase / Método | Subcaracterística | Estado | Tiempo (s) | Resultado Real Obtenido (PostgreSQL 16 + HTTP Real) | Defecto Confirmado |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| `PI-01` | `PrestamoIntegrationTest.pi01_crearPrestamoValido_persisteEnBdReal` | Madurez | **PASS** | `0.268` | `201 Created`; fila persistida en `prestamos` con `devuelto=false` y ambas fechas fin iguales. | — |
| `PI-02` | `PrestamoIntegrationTest.pi02_doblePrestamoMismoLibro_debeCambiarEstadoYRechazarSegundo` | Madurez | **FAIL** | `0.142` | Libro quedó en `DISPONIBLE` en BD y el 2do préstamo respondió **`201 CREATED`** (`2` préstamos activos simultáneos). | **DEF-01, DEF-02** |
| `PI-03` | `PrestamoIntegrationTest.pi03_crearPrestamoFechasInvertidas_debeResponder400SinPersistir` | Tolerancia a fallos | **FAIL** | `0.141` | Respondió **`201 CREATED`** y persistió `1` fila con `fechaFinEsperada < fechaInicio`. | **DEF-03** |
| `PI-04` | `PrestamoIntegrationTest.pi04_devolverPrestamoYReintento_responde200Luego409` | Madurez / Tolerancia | **PASS** | `0.163` | 1ra devolución `200 OK` (`devuelto=true`); 2da devolución `409 Conflict`. | — |
| `PI-05` | `PrestamoIntegrationTest.pi05_devolverPrestamo_debeRestaurarLibroADisponibleEnBd` | Recuperabilidad | **FAIL** | `0.119` | Tras `PATCH /devolver` (`200 OK`), `libros.estado` permaneció en **`PRESTADO`** en PostgreSQL. | **DEF-04** |
| `PI-06` | `PrestamoIntegrationTest.pi06_transaccionalidadYEliminarPrestamoActivo_debeProtegerEstadoLibro` | Tolerancia / Recup. | **FAIL** | `0.170` | `PrestamoServiceImpl` carece de `@Transactional`; `DELETE` respondió **`204 NO_CONTENT`** dejando libro bloqueado en `PRESTADO`. | **DEF-28** (`TF-04`) |
| `PI-07` | `LibroAutorEditorialIntegrationTest.pi07_crudCompletoAutorEditorialLibro_persisteCorrectamente` | Madurez | **PASS** | `0.264` | Flujo `POST Autor → POST Editorial → POST Libro → GET → DELETE` respondió `201/200/201/200/204` correctamente. | — |
| `PI-08` | `LibroAutorEditorialIntegrationTest.pi08_eliminarLibroConPrestamo_responde409PorIntegridadReferencial` | Tolerancia a fallos | **PASS** | `1.254` | FK real en PostgreSQL impidió el borrado y `LibroController` devolvió **`409 Conflict`** con JSON `{"mensaje":...}`. | — |
| `PI-09` | `LibroAutorEditorialIntegrationTest.pi09_eliminarLibroInexistente_debeResponder404` | Tolerancia a fallos | **FAIL** | `0.040` | `DELETE /api/v1/libros/999999` respondió **`204 NO_CONTENT`** en lugar de `404 Not Found`. | **DEF-06** (`H13`) |
| `PI-10` | `LibroAutorEditorialIntegrationTest.pi10_crearLibroConEditorialPorNombre_debeResolverSinNpe` | Madurez / Tolerancia | **FAIL** | `0.575` | NPE en `Editorial.getId().longValue()` redirigió `/error → /login` devolviendo **`200 OK` HTML `"Please sign in"`**. | **DEF-05 + DEF-31** |
| `PI-11` | `LibroAutorEditorialIntegrationTest.pi11_restriccionesUniqueEnPostgreSql_debenExistirParaAutoresYLibros` | Tolerancia a fallos | **FAIL** | `0.096` | `information_schema` confirmó `uniqueAutores = 0` y `uniqueLibros = 0` en PostgreSQL. | **DEF-24** (`TF-04`) |
| `PI-12` | `LibroAutorEditorialIntegrationTest.pi12_actualizarEditorialInexistente_debeResponder404` | Madurez / Tolerancia | **FAIL** | `0.111` | `NoSuchElementException` derivó por `/error → /login` respondiendo `Content-Type: application/problem+json` sobre `/login`, no JSON de `EditorialNotFoundException`. | **DEF-10 + DEF-31** |
| `PI-13` | `LibroAutorEditorialIntegrationTest.pi13_crearLibroAutorInexistente_debeResponder404` | Tolerancia a fallos | **FAIL** | `0.121` | `AutorNotFoundException` sin handler redirigió `/error → /login` devolviendo **`200 OK` HTML**. | **DEF-25 + DEF-31** |
| `PI-14` | `UsuarioYSeguridadIntegrationTest.pi14_crearUsuarioYDuplicado_responde201Luego409YExisteUnique` | Madurez / Tolerancia | **PASS** | `0.202` | `201 Created` → `409 Conflict` (`"El correo ya está registrado"`); `uk_usuario_email` confirmada en PostgreSQL (`1`). | — |
| `PI-15` | `UsuarioYSeguridadIntegrationTest.pi15_crearUsuarioInvalido_responde400` | Madurez | **PASS** | `0.077` | Contraseña sin dígitos y usuario de 16 años rechazados con `400 Bad Request`. | — |
| `PI-16` | `UsuarioYSeguridadIntegrationTest.pi16_loginBibliotecarioSemilla_valido200EInvalido401` | Madurez | **PASS** | `0.265` | `ana@kalamo.org` válido respondió `200 OK` (`rol=BIBLIOTECARIO`, `password=null`); clave errónea `401 Unauthorized`. | — |
| `PI-17` | `UsuarioYSeguridadIntegrationTest.pi17_loginUsuarioInactivo_debeRechazarCon401o403` | Madurez | **FAIL** | `0.250` | Usuario con `activo=false` autenticó con **`200 OK`** devolviendo `{"activo":false,...}`. | **DEF-16** (`H23`) |
| `PI-18` | `UsuarioYSeguridadIntegrationTest.pi18_listarUsuarios_noDebeExponerPasswordHash` | Madurez | **FAIL** | `0.084` | `GET /api/v1/usuarios` expuso el campo `"password"` con hashes BCrypt (`$2a$...`). | **DEF-17** (`H06`) |
| `PI-19` | `UsuarioYSeguridadIntegrationTest.pi19_eliminarUsuarioConPrestamoActivo_debeResponder409` | Tolerancia a fallos | **FAIL** | `0.206` | Handler comentado en `GlobalExceptionHandler` provocó redirección `/error → /login` y **`404 NOT_FOUND`** en vez de `409`. | **DEF-25 + DEF-31** |
| `PI-20` | `UsuarioYSeguridadIntegrationTest.pi20_disponibilidadActuatorYProteccionApi` | Disponibilidad / Madurez | **FAIL** | `0.125` | `/actuator/health` devolvió `text/html` (`/login`, sin Actuator `DI-03`) y `GET /api/v1/usuarios` sin auth devolvió **`200 OK`**. | **DEF-32** (`DI-03`) |

---

## 4. Resultados Detallados — Pruebas de Sistema / E2E (`PS-01` a `PS-10`)

Ejecución real con **Playwright `^1.50.0` + Google Chrome headless** sobre el sistema completo levantado (React `:3000` + Spring Boot `:8080` + PostgreSQL 16 `:5432`, duración total `28.6 s`): **`5 PASS (50.00%)`**, **`5 FAIL (50.00%)`**, **`0 ERROR`**.

Evidencia estructurada: [e2e-results.json](../../../e2e/e2e-results.json).

| ID | Escenario E2E en Navegador Real | Subcaracterística | Estado | Tiempo (ms) | Salida Real Verificada en Chrome | Defecto Confirmado |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| `PS-01` | Login bibliotecario (`ana@kalamo.org`), dashboard, `localStorage` y Logout | Madurez / Disponibilidad | **PASS** | `1,243` | Acceso al panel `"Sistema de Gestión de Biblioteca"`, sesión persistida y limpiada al salir. | — |
| `PS-02` | Rechazo de login inválido y acceso denegado a rol `USUARIO` | Madurez / Tolerancia | **PASS** | `1,368` | Mostró `"Email o contraseña incorrectos."` y `"Acceso denegado. Se requiere rol de Bibliotecario."`. | — |
| `PS-03` | CRUD completo de Autor (crear, listar, consultar detalle y eliminar) | Madurez | **PASS** | `1,592` | Autor creado, visible en lista, panel detalle abierto/cerrado y eliminado de UI y BD. | — |
| `PS-04` | CRUD completo de Editorial y Libro (crear, listar y eliminar) | Madurez | **PASS** | `2,571` | Editorial y Libro creados en cascada desde formularios React y libro eliminado limpiamente. | — |
| `PS-05` | Ciclo E2E de Préstamo (crear desde UI, listar y marcar devuelto) | Madurez | **PASS** | `1,767` | Préstamo registrado desde `FormularioPrestamo` y actualizado a `"Devuelto el ..."`. | — |
| `PS-06` | Recuperabilidad UI tras HTTP `409` al eliminar libro con préstamo activo | Recuperabilidad | **FAIL** | `3,880` | Mostró el mensaje 409 pero **`ListaLibros` destruyó toda la vista** (`heading "Lista de Libros"` desapareció del DOM). | **DEF-30** (`RE-03`) |
| `PS-07` | Doble clic rápido en *Guardar* de `FormularioPrestamo` (latencia `350 ms`) | Tolerancia / Recup. | **FAIL** | `2,772` | El botón `"Guardar"` permaneció habilitado (`disabled = false`) tras el 1er clic, permitiendo doble envío. | **DEF-29, DEF-01** (`TF-07`) |
| `PS-08` | Error de red en `/autores` dentro de `FormularioLibro` | Disponibilidad / Recup. | **FAIL** | `1,225` | Fallo de `/autores` abortó la carga de `/editoriales` (`1` sola opción vacía en `#editorialId`) y no existe botón `"Reintentar"`. | **DEF-19** (`DI-01, RE-03`) |
| `PS-09` | Contrato HTTP `409` en `FormularioUsuario` (correo duplicado `ana@kalamo.org`) | Tolerancia / Recup. | **FAIL** | `4,339` | Backend devolvió `409 {"mensaje":"El correo ya está registrado"}`, pero `FormularioUsuario` no lo mostró por leer `.message`. | **DEF-27** (`TF-06`) |
| `PS-10` | Eliminación de usuario con préstamo activo en `ListaUsuarios` | Tolerancia / Recup. | **FAIL** | `1,609` | `DELETE /api/v1/usuarios/{id}` respondió **HTTP `302`** (redirección `/error → /login`) en lugar de `409 Conflict`. | **DEF-25 + DEF-31** |

---

## 5. Nuevos Defectos Descubiertos en Integración y E2E (`DEF-31` y `DEF-32`)

Además de reconfirmar en BD real y navegador los defectos críticos de la línea base unitaria (`DEF-01`–`DEF-30`, documentados en [Informe_Resultados_Pruebas_Unitarias_Kalamo.md](./Informe_Resultados_Pruebas_Unitarias_Kalamo.md)), la ejecución de pruebas de integración y E2E reveló **2 nuevos defectos arquitectónicos críticos**:

| ID Defecto | Ticket Jira | Pruebas que lo Evidencian | Criterio Estático | Severidad | Archivo y Línea Responsable | Evidencia Real de Ejecución | Acción Correctiva Recomendada |
| :---: | :---: | :--- | :---: | :---: | :--- | :--- | :--- |
| **DEF-31** | **`SCRUM-95`** *(→ `SCRUM-83/84/88`)* | `PI-10, PI-12, PI-13, PI-19, PS-10` | `TF-02, TF-06` | **Crítica** | `SecurityConfig.java:51` + `GlobalExceptionHandler.java:107` | Cualquier excepción no capturada en `/api/v1/**` reenvía internamente a `/error`; como `SecurityConfig` no incluye `/error` en `permitAll()`, Spring Security responde **`302 Found → /login`** (o `200 OK` HTML `"Please sign in"` / `404` sobre `/login`), rompiendo el contrato REST para clientes HTTP y React. | Agregar `/error` a `permitAll()`, activar `@ExceptionHandler(Exception.class)` en `GlobalExceptionHandler` y configurar un `AuthenticationEntryPoint` REST que devuelva `401/500` JSON en `/api/**` sin redirigir a `/login`. |
| **DEF-32** | **`SCRUM-96`** *(→ `SCRUM-81/75`)* | `PI-20` | `DI-03` + Seguridad | **Crítica** | `pom.xml` + `SecurityConfig.java:51` | `GET /actuator/health` devolvió HTML de login (`spring-boot-starter-actuator` ausente) y `GET /api/v1/usuarios` sin autenticación devolvió **`200 OK`** por `.requestMatchers("/login", "/api/**").permitAll()`. | Incorporar `spring-boot-starter-actuator` exponiendo `/actuator/health` para monitoreo (`DI-03`) y proteger `/api/v1/**` (excepto `/api/v1/usuarios/login`) mediante autenticación stateless (JWT o sesión validada). |

---

## 6. Consolidado de Métricas de Confiabilidad (ISO/IEC 25010) y Gobernanza IA

| Indicador / KPI SQA | Valor Real Medido | Meta PACS / ISO | Estado |
| :--- | :---: | :---: | :---: |
| **Total casos dinámicos ejecutados (`PU + PI + PS`)** | **`85` (`55 + 20 + 10`)** | 100% del plan | Verde |
| **Tasa global de aprobación dinámica** | **`43.53%` (`37 / 85`)** | `≥ 90.00%` | Rojo |
| **Tasa de aprobación Unitarias / Integración / Sistema** | `45.45%` / `35.00%` / `50.00%` | `≥ 90.00%` | Rojo |
| **Total de defectos reales confirmados (Unit + Int + E2E)** | **`32` (`DEF-01`–`DEF-32`)** | `0` críticos abiertos | Rojo |
| **Cobertura Backend `CCLC` (JaCoCo — solo Unitarias)** | **`50.37%` (`338 / 671` líneas)** | `≥ 70.00%` (`AF-01`) | Rojo |
| **Cobertura Backend `CCLC` (JaCoCo — Unit + Integración)** | **`60.36%` (`405 / 671` líneas)** | `≥ 70.00%` (`AF-01`) | Rojo |
| **Cobertura Frontend (Jest — Lines / Statements)** | **`20.64%` / `20.70%`** | `≥ 70.00%` | Rojo |
| **Tasa de Rechazo de IA — Iteración 2 (`TR-IA-E2`)** | **`21.05%` (`8 / 38` casos)** | Control humano auditable (`10%–35%`) | Verde |
| **Modificaciones al código de producción del SUT** | **`0` archivos** | `0` | Verde |

---

## 7. Inventario de Artefactos Producidos en `freddybit/sqa-project`

1. **Especificación ISO/IEC/IEEE 29119 + Bitácora `TR-IA-E2`:** `docs/sqa/Especificacion_Casuistica_ISO29119_Kalamo.md`
2. **Suite de Integración Backend (20 casos, 3 clases):**
   * `backend/src/test/java/org/kalamo/backend/integration/PrestamoIntegrationTest.java` (`PI-01`–`PI-06`)
   * `backend/src/test/java/org/kalamo/backend/integration/LibroAutorEditorialIntegrationTest.java` (`PI-07`–`PI-13`)
   * `backend/src/test/java/org/kalamo/backend/integration/UsuarioYSeguridadIntegrationTest.java` (`PI-14`–`PI-20`)
3. **Suite de Sistema / E2E Playwright (10 casos):**
   * `e2e/package.json`, `e2e/playwright.config.js`, `e2e/tests/kalamo.e2e.spec.js` (`PS-01`–`PS-10`), `e2e/e2e-results.json`
4. **Evidencias de Cobertura JaCoCo (sin alterar `pom.xml`):**
   * `docs/sqa/evidencias/jacoco_backend_unit_coverage.csv`
   * `docs/sqa/evidencias/jacoco_backend_total_coverage.csv`
5. **Informe Integral de Pruebas Dinámicas:** `docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md`
