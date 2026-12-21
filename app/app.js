/* Filament Color Scanner · interfaz. Sin dependencias; usa window.FCS (color.js). */
{
  const F = window.FCS;
  const $ = (id) => document.getElementById(id);
  const VERSION = "1.0.0";
  const CLAVE = "fcs:v1:mediciones";
  const MAX_LADO = 1600;      // px: la foto se reduce a esto para trabajar rápido
  const MAX_MUESTRAS = 40000; // píxeles leídos por zona como máximo

  const lienzo = $("lienzo"), ctx = lienzo.getContext("2d", { willReadFrequently: true });
  let foto = null;       // ImageData de la foto reducida
  let zonas = { muestra: null, ref: null }; // {x,y,w,h} en px de la foto
  let modo = "muestra";
  let actual = null;     // medición mostrada en el panel
  let lista = carga();
  let quitado = null;    // para deshacer un borrado
  let pocaRes = false;   // foto de menos de 600 px

  // ---------- almacenamiento local (puede no existir) ----------
  function carga() {
    try { const t = localStorage.getItem(CLAVE); return t ? JSON.parse(t) : []; } catch { return []; }
  }
  function guarda() {
    try { localStorage.setItem(CLAVE, JSON.stringify(lista)); return true; } catch { return false; }
  }

  // ---------- capacidades del entorno (Claude Artifact) ----------
  let descargas = null;
  const enArtifact = !!(window.claude && typeof window.claude.use === "function");
  if (enArtifact) window.claude.use("downloads").then((d) => { descargas = d; }).catch(() => {});

  // ---------- foto ----------
  async function abreFoto(file) {
    if (!file) return;
    let bmp;
    try {
      bmp = await createImageBitmap(file, { imageOrientation: "from-image" });
    } catch {
      bmp = await new Promise((ok, mal) => {
        const img = new Image();
        img.onerror = () => mal(new Error("No se pudo abrir la imagen"));
        const u = URL.createObjectURL(file);
        img.onload = () => { URL.revokeObjectURL(u); ok(img); };
        img.src = u;
      }).catch(() => null);
    }
    if (!bmp) { toast("No se pudo abrir esa imagen. Prueba con JPG o PNG."); return; }
    const w0 = bmp.width, h0 = bmp.height;
    const k = Math.min(1, MAX_LADO / Math.max(w0, h0));
    lienzo.width = Math.round(w0 * k);
    lienzo.height = Math.round(h0 * k);
    ctx.drawImage(bmp, 0, 0, lienzo.width, lienzo.height);
    foto = ctx.getImageData(0, 0, lienzo.width, lienzo.height);
    zonas = { muestra: null, ref: null };
    $("lienzoCaja").classList.remove("vacio");
    fijaModo("muestra");
    pocaRes = Math.max(w0, h0) < 600;
    $("ayuda").textContent = "Paso 1: arrastra sobre el filamento. Paso 2: marca la hoja blanca para corregir la luz.";
    dibuja(); recalcula();
  }
  $("camara").addEventListener("change", (e) => { abreFoto(e.target.files[0]); e.target.value = ""; });
  $("archivo").addEventListener("change", (e) => { abreFoto(e.target.files[0]); e.target.value = ""; });
  // soltar archivos sobre el visor
  const caja = $("lienzoCaja");
  caja.addEventListener("dragover", (e) => e.preventDefault());
  caja.addEventListener("drop", (e) => { e.preventDefault(); const f = [...e.dataTransfer.files].find((x) => x.type.startsWith("image/")); if (f) abreFoto(f); });

  // ---------- modo ----------
  function fijaModo(m) {
    modo = m;
    for (const [id, v] of [["modoMuestra", "muestra"], ["modoRef", "ref"]]) {
      $(id).classList.toggle("activo", v === m);
      $(id).setAttribute("aria-checked", String(v === m));
    }
  }
  $("modoMuestra").addEventListener("click", () => fijaModo("muestra"));
  $("modoRef").addEventListener("click", () => fijaModo("ref"));
  $("tipoRef").addEventListener("change", recalcula);

  // ---------- marcar zonas con el dedo o el mouse ----------
  let arrastre = null;
  const aFoto = (e) => {
    const r = lienzo.getBoundingClientRect();
    return { x: (e.clientX - r.left) * (lienzo.width / r.width), y: (e.clientY - r.top) * (lienzo.height / r.height) };
  };
  const dentro = (p, z) => z && p.x >= z.x && p.x <= z.x + z.w && p.y >= z.y && p.y <= z.y + z.h;
  lienzo.addEventListener("pointerdown", (e) => {
    if (!foto) return;
    lienzo.setPointerCapture(e.pointerId);
    const p = aFoto(e);
    // dentro de la zona actual: se mueve; fuera: se dibuja una nueva
    arrastre = dentro(p, zonas[modo]) ? { mover: true, a: p, z0: { ...zonas[modo] } } : { a: p, b: p };
  });
  lienzo.addEventListener("pointermove", (e) => {
    if (!arrastre) return;
    const p = aFoto(e);
    if (arrastre.mover) {
      const z = arrastre.z0;
      zonas[modo] = limita({ x: Math.min(lienzo.width - z.w, z.x + p.x - arrastre.a.x), y: Math.min(lienzo.height - z.h, z.y + p.y - arrastre.a.y), w: z.w, h: z.h });
      arrastre.movido = true;
    } else {
      arrastre.b = p;
      zonas[modo] = rect(arrastre.a, arrastre.b);
    }
    dibuja();
  });
  const suelta = () => {
    if (!arrastre) return;
    if (arrastre.mover) { arrastre = null; dibuja(); recalcula(); return; }
    let z = rect(arrastre.a, arrastre.b);
    if (z.w < 8 || z.h < 8) { // un toque: cuadro de 6 % del lado menor
      const s = Math.max(12, Math.round(Math.min(lienzo.width, lienzo.height) * 0.06));
      z = limita({ x: arrastre.a.x - s / 2, y: arrastre.a.y - s / 2, w: s, h: s });
    }
    zonas[modo] = z;
    arrastre = null;
    if (modo === "muestra" && !zonas.ref) $("ayuda").textContent = "Ahora toca «2 · Referencia blanca» y marca la hoja blanca para corregir la luz (opcional, pero recomendado).";
    dibuja(); recalcula();
  };
  lienzo.addEventListener("pointerup", suelta);
  lienzo.addEventListener("pointercancel", suelta);

  function rect(a, b) {
    return limita({ x: Math.min(a.x, b.x), y: Math.min(a.y, b.y), w: Math.abs(a.x - b.x), h: Math.abs(a.y - b.y) });
  }
  function limita(z) {
    const x = Math.max(0, Math.min(lienzo.width - 1, Math.round(z.x)));
    const y = Math.max(0, Math.min(lienzo.height - 1, Math.round(z.y)));
    return { x, y, w: Math.max(1, Math.min(lienzo.width - x, Math.round(z.w))), h: Math.max(1, Math.min(lienzo.height - y, Math.round(z.h))) };
  }

  function dibuja() {
    if (!foto) return;
    ctx.putImageData(foto, 0, 0);
    const esc = lienzo.width / (lienzo.getBoundingClientRect().width || lienzo.width); // px de foto por px de pantalla
    const lw = Math.max(1, Math.round(2 * esc));
    const marca = (z, color, txt, punteado) => {
      if (!z) return;
      ctx.save();
      ctx.lineWidth = lw * 2; ctx.strokeStyle = "rgba(0,0,0,.55)"; ctx.strokeRect(z.x, z.y, z.w, z.h);
      ctx.lineWidth = lw; ctx.strokeStyle = color; if (punteado) ctx.setLineDash([lw * 4, lw * 3]);
      ctx.strokeRect(z.x, z.y, z.w, z.h);
      ctx.setLineDash([]);
      const fs = Math.round(13 * esc);
      ctx.font = `700 ${fs}px system-ui, sans-serif`;
      const tw = ctx.measureText(txt).width + fs * 0.6;
      const ty = z.y > fs * 1.6 ? z.y - fs * 1.5 : z.y + z.h + 4;
      ctx.fillStyle = color; ctx.fillRect(z.x, ty, tw, fs * 1.4);
      ctx.fillStyle = "#fff"; ctx.fillText(txt, z.x + fs * 0.3, ty + fs * 1.05);
      ctx.restore();
    };
    marca(zonas.ref, "#0a66c2", "Referencia", true);
    marca(zonas.muestra, "#ff4f00", "Filamento", false);
  }

  function indices(z) {
    const area = z.w * z.h;
    const paso = Math.max(1, Math.ceil(Math.sqrt(area / MAX_MUESTRAS)));
    const out = [];
    for (let y = z.y; y < z.y + z.h; y += paso) for (let x = z.x; x < z.x + z.w; x += paso) out.push(y * foto.width + x);
    return out;
  }

  // ---------- medir ----------
  function recalcula() {
    const ar = foto && zonas.ref ? F.analiza(foto.data, indices(zonas.ref)) : null;
    if (!foto || !zonas.muestra) { muestraPanel(null, []); actualizaRef(ar); return; }
    const am = F.analiza(foto.data, indices(zonas.muestra));
    const key = $("tipoRef").value;
    const med = F.mide(am, ar && ar.ok ? ar : null, key);
    const av = F.avisos(am, ar, med, key);
    if (pocaRes) av.push({ nivel: "aviso", texto: "La foto tiene poca resolución (menos de 600 px); usa una más grande si puedes." });
    actualizaRef(ar);
    actual = med ? Object.assign(med, { avisos: av, pixeles: am.usados }) : null;
    muestraPanel(actual, av);
  }

  function actualizaRef(ar) {
    const n = $("estadoRef");
    if (!zonas.ref) { n.textContent = "Sin referencia marcada: el color no se corrige por la luz."; n.className = "nota"; return; }
    n.textContent = ar && ar.ok ? "Referencia marcada: la luz se corrige con ella." : "La referencia no sirve (quemada o vacía).";
    n.className = ar && ar.ok ? "nota ok" : "nota";
  }

  function muestraPanel(m, av) {
    const g = $("muestraGrande");
    if (!m) {
      g.style.background = ""; g.classList.remove("lleno");
      $("vHex").textContent = "—"; $("vRgb").textContent = "—"; $("vLab").textContent = "—";
      $("guardar").disabled = true;
    } else {
      g.style.background = m.hex; g.classList.add("lleno");
      $("vHex").textContent = m.hex;
      $("vRgb").textContent = `${m.rgb.r}, ${m.rgb.g}, ${m.rgb.b}`;
      $("vLab").textContent = `${m.lab.l}, ${m.lab.a}, ${m.lab.b}`;
      $("guardar").disabled = false;
    }
    const ul = $("avisos");
    ul.replaceChildren(...(av || []).map((a) => { const li = document.createElement("li"); li.className = a.nivel; li.textContent = a.texto; return li; }));
  }

  // ---------- colección ----------
  const hoy = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };
  const nuevoId = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 7);

  $("guardar").addEventListener("click", () => {
    if (!actual) return;
    const nombre = $("nombre").value.trim() || `Color ${lista.length + 1}`;
    lista.unshift({
      id: nuevoId(), name: nombre, hex: actual.hex, rgb: actual.rgb, lab: actual.lab,
      date: hoy(), time: new Date().toISOString(), balance: actual.balance,
      avisos: actual.avisos.filter((a) => a.nivel !== "info").map((a) => ({ nivel: a.nivel, texto: a.texto })),
    });
    const ok = guarda();
    $("nombre").value = "";
    pinta();
    toast(ok ? `Guardado: ${nombre}` : `Guardado en esta pestaña. Este navegador no deja guardar: descarga tus datos antes de cerrar.`);
  });

  function pinta() {
    $("cuenta").textContent = lista.length;
    document.querySelector(".coleccion").classList.toggle("con-datos", lista.length > 0);
    for (const id of ["dJson", "dCsv", "cJson", "cCsv", "vaciar"]) $(id).disabled = lista.length === 0;
    const cont = $("tarjetas");
    cont.replaceChildren(...lista.map(tarjeta));
  }

  function tarjeta(m) {
    const el = document.createElement("article");
    el.className = "tarjeta";
    const sw = document.createElement("div"); sw.className = "sw"; sw.style.background = m.hex;
    const cuerpo = document.createElement("div"); cuerpo.className = "cuerpo";
    const inp = document.createElement("input");
    inp.value = m.name; inp.setAttribute("aria-label", "Nombre del color");
    inp.addEventListener("change", () => { m.name = inp.value.trim() || m.name; inp.value = m.name; guarda(); });
    const datos = document.createElement("div"); datos.className = "datos";
    const linea = (k, v) => { const d = document.createElement("div"); const b = document.createElement("b"); b.textContent = k + " "; d.append(b, v); return d; };
    datos.append(linea("HEX", m.hex), linea("RGB", `${m.rgb.r}, ${m.rgb.g}, ${m.rgb.b}`), linea("Lab", m.lab ? `${m.lab.l}, ${m.lab.a}, ${m.lab.b}` : "—"));
    const fila = document.createElement("div"); fila.className = "fila";
    const fecha = document.createElement("span");
    fecha.textContent = m.date + (m.balance ? " · con referencia" : " · sin referencia");
    if (m.avisos && m.avisos.length) { const w = document.createElement("span"); w.className = "marca-aviso"; w.textContent = " · con avisos"; w.title = m.avisos.map((a) => a.texto).join("\n"); fecha.append(w); }
    const borrar = document.createElement("button"); borrar.type = "button"; borrar.className = "btn suave borrar"; borrar.textContent = "Eliminar";
    borrar.addEventListener("click", () => {
      const i = lista.indexOf(m);
      if (i < 0) return;
      quitado = { m, i };
      lista.splice(i, 1); guarda(); pinta();
      toast(`Eliminado: ${m.name}`, "Deshacer", () => { if (quitado) { lista.splice(quitado.i, 0, quitado.m); quitado = null; guarda(); pinta(); } });
    });
    fila.append(fecha, borrar);
    cuerpo.append(inp, datos, fila);
    el.append(sw, cuerpo);
    return el;
  }

  // ---------- exportar ----------
  const nombreArchivo = (ext) => `colores-filamento-${hoy()}.${ext}`;
  async function descarga(texto, ext, mime) {
    if (enArtifact) {
      if (descargas) {
        try { await descargas.save({ filename: nombreArchivo(ext), data: texto }); toast("Archivo descargado"); return; }
        catch (e) { if (e && e.code === "declined") return; }
      }
      copiaManual(texto, ext.toUpperCase()); // aquí el visor no deja descargar
      return;
    }
    const url = URL.createObjectURL(new Blob([texto], { type: mime }));
    const a = Object.assign(document.createElement("a"), { href: url, download: nombreArchivo(ext) });
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
    toast("Archivo descargado");
  }
  async function copia(texto, que) {
    try { await navigator.clipboard.writeText(texto); toast(`${que} copiado. Pégalo en un archivo o en tu hoja de cálculo.`); }
    catch { copiaManual(texto, que); }
  }
  function copiaManual(texto, que) {
    const capa = document.createElement("div"); capa.className = "copia";
    const caja = document.createElement("div");
    const t = document.createElement("strong"); t.textContent = `Tu ${que}`;
    const p = document.createElement("span"); p.textContent = "Aquí no se puede descargar. Copia el texto y guárdalo en un archivo (por ejemplo, en Notas o en un .txt).";
    const ta = document.createElement("textarea"); ta.value = texto; ta.readOnly = true;
    const b = document.createElement("button"); b.className = "btn primario"; b.textContent = "Cerrar";
    b.addEventListener("click", () => capa.remove());
    caja.append(t, p, ta, b); capa.append(caja); document.body.append(capa);
    ta.focus(); ta.select();
  }
  $("dJson").addEventListener("click", () => descarga(F.aJSON(lista, VERSION), "json", "application/json"));
  $("dCsv").addEventListener("click", () => descarga(F.aCSV(lista), "csv", "text/csv;charset=utf-8"));
  $("cJson").addEventListener("click", () => copia(F.aJSON(lista, VERSION), "JSON"));
  $("cCsv").addEventListener("click", () => copia(F.aCSV(lista).replace(/^\uFEFF/, ""), "CSV"));

  // ---------- importar ----------
  $("importar").addEventListener("change", async (e) => {
    const f = e.target.files[0]; e.target.value = "";
    if (!f) return;
    try {
      const nuevas = F.deJSON(await f.text());
      const llave = (m) => [m.name, m.hex, m.date, m.time || ""].join("|");
      const ya = new Set(lista.map(llave));
      let n = 0;
      for (const m of nuevas) if (!ya.has(llave(m))) { ya.add(llave(m)); lista.push(Object.assign({ id: nuevoId() }, m)); n++; }
      guarda(); pinta();
      toast(`Importadas ${n} mediciones` + (nuevas.length > n ? ` (${nuevas.length - n} ya estaban)` : ""));
    } catch (err) { toast("No se pudo importar: " + err.message); }
  });

  // ---------- vaciar (dos pasos, sin ventanas del navegador) ----------
  let vaciarTimer = null;
  $("vaciar").addEventListener("click", (e) => {
    const b = e.currentTarget;
    if (!b.classList.contains("confirma")) {
      b.classList.add("confirma"); b.textContent = "¿Seguro? Toca otra vez";
      vaciarTimer = setTimeout(() => { b.classList.remove("confirma"); b.textContent = "Vaciar"; }, 4000);
      return;
    }
    clearTimeout(vaciarTimer);
    const respaldo = lista.slice();
    lista = []; guarda(); pinta();
    b.classList.remove("confirma"); b.textContent = "Vaciar";
    toast("Colección vaciada", "Deshacer", () => { lista = respaldo; guarda(); pinta(); });
  });

  // ---------- aviso flotante ----------
  let toastTimer = null;
  function toast(texto, accion, fn) {
    const t = $("aviso");
    t.replaceChildren(document.createTextNode(texto));
    if (accion) { const b = document.createElement("button"); b.type = "button"; b.textContent = accion; b.addEventListener("click", () => { fn(); t.hidden = true; }); t.append(b); }
    t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { t.hidden = true; }, accion ? 9000 : 3500);
  }

  addEventListener("resize", () => dibuja());
  pinta();
  // para pruebas automáticas
  window.__fcs = { lista: () => lista, zonas: (z) => { zonas = Object.assign(zonas, z); dibuja(); recalcula(); }, actual: () => actual, modo: fijaModo };
}
