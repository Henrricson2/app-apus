import { collection, resourceById, activityById, activityCost, resourceValue } from '../core/storage.js';

export function budgetCost(budget) {
  const direct = (budget.lines || []).reduce((total, line) => {
    const activity = activityById(line.kind, line.activityId);
    return total + activityCost(line.kind, activity) * Number(line.qty || 0);
  }, 0);

  const admin = direct * (Number(budget.admin) || 0) / 100;
  const contingency = direct * (Number(budget.contingency) || 0) / 100;
  const profit = direct * (Number(budget.profit) || 0) / 100;
  const subtotal = direct + admin + contingency + profit;
  const tax = profit * (Number(budget.tax) || 0) / 100;

  return {
    direct,
    admin,
    contingency,
    profit,
    subtotal,
    tax,
    total: subtotal + tax
  };
}

export function resolveResourceValue(type, resource) {
  return resourceValue(type, resource);
}

export function getResourceCollections() {
  return {
    materials: collection('materials'),
    labor: collection('labor'),
    equipment: collection('equipment'),
    transport: collection('transport')
  };
}
