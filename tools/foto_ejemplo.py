#!/usr/bin/env python3
"""Genera ejemplos/foto_ejemplo.jpg (sintética, determinista) y, con --mide, sus mediciones JSON y CSV.

Uso: python3 tools/foto_ejemplo.py           solo la foto
     python3 tools/foto_ejemplo.py --mide    foto + ejemplos/mediciones_ejemplo.json y .csv (con fcs.py)
Escena: fondo gris oscuro, hoja blanca a la derecha, 4 muestras (rojo, azul, verde, amarillo) con sombra,
luz cálida con degradado, ruido, líneas de capa y reflejos. Necesita Pillow.
"""
import math
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "ejemplos"
W, H = 1600, 1000
SEMILLA = 2283
LADO = 220
MUESTRAS = {  # nombre: (x, y, color sRGB del filamento)
    "PLA rojo": (160, 180, (196, 38, 42)),
    "PLA azul": (480, 180, (32, 84, 186)),
    "PLA verde": (160, 560, (44, 150, 74)),
    "PLA amarillo": (480, 560, (226, 194, 42)),
}
HOJA = (1000, 120, 480, 760)
MARGEN = 25  # las zonas de medición dejan este borde para no tocar la orilla
ZONAS = {n: (x + MARGEN, y + MARGEN, LADO - 2 * MARGEN, LADO - 2 * MARGEN) for n, (x, y, _) in MUESTRAS.items()}
ZONA_REF = (HOJA[0] + 60, HOJA[1] + 80, HOJA[2] - 120, HOJA[3] - 160)


def iluminacion():
    """Mapa L de luz: más fuerte arriba al centro y cae hacia las orillas (viñeta)."""
    w, h = 160, 100
    m = Image.new("L", (w, h))
    px = m.load()
    for j in range(h):
        for i in range(w):
            d = math.hypot((i - 70) / w, (j - 25) / h)
            px[i, j] = max(0, min(255, round(255 * (0.97 - 0.32 * d * d))))
    return m.resize((W, H), Image.BICUBIC)


def ruido(rnd, amp):
    """Imagen RGB de ruido uniforme 0..2·amp (se resta amp al sumarlo)."""
    bandas = [Image.frombytes("L", (W, H), rnd.randbytes(W * H)).point(lambda v: v * (2 * amp + 1) // 256) for _ in range(3)]
    return Image.merge("RGB", bandas)


def genera():
    rnd = random.Random(SEMILLA)
    img = Image.new("RGB", (W, H), (58, 57, 60))
    # sombras (desplazadas y difusas) sobre el fondo
    sombra = Image.new("L", (W, H), 0)
    ds = ImageDraw.Draw(sombra)
    for x, y, _ in MUESTRAS.values():
        ds.rectangle((x + 14, y + 16, x + LADO + 14, y + LADO + 16), fill=120)
    ds.rectangle((HOJA[0] + 10, HOJA[1] + 12, HOJA[0] + HOJA[2] + 10, HOJA[1] + HOJA[3] + 12), fill=70)
    sombra = sombra.filter(ImageFilter.GaussianBlur(12))
    img = Image.composite(Image.new("RGB", (W, H), (22, 21, 23)), img, sombra)
    d = ImageDraw.Draw(img)
    d.rectangle((HOJA[0], HOJA[1], HOJA[0] + HOJA[2], HOJA[1] + HOJA[3]), fill=(246, 246, 244))
    # muestras con líneas de capa (franjas de 5 px, 3 % más oscuras)
    for x, y, c in MUESTRAS.values():
        d.rectangle((x, y, x + LADO, y + LADO), fill=c)
        osc = tuple(round(v * 0.97) for v in c)
        for j in range(y, y + LADO, 5):
            d.line((x, j, x + LADO, j), fill=osc, width=2)
    # luz: degradado y tinte cálido (más rojo, menos azul)
    luz = iluminacion()
    tinte = Image.merge("RGB", [luz.point(lambda v, k=k: round(v * k)) for k in (1.0, 0.92, 0.78)])
    img = ImageChops.multiply(img, tinte)
    # reflejos: franja brillante en el rojo y mancha en el azul
    brillo = Image.new("L", (W, H), 0)
    db = ImageDraw.Draw(brillo)
    xr, yr, _ = MUESTRAS["PLA rojo"]
    db.polygon([(xr + 50, yr + 150), (xr + 68, yr + 150), (xr + 178, yr + 40), (xr + 160, yr + 40)], fill=255)
    xa, ya, _ = MUESTRAS["PLA azul"]
    db.ellipse((xa + 130, ya + 40, xa + 175, ya + 70), fill=255)
    brillo = brillo.filter(ImageFilter.GaussianBlur(5)).point(lambda v: min(255, v * 2))
    img = Image.composite(Image.new("RGB", (W, H), (255, 252, 246)), img, brillo)
    # ruido del sensor y un poco de desenfoque de lente
    img = ImageChops.add(img, ruido(rnd, 6), 1.0, -6).filter(ImageFilter.GaussianBlur(0.6))
    SALIDA.mkdir(exist_ok=True)
    ruta = SALIDA / "foto_ejemplo.jpg"
    img.save(ruta, quality=92, subsampling=0)
    return ruta


def mide(ruta):
    sys.path.insert(0, str(RAIZ / "tools"))
    import fcs
    lista = []
    for nombre, z in ZONAS.items():
        reg, _ = fcs.mide_foto(ruta, z, ZONA_REF, "papel", nombre)
        reg["date"], reg["time"] = "2026-12-21", "2026-12-21T12:00:00+00:00"  # fijas para que el archivo no cambie
        lista.append(reg)
        print(f"  {nombre}: {reg['hex']}  Lab {tuple(reg['lab'].values())}  avisos {len(reg['warnings'])}")
    for ext in ("json", "csv"):
        fcs.escribe(SALIDA / f"mediciones_ejemplo.{ext}", lista)
    print(f"{len(lista)} mediciones → ejemplos/mediciones_ejemplo.json y .csv")


if __name__ == "__main__":
    r = genera()
    print(f"{r.relative_to(RAIZ)}: {W}×{H}, semilla {SEMILLA}")
    print("zonas X,Y,W,H:", "; ".join(f"{n} {','.join(map(str, z))}" for n, z in ZONAS.items()), f"; hoja {','.join(map(str, ZONA_REF))}")
    if "--mide" in sys.argv:
        mide(r)
