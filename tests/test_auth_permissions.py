"""Pruebas del sistema de login, roles y permisos.

Ejecutar desde la raíz del proyecto:

    python -m unittest discover -s tests -v

Usan una base SQLite temporal; nunca tocan data/app.db.
"""
import copy
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
_TMP = tempfile.TemporaryDirectory()
os.environ['APUS_DATA_DIR'] = _TMP.name          # antes de importar backend.config

from backend import config, database          # noqa: E402
from backend.api import dispatch              # noqa: E402
from backend.auth import service              # noqa: E402
from backend.auth.permissions import DEFAULT_ROLES, can  # noqa: E402
from backend.errors import ValidationError    # noqa: E402
from backend.web import Request               # noqa: E402

PASSWORD = 'clave-de-prueba-1'
_ORIGINAL_ITERATIONS = service.PBKDF2_ITERATIONS


def setUpModule():
    service.PBKDF2_ITERATIONS = 1000   # solo para acelerar las pruebas


def tearDownModule():
    service.PBKDF2_ITERATIONS = _ORIGINAL_ITERATIONS
    _TMP.cleanup()


SEED = {
    'materials': [{'id': 'm1', 'code': 'MAT-001', 'name': 'Cable', 'category': 'Control', 'unit': 'm', 'spec': '12 x 600 V',
                   'brand': 'X', 'price': 1000, 'supplier': 'S', 'region': 'Bogota', 'updated': '2026-01-01', 'status': 'Activo'}],
    'labor': [{'id': 'l1', 'code': 'MO-001', 'name': 'Tecnico', 'category': 'Montaje', 'unit': 'jornal', 'rate': 40000, 'updated': '2026-01-01', 'status': 'Activo'}],
    'equipment': [{'id': 'e1', 'code': 'EQ-001', 'name': 'Grua', 'category': 'Izaje', 'unit': 'hora', 'rate': 185000, 'capacity': '35 t', 'mode': 'Alquilado', 'updated': '2026-01-01', 'status': 'Activo'}],
    'transport': [{'id': 't1', 'code': 'TR-001', 'name': 'Camion', 'category': 'Carga', 'unit': 'viaje', 'rate': 580000, 'capacity': '10 t', 'route': 'Regional', 'updated': '2026-01-01', 'status': 'Activo'}],
    'substations': [{'id': 's1', 'code': 'SUB-001', 'name': 'Montaje', 'category': 'Equipos', 'unit': 'und', 'family': 'AT', 'version': 1, 'status': 'Aprobado', 'updated': '2026-01-01',
                     'resources': [{'type': 'materials', 'id': 'm1', 'qty': 2}, {'type': 'labor', 'id': 'l1', 'qty': 1, 'performance': 2, 'applyPerformance': True}]}],
    'lines': [],
    'budgets': [],
}


def budget(budget_id, code, name='Proyecto', **extra):
    return {'id': budget_id, 'code': code, 'name': name, 'type': 'Linea MT', 'location': 'Bogota', 'date': '2026-09-01', 'status': 'Borrador',
            'admin': 15, 'contingency': 5, 'profit': 5, 'tax': 19, 'lines': [{'kind': 'substations', 'activityId': 's1', 'qty': 1}], **extra}


def call(method, path, body=None, token=None, query=None, ip='10.0.0.1'):
    data = json.dumps(body).encode() if body is not None else b''
    return dispatch(Request(method, path, query or {}, {}, data, ip, token))


def login(email, password=PASSWORD, ip='10.0.0.1'):
    response = call('POST', '/api/auth/login', {'email': email, 'password': password}, ip=ip)
    cookie = next((value for name, value in response.headers if name == 'Set-Cookie'), '')
    token = cookie.split(';')[0].split('=', 1)[1] if cookie else None
    return response, token


class BaseCase(unittest.TestCase):
    """Cada prueba parte de una base nueva con: admin, 2 usuarios de presupuestos y 1 de precios."""

    def setUp(self):
        for suffix in ('', '-wal', '-shm'):
            Path(str(config.DB_PATH) + suffix).unlink(missing_ok=True)
        database.init_database()
        service.login_throttle._failures.clear()
        self.admin = service.create_user('Ana Admin', 'admin@empresa.co', PASSWORD, 'admin')
        self.budget_a = service.create_user('Beto Presupuestos', 'beto@empresa.co', PASSWORD, 'budget')
        self.budget_b = service.create_user('Cami Presupuestos', 'cami@empresa.co', PASSWORD, 'budget')
        self.prices = service.create_user('Pedro Precios', 'pedro@empresa.co', PASSWORD, 'prices')
        self.tokens = {name: login(email)[1] for name, email in
                       (('admin', 'admin@empresa.co'), ('a', 'beto@empresa.co'), ('b', 'cami@empresa.co'), ('prices', 'pedro@empresa.co'))}
        response = self.save('admin', SEED, {})
        self.assertEqual(response.status, 200, response.body)

    # --- utilidades ---
    def state(self, who):
        response = call('GET', '/api/state', token=self.tokens[who])
        self.assertEqual(response.status, 200)
        return response.body

    def save(self, who, new_state, base):
        return call('PUT', '/api/state', {'base': base, 'state': new_state}, token=self.tokens[who])

    def edit(self, who, mutate):
        """Descarga el estado como lo vería el usuario, lo modifica y lo guarda (como hace la interfaz)."""
        base = self.state(who)
        new_state = copy.deepcopy(base)
        mutate(new_state)
        return self.save(who, new_state, base)

    def db_value(self, sql, *params):
        with database.connect() as connection:
            row = connection.execute(sql, params).fetchone()
        return row[0] if row else None


class LoginTests(BaseCase):
    def test_login_success_sets_http_only_cookie_and_returns_role_and_permissions(self):
        response, token = login('admin@empresa.co')
        self.assertEqual(response.status, 200)
        self.assertTrue(token)
        cookie = next(value for name, value in response.headers if name == 'Set-Cookie')
        self.assertIn('HttpOnly', cookie)
        self.assertIn('SameSite=Lax', cookie)
        self.assertEqual(response.body['role'], 'admin')
        self.assertIn('users:manage', response.body['permissions'])
        self.assertNotIn('password_hash', response.body)

    def test_email_login_is_case_insensitive(self):
        self.assertEqual(login('ADMIN@Empresa.CO')[0].status, 200)

    def test_wrong_password_and_unknown_email_give_the_same_error(self):
        wrong_password, _ = login('admin@empresa.co', 'otra-clave-cualquiera')
        unknown_email, _ = login('nadie@empresa.co')
        self.assertEqual((wrong_password.status, unknown_email.status), (401, 401))
        self.assertEqual(wrong_password.body, unknown_email.body)

    def test_inactive_user_cannot_login_and_existing_session_stops_working(self):
        self.assertEqual(call('PATCH', f"/api/users/{self.prices['id']}", {'active': False}, token=self.tokens['admin']).status, 200)
        self.assertEqual(login('pedro@empresa.co')[0].status, 401)
        self.assertEqual(call('GET', '/api/state', token=self.tokens['prices']).status, 401)

    def test_logout_invalidates_the_session(self):
        self.assertEqual(call('GET', '/api/auth/me', token=self.tokens['a']).status, 200)
        self.assertEqual(call('POST', '/api/auth/logout', token=self.tokens['a']).status, 200)
        self.assertEqual(call('GET', '/api/auth/me', token=self.tokens['a']).status, 401)

    def test_protected_routes_require_authentication(self):
        for method, path in (('GET', '/api/state'), ('PUT', '/api/state'), ('GET', '/api/users'), ('GET', '/api/resources'),
                             ('GET', '/api/budgets'), ('GET', '/api/auth/me'), ('GET', '/api/roles')):
            self.assertEqual(call(method, path, {} if method == 'PUT' else None).status, 401, f'{method} {path}')
        self.assertEqual(call('GET', '/api/state', token='token-inventado').status, 401)

    def test_repeated_failures_lock_the_account_temporarily(self):
        for _ in range(config.MAX_LOGIN_FAILURES):
            self.assertEqual(login('beto@empresa.co', 'mala-clave-larga', ip='10.9.9.9')[0].status, 401)
        locked, _ = login('beto@empresa.co', PASSWORD, ip='10.9.9.9')
        self.assertEqual(locked.status, 429)
        self.assertEqual(login('beto@empresa.co', PASSWORD, ip='10.1.1.1')[0].status, 200)   # otra IP no se ve afectada

    def test_passwords_are_stored_hashed_never_as_plain_text(self):
        stored = self.db_value('SELECT password_hash FROM users WHERE email = ?', 'admin@empresa.co')
        self.assertNotIn(PASSWORD, stored)
        self.assertTrue(stored.startswith('pbkdf2_sha256$'))
        self.assertTrue(service.verify_password(PASSWORD, stored))
        self.assertFalse(service.verify_password('incorrecta-123456', stored))

    def test_hash_uses_random_salt(self):
        self.assertNotEqual(service.hash_password(PASSWORD), service.hash_password(PASSWORD))

    def test_change_own_password_requires_current_one_and_revokes_other_sessions(self):
        other_session = login('beto@empresa.co')[1]
        token = self.tokens['a']
        bad = call('POST', '/api/auth/change-password', {'currentPassword': 'incorrecta-123', 'newPassword': 'nueva-clave-segura'}, token=token)
        self.assertEqual(bad.status, 401)
        good = call('POST', '/api/auth/change-password', {'currentPassword': PASSWORD, 'newPassword': 'nueva-clave-segura'}, token=token)
        self.assertEqual(good.status, 200)
        self.assertEqual(call('GET', '/api/auth/me', token=token).status, 200)
        self.assertEqual(call('GET', '/api/auth/me', token=other_session).status, 401)
        self.assertEqual(login('beto@empresa.co', 'nueva-clave-segura')[0].status, 200)


class UserAdministrationTests(BaseCase):
    NEW_USER = {'name': 'Nuevo', 'email': 'nuevo@empresa.co', 'password': 'clave-inicial-123', 'role': 'budget', 'active': True}

    def test_only_admin_can_create_users(self):
        self.assertEqual(call('POST', '/api/users', self.NEW_USER).status, 401)
        for who in ('a', 'b', 'prices'):
            self.assertEqual(call('POST', '/api/users', self.NEW_USER, token=self.tokens[who]).status, 403, who)
        created = call('POST', '/api/users', self.NEW_USER, token=self.tokens['admin'])
        self.assertEqual(created.status, 201)
        self.assertEqual(created.body['role'], 'budget')
        self.assertNotIn('password', created.body)
        self.assertEqual(login('nuevo@empresa.co', 'clave-inicial-123')[0].status, 200)

    def test_there_is_no_public_registration(self):
        for path in ('/api/register', '/api/auth/register', '/api/signup', '/api/auth/signup'):
            self.assertEqual(call('POST', path, self.NEW_USER).status, 404, path)

    def test_only_admin_can_list_edit_and_activate_users(self):
        target = f"/api/users/{self.prices['id']}"
        for who in ('a', 'prices'):
            self.assertEqual(call('GET', '/api/users', token=self.tokens[who]).status, 403)
            self.assertEqual(call('PATCH', target, {'role': 'admin'}, token=self.tokens[who]).status, 403)
            self.assertEqual(call('PATCH', target, {'active': False}, token=self.tokens[who]).status, 403)
            self.assertEqual(call('GET', '/api/roles', token=self.tokens[who]).status, 403)
        users = call('GET', '/api/users', token=self.tokens['admin'])
        self.assertEqual(users.status, 200)
        self.assertEqual(len(users.body), 4)
        self.assertTrue(all('password_hash' not in user and 'password' not in user for user in users.body))

    def test_email_must_be_unique_ignoring_case(self):
        duplicate = dict(self.NEW_USER, email='BETO@empresa.co')
        self.assertEqual(call('POST', '/api/users', duplicate, token=self.tokens['admin']).status, 409)

    def test_create_user_validation(self):
        admin = self.tokens['admin']
        for change, expected in (({'password': 'corta'}, 400), ({'email': 'no-es-correo'}, 400), ({'role': 'superuser'}, 400),
                                 ({'name': '   '}, 400), ({'active': 'yes'}, 400)):
            self.assertEqual(call('POST', '/api/users', dict(self.NEW_USER, **change), token=admin).status, expected, change)

    def test_admin_changes_role_and_the_effect_is_immediate(self):
        self.assertEqual(self.edit('a', lambda s: s['budgets'].append(budget('x1', 'PP-1'))).status, 200)
        self.assertEqual(call('PATCH', f"/api/users/{self.budget_a['id']}", {'role': 'prices'}, token=self.tokens['admin']).status, 200)
        me = call('GET', '/api/auth/me', token=self.tokens['a']).body
        self.assertEqual(me['role'], 'prices')
        self.assertEqual(self.state('a')['budgets'], [])
        self.assertEqual(self.state('a')['substations'], [])

    def test_admin_cannot_lock_themselves_out(self):
        me = f"/api/users/{self.admin['id']}"
        self.assertEqual(call('PATCH', me, {'active': False}, token=self.tokens['admin']).status, 400)
        self.assertEqual(call('PATCH', me, {'role': 'budget'}, token=self.tokens['admin']).status, 400)

    def test_last_active_admin_cannot_be_demoted_or_deactivated(self):
        second = service.create_user('Segundo Admin', 'admin2@empresa.co', PASSWORD, 'admin')
        # con dos administradores activos, uno puede desactivar al otro...
        self.assertEqual(call('PATCH', f"/api/users/{second['id']}", {'active': False}, token=self.tokens['admin']).status, 200)
        # ...pero el que queda es el último administrador activo: nadie puede quitarle el acceso
        with self.assertRaises(ValidationError):
            service.update_user(self.admin['id'], {'role': 'budget'}, acting_user_id=second['id'])
        with self.assertRaises(ValidationError):
            service.update_user(self.admin['id'], {'active': False}, acting_user_id=second['id'])

    def test_admin_password_reset_revokes_that_users_sessions(self):
        self.assertEqual(call('PATCH', f"/api/users/{self.budget_a['id']}", {'password': 'clave-restablecida-1'}, token=self.tokens['admin']).status, 200)
        self.assertEqual(call('GET', '/api/auth/me', token=self.tokens['a']).status, 401)
        self.assertEqual(login('beto@empresa.co', 'clave-restablecida-1')[0].status, 200)

    def test_update_rejects_unknown_fields(self):
        response = call('PATCH', f"/api/users/{self.prices['id']}", {'password_hash': 'x'}, token=self.tokens['admin'])
        self.assertEqual(response.status, 400)


class PermissionMatrixTests(BaseCase):
    """La matriz de permisos del enunciado, verificada rol por rol contra los permisos reales."""

    def actor(self, who):
        return call('GET', '/api/auth/me', token=self.tokens[who]).body

    def test_matrix(self):
        # funcionalidad -> (permisos que la habilitan, admin, presupuestos, precios)
        matrix = {
            'crear usuarios / editar / activar / asignar roles': (('users:manage',), True, False, False),
            'ver todos los presupuestos': (('budgets:read:any',), True, False, False),
            'crear presupuesto': (('budgets:create',), True, True, False),
            'editar sus presupuestos': (('budgets:update:own', 'budgets:update:any'), True, True, False),
            'editar presupuestos de otros usuarios': (('budgets:update:any',), True, False, False),
            'eliminar presupuestos': (('budgets:delete:any',), True, False, False),
            'crear/editar APU': (('apu:write',), True, True, False),
            'consultar catálogos': (('catalog:read',), True, True, True),
            'actualizar precios y tarifas': (('catalog:price:write',), True, False, True),
            'consultar el resumen': (('summary:read:any', 'summary:read:own'), True, True, False),
        }
        actors = (self.actor('admin'), self.actor('a'), self.actor('prices'))
        for feature, (permissions, *expected) in matrix.items():
            for actor, allowed in zip(actors, expected):
                self.assertEqual(any(can(actor, permission) for permission in permissions), allowed, f'{feature} / {actor["role"]}')

    def test_summary_scope_differs_between_admin_and_budget_user(self):
        self.assertTrue(can(self.actor('admin'), 'summary:read:any'))
        self.assertFalse(can(self.actor('a'), 'summary:read:any'))
        self.assertTrue(can(self.actor('a'), 'summary:read:own'))

    def test_permission_catalog_is_only_visible_to_the_admin(self):
        self.assertEqual(call('GET', '/api/permissions', token=self.tokens['a']).status, 403)
        catalog = call('GET', '/api/permissions', token=self.tokens['admin']).body
        self.assertIn('catalog:price:write', {item['code'] for item in catalog})
        self.assertTrue(all(item['description'] for item in catalog))

    def test_default_roles_are_stored_in_the_database(self):
        roles = {role['code']: set(role['permissions']) for role in call('GET', '/api/roles', token=self.tokens['admin']).body}
        for code, definition in DEFAULT_ROLES.items():
            self.assertEqual(roles[code], definition['permissions'], code)

    def test_new_role_needs_only_data_not_code(self):
        """Un rol nuevo (solo consulta de catálogos) se crea con SQL y funciona con las mismas rutas."""
        with database.connect() as connection:
            connection.execute("INSERT INTO roles(code, name) VALUES ('viewer', 'Consulta')")
            connection.execute("""INSERT INTO role_permissions(role_id, permission_id)
                SELECT r.id, p.id FROM roles r, permissions p WHERE r.code = 'viewer' AND p.code = 'catalog:read'""")
        service.create_user('Vera', 'vera@empresa.co', PASSWORD, 'viewer')
        token = login('vera@empresa.co')[1]
        self.tokens['viewer'] = token
        state = self.state('viewer')
        self.assertEqual(len(state['materials']), 1)
        self.assertEqual((state['budgets'], state['substations']), ([], []))
        self.assertEqual(self.edit('viewer', lambda s: s['materials'][0].update(price=1)).status, 403)
        self.assertEqual(call('GET', '/api/resources', query={'type': ['materials']}, token=token).status, 200)
        self.assertEqual(call('GET', '/api/users', token=token).status, 403)

    def test_permissions_added_in_a_later_release_do_not_override_admin_customisation(self):
        with database.connect() as connection:
            connection.execute("""DELETE FROM role_permissions WHERE role_id = (SELECT id FROM roles WHERE code = 'prices')
                AND permission_id = (SELECT id FROM permissions WHERE code = 'catalog:read')""")
        database.init_database()      # reinicio del servidor
        roles = {role['code']: set(role['permissions']) for role in service.list_roles()}
        self.assertNotIn('catalog:read', roles['prices'])
        self.assertEqual(roles['admin'], set(DEFAULT_ROLES['admin']['permissions']))


class BudgetOwnershipTests(BaseCase):
    def create_budget(self, who, budget_id, code):
        response = self.edit(who, lambda s: s['budgets'].append(budget(budget_id, code, f'Presupuesto {budget_id}')))
        self.assertEqual(response.status, 200, response.body)

    def setUp(self):
        super().setUp()
        self.create_budget('a', 'ba1', 'PP-2026-001')
        self.create_budget('a', 'ba2', 'PP-2026-002')
        self.create_budget('b', 'bb1', 'PP-2026-003')
        self.create_budget('admin', 'bad', 'PP-2026-004')

    def ids(self, who):
        return sorted(item['id'] for item in self.state(who)['budgets'])

    def test_each_budget_user_only_sees_their_own_budgets(self):
        self.assertEqual(self.ids('a'), ['ba1', 'ba2'])
        self.assertEqual(self.ids('b'), ['bb1'])

    def test_admin_sees_every_budget_with_its_owner(self):
        self.assertEqual(self.ids('admin'), ['ba1', 'ba2', 'bad', 'bb1'])
        owners = {item['id']: item['ownerName'] for item in self.state('admin')['budgets']}
        self.assertEqual(owners['ba1'], 'Beto Presupuestos')
        self.assertEqual(owners['bb1'], 'Cami Presupuestos')

    def test_prices_user_sees_no_budgets_and_no_apu(self):
        state = self.state('prices')
        self.assertEqual((state['budgets'], state['substations'], state['lines']), ([], [], []))
        self.assertTrue(state['materials'] and state['labor'] and state['equipment'] and state['transport'])

    def test_budget_endpoints_check_ownership_in_the_backend(self):
        self.assertEqual(call('GET', '/api/budgets/ba1', token=self.tokens['a']).status, 200)
        self.assertEqual(call('GET', '/api/budgets/bb1', token=self.tokens['a']).status, 403)      # de otro usuario
        self.assertEqual(call('GET', '/api/budgets/bad', token=self.tokens['a']).status, 403)      # del administrador
        self.assertEqual(call('GET', '/api/budgets/ba1', token=self.tokens['b']).status, 403)
        self.assertEqual(call('GET', '/api/budgets/ba1', token=self.tokens['prices']).status, 403)
        self.assertEqual(call('GET', '/api/budgets/ba1', token=self.tokens['admin']).status, 200)
        self.assertEqual(call('GET', '/api/budgets/no-existe', token=self.tokens['a']).status, 404)
        self.assertEqual(call('GET', '/api/budgets/ba1').status, 401)
        self.assertEqual(sorted(item['id'] for item in call('GET', '/api/budgets', token=self.tokens['a']).body), ['ba1', 'ba2'])

    def test_budget_user_cannot_edit_someone_elses_budget_even_forging_the_request(self):
        own = self.state('a')
        original = budget('bb1', 'PP-2026-003', 'Presupuesto bb1')
        stolen = budget('bb1', 'PP-2026-003', 'Hackeado')
        # 1) presentándolo como alta
        self.assertEqual(self.save('a', {**own, 'budgets': [*own['budgets'], stolen]}, own).status, 403)
        # 2) presentándolo como cambio, con una "base" falsificada que incluye el presupuesto ajeno
        forged_base = {**own, 'budgets': [*own['budgets'], original]}
        self.assertEqual(self.save('a', {**own, 'budgets': [*own['budgets'], stolen]}, forged_base).status, 403)
        # 3) presentando su eliminación
        self.assertEqual(self.save('a', own, forged_base).status, 403)
        self.assertEqual(self.db_value("SELECT name FROM budgets WHERE id = 'bb1'"), 'Presupuesto bb1')
        self.assertEqual(self.db_value("SELECT count(*) FROM budgets"), 4)

    def test_budget_user_can_edit_own_budgets_and_change_is_recorded(self):
        before = self.db_value("SELECT updated_at FROM budgets WHERE id = 'ba1'")
        response = self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(name='Renombrado', status='En revision'))
        self.assertEqual(response.status, 200)
        self.assertEqual(self.db_value("SELECT name FROM budgets WHERE id = 'ba1'"), 'Renombrado')
        self.assertEqual(self.db_value("SELECT updated_by FROM budgets WHERE id = 'ba1'"), self.budget_a['id'])
        self.assertGreater(self.db_value("SELECT updated_at FROM budgets WHERE id = 'ba1'"), before)

    def test_budget_user_cannot_delete_budgets_but_admin_can(self):
        response = self.edit('a', lambda s: s['budgets'].remove(next(b for b in s['budgets'] if b['id'] == 'ba2')))
        self.assertEqual(response.status, 403)
        self.assertEqual(self.db_value("SELECT count(*) FROM budgets WHERE id = 'ba2'"), 1)
        response = self.edit('admin', lambda s: s['budgets'].remove(next(b for b in s['budgets'] if b['id'] == 'ba2')))
        self.assertEqual(response.status, 200)
        self.assertEqual(self.db_value("SELECT count(*) FROM budgets WHERE id = 'ba2'"), 0)
        self.assertEqual(self.db_value("SELECT count(*) FROM budget_items WHERE budget_id = 'ba2'"), 0)

    def test_admin_can_edit_budgets_of_other_users_without_changing_the_owner(self):
        response = self.edit('admin', lambda s: next(b for b in s['budgets'] if b['id'] == 'bb1').update(name='Editado por admin'))
        self.assertEqual(response.status, 200)
        self.assertEqual(self.db_value("SELECT name FROM budgets WHERE id = 'bb1'"), 'Editado por admin')
        self.assertEqual(self.db_value("SELECT created_by FROM budgets WHERE id = 'bb1'"), self.budget_b['id'])
        self.assertEqual(self.db_value("SELECT updated_by FROM budgets WHERE id = 'bb1'"), self.admin['id'])

    def test_creator_and_dates_are_recorded_and_cannot_be_forged(self):
        row = self.db_value("SELECT created_by FROM budgets WHERE id = 'ba1'")
        self.assertEqual(row, self.budget_a['id'])
        self.assertTrue(self.db_value("SELECT created_at FROM budgets WHERE id = 'ba1'"))
        forged = budget('bf1', 'PP-2026-050', 'Con dueño falso', ownerId=self.budget_b['id'], createdAt='1999-01-01')
        self.assertEqual(self.edit('a', lambda s: s['budgets'].append(forged)).status, 200)
        self.assertEqual(self.db_value("SELECT created_by FROM budgets WHERE id = 'bf1'"), self.budget_a['id'])
        self.assertNotEqual(self.db_value("SELECT created_at FROM budgets WHERE id = 'bf1'"), '1999-01-01')

    def test_duplicate_budget_codes_across_users_are_renumbered_by_the_server(self):
        # 'a' solo ve 2 presupuestos y propone un código que ya usa otro usuario
        response = self.edit('a', lambda s: s['budgets'].append(budget('ba3', 'PP-2026-003', 'Nuevo de Beto')))
        self.assertEqual(response.status, 200, response.body)
        new_code = response.body['adjustments']['budgets']['ba3']
        self.assertEqual(new_code, 'PP-2026-005')
        self.assertEqual(self.db_value("SELECT code FROM budgets WHERE id = 'ba3'"), new_code)
        self.assertEqual(self.db_value("SELECT code FROM budgets WHERE id = 'bb1'"), 'PP-2026-003')

    def test_prices_user_cannot_create_or_touch_budgets(self):
        response = self.edit('prices', lambda s: s['budgets'].append(budget('bp1', 'PP-9')))
        self.assertEqual(response.status, 403)
        forged_base = {**self.state('prices'), 'budgets': [budget('ba1', 'PP-2026-001', 'Presupuesto ba1')]}
        response = self.save('prices', {**self.state('prices'), 'budgets': [budget('ba1', 'PP-2026-001', 'X')]}, forged_base)
        self.assertEqual(response.status, 403)

    def test_orphan_budgets_from_before_users_existed_go_to_the_first_admin(self):
        with database.connect() as connection:
            connection.execute("UPDATE budgets SET created_by = NULL WHERE id = 'bb1'")
        self.assertNotIn('bb1', self.ids('b'))
        database.init_database()
        self.assertEqual(self.db_value("SELECT created_by FROM budgets WHERE id = 'bb1'"), self.admin['id'])


class CatalogAndApuPermissionTests(BaseCase):
    def material(self, who):
        return next(item for item in self.state(who)['materials'] if item['id'] == 'm1')

    def test_prices_user_can_update_prices_of_the_four_catalogs(self):
        def change(state):
            state['materials'][0].update(price=1500, updated='2026-09-18')
            state['labor'][0].update(rate=45000)
            state['equipment'][0].update(rate=190000, status='Revisar precio')
            state['transport'][0].update(rate=600000)
        self.assertEqual(self.edit('prices', change).status, 200)
        self.assertEqual(self.db_value("SELECT price FROM materials WHERE id = 'm1'"), 1500)
        self.assertEqual(self.db_value("SELECT price FROM labor WHERE id = 'l1'"), 45000)
        self.assertEqual(self.db_value("SELECT price FROM equipment_tools WHERE id = 'e1'"), 190000)
        self.assertEqual(self.db_value("SELECT status FROM equipment_tools WHERE id = 'e1'"), 'Revisar precio')
        self.assertEqual(self.db_value("SELECT price FROM transport WHERE id = 't1'"), 600000)
        self.assertEqual(self.material('a')['price'], 1500)          # el usuario de presupuestos ya ve el precio nuevo

    def test_prices_user_cannot_change_anything_else_in_the_catalogs(self):
        for field, value in (('name', 'Otro nombre'), ('category', 'Otra'), ('spec', 'Otra especificación'), ('supplier', 'Otro'), ('code', 'MAT-999')):
            response = self.edit('prices', lambda s: s['materials'][0].update({field: value}))
            self.assertEqual(response.status, 403, field)
        self.assertEqual(self.edit('prices', lambda s: s['equipment'][0].update(mode='Propio')).status, 403)
        self.assertEqual(self.edit('prices', lambda s: s['materials'][0].update(status='Inactivo')).status, 403)
        self.assertEqual(self.edit('prices', lambda s: s['materials'].append({**SEED['materials'][0], 'id': 'm9', 'code': 'MAT-009'})).status, 403)
        self.assertEqual(self.edit('prices', lambda s: s['materials'].clear()).status, 403)
        self.assertEqual(self.db_value("SELECT name FROM materials WHERE id = 'm1'"), 'Cable')
        self.assertEqual(self.db_value("SELECT count(*) FROM materials"), 1)

    def test_duplicate_material_code_is_rejected_ignoring_case_and_spaces(self):
        for code in ('MAT-001', ' mat-001 '):
            response = self.edit('admin', lambda s: s['materials'].append({**SEED['materials'][0], 'id': 'm9', 'code': code, 'name': 'Otro'}))
            self.assertEqual(response.status, 409, code)
            self.assertIn('ya existe', response.body['error'])
        self.assertEqual(self.db_value("SELECT count(*) FROM materials"), 1)

    def test_duplicate_codes_inside_one_bulk_save_are_rejected_atomically(self):
        def change(state):
            state['materials'][0].update(price=2222)
            state['materials'].append({**SEED['materials'][0], 'id': 'm8', 'code': 'MAT-008', 'name': 'Nuevo A'})
            state['materials'].append({**SEED['materials'][0], 'id': 'm9', 'code': 'mat-008', 'name': 'Nuevo B'})
        self.assertEqual(self.edit('admin', change).status, 409)
        self.assertEqual(self.db_value("SELECT count(*) FROM materials"), 1)
        self.assertEqual(self.db_value("SELECT price FROM materials WHERE id = 'm1'"), 1000)

    def test_bulk_save_creates_and_updates_many_materials(self):
        def change(state):
            state['materials'][0].update(price=3333, updated='2026-12-01')
            for n in range(2, 52):
                state['materials'].append({**SEED['materials'][0], 'id': f'mx{n}', 'code': f'MAT-{n:03d}', 'name': f'Material {n}'})
        self.assertEqual(self.edit('admin', change).status, 200)
        self.assertEqual(self.db_value("SELECT count(*) FROM materials"), 51)
        self.assertEqual(self.db_value("SELECT price FROM materials WHERE id = 'm1'"), 3333)

    def test_a_rejected_save_is_atomic(self):
        def change(state):
            state['materials'][0].update(price=7777)          # permitido
            state['labor'][0].update(name='Prohibido')        # no permitido: debe deshacer también el cambio anterior
        self.assertEqual(self.edit('prices', change).status, 403)
        self.assertEqual(self.db_value("SELECT price FROM materials WHERE id = 'm1'"), 1000)
        self.assertEqual(self.db_value("SELECT name FROM labor WHERE id = 'l1'"), 'Tecnico')

    def test_prices_user_cannot_edit_apu(self):
        self.assertEqual(self.edit('prices', lambda s: s['substations'].append({'id': 's9', 'code': 'SUB-9', 'name': 'X', 'resources': []})).status, 403)
        forged_base = {**self.state('prices'), 'substations': [SEED['substations'][0]]}
        response = self.save('prices', {**self.state('prices'), 'substations': [{**SEED['substations'][0], 'name': 'Cambiado'}]}, forged_base)
        self.assertEqual(response.status, 403)
        self.assertEqual(self.db_value("SELECT name FROM activities WHERE id = 's1'"), 'Montaje')

    def test_budget_user_cannot_change_catalog_prices_or_records(self):
        self.assertEqual(self.edit('a', lambda s: s['materials'][0].update(price=1)).status, 403)
        self.assertEqual(self.edit('a', lambda s: s['labor'][0].update(rate=1)).status, 403)
        self.assertEqual(self.edit('a', lambda s: s['materials'].append({**SEED['materials'][0], 'id': 'm9', 'code': 'MAT-009'})).status, 403)
        self.assertEqual(self.db_value("SELECT price FROM materials WHERE id = 'm1'"), 1000)

    def test_budget_user_can_create_and_edit_apu_but_prices_user_and_admin_view_them_correctly(self):
        new_apu = {'id': 's2', 'code': 'SUB-002', 'name': 'Nuevo APU', 'category': 'Pruebas', 'unit': 'und', 'family': 'AT', 'version': 1, 'status': 'Borrador', 'updated': '2026-09-18',
                   'resources': [{'type': 'materials', 'id': 'm1', 'qty': 3}, {'type': 'transport', 'id': 't1', 'qty': 1, 'performance': 4, 'applyPerformance': True}]}
        self.assertEqual(self.edit('a', lambda s: s['substations'].append(new_apu)).status, 200)
        self.assertEqual(self.edit('a', lambda s: next(x for x in s['substations'] if x['id'] == 's2').update(name='APU editado', version=2)).status, 200)
        stored = next(x for x in self.state('admin')['substations'] if x['id'] == 's2')
        self.assertEqual((stored['name'], stored['version']), ('APU editado', 2))
        self.assertEqual([(r['type'], r['qty'], r['performance']) for r in stored['resources']], [('materials', 3, None), ('transport', 1, 4)])

    def test_admin_has_full_catalog_and_apu_access(self):
        def change(state):
            state['materials'][0].update(name='Cable renombrado', price=2000)
            state['materials'].append({**SEED['materials'][0], 'id': 'm2', 'code': 'MAT-002', 'name': 'Otro'})
            state['equipment'][0].update(mode='Propio')
        self.assertEqual(self.edit('admin', change).status, 200)
        self.assertEqual(len(self.state('admin')['materials']), 2)
        self.assertEqual(self.state('admin')['equipment'][0]['mode'], 'Propio')      # atributos extra se conservan

    def test_catalog_fields_round_trip_without_losing_data(self):
        state = self.state('admin')
        self.assertEqual({key: len(state[key]) for key in ('materials', 'labor', 'equipment', 'transport', 'substations')},
                         {'materials': 1, 'labor': 1, 'equipment': 1, 'transport': 1, 'substations': 1})
        self.assertEqual((state['equipment'][0]['capacity'], state['equipment'][0]['mode'], state['equipment'][0]['rate']), ('35 t', 'Alquilado', 185000))
        self.assertEqual(state['materials'][0]['spec'], '12 x 600 V')
        self.assertNotIn('price', state['labor'][0])
        self.assertEqual(state['substations'][0]['resources'][1]['performance'], 2)

    def test_search_endpoint_requires_catalog_read(self):
        for who in ('admin', 'a', 'prices'):
            response = call('GET', '/api/resources', query={'type': ['materials'], 'q': ['cable']}, token=self.tokens[who])
            self.assertEqual((response.status, len(response.body)), (200, 1))
        self.assertEqual(call('GET', '/api/resources', query={'type': ['nada']}, token=self.tokens['admin']).status, 400)

    def test_concurrent_edits_by_different_roles_are_merged_not_overwritten(self):
        stale_budget_state = self.state('a')                  # el usuario de presupuestos abre la app...
        self.assertEqual(self.edit('prices', lambda s: s['materials'][0].update(price=4321)).status, 200)   # ...precios actualiza...
        new_state = copy.deepcopy(stale_budget_state)         # ...y luego el otro guarda un presupuesto con datos viejos
        new_state['budgets'].append(budget('bc1', 'PP-7'))
        response = self.save('a', new_state, stale_budget_state)
        self.assertEqual(response.status, 200, response.body)
        self.assertEqual(self.db_value("SELECT price FROM materials WHERE id = 'm1'"), 4321)   # el precio nuevo sobrevive

    def test_malformed_requests_are_rejected_cleanly(self):
        token = self.tokens['admin']
        for body in ({}, {'state': []}, {'state': {'materials': 'no-es-lista'}}, {'state': {'materials': [{'nombre': 'sin id'}]}},
                     {'state': {'materials': [{'id': 'm7', 'code': 'M7', 'name': 'X', 'price': -5}]}},
                     {'state': {'materials': [{'id': 'm7', 'code': 'M7', 'name': 'X', 'price': 'abc'}]}}):
            self.assertIn(call('PUT', '/api/state', body, token=token).status, (400, 409), body)
        self.assertEqual(self.db_value('SELECT count(*) FROM materials'), 1)


class BudgetTemplateTests(BaseCase):
    """Cualquier proyecto existente puede marcarse como plantilla."""

    def setUp(self):
        super().setUp()
        self.assertEqual(self.edit('a', lambda s: s['budgets'].append(budget('ba1', 'PP-2026-001', 'Proyecto base'))).status, 200)
        self.assertEqual(self.edit('b', lambda s: s['budgets'].append(budget('bb1', 'PP-2026-002', 'Proyecto de Cami'))).status, 200)

    def flag(self, who, budget_id):
        return next(b for b in self.state(who)['budgets'] if b['id'] == budget_id)['isTemplate']

    def test_new_budgets_are_not_templates_by_default(self):
        self.assertIs(self.flag('a', 'ba1'), False)

    def test_owner_can_mark_and_unmark_an_existing_project_as_template(self):
        response = self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(isTemplate=True))
        self.assertEqual(response.status, 200, response.body)
        self.assertIs(self.flag('a', 'ba1'), True)
        self.assertEqual(self.db_value("SELECT name FROM budgets WHERE id = 'ba1'"), 'Proyecto base')
        self.assertEqual(self.db_value("SELECT count(*) FROM budget_items WHERE budget_id = 'ba1'"), 1)
        self.assertEqual(self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(isTemplate=False)).status, 200)
        self.assertIs(self.flag('a', 'ba1'), False)

    def test_a_budget_can_be_created_already_marked_as_template(self):
        response = self.edit('a', lambda s: s['budgets'].append(budget('ba2', 'PP-2026-010', 'Plantilla nueva', isTemplate=True)))
        self.assertEqual(response.status, 200, response.body)
        self.assertIs(self.flag('a', 'ba2'), True)

    def test_only_true_marks_a_template(self):
        self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(isTemplate='si'))
        self.assertEqual(self.db_value("SELECT is_template FROM budgets WHERE id = 'ba1'"), 0)

    def test_saving_without_the_flag_keeps_the_template(self):
        self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(isTemplate=True))
        def rename(s):
            target = next(b for b in s['budgets'] if b['id'] == 'ba1')
            target.update(name='Renombrado')
        self.assertEqual(self.edit('a', rename).status, 200)
        self.assertIs(self.flag('a', 'ba1'), True)

    def test_templates_respect_budget_ownership(self):
        self.edit('b', lambda s: next(b for b in s['budgets'] if b['id'] == 'bb1').update(isTemplate=True))
        self.assertEqual([b['id'] for b in self.state('a')['budgets']], ['ba1'])   # la plantilla de Cami no se filtra a Beto
        own = self.state('a')
        forged = {**budget('bb1', 'PP-2026-002', 'Proyecto de Cami'), 'isTemplate': False}
        base = {**own, 'budgets': [*own['budgets'], {**forged, 'isTemplate': True}]}
        self.assertEqual(self.save('a', {**own, 'budgets': [*own['budgets'], forged]}, base).status, 403)
        self.assertEqual(self.db_value("SELECT is_template FROM budgets WHERE id = 'bb1'"), 1)
        self.assertEqual(self.edit('admin', lambda s: next(b for b in s['budgets'] if b['id'] == 'bb1').update(isTemplate=False)).status, 200)
        self.assertEqual(self.db_value("SELECT is_template FROM budgets WHERE id = 'bb1'"), 0)


class FrozenBudgetTests(BaseCase):
    """Aprobado / Enviado / Cerrado congelan los precios; Borrador / Preliminar / En revision usan los actuales."""

    def setUp(self):
        super().setUp()
        self.assertEqual(self.edit('a', lambda s: s['budgets'].append(budget('ba1', 'PP-2026-001'))).status, 200)

    def mine(self, who='a'):
        return next(b for b in self.state(who)['budgets'] if b['id'] == 'ba1')

    def set_status(self, status, who='a'):
        return self.edit(who, lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(status=status))

    def change_cable_price(self, price):
        response = self.edit('admin', lambda s: s['materials'][0].update(price=price))
        self.assertEqual(response.status, 200, response.body)

    def snapshot_price(self):
        return self.mine()['priceSnapshot']['materials'][0]['price']

    def test_draft_budgets_have_no_snapshot(self):
        self.assertIsNone(self.mine()['priceSnapshot'])

    def test_approving_freezes_the_prices_used_by_the_budget(self):
        self.assertEqual(self.set_status('Aprobado').status, 200)
        snapshot = self.mine()['priceSnapshot']
        self.assertEqual([a['id'] for a in snapshot['substations']], ['s1'])
        self.assertEqual(snapshot['substations'][0]['resources'][0]['qty'], 2)
        self.assertEqual(snapshot['materials'][0]['price'], 1000)
        self.assertEqual([r['id'] for r in snapshot['labor']], ['l1'])
        self.assertEqual(snapshot['equipment'], [])
        self.change_cable_price(5000)
        self.assertEqual(self.snapshot_price(), 1000)
        self.assertEqual(self.state('a')['materials'][0]['price'], 5000)

    def test_moving_between_frozen_states_keeps_the_original_snapshot(self):
        self.set_status('Aprobado')
        self.change_cable_price(5000)
        for status in ('Enviado', 'Cerrado'):
            self.assertEqual(self.set_status(status).status, 200)
            self.assertEqual(self.snapshot_price(), 1000)

    def test_back_to_draft_uses_current_prices_and_new_approval_takes_new_snapshot(self):
        self.set_status('Aprobado')
        self.change_cable_price(5000)
        self.assertEqual(self.set_status('En revision').status, 200)
        self.assertIsNone(self.mine()['priceSnapshot'])
        self.assertEqual(self.set_status('Aprobado').status, 200)
        self.assertEqual(self.snapshot_price(), 5000)

    def test_frozen_budget_cannot_be_edited(self):
        self.set_status('Aprobado')
        self.assertEqual(self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(admin=30)).status, 409)
        self.assertEqual(self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1')['lines'][0].update(qty=9)).status, 409)
        self.assertEqual(self.edit('admin', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(name='Otro')).status, 409)
        self.assertEqual(self.db_value("SELECT admin FROM budgets WHERE id = 'ba1'"), 15)
        self.assertEqual(self.db_value("SELECT quantity FROM budget_items WHERE budget_id = 'ba1'"), 1)
        self.assertEqual(self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1').update(isTemplate=True)).status, 200)

    def test_editing_and_approving_in_one_step_freezes_the_new_content(self):
        def edit(s):
            target = next(b for b in s['budgets'] if b['id'] == 'ba1')
            target.update(status='Aprobado', admin=20)
            target['lines'][0]['qty'] = 3
        self.assertEqual(self.edit('a', edit).status, 200)
        self.assertEqual(self.db_value("SELECT admin FROM budgets WHERE id = 'ba1'"), 20)
        self.assertIsNotNone(self.mine()['priceSnapshot'])

    def test_snapshot_cannot_be_forged_by_the_client(self):
        self.set_status('Aprobado')
        response = self.edit('a', lambda s: next(b for b in s['budgets'] if b['id'] == 'ba1')['priceSnapshot']['materials'][0].update(price=1))
        self.assertEqual(response.status, 200)
        self.assertEqual(self.snapshot_price(), 1000)

    def test_budget_created_as_approved_is_frozen(self):
        self.assertEqual(self.edit('a', lambda s: s['budgets'].append(budget('ba2', 'PP-2026-002', status='Enviado'))).status, 200)
        self.assertIsNotNone(next(b for b in self.state('a')['budgets'] if b['id'] == 'ba2')['priceSnapshot'])


class BudgetHistoryTests(BaseCase):
    """Cada presupuesto guarda quién cambió qué y cuándo."""

    def setUp(self):
        super().setUp()
        self.assertEqual(self.edit('a', lambda s: s['budgets'].append(budget('ba1', 'PP-2026-001'))).status, 200)

    def history(self, who='a', budget_id='ba1'):
        return call('GET', f'/api/budgets/{budget_id}/history', token=self.tokens[who])

    def entries(self, who='a'):
        response = self.history(who)
        self.assertEqual(response.status, 200, response.body)
        return response.body

    def change(self, mutate, who='a'):
        response = self.edit(who, lambda s: mutate(next(b for b in s['budgets'] if b['id'] == 'ba1')))
        self.assertEqual(response.status, 200, response.body)

    def test_creation_is_recorded_with_its_author(self):
        [entry] = self.entries()
        self.assertEqual((entry['action'], entry['userName'], entry['userId']), ('create', 'Beto Presupuestos', self.budget_a['id']))
        self.assertEqual(entry['changes'][0]['type'], 'created')
        self.assertEqual(entry['changes'][0]['lines'], 1)
        self.assertTrue(entry['at'])

    def test_field_and_percentage_changes_keep_old_and_new_values(self):
        self.change(lambda b: b.update(admin=20, name='Nuevo nombre'))
        latest = self.entries()[0]
        self.assertEqual(latest['action'], 'update')
        fields = {c['field']: (c['from'], c['to']) for c in latest['changes'] if c['type'] == 'field'}
        self.assertEqual(fields, {'admin': (15, 20), 'name': ('Proyecto', 'Nuevo nombre')})

    def test_quantity_and_apu_changes_are_recorded(self):
        self.edit('admin', lambda s: s['substations'].append({**SEED['substations'][0], 'id': 's2', 'code': 'SUB-002', 'name': 'Prueba'}))
        def edit(b):
            b['lines'][0]['qty'] = 4
            b['lines'].append({'kind': 'substations', 'activityId': 's2', 'qty': 2})
        self.change(edit)
        lines = {c['activityId']: c for c in self.entries()[0]['changes'] if c['type'] == 'line'}
        self.assertEqual((lines['s1']['change'], lines['s1']['from'], lines['s1']['to'], lines['s1']['code']), ('quantity', 1, 4, 'SUB-001'))
        self.assertEqual((lines['s2']['change'], lines['s2']['to']), ('added', 2))
        self.change(lambda b: b.update(lines=[line for line in b['lines'] if line['activityId'] != 's1']))
        [removed] = [c for c in self.entries()[0]['changes'] if c['type'] == 'line']
        self.assertEqual((removed['change'], removed['activityId'], removed['from']), ('removed', 's1', 4))

    def test_status_changes_record_price_freezing(self):
        self.change(lambda b: b.update(status='Aprobado'))
        approved = self.entries()[0]['changes']
        self.assertIn({'type': 'field', 'field': 'status', 'from': 'Borrador', 'to': 'Aprobado'}, approved)
        self.assertIn({'type': 'prices', 'change': 'frozen'}, approved)
        self.change(lambda b: b.update(status='Enviado'))
        self.assertNotIn('prices', [c['type'] for c in self.entries()[0]['changes']])
        self.change(lambda b: b.update(status='Borrador'))
        self.assertIn({'type': 'prices', 'change': 'unfrozen'}, self.entries()[0]['changes'])
        self.assertEqual(len(self.entries()), 4)

    def test_template_flag_and_other_users_edits_are_recorded(self):
        self.change(lambda b: b.update(isTemplate=True))
        self.assertIn({'type': 'field', 'field': 'isTemplate', 'from': False, 'to': True}, self.entries()[0]['changes'])
        self.change(lambda b: b.update(tax=10), who='admin')
        self.assertEqual(self.entries()[0]['userName'], 'Ana Admin')

    def test_saves_without_real_changes_and_rejected_saves_leave_no_entry(self):
        self.change(lambda b: None)
        self.change(lambda b: b.update(status='Aprobado'))
        before = len(self.entries())
        self.assertEqual(self.edit('a', lambda s: s['budgets'][0].update(admin=40)).status, 409)
        self.assertEqual(len(self.entries()), before)

    def test_history_respects_budget_ownership(self):
        self.assertEqual(self.history('b').status, 403)
        self.assertEqual(self.history('prices').status, 403)
        self.assertEqual(self.history('admin').status, 200)
        self.assertEqual(self.history('a', 'no-existe').status, 404)
        self.assertEqual(call('GET', '/api/budgets/ba1/history').status, 401)

    def test_catalog_price_changes_are_recorded_in_budgets_that_use_the_resource(self):
        self.assertEqual(self.edit('prices', lambda s: s['materials'][0].update(price=1500)).status, 200)
        latest = self.entries()[0]
        self.assertEqual(latest['userName'], 'Pedro Precios')
        [change] = latest['changes']
        self.assertEqual((change['type'], change['field'], change['from'], change['to'], change['code'], change['apus']),
                         ('catalog', 'price', 1000, 1500, 'MAT-001', ['SUB-001']))

    def test_unused_resources_and_frozen_budgets_get_no_catalog_entries(self):
        self.edit('admin', lambda s: s['equipment'][0].update(rate=1))
        self.assertEqual(len(self.entries()), 1)
        self.change(lambda b: b.update(status='Aprobado'))
        count = len(self.entries())
        self.edit('admin', lambda s: s['materials'][0].update(price=9999))
        self.assertEqual(len(self.entries()), count)

    def test_apu_composition_changes_are_recorded_in_budgets_that_use_it(self):
        def edit(s):
            apu = s['substations'][0]
            apu['resources'][0]['qty'] = 5
            apu['resources'].append({'type': 'equipment', 'id': 'e1', 'qty': 1, 'performance': 4})
        self.assertEqual(self.edit('a', edit).status, 200)
        changes = {c['change']: c for c in self.entries()[0]['changes']}
        self.assertEqual((changes['resource-quantity']['from'], changes['resource-quantity']['to'], changes['resource-quantity']['resource']['code']), (2, 5, 'MAT-001'))
        self.assertEqual(changes['resource-added']['resource']['name'], 'Grua')
        self.assertEqual(changes['resource-added']['code'], 'SUB-001')

    def test_one_save_with_many_catalog_changes_makes_one_entry(self):
        def edit(s):
            s['materials'][0].update(price=2000)
            s['labor'][0].update(rate=50000, name='Tecnico senior')
        self.edit('admin', edit)
        latest = self.entries()[0]
        self.assertEqual(len(self.entries()), 2)
        self.assertEqual(sorted(c['field'] for c in latest['changes']), ['name', 'price', 'price'])

    def test_deleting_a_budget_deletes_its_history(self):
        self.assertEqual(self.edit('admin', lambda s: s['budgets'].clear()).status, 200)
        self.assertEqual(self.db_value('SELECT count(*) FROM budget_history'), 0)


class MigrationTests(unittest.TestCase):
    def test_existing_database_without_ownership_columns_is_migrated_with_backup(self):
        for suffix in ('', '-wal', '-shm'):
            Path(str(config.DB_PATH) + suffix).unlink(missing_ok=True)
        connection = sqlite3.connect(config.DB_PATH)
        connection.executescript('''
            CREATE TABLE budgets (id TEXT PRIMARY KEY, code TEXT NOT NULL UNIQUE, name TEXT NOT NULL, type TEXT NOT NULL, location TEXT NOT NULL,
              date TEXT NOT NULL, status TEXT NOT NULL, admin REAL NOT NULL DEFAULT 0, contingency REAL NOT NULL DEFAULT 0,
              profit REAL NOT NULL DEFAULT 0, tax REAL NOT NULL DEFAULT 0);
            INSERT INTO budgets VALUES ('old1', 'PP-1', 'Antiguo', 'Linea', 'Bogota', '2026-01-01', 'Borrador', 1, 1, 1, 1);
            INSERT INTO budgets VALUES ('old2', 'PP-2', 'Aprobado antiguo', 'Linea', 'Bogota', '2026-01-01', 'Aprobado', 1, 1, 1, 1);
        ''')
        connection.commit()
        connection.close()
        before = set(config.BACKUPS_DIR.glob('app.pre-usuarios-*.db')) if config.BACKUPS_DIR.exists() else set()
        database.init_database()
        self.assertEqual(len(set(config.BACKUPS_DIR.glob('app.pre-usuarios-*.db')) - before), 1)
        with database.connect() as connection:
            self.assertEqual(connection.execute("SELECT created_by FROM budgets WHERE id = 'old1'").fetchone()[0], None)
            self.assertTrue(connection.execute("SELECT created_at FROM budgets WHERE id = 'old1'").fetchone()[0])
            self.assertEqual(connection.execute("SELECT is_template FROM budgets WHERE id = 'old1'").fetchone()[0], 0)
            self.assertIsNone(connection.execute("SELECT price_snapshot_json FROM budgets WHERE id = 'old1'").fetchone()[0])
            self.assertIsNotNone(connection.execute("SELECT price_snapshot_json FROM budgets WHERE id = 'old2'").fetchone()[0])
        admin = service.create_user('Admin', 'admin@migracion.co', PASSWORD, 'admin')
        from backend.auth import models
        with database.connect() as connection:
            models.adopt_orphan_budgets(connection)
            self.assertEqual(connection.execute("SELECT created_by FROM budgets WHERE id = 'old1'").fetchone()[0], admin['id'])


class HttpLayerTests(BaseCase):
    """Servidor real en un puerto libre: protección de rutas estáticas, cookies y cabeceras."""

    @classmethod
    def setUpClass(cls):
        import server
        server.Handler.log_message = lambda *args, **kwargs: None      # sin ruido en la salida
        cls.httpd = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler)
        cls.port = cls.httpd.server_address[1]
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    class _NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    def request(self, method, path, body=None, cookie=None, headers=None):
        opener = urllib.request.build_opener(self._NoRedirect)
        request = urllib.request.Request(f'http://127.0.0.1:{self.port}{path}', method=method,
                                         data=json.dumps(body).encode() if body is not None else None,
                                         headers={'Content-Type': 'application/json', **(headers or {}), **({'Cookie': cookie} if cookie else {})})
        try:
            response = opener.open(request)
        except urllib.error.HTTPError as error:
            response = error
        with response:
            return response.status, dict(response.headers), response.read()

    def test_login_page_is_public_but_the_app_is_not(self):
        self.assertEqual(self.request('GET', '/login.html')[0], 200)
        self.assertEqual(self.request('GET', '/styles.css')[0], 200)
        status, headers, _ = self.request('GET', '/')
        self.assertEqual((status, headers['Location']), (302, '/login.html'))
        self.assertEqual(self.request('GET', '/index.html')[0], 302)
        for path in ('/app.js', '/xlsx-mini.js', '/core/seed.js', '/ui/renderers.js', '/../server.py', '/%2e%2e/server.py', '//app.js', '/login.html/../app.js'):
            self.assertIn(self.request('GET', path)[0], (401, 404), path)

    def test_authenticated_user_gets_the_app_and_is_redirected_away_from_login(self):
        cookie = f"session={self.tokens['a']}"
        self.assertEqual(self.request('GET', '/', cookie=cookie)[0], 200)
        self.assertEqual(self.request('GET', '/app.js', cookie=cookie)[0], 200)
        self.assertEqual(self.request('GET', '/login.html', cookie=cookie)[0], 302)
        self.assertEqual(self.request('GET', '/core/', cookie=cookie)[0], 404)        # sin listado de directorios

    def test_login_over_http_and_api_access_with_cookie(self):
        status, headers, body = self.request('POST', '/api/auth/login', {'email': 'beto@empresa.co', 'password': PASSWORD})
        self.assertEqual(status, 200)
        self.assertIn('HttpOnly', headers['Set-Cookie'])
        cookie = headers['Set-Cookie'].split(';')[0]
        status, _, body = self.request('GET', '/api/state', cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)['budgets'], [])
        self.assertEqual(self.request('GET', '/api/users', cookie=cookie)[0], 403)

    def test_cross_origin_writes_and_wrong_content_type_are_rejected(self):
        cookie = f"session={self.tokens['admin']}"
        status, *_ = self.request('POST', '/api/users', TestUser.NEW, cookie=cookie, headers={'Origin': 'http://sitio-malicioso.example'})
        self.assertEqual(status, 403)
        status, *_ = self.request('POST', '/api/users', TestUser.NEW, cookie=cookie, headers={'Origin': f'http://127.0.0.1:{self.port}'})
        self.assertEqual(status, 201)
        status, *_ = self.request('POST', '/api/users', None, cookie=cookie, headers={'Content-Type': 'text/plain'})
        self.assertEqual(status, 400)     # sin cuerpo: JSON vacío no válido para crear
        opener = urllib.request.build_opener()
        raw = urllib.request.Request(f'http://127.0.0.1:{self.port}/api/state', method='PUT', data=b'x=1', headers={'Content-Type': 'text/plain', 'Cookie': cookie})
        with self.assertRaises(urllib.error.HTTPError) as caught:
            opener.open(raw)
        self.assertEqual(caught.exception.code, 415)

    def test_security_headers_are_present(self):
        _, headers, _ = self.request('GET', '/login.html')
        self.assertEqual(headers['X-Content-Type-Options'], 'nosniff')
        self.assertEqual(headers['X-Frame-Options'], 'DENY')
        _, headers, _ = self.request('GET', '/api/auth/me')
        self.assertEqual(headers['Cache-Control'], 'no-store')

    def test_unknown_api_routes_and_methods(self):
        cookie = f"session={self.tokens['admin']}"
        self.assertEqual(self.request('GET', '/api/nada', cookie=cookie)[0], 404)
        self.assertEqual(self.request('DELETE', '/api/state', cookie=cookie)[0], 405)


class TestUser:
    NEW = {'name': 'Por HTTP', 'email': 'http@empresa.co', 'password': 'clave-inicial-123', 'role': 'prices', 'active': True}


if __name__ == '__main__':
    unittest.main()
