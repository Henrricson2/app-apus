# Modelo entidad-relación

La aplicación almacena la información en `data/app.db` (SQLite). Los recursos se separan en cuatro tablas, tal como se solicitó: materiales, mano de obra, equipos/herramientas y transporte.

```mermaid
erDiagram
    ACTIVITIES ||--o{ APU_ITEMS : contiene
    MATERIALS ||--o{ APU_ITEMS : "se usa como material"
    LABOR ||--o{ APU_ITEMS : "se usa como mano de obra"
    EQUIPMENT_TOOLS ||--o{ APU_ITEMS : "se usa como equipo"
    TRANSPORT ||--o{ APU_ITEMS : "se usa como transporte"
    BUDGETS ||--o{ BUDGET_ITEMS : contiene
    ACTIVITIES ||--o{ BUDGET_ITEMS : presupuestada

    MATERIALS {
        string id PK
        string code UK
        string name
        string category
        string unit
        string technical_specification
        string brand
        real price
        string supplier
        string region
        string status
        string updated
        string extra_json
    }
    LABOR {
        string id PK
        string code UK
        string name
        string category
        string unit
        real price
        string status
        string updated
        string extra_json
    }
    EQUIPMENT_TOOLS {
        string id PK
        string code UK
        string name
        string category
        string unit
        real price
        string status
        string updated
        string extra_json
    }
    TRANSPORT {
        string id PK
        string code UK
        string name
        string category
        string unit
        real price
        string capacity
        string route
        string status
        string updated
        string extra_json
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
        string resource_type
        string resource_id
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

## Campos por tabla

| Tabla | Campos |
| --- | --- |
| `materials` (Materiales) | `id` PK, `code` único, `name`, `category`, `unit`, `technical_specification`, `brand`, `price`, `supplier`, `region`, `status`, `updated`, `extra_json` |
| `labor` (Mano de obra) | `id` PK, `code` único, `name`, `category`, `unit`, `price`, `status`, `updated`, `extra_json` |
| `equipment_tools` (Equipos y herramientas) | `id` PK, `code` único, `name`, `category`, `unit`, `price`, `status`, `updated`, `extra_json` |
| `transport` (Transporte) | `id` PK, `code` único, `name`, `category`, `unit`, `price`, `capacity`, `route`, `status`, `updated`, `extra_json` |
| `activities` (Actividades/APU) | `id` PK, `code` único, `name`, `category`, `unit`, `family`, `version`, `status`, `updated` |
| `apu_items` (Componentes de APU) | `id` PK, `activity_id` FK, `resource_type`, `resource_id`, `quantity`, `performance` |
| `budgets` (Presupuestos) | `id` PK, `code` único, `name`, `type`, `location`, `date`, `status`, `admin`, `contingency`, `profit`, `tax` |
| `budget_items` (Actividades del presupuesto) | `id` PK, `budget_id` FK, `activity_id` FK, `activity_kind`, `quantity` |

## Reglas y relaciones

- Una actividad contiene cero o muchos registros en `apu_items`.
- Cada ítem APU usa un único recurso identificado por el par `resource_type` + `resource_id`. `resource_type` acepta `materials`, `labor`, `equipment` o `transport`; el servidor verifica que el ID exista en la tabla correspondiente.
- Materiales no usan rendimiento (`performance = NULL`). Para mano de obra, equipos y transporte, el rendimiento es positivo y, si no se informa, se guarda como `1`.
- Un presupuesto contiene cero o muchos `budget_items`; cada uno apunta a una actividad.
- Al eliminar una actividad se eliminan sus componentes APU. Al eliminar un presupuesto se eliminan sus ítems de presupuesto.
- `code` es único dentro de cada catálogo y en las tablas de actividades y presupuestos.
- `extra_json` conserva atributos adicionales del cliente sin alterar el diseño principal.

## Flujo

`Interfaz web -> server.py -> backend/services -> SQLite -> data/app.db`

Al iniciar, el servidor migra automáticamente el catálogo anterior `resources` hacia las cuatro nuevas tablas y conserva los APU y presupuestos existentes.
