package org.kalamo.backend.controller;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.kalamo.backend.config.SecurityConfig;
import org.kalamo.backend.entity.Libro;
import org.kalamo.backend.exception.AutorNotFoundException;
import org.kalamo.backend.exception.GlobalExceptionHandler;
import org.kalamo.backend.exception.LibroAlreadyExistsException;
import org.kalamo.backend.exception.RestResponseEntityExceptionHandler;
import org.kalamo.backend.exception.UsuarioConPrestamosPendientesException;
import org.kalamo.backend.exception.dto.CrearLibroRequest;
import org.kalamo.backend.service.CustomUserDetailsService;
import org.kalamo.backend.service.LibroMapper;
import org.kalamo.backend.service.LibroService;
import org.kalamo.backend.service.UsuarioService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

@WebMvcTest({LibroController.class, UsuarioController.class})
@Import({SecurityConfig.class, LibroMapper.class, GlobalExceptionHandler.class, RestResponseEntityExceptionHandler.class})
class GlobalExceptionHandlerControllerUnitTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @MockitoBean
    private LibroService libroService;

    @MockitoBean
    private UsuarioService usuarioService;

    @MockitoBean
    private CustomUserDetailsService customUserDetailsService;

    @Test
    @DisplayName("PU-50 DEFECTO (Tolerancia/H08,H09,H14): GlobalExceptionHandler traduce AutorNotFound (404), LibroAlreadyExists (409), UsuarioConPrestamosPendientes (409) y RuntimeException (500 controlado) con contrato JSON único")
    void globalExceptionHandler_traduceExcepcionesConContratoJsonUnico() throws Exception {
        // Arrange
        CrearLibroRequest reqLibro = new CrearLibroRequest("Ficciones", 999L, null, 1944, 2L, null);
        String bodyLibro = objectMapper.writeValueAsString(reqLibro);

        // Act + Assert
        assertAll(
                "GlobalExceptionHandler debe traducir las 4 excepciones bajo un contrato JSON uniforme sin stacktrace",
                () -> {
                    when(libroService.saveLibro(any(Libro.class)))
                            .thenThrow(new AutorNotFoundException("Autor no encontrado con id: 999"));
                    try {
                        MvcResult res = mockMvc.perform(post("/api/v1/libros")
                                        .contentType(MediaType.APPLICATION_JSON)
                                        .content(bodyLibro))
                                .andReturn();
                        assertEquals(404, res.getResponse().getStatus(), "AutorNotFoundException debía retornar HTTP 404");
                        JsonNode json = objectMapper.readTree(res.getResponse().getContentAsString());
                        assertTrue(json.has("mensaje") || json.has("detail"), "Respuesta 404 sin contrato JSON esperado");
                    } catch (Exception ex) {
                        Throwable root = ex.getCause() != null ? ex.getCause() : ex;
                        fail("(1) AutorNotFoundException escapó sin manejador en GlobalExceptionHandler: " + root.getClass().getName());
                    }
                },
                () -> {
                    when(libroService.saveLibro(any(Libro.class)))
                            .thenThrow(new LibroAlreadyExistsException("El libro ya existe para ese autor"));
                    try {
                        MvcResult res = mockMvc.perform(post("/api/v1/libros")
                                        .contentType(MediaType.APPLICATION_JSON)
                                        .content(bodyLibro))
                                .andReturn();
                        assertEquals(409, res.getResponse().getStatus(), "LibroAlreadyExistsException debía retornar HTTP 409");
                        JsonNode json = objectMapper.readTree(res.getResponse().getContentAsString());
                        assertTrue(json.has("mensaje") || json.has("detail"), "Respuesta 409 sin contrato JSON esperado");
                    } catch (Exception ex) {
                        Throwable root = ex.getCause() != null ? ex.getCause() : ex;
                        fail("(2) LibroAlreadyExistsException escapó sin manejador en GlobalExceptionHandler: " + root.getClass().getName());
                    }
                },
                () -> {
                    doThrow(new UsuarioConPrestamosPendientesException(1L))
                            .when(usuarioService).eliminarUsuario(1L);
                    try {
                        MvcResult res = mockMvc.perform(delete("/api/v1/usuarios/1")).andReturn();
                        assertEquals(409, res.getResponse().getStatus(), "UsuarioConPrestamosPendientesException debía retornar HTTP 409");
                        JsonNode json = objectMapper.readTree(res.getResponse().getContentAsString());
                        assertTrue(json.has("mensaje") || json.has("detail"), "Respuesta 409 sin contrato JSON esperado");
                    } catch (Exception ex) {
                        Throwable root = ex.getCause() != null ? ex.getCause() : ex;
                        fail("(3) UsuarioConPrestamosPendientesException escapó sin manejador (está comentado en GlobalExceptionHandler): " + root.getClass().getName());
                    }
                },
                () -> {
                    doThrow(new RuntimeException("BD caída"))
                            .when(usuarioService).eliminarUsuario(2L);
                    try {
                        MvcResult res = mockMvc.perform(delete("/api/v1/usuarios/2")).andReturn();
                        String content = res.getResponse().getContentAsString();
                        assertEquals(500, res.getResponse().getStatus(), "RuntimeException inesperada debía retornar HTTP 500 controlado");
                        assertFalse(content.contains("BD caída") || content.contains("at org.kalamo"),
                                "Respuesta 500 expuso detalles internos o stacktrace: " + content);
                        JsonNode json = objectMapper.readTree(content);
                        assertTrue(json.has("mensaje") || json.has("detail"),
                                "Respuesta 500 no cumple contrato JSON único ({mensaje} o ProblemDetail): " + content);
                    } catch (Exception ex) {
                        Throwable root = ex.getCause() != null ? ex.getCause() : ex;
                        fail("(4) RuntimeException inesperada escapó sin catch-all (@ExceptionHandler ausente en handleUnexpected): " + root.getClass().getName());
                    }
                }
        );
    }
}
