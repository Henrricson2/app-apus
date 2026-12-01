# Presupuesto Henrricson

Aplicación web (PWA) para elaborar presupuestos y Análisis de Precios Unitarios (APU)
de subestaciones y líneas eléctricas de alta, media y baja tensión. Administra
catálogos únicos de materiales, mano de obra, equipos y transporte; construye
actividades/APU enlazadas a esos catálogos; y genera presupuestos con AIU e IVA,
exportables a Excel (.xlsx) con hojas de APU, resumen y las tablas MATERIALES, MANO DE OBRA, EQUIPOS y TRANSPORTE
(solo los recursos usados en el presupuesto, con su cantidad total real y su valor).

La interfaz web vive en [`app/`](app/) y consulta una API local SQLite. Los datos
operativos están separados del código en [`data/app.db`](data/app.db).

El acceso está protegido con **login (correo + contraseña) y tres roles**: Administrador,
Usuario de presupuestos y Usuario de precios. No existe registro público: solo el
Administrador crea usuarios (**Administración → Usuarios**).

## Ejecutar en local

En Windows, doble clic en `INICIAR_PRESUPUESTO_HENRRICSON.ps1`, o desde una terminal
en esta carpeta:

```bash
python server.py
```

Luego abrir http://127.0.0.1:8765/

### Primer uso: crear el administrador

Si la base aún no tiene ningún administrador, `server.py` lo pide por consola al
iniciar (nombre, correo y contraseña de mínimo 10 caracteres). También se puede hacer
manualmente:

```bash
python -m backend.auth.bootstrap
```

Los presupuestos que ya existían antes del sistema de usuarios pasan a nombre de ese
administrador. Antes de migrar una base existente se guarda una copia en `data/backups/`.

## Roles y permisos

| Funcionalidad | Administrador | Usuario de presupuestos | Usuario de precios |
| --- | :---: | :---: | :---: |
| Iniciar / cerrar sesión, cambiar su contraseña | ✓ | ✓ | ✓ |
| Crear, editar, activar/desactivar usuarios y asignar roles | ✓ | ✗ | ✗ |
| Ver todos los presupuestos | ✓ | ✗ (solo los suyos) | ✗ |
| Crear presupuestos | ✓ | ✓ | ✗ |
| Editar presupuestos | ✓ (todos) | ✓ (solo los suyos) | ✗ |
| Eliminar presupuestos | ✓ | ✗ | ✗ |
| Crear y editar APU | ✓ | ✓ | ✗ |
| Consultar y buscar materiales, mano de obra, equipos y transporte | ✓ | ✓ | ✓ |
| Crear/editar/inactivar registros de catálogo | ✓ | ✗ | ✗ |
| Actualizar precios y tarifas de los catálogos | ✓ | ✗ | ✓ |
| Consultar el Resumen | ✓ (todos) | ✓ (de sus presupuestos) | ✗ |

Los permisos se validan **en el backend** en cada petición (ver
[`ARQUITECTURA.md`](ARQUITECTURA.md)); ocultar botones en la interfaz es solo una ayuda visual.

## Carga masiva de catálogos por Excel

En **Materiales** (y en Mano de obra, Equipos y Transporte):

1. **Descargar Excel** baja el catálogo actual (ordenado por código) con todas sus columnas
   (Codigo, Nombre, Categoria, Unidad, Especificacion, Marca, Precio, Proveedor, Region, Estado).
2. Edita precios o agrega filas nuevas en Excel y guarda como `.xlsx` (o `.csv`).
3. **Importar Excel** muestra una vista previa (nuevos, actualizados, sin cambios y errores)
   antes de aplicar.

Reglas: el **código** es la llave (si existe se actualiza, si no se crea); un código repetido
dentro del archivo o ya existente en otro registro se rechaza sin distinguir mayúsculas; las
celdas vacías no borran datos. En **Actualizar precios** se puede subir el libro con las cuatro
hojas para actualizar solo precios (también lo puede hacer el Usuario de precios). También se
acepta el archivo de **Exportar a Excel** y listas de proveedor con encabezados como
"Código", "Descripción" y "Precio unitario".

## Pruebas

```bash
python -m unittest discover -s tests -v
```

Usan una base temporal (nunca tocan `data/app.db`) y cubren login, hash de contraseñas,
creación de usuarios solo por el administrador, la matriz de permisos, el aislamiento de
presupuestos por usuario, la protección de rutas y la migración de bases existentes.

## Seguridad y despliegue

- **`data/app.db` contiene los hashes de contraseñas.** No la subas a GitHub: está en
  `.gitignore`, pero si ya estaba versionada ejecuta una vez
  `git rm --cached data/app.db` (y `git rm --cached -r data/backups` si aplica).
- Si sirves la aplicación por HTTPS, define `APUS_COOKIE_SECURE=1` para marcar la cookie
  de sesión como `Secure`. `APUS_DATA_DIR` permite usar otra carpeta de datos.
- El servidor escucha solo en `127.0.0.1`. Tras 5 intentos fallidos de login se bloquea
  temporalmente ese correo desde esa IP.
## Publicación en GitHub Pages (versión de demostración)

GitHub Pages solo sirve archivos estáticos: no ejecuta `server.py` ni la base SQLite.
Por eso, cuando la app se abre desde `*.github.io` (o con `?demo` en la URL) entra en
**modo demostración**: no pide login, se entra como administrador de demo y los datos de
ejemplo se guardan solo en el navegador de quien la abre. Sirve para ver la interfaz y
probar funciones (catálogos, carga/descarga Excel, APU, presupuestos), no para trabajar
con datos reales. "Cerrar sesión" en la demo restablece los datos de ejemplo.

El flujo [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml)
publica la carpeta `app/` con cada `push` a `main` (o manualmente desde **Actions**).

Para activarlo una sola vez: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
El sitio queda en `https://<usuario>.github.io/<repositorio>/`.

## Estructura

- `app/` — interfaz web (`login.html`, `index.html`, `users-admin.js`, ...).
- `backend/` — configuración, conexión SQLite, autenticación (`backend/auth/`) y servicios.
- `tests/` — pruebas automatizadas.
- `data/` — base SQLite, importaciones, exportaciones y respaldos.
- `build_expediente.py` — genera el PDF del expediente técnico en `data/exports/`.
