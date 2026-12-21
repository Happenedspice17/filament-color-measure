// Pruebas de la matemática de color: node tests/color.test.js
const F = require("../app/color.js");
let fallas = 0;
const ok = (cond, msg) => { if (!cond) { fallas++; console.log("FALLA:", msg); } else console.log("ok  ", msg); };
const dE = (p, q) => Math.hypot(p.l - q.l, p.a - q.a, p.b - q.b);

// 1) Conversión conocida: blanco, negro, rojo sRGB
ok(Math.abs(F.rgbToLab({ r: 255, g: 255, b: 255 }).l - 100) < 0.01, "blanco L=100");
ok(Math.abs(F.rgbToLab({ r: 0, g: 0, b: 0 }).l) < 0.01, "negro L=0");
const rojo = F.rgbToLab({ r: 255, g: 0, b: 0 });
ok(Math.abs(rojo.l - 53.24) < 0.1 && Math.abs(rojo.a - 80.09) < 0.2 && Math.abs(rojo.b - 67.2) < 0.2, "rojo sRGB = Lab(53.2, 80.1, 67.2)");
ok(F.toHex({ r: 200, g: 50, b: 50 }) === "#C83232" && F.fromHex("#c83232").g === 50, "HEX ida y vuelta");

// 2) Foto sintética: luz cálida (ganancias 1.15, 1.0, 0.72) y exposición 0.8, con reflejos y ruido
const W = 200, H = 100, data = new Uint8ClampedArray(W * H * 4);
const luz = [1.15 * 0.8, 1.0 * 0.8, 0.72 * 0.8];
const real = { r: 40, g: 120, b: 200 };                          // color verdadero del filamento
const papel = F.labToLin(95, 0, 0);                              // hoja blanca
let semilla = 7; const azar = () => ((semilla = (semilla * 16807) % 2147483647) / 2147483647);
for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
  const i = (y * W + x) * 4;
  let lin = x < 100 ? [F.LIN[real.r], F.LIN[real.g], F.LIN[real.b]] : papel.slice();
  lin = lin.map((v, c) => v * luz[c] * (1 + (azar() - 0.5) * 0.06));
  if (x < 100 && azar() < 0.06) lin = [1, 1, 1];                 // 6 % de reflejos quemados
  if (x < 100 && azar() < 0.05) lin = lin.map((v) => v * 0.3);   // 5 % de sombra
  data[i] = F.toGam(lin[0]); data[i + 1] = F.toGam(lin[1]); data[i + 2] = F.toGam(lin[2]); data[i + 3] = 255;
}
const zona = (x0, x1) => { const o = []; for (let y = 10; y < 90; y++) for (let x = x0; x < x1; x++) o.push(y * W + x); return o; };
const am = F.analiza(data, zona(10, 90)), ar = F.analiza(data, zona(110, 190));
const sin = F.mide(am, null), con = F.mide(am, ar, "papel");
const verdad = F.rgbToLab(real);
console.log("  verdad", F.toHex(real), "sin corregir", sin.hex, "corregido", con.hex);
ok(dE(con.lab, verdad) < 2, `con referencia ΔE76 < 2 (fue ${dE(con.lab, verdad).toFixed(2)})`);
ok(dE(sin.lab, verdad) > 5, `sin referencia se aleja (ΔE76 ${dE(sin.lab, verdad).toFixed(2)})`);
ok(am.quemados > 0.04, "detecta reflejos quemados");
ok(F.avisos(am, ar, con, "papel").some((a) => /reflejos/.test(a.texto)), "avisa de reflejos");
ok(F.avisos(am, null, sin, "papel").some((a) => /Sin referencia/.test(a.texto)), "avisa cuando no hay referencia");

// 3) Exportación
const meds = [{ name: "PLA Rojo, mate", hex: "#C83232", rgb: { r: 200, g: 50, b: 50 }, lab: { l: 45.2, a: 55.1, b: 33.4 }, date: "2026-01-01" },
              { name: '=CMD "malo"', hex: "#000000", rgb: { r: 0, g: 0, b: 0 }, lab: { l: 0, a: 0, b: 0 }, date: "2026-01-02" }];
const csv = F.aCSV(meds);
const filas = csv.replace(/^\uFEFF/, "").trim().split("\r\n");
ok(filas[0] === "Nombre,HEX,R,G,B,L,a,b,Fecha", "CSV encabezado");
ok(filas[1] === '"PLA Rojo, mate",#C83232,200,50,50,45.2,55.1,33.4,2026-01-01', "CSV fila con coma entrecomillada");
ok(filas[2].startsWith(`"'=CMD ""malo"""`), "CSV neutraliza fórmulas y comillas");
const js = JSON.parse(F.aJSON(meds));
ok(js.project === "Filament Color Scanner" && js.measurements.length === 2 && js.measurements[0].rgb.r === 200, "JSON estructura");
const vuelta = F.deJSON(F.aJSON(meds));
ok(vuelta[0].hex === "#C83232" && vuelta[1].name === '=CMD "malo"', "JSON se reimporta igual");
ok(F.deJSON('{"measurements":[{"name":"x","hex":"#112233"}]}')[0].lab.l > 0, "importa solo con HEX y calcula Lab");

console.log(fallas ? `\n${fallas} pruebas fallaron` : "\nTodas las pruebas pasaron");
process.exit(fallas ? 1 : 0);
