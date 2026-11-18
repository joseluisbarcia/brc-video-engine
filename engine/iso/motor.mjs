// Motor cohete isométrico (tema oscuro) en 4 piezas que se separan y se vuelven a montar.
// Piezas, de arriba abajo: turbobomba, inyector, cámara y tobera. Debajo de la tobera va la llama (HTML).
// Escribe engine/assets/motor.json: { svg, W, H, parts: [{id, dx, dy}], exit: [x, y], exitW }
// Geometría con el kit de Anatomy (MIT).
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "./iso-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const W = 900, H = 1250;
// exploded offsets along z (units) and sideways (x units) per part
const PARTS = [
  // id, z0, z1, explode dz, explode dx
  ["tobera", 0, 112, -40, 0],
  ["camara", 112, 176, 10, -95],
  ["inyector", 176, 196, 40, 105],
  ["bomba", 196, 290, 70, -60],
];
const P = k.fitProjection([...k.boxCorners({ x: -110, y: -110, w: 220, d: 220 }, -80, 400)], W, H, { pad: 20, azimuth: 40 });
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (pts, style) => k.dotsSvg(pts, style);
const zUnit = k.screenRise(1, P);
const ax = k.axisVector(P, [1, 0, 0]);

function tobera() {
  const out = [];
  const N = 9, z0 = 0, z1 = 112;
  // bell: drawn from the exit (bottom, wide) up to the throat (narrow); upper rings overlap lower ones
  for (let i = 0; i < N; i++) {
    const t = i / (N - 1);
    const r = 26 + 36 * Math.pow(1 - t, 1.7);
    const z = z0 + (z1 - z0) * (i / N);
    out.push(S(k.cylinder(0, 0, r, z, (z1 - z0) / N + 0.6, P, 48, 0), { tone: i === 0 ? "hi" : "mid", crease: "none" }));
  }
  out.push(L(k.ring(0, 0, 62, 0.4, P, 48), { tone: "hi" }));
  // cooling tubes: lines down the bell
  for (let a = -0.9; a <= 0.9; a += 0.3) {
    const pts = [];
    for (let i = 0; i <= 10; i++) {
      const t = i / 10, r = 26 + 36 * Math.pow(1 - t, 1.7) + 0.4, z = 112 * t;
      pts.push([Math.cos(a + Math.PI / 4) * r, Math.sin(a + Math.PI / 4) * r, z]);
    }
    out.push(L(k.pathOf(pts.map(at)), { tone: "faint" }));
  }
  return out.join("");
}
function camara() {
  const out = [];
  out.push(S(k.cylinder(0, 0, 30, 112, 64, P, 48, 0.8), { tone: "mid" }));
  for (const z of [124, 150, 168]) out.push(L(k.ring(0, 0, 30.4, z, P, 48), { tone: "lo" }));
  // side manifold
  out.push(S(k.cylinder(40, 10, 8, 130, 34, P, 24, 0.4), { tone: "hi" }));
  out.push(k.wireSvg(at([32, 8, 160]), at([40, 10, 164]), { tone: "mid" }));
  out.push(D([at([22, 22, 140]), at([22, 22, 158])], { size: 0.8 }));
  return out.join("");
}
function inyector() {
  const out = [];
  out.push(S(k.cylinder(0, 0, 46, 176, 20, P, 56, 1), { tone: "mid" }));
  const bolts = [];
  for (let i = 0; i < 16; i++) { const a = (i / 16) * Math.PI * 2; bolts.push(at([Math.cos(a) * 40, Math.sin(a) * 40, 196])); }
  out.push(D(bolts, { size: 0.9 }));
  out.push(L(k.ring(0, 0, 32, 196, P, 48), { tone: "lo" }));
  return out.join("");
}
function bomba() {
  const out = [];
  out.push(S(k.cylinder(0, 0, 24, 196, 60, P, 48, 0.8), { tone: "mid" }));
  out.push(S(k.cylinder(0, 0, 16, 256, 34, P, 40, 0.8), { tone: "hi", lit: true }));
  out.push(L(k.knurl(0, 0, 24, 206, 246, 30, P), { tone: "lo" }));
  // two side pumps with pipes down to the injector
  for (const [x, y] of [[-46, 18], [44, -22]]) {
    out.push(S(k.cylinder(x, y, 13, 214, 46, P, 32, 0.6), { tone: "hi" }));
    out.push(L(k.ring(x, y, 13.3, 236, P, 32), { tone: "lo" }));
    out.push(k.wireSvg(at([x * 0.8, y * 0.8, 214]), at([x * 0.55, y * 0.55, 198]), { tone: "mid", size: 1.6 }));
    out.push(k.wireSvg(at([x * 0.75, y * 0.75, 252]), at([x * 0.4, y * 0.4, 262]), { tone: "mid", size: 1.6 }));
  }
  out.push(D([at([0, 0, 290])], { size: 1.4, pulse: true }));
  return out.join("");
}
const build = { tobera, camara, inyector, bomba };
const groups = [], parts = [];
for (const [id, z0, z1, dz, dx] of PARTS) {
  groups.push(`<g data-part="${id}">${build[id]()}</g>`);
  parts.push({ id, dx: dx * ax[0], dy: -dz * zUnit + dx * ax[1] });
}
const exit = at([0, 0, 0]);
const exitW = Math.abs(at([62, 0, 0])[0] - at([-62, 0, 0])[0]);
const svg = k.figureSvg({ width: W, height: H, label: "Motor de Claude", body: groups });
writeFileSync(join(HERE, "..", "assets", "motor.json"), JSON.stringify({ svg, W, H, parts, exit, exitW }));
console.log("motor ok", JSON.stringify(parts.map((p) => [p.id, Math.round(p.dx), Math.round(p.dy)])), "exit", exit.map(Math.round), "exitW", Math.round(exitW));
