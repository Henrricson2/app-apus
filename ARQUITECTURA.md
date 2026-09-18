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
server.py                         # HTTP: solo rutas y respuestas JSON
backend/
├── config.py                     # Rutas de aplicación y datos
├── catalogs.py                   # Tipos y tablas de recursos
├── database.py                   # Conexión, esquema y migraciones
└── services/
    ├── resource_service.py       # Búsqueda de materiales, mano de obra, equipos y transporte
    └── state_service.py          # Persistencia de APU y presupuestos
```

Las rutas públicas se conservan para no romper la interfaz:

- `GET /api/state`: consulta el estado consolidado.
- `PUT /api/state`: persiste cambios de forma transaccional.
- `GET /api/resources`: consulta el catálogo solicitado, sin duplicar datos en el navegador.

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
