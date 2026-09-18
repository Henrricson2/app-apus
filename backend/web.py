"""Piezas HTTP mínimas e independientes del servidor: Request, Response y Router.

Los manejadores de ruta reciben un Request y devuelven un Response; no conocen
http.server, por lo que pueden probarse sin abrir sockets.
"""
import json
import re
import sys
import traceback

from .errors import AppError, ValidationError


class Request:
    def __init__(self, method, path, query=None, headers=None, body=b'', client_ip='', token=None):
        self.method = method
        self.path = path
        self.query = query or {}
        self.headers = headers or {}
        self.body = body
        self.client_ip = client_ip
        self.token = token      # token de sesión (cookie), si lo hay
        self.actor = None       # usuario autenticado; lo asigna el despachador
        self.params = {}        # parámetros de la ruta, p. ej. {'id': '...'}

    def json(self):
        try:
            data = json.loads(self.body or b'{}')
        except (ValueError, UnicodeDecodeError):
            raise ValidationError('El cuerpo de la solicitud no es JSON válido.') from None
        if not isinstance(data, dict):
            raise ValidationError('Se esperaba un objeto JSON.')
        return data

    def query_value(self, name, default=''):
        values = self.query.get(name)
        return values[0] if values else default


class Response:
    def __init__(self, status=200, body=None, headers=None):
        self.status = status
        self.body = body
        self.headers = headers or []   # lista de (nombre, valor); permite varios Set-Cookie


class Router:
    def __init__(self, resolve_actor):
        self._routes = []
        self._resolve_actor = resolve_actor

    def add(self, method, pattern, handler):
        regex = re.compile('^' + re.sub(r'<(\w+)>', r'(?P<\1>[^/]+)', pattern) + '$')
        self._routes.append((method, regex, handler))

    def dispatch(self, request):
        try:
            request.actor = self._resolve_actor(request.token)
            allowed = []
            for method, regex, handler in self._routes:
                match = regex.match(request.path)
                if not match:
                    continue
                if method != request.method:
                    allowed.append(method)
                    continue
                request.params = match.groupdict()
                return handler(request)
            if allowed:
                return Response(405, {'error': 'Método no permitido.'}, [('Allow', ', '.join(sorted(set(allowed))))])
            return Response(404, {'error': 'Recurso no encontrado.'})
        except AppError as error:
            return Response(error.status, {'error': error.message}, list(error.headers.items()))
        except Exception:
            traceback.print_exc(file=sys.stderr)
            return Response(500, {'error': 'Error interno del servidor.'})
