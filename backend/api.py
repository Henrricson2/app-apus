"""Ensambla la API: registra las rutas de cada módulo y resuelve el usuario de la sesión."""
from .auth import routes as auth_routes
from .auth.service import current_user
from .services import routes as service_routes
from .web import Router

router = Router(resolve_actor=current_user)
auth_routes.register(router)
service_routes.register(router)


def dispatch(request):
    return router.dispatch(request)
