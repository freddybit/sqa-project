package org.kalamo.backend.service;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.kalamo.backend.entity.Autor;
import org.kalamo.backend.exception.AutorNotFoundException;
import org.kalamo.backend.exception.AutorYaExisteException;
import org.kalamo.backend.exception.dto.CrearAutorRequest;
import org.kalamo.backend.repository.AutorRepository;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.mockito.junit.jupiter.MockitoSettings;
import org.mockito.quality.Strictness;

import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@MockitoSettings(strictness = Strictness.LENIENT)
class AutorServiceImplTest {

    @Mock
    private AutorRepository autorRepository;

    @InjectMocks
    private AutorServiceImpl autorService;

    private CrearAutorRequest request(String nombre) {
        CrearAutorRequest r = new CrearAutorRequest();
        r.setNombre(nombre);
        r.setFechaNacimiento("1899-08-24");
        r.setBiografia("Escritor argentino.");
        r.setGenerosEscritos("Cuento, ensayo");
        return r;
    }

    @Test
    @DisplayName("PU-31 crearAutor con un nombre que ya existe lanza AutorYaExisteException y no guarda")
    void crearAutor_nombreDuplicado_lanzaExcepcion() {
        // Arrange
        when(autorRepository.findByNombre("Jorge Luis Borges"))
                .thenReturn(Optional.of(Autor.builder().id(1L).nombre("Jorge Luis Borges").build()));

        // Act + Assert
        assertThrows(AutorYaExisteException.class, () -> autorService.crearAutor(request("Jorge Luis Borges")));
        verify(autorRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-32 actualizarAutor con el nombre de otro autor lanza AutorYaExisteException")
    void actualizarAutor_nombreDeOtroAutor_lanzaExcepcion() {
        // Arrange
        when(autorRepository.findById(2L))
                .thenReturn(Optional.of(Autor.builder().id(2L).nombre("Julio Cortázar").build()));
        when(autorRepository.findByNombre("Jorge Luis Borges"))
                .thenReturn(Optional.of(Autor.builder().id(1L).nombre("Jorge Luis Borges").build()));

        // Act + Assert
        assertThrows(AutorYaExisteException.class,
                () -> autorService.actualizarAutor(2L, request("Jorge Luis Borges")));
        verify(autorRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-33 DEFECTO: findById con id inexistente lanza AutorNotFoundException en lugar de devolver null")
    void findById_idInexistente_lanzaExcepcion() {
        // Arrange
        when(autorRepository.findById(999L)).thenReturn(Optional.empty());

        // Act + Assert
        assertThrows(AutorNotFoundException.class, () -> autorService.findById(999L));
    }

    @Test
    @DisplayName("PU-48 DEFECTO (Tolerancia/H10,H13): actualizarAutor y deleteAutor con id inexistente lanzan AutorNotFoundException")
    void actualizarYEliminarAutor_idInexistente_lanzanAutorNotFoundException() {
        // Arrange
        when(autorRepository.findById(999L)).thenReturn(Optional.empty());
        when(autorRepository.existsById(999L)).thenReturn(false);

        // Act + Assert
        assertAll(
                "actualizarAutor(999L) y deleteAutor(999L) deben lanzar AutorNotFoundException y no invocar deleteById",
                () -> assertThrows(AutorNotFoundException.class,
                        () -> autorService.actualizarAutor(999L, request("Nuevo Nombre")),
                        "actualizarAutor(999L) debe lanzar AutorNotFoundException y nunca RuntimeException genérica"),
                () -> assertThrows(AutorNotFoundException.class,
                        () -> autorService.deleteAutor(999L),
                        "deleteAutor(999L) debe lanzar AutorNotFoundException y nunca falso éxito silencioso"),
                () -> verify(autorRepository, never()).deleteById(999L)
        );
    }
}
