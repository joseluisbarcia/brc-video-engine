// Caja fuerte de banco (estilo dibujos animados): cuerpo de acero, puerta redonda en la cara frontal con
// 6 cerrojos (las 6 piezas del prompt), volante de radios, dial y billetes asomando por la rendija.
// Escribe engine/assets/boveda.json. Geometría con el kit de Anatomy (MIT).
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "./iso-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const W = 1000, H = 1150;
const BOX = { x: -120, y: -90, w: 240, d: 180, r: 12 };
const Z0 = 22, ZT = 300;                    // body from plinth to top
const P = k.fitProjection([...k.boxCorners({ ...BOX, x: BOX.x - 14, y: BOX.y - 14, w: BOX.w + 28, d: BOX.d + 28 }, 0, ZT + 34)], W, H, { pad: 70, azimuth: 38 });
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (pts, style) => k.dotsSvg(pts, style);
const toward = k.towardViewer(P);
const FX = toward[0] > 0 ? BOX.x + BOX.w : BOX.x, FY = toward[1] > 0 ? BOX.y + BOX.d : BOX.y;
const sx = Math.sign(FX), sy = Math.sign(FY);
const INK = "#141518";

const out = [];
out.push(`<path class="iso-halo" d="${k.haloOf(BOX, 0, 16, P)}"/>`);
// plinth (wider, dark), body (steel), cornice (wider)
out.push(`<g class="steel-dark">${S(k.slabOf({ x: BOX.x - 12, y: BOX.y - 12, w: BOX.w + 24, d: BOX.d + 24, r: 8 }, 0, Z0, P, 8, 1), { tone: "mid" })}</g>`);
out.push(`<g class="steel">${S(k.slabOf(BOX, Z0, ZT - Z0, P, 10, 2), { tone: "mid" })}</g>`);
out.push(`<g class="band">${S(k.slabOf(k.insetPlan(BOX, -0.4), Z0 + 4, 8, P, 10), { tone: "hi", crease: "none" })}</g>`);
out.push(`<g class="steel-dark">${S(k.slabOf({ x: BOX.x - 10, y: BOX.y - 10, w: BOX.w + 20, d: BOX.d + 20, r: 10 }, ZT, 18, P, 8, 1), { tone: "mid" })}</g>`);
// rivet rows on both visible faces
const rv = [];
for (let i = 0; i < 12; i++) {
  const u = BOX.x + 12 + i * ((BOX.w - 24) / 11), v = BOX.y + 12 + i * ((BOX.d - 24) / 11);
  for (const z of [Z0 + 20, ZT - 14]) { rv.push(at([u, FY + sy * 0.6, z])); rv.push(at([FX + sx * 0.6, v, z])); }
}
out.push(D(rv, { size: 1.6, tone: "lo" }));
// side face: big brand plate + hinge-side reinforcement bars
out.push(k.faceTextSvg(k.sideMatrix([FX + sx * 0.8, sy > 0 ? BOX.y + 40 : BOX.y + BOX.d - 40], ZT - 40, P, "right"), "BANCO BRC", { size: 20, tone: "hi" }));
for (const z of [90, 160, 230]) out.push(L(k.lineOnTop([FX + sx * 0.6, BOX.y + 16], [FX + sx * 0.6, BOX.y + BOX.d - 16], z, P), { tone: "lo" }));

// ---- the door: drawn flat in face coordinates, mapped onto the front face
const DC = [0, FY + sy * 0.8], DZ = (Z0 + ZT) / 2 + 6;   // door centre (world)
const M = k.sideMatrix(DC, DZ, P, "left");
const R = 92;
const bills = [];
[[-150, 0], [-35, 0], [40, 0], [140, 0], [200, 0]].forEach(([ang], i) => {
  const a = (ang * Math.PI) / 180, x = Math.cos(a) * (R + 6), y = Math.sin(a) * (R + 6);
  bills.push(`<g class="bill" data-bill="${i}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)}) rotate(${(ang + 90 + (i % 2 ? 12 : -14)).toFixed(0)})">`
    + `<rect x="-26" y="-34" width="52" height="30" rx="3" fill="#7BC67E" stroke="${INK}" stroke-width="2.5"/>`
    + `<rect x="-20" y="-29" width="40" height="20" rx="2" fill="none" stroke="#3E8E4A" stroke-width="1.5"/>`
    + `<circle cx="0" cy="-19" r="6.5" fill="#BFE6C0" stroke="#3E8E4A" stroke-width="1.5"/>`
    + `<text x="0" y="-15.5" text-anchor="middle" font-family="BRC Display" font-size="10" fill="#2E6B38">€</text></g>`);
});
const bolts = [];
for (let i = 0; i < 6; i++) {
  const a = -Math.PI / 2 + (i * Math.PI) / 3;
  const x = Math.cos(a) * 70, y = Math.sin(a) * 70;
  bolts.push(`<g class="bolt" data-bolt="${i}" transform="translate(${x.toFixed(1)} ${y.toFixed(1)})">`
    + `<circle r="12" fill="#5c636d" stroke="${INK}" stroke-width="2.5"/>`
    + `<circle class="bolt-core" r="7" fill="#2b2f35" stroke="${INK}" stroke-width="2"/>`
    + `<text class="bolt-n" y="3.5" text-anchor="middle" font-family="BRC Display" font-size="10" fill="#9aa1aa">${i + 1}</text></g>`);
}
const spokes = [];
for (let i = 0; i < 6; i++) {
  const a = (i * Math.PI) / 3, x = Math.cos(a) * 44, y = Math.sin(a) * 44;
  spokes.push(`<line x1="0" y1="0" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="${INK}" stroke-width="9" stroke-linecap="round"/>`
    + `<line x1="0" y1="0" x2="${x.toFixed(1)}" y2="${y.toFixed(1)}" stroke="#c9ced4" stroke-width="5" stroke-linecap="round"/>`
    + `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="7" fill="#e7eaee" stroke="${INK}" stroke-width="2.5"/>`);
}
const ticks = [];
for (let i = 0; i < 24; i++) {
  const a = (i * Math.PI) / 12, r1 = 13, r2 = i % 6 === 0 ? 9 : 11;
  ticks.push(`<line x1="${(Math.cos(a) * r1).toFixed(1)}" y1="${(Math.sin(a) * r1).toFixed(1)}" x2="${(Math.cos(a) * r2).toFixed(1)}" y2="${(Math.sin(a) * r2).toFixed(1)}" stroke="${INK}" stroke-width="1"/>`);
}
out.push(`<g class="doorface" transform="${M}">`
  // dark opening + treasure behind the door
  + `<circle r="${R + 4}" fill="#1c1e22"/>`
  + `<g class="inside" opacity="0"><circle r="${R}" fill="#FFE27A"/><circle r="${R - 18}" fill="#FFD23F"/>`
  + `<rect x="-60" y="10" width="120" height="44" rx="6" fill="#7BC67E" stroke="${INK}" stroke-width="3"/><rect x="-46" y="-8" width="92" height="22" rx="5" fill="#8ED291" stroke="${INK}" stroke-width="3"/>`
  + `<circle cx="-30" cy="-30" r="12" fill="#F5B841" stroke="${INK}" stroke-width="3"/><circle cx="26" cy="-34" r="10" fill="#F5B841" stroke="${INK}" stroke-width="3"/></g>`
  + `<g class="bills">${bills.join("")}</g>`
  // the door itself (swings open from the left hinge)
  + `<g class="door">`
  + `<circle r="${R + 10}" fill="#3a3f46" stroke="${INK}" stroke-width="4"/>`
  + `<circle r="${R}" fill="#8c949e" stroke="${INK}" stroke-width="4"/>`
  + `<circle r="${R - 8}" fill="none" stroke="#b9c0c8" stroke-width="3"/>`
  + `<circle r="${R - 30}" fill="#9aa2ac" stroke="${INK}" stroke-width="3"/>`
  + `<rect x="${-R - 22}" y="-52" width="22" height="30" rx="4" fill="#5c636d" stroke="${INK}" stroke-width="3"/><rect x="${-R - 22}" y="22" width="22" height="30" rx="4" fill="#5c636d" stroke="${INK}" stroke-width="3"/>`
  + bolts.join("")
  + `<g class="wheel">${spokes.join("")}<circle r="16" fill="#e7eaee" stroke="${INK}" stroke-width="3"/><circle r="7" fill="#7C5CFF" stroke="${INK}" stroke-width="2.5"/></g>`
  + `<g transform="translate(58 -52)"><circle r="17" fill="#2b2f35" stroke="${INK}" stroke-width="3"/><circle r="14" fill="#e7eaee" stroke="${INK}" stroke-width="1.5"/><g class="dial">${ticks.join("")}<line x1="0" y1="0" x2="0" y2="-11" stroke="#E5484D" stroke-width="2.5"/></g></g>`
  + `</g></g>`);

const svg = k.figureSvg({ width: W, height: H, label: "Caja fuerte de banco", body: out });
writeFileSync(join(HERE, "..", "assets", "boveda.json"), JSON.stringify({ svg, W, H, center: at([0, FY, DZ]), body: at([0, 0, ZT / 2]) }));
console.log("boveda ok", at([0, FY, DZ]).map(Math.round));
