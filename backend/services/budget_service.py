"""Presupuestos: lectura filtrada por propietario y reglas de autorización.

Toda consulta de presupuestos pasa por este módulo, de modo que la restricción
"un usuario solo ve sus presupuestos" vive en el backend y en el SQL, no en la interfaz.
"""
from ..auth.permissions import can
from ..errors import ForbiddenError, NotFoundError

BUDGET_FIELDS = ('id', 'code', 'name', 'type', 'location', 'date', 'status', 'admin', 'contingency', 'profit', 'tax')


def authorize(actor, owner_id, action):
    """Permite `action` (read/update/delete) sobre un presupuesto cuyo propietario es `owner_id`."""
    if can(actor, f'budgets:{action}:any'):
        return
    if can(actor, f'budgets:{action}:own') and owner_id is not None and owner_id == actor['id']:
        return
    raise ForbiddenError('No tienes acceso a este presupuesto.')


def _visibility(actor):
    """(cláusula WHERE, parámetros) con los presupuestos que el usuario puede leer; None si ninguno."""
    if can(actor, 'budgets:read:any'):
        return '', ()
    if can(actor, 'budgets:read:own'):
        return ' WHERE b.created_by = ?', (actor['id'],)
    return None


def _serialize(connection, row):
    budget = {key: row[key] for key in BUDGET_FIELDS}
    budget['lines'] = [dict(line) for line in connection.execute(
        'SELECT activity_kind AS kind, activity_id AS activityId, quantity AS qty FROM budget_items WHERE budget_id = ? ORDER BY id',
        (row['id'],))]
    budget.update(ownerId=row['created_by'], ownerName=row['owner_name'], createdAt=row['created_at'], updatedAt=row['updated_at'])
    return budget


_SELECT = 'SELECT b.*, u.name AS owner_name FROM budgets b LEFT JOIN users u ON u.id = b.created_by'


def list_budgets(connection, actor):
    visibility = _visibility(actor)
    if visibility is None:
        return []
    where, params = visibility
    return [_serialize(connection, row) for row in connection.execute(f'{_SELECT}{where} ORDER BY b.code', params)]


def get_budget(connection, actor, budget_id):
    row = connection.execute(f'{_SELECT} WHERE b.id = ?', (budget_id,)).fetchone()
    if not row:
        raise NotFoundError('Presupuesto no encontrado.')
    authorize(actor, row['created_by'], 'read')
    return _serialize(connection, row)
