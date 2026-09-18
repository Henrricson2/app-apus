"""Rutas HTTP del módulo de autenticación: sesión, usuarios y roles."""
from .. import config
from ..errors import AuthenticationError
from ..web import Response
from . import service
from .guards import require_auth, require_permission


def _session_cookie(token, max_age):
    cookie = f'{config.SESSION_COOKIE}={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age={max_age}'
    return ('Set-Cookie', cookie + ('; Secure' if config.COOKIE_SECURE else ''))


def login(request):
    data = request.json()
    result = service.authenticate(data.get('email', ''), data.get('password', ''), request.client_ip)
    if not result:
        raise AuthenticationError('Correo o contraseña incorrectos.')
    token, actor = result
    return Response(200, actor, [_session_cookie(token, config.SESSION_DAYS * 86400)])


def logout(request):
    service.logout(request.token)
    return Response(200, {'ok': True}, [_session_cookie('', 0)])


def me(request):
    return Response(200, require_auth(request))


def change_password(request):
    actor = require_auth(request)
    data = request.json()
    service.change_own_password(actor, data.get('currentPassword', ''), data.get('newPassword', ''), request.token)
    return Response(200, {'ok': True})


def list_users(request):
    require_permission(request, 'users:manage')
    return Response(200, service.list_users())


def get_user(request):
    require_permission(request, 'users:manage')
    return Response(200, service.get_user(request.params['id']))


def create_user(request):
    require_permission(request, 'users:manage')
    data = request.json()
    user = service.create_user(data.get('name'), data.get('email'), data.get('password'), data.get('role'), data.get('active', True))
    return Response(201, user)


def update_user(request):
    actor = require_permission(request, 'users:manage')
    user = service.update_user(request.params['id'], request.json(), acting_user_id=actor['id'])
    return Response(200, user)


def list_roles(request):
    require_permission(request, 'users:manage')
    return Response(200, service.list_roles())


def list_permissions(request):
    require_permission(request, 'users:manage')
    return Response(200, service.list_permissions())


def register(router):
    router.add('POST', '/api/auth/login', login)
    router.add('POST', '/api/auth/logout', logout)
    router.add('GET', '/api/auth/me', me)
    router.add('POST', '/api/auth/change-password', change_password)
    router.add('GET', '/api/users', list_users)
    router.add('POST', '/api/users', create_user)
    router.add('GET', '/api/users/<id>', get_user)
    router.add('PATCH', '/api/users/<id>', update_user)
    router.add('GET', '/api/roles', list_roles)
    router.add('GET', '/api/permissions', list_permissions)
