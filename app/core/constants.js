export const STORAGE_KEY = 'presupuesto-henrricson-db-v1';

export const CODE_PREFIX = {
  materials: 'MAT',
  labor: 'MO',
  equipment: 'EQ',
  transport: 'TR',
  substations: 'SUB',
  lines: 'LIN'
};

export const BUDGET_STATUSES = ['Borrador', 'Preliminar', 'En revision', 'Aprobado', 'Enviado', 'Cerrado', 'Anulado'];

export const RESOURCE_TYPE_LABELS = {
  materials: 'Material',
  labor: 'Mano de obra',
  equipment: 'Equipo',
  transport: 'Transporte'
};

export const viewLabels = {
  dashboard: 'Resumen',
  budgets: 'Presupuestos',
  substations: 'Subestaciones / APUs',
  lines: 'Lineas AT / MT / BT',
  materials: 'Materiales',
  labor: 'Mano de obra',
  equipment: 'Equipos',
  transport: 'Transporte',
  prices: 'Actualizar precios',
  reports: 'Reportes'
};

export const resourceConfig = {
  materials: {
    title: 'Materiales',
    singular: 'material',
    units: ['und', 'm', 'm2', 'm3', 'kg', 'lote'],
    fields: ['code', 'name', 'category', 'unit', 'spec', 'brand', 'price', 'supplier', 'region', 'status'],
    search: ['code', 'name', 'category', 'spec', 'brand']
  },
  labor: {
    title: 'Mano de obra',
    singular: 'registro de mano de obra',
    units: ['jornal'],
    fields: ['code', 'name', 'category', 'unit', 'rate', 'status'],
    search: ['code', 'name', 'category']
  },
  equipment: {
    title: 'Equipos',
    singular: 'equipo',
    units: ['hora', 'dia'],
    fields: ['code', 'name', 'category', 'unit', 'rate', 'capacity', 'mode', 'status'],
    search: ['code', 'name', 'category', 'capacity']
  },
  transport: {
    title: 'Transporte',
    singular: 'servicio de transporte',
    units: ['viaje'],
    fields: ['code', 'name', 'category', 'unit', 'rate', 'capacity', 'route', 'status'],
    search: ['code', 'name', 'category', 'route']
  }
};
