package org.kalamo.backend.validation;

import jakarta.validation.ConstraintViolation;
import jakarta.validation.Validation;
import jakarta.validation.Validator;
import jakarta.validation.ValidatorFactory;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.kalamo.backend.exception.dto.CrearAutorRequest;
import org.kalamo.backend.exception.dto.CrearLibroRequest;
import org.kalamo.backend.exception.dto.CrearUsuarioRequest;

import java.time.LocalDate;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.*;

class DtoBeanValidationUnitTest {

    private static ValidatorFactory validatorFactory;
    private static Validator validator;

    @BeforeAll
    static void setUpValidator() {
        validatorFactory = Validation.buildDefaultValidatorFactory();
        validator = validatorFactory.getValidator();
    }

    @AfterAll
    static void tearDownValidator() {
        if (validatorFactory != null) {
            validatorFactory.close();
        }
    }

    @Test
    @DisplayName("PU-39 DEFECTO (Madurez/H16): Bean Validation rechaza fechas inválidas/incoherentes en CrearAutorRequest y años fuera de rango en CrearLibroRequest")
    void beanValidation_autorYLibroFechasYAniosInvalidos_generaViolaciones() {
        // Arrange
        CrearAutorRequest autorInvalido = new CrearAutorRequest();
        autorInvalido.setNombre("Borges");
        autorInvalido.setFechaNacimiento("ayer");
        autorInvalido.setFechaFallecimiento("1800-01-01");
        autorInvalido.setBiografia("Escritor argentino");
        autorInvalido.setGenerosEscritos("Cuento");

        CrearLibroRequest libroAnioNegativo = new CrearLibroRequest("Ficciones", 1L, null, -500, 2L, null);
        CrearLibroRequest libroAnioFuturo = new CrearLibroRequest("Ficciones", 1L, null, 2099, 2L, null);

        // Act
        Set<ConstraintViolation<CrearAutorRequest>> violacionesAutor = validator.validate(autorInvalido);
        Set<ConstraintViolation<CrearLibroRequest>> violacionesAnioNeg = validator.validate(libroAnioNegativo);
        Set<ConstraintViolation<CrearLibroRequest>> violacionesAnioFut = validator.validate(libroAnioFuturo);

        // Assert
        assertAll(
                "CrearAutorRequest y CrearLibroRequest deben rechazar fechas inválidas y años fuera de rango",
                () -> assertFalse(violacionesAutor.isEmpty(),
                        "CrearAutorRequest aceptó fechaNacimiento='ayer' y fechaFallecimiento='1800-01-01' sin violaciones"),
                () -> assertFalse(violacionesAnioNeg.isEmpty(),
                        "CrearLibroRequest aceptó anioPublicacion=-500 sin violaciones"),
                () -> assertFalse(violacionesAnioFut.isEmpty(),
                        "CrearLibroRequest aceptó anioPublicacion=2099 sin violaciones")
        );
    }

    @Test
    @DisplayName("PU-40 DEFECTO (Madurez/H11): Bean Validation detecta violación @Email en CrearUsuarioRequest con correo malformado")
    void beanValidation_usuarioEmailSinArroba_generaViolacion() {
        // Arrange
        CrearUsuarioRequest dto = new CrearUsuarioRequest();
        dto.setNombreCompleto("Ana");
        dto.setEmail("correo-sin-arroba");
        dto.setPassword("Password1");
        dto.setRol("USUARIO");
        dto.setFechaNacimiento(LocalDate.of(2000, 5, 10));

        // Act
        Set<ConstraintViolation<CrearUsuarioRequest>> violaciones = validator.validate(dto);

        // Assert
        assertTrue(violaciones.stream().anyMatch(v -> "email".equals(v.getPropertyPath().toString())),
                "CrearUsuarioRequest aceptó email='correo-sin-arroba' sin violación @Email (violaciones encontradas: " + violaciones.size() + ")");
    }
}
