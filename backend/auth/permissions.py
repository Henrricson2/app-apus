"""Catálogo de permisos y asignación por defecto a los roles.

El código de las rutas pregunta por *permisos* (p. ej. "catalog:price:write"),
nunca por nombres de rol. Los roles y sus permisos se guardan en la base de datos
(tablas roles, permissions y role_permissions), de modo que crear un rol nuevo o
darle otro permiso a un rol existente es un cambio de datos, no de código.

Convención de nombres: <recurso>:<acción>[:<alcance>]
  alcance "any" = sobre cualquier registro; "own" = solo sobre registros propios.
"""

PERMISSIONS = {
    'users:manage': 'Crear, editar, activar/desactivar usuarios y asignar roles',
    'budgets:read:any': 'Consultar los presupuestos de todos los usuarios',
    'budgets:read:own': 'Consultar los presupuestos propios',
    'budgets:create': 'Crear presupuestos',
    'budgets:update:any': 'Editar presupuestos de cualquier usuario',
    'budgets:update:own': 'Editar los presupuestos propios',
    'budgets:delete:any': 'Eliminar presupuestos de cualquier usuario',
    'budgets:delete:own': 'Eliminar los presupuestos propios',
    'apu:read': 'Consultar APU (subestaciones y líneas)',
    'apu:write': 'Crear y editar APU',
    'catalog:read': 'Consultar y buscar materiales, mano de obra, equipos y transporte',
    'catalog:write': 'Crear, editar e inactivar registros de los catálogos',
    'catalog:price:write': 'Actualizar precios y tarifas de los catálogos',
    'summary:read:any': 'Consultar el resumen de todos los presupuestos',
    'summary:read:own': 'Consultar el resumen de los presupuestos propios',
}

DEFAULT_ROLES = {
    'admin': {
        'name': 'Administrador',
        'permissions': set(PERMISSIONS),
    },
    'budget': {
        'name': 'Usuario de presupuestos',
        'permissions': {
            'budgets:read:own', 'budgets:create', 'budgets:update:own',
            'apu:read', 'apu:write', 'catalog:read', 'summary:read:own',
        },
    },
    'prices': {
        'name': 'Usuario de precios',
        'permissions': {'catalog:read', 'catalog:price:write'},
    },
}

ADMIN_ROLE = 'admin'


def can(actor, permission):
    """¿El usuario autenticado tiene el permiso? `actor` es el dict de current_user()."""
    return bool(actor) and permission in actor.get('permissions', ())


def can_any(actor, *permissions):
    return any(can(actor, permission) for permission in permissions)
