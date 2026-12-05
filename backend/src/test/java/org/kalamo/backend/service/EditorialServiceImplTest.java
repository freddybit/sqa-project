package org.kalamo.backend.service;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.kalamo.backend.entity.Editorial;
import org.kalamo.backend.exception.EditorialNotFoundException;
import org.kalamo.backend.repository.EditorialRepository;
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
class EditorialServiceImplTest {

    @Mock
    private EditorialRepository editorialRepository;

    @InjectMocks
    private EditorialServiceImpl editorialService;

    @Test
    @DisplayName("PU-34 updateEditorial cambia solo los campos que llegan con valor")
    void updateEditorial_soloNombre_conservaPais() {
        // Arrange
        Editorial existente = Editorial.builder().id(2L).name("Planeta").country("España").build();
        when(editorialRepository.findById(2L)).thenReturn(Optional.of(existente));
        when(editorialRepository.save(any(Editorial.class))).thenAnswer(inv -> inv.getArgument(0));
        Editorial cambios = Editorial.builder().name("Planeta Venezuela").country("").build();

        // Act
        Editorial resultado = editorialService.updateEditorial(2L, cambios);

        // Assert
        assertEquals("Planeta Venezuela", resultado.getName());
        assertEquals("España", resultado.getCountry());
    }

    @Test
    @DisplayName("PU-35 DEFECTO: updateEditorial con id inexistente lanza EditorialNotFoundException (hoy NoSuchElementException)")
    void updateEditorial_idInexistente_lanzaEditorialNotFound() {
        // Arrange
        when(editorialRepository.findById(999L)).thenReturn(Optional.empty());

        // Act + Assert
        assertThrows(EditorialNotFoundException.class,
                () -> editorialService.updateEditorial(999L, Editorial.builder().name("X").build()));
        verify(editorialRepository, never()).save(any());
    }
}
