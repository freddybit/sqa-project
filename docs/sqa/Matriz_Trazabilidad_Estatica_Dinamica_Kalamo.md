# Matriz de Trazabilidad Bidireccional Completa — Fase Estática y Fase Dinámica (Sistema Kálamo)

---

## 0. Metadatos de Control Documental (ISO/IEC/IEEE 15289:2019 §7.6 y §10.50)

| Campo Normativo | Valor Verificado |
| :--- | :--- |
| **Identificador del Documento** | `SQA-MTZ-TRZ-002` |
| **Título** | Matriz de Trazabilidad Bidireccional Completa (`Primer Avance ↔ Inspección/Walkthrough ↔ Casos de Prueba ↔ Defectos/Tickets ↔ CI/CD`) |
| **Versión / Estado** | `v2.1` — **Validado por Equipo Humano / Publicado en Anexo B (Confluence `3735553`)** |
| **Fecha de Emisión** | `2026-12-06` |
| **Organización Emisora** | Equipo 11 SQA — UCAB 2026-2 (Proyecto Final de Aseguramiento de la Calidad del Software) |
| **Sistema Bajo Prueba (SUT)** | Sistema Kálamo (`freddybit/Sistema-Kalamo`, rama `main`, commit `39a059c` — **intacto**) |
| **Repositorio de Evidencias SQA** | `freddybit/sqa-project` |
| **Estándares de Referencia** | ISO/IEC/IEEE 29148:2018 (Trazabilidad de Requisitos), ISO/IEC/IEEE 42010:2022 (Correspondencias DAS), ISO/IEC/IEEE 29119-1/3/4 (*Test Basis ↔ Test Case ↔ Incident*), ISO/IEC/IEEE 15289:2019, ISO/IEC 25010:2023 e IEEE Std 730-2014 |
| **Tickets Jira Asociados (`SCRUM`)** | `SCRUM-9`, `SCRUM-18`, `SCRUM-24`, `SCRUM-25`, `SCRUM-43` a `SCRUM-96` |
| **Responsables** | **Escriba y Auditor:** Naykarid Villegas \| **Tester:** Carlos Enrique Pinto Abreu \| **Apoyo Agéntico:** `walkthrough-trazabilidad` (bajo validación humana) |

---

## 1. Resumen Ejecutivo y Cadena de Trazabilidad Bidireccional

La cadena de trazabilidad end-to-end del Proyecto SQA Sistema Kálamo enlaza sin saltos ni ítems huérfanos las cinco capas de evidencia exigidas por **ISO/IEC/IEEE 29148**, **ISO/IEC/IEEE 42010** e **ISO/IEC/IEEE 29119**:

```text
Primer Avance (33 NC: NC-01..NC-33 | GitHub #4..#36)
        ↕
Inspección Estática de Código (22 Criterios AF-01..RE-04 [SCRUM-73..94] | 29 Hallazgos H-01..H-29)
        ↕
Walkthrough de Confiabilidad (44 Celdas: 41 Evaluables WT-01..WT-41 + 3 N/A [ICCC-WT = 2.44%])
        ↕
Fase Dinámica ISO 29119 (85 Casos: 55 PU [PU-01..55] + 20 PI [PI-01..20] + 10 PS [PS-01..10])
        ↕
Defectos y Evidencias CI/CD (32 Defectos DEF-01..32 [SCRUM-43..72, 95, 96] | GitHub Actions, JaCoCo, Playwright)
```

### 1.1 Cuadro Resumen de Cobertura de Trazabilidad (`ITBED = 100.00%`)

| Dimensión Trazada | Universo Auditado | Elementos Trazados | Cobertura | Estado |
| :--- | :---: | :---: | :---: | :--- |
| **Primer Avance (`NC-01`–`NC-33`)** | `33` NC (`26` confirmadas + `7` rechazadas) | `33 / 33` | **100.00%** | `26 OPEN` en GitHub; `7 CLOSED (not planned)`; las NC de código/arquitectura escalaron a `H-01..H-29` y `PU/PI/PS`. |
| **Criterios Instrumento (`AF-01`–`RE-04`)** | `22` criterios | `22 / 22` | **100.00%** | `100%` en Jira (`SCRUM-73..94`) y en `H-01..H-29`; `16/22` con prueba dinámica directa y `6/22` (`DI-03, TF-03, TF-05, TF-08, RE-02, RE-04`) trazados a Walkthrough + Inspección/Integración. |
| **Hallazgos Estáticos (`H-01`–`H-29`)** | `29` hallazgos | `29 / 29` | **100.00%** | Mapeados a criterios `AF/DI/TF/RE`, celdas `WT-01..41` y cobertura dinámica (`PU/PI/PS`) o verificación estática. |
| **Walkthrough (`WT-01`–`WT-41` + `3 N/A`)** | `44` celdas (`41` evaluables) | `44 / 44` | **100.00%** | `33` Falla (`80.49%`), `7` Pasa con obs. (`17.07%`), `1` Pasa (`2.44%`), `3` N/A. |
| **Casos Dinámicos (`PU/PI/PS`)** | `85` casos (`55+20+10`) | `85 / 85` | **100.00%** | `37 PASS` (trazados a `AF/TF/DI` e historia/requisito) + `48 FAIL/ERROR` (trazados a `DEF-01..32`). |
| **Defectos Confirmados (`DEF-01`–`DEF-32`)** | `32` defectos | `32 / 32` | **100.00%** | `ITBED = 100.00%` (`30/30` PU + `2/2` Integración/E2E) → `SCRUM-43..72, 95, 96`. |

---

## 2. Sección A — Trazabilidad desde el Primer Avance (`NC-01` a `NC-33`) hacia Código, Pruebas y Tickets

Fuente verificada: `Kalamo_SQA_Fase_Estatica.xlsx` (hoja `Registro_NC`), `docs/apendices/Apéndice 1: Informe de Revisiones Estáticas`, e inventario vivo de GitHub Issues (`#4`–`#36`) en `freddybit/sqa-project`.

| ID NC | Artefacto / Ubicación E1 | Descripción Resumida (E1) | Severidad | Estado Sesión `24/10/2026` & GitHub Issue | Evolución en Código / Arquitectura (`Sistema-Kalamo`) | Criterio(s) & Hallazgo(s) (`H-xx`) | Celda(s) Walkthrough | Casos Dinámicos & Defectos / Tickets Jira |
| :---: | :--- | :--- | :---: | :--- | :--- | :--- | :--- | :--- |
| **`NC-01`** | ERS §1.1 `HU1–HU5` | Ningún criterio usa formato Dado–Cuando–Entonces | Mayor | Confirmada \| `#4` (`OPEN`) | Sin BDD en ERS; las reglas de negocio pasaron incompletas al código | `AF-01, AF-03` \| `H-01, H-03` | `WT-05, WT-26` | `PU-01..38`, `PI-01..05` (`SCRUM-73, 75`) |
| **`NC-02`** | ERS §1.1.1 `HU1 Crear Préstamo` | No especifica comportamiento si libro no disponible o usuario inexistente | Mayor | Confirmada \| `#5` (`OPEN`) | `PrestamoServiceImpl.java:40` dejó pendiente `//Implementar la logica de negocio` | `AF-03` \| `H-03` | `WT-05, WT-08` | `PU-02..05, 09, 36`; `PI-02, 05` → `DEF-01, 02, 04, 11` (`SCRUM-43, 44, 46, 53`) |
| **`NC-03`** | ERS §1.1.2 `HU2 Crear Libro` | Sin escenarios de error ni atributo de unicidad del libro | Mayor | Confirmada \| `#6` (`OPEN`) | `LibroServiceImpl.saveLibro` valida `(titulo, autor)`, pero `updateLibro` (`L95-151`) lo omite y `Libro.java:11` carece de `UNIQUE` | `AF-03, TF-01, TF-04` \| `H-04, H-08, H-25` | `WT-30, WT-40` | `PU-14..16, 38, 49, 50`; `PI-11, 13` → `DEF-13, 24, 25` (`SCRUM-55, 66, 67`) |
| **`NC-04`** | ERS §1.1.4 `HU4 Crear Editorial` | «Editorial nueva» indefinida; sin escenarios de error | Mayor | Confirmada \| `#7` (`OPEN`) | `EditorialServiceImpl.saveEditorial` (`L27-29`) no valida duplicados; `Editorial.java:11` sin `UNIQUE` | `AF-02, AF-03, TF-04` \| `H-04, H-25` | `WT-01, WT-30` | `PU-34, 35`; `PI-07, 12` → `DEF-10` (`SCRUM-52`) |
| **`NC-05`** | ERS §1.1 `HU1–HU5` | Reglas de autorización sin criterio de aceptación | Mayor | Confirmada \| `#8` (`OPEN`) | `SecurityConfig.java:51` deja `/api/**` en `permitAll()`, sin autorización por rol en API | `AF-03, TF-02` \| `H-22, H-23` | `WT-19` | `PI-16, 17, 20`; `PS-01, 02` → `DEF-16, 32` (`SCRUM-58, 96`) |
| **`NC-06`** | ERS §1.1.1 `HU1 Crear Préstamo` | «Calcula fecha devolución esperada» indefinido y contradice UI | Mayor | Confirmada \| `#9` (`OPEN`) | UI exige ingreso manual; `PrestamoServiceImpl.java:45-48` y `Prestamo.java:25-29` duplican columnas y omiten validar fechas | `AF-03, AF-04, TF-08` \| `H-03, H-11, H-27` | `WT-07, WT-15` | `PU-06, 10, 47`; `PI-03` → `DEF-03, 22` (`SCRUM-45, 64`) |
| **`NC-07`** | ERS §1.1.5 `Crear Usuario` | Regla de 18 años sin criterio ni campo fecha de nacimiento | Mayor | Confirmada \| `#10` (`OPEN`) | Código sí implementó `fechaNacimiento` (`Usuario.java:30`, `UsuarioServiceImpl.java:45, 166`) | `AF-03, AF-04` \| `H-11` *(validación parcial)* | `WT-34` | `PU-24, 25`; `PI-15` *(PASS en servicio)* |
| **`NC-08`** | ERS §1.1.5 `Crear Usuario` | «Requisitos mínimos» e «inicia sesión automáticamente» ambiguos | Menor | Confirmada \| `#11` (`OPEN`) | `UsuarioServiceImpl.java:170` exige 8 caracteres con letra y número; sin `@Email` en DTO (`CrearUsuarioRequest.java:8`) | `AF-04` \| `H-11` | `WT-34` | `PU-23, 26, 40`; `PI-15` → `DEF-15` (`SCRUM-57`) |
| **`NC-09`** | ERS §1.1.5 `Crear Usuario` | Regla de eliminación fuera de alcance de HU | Menor | **Rechazada** (`S-01`) \| `#12` (`CLOSED not planned`) | **Nota Auditoría:** Rechazada en E1 como NC documental. *(Anomalía histórica en CSV de E2 corregida en §6.1: `DEF-07` traza a `NC-16/NC-21`, no a `NC-09`)* | *(No genera `H-xx`; excluida de TERN-E1)* | — | Trazabilidad depurada: `SCRUM-49` (`DEF-07`) libre de `NC-09` |
| **`NC-10`** | ERS §1.1.5 / Índice | HU5 sin ID/índice; rol «Bibliotecario» vs «Administrador» | Menor | Confirmada \| `#13` (`OPEN`) | `RolUsuario.java:4-5` usa `BIBLIOTECARIO`, `CustomUserDetailsService:37` mapea a `ROLE_ADMIN`, `DashboardController:13` busca `ROLE_ADMIN` | `AF-05` \| `H-17, H-24` | `WT-06, WT-20` | `PU-27, 45`; `PS-01, 02` → `DEF-20` (`SCRUM-62`) |
| **`NC-11`** | ERS §1.1.2 `HU2 Crear Libro` | Beneficio de la HU circular | Menor | **Rechazada** (`S-01`) \| `#14` (`CLOSED not planned`) | Redacción aceptada en sesión; no impacta implementación técnica | — | — | Excluida (`TR-IA-E1`) |
| **`NC-12`** | ERS §1.1.3 `HU3 Crear Autor` | Reglas exigen Nombre y Apellidos; UI solo tiene «Nombre» | Mayor | Confirmada \| `#15` (`OPEN`) | `Autor.java:24` y `FormularioAutor.jsx:105` usan campo único `nombre`; `AutorServiceImpl.java:24` valida unicidad sin `UNIQUE` en BD | `TF-04, AF-04` \| `H-16, H-25` | `WT-13, WT-30` | `PU-31, 32, 39, 49`; `PI-11`; `PS-03` → `DEF-14, 24` (`SCRUM-56, 66`) |
| **`NC-13`** | ERS §1.1.1 / Brief / DAS | Contradicción de permisos sobre quién crea préstamos | Mayor | Confirmada \| `#16` (`OPEN`) | `Login.jsx:23` solo permite `BIBLIOTECARIO`; `SecurityConfig.java:51` deja `/api/v1/prestamos` abierto sin validar rol | `AF-03, TF-02` \| `H-22` | `WT-19` | `PI-20`; `PS-02` → `DEF-32` (`SCRUM-96`) |
| **`NC-14`** | Brief §2 / DAS §2.1 / ERS | Brief/DAS listan 10 HU en Sprint 1; ERS solo especifica 5 (faltan ediciones) | Mayor | Confirmada \| `#17` (`OPEN`) | En el código existen endpoints de edición, pero `updateLibro` omite unicidad, `updateEditorial` usa `.get()`, y `editarPrestamo` no existe en controller | `AF-03, AF-02, AF-06` \| `H-04, H-18` | `WT-01, WT-23` | `PU-18, 34, 35, 37, 38`; `PI-12`; `CP-RECH-07` → `DEF-10, 12, 13` (`SCRUM-52, 54, 55`) |
| **`NC-15`** | ERS §2.2 Aprendizabilidad | Umbral 60% incompatible con WCAG 3.2.3 | Mayor | Confirmada \| `#18` (`OPEN`) | `App.js:64-121` define menú lateral fijo, mientras existen 12 archivos legacy en `src/page/` con rutas paralelas rotas | `AF-05` \| `H-17` | `WT-09, WT-10` | `CP-RECH-02`; cobertura Jest (`SyntaxError` en legacy) |
| **`NC-16`** | ERS §2.3 Confidencialidad | No define permisos del rol Usuario; «editar la BD» ambiguo | Mayor | Confirmada \| `#19` (`OPEN`) | `SecurityConfig.java:51` expone todo `/api/**`, `UsuarioController:35` expone hashes, `login` acepta `activo=false`, `eliminarUsuario` borra físicamente | `AF-03, AF-06, TF-02` \| `H-05, H-06, H-22, H-23` | `WT-19, WT-37` | `PU-29, 41, 42`; `PI-17, 18, 20` → `DEF-07, 16, 17, 32` (`SCRUM-49, 58, 59, 96`) |
| **`NC-17`** | ERS §2.4 Modularidad | Denominador del 20% ambiguo y nota informal | Mayor | Confirmada \| `#20` (`OPEN`) | `LibroServiceImpl` (comp. 36) y `UsuarioServiceImpl` (comp. 46) presentan alta complejidad y acoplamiento; `LibroServiceAdapter` muerto | `AF-05, AF-02` \| `H-07, H-17` | `WT-20, WT-34` | `PU-17, 37` + análisis complejidad JaCoCo |
| **`NC-18`** | ERS §2.1 Adaptabilidad | «Totalmente adaptable» sin resoluciones/dispositivos | Menor | **Rechazada** (`S-01`) \| `#21` (`CLOSED not planned`) | Versiones mínimas de navegador aceptadas en E1; sin cambio en código | — | — | Excluida (`TR-IA-E1`) |
| **`NC-19`** | ERS §2.2 / pie página | Numeración y erratas (`2.3.1 Apredizabilidad`, año 2024) | Menor | Confirmada \| `#22` (`OPEN`) | No conformidad documental pura de la ERS | *(Documental E1)* | — | Seguimiento en GitHub `#22` |
| **`NC-20`** | DAS §1.1.1 / §1.4 / §1.5.2 | Contradicción SQLite vs PostgreSQL | **Crítica** | Confirmada \| `#23` (`OPEN`) | `application.yml:7-18` usa PostgreSQL fijo (`localhost:5432/kalamodb`) con credenciales en claro y `ddl-auto: update` sin Flyway | `DI-04, RE-02, RE-04` \| `H-21, H-29` | `WT-17, WT-29, WT-33` | `PI-01..20` sobre PostgreSQL 16 real (`CP-RECH-05, 06`); `SCRUM-82, 92, 94` |
| **`NC-21`** | DAS §1.4 Decisión 1 | Sin control transaccional (`@Transactional` / rollback) en operaciones multi-entidad | **Crítica** | Confirmada \| `#24` (`OPEN`) | Materializada directamente en `PrestamoServiceImpl.java:33-121` (`0` `@Transactional`), dejando libros bloqueados o inconsistentes | `TF-04, AF-03, RE-01` \| `H-03, H-05, H-25` | `WT-05, WT-08, WT-22, WT-37` | `PU-05, 09, 29, 53`; `PI-02, 05, 06` → `DEF-02, 04, 07, 28` (`SCRUM-44, 46, 49, 70`) |
| **`NC-22`** | DAS §2.1.4 `exception` | Sin política de excepciones; dos manejadores globales | Mayor | Confirmada \| `#25` (`OPEN`) | Coexisten `GlobalExceptionHandler` (incompleto/comentado/sin `@ExceptionHandler`) y `RestResponseEntityExceptionHandler`, más 3 formatos de error | `TF-01, TF-02, TF-03, TF-06, RE-01` \| `H-08, 09, 10, 13, 14, 22, 26, 28` | `WT-01, 03, 21, 24, 25, 40` | `PU-20, 48, 50, 52`; `PI-09, 10, 12, 13, 19`; `PS-09, 10` → `DEF-06, 23, 25, 27, 31` (`SCRUM-48, 65, 67, 69, 95`) |
| **`NC-23`** | DAS §2.1.1 Vista de datos | Vista de datos «No se realiza» | Mayor | Confirmada \| `#26` (`OPEN`) | Al faltar modelo ER, quedaron sin `UNIQUE` `autores.nombre` y `libros(titulo, autor_id)`, y columna huérfana `fecha_devolucion_esperada` | `TF-04, RE-02` \| `H-25, H-29` | `WT-15, WT-30, WT-33` | `PU-49`; `PI-11` → `DEF-24` (`SCRUM-66`) |
| **`NC-24`** | DAS §1.2 Modelo dominio | Multiplicidades incompatibles (`Préstamo-Libro 1:1`, `Autor 1-Libro 1..*`) | Mayor | Confirmada \| `#27` (`OPEN`) | `Prestamo.java:18` usa `@ManyToOne` (N:1), pero `PrestamoServiceImpl` no valida disponibilidad única activa del libro | `AF-03, DI-02` \| `H-03, H-15` | `WT-05, WT-35` | `PU-04, 05, 36`; `PI-02` → `DEF-01, 02, 11` (`SCRUM-43, 44, 53`) |
| **`NC-25`** | DAS §1.3.3 / `config` | No describe autorización por rol en `SecurityConfig.java` | Mayor | Confirmada \| `#28` (`OPEN`) | `SecurityConfig.java:51` deja `/api/**` abierto sin roles y omite `/error`, causando redirección a `/login` y exposición de `/api/v1/usuarios` | `TF-02, AF-03` \| `H-22` | `WT-19` | `PI-10, 12, 13, 19, 20`; `PS-10` → `DEF-31, 32` (`SCRUM-95, 96`) |
| **`NC-26`** | DAS General | Sin stakeholders, concerns ni viewpoints | Menor | **Rechazada** (`S-02`) \| `#29` (`CLOSED not planned`) | Plantilla institucional del curso no exige la sección | — | — | Excluida (`TR-IA-E1`) |
| **`NC-27`** | DAS §1.4 | Decisiones sin alternativas ni consecuencias | Menor | **Rechazada** (`S-02`) \| `#30` (`CLOSED not planned`) | Tabla sigue plantilla del curso | — | — | Excluida (`TR-IA-E1`) |
| **`NC-28`** | DAS §2.1.2 | Diagrama de clases ilegible en documento | Menor | **Rechazada** (`S-02`) \| `#31` (`CLOSED not planned`) | DAS incluye enlace en alta resolución | — | — | Excluida (`TR-IA-E1`) |
| **`NC-29`** | DAS General | Errores de forma, plantilla residual y `exception/dto` | Menor | Confirmada \| `#32` (`OPEN`) | Se mantiene en el código el paquete `org.kalamo.backend.exception.dto` con todos los DTOs de negocio (`CrearLibroRequest`, etc.) y comentarios residuales | `AF-05` \| `H-17` | `WT-20` | Higiene estructural (`SCRUM-77`) |
| **`NC-30`** | Brief §1 Necesidad | Metas del mapa de impacto no son objetivos medibles | Mayor | Confirmada \| `#33` (`OPEN`) | No conformidad documental de negocio en Brief | *(Documental E1)* | — | Seguimiento en GitHub `#33` |
| **`NC-31`** | Brief §2 Backlog | Backlog no cubre al actor Usuario | Mayor | Confirmada \| `#34` (`OPEN`) | `Login.jsx:72` muestra «estará disponible próximamente» para usuarios | `AF-05` \| `H-17` | — | `PS-02` confirma bloqueo de rol `USUARIO` |
| **`NC-32`** | Brief §3 Restricciones | «Operar exclusivamente en Venezuela» no verificable | Menor | **Rechazada** (`S-03`) \| `#35` (`CLOSED not planned`) | Restricción de alto nivel aceptable en Brief | — | — | Excluida (`TR-IA-E1`) |
| **`NC-33`** | Brief Encabezado / §2 | Versionado incoherente y erratas («Consular») | Menor | Confirmada \| `#36` (`OPEN`) | No conformidad documental pura del Brief | *(Documental E1)* | — | Seguimiento en GitHub `#36` |

---

## 3. Sección B — Matriz Completa del Walkthrough (`WT-01` a `WT-41` + `WT-NA-01` a `WT-NA-03`)

Fuente verificada: [`docs/apendices/Walkthrough.pdf`](../apendices/Walkthrough.pdf) (11 aspectos × 4 subcaracterísticas = **44 celdas**, **41 evaluables** y **3 No aplica**). Las 4 celdas marcadas con `★` corresponden a los **4 escenarios críticos señalados en la pág. 9 de `Walkthrough.pdf`** para confirmación en vivo y los 4 fueron confirmados como fallos reales en la Fase Dinámica.

| ID WT | Aspecto | Subcaracterística | Veredicto Walkthrough | Escenario y Archivo:Línea Verificado (`Sistema-Kalamo`) | Criterio(s) & `H-xx` | Pruebas Dinámicas (`PU/PI/PS`) & Defecto (`DEF-xx`) | Jira |
| :---: | :--- | :--- | :---: | :--- | :---: | :--- | :---: |
| **`WT-01`** | Funciones | Madurez | **Falla** | `PUT /api/v1/editoriales/999` → `EditorialServiceImpl.java:33` (`.findById(id).get()` lanza `NoSuchElementException`) | `AF-02` \| `H-04` | `PU-35`, `PI-12` → `DEF-10, DEF-31` | `SCRUM-52, 74, 95` |
| **`WT-02`** | Funciones | Disponibilidad | **Falla** | `FormularioLibro.jsx:40-49` ejecuta `await getAutores()` y `await getEditoriales()` en serie sin timeout | `DI-01` \| `H-19` | `PU-44`, `PS-08` → `DEF-19` | `SCRUM-61, 79` |
| **`WT-03`** | Funciones | Tolerancia a fallos | **Falla** | `AutorController.java:60-62` `catch (Exception ex)` devuelve `500` silencioso sin logger (`RE-01` / `TF-03`) | `TF-03, RE-01` \| `H-22, H-28` | Inspección directa / `PS-10` (catch genérico) | `SCRUM-85, 91` |
| **`WT-04`** | Funciones | Recuperabilidad | **Falla** | `ListaLibros.jsx:64` (y resto de `Lista*.jsx`) `if (error) return <p>` destruye toda la vista ante HTTP `409` | `RE-03` \| `H-28` | `PU-55`, `PS-06` → `DEF-30` | `SCRUM-72, 93` |
| **`WT-05`** ★ | Lógica | Madurez | **Falla** ★ | `PrestamoServiceImpl.java:33-51` (`L40: //Implementar la logica de negocio`) permite doble préstamo activo del mismo libro | `AF-03` \| `H-03` | `PU-04, 05, 36`; `PI-02` → `DEF-01, 02, 11` | `SCRUM-43, 44, 53, 75` |
| **`WT-06`** | Lógica | Disponibilidad | **Falla** | `DashboardController.java:11-28` redirige `/dashboard → /admin` sin vistas ni motor de plantillas; NPE si `auth == null` (`L13`) | `AF-02, AF-05` \| `H-17, H-24` | `PU-45` → `DEF-20` | `SCRUM-62, 74, 77` |
| **`WT-07`** | Lógica | Tolerancia a fallos | **Falla** | `PrestamoController.java:30` sin `@Valid` y `PrestamoServiceImpl.java:40-50` sin validar `fechaFinEsperada > fechaInicio` | `AF-03, AF-04` \| `H-03, H-11` | `PU-06, 47, 51`; `PI-03` → `DEF-03, 22, 26` | `SCRUM-45, 64, 68, 75, 76` |
| **`WT-08`** | Lógica | Recuperabilidad | **Falla** | `PrestamoServiceImpl.java:110-121` (`marcarComoDevuelto`) no restaura `libro.setEstado(DISPONIBLE)` | `AF-03` \| `H-03` | `PU-09`; `PI-05` → `DEF-04` | `SCRUM-46, 75` |
| **`WT-09`** | Sintaxis | Madurez | **Falla (latente)** | `page/prestamos.js:6` (`await import` no `async`), `page/common.js:36, 38` (backticks escapados), `main.js:9-10` | `AF-05` \| `H-17` | Jest coverage (`SyntaxError`), `CP-RECH-02` | `SCRUM-77` |
| **`WT-10`** | Sintaxis | Disponibilidad | **Pasa con obs.** | `npm run build` compila (`index.js` no importa `page/*`), pero emite 4 warnings ESLint (`FormularioAutor/Editorial/Usuario/Login`) | `AF-05` \| `H-17` | Build de producción React (`Informe PU §1`) | `SCRUM-77` |
| **`WT-11`** | Sintaxis | Tolerancia a fallos | **Pasa con obs.** | `ListaPrestamos.jsx:92-93, 112-113` lee `prestamo.libro.titulo` y `prestamo.usuario.nombreCompleto` sin `?.` | `TF-06` \| `H-26` | `PU-52` (Caso A: `TypeError`) → `DEF-27` | `SCRUM-69, 88` |
| **`WT-12`** | Sintaxis | Recuperabilidad | **Pasa** | `ListaLibros.jsx:13-24` (`try → catch → finally { setCargando(false); }`) libera spinner correctamente | — *(Único Pasa puro)* | `PU-55` (verificación carga inicial) | — |
| **`WT-13`** | Atributos | Madurez | **Falla** | `Autor.java:26-31` y `CrearAutorRequest.java:12-15` tipan fechas como `String`; `Libro.java:29` y `CrearLibroRequest.java:21` sin rango | `AF-04` \| `H-16` | `PU-39` → `DEF-14` | `SCRUM-56, 76` |
| `WT-NA-01` | Atributos | Disponibilidad | *No aplica* | No aplica por naturaleza estructural del aspecto en disponibilidad | — | — | — |
| **`WT-14`** | Atributos | Tolerancia a fallos | **Falla** | Ninguna entidad (`Usuario.java`, `Libro.java`, `Autor.java`, `Editorial.java`, `Prestamo.java`) define `@Version` | `TF-05` \| `H-25` | `CP-RECH-04` (verificación estática directa) | `SCRUM-87` |
| **`WT-15`** | Atributos | Recuperabilidad | **Pasa con obs.** | `Prestamo.java:25-29` y `PrestamoServiceImpl.java:46-48, 91-92` duplican `fecha_fin_esperada` y `fecha_devolucion_esperada` | `RE-02, TF-04` \| `H-25, H-29` | `PU-01, PU-12`; `PI-01` | `SCRUM-86, 92` |
| **`WT-16`** ★ | Variables | Madurez | **Falla** ★ | `LibroServiceImpl.java:67, 132` evalúa `getId() != 0L` sobre `Long` nulo creado por `LibroMapper.java:46-52` | `AF-02` \| `H-07` | `PU-17, 37`; `PI-10` → `DEF-05, 12, 31` | `SCRUM-47, 54, 74, 95` |
| **`WT-17`** | Variables | Disponibilidad | **Falla** | `application.yml:7-9` fija `localhost:5432/kalamodb`, `postgres`/`josea`; `api.js:4` fija `http://localhost:8080/api/v1` | `DI-04` \| `H-21` | `PU-43` → `DEF-18` | `SCRUM-60, 82` |
| **`WT-18`** | Variables | Tolerancia a fallos | **Pasa con obs.** | `FormularioUsuario.jsx:104-105` y `FormularioLibro.jsx:15-17` envían texto y dependen de coerción implícita de Jackson | `AF-04` \| `H-11` | `PS-04` (conversión funcional), riesgo tipado | `SCRUM-76` |
| **`WT-19`** | Variables | Recuperabilidad | **Falla** | `App.js:220` valida sesión solo con `localStorage.getItem('user')`; `UsuarioController.java:64` y `SecurityConfig.java:51` no revalidan `activo=false` | `AF-03, TF-02, DI-03` \| `H-22, H-23` | `PU-41`; `PI-17, 20`; `PS-01` → `DEF-16, 32` | `SCRUM-58, 75, 96` |
| **`WT-20`** | Clases | Madurez | **Pasa con obs.** | `LibroServiceAdapter.java:19-68` coexiste sin uso con `@Primary` `LibroServiceImpl`; `UsuarioNoEncontradoException.java:3-8` duplicada | `AF-05` \| `H-17` | JaCoCo reporta `0%` uso real de clases muertas | `SCRUM-77` |
| `WT-NA-02` | Clases | Disponibilidad | *No aplica* | No aplica por naturaleza estructural del aspecto en disponibilidad | — | — | — |
| **`WT-21`** ★ | Clases | Tolerancia a fallos | **Falla** ★ | `GlobalExceptionHandler.java:87-116` tiene `UsuarioConPrestamosPendientesException` comentado y `handleUnexpected` sin `@ExceptionHandler` | `TF-01, TF-02` \| `H-08, H-09, H-14` | `PU-50`; `PI-13, 19`; `PS-10` → `DEF-25, 31` | `SCRUM-67, 83, 84, 95` |
| **`WT-22`** | Clases | Recuperabilidad | **Falla** | `PrestamoServiceImpl.java:33-121` carece de `@Transactional`; fallos parciales no hacen rollback (`eliminarPrestamo` `L97-102` deja libro `PRESTADO`) | `TF-04, RE-01` \| `H-05, H-25` | `PU-53`; `PI-06` → `DEF-28` | `SCRUM-70, 86, 91` |
| **`WT-23`** | Interfaces | Madurez | **Falla (latente)** | `api.js:78-87` define `PUT /prestamos/{id}` inexistente en `PrestamoController.java`; `LibroServiceImpl.java:159-162` (`findByIsbn`) retorna `Optional.empty()` | `AF-06` \| `H-18` | Verificación estática (`CP-RECH-03, CP-RECH-07`) | `SCRUM-78` |
| `WT-NA-03` | Interfaces | Disponibilidad | *No aplica* | No aplica por naturaleza estructural del aspecto en disponibilidad | — | — | — |
| **`WT-24`** | Interfaces | Tolerancia a fallos | **Pasa con obs.** | `AutorServiceImpl.java:79` y `UsuarioServiceImpl.java:109` retornan `null` (`404` sin cuerpo) vs `LibroNotFoundException` (`404` con mensaje) | `AF-02, TF-01, TF-06` \| `H-04, H-26` | `PU-30, 33, 48` → `DEF-08, 09, 23` | `SCRUM-50, 51, 65, 74, 83` |
| **`WT-25`** | Interfaces | Recuperabilidad | **Falla** | Backend retorna `{"mensaje": ...}` (`GlobalExceptionHandler.java:21`), pero `FormularioUsuario.jsx:68` (y otros 5 formularios) leen `.message` | `TF-06` \| `H-26` | `PU-52` (Caso B), `PS-09` → `DEF-27` | `SCRUM-69, 88` |
| **`WT-26`** | Librerías | Madurez | **Falla** | `backend/src/test/**` solo tiene `BackendApplicationTests` (requiere PostgreSQL local) + 4 stubs vacíos; `pom.xml` sin JaCoCo | `AF-01` \| `H-01, H-02` | `Informe PU §1`, JaCoCo `60.36% < 70%` | `SCRUM-73` |
| **`WT-27`** | Librerías | Disponibilidad | **Falla** | `backend/pom.xml:32-85` no incluye `spring-boot-starter-actuator` → no existe `/actuator/health` | `DI-03` \| `H-20` | `PI-20` → `DEF-32` | `SCRUM-81, 96` |
| **`WT-28`** | Librerías | Tolerancia a fallos | **Falla** | `frontend/src/services/api.js:3-8` crea `axios.create` sin `timeout` ni interceptores; cada método solo hace `console.error` y relanza | `DI-01` \| `H-19` | `PU-43, 44`; `PS-08` → `DEF-18, 19` | `SCRUM-60, 61, 79` |
| **`WT-29`** | Librerías | Recuperabilidad | **Falla** | `pom.xml` sin Flyway/Liquibase (`application.yml:14` `ddl-auto: update`) y `0` loggers SLF4J en backend (`GlobalExceptionHandler.java:108`) | `RE-01, RE-02` \| `H-28, H-29` | Inspección estática (`CP-RECH-05`) | `SCRUM-91, 92` |
| **`WT-30`** | Estructuras BD | Madurez | **Falla** | `Autor.java:13` y `Libro.java:11` sin `UNIQUE`; `LibroServiceImpl.java:53` deja escapar `IncorrectResultSizeDataAccessException` | `TF-04` \| `H-25` | `PU-49`; `PI-11` → `DEF-24` | `SCRUM-66, 86` |
| **`WT-31`** | Estructuras BD | Disponibilidad | **Falla** | `LibroController.java:38-41` (`findAllLibros()`) y resto de servicios listan sin `Pageable` ni límite | `DI-02` \| `H-15` | `PU-46` (`500` libros sin paginar) → `DEF-21` | `SCRUM-63, 80` |
| **`WT-32`** | Estructuras BD | Tolerancia a fallos | **Falla** | `LibroServiceImpl.java:154-156` (`deleteById` en Boot 3.5.7 no lanza `EmptyResultDataAccessException` → devuelve `204` en ID `999`) | `TF-01` \| `H-13` | `PU-20`; `PI-08` (FK `409` OK), `PI-09` (`204` FAIL) → `DEF-06` | `SCRUM-48, 83` |
| **`WT-33`** | Estructuras BD | Recuperabilidad | **Falla** | `application.yml:14` (`ddl-auto: update`) deja columnas huérfanas (`Prestamo.fecha_devolucion_esperada`) y no hay respaldo documentado de `kalamodb` | `RE-02, RE-04` \| `H-29` | Inspección estática (`CP-RECH-05, CP-RECH-06`) | `SCRUM-92, 94` |
| **`WT-34`** | Algoritmos | Madurez | **Pasa con obs.** | `UsuarioServiceImpl.java:166-180` valida edad >= 18 y contraseña correctamente, pero `LibroServiceImpl` duplica búsqueda de autor/editorial (`L42-81` y `L106-148`) | `AF-02, AF-03` \| `H-07` | `PU-17, 21..27, 37`; `PI-10, 15` → `DEF-05, 12` | `SCRUM-47, 54, 74` |
| **`WT-35`** | Algoritmos | Disponibilidad | **Falla** | `Prestamo.java:14, 18` y `Libro.java:24, 31` usan `@ManyToOne` `EAGER` produciendo consultas N+1 visibles con `show-sql: true` | `DI-02, DI-04` \| `H-15, H-21` | `PU-46` + inspección SQL Hibernate | `SCRUM-80, 82` |
| **`WT-36`** | Algoritmos | Tolerancia a fallos | **Falla** | Race condition check-then-act en `UsuarioServiceImpl:35`, `AutorServiceImpl:24`, `LibroServiceImpl:84` sin `UNIQUE` en autores/libros ni traducción SQL | `TF-04` \| `H-25` | `PU-49`; `PI-11, 14` → `DEF-24` | `SCRUM-66, 86` |
| **`WT-37`** | Algoritmos | Recuperabilidad | **Falla** | `UsuarioServiceImpl.java:128` ejecuta `usuarioRepository.delete(usuario)` (borrado físico) pese a existir `activo` en `Usuario.java:33` | `AF-03, RE-01` \| `H-05` | `PU-29`; `PI-19`; `PS-10` → `DEF-07` | `SCRUM-49, 75, 91` |
| **`WT-38`** | APIs | Madurez | **Falla** | `PrestamoController.java:30` sin `@Valid` acepta `{}`; `API.md:5` documenta `/api/libros` vs `/api/v1/libros` (`LibroController:27, 54`) | `AF-04, AF-06` \| `H-11, H-18` | `PU-51`; `PI-03` → `DEF-26` | `SCRUM-68, 76, 78` |
| **`WT-39`** | APIs | Disponibilidad | **Falla** | `WebConfig.java:13` fija `localhost:3000` vs `@CrossOrigin` en `EditorialController:21`; sin endpoint de salud | `DI-03, DI-04` \| `H-20, H-21` | `PI-20` → `DEF-32` | `SCRUM-81, 82, 96` |
| **`WT-40`** | APIs | Tolerancia a fallos | **Falla** | `POST /api/v1/libros` con `autorId=999` lanza `AutorNotFoundException` sin handler en `GlobalExceptionHandler` → `/error → /login` | `TF-01, TF-02` \| `H-08, H-22` | `PU-50`; `PI-13` → `DEF-25, 31` | `SCRUM-67, 83, 84, 95` |
| **`WT-41`** ★ | APIs | Recuperabilidad | **Falla** ★ | `FormularioPrestamo.jsx:77-112, 148` no deshabilita el botón *Guardar* ni hace idempotente `POST /prestamos`; doble clic duplica | `TF-07` \| `H-27` | `PU-54`; `PS-07` → `DEF-29` | `SCRUM-71, 89` |

---

## 4. Sección C — Matriz Bidireccional Completa: Casos Dinámicos (`85`), Defectos (`DEF-01`–`DEF-32`) y Evidencias CI/CD

### 4.1 Tabla C.1 — Trazabilidad Bidireccional de los 32 Defectos Confirmados (`DEF-01` a `DEF-32`)

| ID Defecto | Caso(s) de Prueba (`PU / PI / PS`) | Ticket Jira Defecto | Criterio(s) (`AF/DI/TF/RE`) & Jira | Hallazgo(s) (`H-xx`) | Celda(s) WT | NC / Issue E1 Origen | Ubicación Exacta (`Sistema-Kalamo`) | Evidencia de Ejecución & CI/CD |
| :---: | :--- | :---: | :--- | :---: | :---: | :--- | :--- | :--- |
| **`DEF-01`** | `PU-04`, `PI-02`, `PS-07` | `SCRUM-43` | `AF-03` (`SCRUM-75`) | `H-03` | `WT-05` | `NC-01, NC-02, NC-24` (`#4, #5, #27`) | `PrestamoServiceImpl.java:40` | `PrestamoServiceImplTest` (`47728760924`), `PrestamoIntegrationTest`, `e2e-results.json` |
| **`DEF-02`** | `PU-05`, `PI-02` | `SCRUM-44` | `AF-03` (`SCRUM-75`) | `H-03` | `WT-05` | `NC-02, NC-21, NC-24` (`#5, #24, #27`) | `PrestamoServiceImpl.java:42-50` | `PrestamoServiceImplTest` (`47728760924`), `PrestamoIntegrationTest` |
| **`DEF-03`** | `PU-06`, `PI-03` | `SCRUM-45` | `AF-03` (`SCRUM-75`) | `H-03` | `WT-07` | `NC-01, NC-06` (`#4, #9`) | `PrestamoServiceImpl.java:40-49` | `PrestamoServiceImplTest` (`47728760924`), `PrestamoIntegrationTest` |
| **`DEF-04`** | `PU-09`, `PI-05` | `SCRUM-46` | `AF-03` (`SCRUM-75`) | `H-03` | `WT-08` | `NC-02, NC-21` (`#5, #24`) | `PrestamoServiceImpl.java:110-121` | `PrestamoServiceImplTest` (`47728760924`), `PrestamoIntegrationTest` |
| **`DEF-05`** | `PU-17`, `PI-10` | `SCRUM-47` | `AF-02` (`SCRUM-74`) | `H-07` | `WT-16, 34` | `NC-17` (`#20`) | `LibroServiceImpl.java:67` | `LibroServiceImplTest` (`ERROR NPE`, `47728760924`), `LibroAutorEditorialIntegrationTest` |
| **`DEF-06`** | `PU-20`, `PI-09` | `SCRUM-48` | `TF-01` (`SCRUM-83`) | `H-13` | `WT-32` | `NC-22` (`#25`) | `LibroServiceImpl.java:154-156` | `LibroServiceImplTest` (`47728760924`), `LibroAutorEditorialIntegrationTest` |
| **`DEF-07`** | `PU-29` | `SCRUM-49` | `AF-03, RE-01` (`SCRUM-75, 91`) | `H-05` | `WT-37` | `NC-16, NC-21` (`#19, #24`) *(sin `NC-09`)* | `UsuarioServiceImpl.java:128` | `UsuarioServiceImplTest` (`47728760924`) |
| **`DEF-08`** | `PU-30` | `SCRUM-50` | `AF-02` (`SCRUM-74`) | `H-04` | `WT-24` | `NC-14, NC-22` (`#17, #25`) | `UsuarioServiceImpl.java:108-110` | `UsuarioServiceImplTest` (`47728760924`) |
| **`DEF-09`** | `PU-33` | `SCRUM-51` | `AF-02, TF-01` (`SCRUM-74, 83`) | `H-04` | `WT-24` | `NC-22` (`#25`) | `AutorServiceImpl.java:78-80` | `AutorServiceImplTest` (`47728760924`) |
| **`DEF-10`** | `PU-35`, `PI-12` | `SCRUM-52` | `AF-02` (`SCRUM-74`) | `H-04` | `WT-01` | `NC-04, NC-14, NC-22` (`#7, #17, #25`) | `EditorialServiceImpl.java:33` | `EditorialServiceImplTest` (`47728760924`), `LibroAutorEditorialIntegrationTest` |
| **`DEF-11`** | `PU-36` | `SCRUM-53` | `AF-03` (`SCRUM-75`) | `H-03` | `WT-05` | `NC-02, NC-24` (`#5, #27`) | `PrestamoServiceImpl.java:37-50` | `PrestamoServiceImplTest` (`47728760924`) |
| **`DEF-12`** | `PU-37` | `SCRUM-54` | `AF-02` (`SCRUM-74`) | `H-07` | `WT-16, 34` | `NC-14, NC-17` (`#17, #20`) | `LibroServiceImpl.java:132` | `LibroServiceImplTest` (`ERROR NPE`, `47728760924`) |
| **`DEF-13`** | `PU-38` | `SCRUM-55` | `AF-03` (`SCRUM-75`) | `H-04` | `WT-01` | `NC-03, NC-14` (`#6, #17`) | `LibroServiceImpl.java:95-151` | `LibroServiceImplTest` (`47728760924`) |
| **`DEF-14`** | `PU-39` | `SCRUM-56` | `AF-04` (`SCRUM-76`) | `H-16` | `WT-13` | `NC-12` (`#15`) | `CrearAutorRequest.java:12-15`, `CrearLibroRequest.java:21-22` | `DtoBeanValidationUnitTest` (`47728760924`) |
| **`DEF-15`** | `PU-40` | `SCRUM-57` | `AF-04` (`SCRUM-76`) | `H-11` | `WT-34` | `NC-08` (`#11`) | `CrearUsuarioRequest.java:5-12` | `DtoBeanValidationUnitTest` (`47728760924`) |
| **`DEF-16`** | `PU-41`, `PI-17` | `SCRUM-58` | `AF-03` (`SCRUM-75`) | `H-23` | `WT-19` | `NC-05, NC-16` (`#8, #19`) | `UsuarioController.java:64-70` | `UsuarioControllerUnitTest` (`47728760924`), `UsuarioYSeguridadIntegrationTest` |
| **`DEF-17`** | `PU-42`, `PI-18` | `SCRUM-59` | `AF-06` (`SCRUM-78`) | `H-06` | `WT-24` | `NC-16` (`#19`) | `UsuarioController.java:35-49` | `UsuarioControllerUnitTest` (`47728760924`), `UsuarioYSeguridadIntegrationTest` |
| **`DEF-18`** | `PU-43` | `SCRUM-60` | `DI-01, DI-04` (`SCRUM-79, 82`) | `H-19, H-21` | `WT-17, 28` | `NC-20` (`#23`) | `frontend/src/services/api.js:3-8` | `confiabilidad.test.js` (`47728760924`) |
| **`DEF-19`** | `PU-44`, `PS-08` | `SCRUM-61` | `DI-01, RE-03` (`SCRUM-79, 93`) | `H-19, H-28` | `WT-02, 28` | `NC-22` (`#25`) | `FormularioLibro.jsx:40-50, 126` | `confiabilidad.test.js` (`47728760924`), `e2e-results.json` |
| **`DEF-20`** | `PU-45` | `SCRUM-62` | `AF-05, AF-02` (`SCRUM-77, 74`) | `H-24` | `WT-06` | `NC-10` (`#13`) | `DashboardController.java:12-18` | `DashboardControllerUnitTest` (`47728760924`) |
| **`DEF-21`** | `PU-46` | `SCRUM-63` | `DI-02` (`SCRUM-80`) | `H-15` | `WT-31, 35` | `NC-24` (`#27`) | `LibroController.java:38-41`, `LibroServiceImpl.java:35-37` | `LibroControllerUnitTest` (`47728760924`) |
| **`DEF-22`** | `PU-47` | `SCRUM-64` | `AF-02, AF-04` (`SCRUM-74, 76`) | `H-11` | `WT-07` | `NC-06` (`#9`) | `PrestamoServiceImpl.java:40-50, 86` | `PrestamoServiceImplTest` (`47728760924`) |
| **`DEF-23`** | `PU-48` | `SCRUM-65` | `TF-01` (`SCRUM-83`) | `H-10, H-13` | `WT-24, 32` | `NC-22` (`#25`) | `AutorServiceImpl.java:41, 73-75` | `AutorServiceImplTest` (`47728760924`) |
| **`DEF-24`** | `PU-49`, `PI-11` | `SCRUM-66` | `TF-04` (`SCRUM-86`) | `H-25` | `WT-30, 36` | `NC-03, NC-12, NC-23` (`#6, #15, #26`) | `LibroServiceImpl.java:53`, `Autor.java:13`, `Libro.java:11` | `LibroServiceImplTest` (`47728760924`), `LibroAutorEditorialIntegrationTest` |
| **`DEF-25`** | `PU-50`, `PI-13, 19`, `PS-10` | `SCRUM-67` | `TF-01, TF-02, TF-06` (`SCRUM-83, 84, 88`) | `H-08, H-09, H-14` | `WT-21, 40` | `NC-22` (`#25`) | `GlobalExceptionHandler.java:87-116` | `GlobalExceptionHandlerControllerUnitTest` (`47728760924`), Integración, `e2e-results.json` |
| **`DEF-26`** | `PU-51` | `SCRUM-68` | `AF-04` (`SCRUM-76`) | `H-11, H-12` | `WT-38` | `NC-01, NC-06` (`#4, #9`) | `EditorialController.java:33`, `PrestamoController.java:30`, `CrearPrestamoRequest.java:8-13` | `EditorialYPrestamoControllerUnitTest` (`47728760924`) |
| **`DEF-27`** | `PU-52`, `PS-09` | `SCRUM-69` | `TF-06` (`SCRUM-88`) | `H-26` | `WT-11, 25` | `NC-22` (`#25`) | `ListaPrestamos.jsx:92-93`, `FormularioUsuario.jsx:68` | `confiabilidad.test.js` (`47728760924`), `e2e-results.json` |
| **`DEF-28`** | `PU-53`, `PI-06` | `SCRUM-70` | `RE-01, TF-04` (`SCRUM-91, 86`) | `H-05, H-25` | `WT-22` | `NC-21` (`#24`) | `PrestamoServiceImpl.java:97-102` | `PrestamoServiceImplTest` (`47728760924`), `PrestamoIntegrationTest` |
| **`DEF-29`** | `PU-54`, `PS-07` | `SCRUM-71` | `TF-07` (`SCRUM-89`) | `H-27` | `WT-41` | `NC-01, NC-02` (`#4, #5`) | `FormularioPrestamo.jsx:77-112, 148` | `confiabilidad.test.js` (`47728760924`), `e2e-results.json` |
| **`DEF-30`** | `PU-55`, `PS-06`, `PS-10` | `SCRUM-72` | `RE-03` (`SCRUM-93`) | `H-28` | `WT-04` | `NC-22` (`#25`) | `ListaLibros.jsx:64` | `confiabilidad.test.js` (`47728760924`), `e2e-results.json` |
| **`DEF-31`** | `PI-10, 12, 13, 19`, `PS-10` | `SCRUM-95` | `TF-01, TF-02, TF-06` (`SCRUM-83, 84, 88`) | `H-08, H-09, H-14, H-22` | `WT-21, 40` | `NC-22, NC-25` (`#25, #28`) | `SecurityConfig.java:51` + `GlobalExceptionHandler.java:107` | `LibroAutorEditorialIntegrationTest`, `UsuarioYSeguridadIntegrationTest`, `e2e-results.json` |
| **`DEF-32`** | `PI-20` | `SCRUM-96` | `DI-03, AF-03` (`SCRUM-81, 75`) | `H-20, H-22` | `WT-19, 27, 39` | `NC-05, NC-13, NC-16, NC-25` (`#8, #16, #19, #28`) | `backend/pom.xml:32-85` + `SecurityConfig.java:51` | `UsuarioYSeguridadIntegrationTest` (`Informe Integral §3`) |

### 4.2 Tabla C.2 — Trazabilidad Bidireccional de los 37 Casos `PASS` (Cero Casos Huérfanos)

| Nivel de Prueba | Casos `PASS` (`37`) | Módulo / Flujo Cubierto | Test Basis (`E1 NC` / `AF-DI-TF-RE` / `H-xx` / `WT-xx`) | Resultado Verificado |
| :--- | :--- | :--- | :--- | :--- |
| **Unitarias Servicios (25)** | `PU-01, 02, 03, 07, 08, 10, 11, 12, 13` | `PrestamoServiceImpl` (ruta feliz préstamo, devolución, re-devolución 409, prórroga válida/inválida, borrar inexistente) | `NC-01, 02, 06` \| `AF-01, AF-03, TF-01, RE-02` \| `H-01, H-03` \| `WT-15` | `9 PASS` (`PrestamoServiceImplTest`, run `47728760924`) |
| **Unitarias Servicios (25)** | `PU-14, 15, 16, 18, 19` | `LibroServiceImpl` (guardar válido, autor inexistente, duplicado, actualizar/buscar inexistente) | `NC-03` \| `AF-01, AF-03, TF-01` \| `H-01, H-08` \| `WT-01, 24` | `5 PASS` (`LibroServiceImplTest`, run `47728760924`) |
| **Unitarias Servicios (25)** | `PU-21..28` | `UsuarioServiceImpl` (crear válido con BCrypt, correo duplicado, clave insegura, edad 17 vs 18, obligatorios, rol, bloqueo con préstamos) | `NC-07, 08, 09* (épica)` \| `AF-01, AF-03, TF-01` \| `H-01` \| `WT-34, 36` | `8 PASS` (`UsuarioServiceImplTest`, run `47728760924`) |
| **Unitarias Servicios (25)** | `PU-31, 32, 34` | `AutorServiceImpl` (unicidad crear/editar) y `EditorialServiceImpl` (actualización parcial país) | `NC-04, 12, 14` \| `AF-01, AF-03` \| `H-01` | `3 PASS` (`AutorServiceImplTest`, `EditorialServiceImplTest`, run `47728760924`) |
| **Integración API+BD (7)** | `PI-01, 04, 07, 08, 14, 15, 16` | PostgreSQL 16 real: crear/devolver préstamo, CRUD Autor-Editorial-Libro, FK `409` al eliminar libro prestado, `uk_usuario_email`, edad/clave usuario, login semilla | `NC-01..04, 07, 08, 20, 23` \| `AF-01, TF-04` \| `H-01, H-25` \| `WT-15, 32, 34` | `7 PASS` (`Informe_Integral_Pruebas_Dinamicas_Kalamo.md §3`) |
| **Sistema / E2E (5)** | `PS-01, 02, 03, 04, 05` | Chrome real: login/dashboard/logout, rechazo clave/rol `USUARIO`, CRUD Autor, CRUD Editorial+Libro, ciclo Préstamo | `NC-05, 10, 12, 13, 15, 31` \| `AF-01, AF-03` \| `H-01` \| `WT-19` | `5 PASS` (`e2e/e2e-results.json`, `Informe Integral §4`) |

### 4.3 Tabla C.3 — Trazabilidad Inversa desde Evidencias CI/CD, Cobertura y Anexos

| Artefacto / Ejecución CI/CD | Identificador / Ruta Verificable | Contenido Trazado hacia Atrás |
| :--- | :--- | :--- |
| **Workflow CI Integral (PU+PI+FE+E2E)** | `.github/workflows/sqa-unit-tests.yml` — **Run `#47735393833`** (`success`, `2m 59s`, `5/5` jobs en verde; superando baseline unitario `#47728760924`) | Ejecuta en copia limpia del SUT: `50 PU + 20 PI` sobre Docker PostgreSQL 16 + `JaCoCo 60.36%`, `5 FE` Jest, `10 PS` Playwright Chrome, recálculo automático de métricas, Adaptive Card Teams y despliegue a GitHub Pages. |
| **Workflow Notificación Teams** | `.github/workflows/teams-notify.yml` — Run `#47728761018` (`success`, `2026-12-07T01:23:49Z`) | Notifica eventos de `push` a `main` e `issues` (`opened`/`closed`, `#4`–`#36`) al canal de Microsoft Teams del proyecto. |
| **Cobertura Real Backend JaCoCo** | `docs/sqa/evidencias/jacoco_backend_unit_coverage.csv` & `jacoco_backend_total_coverage.csv` | Mide `AF-01` (`CCLC = 50.37%` solo unitarias; `60.36%` = `405/671` líneas con `PI-01..20`) y complejidad ciclomática (`H-02`, `§7.2` de inspección). |
| **Evidencia E2E Playwright** | `e2e/e2e-results.json` (`28.6 s`, Google Chrome headless) | Captura tiempos y aserciones reales de `PS-01..PS-10` confirmando `DEF-01, 19, 25, 27, 29, 30, 31`. |
| **Pipeline Métricas & Excel** | `entregables_metricas/Libro_Maestro_Metricas_SQA_Kalamo_2026-12-05.xlsx` & `resumen_estadistico_2026-12-05.json` | Consolida **`23` KPIs (`0` pendientes)**, **`TAPD = 43.53% (37/85)`**, Pareto (**`132 pts / 7 módulos → IDDP-C = 18.86`**; ref. 30 DEF PU: `122 pts / 7 = 17.43`), Gráfico $p$, `PEARSON-E2 = 0.9193`, `TR-IA-E2 = 21.05%` (`8/38`) e `ITBED = 100.00%`. |
| **Páginas Confluence (`SCRUM`)** | `3670018` (Índice), `3702785` (Anexo A), `3735553` (Anexo B), `3768321` (Anexo C), `3801089` (Anexo D), `3833857` (Anexo E), **`4259841` (Anexo F)** | Contenedores oficiales de publicación en Confluence vinculados a `SCRUM-39`, `SCRUM-40` y `SCRUM-13, 34..36`. |

---

## 5. Sección D — Brechas de Trazabilidad Detectadas y Acciones Correctivas (`SCRUM-25`)

Durante la auditoría del Walkthrough y la consolidación bidireccional (`SCRUM-25`) se registraron **5 brechas reales** con su respectiva resolución o acción de cierre:

| ID Brecha | Descripción de la Brecha Detectada | Evidencia Verificada | Resolución / Acción Aplicada o Planificada | Estado |
| :---: | :--- | :--- | :--- | :---: |
| **`BT-01`** | **Referencia anómala `NC-09` en `DEF-07` (`SCRUM-49`):** El CSV inicial de E2 (`jira_issues_entrega2_pruebas_unitarias.csv`) asoció `Trazabilidad_E1 = NC-09` a `DEF-07`, pese a que `NC-09` fue rechazada en `S-01` (`#12`). | `Libro_Maestro`, `Informe_Estadistico_Metricas §4.4`, `estado_linea_base_final.md:51` | Auditado el ticket vivo `SCRUM-49`: su descripción en Jira ya no contiene `NC-09` y enlaza correctamente a `SCRUM-75` (`AF-03`) y `SCRUM-91` (`RE-01`). En esta matriz oficial `DEF-07` queda trazado exclusivamente a `NC-16` y `NC-21` (confirmadas). | **Resuelta** |
| **`BT-02`** | **5 criterios sin fallo dinámico ejecutable directo (`TF-03, TF-05, TF-08, RE-02, RE-04`):** Algunos criterios de inspección evalúan propiedades estáticas de código o procesos operativos de BD. | `SCRUM-85, 87, 90, 92, 94` (sin `LINKS` a `DEF-01..30`) | Trazabilidad completada vía Walkthrough (`WT-03, WT-14, WT-15, WT-29, WT-33`) y documentada explícitamente en los rechazos justificados `CP-RECH-04, 05, 06` (`Especificacion_Casuistica_ISO29119_Kalamo.md §3.3`). | **Cerrada con justificación** |
| **`BT-03`** | **4 NC puramente editoriales/documentales de E1 sin reflejo en código (`NC-19, 30, 33` y 7 rechazadas):** | `#22, #33, #36` y `#12, 14, 21, 29, 30, 31, 35` | Las `7` rechazadas fueron cerradas como `not planned` en GitHub; las `3` documentales abiertas se mantienen trazadas a GitHub Issues para corrección en los documentos originales de E1. | **Controlada** |
| **`BT-04`** | **Estado `Aprobado` sin transición saliente en `SCRUM-43..72`:** Los 30 defectos de PU figuran en estado `Aprobado` por bloqueo del workflow Team-Managed de Jira `SCRUM`. | `estado_linea_base_final.md:50`, `jira_scrum_dump.json` | Mitigado operativamente mediante la etiqueta `sin-remediar-linea-base` para JQL exacto de `TERN-G = 0.00%`; pendiente que el Líder General agregue transición global de reapertura en Jira UI. | **Mitigada / Pendiente Jira UI** |
| **`BT-05`** | **Cobertura CI/CD parcial en Fase Dinámica (Resuelta en Run `#47735393833`):** `.github/workflows/sqa-unit-tests.yml` inicialmente ejecutaba solo `55 PU` mientras `20 PI` y `10 PS` corrían localmente. | `.github/workflows/sqa-unit-tests.yml`, **Run `#47735393833`** (`5/5` jobs, `2m 59s`) | Integrados los jobs paralelos de Integración PostgreSQL 16 (`50 PU + 20 PI + JaCoCo 60.36%`), `5 FE` Jest, `10 PS` Playwright Google Chrome headless, recálculo de `entregables_metricas/` (`23` KPIs), Adaptive Card Teams y GitHub Pages. (`AUD-29119-03` cerrada.) | **Cerrada (Run `#47735393833`)** |

---

## 6. Referencias e Historial de Cambios (ISO/IEC/IEEE 15289 §7.6)

* **Referencias:** [`docs/apendices/Walkthrough.pdf`](../apendices/Walkthrough.pdf), [`docs/sqa/Informe_Inspeccion_Codigo_Kalamo.md`](./Informe_Inspeccion_Codigo_Kalamo.md), [`docs/sqa/Especificacion_Casuistica_ISO29119_Kalamo.md`](./Especificacion_Casuistica_ISO29119_Kalamo.md), [`docs/sqa/evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md`](./evidencias/Informe_Resultados_Pruebas_Unitarias_Kalamo.md), [`docs/sqa/evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md`](./evidencias/Informe_Integral_Pruebas_Dinamicas_Kalamo.md), [`docs/sqa/estado_linea_base_final.md`](./estado_linea_base_final.md).

| Versión | Fecha | Autor(a) / Rol | Descripción del Cambio |
| :---: | :---: | :--- | :--- |
| `1.0` | `2026-10-24` / `2026-12-05` | Naykarid Villegas / Equipo 11 | Registro base `NC-01..33` (`Kalamo_SQA_Fase_Estatica.xlsx`) y `Walkthrough.pdf` (`44` celdas). |
| `2.0` | `2026-12-06` | Naykarid Villegas (Escriba y Auditor) | Consolidación bidireccional completa: `NC-01..33 ↔ AF-01..RE-04 ↔ H-01..H-29 ↔ WT-01..WT-41 ↔ PU-01..PS-10 (85 casos) ↔ DEF-01..DEF-32 ↔ SCRUM-43..96 ↔ Evidencias CI/CD` + cierre de brecha `NC-09`/`DEF-07`. |
| **`2.1`** | **`2026-12-06`** | **Naykarid Villegas (Escriba y Auditor)** | **Homologación pre-entrega: incorporación del Run `#47735393833` (`5/5` jobs en verde), `23` KPIs (`TAPD = 43.53%`, `IDDP-C = 18.86`), Anexo F (`4259841`) y cierre formal de `BT-05` (`AUD-29119-03`).** |
