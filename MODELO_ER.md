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
    ROLES ||--o{ USERS : "tiene"
    ROLES ||--o{ ROLE_PERMISSIONS : "concede"
    PERMISSIONS ||--o{ ROLE_PERMISSIONS : "se asigna"
    USERS ||--o{ USER_SESSIONS : "abre"
    USERS ||--o{ BUDGETS : "crea (created_by)"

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
        string created_by FK
        string created_at
        string updated_at
        string updated_by FK
    }
    ROLES {
        integer id PK
        string code UK
        string name UK
    }
    PERMISSIONS {
        integer id PK
        string code UK
        string description
    }
    ROLE_PERMISSIONS {
        integer role_id PK
        integer permission_id PK
    }
    USERS {
        string id PK
        string name
        string email UK
        string password_hash
        integer role_id FK
        integer active
        string created_at
        string updated_at
    }
    USER_SESSIONS {
        string token_hash PK
        string user_id FK
        string expires_at
        string created_at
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
| `budgets` (Presupuestos) | `id` PK, `code` único, `name`, `type`, `location`, `date`, `status`, `admin`, `contingency`, `profit`, `tax`, `created_by` FK → `users`, `created_at`, `updated_at`, `updated_by` FK → `users` |
| `roles` (Roles) | `id` PK, `code` único (`admin`, `budget`, `prices`, ...), `name` único |
| `permissions` (Permisos) | `id` PK, `code` único (p. ej. `catalog:price:write`), `description` |
| `role_permissions` (Permisos por rol) | `role_id` FK, `permission_id` FK (clave compuesta) |
| `users` (Usuarios) | `id` PK, `name`, `email` único (sin distinguir mayúsculas), `password_hash` (PBKDF2), `role_id` FK, `active`, `created_at`, `updated_at` |
| `user_sessions` (Sesiones) | `token_hash` PK (SHA-256 del token), `user_id` FK, `expires_at`, `created_at` |
| `budget_items` (Actividades del presupuesto) | `id` PK, `budget_id` FK, `activity_id` FK, `activity_kind`, `quantity` |

## Reglas y relaciones

- Una actividad contiene cero o muchos registros en `apu_items`.
- Cada ítem APU usa un único recurso identificado por el par `resource_type` + `resource_id`. `resource_type` acepta `materials`, `labor`, `equipment` o `transport`; el servidor verifica que el ID exista en la tabla correspondiente.
- Materiales no usan rendimiento (`performance = NULL`). Para mano de obra, equipos y transporte, el rendimiento es positivo y, si no se informa, se guarda como `1`.
- Un presupuesto contiene cero o muchos `budget_items`; cada uno apunta a una actividad.
- Al eliminar una actividad se eliminan sus componentes APU. Al eliminar un presupuesto se eliminan sus ítems de presupuesto.
- **ROL 1 ─── N USUARIOS 1 ─── N PRESUPUESTOS.** Cada presupuesto queda asociado al usuario que lo creó
  (`created_by`); el propietario no cambia al editar (se registra quién editó en `updated_by`).
- Un usuario sin el permiso `budgets:read:any` solo puede leer y modificar presupuestos con `created_by` = su id.
  Los presupuestos anteriores a los usuarios (`created_by` nulo) pasan al primer administrador.
- El correo es único sin distinguir mayúsculas. Los usuarios no se eliminan: se desactivan (`active = 0`),
  lo que cierra sus sesiones.
- Roles y permisos son datos: crear un rol nuevo es insertar en `roles` y `role_permissions`.
- `code` es único dentro de cada catálogo y en las tablas de actividades y presupuestos.
- `extra_json` conserva atributos adicionales del cliente sin alterar el diseño principal.

## Flujo

`Interfaz web -> server.py -> backend/api (sesión y permisos) -> backend/services -> SQLite -> data/app.db`

Al iniciar, el servidor migra automáticamente el catálogo anterior `resources` hacia las cuatro nuevas tablas y conserva los APU y presupuestos existentes.
