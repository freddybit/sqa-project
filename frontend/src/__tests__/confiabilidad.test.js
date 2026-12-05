import React from 'react';
import '@testing-library/jest-dom';
import { render, screen, waitFor, fireEvent } from '@testing-library/react';
import userEvent from '@testing-library/user-event';

// Mock de axios antes de importar servicios/componentes (evita dependencias de red y ESM en CRA 5)
jest.mock('axios', () => ({
  create: jest.fn((config) => ({
    defaults: { ...config },
    get: jest.fn(),
    post: jest.fn(),
    put: jest.fn(),
    patch: jest.fn(),
    delete: jest.fn(),
  })),
}));

// Mock de funciones exportadas de services/api para pruebas unitarias aisladas de componentes
jest.mock('../services/api', () => {
  const actual = jest.requireActual('../services/api');
  return {
    ...actual,
    getAutores: jest.fn(),
    getEditoriales: jest.fn(),
    getPrestamos: jest.fn(),
    getUsuarios: jest.fn(),
    getLibros: jest.fn(),
    crearUsuario: jest.fn(),
    crearPrestamo: jest.fn(),
    deleteLibro: jest.fn(),
  };
});

import axios from 'axios';
import * as api from '../services/api';
import FormularioLibro from '../components/FormularioLibro';
import ListaPrestamos from '../components/ListaPrestamos';
import FormularioUsuario from '../components/FormularioUsuario';
import FormularioPrestamo from '../components/FormularioPrestamo';
import ListaLibros from '../components/ListaLibros';

describe('Suite de Pruebas Unitarias de Confiabilidad ISO/IEC 25010 — Frontend (Ambiente C)', () => {
  let consoleErrorSpy;

  beforeEach(() => {
    jest.clearAllMocks();
    consoleErrorSpy = jest.spyOn(console, 'error').mockImplementation(() => {});
  });

  afterEach(() => {
    consoleErrorSpy.mockRestore();
  });

  test('PU-43 DEFECTO (Disponibilidad/DI-01,DI-04): api.js define timeout > 0 y lee baseURL desde process.env.REACT_APP_API_URL', () => {
    // Arrange
    const originalUrl = process.env.REACT_APP_API_URL;
    process.env.REACT_APP_API_URL = 'https://api.kalamo.test/api/v1';
    axios.create.mockClear();

    // Act
    jest.isolateModules(() => {
      jest.requireActual('../services/api');
    });

    const configUsada = axios.create.mock.calls[axios.create.mock.calls.length - 1]?.[0];
    process.env.REACT_APP_API_URL = originalUrl;

    // Assert
    const fallos = [];
    if (!(typeof configUsada?.timeout === 'number' && configUsada.timeout > 0)) {
      fallos.push(`api.defaults.timeout debe ser un entero positivo > 0, pero fue: ${String(configUsada?.timeout)}`);
    }
    if (configUsada?.baseURL !== 'https://api.kalamo.test/api/v1') {
      fallos.push(`api.defaults.baseURL debe leer process.env.REACT_APP_API_URL ('https://api.kalamo.test/api/v1'), pero está hardcodeado a: '${String(configUsada?.baseURL)}'`);
    }
    expect(fallos).toEqual([]);
  });

  test('PU-44 DEFECTO (Disponibilidad/DI-01): FormularioLibro ante timeout ECONNABORTED en getAutores muestra error recuperable con opción de reintentar sin congelar la vista', async () => {
    // Arrange
    const timeoutError = Object.assign(new Error('timeout of 5000ms exceeded'), { code: 'ECONNABORTED' });
    api.getAutores.mockRejectedValueOnce(timeoutError);
    api.getEditoriales.mockResolvedValueOnce([{ id: 2, name: 'Planeta' }]);

    // Act
    render(<FormularioLibro />);

    // Assert
    const mensajeError = await screen.findByText(/no se pudieron cargar|indisponib|error/i);
    expect(mensajeError).toBeInTheDocument();

    const botonReintentar = screen.queryByRole('button', { name: /reintentar/i });
    const opcionEditorial = screen.queryByRole('option', { name: 'Planeta' });

    const fallos = [];
    if (!botonReintentar) {
      fallos.push('FormularioLibro no renderizó botón/opción de "Reintentar" tras timeout en getAutores()');
    }
    if (!opcionEditorial) {
      fallos.push('Al fallar getAutores() con ECONNABORTED, FormularioLibro abortó también la carga de getEditoriales() ("Planeta" no está disponible)');
    }
    expect(fallos).toEqual([]);
  });

  test('PU-52 DEFECTO (Tolerancia/TF-06): ListaPrestamos soporta libro/usuario null sin TypeError y FormularioUsuario muestra el mensaje exacto del HTTP 409', async () => {
    // Arrange — Caso A: ListaPrestamos con relaciones null
    const fallos = [];
    api.getPrestamos.mockResolvedValueOnce([
      { id: 1, libro: null, usuario: null, fechaInicio: '2026-12-01', devuelto: false },
    ]);

    // Act + Assert — Caso A (ErrorBoundary temporal para capturar TypeError sin impedir evaluar Caso B)
    class CaptureBoundary extends React.Component {
      constructor(props) {
        super(props);
        this.state = { error: null };
      }
      static getDerivedStateFromError(error) {
        return { error };
      }
      render() {
        if (this.state.error) {
          return <div data-testid="crash-captured">{this.state.error.toString()}</div>;
        }
        return this.props.children;
      }
    }

    const { unmount } = render(
      <CaptureBoundary>
        <ListaPrestamos />
      </CaptureBoundary>
    );

    await waitFor(() => {
      expect(screen.queryByText(/Cargando préstamos/i)).not.toBeInTheDocument();
    });

    const crashNode = screen.queryByTestId('crash-captured');
    if (crashNode) {
      fallos.push(`Caso A (ListaPrestamos): lanzó error de renderizado con libro/usuario null -> ${crashNode.textContent}`);
    }
    unmount();

    // Arrange — Caso B: FormularioUsuario con HTTP 409 {"mensaje": "El correo ya está registrado"}
    api.crearUsuario.mockRejectedValueOnce({
      response: {
        status: 409,
        data: { mensaje: 'El correo ya está registrado' },
      },
    });

    render(<FormularioUsuario />);
    fireEvent.change(screen.getByLabelText(/Nombre Completo/i), { target: { value: 'Ana Pérez' } });
    fireEvent.change(screen.getByLabelText(/Email/i), { target: { value: 'ana@kalamo.com' } });
    fireEvent.change(screen.getByLabelText(/Contraseña/i), { target: { value: 'Password1' } });
    fireEvent.change(screen.getByLabelText(/Fecha de Nacimiento/i), { target: { value: '2000-05-10' } });

    // Act — Caso B
    fireEvent.click(screen.getByRole('button', { name: /Guardar/i }));

    // Assert — Caso B
    await waitFor(() => {
      expect(api.crearUsuario).toHaveBeenCalledTimes(1);
    });
    const errorRenderizadoNode = await screen.findByText(/El correo ya está registrado|No se pudo guardar/i);

    const mensajeExacto = screen.queryByText('El correo ya está registrado');
    if (!mensajeExacto) {
      fallos.push(`Caso B (FormularioUsuario): debía mostrar 'El correo ya está registrado', pero mostró '${errorRenderizadoNode.textContent}' (lee err.response.data.message en lugar de .mensaje)`);
    }

    expect(fallos).toEqual([]);
  });

  test('PU-54 DEFECTO (Recuperabilidad/TF-07): FormularioPrestamo deshabilita Guardar ante doble clic rápido e invoca crearPrestamo exactamente 1 vez', async () => {
    // Arrange
    api.getUsuarios.mockResolvedValueOnce([{ id: 1, nombreCompleto: 'Ana Pérez' }]);
    api.getLibros.mockResolvedValueOnce([{ id: 7, titulo: 'Ficciones' }]);
    api.crearPrestamo.mockImplementation(() => new Promise(() => {})); // Promise pendiente

    render(<FormularioPrestamo />);
    await screen.findByRole('option', { name: 'Ficciones' });
    await screen.findByRole('option', { name: 'Ana Pérez' });

    fireEvent.change(screen.getByLabelText(/Libro/i), { target: { value: '7' } });
    fireEvent.change(screen.getByLabelText(/Usuario/i), { target: { value: '1' } });
    fireEvent.change(screen.getByLabelText(/Fecha de Devolución Esperada/i), { target: { value: '2099-12-31' } });

    const botonGuardar = screen.getByRole('button', { name: /Guardar/i });

    // Act: dos clics rápidos consecutivos mientras crearPrestamo sigue pendiente
    userEvent.click(botonGuardar);
    userEvent.click(botonGuardar);

    await waitFor(() => {
      expect(api.crearPrestamo).toHaveBeenCalled();
    });

    // Assert
    const fallos = [];
    if (!botonGuardar.disabled) {
      fallos.push('El botón "Guardar" no quedó disabled=true tras el primer clic con promesa pendiente');
    }
    if (api.crearPrestamo.mock.calls.length !== 1) {
      fallos.push(`api.crearPrestamo debía invocarse exactamente 1 vez, pero fue invocado ${api.crearPrestamo.mock.calls.length} veces`);
    }
    expect(fallos).toEqual([]);
  });

  test('PU-55 DEFECTO (Recuperabilidad/RE-03): ListaLibros ante HTTP 409 al eliminar muestra error manteniendo visible la tabla y controles para reintentar', async () => {
    // Arrange
    const confirmSpy = jest.spyOn(window, 'confirm').mockReturnValue(true);
    api.getLibros.mockResolvedValueOnce([
      { id: 7, titulo: 'Ficciones', anioPublicacion: 1944, autorNombre: 'Borges', editorialNombre: 'Planeta' },
      { id: 8, titulo: 'El Aleph', anioPublicacion: 1949, autorNombre: 'Borges', editorialNombre: 'Planeta' },
    ]);
    api.deleteLibro.mockRejectedValueOnce({
      response: {
        status: 409,
        data: { mensaje: 'El libro tiene préstamos activos' },
      },
    });

    render(<ListaLibros />);
    await screen.findByText('Ficciones');

    // Act
    const botonesEliminar = screen.getAllByRole('button', { name: /Eliminar/i });
    fireEvent.click(botonesEliminar[0]);

    // Assert
    const mensajeError = await screen.findByText('El libro tiene préstamos activos');
    expect(mensajeError).toBeInTheDocument();

    const listaVisible = screen.queryByText('Ficciones');
    const botonCrearVisible = screen.queryByRole('button', { name: /Crear Nuevo Libro/i });
    confirmSpy.mockRestore();

    const fallos = [];
    if (!listaVisible || !botonCrearVisible) {
      fallos.push('ListaLibros reemplazó toda la vista por un único <p> de error (línea 64), ocultando la lista de libros y todos los controles de acción/reintento');
    }
    expect(fallos).toEqual([]);
  });
});
