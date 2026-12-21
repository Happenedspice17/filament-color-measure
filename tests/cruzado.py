#!/usr/bin/env python3
"""Chequeo cruzado: app/color.js (node) y tools/fcs.py deben dar el mismo HEX, Lab, avisos y CSV con los mismos píxeles.

Uso: python3 tests/cruzado.py   (necesita node y Pillow; usa ejemplos/foto_ejemplo.jpg y sus zonas)
"""
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "tools"))
import fcs  # noqa: E402
import foto_ejemplo as fe  # noqa: E402

NODE = r"""
const F = require(process.argv[1]);
const d = JSON.parse(require("fs").readFileSync(0, "utf8"));
const datos = (px) => { const a = new Uint8ClampedArray(px.length * 4);
  px.forEach((p, i) => { a.set(p, i * 4); a[i * 4 + 3] = 255; }); return [a, px.map((_, i) => i)]; };
const ar = F.analiza(...datos(d.ref));
const out = d.muestras.map((px) => { const am = F.analiza(...datos(px)); const m = F.mide(am, ar.ok ? ar : null, "papel");
  return { hex: m.hex, lab: m.lab, avisos: F.avisos(am, ar, m, "papel").map((a) => a.texto) }; });
process.stdout.write(JSON.stringify({ out, csv: F.aCSV(d.csv) }));
"""


def main():
    foto = RAIZ / "ejemplos" / "foto_ejemplo.jpg"
    if not foto.exists():
        fe.genera()
    img, k, _ = fcs.abre_foto(foto)
    W, H = img.size
    px = lambda z: fcs.pixeles(img, fcs.escala(z, k, W, H))  # noqa: E731
    ref = px(fe.ZONA_REF)
    muestras = [px(z) for z in fe.ZONAS.values()]
    meds = [{"name": n, "hex": "#C83232", "rgb": {"r": 200, "g": 50, "b": 50}, "lab": {"l": 45.0, "a": -5.5, "b": 33.4},
             "date": "2026-01-01"} for n in ("PLA, rojo", '=CMD "malo"', "-azul", "@x", "\tTab", "\rCR", "a;b", "línea\nnueva")]
    entrada = json.dumps({"ref": ref, "muestras": muestras, "csv": meds})
    r = subprocess.run(["node", "-e", NODE, str(RAIZ / "app" / "color.js")], input=entrada, capture_output=True,
                       text=True, encoding="utf-8", check=True)
    js = json.loads(r.stdout)
    ar = fcs.analiza(ref)
    fallas = 0
    for nombre, pxm, j in zip(fe.ZONAS, muestras, js["out"]):
        am = fcs.analiza(pxm)
        m = fcs.mide_lin(am, ar if ar["ok"] else None, "papel")
        av = [t for _, t in fcs.avisos(am, ar, m, "papel")]
        igual = m["hex"] == j["hex"] and m["lab"] == j["lab"] and av == j["avisos"]
        fallas += not igual
        print(f"{'ok  ' if igual else 'FALLA'} {nombre}: py {m['hex']} {tuple(m['lab'].values())} · js {j['hex']} {tuple(j['lab'].values())}")
    csv_igual = fcs.a_csv(meds) == js["csv"]
    fallas += not csv_igual
    print(f"{'ok  ' if csv_igual else 'FALLA'} CSV idéntico ({len(meds)} nombres con fórmulas, comas y saltos)")
    print("Cruzado: todo igual" if not fallas else f"Cruzado: {fallas} diferencias")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
