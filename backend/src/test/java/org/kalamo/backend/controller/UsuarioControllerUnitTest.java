package org.kalamo.backend.controller;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.kalamo.backend.config.SecurityConfig;
import org.kalamo.backend.entity.RolUsuario;
import org.kalamo.backend.entity.Usuario;
import org.kalamo.backend.exception.GlobalExceptionHandler;
import org.kalamo.backend.exception.RestResponseEntityExceptionHandler;
import org.kalamo.backend.exception.dto.LoginRequest;
import org.kalamo.backend.service.CustomUserDetailsService;
import org.kalamo.backend.service.UsuarioService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.context.annotation.Import;
import org.springframework.http.MediaType;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;

import java.time.LocalDate;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.Mockito.when;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@WebMvcTest(UsuarioController.class)
@Import({SecurityConfig.class, GlobalExceptionHandler.class, RestResponseEntityExceptionHandler.class})
class UsuarioControllerUnitTest {

    @Autowired
    private MockMvc mockMvc;

    @Autowired
    private ObjectMapper objectMapper;

    @Autowired
    private PasswordEncoder passwordEncoder;

    @MockitoBean
    private UsuarioService usuarioService;

    @MockitoBean
    private CustomUserDetailsService customUserDetailsService;

    @Test
    @DisplayName("PU-41 DEFECTO (Madurez/H23): POST /api/v1/usuarios/login con usuario activo=false responde 401/403 y nunca 200")
    void loginUsuario_usuarioInactivo_rechazaCon401O403() throws Exception {
        // Arrange
        String hash = passwordEncoder.encode("clave1234");
        Usuario usuarioInactivo = new Usuario(
                "Usuario Inactivo",
                "inactivo@kalamo.com",
                hash,
                RolUsuario.USUARIO,
                LocalDate.of(1998, 3, 15)
        );
        usuarioInactivo.setActivo(false);

        when(usuarioService.findByEmail("inactivo@kalamo.com")).thenReturn(usuarioInactivo);

        LoginRequest req = new LoginRequest();
        req.setEmail("inactivo@kalamo.com");
        req.setPassword("clave1234");

        // Act
        MvcResult result = mockMvc.perform(post("/api/v1/usuarios/login")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(objectMapper.writeValueAsString(req)))
                .andReturn();

        // Assert
        int status = result.getResponse().getStatus();
        assertTrue(status == 401 || status == 403,
                "Login de usuario con activo=false debía responder 401 o 403, pero respondió HTTP " + status + " con body: " + result.getResponse().getContentAsString());
    }

    @Test
    @DisplayName("PU-42 DEFECTO (Madurez/H06): GET /api/v1/usuarios y /api/v1/usuarios/1 no exponen campo password ni mutan entidad original")
    void listarYObtenerUsuario_noExponePasswordNiMutaEntidad() throws Exception {
        // Arrange
        String hashOriginal = "$2a$10$hashBCryptEjemplo1234567890";
        Usuario ana = new Usuario(
                "Ana Pérez",
                "ana@kalamo.com",
                hashOriginal,
                RolUsuario.USUARIO,
                LocalDate.of(2000, 5, 10)
        );
        when(usuarioService.getAll()).thenReturn(List.of(ana));
        when(usuarioService.findById(1L)).thenReturn(ana);

        // Act
        MvcResult listResult = mockMvc.perform(get("/api/v1/usuarios"))
                .andExpect(status().isOk())
                .andReturn();
        MvcResult getOneResult = mockMvc.perform(get("/api/v1/usuarios/1"))
                .andExpect(status().isOk())
                .andReturn();

        String jsonLista = listResult.getResponse().getContentAsString();
        String jsonUno = getOneResult.getResponse().getContentAsString();

        // Assert
        assertAll(
                "Las respuestas JSON no deben incluir la clave password ni mutar la entidad original",
                () -> assertFalse(jsonLista.contains("\"password\""),
                        "GET /api/v1/usuarios expuso el campo 'password' en el JSON: " + jsonLista),
                () -> assertFalse(jsonUno.contains("\"password\""),
                        "GET /api/v1/usuarios/1 expuso la clave 'password' en el JSON: " + jsonUno),
                () -> assertEquals(hashOriginal, ana.getPassword(),
                        "GET /api/v1/usuarios/1 mutó la entidad original en memoria con setPassword(null)")
        );
    }
}
