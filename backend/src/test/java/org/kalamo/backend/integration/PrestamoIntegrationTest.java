package org.kalamo.backend.integration;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.kalamo.backend.entity.Autor;
import org.kalamo.backend.entity.Editorial;
import org.kalamo.backend.entity.EstadoLibro;
import org.kalamo.backend.entity.Libro;
import org.kalamo.backend.entity.Prestamo;
import org.kalamo.backend.entity.RolUsuario;
import org.kalamo.backend.entity.Usuario;
import org.kalamo.backend.repository.AutorRepository;
import org.kalamo.backend.repository.EditorialRepository;
import org.kalamo.backend.repository.LibroRepository;
import org.kalamo.backend.repository.PrestamoRepository;
import org.kalamo.backend.repository.UsuarioRepository;
import org.kalamo.backend.service.PrestamoServiceImpl;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.transaction.annotation.Transactional;

import java.lang.reflect.Method;
import java.time.LocalDate;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@DisplayName("Pruebas de Integración (API + PostgreSQL Real) — Módulo Préstamos (PI-01 a PI-06)")
class PrestamoIntegrationTest {

    @Autowired
    private TestRestTemplate restTemplate;

    @Autowired
    private PrestamoRepository prestamoRepository;

    @Autowired
    private LibroRepository libroRepository;

    @Autowired
    private AutorRepository autorRepository;

    @Autowired
    private EditorialRepository editorialRepository;

    @Autowired
    private UsuarioRepository usuarioRepository;

    @Autowired
    private PasswordEncoder passwordEncoder;

    private Usuario usuarioBase;
    private Libro libroBase;

    @BeforeEach
    void setUp() {
        prestamoRepository.deleteAll();
        libroRepository.deleteAll();
        autorRepository.deleteAll();
        editorialRepository.deleteAll();

        usuarioBase = usuarioRepository.findByEmail("lector.it@kalamo.test").orElseGet(() -> {
            Usuario u = new Usuario();
            u.setNombreCompleto("Lector Integración");
            u.setEmail("lector.it@kalamo.test");
            u.setPassword(passwordEncoder.encode("Clave1234"));
            u.setRol(RolUsuario.USUARIO);
            u.setFechaNacimiento(LocalDate.of(1995, 5, 10));
            u.setActivo(true);
            return usuarioRepository.save(u);
        });

        Autor autor = new Autor();
        autor.setNombre("Gabriel García Márquez IT");
        autor.setFechaNacimiento("1927-03-06");
        autor.setBiografia("Autor prueba integración");
        autor.setGenerosEscritos("Novela");
        autor = autorRepository.save(autor);

        Editorial editorial = new Editorial();
        editorial.setName("Sudamericana IT");
        editorial.setCountry("Argentina");
        editorial = editorialRepository.save(editorial);

        Libro libro = new Libro();
        libro.setTitulo("Cien Años de Soledad IT");
        libro.setAnioPublicacion(1967);
        libro.setAutor(autor);
        libro.setEditorial(editorial);
        libro.setEstado(EstadoLibro.DISPONIBLE);
        libroBase = libroRepository.save(libro);
    }

    @Test
    @DisplayName("PI-01 | POST /api/v1/prestamos persiste préstamo válido en PostgreSQL con ambas fechas consistentes")
    void pi01_crearPrestamoValido_persisteEnBdReal() {
        Map<String, Object> payload = Map.of(
                "usuarioId", usuarioBase.getId(),
                "libroId", libroBase.getId(),
                "fechaInicio", "2026-12-01",
                "fechaFinEsperada", "2026-12-15"
        );

        ResponseEntity<Prestamo> response = restTemplate.postForEntity("/api/v1/prestamos", payload, Prestamo.class);

        assertEquals(HttpStatus.CREATED, response.getStatusCode());
        assertNotNull(response.getBody());
        assertNotNull(response.getBody().getId());

        Prestamo persistido = prestamoRepository.findById(response.getBody().getId()).orElseThrow();
        assertFalse(persistido.isDevuelto());
        assertEquals(LocalDate.of(2026, 12, 15), persistido.getFechaFinEsperada());
        assertEquals(LocalDate.of(2026, 12, 15), persistido.getFechaDevolucionEsperada());
    }

    @Test
    @DisplayName("PI-02 | POST /api/v1/prestamos debe cambiar libro a PRESTADO y rechazar segundo préstamo activo (DEF-01/DEF-02)")
    void pi02_doblePrestamoMismoLibro_debeCambiarEstadoYRechazarSegundo() {
        Map<String, Object> payload = Map.of(
                "usuarioId", usuarioBase.getId(),
                "libroId", libroBase.getId(),
                "fechaInicio", "2026-12-01",
                "fechaFinEsperada", "2026-12-15"
        );

        ResponseEntity<Prestamo> primero = restTemplate.postForEntity("/api/v1/prestamos", payload, Prestamo.class);
        assertEquals(HttpStatus.CREATED, primero.getStatusCode());

        Libro libroTrasPrestamo = libroRepository.findById(libroBase.getId()).orElseThrow();
        ResponseEntity<String> segundo = restTemplate.postForEntity("/api/v1/prestamos", payload, String.class);

        assertAll(
                () -> assertEquals(EstadoLibro.PRESTADO, libroTrasPrestamo.getEstado(),
                        "El libro debía cambiar a PRESTADO en PostgreSQL tras el primer préstamo (DEF-02 / H03)"),
                () -> assertTrue(segundo.getStatusCode().is4xxClientError(),
                        "El segundo préstamo sobre el mismo libro debía ser rechazado con 4xx, pero respondió: "
                                + segundo.getStatusCode() + " (préstamos en BD: " + prestamoRepository.count() + ")")
        );
    }

    @Test
    @DisplayName("PI-03 | POST /api/v1/prestamos con fechaFinEsperada anterior a fechaInicio debe responder 400 (DEF-03)")
    void pi03_crearPrestamoFechasInvertidas_debeResponder400SinPersistir() {
        Map<String, Object> payload = Map.of(
                "usuarioId", usuarioBase.getId(),
                "libroId", libroBase.getId(),
                "fechaInicio", "2026-12-15",
                "fechaFinEsperada", "2026-12-01"
        );

        ResponseEntity<String> response = restTemplate.postForEntity("/api/v1/prestamos", payload, String.class);

        assertEquals(HttpStatus.BAD_REQUEST, response.getStatusCode(),
                "Debía rechazar fechaFinEsperada < fechaInicio con HTTP 400, pero respondió: "
                        + response.getStatusCode() + " y persistió " + prestamoRepository.count() + " fila(s)");
        assertEquals(0, prestamoRepository.count(), "No debía persistir un préstamo con fechas invertidas");
    }

    @Test
    @DisplayName("PI-04 | PATCH /api/v1/prestamos/{id}/devolver marca devuelto=true y segunda devolución responde 409 Conflict")
    void pi04_devolverPrestamoYReintento_responde200Luego409() {
        Map<String, Object> payload = Map.of(
                "usuarioId", usuarioBase.getId(),
                "libroId", libroBase.getId(),
                "fechaInicio", "2026-12-01",
                "fechaFinEsperada", "2026-12-15"
        );
        Long prestamoId = restTemplate.postForEntity("/api/v1/prestamos", payload, Prestamo.class).getBody().getId();

        ResponseEntity<Prestamo> primeraDevolucion = restTemplate.exchange(
                "/api/v1/prestamos/" + prestamoId + "/devolver",
                HttpMethod.PATCH,
                HttpEntity.EMPTY,
                Prestamo.class
        );
        assertEquals(HttpStatus.OK, primeraDevolucion.getStatusCode());
        assertTrue(primeraDevolucion.getBody().isDevuelto());
        assertNotNull(primeraDevolucion.getBody().getFechaDevolucion());

        ResponseEntity<String> segundaDevolucion = restTemplate.exchange(
                "/api/v1/prestamos/" + prestamoId + "/devolver",
                HttpMethod.PATCH,
                HttpEntity.EMPTY,
                String.class
        );
        assertEquals(HttpStatus.CONFLICT, segundaDevolucion.getStatusCode());
    }

    @Test
    @DisplayName("PI-05 | PATCH /api/v1/prestamos/{id}/devolver debe restaurar libro de PRESTADO a DISPONIBLE en BD (DEF-04)")
    void pi05_devolverPrestamo_debeRestaurarLibroADisponibleEnBd() {
        libroBase.setEstado(EstadoLibro.PRESTADO);
        libroRepository.save(libroBase);

        Prestamo activo = new Prestamo();
        activo.setUsuario(usuarioBase);
        activo.setLibro(libroBase);
        activo.setFechaInicio(LocalDate.of(2026, 12, 1));
        activo.setFechaFinEsperada(LocalDate.of(2026, 12, 15));
        activo.setFechaDevolucionEsperada(LocalDate.of(2026, 12, 15));
        activo.setDevuelto(false);
        activo = prestamoRepository.save(activo);

        ResponseEntity<Prestamo> resp = restTemplate.exchange(
                "/api/v1/prestamos/" + activo.getId() + "/devolver",
                HttpMethod.PATCH,
                HttpEntity.EMPTY,
                Prestamo.class
        );
        assertEquals(HttpStatus.OK, resp.getStatusCode());

        Libro libroTrasDevolucion = libroRepository.findById(libroBase.getId()).orElseThrow();
        assertEquals(EstadoLibro.DISPONIBLE, libroTrasDevolucion.getEstado(),
                "Al devolver el préstamo, el libro debía volver a DISPONIBLE en PostgreSQL (DEF-04 / H03)");
    }

    @Test
    @DisplayName("PI-06 | Atomicidad (@Transactional) en PrestamoServiceImpl y protección al eliminar préstamo activo (TF-04 / DEF-28)")
    void pi06_transaccionalidadYEliminarPrestamoActivo_debeProtegerEstadoLibro() throws NoSuchMethodException {
        boolean claseTransactional = PrestamoServiceImpl.class.isAnnotationPresent(Transactional.class);
        Method crear = PrestamoServiceImpl.class.getMethod("crearPrestamo", org.kalamo.backend.exception.dto.CrearPrestamoRequest.class);
        Method devolver = PrestamoServiceImpl.class.getMethod("marcarComoDevuelto", Long.class);
        Method eliminar = PrestamoServiceImpl.class.getMethod("eliminarPrestamo", Long.class);

        boolean metodosTransaccionales = claseTransactional
                || (crear.isAnnotationPresent(Transactional.class)
                && devolver.isAnnotationPresent(Transactional.class)
                && eliminar.isAnnotationPresent(Transactional.class));

        libroBase.setEstado(EstadoLibro.PRESTADO);
        libroRepository.save(libroBase);
        Prestamo activo = new Prestamo();
        activo.setUsuario(usuarioBase);
        activo.setLibro(libroBase);
        activo.setFechaInicio(LocalDate.of(2026, 12, 1));
        activo.setFechaFinEsperada(LocalDate.of(2026, 12, 15));
        activo.setFechaDevolucionEsperada(LocalDate.of(2026, 12, 15));
        activo.setDevuelto(false);
        activo = prestamoRepository.save(activo);

        ResponseEntity<String> deleteResp = restTemplate.exchange(
                "/api/v1/prestamos/" + activo.getId(),
                HttpMethod.DELETE,
                HttpEntity.EMPTY,
                String.class
        );
        Libro libroFinal = libroRepository.findById(libroBase.getId()).orElseThrow();

        assertAll(
                () -> assertTrue(metodosTransaccionales,
                        "PrestamoServiceImpl carece de @Transactional en operaciones de escritura multipaso (TF-04)"),
                () -> assertTrue(deleteResp.getStatusCode().is4xxClientError() || libroFinal.getEstado() == EstadoLibro.DISPONIBLE,
                        "DELETE /api/v1/prestamos/{id} sobre préstamo activo respondió " + deleteResp.getStatusCode()
                                + " dejando el libro bloqueado en estado " + libroFinal.getEstado() + " (DEF-28)")
        );
    }
}
