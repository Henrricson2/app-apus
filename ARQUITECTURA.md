# Arquitectura del proyecto

## Datos

Todos los datos operativos están fuera del código fuente:

```text
data/
├── app.db       # Base SQLite operativa
├── imports/     # Archivos para importar
├── exports/     # Archivos generados para entregar
└── backups/     # Copias históricas antes de migraciones
```

## Backend

```text
server.py                         # HTTP: rutas /api/*, archivos estáticos protegidos, cookies
backend/
├── config.py                     # Rutas, sesión y límites de seguridad
├── errors.py                     # Errores de dominio (400/401/403/404/409/429)
├── web.py                        # Request, Response y Router (independientes de http.server)
├── api.py                        # Ensambla el router con las rutas de cada módulo
├── catalogs.py                   # Tipos y tablas de recursos
├── database.py                   # Conexión, esquema, migraciones y respaldo previo
├── auth/                         # Módulo de autenticación y autorización (independiente)
│   ├── permissions.py            #   Catálogo de permisos y roles por defecto; can()
│   ├── models.py                 #   SQL: roles, permisos, usuarios y sesiones
│   ├── service.py                #   Hash PBKDF2, login/logout, usuarios, límite de intentos
│   ├── guards.py                 #   require_auth / require_permission para cualquier módulo
│   ├── routes.py                 #   /api/auth/*, /api/users, /api/roles, /api/permissions
│   └── bootstrap.py              #   Creación del primer administrador por consola
└── services/
    ├── routes.py                 # /api/state, /api/resources, /api/budgets
    ├── resource_service.py       # Búsqueda de materiales, mano de obra, equipos y transporte
    ├── budget_service.py         # Presupuestos: filtro por propietario y autorización
    └── state_service.py          # Lectura filtrada y guardado autorizado de APU/presupuestos/catálogos
```

Equivale a la estructura modular pedida (`auth/`, `materiales/`, `apu/`, `presupuesto/`, ...):
en este proyecto `app/` es la interfaz, por eso el módulo de autenticación vive en
`backend/auth/`. Los demás módulos solo importan `backend.auth.guards` y
`backend.auth.permissions.can`; no duplican lógica de autenticación.

### Autenticación y autorización

```text
Login (correo + contraseña) ─► PBKDF2-SHA256 (310 000 iteraciones, sal aleatoria)
        │                              │
        ▼                              ▼
 cookie HttpOnly / SameSite=Lax   sesión en user_sessions (solo se guarda el hash del token)
        │
        ▼  en CADA petición
 current_user(token) ─► usuario ACTIVO + rol + permisos vigentes (leídos de la base)
        │
        ▼
 ¿está autenticado? ─► ¿su rol tiene el permiso? ─► ¿el recurso le pertenece? ─► permitir / 401 / 403
```

- **Sin registro público:** no existe ninguna ruta de alta que no exija `users:manage`.
- **Permisos, no roles:** las rutas piden permisos (`catalog:price:write`, `budgets:read:own`, ...).
  Los roles y sus permisos están en las tablas `roles`, `permissions` y `role_permissions`.
- **Agregar un rol o permiso sin tocar la aplicación:** un rol nuevo es un `INSERT` en `roles`
  y sus filas en `role_permissions`; la interfaz arma el menú con la lista `permissions` que
  devuelve `/api/auth/me`. Un permiso nuevo se declara en `backend/auth/permissions.py`, se
  asigna una sola vez a los roles indicados al reiniciar y no pisa ajustes hechos después.
  El rol `admin` conserva siempre todos los permisos (no se puede quedar sin acceso).
- **Presupuestos por propietario:** `budgets.created_by` guarda quién lo creó. Toda lectura
  pasa por `budget_service` (`WHERE created_by = ?` si el rol solo tiene `budgets:read:own`) y
  toda escritura verifica el propietario en la base de datos, no en lo que envía el cliente.
- **Rutas protegidas:** `index.html`, `app.js` y demás archivos de la interfaz exigen sesión
  (sin sesión, `/` redirige a `/login.html`); solo el login y sus recursos son públicos.
- Otras defensas: bloqueo temporal tras intentos fallidos, mensaje único para correo/contraseña
  incorrectos, comprobación de `Origin` en peticiones que modifican datos, sesiones revocadas al
  desactivar un usuario o cambiar su contraseña, y no se puede dejar el sistema sin administrador.

### API

- `POST /api/auth/login`, `POST /api/auth/logout`, `GET /api/auth/me`, `POST /api/auth/change-password`
- `GET|POST /api/users`, `GET|PATCH /api/users/<id>`, `GET /api/roles`, `GET /api/permissions` (solo `users:manage`)
- `GET /api/state`: devuelve solo lo que el rol puede ver (catálogos, APU y sus presupuestos o todos).
- `PUT /api/state` con `{"base": ..., "state": ...}`: el servidor calcula qué cambió el usuario,
  autoriza **cada cambio** y lo aplica en una transacción. Si algo no está permitido se
  rechaza todo (403). Por ser un diferencial, dos usuarios con roles distintos editando a la vez
  no se sobrescriben (p. ej. precios actualizados mientras alguien arma un presupuesto).
- `GET /api/budgets` y `GET /api/budgets/<id>`: 403 si el presupuesto es de otro usuario.
- `GET /api/resources`: búsqueda en catálogos (`catalog:read`).

## Dependencias de dominio

```text
Materiales ─┐
Mano de obra├─> APU ─> Presupuesto ─> Resumen
Equipos ────┤
Transporte ─┘
```

Los cálculos de APU y presupuesto se concentran en la capa de dominio del cliente y consumen el estado recibido de SQLite. Los catálogos no contienen listas duplicadas: sus búsquedas usan `/api/resources`.

## Interfaz

La interfaz se mantiene en `app/`. Sus utilidades compartidas están en `app/core/`, los cálculos de presupuesto en `app/domain/` y los renderizadores de vistas en `app/ui/`. El adaptador actual `app/app.js` conserva compatibilidad con las pantallas existentes durante la transición; las nuevas funcionalidades deben extraerse por módulo, sin duplicar reglas de negocio.
