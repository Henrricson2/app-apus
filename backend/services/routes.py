"""Rutas HTTP de los servicios de dominio: estado, catálogos y presupuestos."""
from ..auth.guards import require_auth, require_permission
from ..catalogs import RESOURCE_TYPES
from ..database import connect
from ..errors import ValidationError
from ..web import Response
from . import budget_service, state_service
from .resource_service import search_resources


def get_state(request):
    return Response(200, state_service.read_state(require_auth(request)))


def put_state(request):
    actor = require_auth(request)
    data = request.json()
    if 'state' not in data:
        raise ValidationError('Se esperaba {"base": ..., "state": ...}.')
    return Response(200, state_service.save_state(actor, data.get('base'), data['state']))


def get_resources(request):
    require_permission(request, 'catalog:read')
    resource_type = request.query_value('type')
    if resource_type not in RESOURCE_TYPES:
        raise ValidationError('Tipo de recurso invalido.')
    return Response(200, search_resources(resource_type, request.query_value('q')))


def list_budgets(request):
    actor = require_auth(request)
    with connect() as connection:
        return Response(200, budget_service.list_budgets(connection, actor))


def get_budget(request):
    actor = require_auth(request)
    with connect() as connection:
        return Response(200, budget_service.get_budget(connection, actor, request.params['id']))


def get_budget_history(request):
    actor = require_auth(request)
    with connect() as connection:
        return Response(200, budget_service.get_history(connection, actor, request.params['id']))


def register(router):
    router.add('GET', '/api/state', get_state)
    router.add('PUT', '/api/state', put_state)
    router.add('GET', '/api/resources', get_resources)
    router.add('GET', '/api/budgets', list_budgets)
    router.add('GET', '/api/budgets/<id>', get_budget)
    router.add('GET', '/api/budgets/<id>/history', get_budget_history)
