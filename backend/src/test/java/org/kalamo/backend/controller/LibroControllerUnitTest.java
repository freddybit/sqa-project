package org.kalamo.backend.controller;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.kalamo.backend.config.SecurityConfig;
import org.kalamo.backend.entity.Autor;
import org.kalamo.backend.entity.Editorial;
import org.kalamo.backend.entity.Libro;
import org.kalamo.backend.exception.GlobalExceptionHandler;
import org.kalamo.backend.exception.RestResponseEntityExceptionHandler;
import org.kalamo.backend.service.CustomUserDetailsService;
import org.kalamo.backend.service.LibroMapper;
import org.kalamo.backend.service.LibroService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.util.List;
import java.util.stream.IntStream;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(LibroController.class)
@Import({SecurityConfig.class, LibroMapper.class, GlobalExceptionHandler.class, RestResponseEntityExceptionHandler.class})
class LibroControllerUnitTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @MockitoBean
    private LibroService libroService;

    @MockitoBean
    private CustomUserDetailsService customUserDetailsService;

    @Test
    @DisplayName("PU-46 DEFECTO (Disponibilidad/H15): GET /api/v1/libros?page=0&size=20 soporta paginación acotada (20 elementos sobre 500)")
    void listarLibros_conParametrosPaginacion_retornaPaginaAcotada() throws Exception {
        // Arrange
        Autor autor = Autor.builder().id(1L).nombre("Jorge Luis Borges").build();
        Editorial editorial = Editorial.builder().id(2L).name("Planeta").country("España").build();
        List<Libro> quinientosLibros = IntStream.rangeClosed(1, 500)
                .mapToObj(i -> Libro.builder()
                        .id((long) i)
                        .titulo("Libro " + i)
                        .anioPublicacion(2000)
                        .autor(autor)
                        .editorial(editorial)
                        .build())
                .toList();

        when(libroService.findAllLibros()).thenReturn(quinientosLibros);

        // Act
        MvcResult result = mockMvc.perform(get("/api/v1/libros")
                        .param("page", "0")
                        .param("size", "20"))
                .andExpect(status().isOk())
                .andReturn();

        JsonNode root = objectMapper.readTree(result.getResponse().getContentAsString());

        // Assert
        assertAll(
                "La respuesta debe ser un objeto paginado acotado a 20 elementos sobre 500 totales",
                () -> assertTrue(root.isObject() && root.has("content"),
                        "GET /api/v1/libros?page=0&size=20 ignoró la paginación y devolvió un array sin límite de tamaño " + root.size()),
                () -> assertEquals(20, root.path("content").size(),
                        "Se esperaban 20 elementos en 'content'"),
                () -> assertEquals(500, root.path("totalElements").asInt(-1),
                        "Se esperaba totalElements == 500")
        );
    }
}
