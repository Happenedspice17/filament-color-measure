/* Filament Color Scanner · matemática de color (sin dependencias).
   Funciona en el navegador (window.FCS) y en Node (require) para las pruebas. */
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.FCS = factory();
})(typeof self !== "undefined" ? self : this, function () {
  "use strict";

  const toLin = (c) => {
    c /= 255;
    return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
  };
  const toGam = (l) => {
    l = Math.min(1, Math.max(0, l));
    const c = l <= 0.0031308 ? 12.92 * l : 1.055 * Math.pow(l, 1 / 2.4) - 0.055;
    return Math.round(c * 255);
  };

  // Tabla rápida 0..255 → lineal
  const LIN = new Float64Array(256);
  for (let i = 0; i < 256; i++) LIN[i] = toLin(i);

  // sRGB lineal → CIELAB (D65, observador 2°)
  function linToLab(r, g, b) {
    const X = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047;
    const Y = 0.2126729 * r + 0.7151522 * g + 0.072175 * b;
    const Z = (0.0193339 * r + 0.119192 * g + 0.9503041 * b) / 1.08883;
    const f = (t) => (t > 216 / 24389 ? Math.cbrt(t) : (24389 / 27 * t + 16) / 116);
    const fx = f(X), fy = f(Y), fz = f(Z);
    return { l: 116 * fy - 16, a: 500 * (fx - fy), b: 200 * (fy - fz) };
  }

  function rgbToLab(rgb) {
    return linToLab(LIN[rgb.r], LIN[rgb.g], LIN[rgb.b]);
  }

  // CIELAB → sRGB lineal (para convertir una referencia dada en L*)
  function labToLin(L, a, b) {
    const fy = (L + 16) / 116, fx = fy + a / 500, fz = fy - b / 200;
    const inv = (t) => (t ** 3 > 216 / 24389 ? t ** 3 : (116 * t - 16) / (24389 / 27));
    const X = inv(fx) * 0.95047, Y = inv(fy), Z = inv(fz) * 1.08883;
    return [
      3.2404542 * X - 1.5371385 * Y - 0.4985314 * Z,
      -0.969266 * X + 1.8760108 * Y + 0.041556 * Z,
      0.0556434 * X - 0.2040259 * Y + 1.0572252 * Z,
    ];
  }

  const hex2 = (n) => n.toString(16).padStart(2, "0").toUpperCase();
  const toHex = (rgb) => "#" + hex2(rgb.r) + hex2(rgb.g) + hex2(rgb.b);
  function fromHex(h) {
    const m = /^#?([0-9a-f]{6})$/i.exec(String(h).trim());
    if (!m) return null;
    const n = parseInt(m[1], 16);
    return { r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255 };
  }

  function median(arr) {
    if (!arr.length) return NaN;
    const s = Float64Array.from(arr).sort();
    const m = s.length >> 1;
    return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
  }

  // Referencias de balance de blancos (color objetivo en Lab)
  const REFERENCIAS = {
    papel: { nombre: "Hoja blanca de impresora", lab: [95, 0, 0] },
    gris18: { nombre: "Tarjeta gris 18 %", lab: [50, 0, 0] },
    blanco_pla: { nombre: "Pieza en PLA blanco", lab: [93, 0, 0] },
  };

  /* Analiza los píxeles de una zona.
     data: Uint8ClampedArray RGBA. idx: índices de píxel (no de byte) dentro de la zona.
     Devuelve color robusto: descarta píxeles quemados o negros y el 10 % más claro y más oscuro (reflejos y sombras),
     y toma la mediana por canal en RGB lineal. */
  function analiza(data, idx, opts) {
    opts = opts || {};
    const recorte = opts.recorte ?? 0.1;
    const n = idx.length;
    let quemados = 0, negros = 0;
    const px = [];
    for (let k = 0; k < n; k++) {
      const i = idx[k] * 4;
      const r = data[i], g = data[i + 1], b = data[i + 2];
      if (r >= 250 || g >= 250 || b >= 250) { quemados++; continue; }
      if (r <= 4 && g <= 4 && b <= 4) { negros++; continue; }
      const lr = LIN[r], lg = LIN[g], lb = LIN[b];
      px.push([lr, lg, lb, 0.2126 * lr + 0.7152 * lg + 0.0722 * lb]);
    }
    const res = { total: n, usados: 0, quemados: quemados / Math.max(1, n), negros: negros / Math.max(1, n) };
    if (px.length < 9) return Object.assign(res, { ok: false });
    px.sort((p, q) => p[3] - q[3]);
    const a = Math.floor(px.length * recorte), z = Math.ceil(px.length * (1 - recorte));
    const sel = px.slice(a, Math.max(a + 1, z));
    const lin = [0, 1, 2].map((c) => median(sel.map((p) => p[c])));
    // dispersión: desviación de L* en la zona completa (sin quemados), para avisar de sombras o reflejos
    const Ls = [];
    const paso = Math.max(1, Math.floor(px.length / 4000));
    for (let k = 0; k < px.length; k += paso) Ls.push(linToLab(px[k][0], px[k][1], px[k][2]).l);
    const mL = median(Ls);
    const mad = median(Ls.map((v) => Math.abs(v - mL))) * 1.4826;
    return Object.assign(res, { ok: true, usados: sel.length, lin, dispersionL: mad });
  }

  /* Ganancias de balance de blancos (von Kries en RGB lineal):
     el color medido de la referencia se lleva a su valor conocido. */
  function ganancias(refLin, refLab) {
    const t = labToLin(refLab[0], refLab[1], refLab[2]);
    return refLin.map((v, i) => (v > 1e-4 ? t[i] / v : 1));
  }

  // Construye la medición final a partir del análisis de la muestra y (opcional) de la referencia.
  function mide(muestra, referencia, refKey) {
    if (!muestra || !muestra.ok) return null;
    let lin = muestra.lin.slice();
    let g = null;
    if (referencia && referencia.ok) {
      const ref = REFERENCIAS[refKey] || REFERENCIAS.papel;
      g = ganancias(referencia.lin, ref.lab);
      lin = lin.map((v, i) => v * g[i]);
    }
    const fuera = lin.some((v) => v > 1.0001);
    const rgb = { r: toGam(lin[0]), g: toGam(lin[1]), b: toGam(lin[2]) };
    const lab = linToLab(...lin.map((v) => Math.min(1, Math.max(0, v))));
    return {
      rgb, hex: toHex(rgb),
      lab: { l: +lab.l.toFixed(1), a: +lab.a.toFixed(1), b: +lab.b.toFixed(1) },
      balance: g ? { referencia: refKey, ganancias: g.map((v) => +v.toFixed(4)) } : null,
      fueraDeRango: fuera,
    };
  }

  // Avisos legibles para la persona
  function avisos(muestra, referencia, med, refKey) {
    const out = [];
    if (!muestra || !muestra.ok) { out.push({ nivel: "error", texto: "La zona es muy chica o está toda quemada o negra. Selecciona más superficie del filamento." }); return out; }
    if (muestra.total < 150) out.push({ nivel: "aviso", texto: "Zona pequeña: selecciona un área más grande para un resultado más estable." });
    if (muestra.quemados > 0.03) out.push({ nivel: "aviso", texto: `Hay reflejos o zonas quemadas (${Math.round(muestra.quemados * 100)} %). Se descartaron, pero conviene evitar la luz directa.` });
    if (muestra.dispersionL > 6) out.push({ nivel: "aviso", texto: "El color no es parejo en la zona: puede haber sombra, brillo o textura. Elige una parte plana y bien iluminada." });
    if (!referencia) out.push({ nivel: "info", texto: "Sin referencia blanca: el color depende de la luz y de la cámara. Marca una hoja blanca o tarjeta gris para corregirlo." });
    if (referencia) {
      if (!referencia.ok) out.push({ nivel: "error", texto: "La referencia está quemada o vacía. Baja la luz o mueve la zona de referencia." });
      else {
        if (referencia.quemados > 0.02) out.push({ nivel: "aviso", texto: "La referencia tiene píxeles quemados: la foto está sobreexpuesta y el balance puede fallar." });
        if (referencia.dispersionL > 4) out.push({ nivel: "aviso", texto: "La referencia no está pareja (sombra o brillo). Busca una zona uniforme." });
        const rl = linToLab(...referencia.lin);
        const croma = Math.hypot(rl.a, rl.b);
        if (croma > 12) out.push({ nivel: "info", texto: "La referencia salió con mucho tinte: la luz es muy cálida o fría. Se corrigió, pero una luz neutra da mejores resultados." });
        if (rl.l < 35 && refKey !== "gris18") out.push({ nivel: "aviso", texto: "La referencia se ve oscura para ser blanca. ¿Elegiste el tipo de referencia correcto?" });
      }
    }
    if (med && med.fueraDeRango) out.push({ nivel: "aviso", texto: "La muestra salió más clara que la referencia: el resultado se recortó. Revisa que la referencia sea la parte más clara." });
    return out;
  }

  // ---------- exportación ----------
  const COLS = ["Nombre", "HEX", "R", "G", "B", "L", "a", "b", "Fecha"];
  const csvCampo = (v) => {
    let s = v == null ? "" : String(v);
    if (typeof v === "string" && /^[=+\-@\t\r]/.test(s)) s = "'" + s; // evita fórmulas en Excel (solo texto)
    return /[",\n\r;]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
  };
  function aCSV(meds) {
    const filas = [COLS.join(",")];
    for (const m of meds) {
      filas.push([m.name, m.hex, m.rgb.r, m.rgb.g, m.rgb.b, m.lab?.l ?? "", m.lab?.a ?? "", m.lab?.b ?? "", m.date].map(csvCampo).join(","));
    }
    return "\uFEFF" + filas.join("\r\n") + "\r\n"; // BOM para que Excel lea acentos
  }
  function aJSON(meds, version) {
    return JSON.stringify({
      project: "Filament Color Scanner",
      version: version || "1.0.0",
      exported: new Date().toISOString(),
      note: "Estimaciones digitales a partir de fotos; no son mediciones espectrofotométricas.",
      measurements: meds.map((m) => ({
        name: m.name, hex: m.hex, rgb: m.rgb, lab: m.lab, date: m.date,
        time: m.time, whiteBalance: m.balance, warnings: (m.avisos || []).map((a) => a.texto),
      })),
    }, null, 2);
  }
  // Lee un JSON exportado (para importar o validar). Devuelve lista o lanza Error.
  function deJSON(texto) {
    const d = JSON.parse(texto);
    const lista = Array.isArray(d) ? d : d.measurements;
    if (!Array.isArray(lista)) throw new Error("El archivo no tiene una lista 'measurements'.");
    return lista.map((m, i) => {
      const rgb = m.rgb && Number.isInteger(m.rgb.r) ? m.rgb : fromHex(m.hex);
      if (!rgb) throw new Error(`Medición ${i + 1}: falta HEX o RGB válido.`);
      const lab = m.lab && m.lab.l != null ? m.lab : (() => { const x = rgbToLab(rgb); return { l: +x.l.toFixed(1), a: +x.a.toFixed(1), b: +x.b.toFixed(1) }; })();
      return { name: String(m.name ?? ""), hex: toHex(rgb), rgb, lab, date: String(m.date ?? ""), time: m.time, balance: m.whiteBalance ?? null, avisos: (m.warnings || []).map((t) => ({ texto: String(t) })) };
    });
  }

  return { toLin, toGam, LIN, linToLab, labToLin, rgbToLab, toHex, fromHex, median, REFERENCIAS, analiza, ganancias, mide, avisos, aCSV, aJSON, deJSON, COLS };
});
