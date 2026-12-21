#!/usr/bin/env python3
"""Filament Color Scanner por línea de comandos: medir fotos, validar y convertir exportaciones, rehacer la pieza.

Uso:
  python3 tools/fcs.py mide foto.jpg --zona X,Y,W,H [--ref X,Y,W,H] [--tipo papel|gris18|blanco_pla] [--nombre "PLA rojo"]
                       [--anota archivo.json|archivo.csv] [--json]
  python3 tools/fcs.py valida archivo.json|archivo.csv
  python3 tools/fcs.py compara archivo.json|archivo.csv --hex #RRGGBB   # 5 más parecidas (ΔE2000)
  python3 tools/fcs.py convierte entrada.json salida.csv   (o .csv → .json)
  python3 tools/fcs.py resumen archivo.json
  python3 tools/fcs.py pieza            # rehace STL/STEP/vistas (necesita cadquery)
  python3 tools/fcs.py prueba           # pruebas de color (Python y, si hay node, JavaScript)

Mismo método que la app: descarta píxeles quemados/negros y el 10 % más claro y más oscuro, mediana por canal en RGB
lineal, balance de blancos von Kries contra la referencia. `mide` necesita Pillow (python3 -m pip install pillow).
Las zonas son en píxeles de la foto original (X,Y = esquina superior izquierda); como la app, la foto se reduce a
1600 px de lado mayor antes de leer y las zonas se escalan.
"""
import argparse
import csv
import io
import json
import math
import statistics
import subprocess
import sys
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
COLS = ["Nombre", "HEX", "R", "G", "B", "L", "a", "b", "Fecha"]
REFERENCIAS = {"papel": (95, 0, 0), "gris18": (50, 0, 0), "blanco_pla": (93, 0, 0)}
MAX_LADO = 1600       # igual que app.js
MAX_MUESTRAS = 40000  # píxeles leídos por zona como máximo


def jround(x):
    """Redondeo como Math.round de JS (0.5 hacia arriba)."""
    return math.floor(x + 0.5)


# ---------------- color ----------------
def lin(c):
    c /= 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


LIN = [lin(i) for i in range(256)]


def gam(v):
    v = min(1.0, max(0.0, v))
    c = 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return jround(c * 255)


def lin_lab(r, g, b):
    X = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    Y = 0.2126729 * r + 0.7151522 * g + 0.072175 * b
    Z = (0.0193339 * r + 0.119192 * g + 0.9503041 * b) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116  # noqa: E731
    fx, fy, fz = f(X), f(Y), f(Z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def lab_lin(L, a, b):
    fy = (L + 16) / 116
    fx, fz = fy + a / 500, fy - b / 200
    inv = lambda t: t ** 3 if t ** 3 > 216 / 24389 else (116 * t - 16) / (24389 / 27)  # noqa: E731
    X, Y, Z = inv(fx) * 0.95047, inv(fy), inv(fz) * 1.08883
    return (3.2404542 * X - 1.5371385 * Y - 0.4985314 * Z,
            -0.969266 * X + 1.8760108 * Y + 0.041556 * Z,
            0.0556434 * X - 0.2040259 * Y + 1.0572252 * Z)


def hexa(rgb):
    return "#" + "".join(f"{v:02X}" for v in rgb)


def de_hex(h):
    h = str(h).strip().lstrip("#")
    if len(h) != 6:
        return None
    try:
        n = int(h, 16)
    except ValueError:
        return None
    return (n >> 16) & 255, (n >> 8) & 255, n & 255


def analiza(pixeles, recorte=0.1):
    """pixeles: lista de (r,g,b) 0..255. Devuelve dict con lin (mediana robusta) y estadísticas."""
    n = len(pixeles)
    quem = sum(1 for p in pixeles if max(p) >= 250)
    neg = sum(1 for p in pixeles if max(p) <= 4)
    px = [(LIN[r], LIN[g], LIN[b]) for r, g, b in pixeles if max(r, g, b) < 250 and max(r, g, b) > 4]
    res = {"total": n, "quemados": quem / max(1, n), "negros": neg / max(1, n), "ok": False}
    if len(px) < 9:
        return res
    px.sort(key=lambda p: 0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2])
    a, z = int(len(px) * recorte), math.ceil(len(px) * (1 - recorte))
    sel = px[a:max(a + 1, z)]
    res["lin"] = [statistics.median(p[c] for p in sel) for c in range(3)]
    paso = max(1, len(px) // 4000)
    Ls = [lin_lab(*p)[0] for p in px[::paso]]
    mL = statistics.median(Ls)
    res["dispersionL"] = statistics.median(abs(v - mL) for v in Ls) * 1.4826
    res["usados"], res["ok"] = len(sel), True
    return res


def mide_lin(muestra, ref=None, tipo="papel"):
    l = list(muestra["lin"])
    bal = None
    if ref and ref.get("ok"):
        t = lab_lin(*REFERENCIAS[tipo])
        g = [t[i] / v if v > 1e-4 else 1 for i, v in enumerate(ref["lin"])]
        l = [v * g[i] for i, v in enumerate(l)]
        bal = {"referencia": tipo, "ganancias": [round(v, 4) for v in g]}
    rgb = tuple(gam(v) for v in l)
    L, A, B = lin_lab(*[min(1, max(0, v)) for v in l])
    return {"hex": hexa(rgb), "rgb": {"r": rgb[0], "g": rgb[1], "b": rgb[2]},
            "lab": {"l": round(L, 1), "a": round(A, 1), "b": round(B, 1)}, "whiteBalance": bal,
            "fueraDeRango": any(v > 1.0001 for v in l)}


def avisos(m, ref, med, tipo="papel"):
    """Igual que avisos() de color.js: lista de (nivel, texto)."""
    if not m or not m.get("ok"):
        return [("error", "La zona es muy chica o está toda quemada o negra. Selecciona más superficie del filamento.")]
    out = []
    if m["total"] < 150:
        out.append(("aviso", "Zona pequeña: selecciona un área más grande para un resultado más estable."))
    if m["quemados"] > 0.03:
        out.append(("aviso", f"Hay reflejos o zonas quemadas ({jround(m['quemados'] * 100)} %). Se descartaron, pero conviene evitar la luz directa."))
    if m["dispersionL"] > 6:
        out.append(("aviso", "El color no es parejo en la zona: puede haber sombra, brillo o textura. Elige una parte plana y bien iluminada."))
    if ref is None:
        out.append(("info", "Sin referencia blanca: el color depende de la luz y de la cámara. Marca una hoja blanca o tarjeta gris para corregirlo."))
    elif not ref.get("ok"):
        out.append(("error", "La referencia está quemada o vacía. Baja la luz o mueve la zona de referencia."))
    else:
        if ref["quemados"] > 0.02:
            out.append(("aviso", "La referencia tiene píxeles quemados: la foto está sobreexpuesta y el balance puede fallar."))
        if ref["dispersionL"] > 4:
            out.append(("aviso", "La referencia no está pareja (sombra o brillo). Busca una zona uniforme."))
        L, A, B = lin_lab(*ref["lin"])
        if math.hypot(A, B) > 12:
            out.append(("info", "La referencia salió con mucho tinte: la luz es muy cálida o fría. Se corrigió, pero una luz neutra da mejores resultados."))
        if L < 35 and tipo != "gris18":
            out.append(("aviso", "La referencia se ve oscura para ser blanca. ¿Elegiste el tipo de referencia correcto?"))
    if med and med["fueraDeRango"]:
        out.append(("aviso", "La muestra salió más clara que la referencia: el resultado se recortó. Revisa que la referencia sea la parte más clara."))
    return out


AVISO_RESOLUCION = "La foto tiene poca resolución; usa una más grande si puedes."


def lab_de(m):
    """Lab de una medición: el guardado o el calculado desde RGB/HEX."""
    lab = m.get("lab") or {}
    if lab.get("l") is not None:
        return lab["l"], lab["a"], lab["b"]
    rgb = m.get("rgb") or {}
    t = tuple(rgb[k] for k in "rgb") if all(k in rgb for k in "rgb") else de_hex(m.get("hex", ""))
    return lin_lab(*(LIN[v] for v in t))


def de2000(p, q):
    """ΔE CIEDE2000 entre dos colores Lab (kL=kC=kH=1)."""
    L1, a1, b1 = p
    L2, a2, b2 = q
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cm7 = ((C1 + C2) / 2) ** 7
    G = 0.5 * (1 - math.sqrt(Cm7 / (Cm7 + 25 ** 7)))
    a1p, a2p = a1 * (1 + G), a2 * (1 + G)
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360 if C1p else 0.0
    h2p = math.degrees(math.atan2(b2, a2p)) % 360 if C2p else 0.0
    dLp, dCp = L2 - L1, C2p - C1p
    dh = 0.0
    if C1p * C2p:
        dh = h2p - h1p
        dh = dh - 360 if dh > 180 else dh + 360 if dh < -180 else dh
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh / 2))
    Lm, Cmp = (L1 + L2) / 2, (C1p + C2p) / 2
    if not C1p * C2p:
        hm = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hm = (h1p + h2p) / 2
    else:
        hm = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hm - 30)) + 0.24 * math.cos(math.radians(2 * hm))
         + 0.32 * math.cos(math.radians(3 * hm + 6)) - 0.20 * math.cos(math.radians(4 * hm - 63)))
    SL = 1 + 0.015 * (Lm - 50) ** 2 / math.sqrt(20 + (Lm - 50) ** 2)
    SC, SH = 1 + 0.045 * Cmp, 1 + 0.015 * Cmp * T
    RT = (-2 * math.sqrt(Cmp ** 7 / (Cmp ** 7 + 25 ** 7))
          * math.sin(math.radians(60 * math.exp(-(((hm - 275) / 25) ** 2)))))
    return math.sqrt((dLp / SL) ** 2 + (dCp / SC) ** 2 + (dHp / SH) ** 2 + RT * (dCp / SC) * (dHp / SH))


# ---------------- archivos ----------------
FORMULA = ("=", "+", "-", "@", "\t", "\r")


def csv_campo(v):
    """Igual que csvCampo de color.js: neutraliza fórmulas y entrecomilla si hace falta."""
    if v is None:
        s = ""
    elif isinstance(v, float):
        s = str(int(v)) if v.is_integer() else repr(v)
    else:
        s = str(v)
    if isinstance(v, str) and s.startswith(FORMULA):
        s = "'" + s
    return '"' + s.replace('"', '""') + '"' if any(c in s for c in '",\n\r;') else s


def des_csv(s):
    """Quita solo la ' que puso csv_campo (si después viene = + - @ tab o CR)."""
    return s[1:] if s[:1] == "'" and s[1:2] in FORMULA else s


def num(s):
    return float(s) if s != "" else None


def lee(ruta):
    """Lee un JSON o CSV exportado; devuelve la lista de mediciones."""
    ruta = Path(ruta)
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        texto = f.read()
    if ruta.suffix.lower() == ".csv":
        filas = [{k: des_csv(v or "") for k, v in f.items()} for f in csv.DictReader(io.StringIO(texto, newline=""))]
        falt = [c for c in COLS if c not in (filas[0].keys() if filas else COLS)]
        if falt:
            raise ValueError(f"faltan columnas: {', '.join(falt)}")
        return [{"name": f["Nombre"], "hex": f["HEX"], "rgb": {k: int(f[k.upper()]) for k in "rgb"},
                 "lab": {"l": num(f["L"]), "a": num(f["a"]), "b": num(f["b"])}, "date": f["Fecha"]} for f in filas]
    d = json.loads(texto)
    lista = d if isinstance(d, list) else d.get("measurements")
    if not isinstance(lista, list):
        raise ValueError("no hay lista 'measurements'")
    return lista


def escribe(ruta, lista):
    """Escribe según la extensión: .csv → CSV de la app, otro → JSON."""
    ruta = Path(ruta)
    texto = a_csv(lista) if ruta.suffix.lower() == ".csv" else a_json(lista)
    with ruta.open("w", encoding="utf-8", newline="") as f:
        f.write(texto)


def valida(lista):
    errores = []
    for i, m in enumerate(lista, 1):
        h = de_hex(m.get("hex", ""))
        rgb = m.get("rgb") or {}
        if not h:
            errores.append(f"{i}: HEX inválido")
            continue
        if all(k in rgb for k in "rgb") and tuple(rgb[k] for k in "rgb") != h:
            errores.append(f"{i}: HEX {m['hex']} no coincide con RGB {tuple(rgb[k] for k in 'rgb')}")
        if any(not (0 <= rgb.get(k, 0) <= 255) for k in "rgb"):
            errores.append(f"{i}: RGB fuera de 0..255")
        lab = m.get("lab") or {}
        if lab.get("l") is not None and not (0 <= lab["l"] <= 100):
            errores.append(f"{i}: L fuera de 0..100")
        if m.get("date") and m["date"][:10].count("-") != 2:
            errores.append(f"{i}: fecha no es AAAA-MM-DD")
    return errores


def a_csv(lista):
    """CSV igual al de aCSV() de color.js (BOM, CRLF, mismo escape)."""
    filas = [",".join(COLS)]
    for m in lista:
        lab = m.get("lab") or {}
        filas.append(",".join(csv_campo(v) for v in (m.get("name"), m.get("hex"), m["rgb"]["r"], m["rgb"]["g"], m["rgb"]["b"],
                                                     lab.get("l"), lab.get("a"), lab.get("b"), m.get("date"))))
    return "\ufeff" + "\r\n".join(filas) + "\r\n"


def a_json(lista):
    return json.dumps({"project": "Filament Color Scanner", "version": "1.0.0",
                       "exported": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                       "note": "Estimaciones digitales a partir de fotos; no son mediciones espectrofotométricas.",
                       "measurements": lista}, ensure_ascii=False, indent=2)


# ---------------- comandos ----------------
def zona(txt):
    x, y, w, h = (float(v) for v in txt.split(","))
    return x, y, w, h


def abre_foto(ruta):
    """Abre la foto y la reduce como la app (lado mayor ≤ 1600). Devuelve (img, k, lado mayor original)."""
    try:
        from PIL import Image, ImageOps
    except ImportError:
        sys.exit("Falta Pillow: python3 -m pip install pillow")
    img = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    w0, h0 = img.size
    k = min(1, MAX_LADO / max(w0, h0))
    if k < 1:
        img = img.resize((jround(w0 * k), jround(h0 * k)), Image.LANCZOS)
    return img, k, max(w0, h0)


def escala(z, k, W, H):
    """Zona de la foto original → foto reducida, limitada como limita() de app.js."""
    x = max(0, min(W - 1, jround(z[0] * k)))
    y = max(0, min(H - 1, jround(z[1] * k)))
    return x, y, max(1, min(W - x, jround(z[2] * k))), max(1, min(H - y, jround(z[3] * k)))


def pixeles(img, z, maximo=MAX_MUESTRAS):
    """Píxeles (r,g,b) de la zona con el mismo paso que indices() de app.js."""
    x, y, w, h = z
    paso = max(1, math.ceil(math.sqrt(w * h / maximo)))
    px = img.load()
    return [px[i, j][:3] for j in range(y, y + h, paso) for i in range(x, x + w, paso)]


def mide_foto(foto, zona_m, zona_r=None, tipo="papel", nombre=None):
    """Mide una zona de una foto (zonas en px originales). Devuelve (registro, análisis muestra)."""
    img, k, lado = abre_foto(foto)
    W, H = img.size
    m = analiza(pixeles(img, escala(zona_m, k, W, H)))
    r = analiza(pixeles(img, escala(zona_r, k, W, H))) if zona_r else None
    if not m["ok"]:
        return None, m
    med = mide_lin(m, r if r and r.get("ok") else None, tipo)
    av = avisos(m, r, med, tipo)
    if lado < 600:
        av.insert(0, ("aviso", AVISO_RESOLUCION))
    med.pop("fueraDeRango")
    reg = {"name": nombre or Path(foto).stem, "hex": med["hex"], "rgb": med["rgb"], "lab": med["lab"],
           "date": date.today().isoformat(), "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "whiteBalance": med["whiteBalance"], "warnings": [t for _, t in av]}
    m["avisos"] = av
    return reg, m


def cmd_mide(a):
    reg, m = mide_foto(a.foto, zona(a.zona), zona(a.ref) if a.ref else None, a.tipo, a.nombre)
    if not reg:
        sys.exit("La zona no tiene píxeles útiles (muy chica, quemada o negra).")
    if a.json:
        print(json.dumps(reg, ensure_ascii=False))
    else:
        print(f"{reg['name']}: {reg['hex']}  RGB {tuple(reg['rgb'].values())}  Lab {tuple(reg['lab'].values())}  "
              f"{'con' if reg['whiteBalance'] else 'sin'} referencia · {m['usados']} px")
        for nivel, t in m["avisos"]:
            print(f"  {nivel}: {t}")
    if a.anota:
        ruta = Path(a.anota)
        lista = lee(ruta) if ruta.exists() else []
        lista.append(reg)
        escribe(ruta, lista)
        print(f"Anotada en {ruta} ({len(lista)} mediciones)", file=sys.stderr if a.json else sys.stdout)


def cmd_compara(a):
    obj = de_hex(a.hex)
    if not obj:
        sys.exit("HEX inválido (usa #RRGGBB)")
    lab = lin_lab(*(LIN[v] for v in obj))
    lista = lee(a.archivo)
    top = sorted(((de2000(lab, lab_de(m)), m) for m in lista), key=lambda t: t[0])[:5]
    print(f"{hexa(obj)} vs {len(lista)} mediciones · 5 más parecidas (ΔE2000; <1 igual a la vista, <3 muy parecido)")
    for d, m in top:
        print(f"  {d:6.2f}  {m.get('hex', '')}  {m.get('name', '')}")


def cmd_valida(a):
    try:
        lista = lee(a.archivo)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"MAL: no se pudo leer ({e})")
    err = valida(lista)
    print(f"{a.archivo}: {len(lista)} mediciones, {len(err)} problemas")
    for e in err[:20]:
        print("  MAL", e)
    sys.exit(1 if err else 0)


def cmd_convierte(a):
    lista = lee(a.entrada)
    escribe(a.salida, lista)
    print(f"{len(lista)} mediciones → {a.salida}")


def cmd_resumen(a):
    lista = lee(a.archivo)
    print(f"{len(lista)} mediciones")
    for m in lista[:15]:
        print(f"  {m.get('date', ''):10}  {m['hex']}  {m.get('name', '')}")
    if len(lista) > 15:
        print(f"  … y {len(lista) - 15} más")


def cmd_pieza(_a):
    sys.exit(subprocess.call([sys.executable, str(RAIZ / "pieza" / "patron.py")]))


def cmd_prueba(_a):
    import random
    random.seed(3)
    fallas = []
    real = (40, 120, 200)
    luz = (1.15 * 0.8, 0.8, 0.72 * 0.8)
    papel = lab_lin(95, 0, 0)
    mk = lambda base: [tuple(gam(base[c] * luz[c] * (1 + (random.random() - 0.5) * 0.06)) for c in range(3)) for _ in range(3000)]  # noqa: E731
    pm = mk([LIN[v] for v in real]) + [(255, 255, 255)] * 150
    pr = mk(list(papel))
    am, ar = analiza(pm), analiza(pr)
    med = mide_lin(am, ar, "papel")
    L0 = lin_lab(*(LIN[v] for v in real))
    d = math.dist((med["lab"]["l"], med["lab"]["a"], med["lab"]["b"]), L0)
    print(f"Python: verdad {hexa(real)} · corregido {med['hex']} · ΔE76 {d:.2f}")
    if d >= 2:
        fallas.append("corrección ΔE76 ≥ 2")
    if not any("reflejos" in t for _, t in avisos(am, ar, med)) or not any("Sin referencia" in t for _, t in avisos(am, None, med)):
        fallas.append("avisos")
    sharma = [((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425), ((50, -1.3802, -84.2814), (50, 0, -82.7485), 1.0000)]
    for p, q, esp in sharma:
        if abs(de2000(p, q) - esp) > 1e-4:
            fallas.append(f"ΔE2000 {de2000(p, q):.4f} ≠ {esp}")
    nombres = ["PLA, rojo", '=CMD "malo"', "-azul", "+1", "@x", "\tTab", "\rCR", "punto;coma", "línea\nnueva", "normal"]
    lista = [{"name": n, "hex": "#C83232", "rgb": {"r": 200, "g": 50, "b": 50}, "lab": {"l": 45.2, "a": -5.5, "b": 33.0},
              "date": "2026-01-01"} for n in nombres]
    with tempfile.TemporaryDirectory() as tmp:
        for ext in ("csv", "json"):
            ruta = Path(tmp) / f"prueba.{ext}"
            escribe(ruta, lista)
            vuelta = lee(ruta)
            if [m["name"] for m in vuelta] != nombres or valida(vuelta) or vuelta[0]["lab"] != lista[0]["lab"]:
                fallas.append(f"ida y vuelta {ext}")
    print(f"Python: ΔE2000 Sharma ok · CSV/JSON ida y vuelta ({len(nombres)} nombres) · {len(fallas)} fallas")
    for f in fallas:
        print("  FALLA", f)
    rc = 0
    try:
        rc = subprocess.call(["node", str(RAIZ / "tests" / "color.test.js")], stdout=subprocess.DEVNULL)
        print("JavaScript:", "bien" if rc == 0 else "FALLA (corre node tests/color.test.js)")
    except FileNotFoundError:
        print("JavaScript: sin node, se omite")
    ok = not fallas and rc == 0
    print("Todo bien" if ok else "Hay fallas")
    sys.exit(0 if ok else 1)


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    s = p.add_subparsers(dest="cmd", required=True)
    m = s.add_parser("mide", help="mide una zona de una foto")
    m.add_argument("foto"); m.add_argument("--zona", required=True); m.add_argument("--ref")
    m.add_argument("--tipo", default="papel", choices=list(REFERENCIAS)); m.add_argument("--nombre"); m.add_argument("--anota")
    m.add_argument("--json", action="store_true", help="imprime la medición en una línea JSON")
    m.set_defaults(f=cmd_mide)
    v = s.add_parser("valida", help="revisa un JSON o CSV exportado"); v.add_argument("archivo"); v.set_defaults(f=cmd_valida)
    k = s.add_parser("compara", help="5 mediciones más parecidas a un HEX (ΔE2000)")
    k.add_argument("archivo"); k.add_argument("--hex", required=True); k.set_defaults(f=cmd_compara)
    c = s.add_parser("convierte", help="JSON ↔ CSV"); c.add_argument("entrada"); c.add_argument("salida"); c.set_defaults(f=cmd_convierte)
    r = s.add_parser("resumen", help="lista corta de un archivo"); r.add_argument("archivo"); r.set_defaults(f=cmd_resumen)
    s.add_parser("pieza", help="rehace la pieza patrón").set_defaults(f=cmd_pieza)
    s.add_parser("prueba", help="pruebas de color").set_defaults(f=cmd_prueba)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
