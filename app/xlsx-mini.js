/*
 * xlsx-mini.js — Generador de archivos .xlsx (Office Open XML) sin dependencias
 * ni CDN. Expone un objeto global `XLSX` con el subconjunto de la API de SheetJS
 * que usa la aplicacion:
 *   XLSX.utils.encode_cell({r,c})
 *   XLSX.utils.encode_range({s:{r,c}, e:{r,c}})
 *   XLSX.utils.book_new()
 *   XLSX.utils.book_append_sheet(wb, ws, name)
 *   XLSX.write(wb) -> Uint8Array
 *   XLSX.writeFile(wb, filename)
 *
 * Cada worksheet es un objeto tipo SheetJS: claves "A1","B2",... con celdas
 * { t, v, f, z, s }, mas '!ref', '!cols', '!merges', '!freeze'.
 * Soporta: numeros, texto, formulas, formato de numero (z), y estilos basicos
 * (fuente, relleno, bordes, alineacion) via la propiedad s (compatible con el
 * estilo usado por xlsx-js-style).
 */
(function (global) {
  'use strict';

  // ---- utilidades de direccion ----
  function encodeCol(c) {
    let s = '';
    c += 1;
    while (c > 0) {
      const m = (c - 1) % 26;
      s = String.fromCharCode(65 + m) + s;
      c = (c - m - 1) / 26;
    }
    return s;
  }
  function encodeCell(addr) { return encodeCol(addr.c) + (addr.r + 1); }
  function encodeRange(range) { return encodeCell(range.s) + ':' + encodeCell(range.e); }
  function decodeCell(addr) {
    const m = /^([A-Z]+)(\d+)$/.exec(addr);
    let c = 0;
    for (let i = 0; i < m[1].length; i++) c = c * 26 + (m[1].charCodeAt(i) - 64);
    return { c: c - 1, r: parseInt(m[2], 10) - 1 };
  }

  function escXml(text) {
    return String(text).replace(/[&<>"']/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' }[ch]));
  }

  // ---- CRC32 para el ZIP ----
  let CRC_TABLE = null;
  function crcTable() {
    if (CRC_TABLE) return CRC_TABLE;
    CRC_TABLE = new Uint32Array(256);
    for (let n = 0; n < 256; n++) {
      let c = n;
      for (let k = 0; k < 8; k++) c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
      CRC_TABLE[n] = c >>> 0;
    }
    return CRC_TABLE;
  }
  function crc32(bytes) {
    const table = crcTable();
    let crc = 0xFFFFFFFF;
    for (let i = 0; i < bytes.length; i++) crc = (crc >>> 8) ^ table[(crc ^ bytes[i]) & 0xFF];
    return (crc ^ 0xFFFFFFFF) >>> 0;
  }

  const enc = new TextEncoder();

  // ---- ZIP (metodo store, sin compresion) ----
  function zip(files) {
    const chunks = [];
    const central = [];
    let offset = 0;
    const push = (arr) => { chunks.push(arr); offset += arr.length; };
    const u16 = (n) => new Uint8Array([n & 0xFF, (n >>> 8) & 0xFF]);
    const u32 = (n) => new Uint8Array([n & 0xFF, (n >>> 8) & 0xFF, (n >>> 16) & 0xFF, (n >>> 24) & 0xFF]);

    files.forEach((file) => {
      const nameBytes = enc.encode(file.name);
      const data = file.data;
      const crc = crc32(data);
      const localOffset = offset;

      push(u32(0x04034b50));
      push(u16(20)); push(u16(0)); push(u16(0)); push(u16(0)); push(u16(0));
      push(u32(crc)); push(u32(data.length)); push(u32(data.length));
      push(u16(nameBytes.length)); push(u16(0));
      push(nameBytes);
      push(data);

      const c = [];
      c.push(u32(0x02014b50));
      c.push(u16(20)); c.push(u16(20)); c.push(u16(0)); c.push(u16(0)); c.push(u16(0)); c.push(u16(0));
      c.push(u32(crc)); c.push(u32(data.length)); c.push(u32(data.length));
      c.push(u16(nameBytes.length)); c.push(u16(0)); c.push(u16(0)); c.push(u16(0)); c.push(u16(0));
      c.push(u32(0)); c.push(u32(localOffset));
      c.push(nameBytes);
      central.push({ parts: c, len: 46 + nameBytes.length });
    });

    const centralStart = offset;
    let centralSize = 0;
    central.forEach((entry) => { entry.parts.forEach(push); centralSize += entry.len; });

    push(u32(0x06054b50));
    push(u16(0)); push(u16(0));
    push(u16(files.length)); push(u16(files.length));
    push(u32(centralSize)); push(u32(centralStart)); push(u16(0));

    let total = 0;
    chunks.forEach((c) => { total += c.length; });
    const out = new Uint8Array(total);
    let p = 0;
    chunks.forEach((c) => { out.set(c, p); p += c.length; });
    return out;
  }

  // ---- construccion de styles.xml ----
  function buildStyles(workbook) {
    const numFmts = [];
    const numFmtIndex = {};
    let nextFmtId = 164;
    function fmtId(code) {
      if (code == null) return 0;
      if (numFmtIndex[code] != null) return numFmtIndex[code];
      const id = nextFmtId++;
      numFmtIndex[code] = id;
      numFmts.push({ id, code });
      return id;
    }

    const fonts = ['<font><sz val="10"/><name val="Calibri"/></font>'];
    const fontIndex = { 'default': 0 };
    function fontId(font) {
      if (!font) return 0;
      const key = JSON.stringify(font);
      if (fontIndex[key] != null) return fontIndex[key];
      let xml = '<font>';
      if (font.bold) xml += '<b/>';
      if (font.italic) xml += '<i/>';
      xml += `<sz val="${font.sz || 10}"/>`;
      if (font.color && font.color.rgb) xml += `<color rgb="FF${font.color.rgb}"/>`;
      xml += '<name val="Calibri"/></font>';
      const id = fonts.length;
      fonts.push(xml);
      fontIndex[key] = id;
      return id;
    }

    const fills = ['<fill><patternFill patternType="none"/></fill>', '<fill><patternFill patternType="gray125"/></fill>'];
    const fillIndex = { 'none': 0 };
    function fillId(fill) {
      if (!fill || !fill.fgColor || !fill.fgColor.rgb) return 0;
      const key = fill.fgColor.rgb;
      if (fillIndex[key] != null) return fillIndex[key];
      const xml = `<fill><patternFill patternType="solid"><fgColor rgb="FF${key}"/><bgColor indexed="64"/></patternFill></fill>`;
      const id = fills.length;
      fills.push(xml);
      fillIndex[key] = id;
      return id;
    }

    const borders = ['<border><left/><right/><top/><bottom/><diagonal/></border>'];
    const borderIndex = { 'none': 0 };
    function borderId(border) {
      if (!border) return 0;
      const key = JSON.stringify(border);
      if (borderIndex[key] != null) return borderIndex[key];
      const side = (s) => {
        if (!s || !s.style) return '';
        const color = s.color && s.color.rgb ? `<color rgb="FF${s.color.rgb}"/>` : '';
        return ` style="${s.style}">${color}`;
      };
      const one = (name, s) => {
        if (!s || !s.style) return `<${name}/>`;
        const color = s.color && s.color.rgb ? `<color rgb="FF${s.color.rgb}"/>` : '';
        return `<${name} style="${s.style}">${color}</${name}>`;
      };
      const xml = `<border>${one('left', border.left)}${one('right', border.right)}${one('top', border.top)}${one('bottom', border.bottom)}<diagonal/></border>`;
      const id = borders.length;
      borders.push(xml);
      borderIndex[key] = id;
      return id;
    }

    const xfs = ['<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'];
    const xfIndex = { 'base': 0 };
    function xfId(spec) {
      const s = spec.s || null;
      const fId = fmtId(spec.z);
      const foId = fontId(s && s.font);
      const flId = fillId(s && s.fill);
      const bId = borderId(s && s.border);
      const align = s && s.alignment;
      const key = `${fId}|${foId}|${flId}|${bId}|${align ? JSON.stringify(align) : ''}`;
      if (xfIndex[key] != null) return xfIndex[key];
      let xml = `<xf numFmtId="${fId}" fontId="${foId}" fillId="${flId}" borderId="${bId}" xfId="0"`;
      xml += fId ? ' applyNumberFormat="1"' : '';
      xml += foId ? ' applyFont="1"' : '';
      xml += flId ? ' applyFill="1"' : '';
      xml += bId ? ' applyBorder="1"' : '';
      if (align) {
        xml += ' applyAlignment="1"><alignment';
        if (align.horizontal) xml += ` horizontal="${align.horizontal}"`;
        if (align.vertical) xml += ` vertical="${align.vertical}"`;
        if (align.wrapText) xml += ' wrapText="1"';
        xml += '/></xf>';
      } else {
        xml += '/>';
      }
      const id = xfs.length;
      xfs.push(xml);
      xfIndex[key] = id;
      return id;
    }

    // Asigna un styleId a cada celda que lo requiera.
    workbook._sheets.forEach((sheet) => {
      const ws = sheet.ws;
      Object.keys(ws).forEach((addr) => {
        if (addr[0] === '!') return;
        const cell = ws[addr];
        if (cell.s || cell.z) cell._xf = xfId({ s: cell.s, z: cell.z });
        else cell._xf = 0;
      });
    });

    const numFmtsXml = numFmts.length
      ? `<numFmts count="${numFmts.length}">${numFmts.map((f) => `<numFmt numFmtId="${f.id}" formatCode="${escXml(f.code)}"/>`).join('')}</numFmts>`
      : '';
    return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">' +
      numFmtsXml +
      `<fonts count="${fonts.length}">${fonts.join('')}</fonts>` +
      `<fills count="${fills.length}">${fills.join('')}</fills>` +
      `<borders count="${borders.length}">${borders.join('')}</borders>` +
      '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>' +
      `<cellXfs count="${xfs.length}">${xfs.join('')}</cellXfs>` +
      '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>' +
      '</styleSheet>';
  }

  function buildSheetXml(sheet) {
    const ws = sheet.ws;
    const ref = ws['!ref'] || 'A1';
    const range = ref.split(':');
    const start = decodeCell(range[0]);
    const end = decodeCell(range[1] || range[0]);

    // Agrupar celdas por fila.
    const rowsMap = {};
    Object.keys(ws).forEach((addr) => {
      if (addr[0] === '!') return;
      const rc = decodeCell(addr);
      (rowsMap[rc.r] = rowsMap[rc.r] || []).push({ addr, rc, cell: ws[addr] });
    });

    let sheetViews = '';
    const fz = ws['!freeze'];
    if (fz && (fz.ySplit || fz.xSplit)) {
      const top = fz.topLeftCell || encodeCell({ r: fz.ySplit || 0, c: fz.xSplit || 0 });
      const pane = fz.xSplit && fz.ySplit ? 'bottomRight' : (fz.ySplit ? 'bottomLeft' : 'topRight');
      sheetViews = '<sheetViews><sheetView workbookViewId="0">' +
        `<pane xSplit="${fz.xSplit || 0}" ySplit="${fz.ySplit || 0}" topLeftCell="${top}" activePane="${pane}" state="frozen"/>` +
        `<selection pane="${pane}" activeCell="${top}" sqref="${top}"/>` +
        '</sheetView></sheetViews>';
    }

    let colsXml = '';
    const cols = ws['!cols'];
    if (cols && cols.length) {
      colsXml = '<cols>' + cols.map((col, i) => {
        const w = col && col.wch ? col.wch : 10;
        return `<col min="${i + 1}" max="${i + 1}" width="${w}" customWidth="1"/>`;
      }).join('') + '</cols>';
    }

    let body = '';
    const rowNums = Object.keys(rowsMap).map(Number).sort((a, b) => a - b);
    rowNums.forEach((r) => {
      const cells = rowsMap[r].sort((a, b) => a.rc.c - b.rc.c);
      body += `<row r="${r + 1}">`;
      cells.forEach(({ addr, cell }) => {
        const sAttr = cell._xf ? ` s="${cell._xf}"` : '';
        if (cell.f !== undefined) {
          const isStr = cell.t === 's' || cell.t === 'str';
          const tAttr = isStr ? ' t="str"' : '';
          body += `<c r="${addr}"${sAttr}${tAttr}><f>${escXml(cell.f)}</f></c>`;
        } else if (cell.t === 'n' || typeof cell.v === 'number') {
          body += `<c r="${addr}"${sAttr}><v>${cell.v}</v></c>`;
        } else {
          const text = cell.v == null ? '' : String(cell.v);
          body += `<c r="${addr}"${sAttr} t="inlineStr"><is><t xml:space="preserve">${escXml(text)}</t></is></c>`;
        }
      });
      body += '</row>';
    });

    let merges = '';
    const mg = ws['!merges'];
    if (mg && mg.length) {
      merges = `<mergeCells count="${mg.length}">` + mg.map((m) => `<mergeCell ref="${encodeRange(m)}"/>`).join('') + '</mergeCells>';
    }

    let autoFilter = '';
    const af = ws['!autofilter'];
    if (af && af.ref) autoFilter = `<autoFilter ref="${af.ref}"/>`;

    return '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">' +
      `<dimension ref="${encodeCell(start)}:${encodeCell(end)}"/>` +
      sheetViews +
      colsXml +
      `<sheetData>${body}</sheetData>` +
      autoFilter +
      merges +
      '</worksheet>';
  }

  function write(workbook) {
    const sheets = workbook._sheets;
    const stylesXml = buildStyles(workbook);

    const files = [];
    // [Content_Types].xml
    let ct = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' +
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>' +
      '<Default Extension="xml" ContentType="application/xml"/>' +
      '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>' +
      '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>';
    sheets.forEach((s, i) => {
      ct += `<Override PartName="/xl/worksheets/sheet${i + 1}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>`;
    });
    ct += '</Types>';
    files.push({ name: '[Content_Types].xml', data: enc.encode(ct) });

    // _rels/.rels
    files.push({
      name: '_rels/.rels',
      data: enc.encode('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>' +
        '</Relationships>')
    });

    // xl/workbook.xml
    let wbXml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>';
    sheets.forEach((s, i) => {
      wbXml += `<sheet name="${escXml(s.name)}" sheetId="${i + 1}" r:id="rId${i + 1}"/>`;
    });
    wbXml += '</sheets></workbook>';
    files.push({ name: 'xl/workbook.xml', data: enc.encode(wbXml) });

    // xl/_rels/workbook.xml.rels
    let rels = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>' +
      '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">';
    sheets.forEach((s, i) => {
      rels += `<Relationship Id="rId${i + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet${i + 1}.xml"/>`;
    });
    rels += `<Relationship Id="rId${sheets.length + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>`;
    rels += '</Relationships>';
    files.push({ name: 'xl/_rels/workbook.xml.rels', data: enc.encode(rels) });

    // xl/styles.xml
    files.push({ name: 'xl/styles.xml', data: enc.encode(stylesXml) });

    // worksheets
    sheets.forEach((s, i) => {
      files.push({ name: `xl/worksheets/sheet${i + 1}.xml`, data: enc.encode(buildSheetXml(s)) });
    });

    return zip(files);
  }

  function writeFile(workbook, filename) {
    const bytes = write(workbook);
    const blob = new Blob([bytes], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(link.href);
  }

  const utils = {
    encode_cell: encodeCell,
    encode_range: encodeRange,
    decode_cell: decodeCell,
    book_new: () => ({ _sheets: [], SheetNames: [], Sheets: {} }),
    book_append_sheet: (wb, ws, name) => {
      let clean = String(name).replace(/[:\\/?*[\]]/g, '-').slice(0, 31) || 'Hoja';
      let unique = clean;
      let n = 1;
      while (wb.SheetNames.indexOf(unique) !== -1) unique = `${clean.slice(0, 28)}_${n++}`;
      wb._sheets.push({ name: unique, ws });
      wb.SheetNames.push(unique);
      wb.Sheets[unique] = ws;
      return unique;
    }
  };

  const XLSX = { utils, write, writeFile, version: 'mini-1.0' };
  if (typeof module !== 'undefined' && module.exports) module.exports = XLSX;
  global.XLSX = XLSX;
})(typeof self !== 'undefined' ? self : this);
