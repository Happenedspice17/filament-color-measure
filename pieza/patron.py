#!/usr/bin/env python3
"""Pieza patrón de Filament Color Scanner: tablero con 8 lugares numerados y una ventana para la referencia blanca.

Fuente CAD paramétrica (CadQuery). Cambia las medidas de abajo y corre:
    python3 pieza/patron.py            # STL + STEP + vistas en pieza/salida/
Necesita: python3 -m pip install cadquery trimesh matplotlib
"""
from pathlib import Path

import cadquery as cq

SAL = Path(__file__).resolve().parent / "salida"

# ---------------- medidas (mm) ----------------
LARGO, ANCHO, ALTO = 140.0, 72.0, 3.0    # tablero
RADIO = 4.0                               # esquinas redondeadas
COLS, FILAS = 4, 2                        # lugares para muestras
LADO_MUESTRA = 20.0                       # muestra cuadrada
HOLGURA = 0.3                             # por lado: el hueco mide 20.6
PROF_HUECO = 1.6                          # la muestra de 2.4 sobresale 0.8 para tomarla
HOYO_EMPUJE = 6.0                         # hoyo pasante para sacar la muestra desde abajo
SEP = 5.0                                 # entre huecos
MARGEN = 6.0
TEXTO_ALTO, TEXTO_PROF = 5.0, 0.6         # números grabados
REF_ANCHO, REF_LARGO, REF_PROF = 24.0, 58.0, 0.8   # ventana de referencia (tarjeta gris o papel)
MUESTRA_ESPESOR, MUESTRA_HOYO = 2.4, 4.0  # muestra suelta


def _caja(x, y, w, h, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).rect(w, h).extrude(z1 - z0)


def _texto(txt, x, y, alto):
    return (cq.Workplane("XY").workplane(offset=ALTO - TEXTO_PROF)
            .center(x, y).text(txt, alto, TEXTO_PROF + 0.2, kind="bold", halign="center", valign="center"))


def tablero():
    t = cq.Workplane("XY").box(LARGO, ANCHO, ALTO, centered=(True, True, False)).edges("|Z").fillet(RADIO)
    hueco = LADO_MUESTRA + 2 * HOLGURA
    ancho_rejilla = COLS * hueco + (COLS - 1) * SEP
    x0 = -LARGO / 2 + MARGEN + hueco / 2
    y_txt0 = ANCHO / 2 - MARGEN + 1.0 - TEXTO_ALTO / 2
    paso_y = TEXTO_ALTO + 2.0 + hueco + 4.0
    centros, n = [], 1
    for f in range(FILAS):
        y_txt = y_txt0 - f * paso_y
        y_c = y_txt - TEXTO_ALTO / 2 - 2.0 - hueco / 2
        for c in range(COLS):
            x = x0 + c * (hueco + SEP)
            centros.append((x, y_c))
            t = t.cut(_caja(x, y_c, hueco, hueco, ALTO - PROF_HUECO, ALTO + 1))
            t = t.cut(cq.Workplane("XY").workplane(offset=-1).center(x, y_c).circle(HOYO_EMPUJE / 2).extrude(ALTO + 2))
            t = t.cut(_texto(str(n), x, y_txt, TEXTO_ALTO))
            n += 1
    xr = -LARGO / 2 + MARGEN + ancho_rejilla + MARGEN + REF_ANCHO / 2
    yr = -3.0
    t = t.cut(_caja(xr, yr, REF_ANCHO, REF_LARGO, ALTO - REF_PROF, ALTO + 1))
    t = t.cut(cq.Workplane("XY").workplane(offset=ALTO - REF_PROF - 0.6).center(xr, yr - REF_LARGO / 2).circle(5).extrude(2))
    t = t.cut(_texto("REF", xr, ANCHO / 2 - MARGEN - 1.5, TEXTO_ALTO * 0.8))
    return t, centros, xr


def muestra():
    m = (cq.Workplane("XY").box(LADO_MUESTRA, LADO_MUESTRA, MUESTRA_ESPESOR, centered=(True, True, False))
         .edges("|Z").fillet(1.5).faces(">Z").edges().chamfer(0.3))
    d = LADO_MUESTRA / 2 - 3.2
    return m.cut(cq.Workplane("XY").workplane(offset=-1).center(d, d).circle(MUESTRA_HOYO / 2).extrude(MUESTRA_ESPESOR + 2))


def vista(stl, png, titulo):
    """Vista desde arriba: las caras que miran hacia arriba, más oscuras mientras más hondas."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    import trimesh
    from matplotlib.collections import PolyCollection

    m = trimesh.load(stl)
    arriba = m.face_normals[:, 2] > 0.5
    tri = m.vertices[m.faces[arriba]]
    z = tri[:, :, 2].mean(axis=1)
    orden = np.argsort(z)
    zmax = m.bounds[1][2]
    prof = np.clip((zmax - z[orden]) / max(zmax, 1e-6), 0, 1)
    gris = np.array([0.78, 0.80, 0.83])[None, :] * (1 - 0.75 * prof[:, None])
    lo, hi = m.bounds
    ancho = hi[0] - lo[0]
    alto = hi[1] - lo[1]
    fig, ax = plt.subplots(figsize=(8, 8 * alto / ancho + 0.9), dpi=160)
    pc = PolyCollection(tri[orden][:, :, :2], facecolors=gris, edgecolors=gris, linewidths=0.2)
    ax.add_collection(pc)
    ax.set_xlim(lo[0] - 3, hi[0] + 3); ax.set_ylim(lo[1] - 3, hi[1] + 3)
    ax.set_aspect("equal"); ax.set_axis_off()
    ax.set_title(titulo, fontsize=12)
    fig.tight_layout()
    fig.savefig(png, facecolor="white")
    plt.close(fig)


def main():
    SAL.mkdir(parents=True, exist_ok=True)
    t, centros, xr = tablero()
    m = muestra()
    for obj, nombre in ((t, "tablero_patron"), (m, "muestra_20mm")):
        cq.exporters.export(obj, str(SAL / f"{nombre}.stl"), tolerance=0.02, angularTolerance=0.1)
        cq.exporters.export(obj, str(SAL / f"{nombre}.step"))
    vista(SAL / "tablero_patron.stl", SAL / "tablero_patron.png", "Tablero patrón · 140 × 72 × 3 mm · vista desde arriba")
    vista(SAL / "muestra_20mm.stl", SAL / "muestra_20mm.png", "Muestra · 20 × 20 × 2.4 mm")
    import trimesh
    for n in ("tablero_patron", "muestra_20mm"):
        s = trimesh.load(SAL / f"{n}.stl")
        print(f"{n}: {s.extents.round(2).tolist()} mm, cerrada={s.is_watertight}, volumen={s.volume / 1000:.2f} cm³, ~{s.volume / 1000 * 1.24:.1f} g PLA (100 %)")
    print("Lugares (centro, mm):", [(round(x, 1), round(y, 1)) for x, y in centros], "· referencia x =", round(xr, 1))


if __name__ == "__main__":
    main()
