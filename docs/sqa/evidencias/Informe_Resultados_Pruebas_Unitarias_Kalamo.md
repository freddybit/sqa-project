# Informe Técnico de Resultados de Pruebas Unitarias de Confiabilidad — Sistema Kálamo

---

## 1. Encabezado y Resumen Ejecutivo

* **Proyecto / Sistema Bajo Prueba:** Sistema Kálamo (Backend Spring Boot 3.5.7 / Java 21 + Frontend React 19.2.0)
* **Ruta del Repositorio Auditado:** `c:\Users\Asus\Downloads\Sistema-Kalamo-main\Sistema-Kalamo-main`
* **Commit / Control de Versiones:** Repositorio descargado sin directorio `.git` (`git status` devolvió `fatal: not a git repository`; instantánea local auditada del archivo `Sistema-Kalamo-main`).
* **Fecha y Hora de Ejecución:** `2026-12-05 17:06:51 -04:00` (ejecución JVM fijada a `-Duser.timezone=UTC`, `2026-12-05T21:12–21:14Z`)
* **Marco Normativo:** IEEE Std 730-2014 (PACS), ISO/IEC/IEEE 29119-1:2022 (Pruebas), ISO/IEC/IEEE 15289:2019 (Documentación) e ISO/IEC 25010 (Confiabilidad: Madurez/Ausencia de fallos, Disponibilidad, Tolerancia a fallos y Recuperabilidad).
* **Regla de Auditoría Aplicada:** **Cero modificaciones al código fuente de producción** (`backend/src/main/**` y archivos productivos en `frontend/src/**`). Todos los fallos registrados corresponden a defectos reales del sistema actual.

### Estado de Compilación y Ejecución del Proyecto

| Componente | Comando Ejecutado | Resultado Real | Hallazgos de Compilación / Arranque |
| :--- | :--- | :--- | :--- |
| **Backend (`backend/`)** | `.\mvnw.cmd test-compile` | **`BUILD SUCCESS`** (`2.099 s`) | Compila sin errores bajo target Java 21 (`javac` JDK 24.0.1). Nota: `SecurityConfig.java` usa API deprecada (`DaoAuthenticationProvider`). Los 4 stubs previos en `backend/src/test/**` (`LibroControllerIntegrationTest`, `LibroServiceUnitTest`, y ambos `LibroServiceIntegrationTest`) no bloquearon la compilación y se dejaron intactos. |
| **Backend — Prueba de contexto (`BackendApplicationTests`)** | Ejecutado en línea base previa (`.\mvnw.cmd test`) | **`ERROR` (`1/1`)** | `BackendApplicationTests.contextLoads` falla por ausencia de PostgreSQL local en `localhost:5432/kalamodb` (`java.net.ConnectException: Connection refused: getsockopt`). Excluida de la suite unitaria aislada conforme a los criterios de aislamiento (H02). |
| **Frontend (`frontend/`)** | `npm.cmd ci` + `npm.cmd run build` | **`Compiled with warnings`** (`exit 0`, bundle `94.05 kB` JS / `1.52 kB` CSS) | `frontend/` carecía inicialmente de `node_modules/` (existía un `node_modules/` duplicado en la raíz del proyecto); tras `npm ci` dentro de `frontend/` (`1346` paquetes), el build de producción compiló con **4 warnings ESLint** (`FormularioAutor.jsx:45`, `FormularioEditorial.jsx:30`, `FormularioUsuario.jsx:38` por `react-hooks/exhaustive-deps` y `Login.jsx:10` por `no-unused-vars`). Además, al recolectar cobertura en Jest se detectaron **2 archivos legacy rotos** que no parsean (`src/page/common.js:36` con escape inválido `` \` `` y `src/page/prestamos.js:6` usando `await` fuera de función `async` — criterio `AF-05`). |

### Veredicto Global de Confiabilidad

> **VEREDICTO: NO CONFORME (ALTO RIESGO DE CONFIABILIDAD)**
>
> Sobre un total de **55 pruebas unitarias** ejecutadas de forma aislada en 3 ambientes, **25 pruebas aprobaron (`45.45%`)** y **30 pruebas fallaron confirmando defectos reales (`54.55%`: 28 `FAIL` + 2 `ERROR` por `NullPointerException`)**. Las 4 subcaracterísticas de Confiabilidad de ISO/IEC 25010 presentan incumplimientos críticos en reglas de negocio de préstamos, unboxing inseguro de `Long`, ausencia de Bean Validation, exposición de contraseñas, falta de paginación, manejador global de excepciones inactivo (`@ExceptionHandler` ausente) y ausencia de resiliencia/recuperación en la interfaz React.

---

## 2. Especificación Real del Ambiente de Pruebas

Datos capturados directamente mediante comandos de sistema en la estación de ejecución el `2026-12-05 17:06:51 -04:00`:

| Parámetro | Valor Real Capturado |
| :--- | :--- |
| **Sistema Operativo** | Microsoft Windows 11 Home `10.0.26300` (`64-bit`, `amd64`) |
| **Procesador (CPU)** | AMD Ryzen 7 7735HS with Radeon Graphics (`8` núcleos físicos / `16` hilos lógicos) |
| **Memoria RAM** | Total: `15.25 GB` \| Disponible al inicio de pruebas: `1.46 GB` |
| **JDK / JVM** | Java `24.0.1` (`2025-04-15`, Oracle Corporation, Java HotSpot 64-Bit Server VM `build 24.0.1+9-30`), compilación con `--release 21` |
| **Apache Maven** | Apache Maven `3.9.11` (vía Maven Wrapper `.\mvnw.cmd`) |
| **Spring Boot / Testing Backend** | Spring Boot `3.5.7`, JUnit 5 (`JUnitPlatformProvider`), Maven Surefire `3.5.4`, Mockito (`inline-mock-maker`), Hibernate Validator (`jakarta.validation`), MockMvc (`@WebMvcTest` + `@MockitoBean`) |
| **Node.js / npm** | Node.js `v24.18.0` \| npm `12.0.1` |
| **Testing Frontend** | `react-scripts 5.0.1` (Jest), `@testing-library/react ^16.3.0`, `@testing-library/jest-dom ^6.9.1`, `@testing-library/user-event ^13.5.0`, React `19.2.0` |
| **Zona Horaria del Sistema** | `Venezuela Standard Time` (`(UTC-04:00) Caracas`) — fijada explícitamente a **`UTC`** en ejecuciones Maven (`-Duser.timezone=UTC`) para control temporal (`TF-08`) |

### Estrategia de Aislamiento por Ambiente

* **Ambiente A — Backend Unitario Puro (44 pruebas):** JUnit 5 + `@ExtendWith(MockitoExtension.class)` con repositorios simulados (`@Mock` / `@InjectMocks`) y `Validation.buildDefaultValidatorFactory().getValidator()` standalone. Cero acceso a PostgreSQL (`localhost:5432`) y sin levantar contexto de Spring.
* **Ambiente B — Backend Capa Web / Slice (6 pruebas):** `@WebMvcTest`, `MockMvc`, `@MockitoBean` (Spring Boot 3.5.7) y `ObjectMapper`. Importa `SecurityConfig` (salvo en `DashboardControllerUnitTest`, donde se usa `@AutoConfigureMockMvc(addFilters = false)` para verificar la robustez directa de `DashboardController.dashboard(null)`), `GlobalExceptionHandler`, `RestResponseEntityExceptionHandler` y `LibroMapper`, con servicios mockeados y sin capa JPA ni BD.
* **Ambiente C — Frontend Unitario (5 pruebas):** Jest + React Testing Library sobre JSDOM dentro de `frontend/` (excluyendo el `node_modules/` duplicado en la raíz). `axios` y `services/api.js` se simulan en memoria (`jest.mock`), sin conexión a `localhost:8080`.

---

## 3. Métricas Consolidadas de Ejecución

### 3.1 Resumen General (55 Pruebas Unitarias)

| Métrica | Cantidad | Porcentaje |
| :--- | :---: | :---: |
| **Total de pruebas unitarias ejecutadas (`PU-01` a `PU-55`)** | **55** | **100.00%** |
| **Aprobadas (`PASS`)** | **25** | **45.45%** |
| **Fallidas por defecto confirmado (`FAIL`)** | **28** | **50.91%** |
| **Errores de ejecución por excepción no controlada (`ERROR`)** | **2** | **3.64%** |
| **Omitidas (`SKIPPED`)** | **0** | **0.00%** |
| **Total de defectos confirmados (`FAIL + ERROR`)** | **30** | **54.55%** |

### 3.2 Desglose por Capa Arquitectónica

| Capa Arquitectónica | Ambiente | Ejecutadas | `PASS` | `FAIL` | `ERROR` | Tasa Aprobación (%) | Defectos Confirmados (%) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Servicios (`*ServiceImpl`)** | A | 42 | 25 | 15 | 2 | 59.52% | 40.48% |
| **Entidades / DTOs (`Bean Validation`)** | A | 2 | 0 | 2 | 0 | 0.00% | 100.00% |
| **Controladores / Advice (`@WebMvcTest`)** | B | 6 | 0 | 6 | 0 | 0.00% | 100.00% |
| **Frontend React y cliente `api.js`** | C | 5 | 0 | 5 | 0 | 0.00% | 100.00% |
| **Total** | **A + B + C** | **55** | **25** | **28** | **2** | **45.45%** | **54.55%** |

### 3.3 Desglose por Subcaracterística de Confiabilidad (ISO/IEC 25010)

| Subcaracterística ISO/IEC 25010 | Pruebas Asociadas | Ejecutadas | `PASS` | `FAIL` | `ERROR` | Tasa Aprobación (%) | Defectos Confirmados (%) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Madurez / Ausencia de fallos** | `PU-01, 04, 05, 07, 14, 16, 17, 21–27, 30–32, 34–42` | 26 | 14 | 10 | 2 | 53.85% | 46.15% |
| **Disponibilidad** | `PU-43, 44, 45, 46` | 4 | 0 | 4 | 0 | 0.00% | 100.00% |
| **Tolerancia a fallos** | `PU-02, 03, 06, 08, 10, 11, 13, 15, 18–20, 28, 33, 47–52` | 19 | 10 | 9 | 0 | 52.63% | 47.37% |
| **Recuperabilidad** | `PU-09, 12, 29, 53, 54, 55` | 6 | 1 | 5 | 0 | 16.67% | 83.33% |
| **Total Confiabilidad** | **`PU-01` a `PU-55`** | **55** | **25** | **28** | **2** | **45.45%** | **54.55%** |

### 3.4 Cobertura de Código Medida

* **Backend (JaCoCo):** El archivo `backend/pom.xml` **no tiene configurado `jacoco-maven-plugin`**. En cumplimiento de la Regla Crítica 1 (no modificar código ni configuración de producción), no se alteró `pom.xml`; por tanto, no se generó reporte JaCoCo en el backend.
* **Frontend (Jest `--coverage` — medición real):**
  * **Global (`All files`):** `20.7%` Statements | `9.57%` Branches | `14.13%` Functions | `20.64%` Lines.
  * **Componentes auditados:**
    * `FormularioUsuario.jsx`: `75.86%` Stmts | `35.71%` Branch | `100%` Funcs | `75.00%` Lines
    * `FormularioPrestamo.jsx`: `71.15%` Stmts | `29.16%` Branch | `90.00%` Funcs | `71.42%` Lines
    * `ListaLibros.jsx`: `70.21%` Stmts | `66.66%` Branch | `46.15%` Funcs | `68.88%` Lines
    * `ListaPrestamos.jsx`: `49.05%` Stmts | `24.00%` Branch | `28.57%` Funcs | `50.00%` Lines
    * `FormularioLibro.jsx`: `43.90%` Stmts | `22.72%` Branch | `37.50%` Funcs | `45.00%` Lines
    * `services/api.js`: `14.74%` Stmts | `0%` Branch | `0%` Funcs | `14.74%` Lines
  * **Nota de cobertura frontend:** Babel/Jest no pudo instrumentar `src/page/common.js` ni `src/page/prestamos.js` por contener errores de sintaxis (`SyntaxError` en código muerto legacy).

---

## 4. Matriz Completa de Resultados (`PU-01` a `PU-55`)

| ID | Capa y Unidad | Subcaracterística ISO 25010 | Amb. | Datos de Entrada | Salida Esperada | Salida Real Obtenida | Estado | Tiempo (ms) | Hallazgo / Defecto Evidenciado |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| `PU-01` | Servicio: `PrestamoServiceImpl.crearPrestamo` | Madurez / Ausencia de fallos | A | `usuarioId=1L`, `libroId=7L` (`DISPONIBLE`), `2026-12-01` a `2026-12-15` | Guarda préstamo `devuelto=false` y ambas columnas de fecha fin iguales | Guardó préstamo con `devuelto=false`, `fechaFinEsperada == fechaDevolucionEsperada` | **PASS** | 4.0 | — |
| `PU-02` | Servicio: `PrestamoServiceImpl.crearPrestamo` | Tolerancia a fallos | A | `usuarioId=1L` (`Optional.empty()`) | Lanza `UsuarioNotFoundException`; no guarda | Lanzó `UsuarioNotFoundException`; `save()` no invocado | **PASS** | 6.0 | — |
| `PU-03` | Servicio: `PrestamoServiceImpl.crearPrestamo` | Tolerancia a fallos | A | `libroId=7L` (`Optional.empty()`) | Lanza `LibroNotFoundException`; no guarda | Lanzó `LibroNotFoundException`; `save()` no invocado | **PASS** | 5.0 | — |
| `PU-04` | Servicio: `PrestamoServiceImpl.crearPrestamo` | Madurez / Ausencia de fallos | A | Libro `id=7L` con `estado=PRESTADO` | Rechaza préstamo con excepción; no guarda | No lanzó excepción; permitió préstamo doble y guardó | **FAIL** | 4.0 | **DEF-01 (H03 / AF-03)** |
| `PU-05` | Servicio: `PrestamoServiceImpl.crearPrestamo` | Madurez / Ausencia de fallos | A | Préstamo válido sobre libro `DISPONIBLE` | Cambia estado del libro a `PRESTADO` | El libro permaneció en `DISPONIBLE` | **FAIL** | 3.0 | **DEF-02 (H03 / AF-03)** |
| `PU-06` | Servicio: `PrestamoServiceImpl.crearPrestamo` | Tolerancia a fallos | A | `fechaInicio=2026-12-01`, `fechaFinEsperada=2026-11-20` | Lanza `FechaInvalidaException`; no guarda | No lanzó excepción; guardó préstamo con fecha invertida | **FAIL** | 5.0 | **DEF-03 (H03 / AF-03)** |
| `PU-07` | Servicio: `PrestamoServiceImpl.marcarComoDevuelto` | Madurez / Ausencia de fallos | A | Préstamo activo `id=10L` | `devuelto=true` y `fechaDevolucion=LocalDate.now()` | Marcó `devuelto=true` y `fechaDevolucion=hoy` | **PASS** | 4.0 | — |
| `PU-08` | Servicio: `PrestamoServiceImpl.marcarComoDevuelto` | Tolerancia a fallos | A | Préstamo `id=10L` con `devuelto=true` | Lanza `PrestamoDevueltoException`; no guarda | Lanzó `PrestamoDevueltoException`; `save()` no invocado | **PASS** | 5.0 | — |
| `PU-09` | Servicio: `PrestamoServiceImpl.marcarComoDevuelto` | Recuperabilidad | A | Préstamo activo de libro `PRESTADO` | Regresa estado del libro a `DISPONIBLE` | El libro permaneció en `PRESTADO` | **FAIL** | 4.0 | **DEF-04 (H03 / AF-03)** |
| `PU-10` | Servicio: `PrestamoServiceImpl.actualizarFechaDevolucion` | Tolerancia a fallos | A | `nuevaFecha=2026-12-01` igual a `fechaInicio` | Lanza `FechaInvalidaException`; no guarda | Lanzó `FechaInvalidaException`; `save()` no invocado | **PASS** | 5.0 | — |
| `PU-11` | Servicio: `PrestamoServiceImpl.actualizarFechaDevolucion` | Tolerancia a fallos | A | Préstamo `id=10L` con `devuelto=true` | Lanza `PrestamoDevueltoException` | Lanzó `PrestamoDevueltoException` | **PASS** | 105.0 | — |
| `PU-12` | Servicio: `PrestamoServiceImpl.actualizarFechaDevolucion` | Recuperabilidad | A | `nuevaFecha=2026-12-20` (válida) | Actualiza `fechaFinEsperada` y `fechaDevolucionEsperada` | Ambas columnas actualizadas a `2026-12-20` | **PASS** | 2.0 | — |
| `PU-13` | Servicio: `PrestamoServiceImpl.eliminarPrestamo` | Tolerancia a fallos | A | `id=99L` (`existsById=false`) | Lanza excepción y no invoca `deleteById` | Lanzó `RuntimeException` y no invocó `deleteById` | **PASS** | 4.0 | — |
| `PU-14` | Servicio: `LibroServiceImpl.saveLibro` | Madurez / Ausencia de fallos | A | Autor `id=1L`, Editorial `id=2L`, título `"Ficciones"` | Guarda libro con autor y editorial resueltos | Guardó libro con `borges` y `planeta` | **PASS** | 8.0 | — |
| `PU-15` | Servicio: `LibroServiceImpl.saveLibro` | Tolerancia a fallos | A | Autor `id=999L` (`Optional.empty()`) | Lanza `AutorNotFoundException`; no guarda | Lanzó `AutorNotFoundException`; `save()` no invocado | **PASS** | 6.0 | — |
| `PU-16` | Servicio: `LibroServiceImpl.saveLibro` | Madurez / Ausencia de fallos | A | Título `"Ficciones"` + autor `borges` ya existente | Lanza `LibroAlreadyExistsException`; no guarda | Lanzó `LibroAlreadyExistsException`; `save()` no invocado | **PASS** | 7.0 | — |
| `PU-17` | Servicio: `LibroServiceImpl.saveLibro` | Madurez / Ausencia de fallos | A | Autor `id=1L`, Editorial `(id=null, name="Planeta")` | Resuelve editorial por nombre y guarda | Arrojó `NullPointerException` en `Editorial.getId().longValue()` (`L67`) | **ERROR** | 8.0 | **DEF-05 (H07 / AF-02)** |
| `PU-18` | Servicio: `LibroServiceImpl.updateLibro` | Tolerancia a fallos | A | `id=999L` (`Optional.empty()`) | Lanza `LibroNotFoundException`; no guarda | Lanzó `LibroNotFoundException`; `save()` no invocado | **PASS** | 9.0 | — |
| `PU-19` | Servicio: `LibroServiceImpl.findLibroById` | Tolerancia a fallos | A | `id=999L` (`Optional.empty()`) | Lanza `LibroNotFoundException` | Lanzó `LibroNotFoundException` | **PASS** | 7.0 | — |
| `PU-20` | Servicio: `LibroServiceImpl.deleteLibro` | Tolerancia a fallos | A | `id=999L` (`existsById=false`) | Lanza `LibroNotFoundException` y no invoca `deleteById` | No lanzó excepción; invocó `deleteById(999L)` directamente | **FAIL** | 66.0 | **DEF-06 (H13 / TF-01)** |
| `PU-21` | Servicio: `UsuarioServiceImpl.crearUsuario` | Madurez / Ausencia de fallos | A | Datos válidos (`Ana Pérez`, `clave1234`, `usuario`, `2000-05-10`) | Password cifrada (`HASH`), rol `USUARIO`, `activo=true` | Guardó con `HASH`, `RolUsuario.USUARIO`, `activo=true` | **PASS** | 12.0 | — |
| `PU-22` | Servicio: `UsuarioServiceImpl.crearUsuario` | Madurez / Ausencia de fallos | A | `email="ana@kalamo.com"` (`existsByEmail=true`) | Lanza `CorreoYaRegistradoException`; no guarda | Lanzó `CorreoYaRegistradoException`; `save()` no invocado | **PASS** | 4.0 | — |
| `PU-23` | Servicio: `UsuarioServiceImpl.crearUsuario` | Madurez / Ausencia de fallos | A | `password="abcdefgh"` (sin números) | Lanza `PasswordInseguraException`; no guarda | Lanzó `PasswordInseguraException`; `save()` no invocado | **PASS** | 2.0 | — |
| `PU-24` | Servicio: `UsuarioServiceImpl.crearUsuario` | Madurez / Ausencia de fallos | A | `fechaNacimiento = hoy - 17 años` | Lanza `UsuarioMenorDeEdadException`; no guarda | Lanzó `UsuarioMenorDeEdadException`; `save()` no invocado | **PASS** | 11.0 | — |
| `PU-25` | Servicio: `UsuarioServiceImpl.crearUsuario` | Madurez / Ausencia de fallos | A | `fechaNacimiento = hoy - 18 años` (límite) | Aceptado sin excepción | Aceptó y guardó usuario | **PASS** | 6.0 | — |
| `PU-26` | Servicio: `UsuarioServiceImpl.crearUsuario` | Madurez / Ausencia de fallos | A | `nombreCompleto=" "`, `email=null` | Lanza `DatosObligatoriosIncompletosException`; no guarda | Lanzó `DatosObligatoriosIncompletosException`; `save()` no invocado | **PASS** | 40.0 | — |
| `PU-27` | Servicio: `UsuarioServiceImpl.crearUsuario` | Madurez / Ausencia de fallos | A | `rol="ADMIN"` | Lanza `RolInvalidoException` | Lanzó `RolInvalidoException` | **PASS** | 3.0 | — |
| `PU-28` | Servicio: `UsuarioServiceImpl.eliminarUsuario` | Tolerancia a fallos | A | Usuario `1L` con préstamos pendientes (`true`) | Lanza `UsuarioConPrestamosPendientesException`; no borra | Lanzó `UsuarioConPrestamosPendientesException`; `delete()` no invocado | **PASS** | 5.0 | — |
| `PU-29` | Servicio: `UsuarioServiceImpl.eliminarUsuario` | Recuperabilidad | A | Usuario `1L` sin préstamos pendientes (`false`) | Baja lógica (`activo=false`), sin `delete()` | Ejecutó borrado físico (`delete()`) dejando `activo=true` | **FAIL** | 5.0 | **DEF-07 (AF-03 / RE)** |
| `PU-30` | Servicio: `UsuarioServiceImpl.findById` | Madurez / Ausencia de fallos | A | `id=999L` (`Optional.empty()`) | Lanza `UsuarioNotFoundException` en vez de `null` | Devolvió `null` sin lanzar excepción | **FAIL** | 4.0 | **DEF-08 (AF-02)** |
| `PU-31` | Servicio: `AutorServiceImpl.crearAutor` | Madurez / Ausencia de fallos | A | `nombre="Jorge Luis Borges"` (ya existe) | Lanza `AutorYaExisteException`; no guarda | Lanzó `AutorYaExisteException`; `save()` no invocado | **PASS** | 4.0 | — |
| `PU-32` | Servicio: `AutorServiceImpl.actualizarAutor` | Madurez / Ausencia de fallos | A | Autor `id=2L` intenta usar nombre del autor `id=1L` | Lanza `AutorYaExisteException`; no guarda | Lanzó `AutorYaExisteException`; `save()` no invocado | **PASS** | 1046.0 | — |
| `PU-33` | Servicio: `AutorServiceImpl.findById` | Tolerancia a fallos | A | `id=999L` (`Optional.empty()`) | Lanza `AutorNotFoundException` en vez de `null` | Devolvió `null` sin lanzar excepción | **FAIL** | 12.0 | **DEF-09 (AF-02 / TF-01)** |
| `PU-34` | Servicio: `EditorialServiceImpl.updateEditorial` | Madurez / Ausencia de fallos | A | `id=2L`, `name="Planeta Venezuela"`, `country=""` | Actualiza nombre y conserva `country="España"` | Actualizó nombre a `"Planeta Venezuela"` y conservó `"España"` | **PASS** | 64.0 | — |
| `PU-35` | Servicio: `EditorialServiceImpl.updateEditorial` | Madurez / Ausencia de fallos | A | `id=999L` (`Optional.empty()`) | Lanza `EditorialNotFoundException`; no guarda | Lanzó `java.util.NoSuchElementException` por `.findById(id).get()` | **FAIL** | 6.0 | **DEF-10 (AF-02)** |
| `PU-36` | Servicio: `PrestamoServiceImpl.crearPrestamo` | Madurez / Ausencia de fallos | A | Libro `id=7L` con `estado=MANTENIMIENTO` | Lanza excepción de dominio (`IllegalStateException`); no guarda | No lanzó excepción; guardó préstamo de libro en mantenimiento | **FAIL** | 4.0 | **DEF-11 (H03 / AF-03)** |
| `PU-37` | Servicio: `LibroServiceImpl.updateLibro` | Madurez / Ausencia de fallos | A | `id=10L`, editorial `(id=null, name="Planeta")` | Resuelve editorial por nombre sin NPE y guarda | Arrojó `NullPointerException` en `Editorial.getId().longValue()` (`L132`) | **ERROR** | 6.0 | **DEF-12 (H07 / AF-02)** |
| `PU-38` | Servicio: `LibroServiceImpl.updateLibro` | Madurez / Ausencia de fallos | A | `id=10L` cambia a `"Ficciones"` + `borges` (ya existe en `id=5L`) | Lanza `LibroAlreadyExistsException`; no guarda | No lanzó excepción; guardó libro duplicado | **FAIL** | 7.0 | **DEF-13 (AF-03)** |
| `PU-39` | DTO (Bean Validation): `CrearAutorRequest`, `CrearLibroRequest` | Madurez / Ausencia de fallos | A | `fechaNacimiento="ayer"`, `fechaFallecimiento="1800-01-01"`, `anioPublicacion=-500` y `2099` | Violaciones no vacías en los 3 casos | `0` violaciones en los 3 casos | **FAIL** | 86.0 | **DEF-14 (H16 / AF-04)** |
| `PU-40` | DTO (Bean Validation): `CrearUsuarioRequest` | Madurez / Ausencia de fallos | A | `email="correo-sin-arroba"` | Violación `@Email` sobre campo `email` | `0` violaciones (`CrearUsuarioRequest` sin anotaciones Bean Validation) | **FAIL** | 30.0 | **DEF-15 (H11 / AF-04)** |
| `PU-41` | Controlador: `UsuarioController.loginUsuario` | Madurez / Ausencia de fallos | B | `POST /api/v1/usuarios/login` con usuario `activo=false` y password válida | HTTP `401` o `403`, nunca `200` | Respondió HTTP `200 OK` devolviendo objeto usuario con `activo:false` | **FAIL** | 166.0 | **DEF-16 (H23 / AF-03)** |
| `PU-42` | Controlador: `UsuarioController.obtenerTodos` y `obtenerPorId` | Madurez / Ausencia de fallos | B | `GET /api/v1/usuarios` y `GET /api/v1/usuarios/1` | JSON sin clave `"password"` y sin mutar entidad original | `GET /usuarios` expuso hash BCrypt; `GET /usuarios/1` incluyó `"password":null` y mutó la entidad con `setPassword(null)` | **FAIL** | 44.0 | **DEF-17 (H06 / AF-06)** |
| `PU-43` | Cliente HTTP Frontend: `services/api.js` | Disponibilidad | C | `REACT_APP_API_URL='https://api.kalamo.test/api/v1'` | `timeout > 0` y `baseURL` desde variable de entorno | `timeout: undefined` y `baseURL` hardcodeado a `'http://localhost:8080/api/v1'` | **FAIL** | 5.0 | **DEF-18 (DI-01 / DI-04)** |
| `PU-44` | Componente Frontend: `FormularioLibro` | Disponibilidad | C | `getAutores()` rechaza con `ECONNABORTED`; `getEditoriales()` resuelve `Planeta` | Error recuperable con botón "Reintentar" y carga parcial sin abortar editoriales | Sin botón "Reintentar" y abortó la carga secuencial de `getEditoriales()` | **FAIL** | 77.0 | **DEF-19 (DI-01 / RE-03)** |
| `PU-45` | Controlador: `DashboardController.dashboard` | Disponibilidad | B | `GET /dashboard` con `auth == null` | Redirección `302` o `401` sin NPE | Lanzó `NullPointerException` en `auth.getAuthorities()` (`L13`) | **FAIL** | 629.0 | **DEF-20 (H24 / AF-05)** |
| `PU-46` | Controlador: `LibroController.listar` | Disponibilidad | B | `GET /api/v1/libros?page=0&size=20` (500 libros) | Objeto paginado (`content.length==20`, `totalElements==500`) | Ignoró parámetros y devolvió array JSON ilimitado de `500` elementos | **FAIL** | 60.0 | **DEF-21 (H15 / DI-02)** |
| `PU-47` | Servicio: `PrestamoServiceImpl` (`crearPrestamo`, `actualizarFechaDevolucion`) | Tolerancia a fallos | A | `fechaInicio=null`, `fechaFin=null`, `fechaFin==fechaInicio`, `nuevaFecha=null` y pasada | Excepción controlada de dominio en los 5 casos; nunca NPE ni `save()` | Aceptó nulos/iguales/pasada en 4 casos llamando `save()` y lanzó `NullPointerException` en `actualizarFechaDevolucion(10L, null)` (`L86`) | **FAIL** | 12.0 | **DEF-22 (H11 / AF-02, AF-04)** |
| `PU-48` | Servicio: `AutorServiceImpl` (`actualizarAutor`, `deleteAutor`) | Tolerancia a fallos | A | `actualizarAutor(999L, req)` y `deleteAutor(999L)` con `id` inexistente | Ambos lanzan `AutorNotFoundException` y no invocan `deleteById` | `actualizarAutor` lanzó `RuntimeException` genérica; `deleteAutor` no lanzó excepción e invocó `deleteById(999L)` | **FAIL** | 26.0 | **DEF-23 (H10, H13 / TF-01)** |
| `PU-49` | Servicio: `LibroServiceImpl.saveLibro` | Tolerancia a fallos | A | `autorRepository.findByNombre("Borges")` lanza `IncorrectResultSizeDataAccessException(1, 2)` | Traduce a conflicto de dominio sin exponer excepción de infraestructura | Dejó escapar `IncorrectResultSizeDataAccessException` sin captura ni traducción | **FAIL** | 12.0 | **DEF-24 (TF-04)** |
| `PU-50` | Controlador + Advice: `GlobalExceptionHandler` | Tolerancia a fallos | B | `AutorNotFoundException`, `LibroAlreadyExistsException`, `UsuarioConPrestamosPendientesException`, `RuntimeException("BD caída")` | `404`, `409`, `409`, `500` controlado con contrato JSON único | Las 4 excepciones escaparon sin manejador activo (`handleUnexpected` sin `@ExceptionHandler`, manejador de usuario comentado y excepciones de libro/autor sin handler) | **FAIL** | 57.0 | **DEF-25 (H08, H09, H14 / TF-01, TF-02, TF-06)** |
| `PU-51` | Controladores: `EditorialController`, `PrestamoController` | Tolerancia a fallos | B | `POST /api/v1/editoriales` con `{"id":2,...}`; `POST /api/v1/prestamos` con `{}` | Caso A: `201`/`400` sin inyectar `id=2`; Caso B: `400 Bad Request` | Caso A respondió HTTP `200` pasando `id=2` al servicio; Caso B respondió HTTP `201` aceptando `{}` sin `@Valid` | **FAIL** | 413.0 | **DEF-26 (H11, H12 / AF-04)** |
| `PU-52` | Componentes Frontend: `ListaPrestamos`, `FormularioUsuario` | Tolerancia a fallos | C | `ListaPrestamos` con `libro:null, usuario:null`; `FormularioUsuario` con HTTP `409 {"mensaje":"El correo ya está registrado"}` | Sin `TypeError` y muestra mensaje exacto del servidor | `ListaPrestamos` lanzó `TypeError: Cannot read properties of null (reading 'titulo')`; `FormularioUsuario` mostró `'No se pudo guardar el usuario. Revisa los campos.'` | **FAIL** | 85.0 | **DEF-27 (TF-06)** |
| `PU-53` | Servicio: `PrestamoServiceImpl.eliminarPrestamo` | Recuperabilidad | A | `id=10L` activo (`devuelto=false`, libro `PRESTADO`) | Impide borrado destructivo o libera libro a `DISPONIBLE` | Borró físicamente el préstamo dejando el libro bloqueado en `PRESTADO` | **FAIL** | 5.0 | **DEF-28 (RE-01 / TF-04)** |
| `PU-54` | Componente Frontend: `FormularioPrestamo` | Recuperabilidad | C | 2 clics rápidos consecutivos en "Guardar" con `crearPrestamo` pendiente | Botón `disabled=true` y `crearPrestamo` llamado `1` vez | Botón permaneció habilitado y `crearPrestamo` se invocó **2 veces** | **FAIL** | 81.0 | **DEF-29 (TF-07)** |
| `PU-55` | Componente Frontend: `ListaLibros` | Recuperabilidad | C | `deleteLibro(7)` rechaza con HTTP `409 {"mensaje":"El libro tiene préstamos activos"}` | Muestra error manteniendo visible la tabla y botones para reintentar | Reemplazó toda la vista por un único `<p>` rojo ocultando la lista y botones | **FAIL** | 56.0 | **DEF-30 (RE-03)** |

---

## 5. Catálogo de Defectos Confirmados por Ejecución (30 Defectos)

| ID Defecto | Prueba | Hallazgo / Criterio | Severidad | Archivo y Línea Responsable | Mensaje Exacto de Aserción / Excepción (JUnit / Jest) | Acción Correctiva Recomendada |
| :--- | :---: | :--- | :---: | :--- | :--- | :--- |
| **DEF-01** | `PU-04` | H03 / AF-03 | Crítica | `PrestamoServiceImpl.java:40` | `Expected java.lang.RuntimeException to be thrown, but nothing was thrown.` | Validar `libro.getEstado() != EstadoLibro.DISPONIBLE` antes de crear préstamo y lanzar excepción de negocio (409). |
| **DEF-02** | `PU-05` | H03 / AF-03 | Crítica | `PrestamoServiceImpl.java:42-50` | `expected: <PRESTADO> but was: <DISPONIBLE>` | Actualizar `libro.setEstado(EstadoLibro.PRESTADO)` y persistirlo en transacción `@Transactional`. |
| **DEF-03** | `PU-06` | H03 / AF-03 | Crítica | `PrestamoServiceImpl.java:40-49` | `Expected org.kalamo.backend.exception.FechaInvalidaException to be thrown, but nothing was thrown.` | Validar `!fechaFinEsperada.isAfter(fechaInicio)` y lanzar `FechaInvalidaException`. |
| **DEF-04** | `PU-09` | H03 / AF-03 | Crítica | `PrestamoServiceImpl.java:110-121` | `expected: <DISPONIBLE> but was: <PRESTADO>` | Al marcar préstamo como devuelto, restaurar `prestamo.getLibro().setEstado(EstadoLibro.DISPONIBLE)` y guardar libro en `@Transactional`. |
| **DEF-05** | `PU-17` | H07 / AF-02 | Crítica | `LibroServiceImpl.java:67` | `java.lang.NullPointerException: Cannot invoke "java.lang.Long.longValue()" because the return value of "org.kalamo.backend.entity.Editorial.getId()" is null` | Reemplazar `getId() != 0L` por `getId() != null && getId() != 0L`. |
| **DEF-06** | `PU-20` | H13 / TF-01 | Mayor | `LibroServiceImpl.java:154-156` | `Expected org.kalamo.backend.exception.LibroNotFoundException to be thrown, but nothing was thrown.` | Verificar `if (!libroRepository.existsById(id)) throw new LibroNotFoundException(...)` antes de `deleteById(id)`. |
| **DEF-07** | `PU-29` | AF-03 / RE | Mayor | `UsuarioServiceImpl.java:128` | `expected: <false> but was: <true>` | Reemplazar borrado físico `usuarioRepository.delete(usuario)` por baja lógica (`usuario.setActivo(false); usuarioRepository.save(usuario);`). |
| **DEF-08** | `PU-30` | AF-02 | Mayor | `UsuarioServiceImpl.java:108-110` | `Expected org.kalamo.backend.exception.UsuarioNotFoundException to be thrown, but nothing was thrown.` | Usar `.orElseThrow(() -> new UsuarioNotFoundException(...))` en lugar de `.orElse(null)`. |
| **DEF-09** | `PU-33` | AF-02 / TF-01 | Mayor | `AutorServiceImpl.java:78-80` | `Expected org.kalamo.backend.exception.AutorNotFoundException to be thrown, but nothing was thrown.` | Lanzar `AutorNotFoundException` cuando `findById(id)` retorne vacío. |
| **DEF-10** | `PU-35` | AF-02 | Crítica | `EditorialServiceImpl.java:33` | `Unexpected exception type thrown, expected: <EditorialNotFoundException> but was: <java.util.NoSuchElementException>` | Reemplazar `.findById(id).get()` por `.orElseThrow(() -> new EditorialNotFoundException(...))`. |
| **DEF-11** | `PU-36` | H03 / AF-03 | Crítica | `PrestamoServiceImpl.java:37-50` | `Expected java.lang.IllegalStateException to be thrown, but nothing was thrown.` | Rechazar préstamos cuando `libro.getEstado()` sea `MANTENIMIENTO` o distinto de `DISPONIBLE`. |
| **DEF-12** | `PU-37` | H07 / AF-02 | Crítica | `LibroServiceImpl.java:132` | `java.lang.NullPointerException: Cannot invoke "java.lang.Long.longValue()" because the return value of "org.kalamo.backend.entity.Editorial.getId()" is null` | Corregir unboxing nulo en `updateLibro` (`getId() != null && getId() != 0L`). |
| **DEF-13** | `PU-38` | AF-03 | Mayor | `LibroServiceImpl.java:95-151` | `Expected org.kalamo.backend.exception.LibroAlreadyExistsException to be thrown, but nothing was thrown.` | Validar unicidad `(titulo, autor)` en `updateLibro` excluyendo el propio `id` antes de guardar. |
| **DEF-14** | `PU-39` | H16 / AF-04 | Mayor | `CrearAutorRequest.java:12-15`, `CrearLibroRequest.java:21-22` | `CrearAutorRequest aceptó fechaNacimiento='ayer' y fechaFallecimiento='1800-01-01' sin violaciones`; `CrearLibroRequest aceptó anioPublicacion=-500 y 2099 sin violaciones` | Tipar fechas como `LocalDate` con `@PastOrPresent` + validador cruzado nacimiento/fallecimiento, y anotar `anioPublicacion` con `@Min(1450)` y límite al año actual. |
| **DEF-15** | `PU-40` | H11 / AF-04 | Mayor | `CrearUsuarioRequest.java:5-12` | `CrearUsuarioRequest aceptó email='correo-sin-arroba' sin violación @Email (violaciones encontradas: 0)` | Agregar `@NotBlank`, `@Email`, `@NotNull` en `CrearUsuarioRequest` y `@Valid` en `UsuarioController`. |
| **DEF-16** | `PU-41` | H23 / AF-03 | Crítica | `UsuarioController.java:64-70` | `Login de usuario con activo=false debía responder 401 o 403, pero respondió HTTP 200 con body: {..., "activo":false}` | Verificar `usuario.isActivo()` en `loginUsuario` y retornar HTTP `403 Forbidden` si la cuenta está inactiva. |
| **DEF-17** | `PU-42` | H06 / AF-06 | Crítica | `UsuarioController.java:35-49` | `GET /api/v1/usuarios expuso el campo 'password'`; `GET /api/v1/usuarios/1 expuso la clave 'password'` y `mutó la entidad original en memoria con setPassword(null)` | Crear un DTO `UsuarioResponse` sin campo `password` y usarlo en `obtenerTodos`, `obtenerPorId` y `loginUsuario` sin mutar la entidad JPA. |
| **DEF-18** | `PU-43` | DI-01 / DI-04 | Mayor | `frontend/src/services/api.js:3-8` | `api.defaults.timeout debe ser un entero positivo > 0, pero fue: undefined`; `baseURL está hardcodeado a: 'http://localhost:8080/api/v1'` | Configurar `timeout: 10000` y `baseURL: process.env.REACT_APP_API_URL \|\| 'http://localhost:8080/api/v1'`. |
| **DEF-19** | `PU-44` | DI-01 / RE-03 | Mayor | `FormularioLibro.jsx:40-50, 126` | `FormularioLibro no renderizó botón/opción de "Reintentar" tras timeout`; `abortó también la carga de getEditoriales()` | Usar `Promise.allSettled([getAutores(), getEditoriales()])`, gestionar estado `loading` y mostrar botón "Reintentar". |
| **DEF-20** | `PU-45` | H24 / AF-05 | Crítica | `DashboardController.java:12-18` | `DashboardController.dashboard(null) lanzó excepción no controlada (java.lang.NullPointerException: Cannot invoke "Authentication.getAuthorities()" because "auth" is null)` | Validar `if (auth == null) return "redirect:/login";` o eliminar la ruta muerta heredada. |
| **DEF-21** | `PU-46` | H15 / DI-02 | Mayor | `LibroController.java:38-41`, `LibroServiceImpl.java:35-37` | `GET /api/v1/libros?page=0&size=20 ignoró la paginación y devolvió un array sin límite de tamaño 500` | Aceptar `Pageable` (`@PageableDefault(size = 20)`) y devolver `Page<LibroResponse>` desde `libroRepository.findAll(pageable)`. |
| **DEF-22** | `PU-47` | H11 / AF-02, AF-04 | Crítica | `PrestamoServiceImpl.java:40-50, 86` | `crearPrestamo` aceptó `fechaInicio=null`, `fechaFin=null` y `fechaFin==fechaInicio` llamando `save()`; `actualizarFechaDevolucion(10L, null)` lanzó `NullPointerException`; aceptó fecha pasada | Validar nulidad de fechas (`DatosObligatoriosIncompletosException`) y rango (`nuevaFecha.isAfter(fechaInicio)` y `!nuevaFecha.isBefore(LocalDate.now())`). |
| **DEF-23** | `PU-48` | H10, H13 / TF-01 | Mayor | `AutorServiceImpl.java:41, 73-75` | `actualizarAutor(999L)` lanzó `java.lang.RuntimeException` (esperado `AutorNotFoundException`); `deleteAutor(999L)` no lanzó excepción e invocó `deleteById(999L)` | Usar `AutorNotFoundException` (convertida a `RuntimeException` o manejada) en ambos métodos y validar `existsById(id)` antes de eliminar. |
| **DEF-24** | `PU-49` | TF-04 | Mayor | `LibroServiceImpl.java:53` | `La excepción de infraestructura IncorrectResultSizeDataAccessException escapó sin ser capturada ni traducida a excepción controlada de dominio` | Agregar restricción `UNIQUE` en columna `autores.nombre` en BD y capturar/traducir `IncorrectResultSizeDataAccessException` en el servicio. |
| **DEF-25** | `PU-50` | H08, H09, H14 / TF-01, TF-02, TF-06 | Crítica | `GlobalExceptionHandler.java:87-116` | `(1) AutorNotFoundException`, `(2) LibroAlreadyExistsException`, `(3) UsuarioConPrestamosPendientesException` y `(4) RuntimeException` escaparon sin manejador activo (`@ExceptionHandler` ausente en `handleUnexpected`) | Activar `@ExceptionHandler(Exception.class)` en `handleUnexpected` (con logger SLF4J), descomentar manejadores de usuario, añadir handlers para `AutorNotFoundException`/`LibroAlreadyExistsException` y unificar el contrato JSON (`ProblemDetail` o `{mensaje}`). |
| **DEF-26** | `PU-51` | H11, H12 / AF-04 | Crítica | `EditorialController.java:33`, `PrestamoController.java:30`, `CrearPrestamoRequest.java:8-13` | `POST /api/v1/editoriales` respondió HTTP `200` y pasó `id=2` directo al servicio (Mass Assignment); `POST /api/v1/prestamos` con `{}` respondió HTTP `201` | Usar DTO `CrearEditorialRequest` sin campo `id` retornando `201 Created`; anotar `CrearPrestamoRequest` con `@NotNull` y `PrestamoController.crearPrestamo` con `@Valid`. |
| **DEF-27** | `PU-52` | TF-06 | Crítica | `ListaPrestamos.jsx:92-93`, `FormularioUsuario.jsx:68` | `Caso A: TypeError: Cannot read properties of null (reading 'titulo')`; `Caso B: debía mostrar 'El correo ya está registrado', pero mostró 'No se pudo guardar el usuario. Revisa los campos.'` | Usar encadenamiento opcional (`prestamo.libro?.titulo ?? 'Sin libro'`) en `ListaPrestamos` y leer `err.response?.data?.mensaje \|\| err.response?.data?.message` en `FormularioUsuario`. |
| **DEF-28** | `PU-53` | RE-01 / TF-04 | Crítica | `PrestamoServiceImpl.java:97-102` | `eliminarPrestamo borró físicamente un préstamo activo (devuelto=false) dejando el libro bloqueado en estado PRESTADO` | Impedir borrado físico de préstamos activos (`!prestamo.isDevuelto()`) o liberar el libro a `DISPONIBLE` atómicamente con `@Transactional`. |
| **DEF-29** | `PU-54` | TF-07 | Mayor | `FormularioPrestamo.jsx:77-112, 148` | `El botón "Guardar" no quedó disabled=true tras el primer clic`; `api.crearPrestamo debía invocarse 1 vez, pero fue invocado 2 veces` | Añadir estado `isSubmitting` en `FormularioPrestamo`, bloquear `handleSubmit` si ya está enviando y deshabilitar `<button disabled={isSubmitting}>`. |
| **DEF-30** | `PU-55` | RE-03 | Mayor | `ListaLibros.jsx:64` | `ListaLibros reemplazó toda la vista por un único <p> de error (línea 64), ocultando la lista de libros y todos los controles de acción/reintento` | Mostrar un banner de error no destructivo dentro de la vista principal manteniendo visible la lista y permitiendo reintentar o cerrar el aviso. |

---

## 6. Evidencias de Ejecución (Logs Reales y Reportes XML)

### 6.1 Log Real — Ambiente A (Maven Surefire: Servicios y Bean Validation)

Comando ejecutado en `backend/`:
```powershell
.\mvnw.cmd test "-Dtest=*ServiceImplTest,*ValidationUnitTest" "-Duser.timezone=UTC"
```

Resumen real de consola:
```text
[INFO] Running org.kalamo.backend.service.AutorServiceImplTest
[ERROR] Tests run: 4, Failures: 2, Errors: 0, Skipped: 0, Time elapsed: 1.120 s <<< FAILURE! -- in org.kalamo.backend.service.AutorServiceImplTest
[INFO] Running org.kalamo.backend.service.EditorialServiceImplTest
[ERROR] Tests run: 2, Failures: 1, Errors: 0, Skipped: 0, Time elapsed: 0.073 s <<< FAILURE! -- in org.kalamo.backend.service.EditorialServiceImplTest
[INFO] Running org.kalamo.backend.service.LibroServiceImplTest
[ERROR] Tests run: 10, Failures: 3, Errors: 2, Skipped: 0, Time elapsed: 0.147 s <<< FAILURE! -- in org.kalamo.backend.service.LibroServiceImplTest
[INFO] Running org.kalamo.backend.service.PrestamoServiceImplTest
[ERROR] Tests run: 16, Failures: 7, Errors: 0, Skipped: 0, Time elapsed: 0.189 s <<< FAILURE! -- in org.kalamo.backend.service.PrestamoServiceImplTest
[INFO] Running org.kalamo.backend.service.UsuarioServiceImplTest
[ERROR] Tests run: 10, Failures: 2, Errors: 0, Skipped: 0, Time elapsed: 0.104 s <<< FAILURE! -- in org.kalamo.backend.service.UsuarioServiceImplTest
[INFO] Running org.kalamo.backend.validation.DtoBeanValidationUnitTest
[ERROR] Tests run: 2, Failures: 2, Errors: 0, Skipped: 0, Time elapsed: 0.536 s <<< FAILURE! -- in org.kalamo.backend.validation.DtoBeanValidationUnitTest

[ERROR] Errors:
[ERROR]   LibroServiceImplTest.saveLibro_editorialSoloPorNombre_guardaLibro:117 » NullPointer Cannot invoke "java.lang.Long.longValue()" because the return value of "org.kalamo.backend.entity.Editorial.getId()" is null
[ERROR]   LibroServiceImplTest.updateLibro_editorialSoloPorNombre_guardaSinNpe:176 » NullPointer Cannot invoke "java.lang.Long.longValue()" because the return value of "org.kalamo.backend.entity.Editorial.getId()" is null
[INFO]
[ERROR] Tests run: 44, Failures: 17, Errors: 2, Skipped: 0
[INFO] BUILD FAILURE
[INFO] Total time:  8.534 s
[INFO] Finished at: 2026-12-05T21:12:27Z
```

### 6.2 Log Real — Ambiente B (Maven Surefire: Capa Web `@WebMvcTest`)

Comando ejecutado en `backend/`:
```powershell
.\mvnw.cmd test "-Dtest=*ControllerUnitTest" "-Duser.timezone=UTC"
```

Resumen real de consola:
```text
[INFO] Running org.kalamo.backend.controller.DashboardControllerUnitTest
[ERROR] Tests run: 1, Failures: 1, Errors: 0, Skipped: 0, Time elapsed: 3.259 s <<< FAILURE!
[INFO] Running org.kalamo.backend.controller.EditorialYPrestamoControllerUnitTest
[ERROR] Tests run: 1, Failures: 1, Errors: 0, Skipped: 0, Time elapsed: 1.288 s <<< FAILURE!
[INFO] Running org.kalamo.backend.controller.GlobalExceptionHandlerControllerUnitTest
[ERROR] Tests run: 1, Failures: 1, Errors: 0, Skipped: 0, Time elapsed: 0.626 s <<< FAILURE!
[INFO] Running org.kalamo.backend.controller.LibroControllerUnitTest
[ERROR] Tests run: 1, Failures: 1, Errors: 0, Skipped: 0, Time elapsed: 0.440 s <<< FAILURE!
[INFO] Running org.kalamo.backend.controller.UsuarioControllerUnitTest
[ERROR] Tests run: 2, Failures: 2, Errors: 0, Skipped: 0, Time elapsed: 0.564 s <<< FAILURE!

[INFO]
[ERROR] Tests run: 6, Failures: 6, Errors: 0, Skipped: 0
[INFO] BUILD FAILURE
[INFO] Total time:  9.044 s
[INFO] Finished at: 2026-12-05T21:13:03Z
```

### 6.3 Log Real — Ambiente C (Jest + React Testing Library + Coverage)

Comando ejecutado en `frontend/`:
```powershell
npm.cmd test -- --watchAll=false --verbose --coverage
```

Resumen real de consola:
```text
FAIL src/__tests__/confiabilidad.test.js
  Suite de Pruebas Unitarias de Confiabilidad ISO/IEC 25010 — Frontend (Ambiente C)
    × PU-43 DEFECTO (Disponibilidad/DI-01,DI-04): api.js define timeout > 0 y lee baseURL desde process.env.REACT_APP_API_URL (5 ms)
    × PU-44 DEFECTO (Disponibilidad/DI-01): FormularioLibro ante timeout ECONNABORTED en getAutores muestra error recuperable con opción de reintentar sin congelar la vista (77 ms)
    × PU-52 DEFECTO (Tolerancia/TF-06): ListaPrestamos soporta libro/usuario null sin TypeError y FormularioUsuario muestra el mensaje exacto del HTTP 409 (85 ms)
    × PU-54 DEFECTO (Recuperabilidad/TF-07): FormularioPrestamo deshabilita Guardar ante doble clic rápido e invoca crearPrestamo exactamente 1 vez (81 ms)
    × PU-55 DEFECTO (Recuperabilidad/RE-03): ListaLibros ante HTTP 409 al eliminar muestra error manteniendo visible la tabla y controles para reintentar (56 ms)

All files | 20.7 % Stmts | 9.57 % Branch | 14.13 % Funcs | 20.64 % Lines
Test Suites: 1 failed, 1 total
Tests:       5 failed, 5 total
Snapshots:   0 total
Time:        5.201 s
Ran all test suites.
```

### 6.4 Reportes XML Generados en `backend/target/surefire-reports/`

* `backend/target/surefire-reports/TEST-org.kalamo.backend.service.PrestamoServiceImplTest.xml` (`16` tests: `9 PASS`, `7 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.service.LibroServiceImplTest.xml` (`10` tests: `5 PASS`, `3 FAIL`, `2 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.service.UsuarioServiceImplTest.xml` (`10` tests: `8 PASS`, `2 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.service.AutorServiceImplTest.xml` (`4` tests: `2 PASS`, `2 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.service.EditorialServiceImplTest.xml` (`2` tests: `1 PASS`, `1 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.validation.DtoBeanValidationUnitTest.xml` (`2` tests: `0 PASS`, `2 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.controller.UsuarioControllerUnitTest.xml` (`2` tests: `0 PASS`, `2 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.controller.DashboardControllerUnitTest.xml` (`1` test: `0 PASS`, `1 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.controller.LibroControllerUnitTest.xml` (`1` test: `0 PASS`, `1 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.controller.GlobalExceptionHandlerControllerUnitTest.xml` (`1` test: `0 PASS`, `1 FAIL`, `0 ERROR`)
* `backend/target/surefire-reports/TEST-org.kalamo.backend.controller.EditorialYPrestamoControllerUnitTest.xml` (`1` test: `0 PASS`, `1 FAIL`, `0 ERROR`)
