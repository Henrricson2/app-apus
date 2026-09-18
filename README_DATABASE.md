# Base de datos SQLite

## Inicio

Ejecuta `INICIAR_PRESUPUESTO_HENRRICSON.ps1`. El lanzador inicia `server.py`, crea `data/app.db` si no existe y sirve la aplicación en `http://127.0.0.1:8765/`. Si no hay ningún administrador, la consola lo solicita (o ejecuta `python -m backend.auth.bootstrap`).

## Componentes

- `server.py`: adaptador HTTP; no contiene lógica de negocio.
- `backend/database.py`: conexión, inicialización y migraciones SQLite.
- `backend/auth/`: usuarios, roles, permisos, sesiones y login.
- `backend/services/`: servicios de estado, presupuestos y búsqueda de recursos.
- `database_schema.sql`: tablas, claves foráneas, restricciones e índices.
- `data/app.db`: archivo persistente operativo.
- `data/imports`, `data/exports`, `data/backups`: archivos de entrada, salida y respaldo separados del código.
- `MODELO_ER.md`: modelo entidad-relación y reglas de negocio.

## API

Todas las rutas (salvo `POST /api/auth/login`) exigen sesión. Detalle completo en `ARQUITECTURA.md`.

- `GET /api/state`: recursos, actividades y presupuestos **permitidos para el rol** (los presupuestos, filtrados por propietario).
- `PUT /api/state`: recibe `{"base", "state"}`; calcula los cambios, autoriza cada uno según el rol y los aplica en una transacción.
- `/api/auth/*`, `/api/users`, `/api/roles`, `/api/permissions`, `/api/budgets`, `/api/resources`.

Al iniciar, si la base es anterior al sistema de usuarios se guarda una copia en `data/backups/app.pre-usuarios-*.db` antes de migrarla.

La aplicación migra automáticamente el respaldo antiguo de `localStorage` solo cuando la base SQLite está vacía. Después de esa primera migración, el almacenamiento operativo es exclusivamente el archivo `.db`.
