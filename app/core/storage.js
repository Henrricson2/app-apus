import { seedData } from './seed.js';
import { STORAGE_KEY, CODE_PREFIX } from './constants.js';

const PERFORMANCE_RESOURCE_TYPES = new Set(['labor', 'equipment', 'transport']);

export const state = {
  db: loadDb(),
  currentView: 'dashboard',
  installPrompt: null
};

export function loadDb() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    return normalizeDb(saved ? JSON.parse(saved) : structuredClone(seedData));
  } catch (error) {
    return normalizeDb(structuredClone(seedData));
  }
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

export function saveDb() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state.db));
}

export function collection(kind) {
  return state.db[kind] || [];
}

export function resourceById(type, id) {
  return collection(type).find((item) => item.id === id);
}

export function resourceValue(type, resource) {
  if (!resource) return 0;
  return Number(resource.price ?? resource.rate ?? 0);
}

export function activityCollection(kind) {
  return kind === 'lines' ? state.db.lines : state.db.substations;
}

export function activityById(kind, id) {
  return activityCollection(kind).find((item) => item.id === id);
}

export function activityCost(kind, activity) {
  if (!activity) return 0;
  return activity.resources.reduce((total, resource) => {
    const item = resourceById(resource.type, resource.id);
    const baseCost = resourceValue(resource.type, item) * Number(resource.qty || 0);
    const performance = Number(resource.performance);
    const usesPerformance = PERFORMANCE_RESOURCE_TYPES.has(resource.type) && performance > 0;
    return total + (usesPerformance ? baseCost / performance : baseCost);
  }, 0);
}

export function nextCode(kind) {
  const prefix = CODE_PREFIX[kind] || 'REG';
  const list = collection(kind);
  const re = new RegExp('^' + prefix + '-(?:.*-)?(\\d+)$');
  let max = 0;
  list.forEach((item) => {
    const match = re.exec(item.code || '');
    if (match) max = Math.max(max, parseInt(match[1], 10));
  });
  const codes = new Set(list.map((item) => item.code));
  let n = max + 1;
  let code = `${prefix}-${String(n).padStart(3, '0')}`;
  while (codes.has(code)) {
    n += 1;
    code = `${prefix}-${String(n).padStart(3, '0')}`;
  }
  return code;
}
