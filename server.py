"""Adaptador HTTP: traduce entre http.server y backend/. No contiene reglas de negocio.

- /api/*  -> backend.api.dispatch (autenticación y permisos se validan allí).
- Archivos estáticos (app/): solo la pantalla de login y sus recursos son públicos;
  todo lo demás (index.html, app.js, ...) exige una sesión válida.
"""
import json
import os
import posixpath
import sys
from http.cookies import SimpleCookie
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, unquote, urlparse

from backend import config
from backend.api import dispatch
from backend.auth.service import current_user, needs_first_admin
from backend.database import init_database
from backend.web import Request

PUBLIC_FILES = {'/login.html', '/login.js', '/styles.css', '/icon.svg', '/manifest.webmanifest', '/service-worker.js', '/favicon.ico'}
BODY_METHODS = {'POST', 'PUT', 'PATCH'}
STATE_CHANGING_METHODS = BODY_METHODS | {'DELETE'}


class Handler(SimpleHTTPRequestHandler):
    server_version = 'PresupuestoHenrricson'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(config.APP_DIR), **kwargs)

    # --- utilidades ---------------------------------------------------------------
    def end_headers(self):
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Referrer-Policy', 'same-origin')
        super().end_headers()

    def session_token(self):
        cookie = SimpleCookie()
        try:
            cookie.load(self.headers.get('Cookie', ''))
        except Exception:
            return None
        return cookie[config.SESSION_COOKIE].value if config.SESSION_COOKIE in cookie else None

    def send_json(self, status, value, headers=()):
        body = json.dumps(value, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        for name, header_value in headers:
            self.send_header(name, header_value)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(body)

    def redirect(self, location):
        self.send_response(302)
        self.send_header('Location', location)
        self.send_header('Content-Length', '0')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()

    def same_origin(self):
        origin = self.headers.get('Origin')
        return not origin or urlparse(origin).netloc == self.headers.get('Host', '')

    # --- API -------------------------------------------------------------------------
    def handle_api(self, method):
        parsed = urlparse(self.path)
        if method in STATE_CHANGING_METHODS and not self.same_origin():
            return self.send_json(403, {'error': 'Origen no permitido.'})
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            return self.send_json(400, {'error': 'Content-Length inválido.'})
        if length < 0 or length > config.MAX_BODY_BYTES:
            self.close_connection = True
            return self.send_json(413, {'error': 'La solicitud es demasiado grande.'})
        body = self.rfile.read(length) if length else b''
        if method in BODY_METHODS and body and 'application/json' not in self.headers.get('Content-Type', ''):
            return self.send_json(415, {'error': 'Se requiere Content-Type: application/json.'})
        request = Request(method, parsed.path, parse_qs(parsed.query), dict(self.headers), body,
                          self.client_address[0], self.session_token())
        response = dispatch(request)
        self.send_json(response.status, response.body, response.headers)

    # --- Archivos estáticos ------------------------------------------------------------
    def static_blocked(self):
        """Aplica la protección de rutas; devuelve True si ya respondió (redirección o 401)."""
        path = posixpath.normpath(unquote(urlparse(self.path).path))
        authenticated = current_user(self.session_token()) is not None
        if path in PUBLIC_FILES:
            if path == '/login.html' and authenticated:
                self.redirect('/')
                return True
            return False
        if authenticated:
            return False
        if path in ('/', '/index.html'):
            self.redirect('/login.html')
        else:
            self.send_json(401, {'error': 'Autenticación requerida.'})
        return True

    def list_directory(self, path):
        self.send_error(404)
        return None

    def do_GET(self):
        if self.path.startswith('/api/'):
            return self.handle_api('GET')
        if not self.static_blocked():
            super().do_GET()

    def do_HEAD(self):
        if self.path.startswith('/api/'):
            return self.send_json(405, {'error': 'Método no permitido.'})
        if not self.static_blocked():
            super().do_HEAD()

    def _mutating(self, method):
        if self.path.startswith('/api/'):
            return self.handle_api(method)
        self.send_error(405)

    def do_POST(self):
        self._mutating('POST')

    def do_PUT(self):
        self._mutating('PUT')

    def do_PATCH(self):
        self._mutating('PATCH')

    def do_DELETE(self):
        self._mutating('DELETE')


def main():
    init_database()
    if needs_first_admin():
        if sys.stdin is not None and sys.stdin.isatty():
            from backend.auth.bootstrap import prompt_for_admin
            print('No hay ningún administrador registrado. Crea el primero para poder iniciar sesión.\n')
            prompt_for_admin()
        else:
            print('AVISO: no hay administradores. Ejecuta: python -m backend.auth.bootstrap')
    port = int(os.environ.get('PORT', '8765'))
    print(f'Presupuesto Henrricson ejecutandose en http://127.0.0.1:{port}/')
    ThreadingHTTPServer(('127.0.0.1', port), Handler).serve_forever()


if __name__ == '__main__':
    main()
