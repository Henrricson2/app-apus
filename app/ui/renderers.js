import { state, collection, activityCollection, activityCost } from '../core/storage.js';
import { resourceConfig, viewLabels } from '../core/constants.js';
import { budgetCost } from '../domain/budget-domain.js';
import { money, number, esc, statusBadge } from '../core/formatters.js';

export function renderPageHead(title, description, actions = '') {
  return `<div class="page-head"><div><h1>${title}</h1><p>${description}</p></div><div class="actions">${actions}</div></div>`;
}

export function renderDashboard() {
  const activeBudgets = state.db.budgets.filter((budget) => !['Cerrado', 'Anulado'].includes(budget.status)).length;
  const activeActivities = state.db.substations.filter((item) => item.status === 'Aprobado').length + state.db.lines.filter((item) => item.status === 'Aprobado').length;
  const resources = Object.keys(resourceConfig).reduce((total, key) => total + collection(key).length, 0);
  const reviewPrices = Object.keys(resourceConfig).reduce((total, key) => total + collection(key).filter((item) => item.status === 'Revisar precio').length, 0);
  const recent = state.db.budgets.slice(-4).reverse();

  return `${renderPageHead('Resumen del sistema', 'Control central de precios, APUs y presupuestos electricos.', '<button class="btn" data-view="materials">Consultar catalogos</button><button class="btn btn-primary" data-action="new-budget">+ Nuevo presupuesto</button>')}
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

function catalogHeaders(kind) {
  if (kind === 'materials') return '<th>Codigo</th><th>Material</th><th>Categoria</th><th>Especificacion</th><th>Unidad</th><th>Precio vigente</th><th>Estado</th><th></th>';
  if (kind === 'labor') return '<th>Codigo</th><th>Cargo / cuadrilla</th><th>Categoria</th><th>Jornal</th><th>Tarifa</th><th>Estado</th><th></th>';
  if (kind === 'equipment') return '<th>Codigo</th><th>Equipo</th><th>Categoria</th><th>Capacidad</th><th>Modalidad</th><th>Tarifa</th><th>Estado</th><th></th>';
  return '<th>Codigo</th><th>Servicio</th><th>Categoria</th><th>Capacidad</th><th>Ruta</th><th>Tarifa</th><th>Estado</th><th></th>';
}

function catalogRow(kind, item, priceField) {
  const edit = `<button class="table-action" data-action="edit-resource" data-kind="${kind}" data-id="${item.id}">Editar</button>`;
  const toggle = `<button class="table-action" data-action="toggle-resource" data-kind="${kind}" data-id="${item.id}">${item.status === 'Inactivo' ? 'Activar' : 'Inactivar'}</button>`;
  if (kind === 'materials') return `<tr><td>${esc(item.code)}</td><td><strong>${esc(item.name)}</strong><br><span class="muted small">${esc(item.brand || '')}</span></td><td>${esc(item.category)}</td><td>${esc(item.spec)}</td><td>${esc(item.unit)}</td><td>${money(item[priceField])}</td><td>${statusBadge(item.status)}</td><td>${edit} ${toggle}</td></tr>`;
  if (kind === 'labor') return `<tr><td>${esc(item.code)}</td><td><strong>${esc(item.name)}</strong></td><td>${esc(item.category)}</td><td>${esc(item.unit)}</td><td>${money(item[priceField])}</td><td>${statusBadge(item.status)}</td><td>${edit} ${toggle}</td></tr>`;
  if (kind === 'equipment') return `<tr><td>${esc(item.code)}</td><td><strong>${esc(item.name)}</strong></td><td>${esc(item.category)}</td><td>${esc(item.capacity)}</td><td>${esc(item.mode)}</td><td>${money(item[priceField])}</td><td>${statusBadge(item.status)}</td><td>${edit} ${toggle}</td></tr>`;
  return `<tr><td>${esc(item.code)}</td><td><strong>${esc(item.name)}</strong></td><td>${esc(item.category)}</td><td>${esc(item.capacity)}</td><td>${esc(item.route)}</td><td>${money(item[priceField])}</td><td>${statusBadge(item.status)}</td><td>${edit} ${toggle}</td></tr>`;
}

export function renderCatalog(kind, filter = '', status = 'Todos') {
  const config = resourceConfig[kind];
  const term = filter.toLowerCase();
  const items = collection(kind).filter((item) => {
    const matchText = config.search.some((field) => String(item[field] || '').toLowerCase().includes(term));
    const matchStatus = status === 'Todos' || (item.status || '') === status;
    return matchText && matchStatus;
  });
  const priceField = kind === 'materials' ? 'price' : 'rate';
  const statusOptions = ['Todos', 'Activo', 'Revisar precio', 'Inactivo'].map((option) => `<option ${option === status ? 'selected' : ''}>${option}</option>`).join('');
  return `${renderPageHead(config.title, `Catalogo unico de ${config.title.toLowerCase()} con control de duplicados e historial.`, `<button class="btn" data-action="export-catalogs-excel">Exportar a Excel</button><button class="btn" data-action="export-data">Respaldo JSON</button><button class="btn btn-primary" data-action="new-resource" data-kind="${kind}">+ Nuevo registro</button>`) }
    <section class="card"><div class="toolbar"><div class="search-box field-group"><label class="field-label" for="catalog-search">Buscar en ${config.title.toLowerCase()}</label><input class="input" id="catalog-search" data-catalog-search="${kind}" type="search" value="${esc(filter)}" placeholder="Codigo, nombre o especificacion"></div><div class="inline"><div class="field-group"><label class="field-label" for="catalog-status">Estado</label><select class="select" id="catalog-status" data-catalog-status="${kind}">${statusOptions}</select></div><button class="btn" data-action="import-data">Importar JSON</button></div></div>
    <div class="table-wrap"><table><thead><tr>${catalogHeaders(kind)}</tr></thead><tbody>${items.length ? items.map((item) => catalogRow(kind, item, priceField)).join('') : `<tr><td colspan="8"><div class="empty">No hay registros para esta busqueda.</div></td></tr>`}</tbody></table></div></section>`;
}

export function renderActivities(kind, filter = '', status = 'Todos') {
  const isLines = kind === 'lines';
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

  return `${renderPageHead(title, description, `<button class="btn" data-action="export-data">Exportar datos</button><button class="btn btn-primary" data-action="new-activity" data-kind="${kind}">+ Nueva actividad</button>`) }
    <div class="grid grid-3">${templates.map((template) => `<div class="card ${template[3]}"><div class="template-head"><h3>${template[0]}</h3><span class="badge">${template[1]}</span></div><p>${template[2]}</p><button class="btn btn-soft" data-action="new-from-template" data-kind="${kind}" data-template="${template[0]}">Usar plantilla →</button></div>`).join('')}</div>
    <section class="card" style="margin-top:18px"><div class="toolbar"><div><div class="section-head" style="margin-bottom:4px"><h2>${isLines ? 'APUs de lineas almacenadas' : 'APUs de subestaciones aprobados'}</h2><span class="badge badge-green">${list.length} registros</span></div><span class="muted small">Todos los recursos se seleccionan desde los catalogos unicos.</span></div><div class="inline"><div class="field-group"><label class="field-label" for="activity-status">Estado</label><select class="select" id="activity-status" data-activity-status="${kind}">${statusOptions}</select></div><div class="search-box field-group"><label class="field-label" for="activity-search">Buscar actividad</label><input class="input" id="activity-search" data-activity-search="${kind}" type="search" value="${esc(filter)}" placeholder="Codigo, nombre, familia"></div></div></div><div class="table-wrap"><table><thead><tr><th>Codigo</th><th>Actividad</th><th>Familia</th><th>Unidad</th><th>Recursos</th><th>Valor unitario</th><th>Estado</th><th></th></tr></thead><tbody>${list.length ? list.map((activity) => `<tr><td>${esc(activity.code)}</td><td><strong>${esc(activity.name)}</strong><br><span class="muted small">Version ${activity.version}</span></td><td>${esc(activity.family || activity.category)}</td><td>${esc(activity.unit)}</td><td>${activity.resources.length}</td><td>${money(activityCost(kind, activity))}</td><td>${statusBadge(activity.status)}</td><td><button class="table-action" data-action="edit-activity" data-kind="${kind}" data-id="${activity.id}">Abrir</button></td></tr>`).join('') : `<tr><td colspan="8"><div class="empty">No hay actividades para esta busqueda.</div></td></tr>`}</tbody></table></div></section>`;
}

export function renderBudgets() {
  return `${renderPageHead('Presupuestos', 'De la estimacion preliminar al presupuesto aprobado.', '<button class="btn" data-action="export-data">Exportar datos</button><button class="btn btn-primary" data-action="new-budget">+ Nuevo presupuesto</button>')}
    <section class="card"><div class="toolbar"><div><h2 style="margin:0;color:var(--navy);font-size:16px">Proyectos registrados</h2><span class="muted small">Los presupuestos aprobados conservan sus precios historicos.</span></div><div class="inline"><div class="field-group"><label class="field-label" for="budget-status-filter">Estado</label><select class="select" id="budget-status-filter"><option>Todos</option>${['Borrador', 'Preliminar', 'En revision', 'Aprobado', 'Enviado', 'Cerrado', 'Anulado'].map((s) => `<option>${s}</option>`).join('')}</select></div><div class="search-box field-group"><label class="field-label" for="budget-search">Buscar</label><input class="input" id="budget-search" type="search" placeholder="Proyecto, codigo o ubicacion"></div></div></div><div class="table-wrap"><table><thead><tr><th>Codigo</th><th>Proyecto</th><th>Tipo</th><th>Ubicacion</th><th>Fecha</th><th>Estado</th><th class="text-right">Total</th><th></th></tr></thead><tbody>${state.db.budgets.map((budget) => { const costs = budgetCost(budget); const search = esc(`${budget.code} ${budget.name} ${budget.type} ${budget.location}`.toLowerCase()); return `<tr data-status="${esc(budget.status)}" data-search="${search}"><td>${esc(budget.code)}</td><td><strong>${esc(budget.name)}</strong></td><td>${esc(budget.type)}</td><td>${esc(budget.location)}</td><td>${esc(budget.date)}</td><td><select class="select" data-budget-status-select data-id="${budget.id}" style="padding:6px 8px;font-size:11px;min-width:130px">${['Borrador', 'Preliminar', 'En revision', 'Aprobado', 'Enviado', 'Cerrado', 'Anulado'].map((s) => `<option ${s === budget.status ? 'selected' : ''}>${s}</option>`).join('')}</select></td><td class="text-right">${money(costs.total)}</td><td><button class="table-action" data-action="edit-budget" data-id="${budget.id}">Abrir</button> <button class="table-action" data-action="export-budget-excel" data-id="${budget.id}">Excel</button></td></tr>`; }).join('')}</tbody></table></div></section>`;
}

export function renderPrices() {
  const all = Object.entries(resourceConfig).flatMap(([kind, config]) => collection(kind).map((item) => ({ ...item, kind, title: config.title })));
  const flagged = all.filter((item) => item.status === 'Revisar precio');
  return `${renderPageHead('Actualizar precios', 'Precios vigentes, fuentes, cotizaciones e historial de cambios.', '<button class="btn" data-action="export-data">Exportar respaldo</button><button class="btn btn-primary" data-action="import-data">Importar JSON</button>')}
    <div class="grid grid-3"><div class="card stat"><span class="stat-label">Recursos registrados</span><strong class="stat-value">${all.length}</strong><span class="stat-note">Materiales y servicios</span></div><div class="card stat"><span class="stat-label">Por revisar</span><strong class="stat-value">${flagged.length}</strong><span class="stat-note note-warn">Requieren cotizacion</span></div><div class="card stat"><span class="stat-label">Ultima actualizacion</span><strong class="stat-value" style="font-size:18px">${all.map((item) => item.updated).sort().pop() || '-'}</strong><span class="stat-note">Fecha mas reciente</span></div></div>
    <section class="card" style="margin-top:18px"><div class="section-head"><h2>Alertas de actualizacion</h2><span class="badge badge-orange">${flagged.length} pendientes</span></div><div class="table-wrap"><table><thead><tr><th>Catalogo</th><th>Recurso</th><th>Precio actual</th><th>Proveedor</th><th>Ultima fecha</th><th>Accion</th></tr></thead><tbody>${flagged.length ? flagged.map((item) => `<tr><td>${esc(item.title)}</td><td><strong>${esc(item.name)}</strong><br><span class="muted small">${esc(item.spec || item.capacity || '')}</span></td><td>${money(item.price ?? item.rate)}</td><td>${esc(item.supplier || item.mode || item.route || '-')}</td><td>${esc(item.updated || '-')}</td><td><button class="table-action" data-action="edit-resource" data-kind="${item.kind}" data-id="${item.id}">Actualizar</button></td></tr>`).join('') : `<tr><td colspan="6"><div class="empty">No hay precios marcados para revision.</div></td></tr>`}</tbody></table></div></section>`;
}

export function renderReports() {
  const total = state.db.budgets.reduce((sum, budget) => sum + budgetCost(budget).total, 0);
  return `${renderPageHead('Reportes', 'Informacion lista para revision, compras, cliente y aprobacion.', '<button class="btn btn-primary" data-action="export-data">Descargar respaldo JSON</button>')}
    <div class="grid grid-3"><div class="card"><h3>Presupuesto detallado</h3><p class="muted small">Capitulos, actividades, cantidades, APUs, costos directos y totales.</p><button class="btn btn-soft" data-action="report-budget">Generar vista</button></div><div class="card"><h3>Consolidado de materiales</h3><p class="muted small">Materiales unicos, cantidades, precios, proveedores y disponibilidad.</p><button class="btn btn-soft" data-view="materials">Consultar catalogo</button></div><div class="card"><h3>Historial de precios</h3><p class="muted small">Cambios por recurso, fecha, region, fuente y usuario.</p><button class="btn btn-soft" data-view="prices">Consultar historial</button></div></div>
    <section class="card" style="margin-top:18px"><div class="section-head"><h2>Resumen financiero de prueba</h2><span class="muted small">${state.db.budgets.length} presupuestos</span></div><div class="breakdown"><div class="breakdown-row"><span>Total de costos directos</span><strong>${money(state.db.budgets.reduce((sum, budget) => sum + budgetCost(budget).direct, 0))}</strong></div><div class="breakdown-row"><span>Costos indirectos y utilidad</span><strong>${money(state.db.budgets.reduce((sum, budget) => sum + budgetCost(budget).admin + budgetCost(budget).contingency + budgetCost(budget).profit, 0))}</strong></div><div class="total-row"><strong>Valor total de prueba</strong><strong>${money(total)}</strong></div></div></section>`;
}

export function renderView() {
  const container = document.getElementById('view-container');
  if (!container) return;
  const views = {
    dashboard: renderDashboard,
    budgets: renderBudgets,
    substations: () => renderActivities('substations'),
    lines: () => renderActivities('lines'),
    materials: () => renderCatalog('materials'),
    labor: () => renderCatalog('labor'),
    equipment: () => renderCatalog('equipment'),
    transport: () => renderCatalog('transport'),
    prices: renderPrices,
    reports: renderReports
  };

  container.innerHTML = (views[state.currentView] || renderDashboard)();
}

export function setView(view) {
  state.currentView = view;
  document.querySelectorAll('.nav-item').forEach((button) => button.classList.toggle('active', button.dataset.view === view));
  const crumb = document.getElementById('breadcrumb-current');
  if (crumb) crumb.textContent = viewLabels[view] || 'Resumen';
  renderView();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
