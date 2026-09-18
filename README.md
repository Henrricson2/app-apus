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
## Publicación en GitHub Pages

> **Importante:** con el sistema de login la aplicación necesita el servidor Python
> (`server.py`) para autenticar y consultar la base. GitHub Pages solo sirve archivos
> estáticos, así que la versión publicada mostraría el login sin poder iniciar sesión.
> Usa Pages únicamente si quieres publicar la pantalla estática, o desactiva el flujo.

El repositorio incluye un flujo de trabajo en
[`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml) que publica
automáticamente la carpeta `app/` en GitHub Pages con cada `push` a la rama `main`.

Para activarlo:

1. Sube el proyecto a un repositorio de GitHub (rama `main`).
2. En el repositorio: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. El sitio queda disponible en `https://<usuario>.github.io/<repositorio>/`.

## Estructura

- `app/` — interfaz web (`login.html`, `index.html`, `users-admin.js`, ...).
- `backend/` — configuración, conexión SQLite, autenticación (`backend/auth/`) y servicios.
- `tests/` — pruebas automatizadas.
- `data/` — base SQLite, importaciones, exportaciones y respaldos.
- `build_expediente.py` — genera el PDF del expediente técnico en `data/exports/`.
