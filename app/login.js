(() => {
  // En GitHub Pages (sin servidor) no hay login: se entra directo a la demostración.
  if (/\.github\.io$/i.test(window.location.hostname)) {
    window.location.replace('./');
    return;
  }
  const form = document.getElementById('login-form');
  const email = document.getElementById('login-email');
  const password = document.getElementById('login-password');
  const submit = document.getElementById('login-submit');
  const errorBox = document.getElementById('login-error');
  const toggle = document.getElementById('toggle-password');

  function showError(message) {
    errorBox.textContent = message;
    errorBox.hidden = !message;
  }

  toggle.addEventListener('click', () => {
    const reveal = password.type === 'password';
    password.type = reveal ? 'text' : 'password';
    toggle.textContent = reveal ? 'Ocultar' : 'Mostrar';
    toggle.setAttribute('aria-pressed', String(reveal));
    toggle.setAttribute('aria-label', reveal ? 'Ocultar contraseña' : 'Mostrar contraseña');
  });

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    showError('');
    if (!email.value.trim() || !password.value) {
      showError('Ingresa tu correo electrónico y tu contraseña.');
      (email.value.trim() ? password : email).focus();
      return;
    }
    submit.disabled = true;
    submit.textContent = 'Ingresando…';
    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email.value.trim(), password: password.value })
      });
      if (response.ok) {
        window.location.replace('/');
        return;
      }
      const data = await response.json().catch(() => ({}));
      showError(data.error || 'No se pudo iniciar sesión.');
      password.value = '';
      password.focus();
    } catch (error) {
      showError('No se pudo conectar con el servidor. Verifica que la aplicación esté en ejecución.');
    }
    submit.disabled = false;
    submit.textContent = 'Iniciar sesión';
  });
})();
