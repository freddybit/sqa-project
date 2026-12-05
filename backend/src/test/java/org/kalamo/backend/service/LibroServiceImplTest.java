package org.kalamo.backend.service;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.kalamo.backend.entity.Autor;
import org.kalamo.backend.entity.Editorial;
import org.kalamo.backend.entity.Libro;
import org.kalamo.backend.exception.AutorNotFoundException;
import org.kalamo.backend.exception.AutorYaExisteException;
import org.kalamo.backend.exception.LibroAlreadyExistsException;
import org.kalamo.backend.exception.LibroNotFoundException;
import org.kalamo.backend.repository.AutorRepository;
import org.kalamo.backend.repository.EditorialRepository;
import org.kalamo.backend.repository.LibroRepository;
import org.mockito.InjectMocks;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;
import org.mockito.junit.jupiter.MockitoSettings;
import org.mockito.quality.Strictness;
import org.springframework.dao.IncorrectResultSizeDataAccessException;

import java.util.Optional;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
@MockitoSettings(strictness = Strictness.LENIENT)
class LibroServiceImplTest {

    @Mock
    private LibroRepository libroRepository;

    @Mock
    private AutorRepository autorRepository;

    @Mock
    private EditorialRepository editorialRepository;

    @InjectMocks
    private LibroServiceImpl libroService;

    private Autor borges;
    private Editorial planeta;

    @BeforeEach
    void setUp() {
        borges = Autor.builder().id(1L).nombre("Jorge Luis Borges").build();
        planeta = Editorial.builder().id(2L).name("Planeta").country("España").build();

        when(autorRepository.findById(1L)).thenReturn(Optional.of(borges));
        when(editorialRepository.findById(2L)).thenReturn(Optional.of(planeta));
        when(editorialRepository.findByName("Planeta")).thenReturn(Optional.of(planeta));
        when(libroRepository.findByTituloAndAutor(any(), any())).thenReturn(Optional.empty());
        when(libroRepository.save(any(Libro.class))).thenAnswer(inv -> inv.getArgument(0));
    }

    private Libro libroNuevo(Autor autor, Editorial editorial) {
        return Libro.builder()
                .titulo("Ficciones")
                .anioPublicacion(1944)
                .autor(autor)
                .editorial(editorial)
                .build();
    }

    @Test
    @DisplayName("PU-14 saveLibro con autor y editorial por id guarda el libro con las entidades encontradas")
    void saveLibro_autorYEditorialPorId_guardaLibro() throws Exception {
        // Arrange
        Libro entrada = libroNuevo(Autor.builder().id(1L).build(), Editorial.builder().id(2L).build());

        // Act
        Libro resultado = libroService.saveLibro(entrada);

        // Assert
        assertSame(borges, resultado.getAutor());
        assertSame(planeta, resultado.getEditorial());
        verify(libroRepository).save(entrada);
    }

    @Test
    @DisplayName("PU-15 saveLibro con autor inexistente lanza AutorNotFoundException y no guarda")
    void saveLibro_autorInexistente_lanzaExcepcion() {
        // Arrange
        when(autorRepository.findById(999L)).thenReturn(Optional.empty());
        Libro entrada = libroNuevo(Autor.builder().id(999L).build(), Editorial.builder().id(2L).build());

        // Act + Assert
        assertThrows(AutorNotFoundException.class, () -> libroService.saveLibro(entrada));
        verify(libroRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-16 saveLibro con mismo título y autor lanza LibroAlreadyExistsException")
    void saveLibro_libroDuplicado_lanzaExcepcion() {
        // Arrange
        when(libroRepository.findByTituloAndAutor("Ficciones", borges))
                .thenReturn(Optional.of(Libro.builder().id(5L).titulo("Ficciones").autor(borges).build()));
        Libro entrada = libroNuevo(Autor.builder().id(1L).build(), Editorial.builder().id(2L).build());

        // Act + Assert
        assertThrows(LibroAlreadyExistsException.class, () -> libroService.saveLibro(entrada));
        verify(libroRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-17 DEFECTO: saveLibro con la editorial solo por nombre la busca por nombre y guarda")
    void saveLibro_editorialSoloPorNombre_guardaLibro() throws Exception {
        // Arrange: id null; en código actual "getId() != 0L" desempaqueta null y lanza NullPointerException
        Libro entrada = libroNuevo(Autor.builder().id(1L).build(), Editorial.builder().name("Planeta").build());

        // Act
        Libro resultado = libroService.saveLibro(entrada);

        // Assert
        assertSame(planeta, resultado.getEditorial());
    }

    @Test
    @DisplayName("PU-18 updateLibro con id inexistente lanza LibroNotFoundException")
    void updateLibro_idInexistente_lanzaExcepcion() {
        // Arrange
        when(libroRepository.findById(999L)).thenReturn(Optional.empty());

        // Act + Assert
        assertThrows(LibroNotFoundException.class,
                () -> libroService.updateLibro(999L, Libro.builder().titulo("Otro").build()));
        verify(libroRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-19 findLibroById con id inexistente lanza LibroNotFoundException")
    void findLibroById_idInexistente_lanzaExcepcion() {
        // Arrange
        when(libroRepository.findById(999L)).thenReturn(Optional.empty());

        // Act + Assert
        assertThrows(LibroNotFoundException.class, () -> libroService.findLibroById(999L));
    }

    @Test
    @DisplayName("PU-20 DEFECTO: deleteLibro con id inexistente lanza LibroNotFoundException (404) y no borra")
    void deleteLibro_idInexistente_lanzaExcepcion() {
        // Arrange
        when(libroRepository.existsById(999L)).thenReturn(false);

        // Act + Assert
        assertThrows(LibroNotFoundException.class, () -> libroService.deleteLibro(999L));
        verify(libroRepository, never()).deleteById(999L);
    }

    @Test
    @DisplayName("PU-37 DEFECTO (Madurez/H07): updateLibro con editorial solo por nombre (id=null) no lanza NPE y guarda")
    void updateLibro_editorialSoloPorNombre_guardaSinNpe() throws Exception {
        // Arrange
        Libro existente = Libro.builder()
                .id(10L)
                .titulo("El Aleph")
                .anioPublicacion(1949)
                .autor(borges)
                .editorial(planeta)
                .build();
        when(libroRepository.findById(10L)).thenReturn(Optional.of(existente));

        Libro cambios = Libro.builder()
                .titulo("El Aleph")
                .autor(Autor.builder().id(1L).build())
                .editorial(Editorial.builder().id(null).name("Planeta").build())
                .build();

        // Act
        Libro resultado = libroService.updateLibro(10L, cambios);

        // Assert
        assertNotNull(resultado.getEditorial());
        assertEquals(2L, resultado.getEditorial().getId());
        verify(editorialRepository).findByName("Planeta");
        verify(libroRepository).save(any(Libro.class));
    }

    @Test
    @DisplayName("PU-38 DEFECTO (Madurez): updateLibro cambiando título+autor a uno ya existente en otro ID lanza LibroAlreadyExistsException")
    void updateLibro_tituloYAutorDuplicadosEnOtroId_lanzaExcepcion() {
        // Arrange
        Libro existente = Libro.builder()
                .id(10L)
                .titulo("El Aleph")
                .anioPublicacion(1949)
                .autor(borges)
                .editorial(planeta)
                .build();
        Libro otroLibro = Libro.builder()
                .id(5L)
                .titulo("Ficciones")
                .autor(borges)
                .build();

        when(libroRepository.findById(10L)).thenReturn(Optional.of(existente));
        when(libroRepository.findByTituloAndAutor("Ficciones", borges)).thenReturn(Optional.of(otroLibro));

        Libro cambios = Libro.builder()
                .titulo("Ficciones")
                .autor(Autor.builder().id(1L).build())
                .build();

        // Act + Assert
        assertThrows(LibroAlreadyExistsException.class, () -> libroService.updateLibro(10L, cambios));
        verify(libroRepository, never()).save(any());
    }

    @Test
    @DisplayName("PU-49 DEFECTO (Tolerancia): saveLibro cuando findByNombre lanza IncorrectResultSizeDataAccessException traduce el conflicto y no guarda")
    void saveLibro_autorDuplicadoEnBd_manejaConflictoSinExponerExcepcionInfraestructura() {
        // Arrange
        when(autorRepository.findByNombre("Borges"))
                .thenThrow(new IncorrectResultSizeDataAccessException(1, 2));
        Libro entrada = libroNuevo(Autor.builder().id(null).nombre("Borges").build(),
                Editorial.builder().id(2L).build());

        // Act + Assert
        Throwable ex = assertThrows(Throwable.class, () -> libroService.saveLibro(entrada));
        assertFalse(ex instanceof IncorrectResultSizeDataAccessException,
                "La excepción de infraestructura IncorrectResultSizeDataAccessException escapó sin ser capturada ni traducida a excepción controlada de dominio");
        assertTrue(ex instanceof AutorYaExisteException || ex instanceof IllegalStateException,
                "Se esperaba excepción controlada de conflicto de dominio, pero fue: " + ex.getClass().getName());
        verify(libroRepository, never()).save(any());
    }
}
