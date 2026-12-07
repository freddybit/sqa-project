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
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpMethod;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.time.LocalDate;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@DisplayName("Pruebas de Integración (API + PostgreSQL Real) — Usuarios y Seguridad (PI-14 a PI-20)")
class UsuarioYSeguridadIntegrationTest {

    @Autowired
    private TestRestTemplate restTemplate;

    @Autowired
    private JdbcTemplate jdbcTemplate;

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

    @BeforeEach
    void cleanNonSeedData() {
        prestamoRepository.deleteAll();
        libroRepository.deleteAll();
        autorRepository.deleteAll();
        editorialRepository.deleteAll();
        usuarioRepository.findAll().stream()
                .filter(u -> u.getEmail() != null && u.getEmail().endsWith("@kalamo.test"))
                .forEach(usuarioRepository::delete);
    }

    @Test
    @DisplayName("PI-14 | POST /api/v1/usuarios crea usuario válido, rechaza correo duplicado con 409 y verifica UNIQUE uk_usuario_email")
    void pi14_crearUsuarioYDuplicado_responde201Luego409YExisteUnique() {
        Map<String, Object> req = Map.of(
                "nombreCompleto", "Carlos Prueba IT",
                "email", "carlos.it@kalamo.test",
                "password", "Segura123",
                "rol", "USUARIO",
                "fechaNacimiento", "1998-04-15"
        );

        ResponseEntity<String> creado = restTemplate.postForEntity("/api/v1/usuarios", req, String.class);
        assertEquals(HttpStatus.CREATED, creado.getStatusCode());

        ResponseEntity<String> duplicado = restTemplate.postForEntity("/api/v1/usuarios", req, String.class);
        assertEquals(HttpStatus.CONFLICT, duplicado.getStatusCode());
        assertNotNull(duplicado.getBody());
        assertTrue(duplicado.getBody().contains("El correo ya está registrado"));

        Integer ukCount = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM information_schema.table_constraints " +
                        "WHERE table_name = 'usuarios' AND constraint_name = 'uk_usuario_email'",
                Integer.class
        );
        assertEquals(1, ukCount, "La restricción uk_usuario_email debe existir en PostgreSQL");
    }

    @Test
    @DisplayName("PI-15 | POST /api/v1/usuarios con contraseña insegura o menor de edad responde 400 Bad Request")
    void pi15_crearUsuarioInvalido_responde400() {
        Map<String, Object> passInsegura = Map.of(
                "nombreCompleto", "Pass Debil",
                "email", "debil.it@kalamo.test",
                "password", "sololetras",
                "rol", "USUARIO",
                "fechaNacimiento", "1995-01-01"
        );
        ResponseEntity<String> resp1 = restTemplate.postForEntity("/api/v1/usuarios", passInsegura, String.class);
        assertEquals(HttpStatus.BAD_REQUEST, resp1.getStatusCode());

        Map<String, Object> menor = Map.of(
                "nombreCompleto", "Menor Edad",
                "email", "menor.it@kalamo.test",
                "password", "Clave1234",
                "rol", "USUARIO",
                "fechaNacimiento", LocalDate.now().minusYears(16).toString()
        );
        ResponseEntity<String> resp2 = restTemplate.postForEntity("/api/v1/usuarios", menor, String.class);
        assertEquals(HttpStatus.BAD_REQUEST, resp2.getStatusCode());
    }

    @Test
    @DisplayName("PI-16 | POST /api/v1/usuarios/login autentica bibliotecario semilla (200) y rechaza clave incorrecta (401)")
    void pi16_loginBibliotecarioSemilla_valido200EInvalido401() {
        ResponseEntity<Map> okResp = restTemplate.postForEntity(
                "/api/v1/usuarios/login",
                Map.of("email", "ana@kalamo.org", "password", "password"),
                Map.class
        );
        assertEquals(HttpStatus.OK, okResp.getStatusCode());
        assertEquals("BIBLIOTECARIO", okResp.getBody().get("rol"));
        assertNull(okResp.getBody().get("password"));

        ResponseEntity<String> badResp = restTemplate.postForEntity(
                "/api/v1/usuarios/login",
                Map.of("email", "ana@kalamo.org", "password", "incorrecta"),
                String.class
        );
        assertEquals(HttpStatus.UNAUTHORIZED, badResp.getStatusCode());
    }

    @Test
    @DisplayName("PI-17 | POST /api/v1/usuarios/login de usuario con activo=false debe responder 401/403 (DEF-16 / H23)")
    void pi17_loginUsuarioInactivo_debeRechazarCon401o403() {
        Usuario inactivo = new Usuario();
        inactivo.setNombreCompleto("Usuario Inactivo IT");
        inactivo.setEmail("inactivo.it@kalamo.test");
        inactivo.setPassword(passwordEncoder.encode("Clave1234"));
        inactivo.setRol(RolUsuario.BIBLIOTECARIO);
        inactivo.setFechaNacimiento(LocalDate.of(1990, 1, 1));
        inactivo.setActivo(false);
        usuarioRepository.save(inactivo);

        ResponseEntity<String> resp = restTemplate.postForEntity(
                "/api/v1/usuarios/login",
                Map.of("email", "inactivo.it@kalamo.test", "password", "Clave1234"),
                String.class
        );

        assertTrue(resp.getStatusCode() == HttpStatus.UNAUTHORIZED || resp.getStatusCode() == HttpStatus.FORBIDDEN,
                "Login de usuario inactivo debía responder 401 o 403, pero respondió: "
                        + resp.getStatusCode() + " con body: " + resp.getBody());
    }

    @Test
    @DisplayName("PI-18 | GET /api/v1/usuarios no debe exponer hashes BCrypt de contraseñas en JSON (DEF-17 / H06)")
    void pi18_listarUsuarios_noDebeExponerPasswordHash() {
        ResponseEntity<String> resp = restTemplate.getForEntity("/api/v1/usuarios", String.class);
        assertEquals(HttpStatus.OK, resp.getStatusCode());
        assertNotNull(resp.getBody());
        assertFalse(resp.getBody().contains("$2a$") || resp.getBody().contains("\"password\""),
                "GET /api/v1/usuarios expuso el campo password / hash BCrypt en la respuesta JSON (DEF-17)");
    }

    @Test
    @DisplayName("PI-19 | DELETE /api/v1/usuarios/{id} con préstamos activos debe responder 409 Conflict y no 500 (DEF-25 / H09)")
    void pi19_eliminarUsuarioConPrestamoActivo_debeResponder409() {
        Usuario u = new Usuario();
        u.setNombreCompleto("Deudor IT");
        u.setEmail("deudor.it@kalamo.test");
        u.setPassword(passwordEncoder.encode("Clave1234"));
        u.setRol(RolUsuario.USUARIO);
        u.setFechaNacimiento(LocalDate.of(1991, 3, 15));
        u.setActivo(true);
        u = usuarioRepository.save(u);

        Autor autor = new Autor();
        autor.setNombre("Autor Deudor IT");
        autor.setFechaNacimiento("1950-01-01");
        autor.setBiografia("Bio");
        autor.setGenerosEscritos("Ensayo");
        autor = autorRepository.save(autor);

        Editorial editorial = new Editorial();
        editorial.setName("Editorial Deudor IT");
        editorial.setCountry("Chile");
        editorial = editorialRepository.save(editorial);

        Libro libro = new Libro();
        libro.setTitulo("Libro Deudor IT");
        libro.setAnioPublicacion(2010);
        libro.setAutor(autor);
        libro.setEditorial(editorial);
        libro.setEstado(EstadoLibro.DISPONIBLE);
        libro = libroRepository.save(libro);

        Prestamo p = new Prestamo();
        p.setUsuario(u);
        p.setLibro(libro);
        p.setFechaInicio(LocalDate.of(2026, 12, 1));
        p.setFechaFinEsperada(LocalDate.of(2026, 12, 20));
        p.setFechaDevolucionEsperada(LocalDate.of(2026, 12, 20));
        p.setDevuelto(false);
        prestamoRepository.save(p);

        ResponseEntity<String> resp = restTemplate.exchange(
                "/api/v1/usuarios/" + u.getId(),
                HttpMethod.DELETE,
                HttpEntity.EMPTY,
                String.class
        );

        assertEquals(HttpStatus.CONFLICT, resp.getStatusCode(),
                "DELETE de usuario con préstamo activo debía responder 409 Conflict, pero respondió: "
                        + resp.getStatusCode() + " (handler comentado en GlobalExceptionHandler, DEF-25 / H09)");
    }

    @Test
    @DisplayName("PI-20 | Disponibilidad y Seguridad: /actuator/health activo (DI-03) y /api/v1/usuarios protegido (SecurityConfig)")
    void pi20_disponibilidadActuatorYProteccionApi() {
        ResponseEntity<String> healthResp = restTemplate.getForEntity("/actuator/health", String.class);
        ResponseEntity<String> apiSinAuth = restTemplate.getForEntity("/api/v1/usuarios", String.class);

        assertAll(
                () -> assertTrue(healthResp.getStatusCode() == HttpStatus.OK
                                && healthResp.getBody() != null
                                && healthResp.getBody().contains("\"status\":\"UP\""),
                        "Endpoint de monitoreo /actuator/health no está disponible (respondió "
                                + healthResp.getStatusCode() + " con Content-Type=" + healthResp.getHeaders().getContentType()
                                + " — criterio DI-03)"),
                () -> assertTrue(apiSinAuth.getStatusCode() == HttpStatus.UNAUTHORIZED
                                || apiSinAuth.getStatusCode() == HttpStatus.FORBIDDEN,
                        "GET /api/v1/usuarios sin autenticación debía responder 401/403, pero SecurityConfig "
                                + "deja /api/** en permitAll() y respondió " + apiSinAuth.getStatusCode())
        );
    }
}
