package org.kalamo.backend.service;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.kalamo.backend.entity.RolUsuario;
import org.kalamo.backend.entity.Usuario;
import org.kalamo.backend.exception.CorreoYaRegistradoException;
import org.kalamo.backend.exception.DatosObligatoriosIncompletosException;
import org.kalamo.backend.exception.PasswordInseguraException;
import org.kalamo.backend.exception.RolInvalidoException;
import org.kalamo.backend.exception.UsuarioConPrestamosPendientesException;
import org.kalamo.backend.exception.UsuarioMenorDeEdadException;
import org.kalamo.backend.exception.UsuarioNotFoundException;
import org.kalamo.backend.exception.dto.CrearUsuarioRequest;
import org.kalamo.backend.repository.PrestamoRepository;
import org.kalamo.backend.repository.UsuarioRepository;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.mockito.junit.jupiter.MockitoSettings;
import org.mockito.quality.Strictness;
import org.springframework.security.crypto.password.PasswordEncoder;

import java.time.LocalDate;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@MockitoSettings(strictness = Strictness.LENIENT)
class UsuarioServiceImplTest {

    @Mock
    private UsuarioRepository usuarioRepository;

    @Mock
    private PasswordEncoder passwordEncoder;

    @Mock
    private PrestamoRepository prestamoRepository;

    @InjectMocks
    private UsuarioServiceImpl usuarioService;

    private CrearUsuarioRequest request;

    @BeforeEach
    void setUp() {
        request = new CrearUsuarioRequest();
        request.setNombreCompleto("Ana Pérez");
        request.setEmail("ana@kalamo.com");
        request.setPassword("clave1234");
        request.setRol("usuario");
        request.setFechaNacimiento(LocalDate.of(2000, 5, 10));

        when(usuarioRepository.existsByEmail("ana@kalamo.com")).thenReturn(false);
        when(passwordEncoder.encode("clave1234")).thenReturn("HASH");
        when(usuarioRepository.save(any(Usuario.class))).thenAnswer(inv -> inv.getArgument(0));
    }

    @Test
    @DisplayName("PU-21 crearUsuario válido guarda la contraseña cifrada, el rol y el usuario activo")
    void crearUsuario_datosValidos_guardaUsuario() {
        // Arrange (configurado en @BeforeEach)

        // Act
        Usuario resultado = usuarioService.crearUsuario(request);

        // Assert
        assertEquals("HASH", resultado.getPassword());
        assertEquals(RolUsuario.USUARIO, resultado.getRol());
        assertTrue(resultado.isActivo());
        verify(usuarioRepository).save(any(Usuario.class));
    }

    @Test
    @DisplayName("PU-22 crearUsuario con correo ya registrado lanza CorreoYaRegistradoException")
    void crearUsuario_correoRegistrado_lanzaExcepcion() {
        // Arrange
        when(usuarioRepository.existsByEmail("ana@kalamo.com")).thenReturn(true);

        // Act + Assert
        assertThrows(CorreoYaRegistradoException.class, () -> usuarioService.crearUsuario(request));
        verify(usuarioRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-23 crearUsuario con contraseña sin números lanza PasswordInseguraException")
    void crearUsuario_passwordSinNumero_lanzaExcepcion() {
        // Arrange
        request.setPassword("abcdefgh");

        // Act + Assert
        assertThrows(PasswordInseguraException.class, () -> usuarioService.crearUsuario(request));
        verify(usuarioRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-24 crearUsuario con 17 años lanza UsuarioMenorDeEdadException")
    void crearUsuario_menorDeEdad_lanzaExcepcion() {
        // Arrange
        request.setFechaNacimiento(LocalDate.now().minusYears(17));

        // Act + Assert
        assertThrows(UsuarioMenorDeEdadException.class, () -> usuarioService.crearUsuario(request));
        verify(usuarioRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-25 crearUsuario que cumple 18 años hoy es aceptado (valor límite)")
    void crearUsuario_cumple18Hoy_esAceptado() {
        // Arrange
        request.setFechaNacimiento(LocalDate.now().minusYears(18));

        // Act + Assert
        assertDoesNotThrow(() -> usuarioService.crearUsuario(request));
    }

    @Test
    @DisplayName("PU-26 crearUsuario sin nombre ni correo lanza DatosObligatoriosIncompletosException")
    void crearUsuario_datosFaltantes_lanzaExcepcion() {
        // Arrange
        request.setNombreCompleto(" ");
        request.setEmail(null);

        // Act + Assert
        assertThrows(DatosObligatoriosIncompletosException.class, () -> usuarioService.crearUsuario(request));
        verify(usuarioRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-27 crearUsuario con un rol que no existe lanza RolInvalidoException")
    void crearUsuario_rolInvalido_lanzaExcepcion() {
        // Arrange
        request.setRol("ADMIN");

        // Act + Assert
        assertThrows(RolInvalidoException.class, () -> usuarioService.crearUsuario(request));
    }

    @Test
    @DisplayName("PU-28 eliminarUsuario con préstamos pendientes lanza UsuarioConPrestamosPendientesException y no borra")
    void eliminarUsuario_conPrestamosPendientes_lanzaExcepcion() {
        // Arrange
        Usuario usuario = new Usuario("Ana Pérez", "ana@kalamo.com", "HASH",
                RolUsuario.USUARIO, LocalDate.of(2000, 5, 10));
        when(usuarioRepository.findById(1L)).thenReturn(Optional.of(usuario));
        when(prestamoRepository.existsByUsuarioIdAndDevueltoFalse(any())).thenReturn(true);

        // Act + Assert
        assertThrows(UsuarioConPrestamosPendientesException.class, () -> usuarioService.eliminarUsuario(1L));
        verify(usuarioRepository, never()).delete(any());
    }

    @Test
    @DisplayName("PU-29 DEFECTO: eliminarUsuario hace baja lógica (activo = false) en lugar de borrar el registro")
    void eliminarUsuario_sinPrestamos_haceBajaLogica() {
        // Arrange
        Usuario usuario = new Usuario("Ana Pérez", "ana@kalamo.com", "HASH",
                RolUsuario.USUARIO, LocalDate.of(2000, 5, 10));
        when(usuarioRepository.findById(1L)).thenReturn(Optional.of(usuario));
        when(prestamoRepository.existsByUsuarioIdAndDevueltoFalse(any())).thenReturn(false);

        // Act
        usuarioService.eliminarUsuario(1L);

        // Assert
        assertFalse(usuario.isActivo());
        verify(usuarioRepository, never()).delete(any());
    }

    @Test
    @DisplayName("PU-30 DEFECTO: findById con id inexistente lanza UsuarioNotFoundException en lugar de devolver null")
    void findById_idInexistente_lanzaExcepcion() {
        // Arrange
        when(usuarioRepository.findById(999L)).thenReturn(Optional.empty());

        // Act + Assert
        assertThrows(UsuarioNotFoundException.class, () -> usuarioService.findById(999L));
    }
}
