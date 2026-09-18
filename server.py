"""Adaptador HTTP: autenticación y servicios de dominio viven en backend/."""
import json
import os
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from backend.auth.permissions import can
from backend.auth.service import authenticate, create_user, current_user, list_users, logout, update_user
from backend.catalogs import RESOURCE_TYPES
from backend.config import APP_DIR
from backend.database import init_database
from backend.services.resource_service import search_resources
from backend.services.state_service import read_state, replace_state


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(APP_DIR), **kwargs)

    def send_json(self, status, value, cookie=None):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.end_headers(); self.wfile.write(body)

    def payload(self):
        return json.loads(self.rfile.read(int(self.headers.get('Content-Length', '0'))))

    def actor(self):
        cookie = SimpleCookie(self.headers.get('Cookie', ''))
        return current_user(cookie['session'].value) if 'session' in cookie else None

    def require(self, permission):
        actor = self.actor()
        if not actor:
            self.send_json(401, {'error': 'Autenticación requerida.'}); return None
        if not can(actor, permission):
            self.send_json(403, {'error': 'No tienes permiso para esta operación.'}); return None
        return actor

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/auth/me':
            actor = self.actor()
            self.send_json(200, actor) if actor else self.send_json(401, {'error': 'Sesión no válida.'})
            return
        if parsed.path == '/api/users':
            if self.require('users:manage'): self.send_json(200, list_users())
            return
        if parsed.path == '/api/resources':
            if not self.require('catalog:read'): return
            query = parse_qs(parsed.query); resource_type = query.get('type', [''])[0]
            if resource_type not in RESOURCE_TYPES:
                self.send_json(400, {'error': 'Tipo de recurso invalido.'}); return
            self.send_json(200, search_resources(resource_type, query.get('q', [''])[0])); return
        if parsed.path == '/api/state':
            if not (self.require('budgets:read:any') or self.require('budgets:read:own')): return
            self.send_json(200, read_state()); return
        super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/auth/login':
            try:
                credentials = self.payload()
                result = authenticate(credentials.get('email', ''), credentials.get('password', ''))
            except Exception:
                self.send_json(400, {'error': 'Solicitud inválida.'}); return
            if not result:
                self.send_json(401, {'error': 'Correo o contraseña incorrectos.'}); return
            token, actor = result
            self.send_json(200, actor, f'session={token}; HttpOnly; SameSite=Lax; Path=/; Max-Age=691200'); return
        if parsed.path == '/api/auth/logout':
            cookie = SimpleCookie(self.headers.get('Cookie', ''))
            logout(cookie['session'].value if 'session' in cookie else None)
            self.send_json(200, {'ok': True}, 'session=; HttpOnly; SameSite=Lax; Path=/; Max-Age=0'); return
        self.send_error(404)

    def do_PUT(self):
        parsed = urlparse(self.path)
        if parsed.path == '/api/users':
            if not self.require('users:manage'): return
            try:
                user = self.payload(); create_user(user['name'], user['email'], user['password'], user['role'], user.get('active', True))
                self.send_json(201, {'ok': True})
            except Exception as error:
                self.send_json(400, {'ok': False, 'error': str(error)})
            return
        if parsed.path != '/api/state': self.send_error(404); return
        if not self.require('budgets:write:any'): return
        try:
            replace_state(self.payload()); self.send_json(200, {'ok': True})
        except Exception as error:
            self.send_json(400, {'ok': False, 'error': str(error)})

    def do_PATCH(self):
        if not self.path.startswith('/api/users/') or not self.require('users:manage'): return
        try:
            user_id = self.path.rsplit('/', 1)[-1]; data = self.payload()
            update_user(user_id, data.get('name'), data.get('role'), data.get('active'), data.get('password'))
            self.send_json(200, {'ok': True})
        except Exception as error:
            self.send_json(400, {'ok': False, 'error': str(error)})


if __name__ == '__main__':
    init_database()
    port = int(os.environ.get('PORT', '8765'))
    print(f'Presupuesto Henrricson ejecutandose en http://127.0.0.1:{port}/')
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()
