export const seedData = {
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
