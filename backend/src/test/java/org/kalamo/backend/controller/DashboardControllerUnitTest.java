package org.kalamo.backend.controller;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.kalamo.backend.exception.GlobalExceptionHandler;
import org.kalamo.backend.exception.RestResponseEntityExceptionHandler;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

@WebMvcTest(DashboardController.class)
@AutoConfigureMockMvc(addFilters = false)
@Import({GlobalExceptionHandler.class, RestResponseEntityExceptionHandler.class})
class DashboardControllerUnitTest {

    @Autowired
    private MockMvc mockMvc;

    @Test
    @DisplayName("PU-45 DEFECTO (Disponibilidad/H24): GET /dashboard sin Authentication (auth == null) responde 302 o 401 sin lanzar NullPointerException")
    void dashboard_sinAuthentication_noLanzaNpeYResponde302O401() {
        // Arrange: petición directa sin Authentication (filtros desactivados para probar robustez unitaria del controlador)

        // Act + Assert
        try {
            MvcResult result = mockMvc.perform(get("/dashboard")).andReturn();
            int status = result.getResponse().getStatus();
            assertTrue(status == 302 || status == 401,
                    "GET /dashboard sin autenticación debía responder 302 o 401, pero respondió HTTP " + status);
        } catch (Exception ex) {
            Throwable root = ex.getCause() != null ? ex.getCause() : ex;
            fail("DashboardController.dashboard(null) lanzó excepción no controlada ("
                    + root.getClass().getName() + ": " + root.getMessage() + ") en lugar de responder 302 o 401");
        }
    }
}
