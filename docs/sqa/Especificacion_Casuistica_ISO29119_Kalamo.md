# Especificación Formal de Casuística de Pruebas (ISO/IEC/IEEE 29119) — Sistema Kálamo

* **Proyecto:** Proyecto Final SQA 2026-2 (UCAB) — Fase Dinámica
* **Sistema Bajo Prueba (SUT):** Sistema Kálamo (`freddybit/Sistema-Kalamo` — Spring Boot 3.5.7 / Java 21 + PostgreSQL 16 + React 19.2.0)
* **Repositorio de Artefactos SQA:** `freddybit/sqa-project` *(cero modificaciones al código de producción del SUT)*
* **Característica de Calidad Objetivo (ISO/IEC 25010):** **Confiabilidad** (*Madurez / Ausencia de fallos, Disponibilidad, Tolerancia a fallos y Recuperabilidad*)
* **Estándares de Referencia:** ISO/IEC/IEEE 29119-1:2022, ISO/IEC/IEEE 29119-3 (Documentación de Pruebas), ISO/IEC/IEEE 29119-4 (Técnicas de Diseño de Pruebas), ISO/IEC/IEEE 29148:2018 (Verificabilidad), ISO/IEC 25010 e IEEE Std 730-2014.
* **Fecha de Elaboración:** `2026-12-06`
* **Responsables:** Analista de Pruebas y Tester (*Carlos Enrique Pinto Abreu*), Escriba y Auditor (*Naykarid Villegas*), Agentes SQA (`disenador-casuistica` y `automatizador-pruebas`).

---

## 1. Alcance y Estrategia de Diseño de Pruebas (ISO/IEC/IEEE 29119)

La fase dinámica evalúa la característica **Confiabilidad** del Sistema Kálamo a través de **85 casos de prueba trazables** organizados en tres niveles complementarios:

| Nivel de Prueba | Rango de IDs | Cantidad | Entorno de Ejecución | Enfoque Predominante |
| :--- | :---: | :---: | :--- | :--- |
| **Pruebas Unitarias** | `PU-01` – `PU-55` | **55** | Amb. A (JUnit 5 + Mockito, 44), Amb. B (`@WebMvcTest`, 6), Amb. C (Jest + RTL, 5) | Caja Blanca y Caja Negra |
| **Pruebas de Integración** | `PI-01` – `PI-20` | **20** | `@SpringBootTest(RANDOM_PORT)` + `TestRestTemplate` + **PostgreSQL 16 real** (Docker) | Caja Gris y Caja Blanca |
| **Pruebas de Sistema (E2E)** | `PS-01` – `PS-10` | **10** | **Playwright + Google Chrome headless** + React 19 + Spring Boot + PostgreSQL 16 | Caja Negra y Caja Gris |
| **Total Fase Dinámica** | **`PU-01` – `PS-10`** | **85** | **100% automatizados y reproducibles sin alterar el SUT** | **Blanca + Negra + Gris** |

### 1.1 Matriz de Enfoques y Técnicas ISO/IEC/IEEE 29119-4 Aplicadas

| Enfoque | Técnicas ISO 29119-4 Aplicadas | Aplicación Concreta en Sistema Kálamo | Casos Representativos |
| :--- | :--- | :--- | :--- |
| **Caja Blanca** *(Basado en estructura)* | Cobertura de sentencias, cobertura de decisiones/ramas, análisis de caminos independientes y verificación estructural (reflexión de `@Transactional`, unboxing de `Long`, `.get()` sobre `Optional`, ramas `if/else` de servicios). | Verificación de rutas críticas en `PrestamoServiceImpl`, `LibroServiceImpl`, `UsuarioServiceImpl`, `AutorServiceImpl`, `EditorialServiceImpl`, `GlobalExceptionHandler` y medición real de cobertura **JaCoCo (`CCLC`)**. | `PU-01..PU-38`, `PU-45`, `PU-47..PU-50`, `PU-53`, `PI-06` |
| **Caja Negra** *(Basado en especificación)* | Partición de equivalencia (PE), Análisis de valores límite (AVL), Tablas de decisión (TD) y Pruebas de transición de estados (TE). | Edad límite `17 vs. 18` años (`PU-24/25`), fechas límite `fechaFin < fechaInicio` y `fechaFin == fechaInicio` (`PU-06/10/47`, `PI-03`), años de publicación fuera de rango `-500 / 2099` (`PU-39`), tabla de decisión de estados de libro (`DISPONIBLE / PRESTADO / MANTENIMIENTO` en `PU-04/05/09/36`, `PI-02/05`), ciclo de vida del préstamo (`ACTIVO → DEVUELTO → re-devolución 409` en `PU-07/08`, `PI-04`) y flujos de usuario final (`PS-01..PS-05`). | `PU-04..12`, `PU-21..27`, `PU-36`, `PU-39..41`, `PI-01..05`, `PI-14..17`, `PS-01..05` |
| **Caja Gris** *(Informado por arquitectura)* | Pruebas de integración API REST + BD relacional, verificación de restricciones `UNIQUE`/`FK` en `information_schema`, inspección de `SecurityFilterChain`, contratos JSON backend↔frontend e inyección de fallas de red/latencia en navegador. | Validación de FK real `libros ← prestamos` (`PI-08`), ausencia de `UNIQUE` en `autores` y `libros` (`PI-11`), interceptación de `/error → /login` por `SecurityConfig` (`PI-10/12/13/20`), exposición de hash BCrypt (`PI-18`), interceptación de latencia en doble clic (`PS-07`), fallo de red en `/autores` (`PS-08`) y desajuste de contrato `mensaje` vs `message` (`PS-09`). | `PU-42..44`, `PU-46`, `PU-51..52`, `PU-54..55`, `PI-06..13`, `PI-18..20`, `PS-06..10` |

### 1.2 Tablas de Decisión y Transición de Estados de Negocio Crítico (Módulo Préstamos)

#### Tabla de Decisión — Creación de Préstamo (`POST /api/v1/prestamos`)
| Condición / Regla | R1 | R2 | R3 | R4 | R5 | R6 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Usuario existe en BD | Sí | No | Sí | Sí | Sí | Sí |
| Libro existe en BD | Sí | — | No | Sí | Sí | Sí |
| Estado del libro = `DISPONIBLE` | Sí | — | — | No (`PRESTADO`/`MANT.`) | Sí | Sí |
| `fechaInicio != null && fechaFinEsperada > fechaInicio` | Sí | — | — | Sí | No | Sí |
| Envío único (sin doble clic concurrente) | Sí | — | — | Sí | Sí | No |
| **Acción Esperada** | `201 Created` + Libro→`PRESTADO` | `404 UsuarioNotFound` | `404 LibroNotFound` | `409 Conflict` (rechaza) | `400 FechaInvalida` | Bloqueo UI + 1 solo registro |
| **Casos Asociados** | `PU-01, PU-05, PI-01, PS-05` | `PU-02` | `PU-03` | `PU-04, PU-36, PI-02` | `PU-06, PU-47, PI-03` | `PU-54, PS-07` |

#### Transición de Estados — Ciclo de Vida `Libro` ↔ `Préstamo`
| Estado Inicial Libro | Estado Inicial Préstamo | Evento / Operación | Estado Final Esperado Libro | Estado Final Esperado Préstamo | Casos |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `DISPONIBLE` | *(Inexistente)* | `POST /api/v1/prestamos` | `PRESTADO` | `ACTIVO (devuelto=false)` | `PU-01, PU-05, PI-01, PI-02, PS-05` |
| `PRESTADO` | `ACTIVO` | `POST /api/v1/prestamos` (2do préstamo) | `PRESTADO` *(sin cambios)* | Rechazado (`409 Conflict`) | `PU-04, PI-02` |
| `MANTENIMIENTO` | *(Inexistente)* | `POST /api/v1/prestamos` | `MANTENIMIENTO` | Rechazado (`409 Conflict`) | `PU-36` |
| `PRESTADO` | `ACTIVO` | `PATCH /api/v1/prestamos/{id}/devolver` | `DISPONIBLE` | `DEVUELTO (devuelto=true)` | `PU-07, PU-09, PI-04, PI-05, PS-05` |
| `DISPONIBLE` | `DEVUELTO` | `PATCH /api/v1/prestamos/{id}/devolver` | `DISPONIBLE` | Rechazado (`409 PrestamoDevuelto`) | `PU-08, PI-04` |
| `PRESTADO` | `ACTIVO` | `DELETE /api/v1/prestamos/{id}` | `DISPONIBLE` o Rechazado `409` | Protegido (sin dejar libro bloqueado) | `PU-53, PI-06` |

---

## 2. Tabla de Especificaciones y Trazabilidad Bidireccional Completa

### 2.1 Resumen Trazado de Casos Unitarios (`PU-01` a `PU-55` — Línea Base)

El detalle línea por línea de los 55 casos unitarios consta en [Informe_Resultados_Pruebas_Unitarias_Kalamo.md](./evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md). A continuación se consolida su trazabilidad hacia la Fase Estática y Jira `SCRUM`:

| Rango / Casos | Módulo / Capa | Enfoque y Técnica ISO 29119 | Subcaracterística ISO 25010 | Criterios Estáticos (`AF/DI/TF/RE`) & `H-xx` / `Walkthrough.pdf` | Defectos / Tickets Jira |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PU-01`–`PU-13`, `PU-36`, `PU-47`, `PU-53` | `PrestamoServiceImpl` (Amb. A) | Caja Blanca (ramas) + Caja Negra (AVL, TD, TE) | Madurez, Tolerancia a fallos, Recuperabilidad | `AF-01, AF-02, AF-03, AF-04, RE-01, TF-04` \| `H-03, H-11` \| Walkthrough *Lógica × Madurez/Tolerancia/Recup.* | `DEF-01..04, DEF-11, DEF-22, DEF-28` (`SCRUM-43..46, 53, 64, 70` ↔ `SCRUM-73..76, 86, 91`) |
| `PU-14`–`PU-20`, `PU-37`–`PU-38`, `PU-49` | `LibroServiceImpl` (Amb. A) | Caja Blanca (caminos, unboxing) + Caja Negra (PE) | Madurez, Tolerancia a fallos | `AF-02, AF-03, TF-01, TF-04` \| `H-07, H-13` \| Walkthrough *Variables × Madurez*, *BD × Madurez/Tolerancia* | `DEF-05, DEF-06, DEF-12, DEF-13, DEF-24` (`SCRUM-47, 48, 54, 55, 66` ↔ `SCRUM-74, 75, 83, 86`) |
| `PU-21`–`PU-30` | `UsuarioServiceImpl` (Amb. A) | Caja Negra (PE, AVL edad 17/18) + Caja Blanca | Madurez, Tolerancia a fallos, Recuperabilidad | `AF-02, AF-03, RE` \| Walkthrough *Algoritmos × Madurez/Recuperabilidad* | `DEF-07, DEF-08` (`SCRUM-49, 50` ↔ `SCRUM-74, 75`) |
| `PU-31`–`PU-35`, `PU-48` | `AutorServiceImpl`, `EditorialServiceImpl` (Amb. A) | Caja Blanca (`.get()`, excepciones) + Caja Negra | Madurez, Tolerancia a fallos | `AF-02, TF-01` \| `H-10, H-13` \| Walkthrough *Funciones × Madurez/Tolerancia* | `DEF-09, DEF-10, DEF-23` (`SCRUM-51, 52, 65` ↔ `SCRUM-74, 83`) |
| `PU-39`–`PU-40` | DTOs Bean Validation (Amb. A) | Caja Negra (PE y AVL de fechas y años) | Madurez | `AF-04` \| `H-11, H-16` \| Walkthrough *Atributos × Madurez* | `DEF-14, DEF-15` (`SCRUM-56, 57` ↔ `SCRUM-76`) |
| `PU-41`–`PU-42`, `PU-45`–`PU-46`, `PU-50`–`PU-51` | Controladores y `@ControllerAdvice` (Amb. B) | Caja Gris (`@WebMvcTest`) + Caja Blanca | Madurez, Disponibilidad, Tolerancia a fallos | `AF-03, AF-04, AF-05, AF-06, DI-02, TF-01, TF-02, TF-06` \| `H-06, H-08, H-09, H-11, H-12, H-14, H-15, H-23, H-24` \| Walkthrough *APIs, Clases, Lógica* | `DEF-16, DEF-17, DEF-20, DEF-21, DEF-25, DEF-26` (`SCRUM-58, 59, 62, 63, 67, 68` ↔ `SCRUM-75..78, 80, 83, 84, 88`) |
| `PU-43`–`PU-44`, `PU-52`, `PU-54`–`PU-55` | Frontend React y `api.js` (Amb. C) | Caja Gris (mocks HTTP) + Caja Negra (UI) | Disponibilidad, Tolerancia a fallos, Recuperabilidad | `DI-01, DI-04, TF-06, TF-07, RE-03` \| Walkthrough *Funciones, Librerías, Interfaces, APIs* | `DEF-18, DEF-19, DEF-27, DEF-29, DEF-30` (`SCRUM-60, 61, 69, 71, 72` ↔ `SCRUM-79, 82, 88, 89, 93`) |

---

### 2.2 Especificación Detallada de Casos de Prueba de Integración (`PI-01` a `PI-20`)

Suite implementada en `backend/src/test/java/org/kalamo/backend/integration/` contra **Spring Boot 3.5.7 real + PostgreSQL 16 real**:

| ID | Módulo / Clase | Enfoque y Técnica ISO 29119 | Subcaracterística ISO 25010 | Trazabilidad Estática (`AF/DI/TF/RE`, `H-xx`, Walkthrough) | Defecto / Jira Esperado | Precondiciones y Datos de Entrada | Resultado Esperado |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PI-01` | Préstamos (`PrestamoIntegrationTest`) | Caja Gris — Integración API/BD + PE válida | Madurez | `AF-01, AF-03` \| `H-01` \| Walkthrough *Lógica* | — *(Ruta feliz)* | Usuario y Libro `DISPONIBLE` en PostgreSQL; `POST /api/v1/prestamos` con `2026-12-01` a `2026-12-15` | HTTP `201 Created`; fila persistida con `devuelto=false` y `fechaFinEsperada == fechaDevolucionEsperada`. |
| `PI-02` | Préstamos (`PrestamoIntegrationTest`) | Caja Negra (TD/TE) + Caja Gris (BD real) | Madurez | `AF-03` \| `H-03` \| Walkthrough *Lógica × Madurez* | `DEF-01, DEF-02` (`SCRUM-43, 44, 75`) | Dos `POST /api/v1/prestamos` consecutivos para el mismo `libroId` | Libro cambia a `PRESTADO` en BD tras 1er préstamo; 2do préstamo rechazado con `4xx` y solo 1 fila en BD. |
| `PI-03` | Préstamos (`PrestamoIntegrationTest`) | Caja Negra (AVL fechas invertidas) + Caja Gris | Tolerancia a fallos | `AF-03, AF-04` \| `H-03, H-11` \| Walkthrough *Lógica × Tolerancia* | `DEF-03` (`SCRUM-45, 75, 76`) | `POST /api/v1/prestamos` con `fechaInicio=2026-12-15`, `fechaFinEsperada=2026-12-01` | HTTP `400 Bad Request`; `0` registros persistidos en tabla `prestamos`. |
| `PI-04` | Préstamos (`PrestamoIntegrationTest`) | Caja Negra (TE) + Caja Gris | Madurez / Tolerancia | `AF-01, TF-01` \| Walkthrough *Lógica* | — *(Ruta feliz + 409)* | Préstamo activo en BD; dos `PATCH /api/v1/prestamos/{id}/devolver` consecutivos | 1ra llamada `200 OK` (`devuelto=true`, `fechaDevolucion=hoy`); 2da llamada `409 Conflict`. |
| `PI-05` | Préstamos (`PrestamoIntegrationTest`) | Caja Negra (TE) + Caja Gris (BD real) | Recuperabilidad | `AF-03` \| `H-03` \| Walkthrough *Lógica × Recuperabilidad* | `DEF-04` (`SCRUM-46, 75`) | Libro `PRESTADO` con préstamo activo en BD; `PATCH /api/v1/prestamos/{id}/devolver` | HTTP `200 OK` y columna `libros.estado` restaurada a `DISPONIBLE` en PostgreSQL. |
| `PI-06` | Préstamos (`PrestamoIntegrationTest`) | Caja Blanca (reflexión `@Transactional`) + Caja Gris | Tolerancia a fallos / Recuperabilidad | `TF-04, RE-01` \| Walkthrough *Clases × Recuperabilidad* | `DEF-28` (`SCRUM-70, 86, 91`) | Préstamo activo sobre libro `PRESTADO`; inspección de `@Transactional` en `PrestamoServiceImpl` + `DELETE /api/v1/prestamos/{id}` | Métodos de escritura anotados con `@Transactional`; `DELETE` rechazado con `4xx` o libro liberado a `DISPONIBLE`. |
| `PI-07` | Catálogo (`LibroAutorEditorialIntegrationTest`) | Caja Gris — Integración relacional FK | Madurez | `AF-01` \| `H-01` | — *(Ruta feliz CRUD)* | BD limpia; `POST` Autor → `POST` Editorial → `POST` Libro → `GET` Libro → `DELETE` Libro | `201/200/204` sucesivos; lectura devuelve autor/editorial asociados; libro eliminado de BD. |
| `PI-08` | Libros (`LibroAutorEditorialIntegrationTest`) | Caja Gris — Integridad referencial FK PostgreSQL | Tolerancia a fallos | `TF-04` \| Walkthrough *BD × Tolerancia* | — *(Protección FK real)* | Libro referenciado por préstamo activo en PostgreSQL; `DELETE /api/v1/libros/{id}` | HTTP `409 Conflict` con JSON `{"mensaje": "..."}` y el libro permanece en BD. |
| `PI-09` | Libros (`LibroAutorEditorialIntegrationTest`) | Caja Negra (PE ID inexistente) + Caja Gris | Tolerancia a fallos | `TF-01, AF-06` \| `H-13` \| Walkthrough *BD × Tolerancia* | `DEF-06` (`SCRUM-48, 78, 83`) | `DELETE /api/v1/libros/999999` (ID inexistente en PostgreSQL) | HTTP `404 Not Found` según `API.md` (no `204 No Content`). |
| `PI-10` | Libros (`LibroAutorEditorialIntegrationTest`) | Caja Gris — Resolución por nombre + `SecurityFilterChain` | Madurez / Tolerancia | `AF-02, TF-02` \| `H-07` \| Walkthrough *Variables × Madurez* | `DEF-05, DEF-31` (`SCRUM-47, 74, 84`) | Autor y Editorial `"Planeta IT"` en BD; `POST /api/v1/libros` con `editorialNombre="Planeta IT"` sin `editorialId` | HTTP `201 Created` sin `NullPointerException` ni redirección HTML `/error → /login`. |
| `PI-11` | BD / Esquema (`LibroAutorEditorialIntegrationTest`) | Caja Gris — Inspección de catálogo `information_schema` | Tolerancia a fallos | `TF-04` \| Walkthrough *BD × Madurez*, *Algoritmos × Tolerancia* | `DEF-24` (`SCRUM-66, 86`) | Consulta SQL a `information_schema.table_constraints` en PostgreSQL para `autores` y `libros` | Existen restricciones `UNIQUE` en `autores(nombre)` y `libros(titulo, autor_id)`. |
| `PI-12` | Editoriales (`LibroAutorEditorialIntegrationTest`) | Caja Gris — Contrato JSON + `Optional.get()` | Madurez / Tolerancia | `AF-02, TF-01, TF-06` \| Walkthrough *Funciones × Madurez* | `DEF-10, DEF-31` (`SCRUM-52, 74, 83`) | `PUT /api/v1/editoriales/999999` con `{"name":"Editorial Fantasma","country":"Venezuela"}` | HTTP `404 Not Found` con `Content-Type: application/json` (no `NoSuchElementException` ni redirección `/login`). |
| `PI-13` | Libros / Advice (`LibroAutorEditorialIntegrationTest`) | Caja Gris — Cobertura `@RestControllerAdvice` | Tolerancia a fallos | `TF-01, TF-02` \| `H-08` \| Walkthrough *APIs × Tolerancia* | `DEF-25, DEF-31` (`SCRUM-67, 83, 84`) | `POST /api/v1/libros` con `autorId=999999` y `editorialId` válido | HTTP `404 Not Found` en JSON (no `500` ni HTML `/login`). |
| `PI-14` | Usuarios (`UsuarioYSeguridadIntegrationTest`) | Caja Negra (PE) + Caja Gris (`uk_usuario_email`) | Madurez / Tolerancia | `AF-01, TF-04` \| Walkthrough *Algoritmos* | — *(Ruta feliz + 409 + UNIQUE)* | Dos `POST /api/v1/usuarios` con `carlos.it@kalamo.test` + consulta `information_schema` | 1ro `201 Created`; 2do `409 Conflict` (`"El correo ya está registrado"`); `uk_usuario_email` presente en BD. |
| `PI-15` | Usuarios (`UsuarioYSeguridadIntegrationTest`) | Caja Negra (PE password + AVL edad 16) | Madurez | `AF-03` \| Walkthrough *Algoritmos × Madurez* | — *(Validación servicio)* | `POST /api/v1/usuarios` con clave sin dígitos (`sololetras`) y menor de 18 años (16 años) | Ambos rechazados con HTTP `400 Bad Request`. |
| `PI-16` | Seguridad / Login (`UsuarioYSeguridadIntegrationTest`) | Caja Negra (PE credenciales válidas/inválidas) | Madurez | `AF-01` | — *(Login semilla)* | `POST /api/v1/usuarios/login` con `ana@kalamo.org` + `password` y luego `incorrecta` | Válido: `200 OK` (`rol=BIBLIOTECARIO`, `password=null`); inválido: `401 Unauthorized`. |
| `PI-17` | Seguridad / Login (`UsuarioYSeguridadIntegrationTest`) | Caja Negra (PE estado `activo=false`) + Caja Gris | Madurez | `AF-03` \| `H-23` \| Walkthrough *Variables × Recuperabilidad* | `DEF-16` (`SCRUM-58, 75`) | Usuario en PostgreSQL con `activo=false`; `POST /api/v1/usuarios/login` con contraseña correcta | HTTP `401 Unauthorized` o `403 Forbidden` (nunca `200 OK`). |
| `PI-18` | Usuarios / Seguridad (`UsuarioYSeguridadIntegrationTest`) | Caja Gris — Serialización de entidad JPA | Madurez | `AF-06` \| `H-06` | `DEF-17` (`SCRUM-59, 78`) | `GET /api/v1/usuarios` sobre usuarios semilla en PostgreSQL | JSON sin atributo `"password"` ni hashes BCrypt (`$2a$...`). |
| `PI-19` | Usuarios / Advice (`UsuarioYSeguridadIntegrationTest`) | Caja Gris — Manejador comentado en `GlobalExceptionHandler` | Tolerancia a fallos | `TF-01, TF-02` \| `H-09` \| Walkthrough *Clases × Tolerancia* | `DEF-25, DEF-31` (`SCRUM-67, 83, 84`) | Usuario con préstamo activo en BD; `DELETE /api/v1/usuarios/{id}` | HTTP `409 Conflict` con mensaje de negocio (no `500` ni `404` por redirección `/login`). |
| `PI-20` | Disponibilidad y Seguridad (`UsuarioYSeguridadIntegrationTest`) | Caja Gris — Monitoreo Actuator + `SecurityConfig` | Disponibilidad / Madurez | `DI-03` \| Walkthrough *Librerías × Disponibilidad*, *Variables × Recuperabilidad* | `DEF-32` (`SCRUM-81`) | `GET /actuator/health` y `GET /api/v1/usuarios` sin autenticación | `/actuator/health` responde `200 OK` JSON `{"status":"UP"}`; `/api/v1/usuarios` sin sesión responde `401/403`. |

---

### 2.3 Especificación Detallada de Casos de Prueba de Sistema / E2E (`PS-01` a `PS-10`)

Suite implementada en `e2e/tests/kalamo.e2e.spec.js` (**Playwright + Chrome real** sobre React 19 `:3000` + Spring Boot `:8080` + PostgreSQL 16 `:5432`):

| ID | Flujo E2E | Enfoque y Técnica ISO 29119 | Subcaracterística ISO 25010 | Trazabilidad Estática (`AF/DI/TF/RE`, `H-xx`, Walkthrough) | Defecto / Jira | Precondiciones y Pasos Clave | Resultado Esperado |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `PS-01` | Login bibliotecario, Dashboard y Logout | Caja Negra — Flujo E2E extremo a extremo | Madurez / Disponibilidad | `AF-01` \| Walkthrough *Variables* | — *(Ruta feliz E2E)* | Abrir `/login`, ingresar `ana@kalamo.org` / `password`, pulsar *Entrar*, verificar `localStorage.user`, pulsar *Cerrar Sesión* | Carga `"Sistema de Gestión de Biblioteca"`, persiste sesión con rol `BIBLIOTECARIO`, y al cerrar sesión limpia `localStorage` y vuelve a `/login`. |
| `PS-02` | Rechazo de login inválido y rol `USUARIO` | Caja Negra — PE negativa | Madurez / Tolerancia | `AF-03` | — *(Protección UI)* | Intentar login con clave errónea; crear usuario `USUARIO` vía API e intentar login | Muestra `"Email o contraseña incorrectos."` y luego `"Acceso denegado. Se requiere rol de Bibliotecario."`. |
| `PS-03` | CRUD completo de Autor en UI | Caja Negra — Flujo CRUD E2E | Madurez | `AF-01` | — *(Ruta feliz E2E)* | Autenticado, ir a *Autores* → *Crear Nuevo Autor* → guardar → *Consultar* → *Eliminar* (aceptando `confirm`) | Autor aparece en lista, abre panel *Detalle de Autor* y desaparece de lista y BD al eliminar. |
| `PS-04` | CRUD completo de Editorial y Libro en UI | Caja Negra — Flujo CRUD relacional E2E | Madurez | `AF-01` | — *(Ruta feliz E2E)* | Crear Autor, crear Editorial, ir a *Libros* → *Crear Nuevo Libro* seleccionando desplegables → verificar en lista → eliminar | Libro se crea y lista con autor/editorial correctos y se elimina limpiamente. |
| `PS-05` | Ciclo de Préstamo en UI (Crear y Devolver) | Caja Negra — TE en UI real | Madurez | `AF-01, AF-03` | — *(Ruta feliz E2E)* | Ir a *Préstamos* → *Registrar Nuevo Préstamo* → guardar → pulsar *Marcar como Devuelto* | Préstamo aparece listado y tras devolución muestra texto `"Devuelto el ..."`. |
| `PS-06` | Error HTTP `409` al eliminar Libro con préstamo activo y recuperación UI | Caja Gris — Falla real 409 + Recuperabilidad UI | Recuperabilidad | `RE-03` \| Walkthrough *Funciones × Recuperabilidad* | `DEF-30` (`SCRUM-72, 93`) | Libro con préstamo activo en BD; ir a *Libros* → pulsar *Eliminar* y confirmar | Muestra aviso 409 **manteniendo visible** el encabezado `"Lista de Libros"` y los botones para continuar operando sin recargar. |
| `PS-07` | Doble clic rápido en *Guardar* de `FormularioPrestamo` | Caja Gris — Inyección de latencia (`350 ms`) + Concurrencia UI | Tolerancia a fallos / Recuperabilidad | `TF-07, AF-03` \| `H-03` \| Walkthrough *APIs × Recuperabilidad* | `DEF-29, DEF-01` (`SCRUM-71, 43, 89`) | Interceptar `POST /api/v1/prestamos` con delay `350 ms`; completar formulario y hacer 2 clics rápidos en *Guardar* | Botón *Guardar* queda `disabled=true` tras 1er clic; se envía exactamente `1` petición POST y se persiste `1` solo préstamo en BD. |
| `PS-08` | Error de red en `GET /api/v1/autores` dentro de `FormularioLibro` | Caja Gris — Inyección de fallo de red (`route.abort`) | Disponibilidad / Recuperabilidad | `DI-01, RE-03` \| Walkthrough *Funciones × Disponibilidad* | `DEF-19` (`SCRUM-61, 79, 93`) | Abortar red para `/api/v1/autores` manteniendo `/api/v1/editoriales` activo; abrir *Crear Nuevo Libro* | Editorial sigue cargando (`>1` opción en `#editorialId`) y se muestra botón `"Reintentar"`. |
| `PS-09` | Contrato de error HTTP `409` en `FormularioUsuario` (correo duplicado) | Caja Gris — Contrato JSON backend↔UI | Tolerancia a fallos / Recuperabilidad | `TF-06` \| Walkthrough *Interfaces × Recuperabilidad* | `DEF-27` (`SCRUM-69, 88`) | Ir a *Usuarios* → *Crear Nuevo Usuario* con email `ana@kalamo.org` (ya existente) → *Guardar* | La interfaz muestra el mensaje exacto del servidor: `"El correo ya está registrado"`. |
| `PS-10` | Error HTTP `500`/handler ausente al eliminar usuario con préstamos activos en `ListaUsuarios` | Caja Gris — Inspección HTTP real + Recuperabilidad UI | Tolerancia a fallos / Recuperabilidad | `TF-01, RE-03` \| `H-09` \| Walkthrough *Clases × Tolerancia* | `DEF-25, DEF-30` (`SCRUM-67, 72, 83, 93`) | Usuario con préstamo activo en BD; ir a *Usuarios* → pulsar *Eliminar* y confirmar | Backend responde `409 Conflict` (no `500`/`404`) y `"Lista de Usuarios"` permanece visible sin destruirse la vista. |

---

## 3. Validación Humana de Pertinencia de Casos Propuestos por IA (Base Auditable para `TR-IA-E2`)

En cumplimiento de la regla de revisión humana obligatoria (`.agents/rules/iso-standards-and-traceability.md` §3 y PAC v4.0 §9.2), el equipo humano revisó la totalidad de los **38 casos de prueba de Integración y Sistema** propuestos inicialmente por el agente `disenador-casuistica` para la Iteración 2 antes de congelar la suite oficial de **30 casos (`PI-01`–`PI-20` y `PS-01`–`PS-10`)**.

### 3.1 Resumen Cuantitativo de Auditoría IA — Iteración 2 (Fase Dinámica)

| Categoría de Dictamen Humano | Cantidad | Porcentaje sobre Propuestos (38) | Trazabilidad |
| :--- | :---: | :---: | :--- |
| **Aceptados sin cambios** | **26** | `68.42%` | Incorporados directamente en `PI-01..PI-20` y `PS-01..PS-10` |
| **Modificados con criterio técnico** | **4** | `10.53%` | `PI-12`, `PI-20`, `PS-02`, `PS-07` (ajustados tras validación de arquitectura/HTML5) |
| **Rechazados con justificación técnica** | **8** | **`21.05%`** | `CP-RECH-01` a `CP-RECH-08` (excluidos de automatización) |
| **Total casos propuestos por IA (Iteración 2)** | **38** | **100.00%** | — |
| **Tasa de Rechazo de IA — Iteración 2 (`TR-IA-E2`)** | **`8 / 38`** | **`21.05%`** | Consistente con línea base `TR-IA-E1 = 21.21%` (`7/33`); dentro de rango saludable de gobernanza humana |
| **Tasa de Intervención Humana Total (Modificados + Rechazados)** | **`12 / 38`** | **`31.58%`** | Evidencia control efectivo *Human-in-the-Loop* para auditoría ISO 29119 / 15289 |

### 3.2 Registro de Casos Modificados por Revisión Humana (4 Casos)

| ID Caso | Propuesta Inicial de IA | Ajuste Aplicado por Revisión Humana | Criterio Técnico |
| :---: | :--- | :--- | :--- |
| `PI-12` | Verificar únicamente `status == 404` en `PUT /api/v1/editoriales/999999`. | Agregar aserción obligatoria de `Content-Type: application/json`. | Al ejecutarse sobre el SUT real, `SecurityConfig` redirige `/error` a `/login`, generando un falso positivo de código `404` HTML sin JSON si solo se valida el código de estado. |
| `PI-20` | Verificar únicamente `status == 200` en `GET /actuator/health`. | Exigir `status == 200` **y** cuerpo JSON conteniendo `"status":"UP"`. | `TestRestTemplate` sigue la redirección `302 → /login` devolviendo `200 OK` con HTML de inicio de sesión; sin validar el JSON se producía un falso positivo en `DI-03`. |
| `PS-02` | Probar login de rol `USUARIO` usando el usuario semilla `email="user"`. | Crear usuario `USUARIO` con formato de correo válido (`lector.e2e.*@kalamo.test`). | `Login.jsx` usa `<input type="email">`; el navegador bloquea el envío del formulario con `"user"` por validación nativa HTML5 antes de invocar al backend. |
| `PS-07` | Hacer doble clic instantáneo en *Guardar* de `FormularioPrestamo` sin control de red. | Interceptar `POST /api/v1/prestamos` con latencia controlada de `350 ms`. | En `localhost` la respuesta puede completar en `<20 ms`, ocultando la condición de carrera real de doble envío; la latencia determinista hace el test 100% reproducible. |

### 3.3 Registro de Casos Rechazados por Revisión Humana (`CP-RECH-01` a `CP-RECH-08`)

| ID Rechazo | Caso Propuesto por IA | Nivel Propuesto | Justificación Técnica del Rechazo |
| :---: | :--- | :---: | :--- |
| `CP-RECH-01` | Carga masiva E2E de `50.000` libros en navegador para validar `DI-02`. | Sistema (E2E) | Fuera de alcance de pruebas funcionales de Confiabilidad en entorno CI efímero; la ausencia de paginación ya quedó demostrada determinísticamente en `PU-46` (`500` libros sin `Pageable`). |
| `CP-RECH-02` | Ejecución E2E directa de `frontend/src/page/prestamos.js` y `common.js`. | Sistema (E2E) | Código legacy muerto no importado por `src/index.js` ni empaquetado por webpack; el `SyntaxError` ya está evidenciado estáticamente (`AF-05`) y por Jest coverage. |
| `CP-RECH-03` | Prueba de integración HTTP para `LibroService.findByIsbn`. | Integración | El método no tiene endpoint expuesto en `LibroController` y su implementación siempre retorna `Optional.empty()` (defecto estático de interfaz ya registrado en `Walkthrough.pdf`). |
| `CP-RECH-04` | Prueba de concurrencia optimista con dos hilos editando `Usuario` simultáneamente (`@Version`). | Integración | Redundante frente a la verificación estática determinista de `TF-05` (`0` anotaciones `@Version` en todas las entidades JPA) y propensa a *flakiness* por scheduling de hilos. |
| `CP-RECH-05` | Prueba dinámica de ejecución de migraciones Flyway/Liquibase en arranque. | Integración | `pom.xml` no declara ni Flyway ni Liquibase (`ddl-auto: update` en `application.yml`); corresponde a hallazgo estático de configuración (`RE-02`), no a una prueba dinámica ejecutable. |
| `CP-RECH-06` | Prueba automatizada de respaldo y restauración `pg_dump` / `pg_restore` de `kalamodb`. | Sistema | `RE-04` evalúa la existencia de un procedimiento operativo documentado y probado por infraestructura, no una funcionalidad de la aplicación Spring Boot/React. |
| `CP-RECH-07` | Prueba E2E del flujo *Editar Préstamo* (`PUT /api/v1/prestamos/{id}`). | Sistema (E2E) | Aunque `api.js` define `editarPrestamo`, ni `ListaPrestamos.jsx` expone botón de edición ni `PrestamoController` tiene endpoint `PUT /{id}` (defecto latente ya trazado en `Walkthrough.pdf`). |
| `CP-RECH-08` | Validación automática de contrato OpenAPI/Swagger (`/v3/api-docs`). | Integración | El SUT no incorpora `springdoc-openapi`; la conformidad de contrato se verifica contra `backend/API.md` (criterio `AF-06` en `PU-42`, `PU-51`, `PI-09`). |

---

## 4. Criterios de Entrada, Salida y Aprobación de Fase Dinámica

* **Criterios de Entrada:** Código de producción del SUT congelado e intacto (`git status` limpio en `freddybit/Sistema-Kalamo`), PostgreSQL 16 operativo, suite unitaria base de 55 pruebas disponible y hallazgos estáticos (`AF-01..RE-04`, `H-01..H-29`, `Walkthrough.pdf`) consolidados.
* **Criterios de Salida:** 100% de los 85 casos ejecutados (`0` omitidos), evidencia real de ejecución capturada (logs Maven Surefire, JSON Playwright, CSV/XML JaCoCo), defectos confirmados catalogados con trazabilidad bidireccional y bitácora `TR-IA-E2` documentada.
* **Criterio de Conformidad del SUT (ISO/IEC 25010 — Confiabilidad):** Para aprobar conformidad se requiere `0` defectos de severidad Crítica abiertos, cobertura de líneas `CCLC ≥ 70%` y tasa de aprobación `≥ 90%` en flujos de negocio críticos.
