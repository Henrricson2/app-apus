// Cliente de autenticación: sesión, permisos del usuario y llamadas a la API.
// La interfaz solo usa esto para MOSTRAR u OCULTAR opciones; la autorización real
// se valida siempre en el servidor.
//
// MODO DEMO: cuando la app se abre desde GitHub Pages (*.github.io) o con ?demo en la URL
// no hay servidor Python. Entonces se entra como administrador de demostración y los datos
// se guardan solo en el navegador (localStorage), partiendo de los datos de ejemplo.
const DEMO_MODE = /\.github\.io$/i.test(window.location.hostname) || new URLSearchParams(window.location.search).has('demo');
const DEMO_STATE_KEY = 'presupuesto-henrricson-demo-state-v1';
const DEMO_USER = {
  id: 'demo-admin', name: 'Usuario demo', email: 'demo@ejemplo.co', role: 'admin', roleName: 'Administrador (demo)',
  permissions: ['users:manage', 'budgets:read:any', 'budgets:read:own', 'budgets:create', 'budgets:update:any', 'budgets:update:own',
    'budgets:delete:any', 'budgets:delete:own', 'apu:read', 'apu:write', 'catalog:read', 'catalog:write', 'catalog:price:write',
    'summary:read:any', 'summary:read:own']
};

const DemoApi = (() => {
  const SECTIONS = ['materials', 'labor', 'equipment', 'transport', 'substations', 'lines', 'budgets'];
  const empty = () => Object.fromEntries(SECTIONS.map((key) => [key, []]));
  function readState() {
    try { return JSON.parse(localStorage.getItem(DEMO_STATE_KEY)) || empty(); } catch (error) { return empty(); }
  }
  function respond(status, body) {
    return new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
  }
  async function handle(url, options = {}) {
    const path = url.split('?')[0];
    const method = (options.method || 'GET').toUpperCase();
    if (path === '/api/auth/me') return respond(200, DEMO_USER);
    if (path === '/api/state' && method === 'GET') return respond(200, readState());
    if (path === '/api/state' && method === 'PUT') {
      const body = JSON.parse(options.body || '{}');
      try { localStorage.setItem(DEMO_STATE_KEY, JSON.stringify(body.state || empty())); } catch (error) { /* sin almacenamiento: solo en memoria */ }
      return respond(200, { ok: true, adjustments: {} });
    }
    if (/^\/api\/budgets\/[^/]+\/history$/.test(path)) return respond(200, []);
    if (path === '/api/users') return respond(200, [DEMO_USER]);
    if (path === '/api/roles' || path === '/api/permissions') return respond(200, []);
    return respond(501, { error: 'Esta opción necesita el servidor y no está disponible en la versión de demostración.' });
  }
  function showBanner() {
    const banner = document.createElement('div');
    banner.textContent = 'Versión de demostración: los datos son de ejemplo y se guardan solo en este navegador.';
    banner.style.cssText = 'position:fixed;left:50%;bottom:12px;transform:translateX(-50%);z-index:50;background:#17324D;color:#fff;padding:8px 14px;border-radius:999px;font:600 12px/1.3 system-ui,sans-serif;box-shadow:0 4px 14px rgba(0,0,0,.2);max-width:92vw;text-align:center;pointer-events:none';
    document.body.appendChild(banner);
  }
  if (DEMO_MODE) {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', showBanner); else showBanner();
  }
  return { handle, reset: () => localStorage.removeItem(DEMO_STATE_KEY) };
})();

const Auth = (() => {
  let user = null;

  function redirectToLogin() {
    window.location.replace('/login.html');
  }

  // fetch con cookies de sesión; si el servidor responde 401 la sesión terminó.
  async function api(url, options = {}) {
    if (DEMO_MODE) return DemoApi.handle(url, options);
    const headers = { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...(options.headers || {}) };
    const response = await fetch(url, { credentials: 'same-origin', ...options, headers });
    if (response.status === 401 && !url.startsWith('/api/auth/login')) {
      redirectToLogin();
      throw new Error('Sesión finalizada.');
    }
    return response;
  }

  // Devuelve el JSON de la respuesta o lanza un Error con el mensaje del servidor.
  async function json(url, options = {}) {
    const response = await api(url, options);
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const error = new Error(data.error || 'No se pudo completar la operación.');
      error.status = response.status;
      throw error;
    }
    return data;
  }

  async function load() {
    user = await json('/api/auth/me', { cache: 'no-store' });
    return user;
  }

  const can = (permission) => !!user && user.permissions.includes(permission);
  const canAny = (...permissions) => permissions.some(can);

  async function logout() {
    if (DEMO_MODE) {
      DemoApi.reset(); // en la demo "cerrar sesión" restablece los datos de ejemplo
      window.location.reload();
      return;
    }
    try { await fetch('/api/auth/logout', { method: 'POST', credentials: 'same-origin' }); } catch (error) { /* se cierra igual */ }
    try {
      if ('caches' in window) (await caches.keys()).forEach((key) => caches.delete(key));
    } catch (error) { /* la caché es opcional */ }
    redirectToLogin();
  }

  return { api, json, load, can, canAny, logout, get user() { return user; } };
})();
