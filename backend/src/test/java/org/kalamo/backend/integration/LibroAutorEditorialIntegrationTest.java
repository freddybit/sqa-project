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
import org.kalamo.backend.exception.dto.LibroResponse;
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
@DisplayName("Pruebas de Integración (API + PostgreSQL Real) — Libros, Autores y Editoriales (PI-07 a PI-13)")
class LibroAutorEditorialIntegrationTest {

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
    void cleanDatabase() {
        prestamoRepository.deleteAll();
        libroRepository.deleteAll();
        autorRepository.deleteAll();
        editorialRepository.deleteAll();
    }

    @Test
    @DisplayName("PI-07 | CRUD completo de Autor, Editorial y Libro persistido relacionalmente en PostgreSQL")
    void pi07_crudCompletoAutorEditorialLibro_persisteCorrectamente() {
        Map<String, Object> autorReq = Map.of(
                "nombre", "Julio Cortázar IT",
                "fechaNacimiento", "1914-08-26",
                "biografia", "Escritor argentino",
                "generosEscritos", "Novela, Cuento"
        );
        ResponseEntity<Autor> autorResp = restTemplate.postForEntity("/api/v1/autores", autorReq, Autor.class);
        assertEquals(HttpStatus.CREATED, autorResp.getStatusCode());
        Long autorId = autorResp.getBody().getId();

        Map<String, Object> edReq = Map.of("name", "Alfaguara IT", "country", "España");
        ResponseEntity<Editorial> edResp = restTemplate.postForEntity("/api/v1/editoriales", edReq, Editorial.class);
        assertEquals(HttpStatus.OK, edResp.getStatusCode());
        Long editorialId = edResp.getBody().getId();

        Map<String, Object> libroReq = Map.of(
                "titulo", "Rayuela IT",
                "anioPublicacion", 1963,
                "autorId", autorId,
                "editorialId", editorialId
        );
        ResponseEntity<LibroResponse> libroResp = restTemplate.postForEntity("/api/v1/libros", libroReq, LibroResponse.class);
        assertEquals(HttpStatus.CREATED, libroResp.getStatusCode());
        Long libroId = libroResp.getBody().getId();

        ResponseEntity<LibroResponse> getResp = restTemplate.getForEntity("/api/v1/libros/" + libroId, LibroResponse.class);
        assertEquals(HttpStatus.OK, getResp.getStatusCode());
        assertEquals("Rayuela IT", getResp.getBody().getTitulo());
        assertEquals("Julio Cortázar IT", getResp.getBody().getAutorNombre());

        ResponseEntity<Void> delResp = restTemplate.exchange("/api/v1/libros/" + libroId, HttpMethod.DELETE, HttpEntity.EMPTY, Void.class);
        assertEquals(HttpStatus.NO_CONTENT, delResp.getStatusCode());
        assertFalse(libroRepository.existsById(libroId));
    }

    @Test
    @DisplayName("PI-08 | DELETE /api/v1/libros/{id} referenciado por un préstamo activo responde 409 Conflict por FK real")
    void pi08_eliminarLibroConPrestamo_responde409PorIntegridadReferencial() {
        Autor autor = new Autor();
        autor.setNombre("Jorge Luis Borges FK");
        autor.setFechaNacimiento("1899-08-24");
        autor.setBiografia("Autor");
        autor.setGenerosEscritos("Ficción");
        autor = autorRepository.save(autor);

        Editorial editorial = new Editorial();
        editorial.setName("Emecé FK");
        editorial.setCountry("Argentina");
        editorial = editorialRepository.save(editorial);

        Libro libro = new Libro();
        libro.setTitulo("El Aleph FK");
        libro.setAnioPublicacion(1949);
        libro.setAutor(autor);
        libro.setEditorial(editorial);
        libro.setEstado(EstadoLibro.DISPONIBLE);
        libro = libroRepository.save(libro);

        Usuario u = usuarioRepository.findByEmail("fk.it@kalamo.test").orElseGet(() -> {
            Usuario nuevo = new Usuario();
            nuevo.setNombreCompleto("Usuario FK");
            nuevo.setEmail("fk.it@kalamo.test");
            nuevo.setPassword(passwordEncoder.encode("Clave1234"));
            nuevo.setRol(RolUsuario.USUARIO);
            nuevo.setFechaNacimiento(LocalDate.of(1992, 2, 2));
            nuevo.setActivo(true);
            return usuarioRepository.save(nuevo);
        });

        Prestamo p = new Prestamo();
        p.setLibro(libro);
        p.setUsuario(u);
        p.setFechaInicio(LocalDate.of(2026, 12, 1));
        p.setFechaFinEsperada(LocalDate.of(2026, 12, 10));
        p.setFechaDevolucionEsperada(LocalDate.of(2026, 12, 10));
        p.setDevuelto(false);
        prestamoRepository.save(p);

        ResponseEntity<String> delResp = restTemplate.exchange(
                "/api/v1/libros/" + libro.getId(),
                HttpMethod.DELETE,
                HttpEntity.EMPTY,
                String.class
        );

        assertEquals(HttpStatus.CONFLICT, delResp.getStatusCode());
        assertNotNull(delResp.getBody());
        assertTrue(delResp.getBody().contains("mensaje"));
        assertTrue(libroRepository.existsById(libro.getId()));
    }

    @Test
    @DisplayName("PI-09 | DELETE /api/v1/libros/999999 inexistente debe responder 404 Not Found según API.md (DEF-06 / H13)")
    void pi09_eliminarLibroInexistente_debeResponder404() {
        ResponseEntity<String> delResp = restTemplate.exchange(
                "/api/v1/libros/999999",
                HttpMethod.DELETE,
                HttpEntity.EMPTY,
                String.class
        );

        assertEquals(HttpStatus.NOT_FOUND, delResp.getStatusCode(),
                "DELETE de libro inexistente debía responder 404 Not Found, pero respondió: " + delResp.getStatusCode());
    }

    @Test
    @DisplayName("PI-10 | POST /api/v1/libros enviando editorialNombre sin editorialId debe resolver sin NPE 500 (DEF-05 / H07)")
    void pi10_crearLibroConEditorialPorNombre_debeResolverSinNpe() {
        Autor autor = new Autor();
        autor.setNombre("Isabel Allende IT");
        autor.setFechaNacimiento("1942-08-02");
        autor.setBiografia("Autora");
        autor.setGenerosEscritos("Novela");
        autor = autorRepository.save(autor);

        Editorial editorial = new Editorial();
        editorial.setName("Planeta IT");
        editorial.setCountry("España");
        editorialRepository.save(editorial);

        Map<String, Object> req = Map.of(
                "titulo", "La Casa de los Espíritus IT",
                "anioPublicacion", 1982,
                "autorId", autor.getId(),
                "editorialNombre", "Planeta IT"
        );

        ResponseEntity<String> resp = restTemplate.postForEntity("/api/v1/libros", req, String.class);

        assertEquals(HttpStatus.CREATED, resp.getStatusCode(),
                "POST /api/v1/libros con editorialNombre debía responder 201 Created, pero respondió: "
                        + resp.getStatusCode() + " -> " + resp.getBody());
    }

    @Test
    @DisplayName("PI-11 | Restricciones UNIQUE en PostgreSQL para autores.nombre y libros(titulo, autor_id) (TF-04 / DEF-24)")
    void pi11_restriccionesUniqueEnPostgreSql_debenExistirParaAutoresYLibros() {
        Integer uniqueAutores = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM information_schema.table_constraints " +
                        "WHERE table_name = 'autores' AND constraint_type = 'UNIQUE'",
                Integer.class
        );
        Integer uniqueLibros = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM information_schema.table_constraints " +
                        "WHERE table_name = 'libros' AND constraint_type = 'UNIQUE'",
                Integer.class
        );

        assertAll(
                () -> assertTrue(uniqueAutores != null && uniqueAutores > 0,
                        "La tabla 'autores' no posee restricción UNIQUE en PostgreSQL (uniqueAutores=" + uniqueAutores + ")"),
                () -> assertTrue(uniqueLibros != null && uniqueLibros > 0,
                        "La tabla 'libros' no posee restricción UNIQUE (titulo, autor_id) en PostgreSQL (uniqueLibros=" + uniqueLibros + ")")
        );
    }

    @Test
    @DisplayName("PI-12 | PUT /api/v1/editoriales/999999 inexistente debe responder 404 y no 500 por NoSuchElementException (DEF-10)")
    void pi12_actualizarEditorialInexistente_debeResponder404() {
        Map<String, Object> body = Map.of("name", "Editorial Fantasma", "country", "Venezuela");

        ResponseEntity<String> resp = restTemplate.exchange(
                "/api/v1/editoriales/999999",
                HttpMethod.PUT,
                new HttpEntity<>(body),
                String.class
        );

        assertAll(
                () -> assertEquals(HttpStatus.NOT_FOUND, resp.getStatusCode(),
                        "PUT /api/v1/editoriales/999999 debía responder 404 Not Found, pero respondió: "
                                + resp.getStatusCode() + " body=" + resp.getBody()),
                () -> assertTrue(resp.getHeaders().getContentType() != null
                                && resp.getHeaders().getContentType().toString().contains("application/json"),
                        "PUT /api/v1/editoriales/999999 debía responder JSON de error, pero Content-Type fue: "
                                + resp.getHeaders().getContentType() + " (redirección /error -> /login por SecurityConfig)")
        );
    }

    @Test
    @DisplayName("PI-13 | POST /api/v1/libros con autorId inexistente debe responder 404 y no 500 por falta de handler (DEF-25 / H08)")
    void pi13_crearLibroAutorInexistente_debeResponder404() {
        Editorial editorial = new Editorial();
        editorial.setName("Anagrama IT");
        editorial.setCountry("España");
        editorial = editorialRepository.save(editorial);

        Map<String, Object> req = Map.of(
                "titulo", "Libro Huérfano IT",
                "anioPublicacion", 2020,
                "autorId", 999999L,
                "editorialId", editorial.getId()
        );

        ResponseEntity<String> resp = restTemplate.postForEntity("/api/v1/libros", req, String.class);

        assertEquals(HttpStatus.NOT_FOUND, resp.getStatusCode(),
                "POST /api/v1/libros con autorId=999999 debía responder 404 Not Found, pero respondió: " + resp.getStatusCode());
    }
}
