// Administración → Usuarios. Solo el rol con permiso "users:manage" ve esta sección,
// y el servidor vuelve a validar cada operación (crear, editar, activar/desactivar).
const usersAdmin = { users: [], roles: [], permissions: [] };

function renderUsers() {
  return `${renderPageHead('Usuarios', 'Administración de cuentas: crea usuarios, asigna roles y activa o desactiva el acceso.', '<button class="btn btn-primary" data-action="new-user">+ Crear usuario</button>')}
    <section class="card"><div class="section-head"><h2>Usuarios registrados</h2><span class="badge" id="users-count"></span></div><div class="table-wrap" id="users-table"><div class="empty">Cargando usuarios…</div></div></section>
    <section class="card" style="margin-top:18px"><div class="section-head"><h2>Roles y permisos</h2><span class="muted small">Se guardan en la base de datos: agregar un rol o un permiso no requiere modificar la aplicación.</span></div><div class="table-wrap" id="roles-table"></div></section>`;
}

async function loadUsersView() {
  try {
    const [users, roles, permissions] = await Promise.all([Auth.json('/api/users'), Auth.json('/api/roles'), Auth.json('/api/permissions')]);
    Object.assign(usersAdmin, { users, roles, permissions });
    if (state.currentView !== 'users') return;
    renderUsersTable();
    renderRolesMatrix();
  } catch (error) {
    toast(error.message, 'warn');
    const table = $('#users-table');
    if (table) table.innerHTML = `<div class="empty">${esc(error.message)}</div>`;
  }
}

function renderUsersTable() {
  const table = $('#users-table');
  if (!table) return;
  $('#users-count').textContent = `${usersAdmin.users.length} usuarios`;
  const rows = usersAdmin.users.map((user) => {
    const isSelf = user.id === Auth.user.id;
    const created = (user.createdAt || '').slice(0, 10);
    return `<tr><td><strong>${esc(user.name)}</strong>${isSelf ? ' <span class="badge">Tú</span>' : ''}</td><td>${esc(user.email)}</td><td><span class="badge badge-gold">${esc(user.roleName)}</span></td><td>${user.active ? '<span class="badge badge-green">Activo</span>' : '<span class="badge badge-red">Inactivo</span>'}</td><td>${esc(created)}</td><td><button class="table-action" data-action="edit-user" data-id="${esc(user.id)}">Editar</button> <button class="table-action ${user.active ? 'table-action-danger' : ''}" data-action="toggle-user" data-id="${esc(user.id)}" ${isSelf ? 'disabled title="No puedes desactivar tu propia cuenta"' : ''}>${user.active ? 'Desactivar' : 'Activar'}</button></td></tr>`;
  }).join('');
  table.innerHTML = `<table><thead><tr><th>Nombre</th><th>Correo</th><th>Rol</th><th>Estado</th><th>Creado</th><th></th></tr></thead><tbody>${rows}</tbody></table>`;
  $$('[data-action]', table).forEach((button) => button.addEventListener('click', () => handleAction(button.dataset.action, button.dataset)));
}

function renderRolesMatrix() {
  const table = $('#roles-table');
  if (!table) return;
  const head = usersAdmin.roles.map((role) => `<th>${esc(role.name)}</th>`).join('');
  const rows = usersAdmin.permissions.map((permission) => `<tr><td>${esc(permission.description)}<br><code>${esc(permission.code)}</code></td>${usersAdmin.roles.map((role) => (role.permissions.includes(permission.code) ? '<td class="perm-yes">✓</td>' : '<td class="perm-no">–</td>')).join('')}</tr>`).join('');
  table.innerHTML = `<table class="perm-matrix"><thead><tr><th>Permiso</th>${head}</tr></thead><tbody>${rows}</tbody></table>`;
}

function userForm(user) {
  const editing = !!user;
  const isSelf = editing && user.id === Auth.user.id;
  const roleOptions = usersAdmin.roles.map((role) => `<option value="${esc(role.code)}" ${user && user.role === role.code ? 'selected' : ''}>${esc(role.name)}</option>`).join('');
  const lockNote = isSelf ? '<p class="muted small">No puedes cambiar tu propio rol ni desactivar tu propia cuenta.</p>' : '';
  return `<form autocomplete="off"><div class="form-grid">${fieldHtml('Nombre', 'name', user?.name || '', 'text', true, 'maxlength="120"')}${fieldHtml('Correo electrónico', 'email', user?.email || '', 'email', true, 'autocomplete="off"')}${fieldHtml(editing ? 'Nueva contraseña (opcional)' : 'Contraseña inicial', 'password', '', 'password', !editing, 'autocomplete="new-password" minlength="10"')}<div class="field-group"><label class="field-label" for="field-role">Rol *</label><select class="select" id="field-role" name="role" required ${isSelf ? 'disabled' : ''}>${roleOptions}</select></div><div class="field-group"><label class="field-label" for="field-active">Estado</label><select class="select" id="field-active" name="active" ${isSelf ? 'disabled' : ''}><option value="true" ${!user || user.active ? 'selected' : ''}>Activo</option><option value="false" ${user && !user.active ? 'selected' : ''}>Inactivo</option></select></div></div><p class="muted small">La contraseña debe tener al menos 10 caracteres.${editing ? ' Si la cambias, se cierran las sesiones abiertas de ese usuario.' : ''}</p>${lockNote}<p class="login-error" id="user-form-error" role="alert" hidden></p><div class="form-footer"><button type="button" class="btn" data-action="close-modal">Cancelar</button><button type="submit" class="btn btn-primary">${editing ? 'Guardar cambios' : 'Crear usuario'}</button></div></form>`;
}

function openUserModal(id = null) {
  const user = id ? usersAdmin.users.find((item) => item.id === id) : null;
  if (id && !user) return;
  openModal(id ? 'Editar usuario' : 'Crear usuario', userForm(user), async (formData, form) => {
    const errorBox = $('#user-form-error', form);
    const submit = $('button[type="submit"]', form);
    errorBox.hidden = true;
    submit.disabled = true;
    try {
      const values = { name: formData.get('name').trim(), email: formData.get('email').trim(), password: formData.get('password') };
      if (formData.has('role')) values.role = formData.get('role');
      if (formData.has('active')) values.active = formData.get('active') === 'true';
      if (user) {
        const changes = {};
        ['name', 'email', 'role', 'active'].forEach((key) => { if (key in values && values[key] !== user[key]) changes[key] = values[key]; });
        if (values.password) changes.password = values.password;
        if (Object.keys(changes).length) await Auth.json(`/api/users/${encodeURIComponent(user.id)}`, { method: 'PATCH', body: JSON.stringify(changes) });
      } else {
        await Auth.json('/api/users', { method: 'POST', body: JSON.stringify(values) });
      }
      closeModal();
      toast(user ? 'Usuario actualizado.' : 'Usuario creado correctamente.');
      loadUsersView();
    } catch (error) {
      errorBox.textContent = error.message;
      errorBox.hidden = false;
      submit.disabled = false;
    }
  });
}

async function toggleUserActive(id) {
  const user = usersAdmin.users.find((item) => item.id === id);
  if (!user) return;
  try {
    await Auth.json(`/api/users/${encodeURIComponent(id)}`, { method: 'PATCH', body: JSON.stringify({ active: !user.active }) });
    toast(user.active ? 'Usuario desactivado.' : 'Usuario activado.');
    loadUsersView();
  } catch (error) {
    toast(error.message, 'warn');
  }
}

function handleUserAction(action, data) {
  if (!Auth.can('users:manage')) return deny();
  if (action === 'new-user') return openUserModal();
  if (action === 'edit-user') return openUserModal(data.id);
  if (action === 'toggle-user') return toggleUserActive(data.id);
}
