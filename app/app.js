const STORAGE_KEY = 'presupuesto-henrricson-db-v1';

const seedData = {
  materials: [
    { id: 'm1', code: 'MAT-CBL-001', name: 'Cable de control', category: 'Control', unit: 'm', spec: '12 conductores / 600 V', brand: 'Generico', price: 18450, supplier: 'ElectroAndes', region: 'Bogota', updated: '2026-07-18', status: 'Activo' },
    { id: 'm2', code: 'MAT-PST-014', name: 'Poste de concreto', category: 'Posteria', unit: 'und', spec: '12 m / 510 daN', brand: 'Concretos Nacionales', price: 1240000, supplier: 'Postes del Centro', region: 'Bogota', updated: '2026-07-20', status: 'Activo' },
    { id: 'm3', code: 'MAT-PAT-008', name: 'Cable cobre desnudo', category: 'Puesta a tierra', unit: 'm', spec: '35 mm2', brand: 'Generico', price: 31800, supplier: 'CobreCol', region: 'Medellin', updated: '2026-07-17', status: 'Activo' },
    { id: 'm4', code: 'MAT-AIS-022', name: 'Aislador polimerico', category: 'Aislamiento', unit: 'und', spec: '15 kV / suspension', brand: 'Aislantes Andinos', price: 146000, supplier: 'ElectroAndes', region: 'Bogota', updated: '2026-06-08', status: 'Revisar precio' },
    { id: 'm5', code: 'MAT-INT-101', name: 'Interruptor de alta tension', category: 'Proteccion AT', unit: 'und', spec: '115 kV / 2000 A', brand: 'Marca de referencia', price: 285000000, supplier: 'Proveedor especializado', region: 'Nacional', updated: '2026-07-14', status: 'Activo' },
    { id: 'm6', code: 'MAT-CEL-054', name: 'Celda de media tension', category: 'Proteccion MT', unit: 'und', spec: '15 kV / metal clad', brand: 'Marca de referencia', price: 18500000, supplier: 'Proveedor especializado', region: 'Nacional', updated: '2026-07-12', status: 'Activo' },
    { id: 'm7', code: 'MAT-CON-003', name: 'Concreto estructural', category: 'Obra civil', unit: 'm3', spec: '3000 psi', brand: 'Planta local', price: 520000, supplier: 'Concretos del Valle', region: 'Cali', updated: '2026-07-19', status: 'Activo' }
  ],
  labor: [
    { id: 'l1', code: 'MO-ING-001', name: 'Ingeniero electricista', category: 'Ingenieria', unit: 'jornal', rate: 95000, updated: '2026-07-10', status: 'Activo' },
    { id: 'l2', code: 'MO-TEC-002', name: 'Tecnico electricista', category: 'Montaje', unit: 'jornal', rate: 42000, updated: '2026-07-10', status: 'Activo' },
    { id: 'l3', code: 'MO-CUA-003', name: 'Cuadrilla de montaje', category: 'Montaje', unit: 'jornal', rate: 540000, updated: '2026-07-10', status: 'Activo' }
  ],
  equipment: [
    { id: 'e1', code: 'EQ-GRU-001', name: 'Grua movil', category: 'Izaje', unit: 'hora', rate: 185000, capacity: '35 t', mode: 'Alquilado', updated: '2026-07-15', status: 'Activo' },
    { id: 'e2', code: 'EQ-MEG-002', name: 'Megger de aislamiento', category: 'Pruebas', unit: 'dia', rate: 260000, capacity: '5 kV', mode: 'Propio', updated: '2026-07-08', status: 'Activo' },
    { id: 'e3', code: 'EQ-RET-003', name: 'Equipo de tensionado', category: 'Conductores', unit: 'dia', rate: 480000, capacity: 'Linea aerea', mode: 'Alquilado', updated: '2026-07-11', status: 'Activo' }
  ],
  transport: [
    { id: 't1', code: 'TR-CAM-001', name: 'Camion plataforma', category: 'Carga', unit: 'viaje', rate: 580000, capacity: '10 t', route: 'Regional', updated: '2026-07-13', status: 'Activo' },
    { id: 't2', code: 'TR-CBJ-002', name: 'Cama baja', category: 'Carga especial', unit: 'viaje', rate: 1850000, capacity: '35 t', route: 'Nacional', updated: '2026-07-09', status: 'Activo' },
    { id: 't3', code: 'TR-PER-003', name: 'Transporte de personal', category: 'Personal', unit: 'viaje', rate: 310000, capacity: '12 personas', route: 'Local', updated: '2026-07-16', status: 'Activo' }
  ],
  substations: [
    { id: 's1', code: 'SUB-AT-118', name: 'Montaje de interruptor AT', category: 'Equipos AT', unit: 'und', family: 'Alta tension', version: 2, status: 'Aprobado', resources: [{ type: 'materials', id: 'm5', qty: 1 }, { type: 'labor', id: 'l2', qty: 8 }, { type: 'equipment', id: 'e1', qty: 3 }, { type: 'transport', id: 't2', qty: 1 }], updated: '2026-07-14' },
    { id: 's2', code: 'SUB-MT-022', name: 'Montaje de celda de media tension', category: 'Equipos MT', unit: 'und', family: 'Media tension', version: 3, status: 'Aprobado', resources: [{ type: 'materials', id: 'm6', qty: 1 }, { type: 'labor', id: 'l2', qty: 6 }, { type: 'equipment', id: 'e2', qty: 1 }, { type: 'transport', id: 't1', qty: 1 }], updated: '2026-07-12' },
    { id: 's3', code: 'SUB-CIV-010', name: 'Cimentacion para transformador', category: 'Obra civil', unit: 'm3', family: 'Obra civil', version: 4, status: 'Aprobado', resources: [{ type: 'materials', id: 'm7', qty: 1 }, { type: 'labor', id: 'l3', qty: 0.4 }, { type: 'equipment', id: 'e1', qty: 1 }, { type: 'transport', id: 't1', qty: 1 }], updated: '2026-07-11' },
    { id: 's4', code: 'SUB-PRU-006', name: 'Prueba de resistencia de tierra', category: 'Pruebas', unit: 'und', family: 'Pruebas', version: 1, status: 'Aprobado', resources: [{ type: 'labor', id: 'l1', qty: 3 }, { type: 'equipment', id: 'e2', qty: 1 }, { type: 'transport', id: 't3', qty: 1 }], updated: '2026-07-08' }
  ],
  lines: [
    { id: 'a1', code: 'LIN-AT-001', name: 'Montaje de estructura terminal', category: 'Estructuras', unit: 'und', family: 'AT', version: 1, status: 'Aprobado', resources: [{ type: 'materials', id: 'm2', qty: 2 }, { type: 'labor', id: 'l3', qty: 1 }, { type: 'equipment', id: 'e1', qty: 2 }, { type: 'transport', id: 't1', qty: 1 }], updated: '2026-07-13' },
    { id: 'a2', code: 'LIN-MT-034', name: 'Izaje y montaje de poste', category: 'Posteria', unit: 'und', family: 'MT', version: 3, status: 'Aprobado', resources: [{ type: 'materials', id: 'm2', qty: 1 }, { type: 'materials', id: 'm4', qty: 3 }, { type: 'labor', id: 'l3', qty: 0.5 }, { type: 'equipment', id: 'e1', qty: 1 }, { type: 'transport', id: 't1', qty: 1 }], updated: '2026-07-18' },
    { id: 'a3', code: 'LIN-BT-012', name: 'Tendido de conductor de red', category: 'Conductores', unit: 'km', family: 'BT', version: 4, status: 'En revision', resources: [{ type: 'materials', id: 'm1', qty: 1000 }, { type: 'labor', id: 'l3', qty: 2 }, { type: 'equipment', id: 'e3', qty: 1 }, { type: 'transport', id: 't1', qty: 1 }], updated: '2026-07-17' },
    { id: 'a4', code: 'LIN-ESP-007', name: 'Cruce de carretera con permisos', category: 'Cruces especiales', unit: 'und', family: 'MT', version: 1, status: 'Borrador', resources: [{ type: 'labor', id: 'l1', qty: 4 }, { type: 'labor', id: 'l3', qty: 1 }, { type: 'equipment', id: 'e1', qty: 2 }, { type: 'transport', id: 't3', qty: 2 }], updated: '2026-07-16' }
  ],
  budgets: [
    { id: 'b1', code: 'PP-2026-018', name: 'SE Norte - ampliacion bahia', type: 'Subestacion AT', location: 'Bogota', date: '2026-07-22', status: 'En revision', admin: 15, contingency: 5, profit: 5, tax: 19, lines: [{ kind: 'substations', activityId: 's1', qty: 1 }, { kind: 'substations', activityId: 's4', qty: 2 }] },
    { id: 'b2', code: 'PP-2026-017', name: 'Linea MT La Esperanza', type: 'Linea MT', location: 'Cundinamarca', date: '2026-07-20', status: 'Preliminar', admin: 15, contingency: 5, profit: 5, tax: 19, lines: [{ kind: 'lines', activityId: 'a2', qty: 185 }, { kind: 'lines', activityId: 'a3', qty: 4 }] },
    { id: 'b3', code: 'PP-2026-011', name: 'Reposicion red BT Centro', type: 'Linea BT', location: 'Medellin', date: '2026-07-08', status: 'Aprobado', admin: 15, contingency: 5, profit: 5, tax: 19, lines: [{ kind: 'lines', activityId: 'a3', qty: 2 }] }
  ]
};

function loadDb() {
  return normalizeDb(structuredClone(seedData));
}

function normalizeDb(db) {
  const normalized = {
    ...db,
    labor: Array.isArray(db.labor) ? db.labor : [],
    transport: Array.isArray(db.transport) ? db.transport : [],
    substations: Array.isArray(db.substations) ? db.substations : [],
    lines: Array.isArray(db.lines) ? db.lines : []
  };
  normalized.labor = normalized.labor.map((item) => {
    const { performance, region, ...labor } = item;
    return { ...labor, unit: 'jornal' };
  });
  normalized.transport = normalized.transport.map((item) => ({ ...item, unit: 'viaje' }));
  normalized.substations = normalized.substations.map(normalizeActivity);
  normalized.lines = normalized.lines.map(normalizeActivity);
  return normalized;
}

const PERFORMANCE_RESOURCE_TYPES = new Set(['labor', 'equipment', 'transport']);

function normalizeActivity(activity) {
  return {
    ...activity,
    resources: Array.isArray(activity.resources) ? activity.resources.map((resource) => ({
      ...resource,
      applyPerformance: PERFORMANCE_RESOURCE_TYPES.has(resource.type),
      performance: PERFORMANCE_RESOURCE_TYPES.has(resource.type) ? (Number(resource.performance) > 0 ? Number(resource.performance) : 1) : null
    })) : []
  };
}

const state = {
  db: loadDb(),
  baseline: null, // copia del último estado sincronizado con el servidor (sirve para calcular qué cambió)
  currentView: 'dashboard',
  historyBudgetId: null, // presupuesto elegido en la pestaña "Historial de cambios"
  installPrompt: null
};

const viewLabels = {
  dashboard: 'Resumen', budgets: 'Presupuestos', history: 'Historial de cambios', substations: 'Subestaciones / APUs', lines: 'Lineas AT / MT / BT',
  materials: 'Materiales', labor: 'Mano de obra', equipment: 'Equipos', transport: 'Transporte', prices: 'Actualizar precios', reports: 'Reportes', users: 'Usuarios'
};

const resourceConfig = {
  materials: { title: 'Materiales', singular: 'material', units: ['und', 'm', 'm2', 'm3', 'kg', 'lote'], fields: ['code', 'name', 'category', 'unit', 'spec', 'brand', 'price', 'supplier', 'region', 'status'], search: ['code', 'name', 'category', 'spec', 'brand'] },
  labor: { title: 'Mano de obra', singular: 'registro de mano de obra', units: ['jornal'], fields: ['code', 'name', 'category', 'unit', 'rate', 'status'], search: ['code', 'name', 'category'] },
  equipment: { title: 'Equipos', singular: 'equipo', units: ['hora', 'dia'], fields: ['code', 'name', 'category', 'unit', 'rate', 'capacity', 'mode', 'status'], search: ['code', 'name', 'category', 'capacity'] },
  transport: { title: 'Transporte', singular: 'servicio de transporte', units: ['viaje'], fields: ['code', 'name', 'category', 'unit', 'rate', 'capacity', 'route', 'status'], search: ['code', 'name', 'category', 'route'] }
};

const $ = (selector, parent = document) => parent.querySelector(selector);
const $$ = (selector, parent = document) => [...parent.querySelectorAll(selector)];
const money = (value) => new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(Number(value) || 0);
const number = (value) => new Intl.NumberFormat('es-CO', { maximumFractionDigits: 2 }).format(Number(value) || 0);
const today = () => new Date().toISOString().slice(0, 10);
const uid = (prefix) => `${prefix}-${Date.now()}-${Math.random().toString(16).slice(2, 7)}`;
const esc = (value) => String(value ?? '').replace(/[&<>'"]/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#039;', '"': '&quot;' }[char]));

// Prefijos para el codigo (llave primaria) que se genera automaticamente.
const CODE_PREFIX = { materials: 'MAT', labor: 'MO', equipment: 'EQ', transport: 'TR', substations: 'SUB', lines: 'LIN' };

const RESOURCE_TYPE_LABELS = { materials: 'Material', labor: 'Mano de obra', equipment: 'Equipo', transport: 'Transporte' };

// Estados posibles de un presupuesto/proyecto.
const BUDGET_STATUSES = ['Borrador', 'Preliminar', 'En revision', 'Aprobado', 'Enviado', 'Cerrado', 'Anulado'];
// En estos estados el presupuesto usa la foto de precios que guardo el servidor al aprobarlo.
const FROZEN_STATUSES = ['Aprobado', 'Enviado', 'Cerrado'];
const isFrozenBudget = (budget) => Boolean(budget) && FROZEN_STATUSES.includes(budget.status);

function nextCode(kind) {
  const prefix = CODE_PREFIX[kind] || 'REG';
  const list = collection(kind);
  const re = new RegExp('^' + prefix + '-(?:.*-)?(\\d+)$');
  let max = 0;
  list.forEach((item) => { const match = re.exec(item.code || ''); if (match) max = Math.max(max, parseInt(match[1], 10)); });
  const codes = new Set(list.map((item) => item.code));
  let n = max + 1;
  let code = `${prefix}-${String(n).padStart(3, '0')}`;
  while (codes.has(code)) { n += 1; code = `${prefix}-${String(n).padStart(3, '0')}`; }
  return code;
}

// Guarda enviando el estado base (el último recibido del servidor) y el estado actual.
// El servidor calcula qué cambió, autoriza cada cambio según el rol y lo aplica de forma atómica.
let saveChain = Promise.resolve();

function saveDb() {
  const snapshot = structuredClone(state.db);
  const send = async () => {
    try {
      const data = await Auth.json('/api/state', { method: 'PUT', body: JSON.stringify({ base: state.baseline || {}, state: snapshot }) });
      state.baseline = snapshot;
      applyServerAdjustments(data.adjustments);
      // Al aprobar (o regresar a borrador) el servidor toma o borra la foto de precios: se recarga para verla.
      if ((snapshot.budgets || []).some((budget) => isFrozenBudget(budget) !== Boolean(budget.priceSnapshot))) await reloadFromServer();
      return data;
    } catch (error) {
      console.error(error);
      toast(error.message || 'No se pudo guardar en la base de datos.', 'warn');
      await reloadFromServer(); // descarta el cambio local rechazado y vuelve al estado real
      throw error;
    }
  };
  const job = saveChain.then(send);
  saveChain = job.catch(() => {});
  return job;
}

function applyServerAdjustments(adjustments) {
  const codes = adjustments && adjustments.budgets;
  if (!codes) return;
  Object.entries(codes).forEach(([id, code]) => {
    [state.db, state.baseline].forEach((db) => {
      const budget = db && db.budgets.find((item) => item.id === id);
      if (budget) budget.code = code;
    });
    toast(`El código del presupuesto se ajustó a ${code} porque el anterior ya existía.`, 'warn');
  });
  renderView();
}

async function reloadFromServer() {
  try {
    state.db = normalizeDb(await Auth.json(`/api/state?ts=${Date.now()}`, { cache: 'no-store' }));
    state.baseline = structuredClone(state.db);
    renderView();
  } catch (error) {
    console.error(error);
  }
}

function collection(kind) {
  return (state.priceOverlay || state.db)[kind] || [];
}

// Catalogos con los precios congelados del presupuesto (si esta Aprobado / Enviado / Cerrado).
function budgetPriceDb(budget) {
  const snap = isFrozenBudget(budget) && budget.priceSnapshot;
  if (!snap) return null;
  const merged = { ...state.db };
  ['materials', 'labor', 'equipment', 'transport', 'substations', 'lines'].forEach((section) => {
    const isActivity = section === 'substations' || section === 'lines';
    const frozen = new Map((snap[section] || []).map((item) => [item.id, isActivity ? normalizeActivity(item) : item]));
    if (!frozen.size) return;
    const current = state.db[section] || [];
    const currentIds = new Set(current.map((item) => item.id));
    merged[section] = [...current.map((item) => frozen.get(item.id) || item), ...[...frozen.values()].filter((item) => !currentIds.has(item.id))];
  });
  return merged;
}

function withBudgetPrices(budget, fn) {
  const overlay = state.priceOverlay ? null : budgetPriceDb(budget);
  if (!overlay) return fn();
  state.priceOverlay = overlay;
  try { return fn(); } finally { state.priceOverlay = null; }
}

function resourceById(type, id) {
  return collection(type).find((item) => item.id === id);
}

function resourceValue(type, resource) {
  if (!resource) return 0;
  return Number(resource.price ?? resource.rate ?? 0);
}

function activityCollection(kind) {
  return collection(kind === 'lines' ? 'lines' : 'substations');
}

function activityById(kind, id) {
  return activityCollection(kind).find((item) => item.id === id);
}

function activityCost(kind, activity) {
  if (!activity) return 0;
  return activity.resources.reduce((total, resource) => {
    const item = resourceById(resource.type, resource.id);
    const baseCost = resourceValue(resource.type, item) * Number(resource.qty || 0);
    const performance = Number(resource.performance);
    const usesPerformance = PERFORMANCE_RESOURCE_TYPES.has(resource.type) && performance > 0;
    return total + (usesPerformance ? baseCost / performance : baseCost);
  }, 0);
}

function budgetCost(budget) {
  return withBudgetPrices(budget, () => budgetCostAtLoadedPrices(budget));
}

function budgetCostAtLoadedPrices(budget) {
  const direct = budget.lines.reduce((total, line) => total + activityCost(line.kind, activityById(line.kind, line.activityId)) * Number(line.qty || 0), 0);
  const admin = direct * (Number(budget.admin) || 0) / 100;
  const contingency = direct * (Number(budget.contingency) || 0) / 100;
  const profit = direct * (Number(budget.profit) || 0) / 100;
  const subtotal = direct + admin + contingency + profit;
  const tax = profit * (Number(budget.tax) || 0) / 100;
  return { direct, admin, contingency, profit, subtotal, tax, total: subtotal + tax };
}

function statusBadge(status) {
  const map = { Activo: 'badge-green', Aprobado: 'badge-green', 'En revision': 'badge-orange', Preliminar: 'badge-gold', Borrador: '', 'Revisar precio': 'badge-orange', Inactivo: 'badge-red', Anulado: 'badge-red' };
  return `<span class="badge ${map[status] || ''}">${esc(status)}</span>`;
}

function toast(message, type = 'success') {
  const node = document.createElement('div');
  node.className = `toast ${type}`;
  node.textContent = message;
  $('#toast-root').appendChild(node);
  window.setTimeout(() => node.remove(), 3500);
}

// Permisos (basta uno) para abrir cada vista. Es solo una ayuda visual: el servidor valida cada petición.
const VIEW_PERMISSIONS = {
  dashboard: ['summary:read:any', 'summary:read:own'],
  budgets: ['budgets:read:any', 'budgets:read:own'],
  history: ['budgets:read:any', 'budgets:read:own'],
  substations: ['apu:read'],
  lines: ['apu:read'],
  materials: ['catalog:read'],
  labor: ['catalog:read'],
  equipment: ['catalog:read'],
  transport: ['catalog:read'],
  prices: ['catalog:price:write'],
  reports: ['summary:read:any', 'summary:read:own'],
  users: ['users:manage']
};
const VIEW_ORDER = ['dashboard', 'budgets', 'history', 'substations', 'lines', 'materials', 'labor', 'equipment', 'transport', 'prices', 'reports', 'users'];
const canOpenView = (view) => Auth.canAny(...(VIEW_PERMISSIONS[view] || []));
const firstAllowedView = () => VIEW_ORDER.find(canOpenView) || null;
const ifCan = (permission, html) => (Auth.can(permission) ? html : '');
const canImport = () => Auth.can('catalog:write') && Auth.can('apu:write') && Auth.can('budgets:update:any');
const deny = () => toast('No tienes permiso para esta acción.', 'warn');

function canEditBudget(budget) {
  return Auth.can('budgets:update:any') || (Auth.can('budgets:update:own') && budget.ownerId === Auth.user.id);
}

function canDeleteBudget(budget) {
  return Auth.can('budgets:delete:any') || (Auth.can('budgets:delete:own') && budget.ownerId === Auth.user.id);
}

function setView(view) {
  if (!canOpenView(view)) return toast('No tienes acceso a esa sección.', 'warn');
  state.currentView = view;
  $$('.nav-item').forEach((button) => button.classList.toggle('active', button.dataset.view === view));
  $('#breadcrumb-current').textContent = viewLabels[view] || 'Resumen';
  renderView();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function renderView() {
  const container = $('#view-container');
  if (!canOpenView(state.currentView)) state.currentView = firstAllowedView();
  if (!state.currentView) {
    container.innerHTML = '<div class="empty">Tu rol no tiene secciones habilitadas. Solicita acceso al administrador.</div>';
    return;
  }
  const views = {
    dashboard: renderDashboard,
    budgets: renderBudgets,
    history: renderHistory,
    substations: () => renderActivities('substations'),
    lines: () => renderActivities('lines'),
    materials: () => renderCatalog('materials'),
    labor: () => renderCatalog('labor'),
    equipment: () => renderCatalog('equipment'),
    transport: () => renderCatalog('transport'),
    prices: renderPrices,
    reports: renderReports,
    users: renderUsers
  };
  container.innerHTML = (views[state.currentView] || renderDashboard)();
  bindViewActions();
  if (state.currentView === 'users') loadUsersView();
  if (state.currentView === 'history') loadHistoryView();
}

function renderPageHead(title, description, actions = '') {
  return `<div class="page-head"><div><h1>${title}</h1><p>${description}</p></div><div class="actions">${actions}</div></div>`;
}

// El resumen global (catálogos, APUs, alertas de precios) es solo para quien puede ver todo.
// Los demás usuarios ven únicamente cifras de sus propios presupuestos.
function renderDashboard() {
  return Auth.can('summary:read:any') ? renderSystemDashboard() : renderOwnDashboard();
}

function renderOwnDashboard() {
  const budgets = state.db.budgets;
  const totals = budgets.map((budget) => budgetCost(budget).total);
  const active = budgets.filter((budget) => !['Cerrado', 'Anulado'].includes(budget.status)).length;
  const recent = budgets.slice(-4).reverse();
  const byStatus = budgets.reduce((map, budget) => ({ ...map, [budget.status]: (map[budget.status] || 0) + 1 }), {});
  const newButton = ifCan('budgets:create', '<button class="btn btn-primary" data-action="new-budget">+ Nuevo presupuesto</button>');
  const empty = `<div class="empty">Aun no has creado presupuestos. ${Auth.can('budgets:create') ? 'Usa "+ Nuevo presupuesto" para empezar.' : ''}</div>`;
  return `${renderPageHead('Mi resumen', 'Resumen de tus propios presupuestos.', newButton)}
    <div class="grid grid-3">
      <div class="card stat"><span class="stat-label">Mis presupuestos</span><strong class="stat-value">${budgets.length}</strong><span class="stat-note">Creados por ti</span></div>
      <div class="card stat"><span class="stat-label">En seguimiento</span><strong class="stat-value">${active}</strong><span class="stat-note">Sin cerrar ni anular</span></div>
      <div class="card stat"><span class="stat-label">Valor total</span><strong class="stat-value">${money(totals.reduce((sum, value) => sum + value, 0))}</strong><span class="stat-note">Suma de tus presupuestos</span></div>
    </div>
    <div class="split" style="margin-top:18px">
      <section class="card"><div class="section-head"><h2>Actividad reciente</h2><span class="muted small">Solo tus presupuestos</span></div>${recent.length ? `<div class="table-wrap"><table><thead><tr><th>Proyecto</th><th>Tipo</th><th>Estado</th><th class="text-right">Total</th></tr></thead><tbody>${recent.map((budget) => `<tr><td>${esc(budget.name)}</td><td>${esc(budget.type)}</td><td>${statusBadge(budget.status)}</td><td class="text-right">${money(budgetCost(budget).total)}</td></tr>`).join('')}</tbody></table></div>` : empty}</section>
      <section class="card"><div class="section-head"><h2>Por estado</h2></div>${budgets.length ? `<ul class="list">${Object.entries(byStatus).map(([status, count]) => `<li><span>${statusBadge(status)}</span><strong>${count}</strong></li>`).join('')}</ul>` : '<div class="empty">Sin datos todavia.</div>'}</section>
    </div>`;
}

function renderSystemDashboard() {
  const activeBudgets = state.db.budgets.filter((budget) => !['Cerrado', 'Anulado'].includes(budget.status)).length;
  const activeActivities = state.db.substations.filter((item) => item.status === 'Aprobado').length + state.db.lines.filter((item) => item.status === 'Aprobado').length;
  const resources = Object.keys(resourceConfig).reduce((total, key) => total + collection(key).length, 0);
  const reviewPrices = Object.keys(resourceConfig).reduce((total, key) => total + collection(key).filter((item) => item.status === 'Revisar precio').length, 0);
  const recent = state.db.budgets.slice(-4).reverse();
  return `${renderPageHead('Resumen del sistema', 'Control central de precios, APUs y presupuestos electricos.', `${ifCan('catalog:read', '<button class="btn" data-view="materials">Consultar catalogos</button>')}${ifCan('budgets:create', '<button class="btn btn-primary" data-action="new-budget">+ Nuevo presupuesto</button>')}`)}
    <div class="grid grid-4">
      <div class="card stat"><span class="stat-label">Presupuestos activos</span><strong class="stat-value">${activeBudgets}</strong><span class="stat-note">Proyectos en seguimiento</span></div>
      <div class="card stat"><span class="stat-label">APUs aprobados</span><strong class="stat-value">${activeActivities}</strong><span class="stat-note">Subestaciones y lineas</span></div>
      <div class="card stat"><span class="stat-label">Recursos unicos</span><strong class="stat-value">${resources}</strong><span class="stat-note note-good">Sin duplicados de codigo</span></div>
      <div class="card stat"><span class="stat-label">Precios por revisar</span><strong class="stat-value">${reviewPrices}</strong><span class="stat-note note-warn">Actualizar antes de aprobar</span></div>
    </div>
    <div class="split" style="margin-top:18px">
      <section class="card"><div class="section-head"><h2>Actividad reciente</h2><span class="muted small">Datos guardados localmente</span></div><div class="table-wrap"><table><thead><tr><th>Proyecto</th><th>Tipo</th><th>Estado</th><th class="text-right">Total</th></tr></thead><tbody>${recent.map((budget) => { const costs = budgetCost(budget); return `<tr><td>${esc(budget.name)}</td><td>${esc(budget.type)}</td><td>${statusBadge(budget.status)}</td><td class="text-right">${money(costs.total)}</td></tr>`; }).join('')}</tbody></table></div></section>
      <section class="card"><div class="section-head"><h2>Salud de la base</h2><span class="badge badge-green">Operativa</span></div><span class="muted small">Recursos con precio vigente</span><div class="progress"><span style="width:${Math.max(20, 100 - reviewPrices * 3)}%"></span></div><div class="section-head"><strong>${Math.max(20, 100 - reviewPrices * 3)}%</strong><span class="muted small">Actualizacion controlada</span></div><hr class="hr"><ul class="list"><li><span><span class="dot"></span>Materiales</span><strong>${state.db.materials.length}</strong></li><li><span><span class="dot dot-orange"></span>APUs de subestaciones</span><strong>${state.db.substations.length}</strong></li><li><span><span class="dot dot-gold"></span>APUS de lineas</span><strong>${state.db.lines.length}</strong></li></ul></section>
    </div>`;
}

function renderCatalog(kind, filter = '', status = 'Todos') {
  const config = resourceConfig[kind];
  const term = filter.toLowerCase();
  const items = collection(kind).filter((item) => {
    const matchText = config.search.some((field) => String(item[field] || '').toLowerCase().includes(term));
    const matchStatus = status === 'Todos' || (item.status || '') === status;
    return matchText && matchStatus;
  });
  const priceField = kind === 'materials' ? 'price' : 'rate';
  const statusOptions = ['Todos', 'Activo', 'Revisar precio', 'Inactivo'].map((option) => `<option ${option === status ? 'selected' : ''}>${option}</option>`).join('');
  return `${renderPageHead(config.title, `Catalogo unico de ${config.title.toLowerCase()} con control de duplicados e historial.`, `<button class="btn" data-action="download-catalog-template" data-kind="${kind}">Descargar Excel</button><button class="btn" data-action="export-data">Respaldo JSON</button>${bulkButtons(kind)}${ifCan('catalog:write', `<button class="btn btn-primary" data-action="new-resource" data-kind="${kind}">+ Nuevo registro</button>`)}`)}
    <section class="card"><div class="toolbar"><div class="search-box field-group"><label class="field-label" for="catalog-search">Buscar en ${config.title.toLowerCase()}</label><input class="input" id="catalog-search" data-catalog-search="${kind}" type="search" value="${esc(filter)}" placeholder="Codigo, nombre o especificacion"></div><div class="inline"><div class="field-group"><label class="field-label" for="catalog-status">Estado</label><select class="select" id="catalog-status" data-catalog-status="${kind}">${statusOptions}</select></div>${canImport() ? '<button class="btn" data-action="import-data">Importar JSON</button>' : ''}</div></div>
    <div class="table-wrap"><table><thead><tr>${catalogHeaders(kind)}</tr></thead><tbody>${items.length ? items.map((item) => catalogRow(kind, item, priceField)).join('') : `<tr><td colspan="8"><div class="empty">No hay registros para esta busqueda.</div></td></tr>`}</tbody></table></div></section>`;
}

// Carga masiva por Excel (ver catalog-import.js). kind vacio = los cuatro catalogos (pantalla de precios).
function bulkButtons(kind = '') {
  if (!window.CatalogImport || !CatalogImport.canBulk()) return '';
  // En los catalogos el boton "Descargar Excel" ya entrega el mismo formato que se importa.
  if (kind) return `<button class="btn btn-soft" data-action="import-catalog-excel" data-kind="${kind}">Importar Excel</button>`;
  return `<button class="btn" data-action="download-catalog-template" data-kind="">Descargar precios en Excel</button><button class="btn btn-soft" data-action="import-catalog-excel" data-kind="">Actualizar precios desde Excel</button>`;
}

function catalogHeaders(kind) {
  if (kind === 'materials') return '<th>Codigo</th><th>Material</th><th>Categoria</th><th>Especificacion</th><th>Unidad</th><th>Precio vigente</th><th>Estado</th><th></th>';
  if (kind === 'labor') return '<th>Codigo</th><th>Cargo / cuadrilla</th><th>Categoria</th><th>Jornal</th><th>Tarifa</th><th>Estado</th><th></th>';
  if (kind === 'equipment') return '<th>Codigo</th><th>Equipo</th><th>Categoria</th><th>Capacidad</th><th>Modalidad</th><th>Tarifa</th><th>Estado</th><th></th>';
  return '<th>Codigo</th><th>Servicio</th><th>Categoria</th><th>Capacidad</th><th>Ruta</th><th>Tarifa</th><th>Estado</th><th></th>';
}

function catalogRow(kind, item, priceField) {
  const edit = `<button class="table-action" data-action="edit-resource" data-kind="${kind}" data-id="${item.id}">Editar</button>`;
  const toggle = `<button class="table-action" data-action="toggle-resource" data-kind="${kind}" data-id="${item.id}">${item.status === 'Inactivo' ? 'Activar' : 'Inactivar'}</button>`;
  const priceOnly = `<button class="table-action" data-action="edit-resource" data-kind="${kind}" data-id="${item.id}">Actualizar precio</button>`;
  const actions = Auth.can('catalog:write') ? `${edit} ${toggle}` : (Auth.can('catalog:price:write') ? priceOnly : '');
  if (kind === 'materials') return `<tr><td>${esc(item.code)}</td><td><strong>${esc(item.name)}</strong><br><span class="muted small">${esc(item.brand || '')}</span></td><td>${esc(item.category)}</td><td>${esc(item.spec)}</td><td>${esc(item.unit)}</td><td>${money(item[priceField])}</td><td>${statusBadge(item.status)}</td><td>${actions}</td></tr>`;
  if (kind === 'labor') return `<tr><td>${esc(item.code)}</td><td><strong>${esc(item.name)}</strong></td><td>${esc(item.category)}</td><td>${esc(item.unit)}</td><td>${money(item[priceField])}</td><td>${statusBadge(item.status)}</td><td>${actions}</td></tr>`;
  if (kind === 'equipment') return `<tr><td>${esc(item.code)}</td><td><strong>${esc(item.name)}</strong></td><td>${esc(item.category)}</td><td>${esc(item.capacity)}</td><td>${esc(item.mode)}</td><td>${money(item[priceField])}</td><td>${statusBadge(item.status)}</td><td>${actions}</td></tr>`;
  return `<tr><td>${esc(item.code)}</td><td><strong>${esc(item.name)}</strong></td><td>${esc(item.category)}</td><td>${esc(item.capacity)}</td><td>${esc(item.route)}</td><td>${money(item[priceField])}</td><td>${statusBadge(item.status)}</td><td>${actions}</td></tr>`;
}

function renderActivities(kind, filter = '', status = 'Todos') {
  const isLines = kind === 'lines';
  const canEditApu = Auth.can('apu:write');
  const title = isLines ? 'APUs de lineas AT / MT / BT' : 'APUs de subestaciones';
  const description = isLines ? 'APUs para construccion, ampliacion, mantenimiento y reparacion de lineas.' : 'Biblioteca de actividades de subestaciones conectada a los catalogos maestros.';
  const term = filter.toLowerCase();
  const list = activityCollection(kind).filter((item) => {
    const matchText = `${item.code} ${item.name} ${item.category} ${item.family}`.toLowerCase().includes(term);
    const matchStatus = status === 'Todos' || (item.status || '') === status;
    return matchText && matchStatus;
  });
  const statusOptions = ['Todos', 'Borrador', 'En revision', 'Aprobado', 'Obsoleto'].map((option) => `<option ${option === status ? 'selected' : ''}>${option}</option>`).join('');
  const templates = isLines ? [
    ['Linea AT nueva', 'AT', 'Estructuras, conductores, puesta a tierra, cruces y pruebas.', 'template'],
    ['Linea MT nueva', 'MT', 'Posteria, crucetas, aisladores, retenidas y protecciones.', 'template orange'],
    ['Red BT nueva', 'BT', 'Conductores, acometidas, tableros, medicion y alumbrado.', 'template gold']
  ] : [
    ['Subestacion nueva', 'AT / MT', 'Obras civiles, equipos, montaje, control, protecciones y pruebas.', 'template'],
    ['Ampliacion de bahia', 'AT / MT', 'Interconexion, barras, equipos, protecciones y puesta en servicio.', 'template orange'],
    ['Mantenimiento', 'AT / MT', 'Desmontaje, reparacion, pruebas y energizacion controlada.', 'template gold']
  ];
  return `${renderPageHead(title, description, `<button class="btn" data-action="export-data">Exportar datos</button>${canEditApu ? `<button class="btn btn-primary" data-action="new-activity" data-kind="${kind}">+ Nueva actividad</button>` : ''}`)}
    ${canEditApu ? `<div class="grid grid-3">${templates.map((template) => `<div class="card ${template[3]}"><div class="template-head"><h3>${template[0]}</h3><span class="badge">${template[1]}</span></div><p>${template[2]}</p><button class="btn btn-soft" data-action="new-from-template" data-kind="${kind}" data-template="${template[0]}">Usar plantilla →</button></div>`).join('')}</div>` : ''}
    ${renderProjectTemplates(kind, 'margin-top:18px')}
    <section class="card" style="margin-top:18px"><div class="toolbar"><div><div class="section-head" style="margin-bottom:4px"><h2>${isLines ? 'APUs de lineas almacenadas' : 'APUs de subestaciones aprobados'}</h2><span class="badge badge-green">${list.length} registros</span></div><span class="muted small">Todos los recursos se seleccionan desde los catalogos unicos.</span></div><div class="inline"><div class="field-group"><label class="field-label" for="activity-status">Estado</label><select class="select" id="activity-status" data-activity-status="${kind}">${statusOptions}</select></div><div class="search-box field-group"><label class="field-label" for="activity-search">Buscar actividad</label><input class="input" id="activity-search" data-activity-search="${kind}" type="search" value="${esc(filter)}" placeholder="Codigo, nombre, familia"></div></div></div><div class="table-wrap"><table><thead><tr><th>Codigo</th><th>Actividad</th><th>Familia</th><th>Unidad</th><th>Recursos</th><th>Valor unitario</th><th>Estado</th><th></th></tr></thead><tbody>${list.length ? list.map((activity) => `<tr><td>${esc(activity.code)}</td><td><strong>${esc(activity.name)}</strong><br><span class="muted small">Version ${activity.version}</span></td><td>${esc(activity.family || activity.category)}</td><td>${esc(activity.unit)}</td><td>${activity.resources.length}</td><td>${money(activityCost(kind, activity))}</td><td>${statusBadge(activity.status)}</td><td>${canEditApu ? `<button class="table-action" data-action="edit-activity" data-kind="${kind}" data-id="${activity.id}">Abrir</button>` : ''}</td></tr>`).join('') : `<tr><td colspan="8"><div class="empty">No hay actividades para esta busqueda.</div></td></tr>`}</tbody></table></div></section>`;
}

function renderBudgets() {
  const showOwner = Auth.can('budgets:read:any');
  const description = showOwner ? 'Todos los presupuestos del sistema, con su propietario.' : 'Presupuestos creados por ti. Cada usuario solo ve los suyos.';
  const columns = showOwner ? 9 : 8;
  const rows = state.db.budgets.map((budget) => {
    const costs = budgetCost(budget);
    const search = esc(`${budget.code} ${budget.name} ${budget.type} ${budget.location} ${budget.ownerName || ''}`.toLowerCase());
    const editable = canEditBudget(budget);
    const statusCell = editable
      ? `<select class="select" data-budget-status-select data-id="${budget.id}" style="padding:6px 8px;font-size:11px;min-width:130px">${BUDGET_STATUSES.map((s) => `<option ${s === budget.status ? 'selected' : ''}>${s}</option>`).join('')}</select>`
      : statusBadge(budget.status);
    const templateToggle = editable ? `<button class="table-action" data-action="${budget.isTemplate ? 'remove' : 'mark'}-budget-template" data-id="${budget.id}">${budget.isTemplate ? 'Quitar plantilla' : 'Usar como plantilla'}</button> ` : '';
    const actions = `${editable ? `<button class="table-action" data-action="edit-budget" data-id="${budget.id}">Abrir</button> ` : ''}${templateToggle}<button class="table-action" data-action="budget-history" data-id="${budget.id}">Historial</button> <button class="table-action" data-action="export-budget-excel" data-id="${budget.id}">Excel</button>${canDeleteBudget(budget) ? ` <button class="table-action table-action-danger" data-action="delete-budget" data-id="${budget.id}">Eliminar</button>` : ''}`;
    return `<tr data-status="${esc(budget.status)}" data-search="${search}"><td>${esc(budget.code)}</td><td><strong>${esc(budget.name)}</strong>${budget.isTemplate ? ' <span class="badge badge-gold">Plantilla</span>' : ''}</td>${showOwner ? `<td>${esc(budget.ownerName || 'Sin propietario')}</td>` : ''}<td>${esc(budget.type)}</td><td>${esc(budget.location)}</td><td>${esc(budget.date)}</td><td>${statusCell}</td><td class="text-right">${money(costs.total)}${isFrozenBudget(budget) && budget.priceSnapshot ? '<br><span class="muted small">Precios congelados</span>' : ''}</td><td>${actions}</td></tr>`;
  }).join('');
  const empty = `<tr><td colspan="${columns}"><div class="empty">${showOwner ? 'Aun no hay presupuestos registrados.' : 'Aun no tienes presupuestos. Crea el primero con "+ Nuevo presupuesto".'}</div></td></tr>`;
  return `${renderPageHead('Presupuestos', description, `<button class="btn" data-action="export-data">Exportar datos</button>${ifCan('budgets:create', '<button class="btn btn-primary" data-action="new-budget">+ Nuevo presupuesto</button>')}`)}
    ${renderProjectTemplates('', 'margin-bottom:18px')}
    <section class="card"><div class="toolbar"><div><h2 style="margin:0;color:var(--navy);font-size:16px">Proyectos registrados</h2><span class="muted small">En Aprobado, Enviado y Cerrado los precios quedan congelados; en Borrador, Preliminar y En revision se usan los precios actuales.</span></div><div class="inline"><div class="field-group"><label class="field-label" for="budget-status-filter">Estado</label><select class="select" id="budget-status-filter"><option>Todos</option>${BUDGET_STATUSES.map((s) => `<option>${s}</option>`).join('')}</select></div><div class="search-box field-group"><label class="field-label" for="budget-search">Buscar</label><input class="input" id="budget-search" type="search" placeholder="Proyecto, codigo o ubicacion"></div></div></div><div class="table-wrap"><table><thead><tr><th>Codigo</th><th>Proyecto</th>${showOwner ? '<th>Propietario</th>' : ''}<th>Tipo</th><th>Ubicacion</th><th>Fecha</th><th>Estado</th><th class="text-right">Total</th><th></th></tr></thead><tbody>${rows || empty}</tbody></table></div></section>`;
}

// ---------------------------------------------------------------------------
// HISTORIAL DE CAMBIOS
// El servidor registra cada cambio de un presupuesto (estado, datos, porcentajes,
// APUs, cantidades y congelamiento de precios) con su autor y fecha.
// Esta pestaña lo consulta en /api/budgets/<id>/history.
// ---------------------------------------------------------------------------

const HISTORY_FIELD_LABELS = {
  name: 'Nombre', type: 'Tipo de proyecto', location: 'Ubicación', date: 'Fecha', status: 'Estado',
  admin: 'Administración', contingency: 'Imprevistos', profit: 'Utilidad', tax: 'IVA sobre utilidad', isTemplate: 'Plantilla'
};
const HISTORY_PERCENT_FIELDS = new Set(['admin', 'contingency', 'profit', 'tax']);
const HISTORY_CATEGORIES = {
  created: ['Creación', 'badge-green'], status: ['Estado', 'badge-orange'], prices: ['Precios', 'badge-gold'],
  lines: ['APUs', ''], quantity: ['Cantidades', ''], percent: ['Porcentajes', 'badge-gold'], data: ['Datos', ''],
  catalog: ['Catálogo', 'badge-orange'], apuEdit: ['Cambio en APU', '']
};
const HISTORY_RESOURCE_FIELDS = { price: 'Precio', name: 'Nombre', unit: 'Unidad', status: 'Estado' };

function historyCategory(change) {
  if (change.type === 'created') return 'created';
  if (change.type === 'prices') return 'prices';
  if (change.type === 'catalog') return 'catalog';
  if (change.type === 'apu') return 'apuEdit';
  if (change.type === 'line') return change.change === 'quantity' ? 'quantity' : 'lines';
  if (change.field === 'status') return 'status';
  return HISTORY_PERCENT_FIELDS.has(change.field) ? 'percent' : 'data';
}

function historyValue(field, value) {
  if (value === null || value === undefined || value === '') return '(vacío)';
  return HISTORY_PERCENT_FIELDS.has(field) ? `${number(value)}%` : String(value);
}

function historyDescription(change) {
  const activity = (item) => `<strong>${esc(item.code)}</strong> ${esc(item.name)}`;
  const qty = (value, unit) => `${number(value)} ${esc(unit || '')}`.trim();
  if (change.type === 'created') {
    return `Presupuesto creado en estado <strong>${esc(change.status)}</strong> con ${change.lines} ${change.lines === 1 ? 'APU' : 'APUs'}${change.isTemplate ? ', marcado como plantilla' : ''}.`;
  }
  if (change.type === 'prices') {
    return change.change === 'frozen'
      ? 'Precios <strong>congelados</strong> con los valores de ese momento.'
      : 'Precios <strong>descongelados</strong>: vuelve a usar los precios actuales.';
  }
  if (change.type === 'catalog') {
    const kind = RESOURCE_TYPE_LABELS[change.resourceType] || 'Recurso';
    const where = change.apus && change.apus.length ? ` <span class="muted small">(usado en ${esc(change.apus.join(', '))})</span>` : '';
    if (change.change === 'deleted') return `${kind} eliminado del catálogo: ${activity(change)}.${where}`;
    const label = HISTORY_RESOURCE_FIELDS[change.field] || change.field;
    const show = (value) => (change.field === 'price' ? money(value) : historyValue(change.field, value));
    return `${kind} ${activity(change)}, ${esc(label.toLowerCase())}: ${esc(show(change.from))} → <strong>${esc(show(change.to))}</strong>.${where}`;
  }
  if (change.type === 'apu') {
    const resource = change.resource ? `${esc(RESOURCE_TYPE_LABELS[change.resourceType] || 'Recurso').toLowerCase()} <strong>${esc(change.resource.code)}</strong> ${esc(change.resource.name)}` : '';
    const unit = change.resource ? change.resource.unit : '';
    const perf = change.performanceTo && change.performanceFrom !== change.performanceTo ? `, rendimiento ${number(change.performanceFrom || 0)} → ${number(change.performanceTo)}` : '';
    if (change.change === 'resource-added') return `APU ${activity(change)}: se agregó ${resource}, cantidad ${qty(change.to, unit)}${change.performanceTo ? `, rendimiento ${number(change.performanceTo)}` : ''}.`;
    if (change.change === 'resource-removed') return `APU ${activity(change)}: se quitó ${resource} (tenía ${qty(change.from, unit)}).`;
    if (change.change === 'resource-quantity') return `APU ${activity(change)}: ${resource}, cantidad ${qty(change.from, unit)} → <strong>${qty(change.to, unit)}</strong>${perf}.`;
    const label = HISTORY_RESOURCE_FIELDS[change.field] || change.field;
    return `APU ${activity(change)}, ${esc(label.toLowerCase())}: ${esc(historyValue(change.field, change.from))} → <strong>${esc(historyValue(change.field, change.to))}</strong>.`;
  }
  if (change.type === 'line') {
    if (change.change === 'added') return `APU agregado: ${activity(change)}, cantidad ${qty(change.to, change.unit)}.`;
    if (change.change === 'removed') return `APU quitado: ${activity(change)} (tenía ${qty(change.from, change.unit)}).`;
    return `Cantidad de ${activity(change)}: ${qty(change.from, change.unit)} → <strong>${qty(change.to, change.unit)}</strong>.`;
  }
  if (change.field === 'isTemplate') return change.to ? 'Marcado como plantilla.' : 'Ya no es plantilla.';
  const label = HISTORY_FIELD_LABELS[change.field] || change.field;
  return `${esc(label)}: ${esc(historyValue(change.field, change.from))} → <strong>${esc(historyValue(change.field, change.to))}</strong>`;
}

function historyDate(iso) {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return esc(iso || '-');
  return esc(new Intl.DateTimeFormat('es-CO', { dateStyle: 'medium', timeStyle: 'short' }).format(date));
}

function renderHistory() {
  const budgets = [...state.db.budgets].sort((a, b) => String(a.code).localeCompare(String(b.code)));
  if (!budgets.some((item) => item.id === state.historyBudgetId)) state.historyBudgetId = budgets[0]?.id || null;
  const head = renderPageHead('Historial de cambios', 'Quién cambió qué y cuándo en cada presupuesto: estado, datos, porcentajes, APUs, cantidades, congelamiento de precios y cambios de catálogo o de APU que lo afectan.');
  if (!budgets.length) return `${head}<section class="card"><div class="empty">Aún no hay presupuestos con historial.</div></section>`;
  const options = budgets.map((item) => `<option value="${esc(item.id)}" ${item.id === state.historyBudgetId ? 'selected' : ''}>${esc(item.code)} - ${esc(item.name)}</option>`).join('');
  const filters = Object.entries(HISTORY_CATEGORIES).map(([key, [label]]) => `<option value="${key}">${label}</option>`).join('');
  return `${head}
    <section class="card"><div class="toolbar"><div><div class="section-head" style="margin-bottom:4px"><h2>Cambios registrados</h2><span class="badge" id="history-count"></span></div><span class="muted small" id="history-summary"></span></div><div class="inline"><div class="field-group"><label class="field-label" for="history-budget">Presupuesto</label><select class="select" id="history-budget" style="min-width:260px">${options}</select></div><div class="field-group"><label class="field-label" for="history-filter">Tipo de cambio</label><select class="select" id="history-filter"><option value="">Todos</option>${filters}</select></div></div></div><div class="table-wrap" id="history-table"><div class="empty">Cargando historial…</div></div></section>`;
}

async function loadHistoryView() {
  const select = $('#history-budget');
  const filter = $('#history-filter');
  if (!select) return;
  select.onchange = () => { state.historyBudgetId = select.value; loadHistoryView(); };
  filter.onchange = () => renderHistoryTable();
  const budgetId = select.value;
  const table = $('#history-table');
  table.innerHTML = '<div class="empty">Cargando historial…</div>';
  try {
    const entries = await Auth.json(`/api/budgets/${encodeURIComponent(budgetId)}/history`, { cache: 'no-store' });
    if (state.currentView !== 'history' || state.historyBudgetId !== budgetId) return;
    state.historyEntries = entries;
    renderHistoryTable();
  } catch (error) {
    // 405/404 genérico: el servidor que está corriendo es anterior a esta versión y no registra el historial.
    const oldServer = error.status === 405 || (error.status === 404 && error.message !== 'Presupuesto no encontrado.');
    const message = oldServer
      ? 'El servidor que está corriendo es una versión anterior y no está registrando el historial. Cierra server.py, vuelve a iniciarlo y recarga con Ctrl+F5.'
      : error.status === 404 ? 'Este presupuesto aún no está guardado en el servidor.' : error.message;
    table.innerHTML = `<div class="empty">${esc(message)}</div>`;
    if (oldServer) toast('Reinicia server.py para activar el historial de cambios.', 'warn');
  }
}

function renderHistoryTable() {
  const table = $('#history-table');
  if (!table) return;
  const category = $('#history-filter')?.value || '';
  const entries = state.historyEntries || [];
  const rows = [];
  entries.forEach((entry) => {
    entry.changes.filter((change) => !category || historyCategory(change) === category).forEach((change) => {
      const [label, badge] = HISTORY_CATEGORIES[historyCategory(change)];
      rows.push(`<tr><td style="white-space:nowrap">${historyDate(entry.at)}</td><td>${esc(entry.userName || 'Usuario desconocido')}</td><td><span class="badge ${badge}">${label}</span></td><td>${historyDescription(change)}</td></tr>`);
    });
  });
  const budget = state.db.budgets.find((item) => item.id === state.historyBudgetId);
  const created = entries.find((entry) => entry.action === 'create');
  const last = entries[0];
  $('#history-count').textContent = `${rows.length} ${rows.length === 1 ? 'cambio' : 'cambios'}`;
  $('#history-summary').innerHTML = budget
    ? `${statusBadge(budget.status)} ${created ? `Creado por ${esc(created.userName)} (${historyDate(created.at)}).` : 'Creado antes de activar el historial.'}${last ? ` Último cambio: ${esc(last.userName)} (${historyDate(last.at)}).` : ''}`
    : '';
  table.innerHTML = rows.length
    ? `<table><thead><tr><th>Fecha</th><th>Usuario</th><th>Tipo</th><th>Cambio</th></tr></thead><tbody>${rows.join('')}</tbody></table>`
    : `<div class="empty">${category ? 'No hay cambios de este tipo.' : 'No hay cambios registrados. Los presupuestos creados antes de esta versión empiezan su historial con el próximo cambio.'}</div>`;
}

// ---------------------------------------------------------------------------
// PLANTILLAS DE PROYECTO
// Cualquier presupuesto existente puede marcarse como plantilla (isTemplate).
// Al usar una plantilla se abre un presupuesto NUEVO con sus APUs, cantidades
// y porcentajes; el proyecto original no se modifica.
// ---------------------------------------------------------------------------

function budgetTemplates() {
  return state.db.budgets.filter((budget) => budget.isTemplate);
}

function templateCandidates() {
  return state.db.budgets.filter((budget) => !budget.isTemplate && canEditBudget(budget));
}

function budgetFromTemplate(source) {
  return {
    name: `${source.name} (copia)`, type: source.type, location: source.location, date: today(), status: 'Borrador',
    admin: source.admin, contingency: source.contingency, profit: source.profit, tax: source.tax,
    lines: (source.lines || []).map((line) => ({ ...line }))
  };
}

function renderProjectTemplates(kind = '', style = '') {
  const canCreate = Auth.can('budgets:create');
  const candidates = templateCandidates();
  if (!canCreate && !budgetTemplates().length && !candidates.length) return '';
  const list = budgetTemplates().filter((template) => !kind || (template.lines || []).some((line) => line.kind === kind));
  const colors = ['template', 'template orange', 'template gold'];
  const cards = list.map((template, index) => `<div class="card ${colors[index % 3]}"><div class="template-head"><h3>${esc(template.name)}</h3><span class="badge">${esc(template.type)}</span></div><p>${esc(template.code)} · ${esc(template.location)} · ${(template.lines || []).length} APUs · ${money(budgetCost(template).total)}</p><div class="inline">${canCreate ? `<button class="btn btn-soft" data-action="use-budget-template" data-id="${template.id}">Usar plantilla →</button>` : ''}${canEditBudget(template) ? `<button class="btn" data-action="remove-budget-template" data-id="${template.id}">Quitar de plantillas</button>` : ''}</div></div>`).join('');
  const addButton = candidates.length ? '<button class="btn btn-soft" data-action="add-budget-template">+ Agregar proyecto como plantilla</button>' : '';
  const empty = `<div class="empty">${kind ? 'Ningun proyecto plantilla usa APUs de esta seccion.' : 'Aun no hay proyectos guardados como plantilla.'}${candidates.length ? ' Usa "+ Agregar proyecto como plantilla" para elegir cualquiera de tus proyectos.' : ''}</div>`;
  return `<section class="card" style="${style}"><div class="section-head"><div><h2>Plantillas de proyecto</h2><span class="muted small">Proyectos existentes que puedes reutilizar como punto de partida de un presupuesto nuevo.</span></div>${addButton}</div>${list.length ? `<div class="grid grid-3">${cards}</div>` : empty}</section>`;
}

function setBudgetTemplate(id, isTemplate) {
  const budget = state.db.budgets.find((item) => item.id === id);
  if (!budget || !canEditBudget(budget)) return deny();
  if (Boolean(budget.isTemplate) === isTemplate) return;
  budget.isTemplate = isTemplate;
  saveDb(); closeModal(); renderView();
  toast(isTemplate ? `"${budget.name}" ahora es una plantilla de proyecto.` : `"${budget.name}" ya no es plantilla.`);
}

function openAddTemplateModal() {
  const candidates = templateCandidates();
  if (!candidates.length) return toast('No hay proyectos disponibles para agregar como plantilla.', 'warn');
  const showOwner = Auth.can('budgets:read:any');
  const options = candidates.map((budget) => `<option value="${esc(budget.id)}">${esc(budget.code)} - ${esc(budget.name)}${showOwner && budget.ownerName ? ` (${esc(budget.ownerName)})` : ''}</option>`).join('');
  openModal('Agregar proyecto como plantilla', `<form><div class="form-grid"><div class="field-group full"><label class="field-label" for="field-templateId">Proyecto *</label><select class="select" id="field-templateId" name="templateId" required>${options}</select><span class="muted small">El proyecto no cambia: solo queda disponible en "Usar plantilla" para crear presupuestos nuevos con sus mismos APUs, cantidades y porcentajes.</span></div></div><div class="form-footer"><button type="button" class="btn" data-action="close-modal">Cancelar</button><button type="submit" class="btn btn-primary">Agregar como plantilla</button></div></form>`, (formData) => setBudgetTemplate(formData.get('templateId'), true));
}

function renderPrices() {
  const all = Object.entries(resourceConfig).flatMap(([kind, config]) => collection(kind).map((item) => ({ ...item, kind, title: config.title })));
  const flagged = all.filter((item) => item.status === 'Revisar precio');
  return `${renderPageHead('Actualizar precios', 'Precios vigentes, fuentes, cotizaciones e historial de cambios.', `<button class="btn" data-action="export-data">Exportar respaldo</button>${bulkButtons()}${canImport() ? '<button class="btn" data-action="import-data">Importar JSON</button>' : ''}`)}
    <div class="grid grid-3"><div class="card stat"><span class="stat-label">Recursos registrados</span><strong class="stat-value">${all.length}</strong><span class="stat-note">Materiales y servicios</span></div><div class="card stat"><span class="stat-label">Por revisar</span><strong class="stat-value">${flagged.length}</strong><span class="stat-note note-warn">Requieren cotizacion</span></div><div class="card stat"><span class="stat-label">Ultima actualizacion</span><strong class="stat-value" style="font-size:18px">${all.map((item) => item.updated).sort().pop() || '-'}</strong><span class="stat-note">Fecha mas reciente</span></div></div>
    <section class="card" style="margin-top:18px"><div class="section-head"><h2>Alertas de actualizacion</h2><span class="badge badge-orange">${flagged.length} pendientes</span></div><div class="table-wrap"><table><thead><tr><th>Catalogo</th><th>Recurso</th><th>Precio actual</th><th>Proveedor</th><th>Ultima fecha</th><th>Accion</th></tr></thead><tbody>${flagged.length ? flagged.map((item) => `<tr><td>${esc(item.title)}</td><td><strong>${esc(item.name)}</strong><br><span class="muted small">${esc(item.spec || item.capacity || '')}</span></td><td>${money(item.price ?? item.rate)}</td><td>${esc(item.supplier || item.mode || item.route || '-')}</td><td>${esc(item.updated || '-')}</td><td><button class="table-action" data-action="edit-resource" data-kind="${item.kind}" data-id="${item.id}">Actualizar</button></td></tr>`).join('') : `<tr><td colspan="6"><div class="empty">No hay precios marcados para revision.</div></td></tr>`}</tbody></table></div></section>`;
}

function renderReports() {
  const total = state.db.budgets.reduce((sum, budget) => sum + budgetCost(budget).total, 0);
  return `${renderPageHead('Reportes', 'Informacion lista para revision, compras, cliente y aprobacion.', '<button class="btn btn-primary" data-action="export-data">Descargar respaldo JSON</button>')}
    <div class="grid grid-3"><div class="card"><h3>Presupuesto detallado</h3><p class="muted small">Capitulos, actividades, cantidades, APUs, costos directos y totales.</p><button class="btn btn-soft" data-action="report-budget">Generar vista</button></div><div class="card"><h3>Consolidado de materiales</h3><p class="muted small">Materiales unicos, cantidades, precios, proveedores y disponibilidad.</p><button class="btn btn-soft" data-view="materials">Consultar catalogo</button></div><div class="card"><h3>Historial de precios</h3><p class="muted small">Cambios por recurso, fecha, region, fuente y usuario.</p>${ifCan('catalog:price:write', '<button class="btn btn-soft" data-view="prices">Consultar historial</button>')}</div></div>
    <section class="card" style="margin-top:18px"><div class="section-head"><h2>Resumen financiero de prueba</h2><span class="muted small">${state.db.budgets.length} presupuestos</span></div><div class="breakdown"><div class="breakdown-row"><span>Total de costos directos</span><strong>${money(state.db.budgets.reduce((sum, budget) => sum + budgetCost(budget).direct, 0))}</strong></div><div class="breakdown-row"><span>Costos indirectos y utilidad</span><strong>${money(state.db.budgets.reduce((sum, budget) => sum + budgetCost(budget).admin + budgetCost(budget).contingency + budgetCost(budget).profit, 0))}</strong></div><div class="total-row"><strong>Valor total de prueba</strong><strong>${money(total)}</strong></div></div></section>`;
}

function openModal(title, body, onSubmit) {
  const root = $('#modal-root');
  root.innerHTML = `<div class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title"><div class="modal-head"><h2 id="modal-title">${title}</h2><button class="modal-close" data-action="close-modal" aria-label="Cerrar">×</button></div><div class="modal-body">${body}</div></div>`;
  root.hidden = false;
  const form = $('form', root);
  if (form && onSubmit) form.addEventListener('submit', (event) => { event.preventDefault(); onSubmit(new FormData(form), form); });
  const first = $('input,select,textarea,button', root);
  if (first) first.focus();
}

function closeModal() {
  const root = $('#modal-root');
  root.hidden = true;
  root.innerHTML = '';
}

function fieldHtml(label, name, value = '', type = 'text', required = false, extra = '') {
  return `<div class="field-group"><label class="field-label" for="field-${name}">${label}${required ? ' *' : ''}</label><input class="input" id="field-${name}" name="${name}" type="${type}" value="${esc(value)}" ${required ? 'required' : ''} ${extra}></div>`;
}

// Campo de solo lectura para la llave primaria (codigo). No se envia en el form
// (los inputs disabled no se serializan); el codigo se asigna en el submit.
// Al crear, el codigo viene sugerido pero se puede cambiar (p. ej. el codigo del proveedor);
// antes de guardar se valida que no exista ya en el catalogo.
function codeField(kind, item, editableOnCreate = false) {
  if (editableOnCreate && !(item && item.id)) {
    return `<div class="field-group"><label class="field-label" for="field-code">Codigo * (unico, sugerido automaticamente)</label><input class="input" id="field-code" name="code" type="text" value="${esc(nextCode(kind))}" required maxlength="40" autocomplete="off"><span class="small" data-code-feedback style="color:var(--red, #b42318)"></span></div>`;
  }
  const value = item && item.id ? item.code : nextCode(kind);
  const note = item && item.id ? 'Llave primaria - no editable' : 'Se asigna automaticamente';
  return `<div class="field-group"><label class="field-label">Codigo (${note})</label><input class="input" type="text" value="${esc(value)}" disabled style="background:var(--soft-blue);color:var(--muted);font-weight:700"></div>`;
}

// Busca otro registro del mismo catalogo con el mismo codigo (sin distinguir mayusculas ni espacios).
function findDuplicateCode(kind, code, exceptId = null) {
  const key = String(code || '').trim().toLowerCase();
  if (!key) return null;
  return collection(kind).find((item) => item.id !== exceptId && String(item.code || '').trim().toLowerCase() === key) || null;
}

function selectHtml(label, name, value, options, required = false) {
  return `<div class="field-group"><label class="field-label" for="field-${name}">${label}${required ? ' *' : ''}</label><select class="select" id="field-${name}" name="${name}" ${required ? 'required' : ''}>${options.map((option) => `<option value="${esc(option)}" ${String(value) === String(option) ? 'selected' : ''}>${esc(option)}</option>`).join('')}</select></div>`;
}

function resourceForm(kind, item = {}) {
  let unitOptions = resourceConfig[kind].units;
  const unitLabel = kind === 'labor' ? 'Jornal' : 'Unidad';
  const unitValue = item.unit || unitOptions[0];
  if (item.unit && !unitOptions.includes(item.unit)) unitOptions = [...unitOptions, item.unit]; // unidades traidas desde Excel
  const common = `<div class="form-grid">${codeField(kind, item, true)}${fieldHtml('Nombre', 'name', item.name || '', 'text', true)}${fieldHtml('Categoria', 'category', item.category || '', 'text', true)}${selectHtml(unitLabel, 'unit', unitValue, unitOptions, true)}`;
  let specific = '';
  if (kind === 'materials') specific = `${fieldHtml('Especificacion tecnica', 'spec', item.spec || '', 'text', true)}${fieldHtml('Marca / referencia', 'brand', item.brand || '')}${fieldHtml('Precio vigente', 'price', item.price || 0, 'number', true, 'min="0" step="0.01"')}${fieldHtml('Proveedor', 'supplier', item.supplier || '')}${fieldHtml('Region', 'region', item.region || '')}`;
  if (kind === 'labor') specific = `${fieldHtml('Tarifa / costo', 'rate', item.rate || 0, 'number', true, 'min="0" step="0.01"')}`;
  if (kind === 'equipment') specific = `${fieldHtml('Tarifa / costo', 'rate', item.rate || 0, 'number', true, 'min="0" step="0.01"')}${fieldHtml('Capacidad', 'capacity', item.capacity || '')}${selectHtml('Modalidad', 'mode', item.mode || 'Alquilado', ['Propio', 'Alquilado', 'Subcontratado', 'Incluido'])}`;
  if (kind === 'transport') specific = `${fieldHtml('Tarifa / costo', 'rate', item.rate || 0, 'number', true, 'min="0" step="0.01"')}${fieldHtml('Capacidad', 'capacity', item.capacity || '')}${fieldHtml('Ruta / zona', 'route', item.route || '')}`;
  const status = selectHtml('Estado', 'status', item.status || 'Activo', ['Activo', 'Revisar precio', 'Inactivo']);
  return `<form>${common}${specific}${status}</div><div class="form-footer"><button type="button" class="btn" data-action="close-modal">Cancelar</button><button type="submit" class="btn btn-primary">Guardar registro</button></div></form>`;
}

function openResourceModal(kind, id = null) {
  const item = id ? collection(kind).find((resource) => resource.id === id) : {};
  const config = resourceConfig[kind];
  openModal(`${id ? 'Editar' : 'Nuevo'} ${config.singular}`, resourceForm(kind, item), (formData) => {
    const data = Object.fromEntries(formData.entries());
    if (!id) {
      data.code = String(data.code || '').trim();
      if (!data.code) return toast('El codigo es obligatorio.', 'warn');
      const duplicate = findDuplicateCode(kind, data.code);
      if (duplicate) return toast(`No se puede guardar: el codigo ${duplicate.code} ya existe (${duplicate.name}).`, 'warn');
    }
    const similar = collection(kind).find((resource) => resource.id !== id && (resource.name || '').toLowerCase() === data.name.toLowerCase() && (resource.spec || '') === (data.spec || ''));
    if (similar) return toast('No se puede guardar: ya existe un registro con el mismo nombre y especificacion.', 'warn');
    const numeric = ['price', 'rate'];
    numeric.forEach((field) => { if (data[field] !== undefined) data[field] = Number(data[field]); });
    data.id = id || uid(kind.slice(0, 2));
    if (id) data.code = item.code; // llave primaria: se conserva al editar; al crear se usa la validada arriba
    data.updated = today();
    if (id) {
      const index = collection(kind).findIndex((resource) => resource.id === id);
      state.db[kind][index] = kind === 'labor' ? normalizeDb({ labor: [{ ...state.db[kind][index], ...data }] }).labor[0] : { ...state.db[kind][index], ...data };
    } else state.db[kind].push(kind === 'labor' ? normalizeDb({ labor: [data] }).labor[0] : data);
    saveDb(); closeModal(); renderView(); toast(id ? 'Registro actualizado.' : 'Registro creado correctamente.');
  });
  // Aviso inmediato mientras se escribe el codigo.
  const codeInput = $('#modal-root [name="code"]');
  const feedback = $('#modal-root [data-code-feedback]');
  if (codeInput && feedback) {
    const check = () => {
      const duplicate = findDuplicateCode(kind, codeInput.value);
      const message = duplicate ? `Este codigo ya existe: ${duplicate.name}` : '';
      feedback.textContent = message;
      codeInput.setCustomValidity(message);
    };
    codeInput.addEventListener('input', check);
    check();
  }
}

// Formulario reducido: el rol de precios solo modifica el precio/tarifa y la marca "Revisar precio".
function openPriceModal(kind, id) {
  const item = collection(kind).find((resource) => resource.id === id);
  if (!item) return;
  const priceField = kind === 'materials' ? 'price' : 'rate';
  const status = item.status === 'Revisar precio' ? 'Revisar precio' : 'Activo';
  const body = `<form><div class="form-grid"><div class="field-group full"><label class="field-label">Recurso</label><strong>${esc(item.code)} - ${esc(item.name)}</strong><span class="muted small">${esc(item.spec || item.capacity || item.category || '')}</span></div>${fieldHtml(kind === 'materials' ? 'Precio vigente' : 'Tarifa / costo', priceField, item[priceField] ?? 0, 'number', true, 'min="0" step="0.01"')}${selectHtml('Estado', 'status', status, ['Activo', 'Revisar precio'])}</div><div class="form-footer"><button type="button" class="btn" data-action="close-modal">Cancelar</button><button type="submit" class="btn btn-primary">Guardar precio</button></div></form>`;
  openModal(`Actualizar precio - ${resourceConfig[kind].singular}`, body, (formData) => {
    const value = Number(formData.get(priceField));
    if (!Number.isFinite(value) || value < 0) return toast('Ingresa un precio valido (cero o mayor).', 'warn');
    item[priceField] = value;
    item.status = formData.get('status');
    item.updated = today();
    saveDb(); closeModal(); renderView(); toast('Precio actualizado.');
  });
}

const APU_RESOURCE_GROUPS = [
  { type: 'materials', label: 'Materiales', description: 'Insumos y materiales del APU.' },
  { type: 'labor', label: 'Mano de obra', description: 'Personal, cargos y cuadrillas.' },
  { type: 'equipment', label: 'Equipos y herramientas', description: 'Equipos propios o alquilados.' },
  { type: 'transport', label: 'Transporte', description: 'Servicios y medios de transporte.' }
];

function resourceItemOptions(type, selectedId = '', filter = '') {
  const term = filter.trim().toLowerCase();
  if (!term && !selectedId) return `<option value="">Escribe para buscar ${RESOURCE_TYPE_LABELS[type].toLowerCase()}</option>`;
  const list = collection(type).filter((item) => {
    if (item.status === 'Inactivo' && item.id !== selectedId) return false;
    return !term || [item.code, item.name, item.category, item.spec, item.capacity, item.route].some((value) => String(value || '').toLowerCase().includes(term));
  });
  const placeholder = term ? `Resultados para "${esc(filter)}"` : `Selecciona ${RESOURCE_TYPE_LABELS[type].toLowerCase()}`;
  return `<option value="">${placeholder}</option>${list.map((item) => `<option value="${esc(item.id)}" ${item.id === selectedId ? 'selected' : ''}>${esc(item.code)} - ${esc(item.name)}</option>`).join('')}`;
}

function performanceOptions(resource) {
  if (!PERFORMANCE_RESOURCE_TYPES.has(resource.type)) return '';
  const reuse = resource.canReuse ? `<label class="checkbox-inline"><input type="checkbox" data-resource-reuse> Usar rendimiento anterior (${number(resource.reuseValue)})</label>` : '';
  return `<div class="performance-controls"><div class="performance-value" data-performance-value><div class="field-group"><label class="field-label">Rendimiento (obligatorio)</label><input class="input" type="number" min="0.01" step="0.01" value="${resource.performance || 1}" placeholder="Ej. 0.50" data-resource-performance required></div></div>${reuse}</div>`;
}

function activityResourceRow(resource = {}, reuseValue = null) {
  const type = resource.type || 'materials';
  const resourceWithReuse = { ...resource, canReuse: PERFORMANCE_RESOURCE_TYPES.has(type) && reuseValue > 0, reuseValue };
  const item = resourceById(type, resource.id);
  return `<div class="resource-row" data-resource-row data-resource-type="${type}" data-resource-id="${esc(resource.id || '')}"><input type="hidden" value="${esc(type)}" data-resource-type><div class="resource-summary"><strong>${esc(item?.code || resource.id || 'Recurso')}</strong><span>${esc(item?.name || 'Recurso seleccionado')}</span><small>${item ? `${money(resourceValue(type, item))} / ${esc(item.unit || '')}` : ''}</small></div><input class="input" type="number" min="0" step="0.01" value="${resource.qty ?? ''}" placeholder="Cantidad" data-resource-qty>${performanceOptions(resourceWithReuse)}<button type="button" class="remove-row" data-action="remove-resource-row" title="Quitar recurso">×</button></div>`;
}

function activityResourceRows(activity = {}) {
  const resources = activity.resources && activity.resources.length ? activity.resources : [{}];
  const lastPerformance = {};
  return APU_RESOURCE_GROUPS.map((group) => {
    const groupResources = resources.filter((resource) => resource.type === group.type);
    const rows = groupResources.map((resource) => {
      const html = activityResourceRow(resource, lastPerformance[resource.type]);
      if (PERFORMANCE_RESOURCE_TYPES.has(resource.type) && Number(resource.performance) > 0) lastPerformance[resource.type] = Number(resource.performance);
      return html;
    }).join('');
    const emptyMessage = PERFORMANCE_RESOURCE_TYPES.has(group.type) ? 'Selecciona y agrega un recurso para ingresar su rendimiento.' : 'Selecciona y agrega un material al APU.';
    return `<section class="apu-resource-section" data-resource-section="${group.type}"><div class="apu-resource-section-head"><div><h3>${group.label}</h3><p>${group.description}</p></div><span class="badge" data-resource-count>${groupResources.length} agregados</span></div><div class="resource-picker"><input class="input" type="search" placeholder="Buscar por codigo, nombre o categoria" data-resource-search="${group.type}"><select class="select" data-resource-picker="${group.type}">${resourceItemOptions(group.type)}</select><button type="button" class="btn btn-small" data-action="add-resource-item" data-kind="${group.type}">Agregar</button></div><div class="resource-added" data-resource-added="${group.type}">${rows || `<div class="resource-empty">${emptyMessage}</div>`}</div></section>`;
  }).join('');
}

function wireResourceRows(root) {
  const container = $('#resource-rows', root);
  if (!container) return;
  container.addEventListener('change', (event) => {
    const row = event.target.closest('[data-resource-row]');
    if (!row) return;
    if (event.target.matches('[data-resource-reuse]') && event.target.checked) {
      const input = $('[data-resource-performance]', row);
      const previous = [...$$('[data-resource-row]', container)].reverse().find((candidate) => candidate !== row && $('[data-resource-type]', candidate)?.value === $('[data-resource-type]', row)?.value && $('[data-resource-performance]', candidate)?.value);
      const previousValue = previous && $('[data-resource-performance]', previous)?.value;
      if (input && previousValue) input.value = previousValue;
    }
  });
  container.addEventListener('click', (event) => {
    const action = event.target.closest('[data-action]')?.dataset.action;
    if (action === 'remove-resource-row') {
      const row = event.target.closest('[data-resource-row]');
      const section = event.target.closest('[data-resource-section]');
      row?.remove();
      updateResourceCount(section);
      if (section && !$$('[data-resource-row]', section).length) $('[data-resource-added]', section).innerHTML = '<div class="resource-empty">Aun no hay recursos agregados.</div>';
      return;
    }
    if (action !== 'add-resource-item') return;
    const type = event.target.closest('[data-action]')?.dataset.kind;
    const section = event.target.closest('[data-resource-section]');
    const picker = $(`[data-resource-picker="${type}"]`, section);
    const id = picker?.value;
    if (!id) return toast('Selecciona un recurso antes de agregarlo.', 'warn');
    if ($$('[data-resource-row]', section).some((row) => $('[data-resource-type]', row)?.value === type && resourceById(type, id)?.id === row.dataset.resourceId)) return toast('Ese recurso ya está agregado en esta categoría.', 'warn');
    const previous = [...$$('[data-resource-row]', container)].reverse().find((row) => $('[data-resource-type]', row)?.value === type && $('[data-resource-performance]', row)?.value);
    const previousValue = previous ? Number($('[data-resource-performance]', previous)?.value) : null;
    const empty = $('.resource-empty', section);
    empty?.remove();
    $('[data-resource-added]', section).insertAdjacentHTML('beforeend', activityResourceRow({ type, id, qty: 0 }, previousValue));
    const added = $('[data-resource-added]', section).lastElementChild;
    if (added) added.dataset.resourceId = id;
    picker.value = '';
    updateResourceCount(section);
  });
  $$('[data-resource-search]', container).forEach((input) => input.addEventListener('input', () => {
    const type = input.dataset.resourceSearch;
    const picker = $(`[data-resource-picker="${type}"]`, container);
    if (!picker) return;
    const term = input.value.trim();
    if (!term) {
      picker.innerHTML = resourceItemOptions(type);
      return;
    }
    Auth.api(`/api/resources?type=${encodeURIComponent(type)}&q=${encodeURIComponent(term)}`, { cache: 'no-store' })
      .then((response) => response.ok ? response.json() : Promise.reject(new Error('No se pudo buscar el recurso.')))
      .then((items) => {
        picker.innerHTML = `<option value="">${items.length ? `Resultados para "${esc(term)}"` : 'Sin resultados'}</option>${items.map((item) => `<option value="${esc(item.id)}">${esc(item.code)} - ${esc(item.name)}</option>`).join('')}`;
      })
      .catch(() => { picker.innerHTML = resourceItemOptions(type, '', term); });
  }));
}

function updateResourceCount(section) {
  const count = $$('[data-resource-row]', section).length;
  const badge = $('[data-resource-count]', section);
  if (badge) badge.textContent = `${count} agregados`;
}

function activityForm(kind, activity = {}, templateName = '') {
  const isLines = kind === 'lines';
  const families = isLines ? ['AT', 'MT', 'BT'] : ['Alta tension', 'Media tension', 'Obra civil', 'Pruebas'];
  const categories = isLines ? ['Estudios y permisos', 'Posteria', 'Conductores', 'Puesta a tierra', 'Equipos de red', 'Cruces especiales', 'Pruebas y cierre', 'Mantenimiento'] : ['Obra civil', 'Equipos AT', 'Equipos MT', 'Montaje', 'Protecciones', 'Control', 'Pruebas'];
  return `<form><div class="form-grid">${codeField(kind, activity)}${fieldHtml('Nombre de actividad', 'name', activity.name || templateName || '', 'text', true)}${selectHtml(isLines ? 'Tipo de linea' : 'Familia de subestacion', 'family', activity.family || families[0], families, true)}${selectHtml('Categoria', 'category', activity.category || categories[0], categories, true)}${selectHtml('Unidad', 'unit', activity.unit || 'und', ['und', 'm', 'm2', 'm3', 'kg', 'hora', 'dia', 'km', 'lote'], true)}${selectHtml('Estado', 'status', activity.status || 'Borrador', ['Borrador', 'En revision', 'Aprobado', 'Obsoleto'], true)}<div class="field-group full"><label class="field-label">Recursos vinculados al APU</label><div id="resource-rows" class="apu-resource-sections">${activityResourceRows(activity)}</div></div></div><div class="form-footer"><button type="button" class="btn" data-action="close-modal">Cancelar</button><button type="submit" class="btn btn-primary">Guardar APU</button></div></form>`;
}

function openActivityModal(kind, id = null, templateName = '') {
  const list = activityCollection(kind);
  const activity = id ? list.find((item) => item.id === id) : {};
  openModal(`${id ? 'Editar' : 'Nueva'} actividad - ${kind === 'lines' ? 'Lineas' : 'Subestaciones'}`, activityForm(kind, activity, templateName), (formData, form) => {
    const data = Object.fromEntries(formData.entries());
    const sharedPerformance = {};
    const resources = [];
    for (const row of $$('[data-resource-row]', form)) {
      const type = row.dataset.resourceType;
      const id = row.dataset.resourceId;
      if (!id) continue;
      const applyPerformance = PERFORMANCE_RESOURCE_TYPES.has(type);
      let performance = applyPerformance ? Number($('[data-resource-performance]', row)?.value) : null;
      if (applyPerformance && $('[data-resource-reuse]', row)?.checked && sharedPerformance[type]) performance = sharedPerformance[type];
      if (applyPerformance && (!Number.isFinite(performance) || performance <= 0)) return toast('Ingresa un rendimiento mayor que cero para los ítems de mano de obra, equipos y transporte.', 'warn');
      const resource = { type, id, qty: Number($('[data-resource-qty]', row).value) || 0, applyPerformance, performance };
      resources.push(resource);
      if (applyPerformance) sharedPerformance[type] = performance;
    }
    const code = id ? activity.code : nextCode(kind); // llave primaria inmutable
    const record = { id: id || uid(kind === 'lines' ? 'lin' : 'sub'), code, name: data.name, family: data.family, category: data.category, unit: data.unit, status: data.status, version: id ? (activity.version || 1) + 1 : 1, resources, updated: today() };
    if (id) state.db[kind][state.db[kind].findIndex((item) => item.id === id)] = record; else state.db[kind].push(record);
    saveDb(); closeModal(); renderView(); toast(id ? 'APU actualizado y versionado.' : 'Actividad creada correctamente.');
  });
  wireResourceRows($('#modal-root'));
}

function budgetForm(budget = {}, templateId = '') {
  const allActivities = [...state.db.substations.map((item) => ({ ...item, kind: 'substations', label: `Subestacion - ${item.code} - ${item.name}` })), ...state.db.lines.map((item) => ({ ...item, kind: 'lines', label: `Linea ${item.family} - ${item.code} - ${item.name}` }))]
    .sort((a, b) => a.code.localeCompare(b.code));
  const selected = new Map((budget.lines || []).map((line) => [`${line.kind}:${line.activityId}`, line.qty]));
  const activityRows = allActivities.map((activity) => {
    const key = `${activity.kind}:${activity.id}`;
    const search = `${activity.label} ${activity.code} ${activity.name} ${activity.family || ''} ${activity.category || ''}`.toLocaleLowerCase();
    return `<label class="budget-activity-row" data-budget-activity data-search="${esc(search)}"><input type="checkbox" name="activity" value="${key}" ${selected.has(key) ? 'checked' : ''}><span>${esc(activity.label)}<br><small class="muted">${money(activityCost(activity.kind, activity))} / ${esc(activity.unit)}</small></span><input class="input" name="qty-${key}" type="number" min="0" step="0.01" value="${selected.get(key) ?? 1}" placeholder="Cantidad"></label>`;
  }).join('');
  const templates = budgetTemplates();
  const templatePicker = !budget.id && templates.length ? `<div class="field-group full"><label class="field-label" for="budget-template-select">Partir de una plantilla</label><select class="select" id="budget-template-select"><option value="">Presupuesto en blanco</option>${templates.map((template) => `<option value="${esc(template.id)}" ${template.id === templateId ? 'selected' : ''}>${esc(template.code)} - ${esc(template.name)}</option>`).join('')}</select><span class="muted small">Carga los APUs, cantidades y porcentajes del proyecto elegido. Luego puedes ajustarlos.</span></div>` : '';
  const templateCheck = `<div class="field-group full"><label class="inline-check"><input type="checkbox" name="isTemplate" ${budget.isTemplate ? 'checked' : ''}> Guardar este proyecto como plantilla (aparecera en "Usar plantilla")</label></div>`;
  return `<form><div class="form-grid">${templatePicker}${fieldHtml('Nombre del proyecto', 'name', budget.name || '', 'text', true)}${fieldHtml('Tipo de proyecto', 'type', budget.type || 'Subestacion AT', 'text', true)}${fieldHtml('Ubicacion', 'location', budget.location || '', 'text', true)}${fieldHtml('Fecha', 'date', budget.date || today(), 'date', true)}${fieldHtml('Administracion (%)', 'admin', budget.admin ?? 15, 'number', true, 'min="0" step="0.1"')}${fieldHtml('Imprevistos (%)', 'contingency', budget.contingency ?? 5, 'number', true, 'min="0" step="0.1"')}${fieldHtml('Utilidad (%)', 'profit', budget.profit ?? 5, 'number', true, 'min="0" step="0.1"')}${fieldHtml('IVA sobre utilidad (%)', 'tax', budget.tax ?? 19, 'number', true, 'min="0" step="0.1"')}${selectHtml('Estado del proyecto', 'status', budget.status || 'Borrador', BUDGET_STATUSES, true)}<div class="field-group full"><label class="field-label" for="budget-activity-search">APUs del presupuesto</label><div class="card budget-activity-list"><div class="budget-activity-search-panel"><div><strong>Buscar APUs</strong><span class="muted small" id="budget-activity-count">${allActivities.length} APUs disponibles</span></div><button type="button" class="table-action" id="clear-budget-activity-search" hidden>Limpiar</button></div><input class="input" id="budget-activity-search" type="search" placeholder="Código, nombre, familia o categoría" autocomplete="off" aria-label="Buscar APUs del presupuesto">${activityRows}<p class="empty budget-activity-empty" hidden>No se encontraron APUs.</p></div></div>${templateCheck}</div><div class="form-footer"><button type="button" class="btn" data-action="close-modal">Cancelar</button><button type="submit" class="btn btn-primary">Guardar presupuesto</button></div></form>`;
}

function openBudgetModal(id = null, templateId = null) {
  const budget = id ? state.db.budgets.find((item) => item.id === id) : {};
  const template = !id && templateId ? state.db.budgets.find((item) => item.id === templateId && item.isTemplate) : null;
  const title = id ? 'Editar presupuesto' : template ? `Nuevo presupuesto desde plantilla: ${esc(template.name)}` : 'Nuevo presupuesto';
  openModal(title, withBudgetPrices(budget, () => budgetForm(template ? budgetFromTemplate(template) : budget, template ? template.id : '')), (formData, form) => {
    const data = Object.fromEntries(formData.entries());
    if (id && isFrozenBudget(budget)) {
      // Congelado: solo cambia el estado (y la marca de plantilla); APUs, cantidades y precios se conservan.
      const record = { ...budget, status: data.status || budget.status, isTemplate: data.isTemplate === 'on' };
      state.db.budgets[state.db.budgets.findIndex((item) => item.id === id)] = record;
      saveDb(); closeModal(); renderView();
      return toast(isFrozenBudget(record) ? 'Presupuesto actualizado. Sus precios siguen congelados.' : `Estado cambiado a "${record.status}". El presupuesto vuelve a usar los precios actuales y ya se puede editar.`);
    }
    const lines = [...form.querySelectorAll('input[name="activity"]:checked')].map((input) => { const [kind, activityId] = input.value.split(':'); return { kind, activityId, qty: Number(form.querySelector(`[name="qty-${kind}:${activityId}"]`)?.value) || 1 }; });
    if (!lines.length) return toast('Selecciona al menos una actividad para el presupuesto.', 'warn');
    const record = { ...(id ? budget : { ownerId: Auth.user.id, ownerName: Auth.user.name }), id: id || uid('budget'), code: budget.code || `PP-${new Date().getFullYear()}-${String(state.db.budgets.length + 1).padStart(3, '0')}`, name: data.name, type: data.type, location: data.location, date: data.date, status: data.status || budget.status || 'Borrador', admin: Number(data.admin) || 0, contingency: Number(data.contingency) || 0, profit: Number(data.profit) || 0, tax: Number(data.tax) || 0, isTemplate: data.isTemplate === 'on', lines };
    if (id) state.db.budgets[state.db.budgets.findIndex((item) => item.id === id)] = record; else state.db.budgets.push(record);
    saveDb(); closeModal(); renderView(); toast(id ? 'Presupuesto actualizado.' : 'Presupuesto creado correctamente.');
  });
  const root = $('#modal-root');
  if (id && isFrozenBudget(budget)) {
    const form = $('form', root);
    $$('input, select', form).forEach((element) => { if (!['status', 'isTemplate'].includes(element.name)) element.disabled = true; });
    const taken = budget.priceSnapshot?.takenAt ? new Date(budget.priceSnapshot.takenAt).toLocaleDateString('es-CO') : '';
    form.insertAdjacentHTML('afterbegin', `<div class="card" style="margin-bottom:14px;border-left:4px solid var(--gold)"><strong>Precios congelados</strong><p class="muted small" style="margin:4px 0 0">Este presupuesto esta en "${esc(budget.status)}" y conserva los precios${taken ? ` del ${esc(taken)}` : ''}, aunque se actualicen los catalogos. Para modificarlo o actualizar sus precios cambia el estado a Borrador, Preliminar o En revision.</p></div>`);
  }
  const templateSelect = $('#budget-template-select', root);
  if (templateSelect) templateSelect.addEventListener('change', () => openBudgetModal(null, templateSelect.value || null));
  const search = $('#budget-activity-search', root);
  const rows = $$('[data-budget-activity]', root);
  const count = $('#budget-activity-count', root);
  const empty = $('.budget-activity-empty', root);
  const clear = $('#clear-budget-activity-search', root);
  const applyActivitySearch = () => {
    const term = (search?.value || '').trim().toLocaleLowerCase();
    let visible = 0;
    rows.forEach((row) => {
      const matches = !term || row.dataset.search.includes(term);
      row.hidden = !matches;
      if (matches) visible += 1;
    });
    if (count) count.textContent = term ? `${visible} de ${rows.length} APUs encontrados` : `${rows.length} APUs disponibles`;
    if (empty) empty.hidden = visible !== 0;
    if (clear) clear.hidden = !term;
  };
  if (search) search.addEventListener('input', applyActivitySearch);
  if (clear) clear.addEventListener('click', () => {
    search.value = '';
    applyActivitySearch();
    search.focus();
  });
}

function deleteBudget(id) {
  const budget = state.db.budgets.find((item) => item.id === id);
  if (!budget || !canDeleteBudget(budget)) return deny();
  if (!window.confirm(`¿Eliminar el presupuesto ${budget.code} - ${budget.name}? Esta acción no se puede deshacer.`)) return;
  state.db.budgets = state.db.budgets.filter((item) => item.id !== id);
  saveDb(); renderView(); toast('Presupuesto eliminado.');
}

function changeBudgetStatus(id, status) {
  const budget = state.db.budgets.find((item) => item.id === id);
  if (!budget || budget.status === status || !canEditBudget(budget)) return;
  budget.status = status;
  saveDb();
  renderView();
  toast(`Estado del proyecto actualizado a "${status}".${isFrozenBudget(budget) ? ' Sus precios quedan congelados.' : ''}`);
}

function exportData() {
  const blob = new Blob([JSON.stringify(state.db, null, 2)], { type: 'application/json' });
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `presupuesto-henrricson-respaldo-${today()}.json`;
  link.click();
  URL.revokeObjectURL(link.href);
  toast('Respaldo descargado.');
}

// ---------------------------------------------------------------------------
// EXPORTACION A EXCEL - Libro profesional tipo CONSTRUDATA
// Genera un .xlsx totalmente diligenciado y enlazado por formulas nativas:
// PARAMETROS -> tablas maestras -> hojas de APU -> PRESUPUESTO GENERAL -> RESUMEN.
// Usa xlsx-js-style (fork de SheetJS con estilos). Formato de moneda/porcentaje,
// bordes, encabezados corporativos, celdas de entrada diferenciadas.
// ---------------------------------------------------------------------------

const XLS_MONEY = '"$"#,##0';
const XLS_PCT = '0.0%';
const XLS_NUM = '#,##0.00';
const XLS_COLORS = { navy: '17324D', navy2: '214E6B', teal: '218C84', softTeal: 'E6F3F1', input: 'FFF8E7', head: '214E6B', band: 'F5F7F8', line: 'D6E0E6' };

function xlsBorder() {
  const side = { style: 'thin', color: { rgb: XLS_COLORS.line } };
  return { top: side, bottom: side, left: side, right: side };
}
const XLS_STYLE = {
  title: { font: { bold: true, sz: 13, color: { rgb: 'FFFFFF' } }, fill: { fgColor: { rgb: XLS_COLORS.navy } }, alignment: { horizontal: 'left', vertical: 'center' } },
  header: { font: { bold: true, sz: 9, color: { rgb: 'FFFFFF' } }, fill: { fgColor: { rgb: XLS_COLORS.head } }, alignment: { horizontal: 'center', vertical: 'center', wrapText: true }, border: xlsBorder() },
  label: { font: { bold: true, color: { rgb: XLS_COLORS.navy } } },
  cell: { border: xlsBorder(), alignment: { vertical: 'center' } },
  input: { fill: { fgColor: { rgb: XLS_COLORS.input } }, border: xlsBorder(), alignment: { vertical: 'center' } },
  total: { font: { bold: true, color: { rgb: XLS_COLORS.navy } }, fill: { fgColor: { rgb: XLS_COLORS.softTeal } }, border: xlsBorder() },
  grand: { font: { bold: true, sz: 11, color: { rgb: 'FFFFFF' } }, fill: { fgColor: { rgb: XLS_COLORS.teal } }, border: xlsBorder() }
};

function xlsRef(sheetName) {
  return /^[A-Za-z0-9_]+$/.test(sheetName) ? sheetName : `'${sheetName.replace(/'/g, "''")}'`;
}

// Construye una hoja a partir de una matriz de "specs" de celda.
// Cada spec: { v, f, t, z, s }.  null/undefined => celda vacia.
function xlsSheet(matrix, opts = {}) {
  const ws = {};
  let maxCol = 0;
  matrix.forEach((row, r) => {
    if (row.length - 1 > maxCol) maxCol = row.length - 1;
    row.forEach((spec, c) => {
      if (spec === null || spec === undefined) return;
      const addr = XLSX.utils.encode_cell({ r, c });
      const cell = {};
      if (spec.f !== undefined) {
        cell.t = spec.t || 'n';
        cell.f = String(spec.f).replace(/^=/, ''); // SheetJS espera la formula sin '=' inicial
        if (spec.v !== undefined) cell.v = spec.v;
      } else {
        const v = spec.v;
        cell.t = typeof v === 'number' ? 'n' : 's';
        cell.v = v === undefined || v === null ? '' : v;
      }
      if (spec.z) cell.z = spec.z;
      if (spec.s) cell.s = spec.s;
      ws[addr] = cell;
    });
  });
  ws['!ref'] = XLSX.utils.encode_range({ s: { r: 0, c: 0 }, e: { r: Math.max(0, matrix.length - 1), c: Math.max(0, maxCol) } });
  if (opts.cols) ws['!cols'] = opts.cols;
  if (opts.merges) ws['!merges'] = opts.merges;
  if (opts.autofilter) ws['!autofilter'] = { ref: opts.autofilter };
  if (opts.freeze) ws['!freeze'] = opts.freeze;
  ws['!margins'] = { left: 0.5, right: 0.5, top: 0.6, bottom: 0.6, header: 0.3, footer: 0.3 };
  return ws;
}

function buildMasterSheet(title, items, priceField) {
  const cell = (v, s, z) => ({ v, s, z });
  const matrix = [
    [cell(title, XLS_STYLE.title)],
    [cell('Codigo', XLS_STYLE.header), cell('Descripcion', XLS_STYLE.header), cell('Unidad', XLS_STYLE.header), cell('Precio Unitario', XLS_STYLE.header), cell('Observaciones', XLS_STYLE.header)]
  ];
  items.forEach((it) => {
    matrix.push([
      cell(it.code || '', XLS_STYLE.cell),
      cell(it.name || '', XLS_STYLE.cell),
      cell(it.unit || '', XLS_STYLE.cell),
      cell(Number(it[priceField] || 0), XLS_STYLE.input, XLS_MONEY),
      cell(it.spec || it.capacity || it.route || it.supplier || '', XLS_STYLE.cell)
    ]);
  });
  const lastRow = Math.max(2, items.length + 2);
  return xlsSheet(matrix, {
    cols: [{ wch: 16 }, { wch: 42 }, { wch: 10 }, { wch: 16 }, { wch: 30 }],
    merges: [{ s: { r: 0, c: 0 }, e: { r: 0, c: 4 } }],
    autofilter: `A2:E${lastRow}`,
    freeze: { xSplit: 0, ySplit: 2, topLeftCell: 'A3' }
  });
}

// Devuelve la direccion (1-based) del precio de un recurso en su hoja maestra.
function masterPriceCell(masterInfo, type, id) {
  const info = masterInfo[type];
  const row = info && info.rowById[id];
  return row ? `${xlsRef(info.sheet)}!$D$${row}` : null;
}
function masterDescCell(masterInfo, type, id, col) {
  const info = masterInfo[type];
  const row = info && info.rowById[id];
  return row ? `${xlsRef(info.sheet)}!$${col}$${row}` : null;
}

function buildApuSheet(entry, masterInfo) {
  const { activity, kind, index } = entry;
  const cell = (v, s, z) => ({ v, s, z });
  const F = (f, s, z, t) => ({ f, s, z, t });
  const matrix = [
    [cell(`ANALISIS DE PRECIO UNITARIO No. ${String(index).padStart(2, '0')}`, XLS_STYLE.title)],
    [cell('Codigo', XLS_STYLE.label), cell(activity.code || '', XLS_STYLE.cell), null, cell('Unidad', XLS_STYLE.label), cell(activity.unit || '', XLS_STYLE.cell)],
    [cell('Descripcion', XLS_STYLE.label), cell(activity.name || '', XLS_STYLE.cell)],
    [cell('Capitulo', XLS_STYLE.label), cell(activity.family || activity.category || 'General', XLS_STYLE.cell), null, cell('Rendimiento', XLS_STYLE.label), cell(1, XLS_STYLE.cell, XLS_NUM)],
    [],
    [cell('TIPO', XLS_STYLE.header), cell('CODIGO', XLS_STYLE.header), cell('DESCRIPCION', XLS_STYLE.header), cell('UNIDAD', XLS_STYLE.header), cell('CANTIDAD', XLS_STYLE.header), cell('VR. UNITARIO', XLS_STYLE.header), cell('RENDIMIENTO', XLS_STYLE.header), cell('VR. PARCIAL', XLS_STYLE.header)]
  ];
  const parcialRows = [];
  entry.rows = [];
  (activity.resources || []).forEach((resource) => {
    const item = resourceById(resource.type, resource.id);
    if (!item) return;
    const priceRef = masterPriceCell(masterInfo, resource.type, resource.id);
    const descRef = masterDescCell(masterInfo, resource.type, resource.id, 'B');
    const unitRef = masterDescCell(masterInfo, resource.type, resource.id, 'C');
    const rowNum = matrix.length + 1; // 1-based Excel row for this resource
    parcialRows.push(rowNum);
    entry.rows.push({ type: resource.type, id: resource.id, row: rowNum, perf: PERFORMANCE_RESOURCE_TYPES.has(resource.type) });
    matrix.push([
      cell(RESOURCE_TYPE_LABELS[resource.type] || resource.type, XLS_STYLE.cell),
      cell(item.code || '', XLS_STYLE.cell),
      descRef ? F(descRef, XLS_STYLE.cell, undefined, 's') : cell(item.name || '', XLS_STYLE.cell),
      unitRef ? F(unitRef, XLS_STYLE.cell, undefined, 's') : cell(item.unit || '', XLS_STYLE.cell),
      cell(Number(resource.qty || 0), XLS_STYLE.input, XLS_NUM),
      priceRef ? F(priceRef, XLS_STYLE.cell, XLS_MONEY) : cell(resourceValue(resource.type, item), XLS_STYLE.cell, XLS_MONEY),
      cell(PERFORMANCE_RESOURCE_TYPES.has(resource.type) ? Number(resource.performance) || 1 : 1, XLS_STYLE.input, XLS_NUM),
      F(PERFORMANCE_RESOURCE_TYPES.has(resource.type) ? `ROUND(E${rowNum}*F${rowNum}/G${rowNum},0)` : `ROUND(E${rowNum}*F${rowNum},0)`, XLS_STYLE.cell, XLS_MONEY)
    ]);
  });
  const first = parcialRows[0];
  const last = parcialRows[parcialRows.length - 1];
  const sumFormula = parcialRows.length ? `SUM(H${first}:H${last})` : '0';
  matrix.push([]);
  const cdRow = matrix.length + 1;
  matrix.push([cell('COSTO DIRECTO (Precio unitario)', XLS_STYLE.total), null, null, null, null, null, null, F(sumFormula, XLS_STYLE.grand, XLS_MONEY)]);
  entry.puCell = `${xlsRef(entry.sheetName)}!$H$${cdRow}`;
  return xlsSheet(matrix, {
    cols: [{ wch: 16 }, { wch: 16 }, { wch: 40 }, { wch: 10 }, { wch: 12 }, { wch: 16 }, { wch: 14 }, { wch: 18 }],
    merges: [
      { s: { r: 0, c: 0 }, e: { r: 0, c: 7 } },
      { s: { r: 2, c: 1 }, e: { r: 2, c: 7 } },
      { s: { r: cdRow - 1, c: 0 }, e: { r: cdRow - 1, c: 6 } }
    ],
    freeze: { xSplit: 0, ySplit: 6, topLeftCell: 'A7' }
  });
}

// Hoja PRESUPUESTO GENERAL: por cada actividad muestra el valor unitario y el total
// desglosados en Material, Mano de obra, Equipo y herramientas y Transporte.
// Los valores unitarios se leen (por formula) de la hoja APU de cada actividad.
const PRESUPUESTO_TYPES = ['materials', 'labor', 'equipment', 'transport'];
const PRESUPUESTO_LAST_COL = 13; // columna N

function buildPresupuestoSheet(budget, apuList) {
  const cell = (v, s, z) => ({ v, s, z });
  const F = (f, s, z) => ({ f, s, z });
  const cols = { unit: ['F', 'G', 'H', 'I'], total: ['J', 'K', 'L', 'M'] };
  const blankHeader = { v: '', s: XLS_STYLE.header };
  const matrix = [
    [cell(`PRESUPUESTO GENERAL - ${budget.name}`, XLS_STYLE.title)],
    [cell(`Codigo: ${budget.code}    Tipo: ${budget.type}    Ubicacion: ${budget.location}    Fecha: ${budget.date}`, XLS_STYLE.label)],
    [blankHeader, blankHeader, blankHeader, blankHeader, blankHeader, cell('VALOR UNITARIO', XLS_STYLE.header), blankHeader, blankHeader, blankHeader, cell('TOTALES', XLS_STYLE.header), blankHeader, blankHeader, blankHeader, blankHeader],
    ['ITEM', 'CODIGO', 'DESCRIPCION', 'UNIDAD', 'CANTIDAD', 'Material unitario', 'Mano de obra unitario', 'Equipo y herramientas unitario', 'Transporte unitario', 'Material', 'Mano de obra', 'Equipo y herramientas', 'Transporte', 'TOTAL'].map((label) => cell(label, XLS_STYLE.header))
  ];
  const dataRows = [];
  apuList.forEach((entry, i) => {
    const rowNum = matrix.length + 1;
    dataRows.push(rowNum);
    entry.presRow = rowNum;
    const sheet = xlsRef(entry.sheetName);
    const rows = (entry.rows || []).map((line) => line.row);
    const first = Math.min(...rows);
    const last = Math.max(...rows);
    const unit = (type) => (rows.length
      ? F(`SUMIF(${sheet}!$A$${first}:$A$${last},"${RESOURCE_TYPE_LABELS[type]}",${sheet}!$H$${first}:$H$${last})`, XLS_STYLE.cell, XLS_MONEY)
      : cell(0, XLS_STYLE.cell, XLS_MONEY));
    matrix.push([
      cell(i + 1, XLS_STYLE.cell),
      cell(entry.activity.code || '', XLS_STYLE.cell),
      cell(entry.activity.name || '', XLS_STYLE.cell),
      cell(entry.activity.unit || '', XLS_STYLE.cell),
      cell(entry.qty, XLS_STYLE.input, XLS_NUM),
      ...PRESUPUESTO_TYPES.map(unit),
      ...cols.unit.map((unitCol) => F(`ROUND($E${rowNum}*${unitCol}${rowNum},0)`, XLS_STYLE.cell, XLS_MONEY)),
      F(`SUM(J${rowNum}:M${rowNum})`, XLS_STYLE.total, XLS_MONEY)
    ]);
  });
  const from = dataRows[0];
  const to = dataRows[dataRows.length - 1];
  const cdRow = matrix.length + 1;
  const sum = (col) => F(dataRows.length ? `SUM(${col}${from}:${col}${to})` : '0', XLS_STYLE.grand, XLS_MONEY);
  matrix.push([cell('COSTO DIRECTO TOTAL', XLS_STYLE.grand), null, null, null, null, null, null, null, null, ...[...cols.total, 'N'].map(sum)]);
  const directCell = `${xlsRef('PRESUPUESTO GENERAL')}!$N$${cdRow}`;
  const ws = xlsSheet(matrix, {
    cols: [{ wch: 8 }, { wch: 16 }, { wch: 46 }, { wch: 10 }, { wch: 12 }, { wch: 16 }, { wch: 16 }, { wch: 18 }, { wch: 16 }, { wch: 16 }, { wch: 16 }, { wch: 18 }, { wch: 16 }, { wch: 18 }],
    merges: [
      { s: { r: 0, c: 0 }, e: { r: 0, c: PRESUPUESTO_LAST_COL } },
      { s: { r: 1, c: 0 }, e: { r: 1, c: PRESUPUESTO_LAST_COL } },
      { s: { r: 2, c: 0 }, e: { r: 2, c: 4 } },
      { s: { r: 2, c: 5 }, e: { r: 2, c: 8 } },
      { s: { r: 2, c: 9 }, e: { r: 2, c: 13 } },
      { s: { r: cdRow - 1, c: 0 }, e: { r: cdRow - 1, c: 8 } }
    ],
    freeze: { xSplit: 0, ySplit: 4, topLeftCell: 'A5' }
  });
  return { ws, directCell };
}

function buildParametrosSheet(budget) {
  const cell = (v, s, z) => ({ v, s, z });
  const matrix = [
    [cell('PARAMETROS DEL PRESUPUESTO', XLS_STYLE.title)],
    [cell('Modifique los valores; todo el libro se recalcula.', XLS_STYLE.label)],
    [cell('Concepto', XLS_STYLE.header), cell('Valor', XLS_STYLE.header)],
    [cell('Administracion (A)', XLS_STYLE.label), cell((Number(budget.admin) || 0) / 100, XLS_STYLE.input, XLS_PCT)],
    [cell('Imprevistos (I)', XLS_STYLE.label), cell((Number(budget.contingency) || 0) / 100, XLS_STYLE.input, XLS_PCT)],
    [cell('Utilidad (U)', XLS_STYLE.label), cell((Number(budget.profit) || 0) / 100, XLS_STYLE.input, XLS_PCT)],
    [cell('IVA sobre la Utilidad', XLS_STYLE.label), cell((Number(budget.tax) || 0) / 100, XLS_STYLE.input, XLS_PCT)]
  ];
  const ws = xlsSheet(matrix, {
    cols: [{ wch: 30 }, { wch: 14 }],
    merges: [{ s: { r: 0, c: 0 }, e: { r: 0, c: 1 } }, { s: { r: 1, c: 0 }, e: { r: 1, c: 1 } }]
  });
  return {
    ws,
    admin: `${xlsRef('PARAMETROS')}!$B$4`,
    contingency: `${xlsRef('PARAMETROS')}!$B$5`,
    profit: `${xlsRef('PARAMETROS')}!$B$6`,
    tax: `${xlsRef('PARAMETROS')}!$B$7`
  };
}

function buildResumenSheet(directCell, paramCells) {
  const cell = (v, s, z) => ({ v, s, z });
  const F = (f, s, z) => ({ f, s, z });
  const D = directCell;
  const matrix = [
    [cell('RESUMEN GENERAL DEL PRESUPUESTO', XLS_STYLE.title)],
    [],
    [cell('Concepto', XLS_STYLE.header), cell('Valor', XLS_STYLE.header)],
    [cell('Costo Directo', XLS_STYLE.label), F(`=ROUND(${D},0)`, XLS_STYLE.cell, XLS_MONEY)],
    [cell('Administracion', XLS_STYLE.label), F(`=ROUND(${D}*${paramCells.admin},0)`, XLS_STYLE.cell, XLS_MONEY)],
    [cell('Imprevistos', XLS_STYLE.label), F(`=ROUND(${D}*${paramCells.contingency},0)`, XLS_STYLE.cell, XLS_MONEY)],
    [cell('Utilidad', XLS_STYLE.label), F(`=ROUND(${D}*${paramCells.profit},0)`, XLS_STYLE.cell, XLS_MONEY)],
    [cell('Subtotal (CD + AIU)', XLS_STYLE.total), F('=B4+B5+B6+B7', XLS_STYLE.total, XLS_MONEY)],
    [cell('IVA sobre la Utilidad', XLS_STYLE.label), F(`=ROUND(B7*${paramCells.tax},0)`, XLS_STYLE.cell, XLS_MONEY)],
    [cell('VALOR TOTAL DEL PROYECTO', XLS_STYLE.grand), F('=B8+B9', XLS_STYLE.grand, XLS_MONEY)]
  ];
  const ws = xlsSheet(matrix, {
    cols: [{ wch: 34 }, { wch: 18 }],
    merges: [{ s: { r: 0, c: 0 }, e: { r: 0, c: 1 } }]
  });
  return ws;
}

// Recursos realmente usados por el presupuesto y su cantidad total real:
// cantidad del recurso en el APU x cantidad de la actividad en el presupuesto.
// En mano de obra, equipos y transporte la cantidad se divide por el rendimiento,
// igual que el costo del APU. Un mismo recurso usado en varias actividades se suma.
function collectBudgetUsage(apuList) {
  const buckets = { materials: new Map(), labor: new Map(), equipment: new Map(), transport: new Map() };
  apuList.forEach((entry) => {
    (entry.activity.resources || []).forEach((resource) => {
      const bucket = buckets[resource.type];
      const item = resourceById(resource.type, resource.id);
      if (!bucket || !item) return;
      const performance = PERFORMANCE_RESOURCE_TYPES.has(resource.type) ? Number(resource.performance) || 1 : 1;
      const qty = Number(resource.qty || 0) / performance * entry.qty;
      const row = bucket.get(item.id) || { item, qty: 0 };
      row.qty += qty;
      bucket.set(item.id, row);
    });
  });
  const byCode = (a, b) => String(a.item.code || a.item.name || '').localeCompare(String(b.item.code || b.item.name || ''), 'es', { numeric: true });
  return Object.fromEntries(Object.entries(buckets).map(([type, bucket]) => [type, [...bucket.values()].sort(byCode)]));
}

// Para cada recurso, los terminos "cantidad en la hoja APU / rendimiento x cantidad de la actividad"
// que se suman en la columna Cantidad Total (asi el libro sigue recalculandose si se editan cantidades).
function buildQuantityTerms(apuList) {
  const terms = new Map();
  const presupuesto = xlsRef('PRESUPUESTO GENERAL');
  apuList.forEach((entry) => {
    const sheet = xlsRef(entry.sheetName);
    (entry.rows || []).forEach((line) => {
      const key = `${line.type}:${line.id}`;
      const base = line.perf ? `${sheet}!$E$${line.row}/${sheet}!$G$${line.row}` : `${sheet}!$E$${line.row}`;
      if (!terms.has(key)) terms.set(key, []);
      terms.get(key).push(`${base}*${presupuesto}!$E$${entry.presRow}`);
    });
  });
  return terms;
}

const XLS_QTY = '#,##0.00##';
const XLS_FORMULA_LIMIT = 7500; // Excel admite hasta 8192 caracteres por formula

// Hoja maestra del presupuesto: solo recursos usados, con cantidad total y valor total.
// Las columnas A-D coinciden con las del catalogo, por lo que los APU siguen leyendo
// descripcion, unidad y precio desde aqui.
function buildBudgetMasterSheet(def, rows, quantityTerms) {
  const cell = (v, s, z) => ({ v, s, z });
  const F = (f, s, z) => ({ f, s, z });
  const cols = [{ wch: 16 }, { wch: 42 }, { wch: 10 }, { wch: 16 }, { wch: 16 }, { wch: 18 }, { wch: 30 }];
  const header = ['Codigo', 'Descripcion', 'Unidad', 'Precio Unitario', 'Cantidad Total', 'Valor Total', 'Observaciones'].map((label) => cell(label, XLS_STYLE.header));
  const matrix = [[cell(def.title, XLS_STYLE.title)], header];
  if (!rows.length) {
    matrix.push([cell('Este presupuesto no utiliza recursos de este tipo.', XLS_STYLE.label)]);
    return xlsSheet(matrix, { cols, merges: [{ s: { r: 0, c: 0 }, e: { r: 0, c: 6 } }, { s: { r: 2, c: 0 }, e: { r: 2, c: 6 } }], freeze: { xSplit: 0, ySplit: 2, topLeftCell: 'A3' } });
  }
  let fixedQuantities = 0;
  rows.forEach(({ item, qty }) => {
    const rowNum = matrix.length + 1;
    const terms = quantityTerms.get(`${def.type}:${item.id}`) || [];
    const formula = terms.join('+');
    const linked = terms.length && formula.length <= XLS_FORMULA_LIMIT;
    if (!linked) fixedQuantities += 1;
    matrix.push([
      cell(item.code || '', XLS_STYLE.cell),
      cell(item.name || '', XLS_STYLE.cell),
      cell(item.unit || '', XLS_STYLE.cell),
      cell(Number(item[def.price] || 0), XLS_STYLE.input, XLS_MONEY),
      linked ? F(formula, XLS_STYLE.cell, XLS_QTY) : cell(qty, XLS_STYLE.cell, XLS_QTY),
      F(`D${rowNum}*E${rowNum}`, XLS_STYLE.cell, XLS_MONEY),
      cell(item.spec || item.capacity || item.route || item.supplier || '', XLS_STYLE.cell)
    ]);
  });
  const lastRow = matrix.length;
  const totalRow = lastRow + 1;
  matrix.push([cell('TOTAL', XLS_STYLE.grand), null, null, null, null, F(`SUM(F3:F${lastRow})`, XLS_STYLE.grand, XLS_MONEY)]);
  const notes = [
    'Solo se listan los recursos utilizados en este presupuesto.',
    def.price === 'price'
      ? 'Cantidad Total = cantidad del material en cada APU x cantidad de la actividad en el presupuesto.'
      : 'Cantidad Total = cantidad en cada APU x cantidad de la actividad, dividida por el rendimiento.',
    'Valor Total = Precio x Cantidad, sin redondeos intermedios; puede diferir en pesos del Costo Directo.'
  ];
  if (fixedQuantities) notes.push(`${fixedQuantities} cantidad(es) se exportan como valor fijo: el recurso aparece en demasiadas actividades para una formula.`);
  const merges = [{ s: { r: 0, c: 0 }, e: { r: 0, c: 6 } }, { s: { r: totalRow - 1, c: 0 }, e: { r: totalRow - 1, c: 4 } }];
  matrix.push([]);
  notes.forEach((note) => {
    merges.push({ s: { r: matrix.length, c: 0 }, e: { r: matrix.length, c: 6 } });
    matrix.push([cell(note, XLS_STYLE.label)]);
  });
  return xlsSheet(matrix, { cols, merges, autofilter: `A2:G${lastRow}`, freeze: { xSplit: 0, ySplit: 2, topLeftCell: 'A3' } });
}

function buildBudgetWorkbook(budget) {
  const apuList = budget.lines
    .map((line, i) => {
      const activity = activityById(line.kind, line.activityId);
      if (!activity) return null;
      return { activity, kind: line.kind, qty: Number(line.qty || 0), unitCost: activityCost(line.kind, activity), index: i + 1 };
    })
    .filter(Boolean);

  // Tablas maestras: SOLO los recursos que usa este presupuesto (no todo el catalogo),
  // con su cantidad total real. Se registra la fila de cada recurso para enlazar los APU.
  const masterDefs = [
    { type: 'materials', sheet: 'MATERIALES', title: 'MATERIALES UTILIZADOS EN EL PROYECTO', price: 'price' },
    { type: 'labor', sheet: 'MANO DE OBRA', title: 'MANO DE OBRA UTILIZADA EN EL PROYECTO', price: 'rate' },
    { type: 'equipment', sheet: 'EQUIPOS', title: 'EQUIPOS Y HERRAMIENTAS UTILIZADOS EN EL PROYECTO', price: 'rate' },
    { type: 'transport', sheet: 'TRANSPORTE', title: 'TRANSPORTE UTILIZADO EN EL PROYECTO', price: 'rate' }
  ];
  const usage = collectBudgetUsage(apuList);
  const masterInfo = {};
  masterDefs.forEach((def) => {
    const rowById = {};
    usage[def.type].forEach((row, idx) => { rowById[row.item.id] = idx + 3; }); // titulo=1, encabezado=2, datos desde 3
    masterInfo[def.type] = { sheet: def.sheet, rowById };
  });

  // Hojas de APU (numeradas) - referencian precios de las tablas maestras.
  const usedNames = new Set();
  const apuSheets = apuList.map((entry) => {
    let name = `APU ${String(entry.index).padStart(2, '0')} - ${entry.activity.code}`.replace(/[:\\/?*[\]]/g, '-').slice(0, 31);
    while (usedNames.has(name)) name = `${name.slice(0, 28)}-${entry.index}`;
    usedNames.add(name);
    entry.sheetName = name;
    return { name, ws: buildApuSheet(entry, masterInfo) };
  });

  const presupuesto = buildPresupuestoSheet(budget, apuList);
  const parametros = buildParametrosSheet(budget);
  const resumen = buildResumenSheet(presupuesto.directCell, parametros);
  const quantityTerms = buildQuantityTerms(apuList);
  const masterSheets = masterDefs.map((def) => ({ name: def.sheet, ws: buildBudgetMasterSheet(def, usage[def.type], quantityTerms) }));

  // Ensamblado del libro en orden logico de lectura.
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, parametros.ws, 'PARAMETROS');
  XLSX.utils.book_append_sheet(wb, presupuesto.ws, 'PRESUPUESTO GENERAL');
  XLSX.utils.book_append_sheet(wb, resumen, 'RESUMEN GENERAL');
  masterSheets.forEach((s) => XLSX.utils.book_append_sheet(wb, s.ws, s.name));
  apuSheets.forEach((s) => XLSX.utils.book_append_sheet(wb, s.ws, s.name));
  wb.Workbook = wb.Workbook || {};
  wb.Workbook.Views = [{ RTL: false }];
  return wb;
}

function exportBudgetToExcel(id) {
  const budget = state.db.budgets.find((item) => item.id === id);
  if (!budget) return toast('No se encontro el presupuesto.', 'warn');
  if (typeof XLSX === 'undefined') return toast('El generador de Excel no cargo. Recarga la pagina con conexion a internet (se necesita la primera vez).', 'warn');
  if (!budget.lines.length) return toast('Este presupuesto no tiene actividades para exportar.', 'warn');
  try {
    const wb = withBudgetPrices(budget, () => buildBudgetWorkbook(budget));
    XLSX.writeFile(wb, `presupuesto-${budget.code}-${today()}.xlsx`);
    toast('Presupuesto exportado: libro con parametros, APUs y resumen.');
  } catch (error) {
    console.error(error);
    toast('Ocurrio un error al generar el Excel.', 'warn');
  }
}

function exportCatalogsToExcel() {
  if (typeof XLSX === 'undefined') return toast('El generador de Excel no cargo. Recarga la pagina.', 'warn');
  const defs = [
    { type: 'materials', sheet: 'MATERIALES', title: 'BASE DE DATOS - MATERIALES', price: 'price' },
    { type: 'labor', sheet: 'MANO DE OBRA', title: 'BASE DE DATOS - MANO DE OBRA', price: 'rate' },
    { type: 'equipment', sheet: 'EQUIPOS', title: 'BASE DE DATOS - EQUIPOS Y HERRAMIENTAS', price: 'rate' },
    { type: 'transport', sheet: 'TRANSPORTE', title: 'BASE DE DATOS - TRANSPORTE', price: 'rate' }
  ];
  try {
    const wb = XLSX.utils.book_new();
    defs.forEach((def) => {
      const ws = buildMasterSheet(def.title, collection(def.type), def.price);
      XLSX.utils.book_append_sheet(wb, ws, def.sheet);
    });
    XLSX.writeFile(wb, `catalogos-henrricson-${today()}.xlsx`);
    toast('Catalogos exportados a Excel.');
  } catch (error) {
    console.error(error);
    toast('Ocurrio un error al generar el Excel.', 'warn');
  }
}

function importData() {
  if (!canImport()) return deny();
  const input = document.createElement('input');
  input.type = 'file'; input.accept = 'application/json,.json';
  input.addEventListener('change', () => {
    const file = input.files?.[0]; if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const incoming = JSON.parse(reader.result);
        const required = ['materials', 'labor', 'equipment', 'transport', 'substations', 'lines', 'budgets'];
        if (!required.every((key) => Array.isArray(incoming[key]))) throw new Error('Estructura invalida');
        state.db = normalizeDb(incoming); saveDb(); renderView(); toast('Respaldo importado correctamente.');
      } catch (error) { toast('No se pudo importar el archivo.', 'warn'); }
    };
    reader.readAsText(file);
  });
  input.click();
}

function refocusInput(container, selector) {
  const el = $(selector, container);
  if (el) { el.focus(); const value = el.value; el.value = ''; el.value = value; }
}

function bindViewActions() {
  const container = $('#view-container');
  $$('[data-view]', container).forEach((button) => button.addEventListener('click', () => setView(button.dataset.view)));
  $$('[data-action]', container).forEach((button) => button.addEventListener('click', () => handleAction(button.dataset.action, button.dataset)));

  // Catalogos: busqueda + filtro de estado combinados.
  const catalogSearch = $('[data-catalog-search]', container);
  const catalogStatus = $('[data-catalog-status]', container);
  const rerenderCatalog = (kind, keepFocus) => {
    const value = catalogSearch ? catalogSearch.value : '';
    const status = catalogStatus ? catalogStatus.value : 'Todos';
    container.innerHTML = renderCatalog(kind, value, status);
    bindViewActions();
    if (keepFocus) refocusInput(container, '[data-catalog-search]');
  };
  if (catalogSearch) catalogSearch.addEventListener('input', () => rerenderCatalog(catalogSearch.dataset.catalogSearch, true));
  if (catalogStatus) catalogStatus.addEventListener('change', () => rerenderCatalog(catalogStatus.dataset.catalogStatus, false));

  // Actividades: busqueda + filtro de estado combinados.
  const activitySearch = $('[data-activity-search]', container);
  const activityStatus = $('[data-activity-status]', container);
  const rerenderActivities = (kind, keepFocus) => {
    const value = activitySearch ? activitySearch.value : '';
    const status = activityStatus ? activityStatus.value : 'Todos';
    container.innerHTML = renderActivities(kind, value, status);
    bindViewActions();
    if (keepFocus) refocusInput(container, '[data-activity-search]');
  };
  if (activitySearch) activitySearch.addEventListener('input', () => rerenderActivities(activitySearch.dataset.activitySearch, true));
  if (activityStatus) activityStatus.addEventListener('change', () => rerenderActivities(activityStatus.dataset.activityStatus, false));

  // Presupuestos: busqueda + filtro de estado por ocultamiento de filas.
  const budgetSearch = $('#budget-search', container);
  const budgetStatus = $('#budget-status-filter', container);
  const applyBudgetFilter = () => {
    const text = (budgetSearch ? budgetSearch.value : '').toLowerCase();
    const status = budgetStatus ? budgetStatus.value : 'Todos';
    $$('tbody tr', container).forEach((row) => {
      if (!row.dataset.search) return;
      const matchText = row.dataset.search.includes(text);
      const matchStatus = status === 'Todos' || row.dataset.status === status;
      row.style.display = matchText && matchStatus ? '' : 'none';
    });
  };
  if (budgetSearch) budgetSearch.addEventListener('input', applyBudgetFilter);
  if (budgetStatus) budgetStatus.addEventListener('change', applyBudgetFilter);

  // Cambio rapido de estado del proyecto desde la propia fila.
  $$('[data-budget-status-select]', container).forEach((select) => {
    select.addEventListener('change', () => changeBudgetStatus(select.dataset.id, select.value));
  });
}

function handleAction(action, data = {}) {
  if (action === 'close-modal') return closeModal();
  if (action === 'new-resource') return Auth.can('catalog:write') ? openResourceModal(data.kind) : deny();
  if (action === 'edit-resource') {
    if (Auth.can('catalog:write')) return openResourceModal(data.kind, data.id);
    return Auth.can('catalog:price:write') ? openPriceModal(data.kind, data.id) : deny();
  }
  if (action === 'toggle-resource') {
    if (!Auth.can('catalog:write')) return deny();
    const item = collection(data.kind).find((resource) => resource.id === data.id);
    if (!item) return;
    item.status = item.status === 'Inactivo' ? 'Activo' : 'Inactivo'; saveDb(); renderView(); return toast(item.status === 'Activo' ? 'Registro activado.' : 'Registro inactivado.');
  }
  if (action === 'new-activity') return Auth.can('apu:write') ? openActivityModal(data.kind) : deny();
  if (action === 'new-from-template') return Auth.can('apu:write') ? openActivityModal(data.kind, null, data.template) : deny();
  if (action === 'edit-activity') return Auth.can('apu:write') ? openActivityModal(data.kind, data.id) : deny();
  if (action === 'new-budget') return Auth.can('budgets:create') ? openBudgetModal() : deny();
  if (action === 'edit-budget') {
    const target = state.db.budgets.find((item) => item.id === data.id);
    return target && canEditBudget(target) ? openBudgetModal(data.id) : deny();
  }
  if (action === 'delete-budget') return deleteBudget(data.id);
  if (action === 'budget-history') { state.historyBudgetId = data.id; return setView('history'); }
  if (action === 'use-budget-template') return Auth.can('budgets:create') ? openBudgetModal(null, data.id) : deny();
  if (action === 'add-budget-template') return openAddTemplateModal();
  if (action === 'mark-budget-template') return setBudgetTemplate(data.id, true);
  if (action === 'remove-budget-template') return setBudgetTemplate(data.id, false);
  if (action.endsWith('-user')) return handleUserAction(action, data);
  if (action === 'export-budget-excel') return exportBudgetToExcel(data.id);
  if (action === 'export-catalogs-excel') return exportCatalogsToExcel();
  if (action === 'export-data') return exportData();
  if (action === 'import-data') return importData();
  if (action === 'import-catalog-excel') return CatalogImport.importCatalogExcel(data.kind || null);
  if (action === 'download-catalog-template') return CatalogImport.downloadCatalogTemplate(data.kind || null);
  if (action === 'report-budget') { setView('budgets'); return toast('Selecciona un presupuesto para revisar su detalle.'); }
}

$$('.nav-item').forEach((button) => button.addEventListener('click', () => setView(button.dataset.view)));
$$('[data-view]').filter((button) => !button.classList.contains('nav-item')).forEach((button) => button.addEventListener('click', () => setView(button.dataset.view)));
$('#top-actions')?.addEventListener('click', () => {});
$('#modal-root').addEventListener('click', (event) => {
  const target = event.target.closest('[data-action]');
  if (!target) return;
  handleAction(target.dataset.action, target.dataset);
});
$('#install-button').addEventListener('click', async () => {
  if (!state.installPrompt) return toast('La instalacion se habilita desde el navegador cuando la app esta servida en localhost.', 'warn');
  state.installPrompt.prompt();
  await state.installPrompt.userChoice;
  state.installPrompt = null;
  $('#install-button').hidden = true;
});
window.addEventListener('beforeinstallprompt', (event) => { event.preventDefault(); state.installPrompt = event; $('#install-button').hidden = false; });
window.addEventListener('appinstalled', () => { toast('Aplicacion instalada.'); $('#install-button').hidden = true; });
if ('serviceWorker' in navigator) window.addEventListener('load', () => navigator.serviceWorker.register('service-worker.js').catch(() => {}));

function initials(name) {
  return (name || '?').split(/\s+/).filter(Boolean).slice(0, 2).map((part) => part[0].toUpperCase()).join('') || '?';
}

// Datos del usuario en la barra superior y opciones del menú según sus permisos.
function applySession() {
  const user = Auth.user;
  $('#user-avatar').textContent = initials(user.name);
  $('#user-name').textContent = user.name;
  $('#user-role').textContent = user.roleName;
  $('#user-chip').title = user.email;
  $$('[data-perm]').forEach((element) => {
    element.hidden = !Auth.canAny(...element.dataset.perm.split(' '));
  });
  // un grupo de menú sin opciones visibles se oculta completo
  $$('.nav-group').forEach((group) => {
    if (group.dataset.perm) return;
    group.hidden = !$$('.nav-item', group).some((button) => !button.hidden);
  });
}

function openPasswordModal() {
  const body = `<form><div class="form-grid"><div class="field-group full">${fieldHtml('Contraseña actual', 'currentPassword', '', 'password', true, 'autocomplete="current-password"')}</div>${fieldHtml('Contraseña nueva', 'newPassword', '', 'password', true, 'autocomplete="new-password" minlength="10"')}${fieldHtml('Repite la contraseña nueva', 'repeatPassword', '', 'password', true, 'autocomplete="new-password" minlength="10"')}</div><p class="muted small">Mínimo 10 caracteres. Al cambiarla se cierran tus otras sesiones abiertas.</p><div class="form-footer"><button type="button" class="btn" data-action="close-modal">Cancelar</button><button type="submit" class="btn btn-primary">Cambiar contraseña</button></div></form>`;
  openModal('Cambiar contraseña', body, async (formData) => {
    if (formData.get('newPassword') !== formData.get('repeatPassword')) return toast('Las contraseñas nuevas no coinciden.', 'warn');
    try {
      await Auth.json('/api/auth/change-password', { method: 'POST', body: JSON.stringify({ currentPassword: formData.get('currentPassword'), newPassword: formData.get('newPassword') }) });
      closeModal();
      toast('Contraseña actualizada.');
    } catch (error) {
      toast(error.message, 'warn');
    }
  });
}

$('#logout-button').addEventListener('click', () => Auth.logout());
$('#password-button').addEventListener('click', openPasswordModal);

async function boot() {
  try {
    await Auth.load();
  } catch (error) {
    return; // sin sesión: Auth ya redirigió a la pantalla de login
  }
  applySession();
  try {
    const remote = await Auth.json(`/api/state?ts=${Date.now()}`, { cache: 'no-store' });
    const remoteEmpty = ['materials', 'labor', 'equipment', 'transport', 'lines', 'substations', 'budgets'].every((key) => !remote[key].length);
    if (remoteEmpty && canImport()) {
      // Primera ejecución del administrador: carga el respaldo local anterior o los datos de ejemplo.
      let migration = null;
      try {
        const saved = localStorage.getItem(STORAGE_KEY);
        migration = saved ? normalizeDb(JSON.parse(saved)) : null;
      } catch (error) {
        migration = null;
      }
      state.baseline = normalizeDb(remote);
      state.db = migration || normalizeDb(structuredClone(seedData));
      await saveDb();
      localStorage.removeItem(STORAGE_KEY);
    } else {
      state.db = normalizeDb(remote);
      state.baseline = structuredClone(state.db);
    }
  } catch (error) {
    console.error(error);
    toast('No se pudo conectar con la base de datos SQLite.', 'warn');
  }
  const start = firstAllowedView();
  if (start) setView(start); else renderView();
}

boot();
