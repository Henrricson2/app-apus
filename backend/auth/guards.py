"""Verificaciones de acceso reutilizables por cualquier módulo (sin duplicar lógica de auth).

Uso típico en un manejador de ruta:

    actor = require_permission(request, 'catalog:read')
"""
from ..errors import AuthenticationError, ForbiddenError
from .permissions import can, can_any


def require_auth(request):
    if not request.actor:
        raise AuthenticationError('Autenticación requerida.')
    return request.actor


def require_permission(request, permission):
    actor = require_auth(request)
    if not can(actor, permission):
        raise ForbiddenError('No tienes permiso para esta operación.')
    return actor


def require_any_permission(request, *permissions):
    actor = require_auth(request)
    if not can_any(actor, *permissions):
        raise ForbiddenError('No tienes permiso para esta operación.')
    return actor
