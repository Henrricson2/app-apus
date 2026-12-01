/*
 * catalog-import.js — Carga y actualizacion masiva de catalogos desde Excel (.xlsx) o CSV.
 *
 * Flujo:
 *   1. "Descargar formato Excel" genera el catalogo actual con todas sus columnas.
 *   2. El usuario edita precios / agrega filas en Excel y lo guarda (.xlsx o .csv).
 *   3. "Importar Excel" lee el archivo, compara cada fila por CODIGO contra el catalogo
 *      y muestra una vista previa: nuevos, actualizados, sin cambios y errores.
 *   4. Al confirmar se envia todo en un solo guardado; el servidor vuelve a validar
 *      permisos y que el codigo no este repetido (sin distinguir mayusculas).
 *
 * Reglas:
 *   - El codigo es la llave: si existe se actualiza, si no existe se crea.
 *   - Un codigo repetido dentro del mismo archivo es un error (no se aplica ninguna de esas filas).
 *   - Las celdas vacias no borran datos: solo se cambian las columnas que traen valor.
 *   - El rol "Usuario de precios" solo puede cambiar precio/tarifa y el estado Activo / Revisar precio.
 *
 * No usa librerias externas: el .xlsx se descomprime con DecompressionStream del navegador.
 */
(function () {
  'use strict';

  const KINDS = ['materials', 'labor', 'equipment', 'transport'];
  const SHEET_NAMES = { materials: 'MATERIALES', labor: 'MANO DE OBRA', equipment: 'EQUIPOS', transport: 'TRANSPORTE' };
  const STATUSES = ['Activo', 'Revisar precio', 'Inactivo'];
  const PRICE_ROLE_STATUSES = ['Activo', 'Revisar precio'];
  const MAX_PREVIEW_ROWS = 400;

  // Columnas del formato por catalogo: [campo logico, encabezado].
  const TEMPLATE_COLUMNS = {
    materials: [['code', 'Codigo'], ['name', 'Nombre'], ['category', 'Categoria'], ['unit', 'Unidad'], ['spec', 'Especificacion'], ['brand', 'Marca'], ['price', 'Precio'], ['supplier', 'Proveedor'], ['region', 'Region'], ['status', 'Estado']],
    labor: [['code', 'Codigo'], ['name', 'Nombre'], ['category', 'Categoria'], ['price', 'Tarifa'], ['status', 'Estado']],
    equipment: [['code', 'Codigo'], ['name', 'Nombre'], ['category', 'Categoria'], ['unit', 'Unidad'], ['price', 'Tarifa'], ['capacity', 'Capacidad'], ['mode', 'Modalidad'], ['status', 'Estado']],
    transport: [['code', 'Codigo'], ['name', 'Nombre'], ['category', 'Categoria'], ['price', 'Tarifa'], ['capacity', 'Capacidad'], ['route', 'Ruta'], ['status', 'Estado']]
  };
  const ALLOWED_FIELDS = {
    materials: ['name', 'category', 'unit', 'spec', 'brand', 'price', 'supplier', 'region', 'status'],
    labor: ['name', 'category', 'price', 'status'],
    equipment: ['name', 'category', 'unit', 'price', 'capacity', 'mode', 'status'],
    transport: ['name', 'category', 'price', 'capacity', 'route', 'status']
  };
  const FIELD_LABELS = { code: 'codigo', name: 'nombre', category: 'categoria', unit: 'unidad', spec: 'especificacion', brand: 'marca', price: 'precio', supplier: 'proveedor', region: 'region', capacity: 'capacidad', route: 'ruta', mode: 'modalidad', status: 'estado' };

  // Encabezados aceptados (ya normalizados: minusculas, sin tildes ni signos).
  const HEADER_ALIASES = {
    code: ['codigo', 'cod', 'code', 'codigo material', 'codigo recurso', 'codigo item', 'id material'],
    name: ['nombre', 'descripcion', 'material', 'nombre material', 'descripcion material', 'recurso', 'servicio', 'equipo', 'cargo', 'cargo cuadrilla', 'nombre del material'],
    category: ['categoria', 'grupo', 'tipo', 'clase'],
    unit: ['unidad', 'und', 'un', 'unidad de medida', 'um', 'u m'],
    spec: ['especificacion', 'especificacion tecnica', 'especificaciones', 'especificaciones tecnicas'],
    brand: ['marca', 'marca referencia', 'referencia', 'marca o referencia'],
    price: ['precio', 'precio vigente', 'precio unitario', 'precio unit', 'valor', 'valor unitario', 'vr unitario', 'costo', 'costo unitario', 'tarifa', 'tarifa costo', 'precio nuevo', 'nuevo precio'],
    supplier: ['proveedor', 'proveedores'],
    region: ['region', 'ciudad'],
    capacity: ['capacidad'],
    route: ['ruta', 'ruta zona', 'zona'],
    mode: ['modalidad'],
    status: ['estado']
  };

  const norm = (value) => String(value ?? '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const codeKey = (code) => String(code ?? '').trim().toLowerCase();
  const cellText = (value) => (value === null || value === undefined ? '' : String(value).trim());
  const priceField = (kind) => (kind === 'materials' ? 'price' : 'rate');
  const canWriteCatalog = () => Auth.can('catalog:write');
  const canBulk = () => Auth.can('catalog:write') || Auth.can('catalog:price:write');

  function fieldForHeader(header) {
    const h = norm(header);
    if (!h) return null;
    for (const [field, aliases] of Object.entries(HEADER_ALIASES)) if (aliases.includes(h)) return field;
    if (/^(precio|valor|tarifa|costo)\b/.test(h)) return 'price';
    if (/^codigo\b/.test(h)) return 'code';
    return null;
  }

  function kindForSheet(name) {
    const n = norm(name);
    if (n.startsWith('material')) return 'materials';
    if (n.startsWith('mano de obra') || n === 'mo') return 'labor';
    if (n.startsWith('equipo')) return 'equipment';
    if (n.startsWith('transporte')) return 'transport';
    return null;
  }

  // ---------------------------------------------------------------------------
  // Lectura de .xlsx (ZIP + XML) sin dependencias
  // ---------------------------------------------------------------------------

  async function inflateRaw(bytes) {
    if (typeof DecompressionStream === 'undefined') throw new Error('Este navegador no puede leer .xlsx. Actualiza el navegador o guarda el archivo como CSV.');
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate-raw'));
    return new Uint8Array(await new Response(stream).arrayBuffer());
  }

  async function unzip(buffer) {
    const bytes = new Uint8Array(buffer);
    const view = new DataView(buffer);
    let eocd = -1;
    for (let i = bytes.length - 22; i >= Math.max(0, bytes.length - 65557); i--) {
      if (view.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
    }
    if (eocd < 0) throw new Error('El archivo no es un Excel .xlsx valido. Si es .xls (Excel 97-2003), abrelo en Excel y guardalo como .xlsx.');
    const count = view.getUint16(eocd + 10, true);
    let offset = view.getUint32(eocd + 16, true);
    const decoder = new TextDecoder();
    const entries = {};
    for (let i = 0; i < count; i++) {
      if (view.getUint32(offset, true) !== 0x02014b50) break;
      const method = view.getUint16(offset + 10, true);
      const compressedSize = view.getUint32(offset + 20, true);
      const nameLength = view.getUint16(offset + 28, true);
      const extraLength = view.getUint16(offset + 30, true);
      const commentLength = view.getUint16(offset + 32, true);
      const localOffset = view.getUint32(offset + 42, true);
      const name = decoder.decode(bytes.subarray(offset + 46, offset + 46 + nameLength));
      entries[name] = { method, compressedSize, localOffset };
      offset += 46 + nameLength + extraLength + commentLength;
    }
    return {
      has: (name) => Boolean(entries[name]),
      async text(name) {
        const entry = entries[name];
        if (!entry) return null;
        const local = entry.localOffset;
        const start = local + 30 + view.getUint16(local + 26, true) + view.getUint16(local + 28, true);
        const data = bytes.subarray(start, start + entry.compressedSize);
        const raw = entry.method === 0 ? data : await inflateRaw(data);
        return decoder.decode(raw);
      }
    };
  }

  const parseXml = (text) => new DOMParser().parseFromString(text, 'application/xml');
  const byTag = (node, tag) => [...node.getElementsByTagNameNS('*', tag)];

  function colIndex(ref) {
    const letters = /^[A-Z]+/.exec(ref || '');
    if (!letters) return -1;
    let n = 0;
    for (const ch of letters[0]) n = n * 26 + (ch.charCodeAt(0) - 64);
    return n - 1;
  }

  function sharedStringText(si) {
    // Concatena los <t> del texto, omitiendo la guia fonetica (<rPh>).
    return byTag(si, 't').filter((t) => !t.parentNode || t.parentNode.localName !== 'rPh').map((t) => t.textContent).join('');
  }

  async function readXlsx(buffer) {
    const zip = await unzip(buffer);
    const workbookXml = await zip.text('xl/workbook.xml');
    if (!workbookXml) throw new Error('El archivo no contiene un libro de Excel.');
    const relsXml = await zip.text('xl/_rels/workbook.xml.rels');
    const rels = {};
    if (relsXml) byTag(parseXml(relsXml), 'Relationship').forEach((rel) => { rels[rel.getAttribute('Id')] = rel.getAttribute('Target'); });
    const sstXml = await zip.text('xl/sharedStrings.xml');
    const shared = sstXml ? byTag(parseXml(sstXml), 'si').map(sharedStringText) : [];

    const sheets = [];
    const sheetNodes = byTag(parseXml(workbookXml), 'sheet');
    for (let index = 0; index < sheetNodes.length; index++) {
      const node = sheetNodes[index];
      const rid = node.getAttribute('r:id') || node.getAttributeNS('http://schemas.openxmlformats.org/officeDocument/2006/relationships', 'id');
      let target = rels[rid] || `worksheets/sheet${index + 1}.xml`;
      target = target.startsWith('/') ? target.slice(1) : `xl/${target.replace(/^\.\//, '')}`;
      const xml = await zip.text(target);
      if (!xml) continue;
      const rows = [];
      byTag(parseXml(xml), 'row').forEach((rowNode, i) => {
        const r = Number(rowNode.getAttribute('r')) || i + 1;
        const values = [];
        byTag(rowNode, 'c').forEach((c, j) => {
          const ref = c.getAttribute('r');
          const col = ref ? colIndex(ref) : j;
          const type = c.getAttribute('t');
          const v = byTag(c, 'v')[0];
          let value = v ? v.textContent : '';
          if (type === 's') value = shared[Number(value)] ?? '';
          else if (type === 'inlineStr') value = byTag(c, 't').map((t) => t.textContent).join('');
          else if (type === 'b') value = value === '1';
          else if (type === 'e') value = '';
          else if ((type === 'n' || !type) && value !== '') value = Number(value);
          values[col] = value;
        });
        rows[r - 1] = values;
      });
      sheets.push({ name: node.getAttribute('name') || `Hoja ${index + 1}`, rows: Array.from(rows, (row) => row || []) });
    }
    return sheets;
  }

  // ---------------------------------------------------------------------------
  // Lectura de CSV (Excel en espanol suele usar ";" y codificacion Windows-1252)
  // ---------------------------------------------------------------------------

  function decodeText(buffer) {
    const utf8 = new TextDecoder('utf-8').decode(buffer);
    if (!utf8.includes('�')) return utf8.replace(/^﻿/, '');
    try { return new TextDecoder('windows-1252').decode(buffer); } catch (error) { return utf8; }
  }

  function readCsv(buffer) {
    const text = decodeText(buffer);
    const firstLine = text.split(/\r?\n/, 1)[0] || '';
    const delimiter = [';', '\t', ','].map((d) => [d, firstLine.split(d).length]).sort((a, b) => b[1] - a[1])[0][0];
    const rows = [];
    let row = [], field = '', quoted = false;
    for (let i = 0; i < text.length; i++) {
      const ch = text[i];
      if (quoted) {
        if (ch === '"' && text[i + 1] === '"') { field += '"'; i++; }
        else if (ch === '"') quoted = false;
        else field += ch;
      } else if (ch === '"') quoted = true;
      else if (ch === delimiter) { row.push(field); field = ''; }
      else if (ch === '\n' || ch === '\r') {
        if (ch === '\r' && text[i + 1] === '\n') i++;
        row.push(field); rows.push(row); row = []; field = '';
      } else field += ch;
    }
    if (field !== '' || row.length) { row.push(field); rows.push(row); }
    return [{ name: 'CSV', rows }];
  }

  async function readSpreadsheet(file) {
    const buffer = await file.arrayBuffer();
    const name = (file.name || '').toLowerCase();
    if (name.endsWith('.csv') || name.endsWith('.txt')) return readCsv(buffer);
    if (name.endsWith('.xls')) throw new Error('El formato .xls (Excel 97-2003) no es compatible. Abrelo en Excel y usa "Guardar como" .xlsx.');
    return readXlsx(buffer);
  }

  // ---------------------------------------------------------------------------
  // Interpretacion de valores
  // ---------------------------------------------------------------------------

  // Acepta 1240000 | "1.240.000" | "$ 1.240.000,50" | "1,240,000.50" | "18450,5".
  function parsePrice(value) {
    if (typeof value === 'number') return Number.isFinite(value) ? value : NaN;
    let s = String(value ?? '').replace(/[\s$ ]|COP/gi, '');
    if (!s) return NaN;
    const lastDot = s.lastIndexOf('.'), lastComma = s.lastIndexOf(',');
    if (lastDot >= 0 && lastComma >= 0) {
      s = lastComma > lastDot ? s.replace(/\./g, '').replace(',', '.') : s.replace(/,/g, '');
    } else if (lastComma >= 0) {
      s = /^\d{1,3}(,\d{3})+$/.test(s) ? s.replace(/,/g, '') : s.replace(',', '.');
    } else if (lastDot >= 0 && /^\d{1,3}(\.\d{3})+$/.test(s)) {
      s = s.replace(/\./g, '');
    }
    return /^-?\d+(\.\d+)?$/.test(s) ? Number(s) : NaN;
  }

  function parseStatus(value) {
    const n = norm(value);
    return STATUSES.find((status) => norm(status) === n) || null;
  }

  function findHeader(rows) {
    for (let r = 0; r < Math.min(rows.length, 15); r++) {
      const mapping = {};
      (rows[r] || []).forEach((header, c) => {
        const field = fieldForHeader(header);
        if (field && mapping[field] === undefined) mapping[field] = c;
      });
      if (mapping.code !== undefined) return { row: r, mapping };
    }
    return null;
  }

  // ---------------------------------------------------------------------------
  // Plan de importacion
  // ---------------------------------------------------------------------------

  function selectSheets(sheets, scopeKind) {
    const withHeader = sheets.map((sheet) => ({ ...sheet, header: findHeader(sheet.rows), kind: kindForSheet(sheet.name) })).filter((sheet) => sheet.header);
    if (!scopeKind) return withHeader;
    const chosen = withHeader.find((sheet) => sheet.kind === scopeKind) || withHeader.find((sheet) => !sheet.kind) || withHeader[0];
    return chosen ? [{ ...chosen, kind: scopeKind }] : [];
  }

  function findAnyKind(code) {
    const key = codeKey(code);
    return KINDS.find((kind) => collection(kind).some((item) => codeKey(item.code) === key)) || null;
  }

  function buildPlan(sheets, scopeKind) {
    const selected = selectSheets(sheets, scopeKind);
    if (!selected.length) throw new Error('No se encontro una fila de encabezados con la columna "Codigo". Descarga el formato Excel para ver las columnas esperadas.');
    const writer = canWriteCatalog();
    const rows = [];

    selected.forEach((sheet) => {
      const { mapping, row: headerRow } = sheet.header;
      for (let r = headerRow + 1; r < sheet.rows.length; r++) {
        const cells = sheet.rows[r] || [];
        const values = {};
        Object.entries(mapping).forEach(([field, c]) => { values[field] = cells[c]; });
        const hasData = Object.values(values).some((value) => cellText(value) !== '');
        if (!hasData) continue;
        const code = cellText(values.code);
        const entry = { sheet: sheet.name, rowNum: r + 1, code, name: cellText(values.name), kind: sheet.kind, values, action: 'error', changes: {}, notes: [] };
        rows.push(entry);
        if (!code) { entry.notes.push('La fila no tiene codigo.'); continue; }
        if (!entry.kind) entry.kind = findAnyKind(code);
        if (!entry.kind) entry.notes.push('El codigo no existe en ningun catalogo. Para crear registros nuevos importa desde la pantalla del catalogo.');
      }
    });

    // Codigos repetidos dentro del archivo: ninguna de esas filas se aplica.
    const seen = {};
    rows.filter((entry) => entry.code && entry.kind).forEach((entry) => {
      const key = `${entry.kind}|${codeKey(entry.code)}`;
      (seen[key] = seen[key] || []).push(entry);
    });
    Object.values(seen).filter((group) => group.length > 1).forEach((group) => {
      group.forEach((entry) => entry.notes.push(`Codigo repetido en el archivo (filas ${group.map((e) => e.rowNum).join(', ')}).`));
    });

    rows.forEach((entry) => {
      if (entry.notes.length) return;
      const kind = entry.kind;
      const existing = collection(kind).find((item) => codeKey(item.code) === codeKey(entry.code));
      const allowed = ALLOWED_FIELDS[kind];
      const incoming = {};
      const warnings = [];
      for (const field of allowed) {
        const raw = entry.values[field];
        if (raw === undefined || cellText(raw) === '') continue;
        if (field === 'price') {
          const price = parsePrice(raw);
          if (!Number.isFinite(price) || price < 0) { entry.notes.push(`Precio no valido: "${cellText(raw)}".`); return; }
          incoming[priceField(kind)] = Math.round(price * 100) / 100;
        } else if (field === 'status') {
          const status = parseStatus(raw);
          if (status) incoming.status = status; else warnings.push(`Estado "${cellText(raw)}" no reconocido (se ignora).`);
        } else {
          incoming[field] = cellText(raw);
        }
      }

      if (!existing) {
        if (!writer) { entry.notes.push('El codigo no existe y tu rol solo permite actualizar precios.'); return; }
        if (!incoming.name) { entry.notes.push('Para crear un registro nuevo se necesita el nombre.'); return; }
        const units = resourceConfig[kind].units;
        const unit = incoming.unit ? (units.find((u) => u.toLowerCase() === incoming.unit.toLowerCase()) || incoming.unit) : units[0];
        entry.action = 'create';
        entry.changes = { category: 'General', status: 'Activo', [priceField(kind)]: 0, ...incoming, unit: kind === 'labor' ? 'jornal' : kind === 'transport' ? 'viaje' : unit };
        if (incoming[priceField(kind)] === undefined) warnings.push('Sin precio: se crea con precio 0.');
        entry.notes.push(...warnings);
        return;
      }

      entry.item = existing;
      entry.name = entry.name || existing.name;
      const changes = {};
      const ignored = [];
      Object.entries(incoming).forEach(([field, value]) => {
        const current = existing[field];
        const same = typeof value === 'number' ? Number(current) === value : cellText(current) === value;
        if (same) return;
        if (!writer) {
          const priceOk = field === priceField(kind);
          const statusOk = field === 'status' && PRICE_ROLE_STATUSES.includes(value) && PRICE_ROLE_STATUSES.includes(existing.status);
          if (!priceOk && !statusOk) { ignored.push(FIELD_LABELS[field] || field); return; }
        }
        if (field === 'unit') {
          const units = resourceConfig[kind].units;
          value = units.find((u) => u.toLowerCase() === value.toLowerCase()) || value;
          if (value === existing.unit) return;
        }
        changes[field] = value;
      });
      if (ignored.length) warnings.push(`Tu rol solo actualiza precios: se ignoran cambios en ${ignored.join(', ')}.`);
      entry.changes = changes;
      entry.action = Object.keys(changes).length ? 'update' : 'same';
      entry.notes.push(...warnings);
    });

    return rows;
  }

  // ---------------------------------------------------------------------------
  // Interfaz: vista previa y aplicacion
  // ---------------------------------------------------------------------------

  const ACTION_LABELS = { create: ['Nuevo', 'badge-green'], update: ['Actualiza', 'badge-gold'], same: ['Sin cambios', ''], error: ['Error', 'badge-red'] };

  function describeChanges(entry) {
    if (entry.action === 'create') {
      const pf = priceField(entry.kind);
      return `Precio ${money(entry.changes[pf])} · ${esc(entry.changes.unit || '')}${entry.changes.category ? ` · ${esc(entry.changes.category)}` : ''}`;
    }
    if (entry.action !== 'update') return '';
    return Object.entries(entry.changes).map(([field, value]) => {
      const before = entry.item[field];
      const isPrice = field === 'price' || field === 'rate';
      return `${esc(FIELD_LABELS[field] || (isPrice ? 'precio' : field))}: ${isPrice ? `${money(before)} → <strong>${money(value)}</strong>` : `${esc(before ?? '—')} → <strong>${esc(value)}</strong>`}`;
    }).join('<br>');
  }

  function previewHtml(plan, fileName) {
    const count = (action) => plan.filter((entry) => entry.action === action).length;
    const creates = count('create'), updates = count('update'), same = count('same'), errors = count('error');
    const visible = plan.filter((entry) => entry.action !== 'same');
    const shown = visible.slice(0, MAX_PREVIEW_ROWS);
    const showKind = new Set(plan.map((entry) => entry.kind)).size > 1;
    const rowsHtml = shown.map((entry) => {
      const [label, badge] = ACTION_LABELS[entry.action];
      const notes = entry.notes.length ? `<div class="small" style="color:${entry.action === 'error' ? 'var(--red, #b42318)' : 'var(--muted)'}">${entry.notes.map(esc).join('<br>')}</div>` : '';
      return `<tr><td>${entry.rowNum}</td>${showKind ? `<td>${esc(entry.kind ? resourceConfig[entry.kind].title : '-')}</td>` : ''}<td>${esc(entry.code || '-')}</td><td>${esc(entry.name || '')}</td><td><span class="badge ${badge}">${label}</span></td><td class="small">${describeChanges(entry)}${notes}</td></tr>`;
    }).join('');
    const total = creates + updates;
    return `<form>
      <p class="muted small">Archivo: <strong>${esc(fileName)}</strong> · ${plan.length} filas leidas. Las celdas vacias no modifican datos.</p>
      <div class="grid grid-4" style="margin:12px 0">
        <div class="card stat"><span class="stat-label">Nuevos</span><strong class="stat-value">${creates}</strong></div>
        <div class="card stat"><span class="stat-label">Actualizados</span><strong class="stat-value">${updates}</strong></div>
        <div class="card stat"><span class="stat-label">Sin cambios</span><strong class="stat-value">${same}</strong></div>
        <div class="card stat"><span class="stat-label">Con error</span><strong class="stat-value">${errors}</strong>${errors ? '<span class="stat-note note-warn">No se aplican</span>' : ''}</div>
      </div>
      ${visible.length ? `<div class="table-wrap" style="max-height:48vh;overflow:auto"><table><thead><tr><th>Fila</th>${showKind ? '<th>Catalogo</th>' : ''}<th>Codigo</th><th>Nombre</th><th>Accion</th><th>Detalle</th></tr></thead><tbody>${rowsHtml}</tbody></table></div>` : '<div class="empty">El archivo no trae cambios frente al catalogo actual.</div>'}
      ${visible.length > shown.length ? `<p class="muted small">Se muestran ${shown.length} de ${visible.length} filas.</p>` : ''}
      <div class="form-footer"><button type="button" class="btn" data-action="close-modal">Cancelar</button><button type="submit" class="btn btn-primary" ${total ? '' : 'disabled'}>Aplicar ${total} cambio${total === 1 ? '' : 's'}</button></div>
    </form>`;
  }

  function applyPlan(plan) {
    const stamp = today();
    let created = 0, updated = 0;
    plan.forEach((entry) => {
      if (entry.action === 'update') {
        Object.assign(entry.item, entry.changes, { updated: stamp });
        updated += 1;
      } else if (entry.action === 'create') {
        const record = { id: uid(entry.kind.slice(0, 2)), code: entry.code, ...entry.changes, updated: stamp };
        state.db[entry.kind].push(entry.kind === 'labor' ? normalizeDb({ labor: [record] }).labor[0] : record);
        created += 1;
      }
    });
    closeModal();
    renderView();
    saveDb().then(() => toast(`Importacion aplicada: ${created} nuevo(s) y ${updated} actualizado(s).`)).catch(() => {});
  }

  function importCatalogExcel(scopeKind) {
    if (!canBulk()) return deny();
    const input = document.createElement('input');
    input.type = 'file';
    input.accept = '.xlsx,.csv,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet,text/csv';
    input.addEventListener('change', async () => {
      const file = input.files && input.files[0];
      if (!file) return;
      try {
        const sheets = await readSpreadsheet(file);
        const plan = buildPlan(sheets, scopeKind || null);
        if (!plan.length) return toast('El archivo no tiene filas con datos debajo de los encabezados.', 'warn');
        const title = scopeKind ? `Importar ${resourceConfig[scopeKind].title.toLowerCase()} desde Excel` : 'Actualizar precios desde Excel';
        openModal(title, previewHtml(plan, file.name), () => applyPlan(plan));
        const modal = document.querySelector('#modal-root .modal');
        if (modal) modal.style.maxWidth = 'min(1100px, 96vw)';
      } catch (error) {
        console.error(error);
        toast(error.message || 'No se pudo leer el archivo.', 'warn');
      }
    });
    input.click();
  }

  // Descarga del catalogo (boton "Descargar Excel"): una fila por registro con todas las columnas,
// ordenado por codigo. Es el mismo formato que acepta "Importar Excel", asi que sirve para revisar y actualizar.
  function downloadCatalogTemplate(scopeKind) {
    if (typeof XLSX === 'undefined') return toast('El generador de Excel no cargo. Recarga la pagina.', 'warn');
    const kinds = scopeKind ? [scopeKind] : KINDS;
    try {
      const wb = XLSX.utils.book_new();
      kinds.forEach((kind) => {
        const columns = TEMPLATE_COLUMNS[kind];
        const header = columns.map(([, label]) => ({ v: label, s: XLS_STYLE.header }));
        const items = [...collection(kind)].sort((a, b) => String(a.code || '').localeCompare(String(b.code || '')));
        const rows = items.map((item) => columns.map(([field]) => {
          if (field === 'price') return { v: Number(item[priceField(kind)] || 0), s: XLS_STYLE.input, z: XLS_MONEY };
          return { v: item[field] ?? '', s: XLS_STYLE.cell };
        }));
        const widths = columns.map(([field]) => ({ wch: field === 'name' || field === 'spec' ? 36 : field === 'code' ? 16 : 14 }));
        const ws = xlsSheet([header, ...rows], { cols: widths, autofilter: `A1:${XLSX.utils.encode_cell({ r: Math.max(1, items.length), c: columns.length - 1 })}`, freeze: { xSplit: 0, ySplit: 1, topLeftCell: 'A2' } });
        XLSX.utils.book_append_sheet(wb, ws, SHEET_NAMES[kind]);
      });
      const suffix = scopeKind ? norm(resourceConfig[scopeKind].title).replace(/ /g, '-') : 'precios-catalogos';
      XLSX.writeFile(wb, `${suffix}-${today()}.xlsx`);
      toast('Excel descargado. Puedes editarlo y cargarlo con "Importar Excel".');
    } catch (error) {
      console.error(error);
      toast('Ocurrio un error al generar el Excel.', 'warn');
    }
  }

  window.CatalogImport = { importCatalogExcel, downloadCatalogTemplate, canBulk, parsePrice, buildPlan, readSpreadsheet, codeKey };
})();
