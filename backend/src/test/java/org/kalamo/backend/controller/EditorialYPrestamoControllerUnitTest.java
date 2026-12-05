package org.kalamo.backend.controller;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.kalamo.backend.config.SecurityConfig;
import org.kalamo.backend.entity.Editorial;
import org.kalamo.backend.entity.Prestamo;
import org.kalamo.backend.exception.GlobalExceptionHandler;
import org.kalamo.backend.exception.RestResponseEntityExceptionHandler;
import org.kalamo.backend.service.CustomUserDetailsService;
import org.kalamo.backend.service.EditorialService;
import org.kalamo.backend.service.PrestamoService;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

@WebMvcTest({EditorialController.class, PrestamoController.class})
@Import({SecurityConfig.class, GlobalExceptionHandler.class, RestResponseEntityExceptionHandler.class})
class EditorialYPrestamoControllerUnitTest {

    @Autowired
    private MockMvc mockMvc;

    @MockitoBean
    private EditorialService editorialService;

    @MockitoBean
    private PrestamoService prestamoService;

    @MockitoBean
    private CustomUserDetailsService customUserDetailsService;

    @Test
    @DisplayName("PU-51 DEFECTO (Tolerancia/H11,H12): POST /api/v1/editoriales con id=2 no sobrescribe ID 2 y responde 201/400; POST /api/v1/prestamos con {} responde 400 Bad Request")
    void postEditorialConIdYPostPrestamoVacio_protegenIntegridadYValidanEntrada() throws Exception {
        // Arrange
        when(editorialService.saveEditorial(any(Editorial.class))).thenAnswer(inv -> inv.getArgument(0));
        when(prestamoService.crearPrestamo(any())).thenReturn(new Prestamo());

        String editorialPayload = "{\"id\": 2, \"name\": \"Hackeada\", \"country\": \"X\"}";
        String prestamoVacioPayload = "{}";

        // Act
        MvcResult editorialRes = mockMvc.perform(post("/api/v1/editoriales")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(editorialPayload))
                .andReturn();

        MvcResult prestamoRes = mockMvc.perform(post("/api/v1/prestamos")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(prestamoVacioPayload))
                .andReturn();

        // Assert
        assertAll(
                "POST /api/v1/editoriales no debe permitir inyección de ID ni responder 200; POST /api/v1/prestamos {} debe responder 400",
                () -> {
                    int status = editorialRes.getResponse().getStatus();
                    assertTrue(status == 201 || status == 400,
                            "Caso A: POST /api/v1/editoriales debía responder 201 o 400, pero respondió HTTP " + status);
                    if (status == 201) {
                        ArgumentCaptor<Editorial> captor = ArgumentCaptor.forClass(Editorial.class);
                        verify(editorialService).saveEditorial(captor.capture());
                        assertNull(captor.getValue().getId(),
                                "Caso A: POST /api/v1/editoriales aceptó id=2 permitiendo sobrescribir registro existente");
                    }
                },
                () -> {
                    ArgumentCaptor<Editorial> captor = ArgumentCaptor.forClass(Editorial.class);
                    verify(editorialService).saveEditorial(captor.capture());
                    assertNull(captor.getValue().getId(),
                            "Caso A: EditorialController.saveEditorial pasó id=" + captor.getValue().getId() + " directo al servicio (Mass Assignment / sobrescritura de ID 2)");
                },
                () -> assertEquals(400, prestamoRes.getResponse().getStatus(),
                        "Caso B: POST /api/v1/prestamos con {} debía responder 400 Bad Request por @Valid, pero respondió HTTP " + prestamoRes.getResponse().getStatus())
        );
    }
}
