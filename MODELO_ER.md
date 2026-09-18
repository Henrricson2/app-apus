# Modelo entidad-relacion

La aplicación utiliza `presupuesto_henrricson.db` como fuente persistente. El navegador solo presenta y edita datos a través de la API SQLite del servidor Python.

```mermaid
erDiagram
    RESOURCE_TYPES ||--o{ UNITS : clasifica
    UNITS ||--o{ RESOURCES : mide
    RESOURCE_TYPES ||--o{ RESOURCES : clasifica
    ACTIVITIES ||--o{ APU_ITEMS : contiene
    RESOURCES ||--o{ APU_ITEMS : compone
    BUDGETS ||--o{ BUDGET_ITEMS : contiene
    ACTIVITIES ||--o{ BUDGET_ITEMS : presupuestada

    RESOURCE_TYPES {
        string code PK
        string label
    }
    UNITS {
        integer id PK
        string resource_type FK
        string code
        string label
    }
    RESOURCES {
        string id PK
        string resource_type FK
        string code UK
        string name
        string category
        integer unit_id FK
        real price
        real rate
        string status
        string updated
    }
    ACTIVITIES {
        string id PK
        string code UK
        string name
        string category
        string unit
        string family
        integer version
        string status
        string updated
    }
    APU_ITEMS {
        integer id PK
        string activity_id FK
        string resource_id FK
        real quantity
        real performance
    }
    BUDGETS {
        string id PK
        string code UK
        string name
        string type
        string location
        string date
        string status
        real admin
        real contingency
        real profit
        real tax
    }
    BUDGET_ITEMS {
        integer id PK
        string budget_id FK
        string activity_id FK
        string activity_kind
        real quantity
    }
```

## Reglas de negocio

- `resources.resource_type` solo acepta `materials`, `labor`, `equipment` o `transport` mediante `resource_types`.
- Cada recurso pertenece a una unidad válida de su propia categoría.
- Un APU se almacena como `activities` y sus componentes como `apu_items`.
- Materiales guardan `performance = NULL`.
- Mano de obra, equipos y transporte guardan rendimiento positivo; si no se especifica, se normaliza a `1`.
- El costo de materiales es `quantity * valor`.
- El costo de mano de obra, equipos y transporte es `(quantity * valor) / performance`.
- `ON DELETE CASCADE` elimina los ítems del APU al eliminar una actividad y los ítems del presupuesto al eliminar un presupuesto.
- Los códigos de recursos, actividades y presupuestos son únicos.
- Hay índices para búsquedas por categoría, nombre, código, APU y presupuesto.

## Flujo

`Interfaz web -> server.py -> SQLite -> presupuesto_henrricson.db`

La ruta `PUT /api/state` realiza una actualización transaccional de los datos relacionados. La ruta `GET /api/state` reconstruye la estructura que consume la interfaz desde las tablas normalizadas.
