package org.kalamo.backend.service;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.kalamo.backend.entity.EstadoLibro;
import org.kalamo.backend.entity.Libro;
import org.kalamo.backend.entity.Prestamo;
import org.kalamo.backend.entity.RolUsuario;
import org.kalamo.backend.entity.Usuario;
import org.kalamo.backend.exception.DatosObligatoriosIncompletosException;
import org.kalamo.backend.exception.FechaInvalidaException;
import org.kalamo.backend.exception.LibroNotFoundException;
import org.kalamo.backend.exception.PrestamoDevueltoException;
import org.kalamo.backend.exception.UsuarioNotFoundException;
import org.kalamo.backend.exception.dto.CrearPrestamoRequest;
import org.kalamo.backend.repository.LibroRepository;
import org.kalamo.backend.repository.PrestamoRepository;
import org.kalamo.backend.repository.UsuarioRepository;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.mockito.junit.jupiter.MockitoSettings;
import org.mockito.quality.Strictness;

import java.time.LocalDate;
import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@MockitoSettings(strictness = Strictness.LENIENT)
class PrestamoServiceImplTest {

    @Mock
    private PrestamoRepository prestamoRepository;

    @Mock
    private UsuarioRepository usuarioRepository;

    @Mock
    private LibroRepository libroRepository;

    @InjectMocks
    private PrestamoServiceImpl prestamoService;

    private Usuario usuario;
    private Libro libro;
    private CrearPrestamoRequest request;

    @BeforeEach
    void setUp() {
        usuario = new Usuario("Ana Pérez", "ana@kalamo.com", "HASH",
                RolUsuario.USUARIO, LocalDate.of(2000, 1, 1));
        libro = Libro.builder()
                .id(7L)
                .titulo("Ficciones")
                .estado(EstadoLibro.DISPONIBLE)
                .build();

        request = new CrearPrestamoRequest();
        request.setUsuarioId(1L);
        request.setLibroId(7L);
        request.setFechaInicio(LocalDate.of(2026, 12, 1));
        request.setFechaFinEsperada(LocalDate.of(2026, 12, 15));

        when(usuarioRepository.findById(1L)).thenReturn(Optional.of(usuario));
        when(libroRepository.findById(7L)).thenReturn(Optional.of(libro));
        when(prestamoRepository.save(any(Prestamo.class))).thenAnswer(inv -> inv.getArgument(0));
        when(libroRepository.save(any(Libro.class))).thenAnswer(inv -> inv.getArgument(0));
    }

    @Test
    @DisplayName("PU-01 crearPrestamo con datos válidos guarda el préstamo sin devolver y con ambas fechas fin")
    void crearPrestamo_datosValidos_guardaPrestamo() {
        // Arrange (configurado en @BeforeEach)

        // Act
        Prestamo resultado = prestamoService.crearPrestamo(request);

        // Assert
        assertSame(usuario, resultado.getUsuario());
        assertSame(libro, resultado.getLibro());
        assertFalse(resultado.isDevuelto());
        assertEquals(LocalDate.of(2026, 12, 1), resultado.getFechaInicio());
        assertEquals(LocalDate.of(2026, 12, 15), resultado.getFechaFinEsperada());
        assertEquals(resultado.getFechaFinEsperada(), resultado.getFechaDevolucionEsperada());
        verify(prestamoRepository).save(any(Prestamo.class));
    }

    @Test
    @DisplayName("PU-02 crearPrestamo con usuario inexistente lanza UsuarioNotFoundException y no guarda")
    void crearPrestamo_usuarioInexistente_lanzaExcepcion() {
        // Arrange
        when(usuarioRepository.findById(1L)).thenReturn(Optional.empty());

        // Act + Assert
        assertThrows(UsuarioNotFoundException.class, () -> prestamoService.crearPrestamo(request));
        verify(prestamoRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-03 crearPrestamo con libro inexistente lanza LibroNotFoundException y no guarda")
    void crearPrestamo_libroInexistente_lanzaExcepcion() {
        // Arrange
        when(libroRepository.findById(7L)).thenReturn(Optional.empty());

        // Act + Assert
        assertThrows(LibroNotFoundException.class, () -> prestamoService.crearPrestamo(request));
        verify(prestamoRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-04 DEFECTO: crearPrestamo rechaza un libro que ya está PRESTADO")
    void crearPrestamo_libroYaPrestado_esRechazado() {
        // Arrange
        libro.setEstado(EstadoLibro.PRESTADO);

        // Act + Assert
        assertThrows(RuntimeException.class, () -> prestamoService.crearPrestamo(request));
        verify(prestamoRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-05 DEFECTO: crearPrestamo cambia el estado del libro a PRESTADO")
    void crearPrestamo_datosValidos_cambiaLibroAPrestado() {
        // Arrange (libro DISPONIBLE en @BeforeEach)

        // Act
        Prestamo resultado = prestamoService.crearPrestamo(request);

        // Assert
        assertEquals(EstadoLibro.PRESTADO, resultado.getLibro().getEstado());
    }

    @Test
    @DisplayName("PU-06 DEFECTO: crearPrestamo rechaza una fecha fin anterior a la fecha de inicio")
    void crearPrestamo_fechaFinAnteriorAInicio_lanzaFechaInvalida() {
        // Arrange
        request.setFechaFinEsperada(LocalDate.of(2026, 11, 20));

        // Act + Assert
        assertThrows(FechaInvalidaException.class, () -> prestamoService.crearPrestamo(request));
        verify(prestamoRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-07 marcarComoDevuelto marca el préstamo como devuelto con la fecha de hoy")
    void marcarComoDevuelto_prestamoActivo_quedaDevuelto() {
        // Arrange
        Prestamo prestamo = new Prestamo(usuario, libro, LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 15));
        when(prestamoRepository.findById(10L)).thenReturn(Optional.of(prestamo));

        // Act
        Prestamo resultado = prestamoService.marcarComoDevuelto(10L);

        // Assert
        assertTrue(resultado.isDevuelto());
        assertEquals(LocalDate.now(), resultado.getFechaDevolucion());
    }

    @Test
    @DisplayName("PU-08 marcarComoDevuelto sobre un préstamo ya devuelto lanza PrestamoDevueltoException")
    void marcarComoDevuelto_yaDevuelto_lanzaExcepcion() {
        // Arrange
        Prestamo prestamo = new Prestamo(usuario, libro, LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 15));
        prestamo.setDevuelto(true);
        when(prestamoRepository.findById(10L)).thenReturn(Optional.of(prestamo));

        // Act + Assert
        assertThrows(PrestamoDevueltoException.class, () -> prestamoService.marcarComoDevuelto(10L));
        verify(prestamoRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-09 DEFECTO: marcarComoDevuelto devuelve el libro a DISPONIBLE")
    void marcarComoDevuelto_prestamoActivo_libroVuelveADisponible() {
        // Arrange
        libro.setEstado(EstadoLibro.PRESTADO);
        Prestamo prestamo = new Prestamo(usuario, libro, LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 15));
        when(prestamoRepository.findById(10L)).thenReturn(Optional.of(prestamo));

        // Act
        Prestamo resultado = prestamoService.marcarComoDevuelto(10L);

        // Assert
        assertEquals(EstadoLibro.DISPONIBLE, resultado.getLibro().getEstado());
    }

    @Test
    @DisplayName("PU-10 actualizarFechaDevolucion rechaza una fecha que no es posterior al inicio")
    void actualizarFechaDevolucion_fechaNoPosterior_lanzaFechaInvalida() {
        // Arrange
        Prestamo prestamo = new Prestamo(usuario, libro, LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 15));
        when(prestamoRepository.findById(10L)).thenReturn(Optional.of(prestamo));

        // Act + Assert
        assertThrows(FechaInvalidaException.class,
                () -> prestamoService.actualizarFechaDevolucion(10L, LocalDate.of(2026, 12, 1)));
        verify(prestamoRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-11 actualizarFechaDevolucion sobre un préstamo devuelto lanza PrestamoDevueltoException")
    void actualizarFechaDevolucion_prestamoDevuelto_lanzaExcepcion() {
        // Arrange
        Prestamo prestamo = new Prestamo(usuario, libro, LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 15));
        prestamo.setDevuelto(true);
        when(prestamoRepository.findById(10L)).thenReturn(Optional.of(prestamo));

        // Act + Assert
        assertThrows(PrestamoDevueltoException.class,
                () -> prestamoService.actualizarFechaDevolucion(10L, LocalDate.of(2026, 12, 20)));
    }

    @Test
    @DisplayName("PU-12 actualizarFechaDevolucion válida actualiza las dos columnas de fecha fin")
    void actualizarFechaDevolucion_fechaValida_actualizaAmbasFechas() {
        // Arrange
        Prestamo prestamo = new Prestamo(usuario, libro, LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 15));
        when(prestamoRepository.findById(10L)).thenReturn(Optional.of(prestamo));

        // Act
        Prestamo resultado = prestamoService.actualizarFechaDevolucion(10L, LocalDate.of(2026, 12, 20));

        // Assert
        assertEquals(LocalDate.of(2026, 12, 20), resultado.getFechaFinEsperada());
        assertEquals(LocalDate.of(2026, 12, 20), resultado.getFechaDevolucionEsperada());
    }

    @Test
    @DisplayName("PU-13 eliminarPrestamo con id inexistente lanza excepción y no borra")
    void eliminarPrestamo_idInexistente_lanzaExcepcion() {
        // Arrange
        when(prestamoRepository.existsById(99L)).thenReturn(false);

        // Act + Assert
        assertThrows(RuntimeException.class, () -> prestamoService.eliminarPrestamo(99L));
        verify(prestamoRepository, never()).deleteById(any());
    }

    @Test
    @DisplayName("PU-36 DEFECTO (Madurez/H03): crearPrestamo con libro en MANTENIMIENTO rechaza el préstamo y no guarda")
    void crearPrestamo_libroEnMantenimiento_esRechazado() {
        // Arrange
        libro.setEstado(EstadoLibro.MANTENIMIENTO);
        request.setFechaInicio(LocalDate.of(2026, 12, 1));
        request.setFechaFinEsperada(LocalDate.of(2026, 12, 10));

        // Act + Assert
        assertThrows(IllegalStateException.class, () -> prestamoService.crearPrestamo(request));
        verify(prestamoRepository, never()).save(any());
        assertEquals(EstadoLibro.MANTENIMIENTO, libro.getEstado());
    }

    @Test
    @DisplayName("PU-47 DEFECTO (Tolerancia/H11): fechas nulas, iguales o pasadas en crearPrestamo y actualizarFechaDevolucion lanzan excepción de dominio y nunca NPE")
    void fechasNulasIgualesOPasadas_lanzanExcepcionControladaDeDominio() {
        // Arrange
        Prestamo prestamoActivo = new Prestamo(usuario, libro, LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 15));
        when(prestamoRepository.findById(10L)).thenReturn(Optional.of(prestamoActivo));

        CrearPrestamoRequest reqInicioNull = new CrearPrestamoRequest();
        reqInicioNull.setUsuarioId(1L);
        reqInicioNull.setLibroId(7L);
        reqInicioNull.setFechaInicio(null);
        reqInicioNull.setFechaFinEsperada(LocalDate.of(2026, 12, 10));

        CrearPrestamoRequest reqFinNull = new CrearPrestamoRequest();
        reqFinNull.setUsuarioId(1L);
        reqFinNull.setLibroId(7L);
        reqFinNull.setFechaInicio(LocalDate.of(2026, 12, 1));
        reqFinNull.setFechaFinEsperada(null);

        CrearPrestamoRequest reqFechasIguales = new CrearPrestamoRequest();
        reqFechasIguales.setUsuarioId(1L);
        reqFechasIguales.setLibroId(7L);
        reqFechasIguales.setFechaInicio(LocalDate.of(2026, 12, 1));
        reqFechasIguales.setFechaFinEsperada(LocalDate.of(2026, 12, 1));

        // Act + Assert
        assertAll(
                "Todas las variantes de fechas inválidas/nulas deben lanzar excepción de dominio (nunca NPE ni guardar)",
                () -> {
                    Throwable ex = assertThrows(RuntimeException.class, () -> prestamoService.crearPrestamo(reqInicioNull),
                            "crearPrestamo con fechaInicio=null debe lanzar excepción de dominio");
                    assertTrue(ex instanceof FechaInvalidaException || ex instanceof DatosObligatoriosIncompletosException,
                            "Se esperaba FechaInvalidaException o DatosObligatoriosIncompletosException, pero fue: " + ex.getClass().getName());
                },
                () -> {
                    Throwable ex = assertThrows(RuntimeException.class, () -> prestamoService.crearPrestamo(reqFinNull),
                            "crearPrestamo con fechaFinEsperada=null debe lanzar excepción de dominio");
                    assertTrue(ex instanceof FechaInvalidaException || ex instanceof DatosObligatoriosIncompletosException,
                            "Se esperaba FechaInvalidaException o DatosObligatoriosIncompletosException, pero fue: " + ex.getClass().getName());
                },
                () -> assertThrows(FechaInvalidaException.class, () -> prestamoService.crearPrestamo(reqFechasIguales),
                        "crearPrestamo con fechaFin == fechaInicio debe lanzar FechaInvalidaException"),
                () -> {
                    Throwable ex = assertThrows(RuntimeException.class, () -> prestamoService.actualizarFechaDevolucion(10L, null),
                            "actualizarFechaDevolucion(10L, null) debe lanzar excepción de dominio y nunca NPE");
                    assertTrue(ex instanceof FechaInvalidaException || ex instanceof DatosObligatoriosIncompletosException,
                            "Se esperaba FechaInvalidaException o DatosObligatoriosIncompletosException, pero fue: " + ex.getClass().getName());
                },
                () -> assertThrows(FechaInvalidaException.class,
                        () -> prestamoService.actualizarFechaDevolucion(10L, LocalDate.now().minusDays(1)),
                        "actualizarFechaDevolucion con fecha anterior a hoy debe lanzar FechaInvalidaException"),
                () -> verify(prestamoRepository, never()).save(any())
        );
    }

    @Test
    @DisplayName("PU-53 DEFECTO (Recuperabilidad): eliminarPrestamo sobre préstamo activo impide borrado destructivo o libera libro a DISPONIBLE")
    void eliminarPrestamo_prestamoActivo_impideBorradoDestructivoOLiberaLibro() {
        // Arrange
        libro.setEstado(EstadoLibro.PRESTADO);
        Prestamo prestamoActivo = new Prestamo(usuario, libro, LocalDate.of(2026, 12, 1), LocalDate.of(2026, 12, 15));
        prestamoActivo.setId(10L);
        prestamoActivo.setDevuelto(false);
        when(prestamoRepository.existsById(10L)).thenReturn(true);
        when(prestamoRepository.findById(10L)).thenReturn(Optional.of(prestamoActivo));

        // Act
        boolean rechazoControlado = false;
        try {
            prestamoService.eliminarPrestamo(10L);
        } catch (RuntimeException ex) {
            rechazoControlado = true;
        }

        // Assert
        assertTrue(rechazoControlado || libro.getEstado() == EstadoLibro.DISPONIBLE,
                "eliminarPrestamo borró físicamente un préstamo activo (devuelto=false) dejando el libro bloqueado en estado " + libro.getEstado());
    }
}
