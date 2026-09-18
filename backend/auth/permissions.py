ROLE_PERMISSIONS = {
    'admin': {'users:manage', 'budgets:read:any', 'budgets:write:any', 'apu:write', 'catalog:read', 'catalog:price:write', 'summary:read:any'},
    'budget': {'budgets:read:own', 'budgets:write:own', 'apu:write', 'catalog:read', 'summary:read:own'},
    'prices': {'catalog:read', 'catalog:price:write'},
}


def can(actor, permission):
    return actor and permission in ROLE_PERMISSIONS.get(actor['role'], set())
