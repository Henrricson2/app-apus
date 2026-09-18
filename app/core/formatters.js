export function money(value) {
  return new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(Number(value) || 0);
}

export function number(value) {
  return new Intl.NumberFormat('es-CO', { maximumFractionDigits: 2 }).format(Number(value) || 0);
}

export function today() {
  return new Date().toISOString().slice(0, 10);
}

export function uid(prefix) {
  return `${prefix}-${Date.now()}-${Math.random().toString(16).slice(2, 7)}`;
}

export function esc(value) {
  return String(value ?? '').replace(/[&<>'"]/g, (char) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#039;', '"': '&quot;' }[char]));
}

export function statusBadge(status) {
  const map = { Activo: 'badge-green', Aprobado: 'badge-green', 'En revision': 'badge-orange', Preliminar: 'badge-gold', Borrador: '', 'Revisar precio': 'badge-orange', Inactivo: 'badge-red', Anulado: 'badge-red' };
  return `<span class="badge ${map[status] || ''}">${esc(status)}</span>`;
}
