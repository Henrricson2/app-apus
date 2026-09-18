# Base de datos SQLite

## Inicio

Ejecuta `INICIAR_PRESUPUESTO_HENRRICSON.ps1`. El lanzador inicia `server.py`, crea `data/app.db` si no existe y sirve la aplicación en `http://127.0.0.1:8765/`.

## Componentes

- `server.py`: adaptador HTTP; no contiene lógica de negocio.
- `backend/database.py`: conexión, inicialización y migraciones SQLite.
- `backend/services/`: servicios de estado y búsqueda de recursos.
- `database_schema.sql`: tablas, claves foráneas, restricciones e índices.
- `data/app.db`: archivo persistente operativo.
- `data/imports`, `data/exports`, `data/backups`: archivos de entrada, salida y respaldo separados del código.
- `MODELO_ER.md`: modelo entidad-relación y reglas de negocio.

## API

- `GET /api/state`: consulta recursos, actividades, composición APU y presupuestos desde SQLite.
- `PUT /api/state`: reemplazo transaccional del estado recibido y actualización de tablas relacionadas.

La aplicación migra automáticamente el respaldo antiguo de `localStorage` solo cuando la base SQLite está vacía. Después de esa primera migración, el almacenamiento operativo es exclusivamente el archivo `.db`.
