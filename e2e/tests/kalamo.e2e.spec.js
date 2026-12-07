const { test, expect } = require('@playwright/test');

const API_BASE = process.env.KALAMO_API_URL || 'http://localhost:8080/api/v1';

async function loginAsBibliotecario(page) {
  await page.goto('/login');
  await page.fill('#email', 'ana@kalamo.org');
  await page.fill('#password', 'password');
  await page.click('button[type="submit"]');
  await expect(page.getByText('Sistema de Gestión de Biblioteca')).toBeVisible();
}

test.describe('Pruebas de Sistema (E2E) ISO/IEC/IEEE 29119 — Sistema Kálamo (PS-01 a PS-10)', () => {

  test('PS-01 | Login exitoso de bibliotecario, navegación al dashboard y cierre de sesión', async ({ page }) => {
    await loginAsBibliotecario(page);

    const storedUser = await page.evaluate(() => JSON.parse(localStorage.getItem('user') || 'null'));
    expect(storedUser).not.toBeNull();
    expect(storedUser.email).toBe('ana@kalamo.org');
    expect(storedUser.rol).toBe('BIBLIOTECARIO');

    await page.getByRole('button', { name: 'Cerrar Sesión' }).click();
    await expect(page.getByRole('heading', { name: 'Iniciar Sesión' })).toBeVisible();
    const afterLogout = await page.evaluate(() => localStorage.getItem('user'));
    expect(afterLogout).toBeNull();
  });

  test('PS-02 | Login rechazado por credenciales inválidas y rol sin privilegios de bibliotecario', async ({ page, request }) => {
    await page.goto('/login');
    await page.fill('#email', 'ana@kalamo.org');
    await page.fill('#password', 'clave-erronea');
    await page.click('button[type="submit"]');
    await expect(page.getByText('Email o contraseña incorrectos.')).toBeVisible();

    // Crear un usuario con rol USUARIO y correo válido para probar bloqueo de rol en Login.jsx
    const emailLector = `lector.e2e.${Date.now()}@kalamo.test`;
    const createResp = await request.post(`${API_BASE}/usuarios`, {
      data: {
        nombreCompleto: 'Lector E2E',
        email: emailLector,
        password: 'Password123',
        rol: 'USUARIO',
        fechaNacimiento: '1996-06-15',
      },
    });
    expect(createResp.status()).toBe(201);

    await page.fill('#email', emailLector);
    await page.fill('#password', 'Password123');
    await page.click('button[type="submit"]');
    await expect(page.getByText('Acceso denegado. Se requiere rol de Bibliotecario.')).toBeVisible();
  });

  test('PS-03 | Flujo E2E completo de Autor: crear, listar, consultar detalle y eliminar', async ({ page }) => {
    const autorNombre = `Autor E2E ${Date.now()}`;
    await loginAsBibliotecario(page);

    await page.getByRole('link', { name: 'Autores' }).click();
    await expect(page.getByRole('heading', { name: 'Gestión de Autores' })).toBeVisible();

    await page.getByRole('button', { name: 'Crear Nuevo Autor' }).click();
    await page.fill('#nombre', autorNombre);
    await page.fill('#fechaNacimiento', '1950-05-10');
    await page.getByLabel('El autor sigue vivo').check();
    await page.fill('#generosEscritos', 'Novela, Ensayo');
    await page.fill('#biografia', 'Biografía de prueba E2E.');
    await page.getByRole('button', { name: 'Guardar' }).click();

    const item = page.locator('li', { hasText: autorNombre });
    await expect(item).toBeVisible();

    await item.getByRole('button', { name: 'Consultar' }).click();
    await expect(page.getByRole('heading', { name: 'Detalle de Autor' })).toBeVisible();
    await page.getByRole('button', { name: 'Cerrar', exact: true }).click();

    page.once('dialog', (dialog) => dialog.accept());
    await item.getByRole('button', { name: 'Eliminar' }).click();
    await expect(item).toHaveCount(0);
  });

  test('PS-04 | Flujo E2E completo de Editorial y Libro: crear, listar y eliminar', async ({ page }) => {
    const ts = Date.now();
    const autorNombre = `Autor Libro E2E ${ts}`;
    const editorialNombre = `Editorial E2E ${ts}`;
    const libroTitulo = `Libro E2E ${ts}`;

    await loginAsBibliotecario(page);

    // Crear Autor
    await page.getByRole('link', { name: 'Autores' }).click();
    await page.getByRole('button', { name: 'Crear Nuevo Autor' }).click();
    await page.fill('#nombre', autorNombre);
    await page.fill('#fechaNacimiento', '1960-01-15');
    await page.getByLabel('El autor sigue vivo').check();
    await page.fill('#generosEscritos', 'Ficción');
    await page.fill('#biografia', 'Bio E2E');
    await page.getByRole('button', { name: 'Guardar' }).click();
    await expect(page.locator('li', { hasText: autorNombre })).toBeVisible();

    // Crear Editorial
    await page.getByRole('link', { name: 'Editoriales' }).click();
    await expect(page.getByRole('heading', { name: 'Gestión de Editoriales' })).toBeVisible();
    await page.getByRole('button', { name: 'Crear Nueva Editorial' }).click();
    await page.fill('#name', editorialNombre);
    await page.fill('#country', 'Venezuela');
    await page.getByRole('button', { name: 'Guardar' }).click();
    await expect(page.locator('li', { hasText: editorialNombre })).toBeVisible();

    // Crear Libro
    await page.getByRole('link', { name: 'Libros' }).click();
    await expect(page.getByRole('heading', { name: 'Gestión de Libros' })).toBeVisible();
    await page.getByRole('button', { name: 'Crear Nuevo Libro' }).click();
    await page.fill('#titulo', libroTitulo);
    await page.fill('#anioPublicacion', '2024');
    await page.selectOption('#autorId', { label: autorNombre });
    await page.selectOption('#editorialId', { label: editorialNombre });
    await page.getByRole('button', { name: 'Guardar' }).click();

    const libroItem = page.locator('li', { hasText: libroTitulo });
    await expect(libroItem).toBeVisible();

    // Eliminar Libro sin préstamos
    page.once('dialog', (dialog) => dialog.accept());
    await libroItem.getByRole('button', { name: 'Eliminar' }).click();
    await expect(libroItem).toHaveCount(0);
  });

  test('PS-05 | Flujo E2E completo de Préstamo: registrar desde UI, listar y marcar como devuelto', async ({ page, request }) => {
    const ts = Date.now();
    const autor = await (await request.post(`${API_BASE}/autores`, {
      data: { nombre: `Autor Prest E2E ${ts}`, fechaNacimiento: '1940-01-01', biografia: 'Bio', generosEscritos: 'Drama' },
    })).json();
    const editorial = await (await request.post(`${API_BASE}/editoriales`, {
      data: { name: `Editorial Prest E2E ${ts}`, country: 'España' },
    })).json();
    const libroTitulo = `Libro Prestamo E2E ${ts}`;
    await request.post(`${API_BASE}/libros`, {
      data: { titulo: libroTitulo, anioPublicacion: 2021, autorId: autor.id, editorialId: editorial.id },
    });

    await loginAsBibliotecario(page);
    await page.getByRole('link', { name: 'Préstamos' }).click();
    await expect(page.getByRole('heading', { name: 'Gestión de Préstamos' })).toBeVisible();

    await page.getByRole('button', { name: 'Registrar Nuevo Préstamo' }).click();
    await page.selectOption('#libroId', { label: libroTitulo });
    await page.selectOption('#usuarioId', { label: 'Ana' });
    await page.fill('#fechaFinEsperada', '2026-12-25');
    await page.getByRole('button', { name: 'Guardar' }).click();

    const prestamoItem = page.locator('li', { hasText: libroTitulo });
    await expect(prestamoItem).toBeVisible();

    page.once('dialog', (dialog) => dialog.accept());
    await prestamoItem.getByRole('button', { name: 'Marcar como Devuelto' }).click();
    await expect(prestamoItem.getByText(/Devuelto el/)).toBeVisible();
  });

  test('PS-06 | Recuperabilidad UI tras HTTP 409 al eliminar libro con préstamo activo sin perder la vista (DEF-30 / RE-03)', async ({ page, request }) => {
    const ts = Date.now();
    const autor = await (await request.post(`${API_BASE}/autores`, {
      data: { nombre: `Autor 409 E2E ${ts}`, fechaNacimiento: '1930-01-01', biografia: 'Bio', generosEscritos: 'Novela' },
    })).json();
    const editorial = await (await request.post(`${API_BASE}/editoriales`, {
      data: { name: `Editorial 409 E2E ${ts}`, country: 'Colombia' },
    })).json();
    const libroTitulo = `Libro Bloqueado 409 ${ts}`;
    const libro = await (await request.post(`${API_BASE}/libros`, {
      data: { titulo: libroTitulo, anioPublicacion: 2019, autorId: autor.id, editorialId: editorial.id },
    })).json();

    const usuarios = await (await request.get(`${API_BASE}/usuarios`)).json();
    const ana = usuarios.find((u) => u.email === 'ana@kalamo.org');
    await request.post(`${API_BASE}/prestamos`, {
      data: { libroId: libro.id, usuarioId: ana.id, fechaInicio: '2026-12-06', fechaFinEsperada: '2026-12-20' },
    });

    await loginAsBibliotecario(page);
    await page.getByRole('link', { name: 'Libros' }).click();

    const libroItem = page.locator('li', { hasText: libroTitulo });
    await expect(libroItem).toBeVisible();

    page.once('dialog', (dialog) => dialog.accept());
    await libroItem.getByRole('button', { name: 'Eliminar' }).click();

    // Debe mostrar el mensaje 409 del backend
    await expect(page.getByText(/No se puede eliminar el libro porque está referenciado/i)).toBeVisible();

    // Criterio RE-03: la lista y los controles deben seguir visibles para recuperarse sin recargar
    await expect(page.getByRole('heading', { name: 'Lista de Libros' })).toBeVisible({ timeout: 2500 });
  });

  test('PS-07 | Doble clic rápido en Guardar de FormularioPrestamo debe evitar duplicación en BD (DEF-29 / TF-07)', async ({ page, request }) => {
    const ts = Date.now();
    const autor = await (await request.post(`${API_BASE}/autores`, {
      data: { nombre: `Autor DobleClic ${ts}`, fechaNacimiento: '1945-01-01', biografia: 'Bio', generosEscritos: 'Cuento' },
    })).json();
    const editorial = await (await request.post(`${API_BASE}/editoriales`, {
      data: { name: `Editorial DobleClic ${ts}`, country: 'México' },
    })).json();
    const libroTitulo = `Libro DobleClic ${ts}`;
    const libro = await (await request.post(`${API_BASE}/libros`, {
      data: { titulo: libroTitulo, anioPublicacion: 2022, autorId: autor.id, editorialId: editorial.id },
    })).json();

    let postCount = 0;
    await page.route('**/api/v1/prestamos', async (route) => {
      if (route.request().method() === 'POST') {
        postCount += 1;
        await new Promise((r) => setTimeout(r, 350));
      }
      await route.continue();
    });

    await loginAsBibliotecario(page);
    await page.getByRole('link', { name: 'Préstamos' }).click();
    await page.getByRole('button', { name: 'Registrar Nuevo Préstamo' }).click();
    await page.selectOption('#libroId', { label: libroTitulo });
    await page.selectOption('#usuarioId', { label: 'Ana' });
    await page.fill('#fechaFinEsperada', '2026-12-28');

    const btnGuardar = page.getByRole('button', { name: 'Guardar' });
    await btnGuardar.click();
    const disabledAfterFirstClick = await btnGuardar.isDisabled();
    await btnGuardar.click({ force: true });

    await page.waitForTimeout(1000);

    const prestamosActuales = await (await request.get(`${API_BASE}/prestamos`)).json();
    const prestamosDeEsteLibro = prestamosActuales.filter((p) => p.libro && p.libro.id === libro.id);

    expect(disabledAfterFirstClick, 'El botón Guardar debía deshabilitarse tras el primer clic (TF-07 / DEF-29)').toBe(true);
    expect(postCount, `Se enviaron ${postCount} peticiones POST /api/v1/prestamos en lugar de 1`).toBe(1);
    expect(prestamosDeEsteLibro.length, `Se persistieron ${prestamosDeEsteLibro.length} préstamos duplicados para el libro ${libro.id}`).toBe(1);
  });

  test('PS-08 | Error de red en /autores dentro de FormularioLibro debe permitir carga parcial y botón Reintentar (DEF-19 / DI-01 / RE-03)', async ({ page }) => {
    await loginAsBibliotecario(page);
    await page.getByRole('link', { name: 'Libros' }).click();

    await page.route('**/api/v1/autores', (route) => route.abort('failed'));

    await page.getByRole('button', { name: 'Crear Nuevo Libro' }).click();
    await expect(page.getByText('No se pudieron cargar los datos para los formularios.')).toBeVisible();

    const editorialOptions = await page.locator('#editorialId option').count();
    const retryButtonCount = await page.getByRole('button', { name: /reintentar/i }).count();

    expect(editorialOptions, 'La falla de /autores abortó la carga de /editoriales (carga secuencial sin allSettled)').toBeGreaterThan(1);
    expect(retryButtonCount, 'FormularioLibro no ofrece botón de Reintentar tras fallo de red (RE-03)').toBeGreaterThan(0);
  });

  test('PS-09 | Contrato de error HTTP 409 en FormularioUsuario al crear correo duplicado debe mostrar mensaje exacto del servidor (DEF-27 / TF-06)', async ({ page }) => {
    await loginAsBibliotecario(page);
    await page.getByRole('link', { name: 'Usuarios' }).click();
    await page.getByRole('button', { name: 'Crear Nuevo Usuario' }).click();

    await page.fill('#nombreCompleto', 'Ana Duplicada E2E');
    await page.fill('#email', 'ana@kalamo.org');
    await page.fill('#password', 'Clave1234');
    await page.fill('#fechaNacimiento', '1992-05-05');
    await page.selectOption('#rol', 'USUARIO');
    await page.getByRole('button', { name: 'Guardar' }).click();

    await expect(
      page.getByText('El correo ya está registrado'),
      'FormularioUsuario lee err.response.data.message pero el backend envía "mensaje" (DEF-27 / TF-06)'
    ).toBeVisible({ timeout: 3000 });
  });

  test('PS-10 | Error HTTP 500 al eliminar usuario con préstamos activos en ListaUsuarios no debe destruir la vista (DEF-25 / RE-03)', async ({ page, request }) => {
    const ts = Date.now();
    const emailDeudor = `deudor.e2e.${ts}@kalamo.test`;
    await request.post(`${API_BASE}/usuarios`, {
      data: {
        nombreCompleto: `Deudor E2E ${ts}`,
        email: emailDeudor,
        password: 'Password123',
        rol: 'USUARIO',
        fechaNacimiento: '1994-03-10',
      },
    });
    const usuarios = await (await request.get(`${API_BASE}/usuarios`)).json();
    const deudor = usuarios.find((u) => u.email === emailDeudor);

    const autor = await (await request.post(`${API_BASE}/autores`, {
      data: { nombre: `Autor 500 E2E ${ts}`, fechaNacimiento: '1935-01-01', biografia: 'Bio', generosEscritos: 'Poesía' },
    })).json();
    const editorial = await (await request.post(`${API_BASE}/editoriales`, {
      data: { name: `Editorial 500 E2E ${ts}`, country: 'Perú' },
    })).json();
    const libro = await (await request.post(`${API_BASE}/libros`, {
      data: { titulo: `Libro 500 E2E ${ts}`, anioPublicacion: 2018, autorId: autor.id, editorialId: editorial.id },
    })).json();
    await request.post(`${API_BASE}/prestamos`, {
      data: { libroId: libro.id, usuarioId: deudor.id, fechaInicio: '2026-12-06', fechaFinEsperada: '2026-12-20' },
    });

    await loginAsBibliotecario(page);
    await page.getByRole('link', { name: 'Usuarios' }).click();

    const userItem = page.locator('li', { hasText: emailDeudor });
    await expect(userItem).toBeVisible();

    const [deleteResponse] = await Promise.all([
      page.waitForResponse((res) => res.url().includes(`/api/v1/usuarios/${deudor.id}`) && res.request().method() === 'DELETE'),
      (async () => {
        page.once('dialog', (dialog) => dialog.accept());
        await userItem.getByRole('button', { name: 'Eliminar' }).click();
      })(),
    ]);

    expect(deleteResponse.status(), `Backend debía responder 409 Conflict y respondió ${deleteResponse.status()} (DEF-25)`).toBe(409);
    await expect(page.getByRole('heading', { name: 'Lista de Usuarios' }), 'ListaUsuarios destruyó toda la vista tras error (RE-03)').toBeVisible({ timeout: 2500 });
  });
});
