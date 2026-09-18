// Cliente de autenticación: sesión, permisos del usuario y llamadas a la API.
// La interfaz solo usa esto para MOSTRAR u OCULTAR opciones; la autorización real
// se valida siempre en el servidor.
const Auth = (() => {
  let user = null;

  function redirectToLogin() {
    window.location.replace('/login.html');
  }

  // fetch con cookies de sesión; si el servidor responde 401 la sesión terminó.
  async function api(url, options = {}) {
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
    try { await fetch('/api/auth/logout', { method: 'POST', credentials: 'same-origin' }); } catch (error) { /* se cierra igual */ }
    try {
      if ('caches' in window) (await caches.keys()).forEach((key) => caches.delete(key));
    } catch (error) { /* la caché es opcional */ }
    redirectToLogin();
  }

  return { api, json, load, can, canAny, logout, get user() { return user; } };
})();
