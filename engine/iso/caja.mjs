// Caja fuerte de las 6 piezas de un prompt: 6 pernos que caen en su agujero; con los 6 la rueda gira y la puerta se abre.
// Escribe engine/assets/caja.json. Geometría con el kit de Anatomy (MIT).
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "./iso-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const W = 1000, H = 1100;
const BOX = { x: -110, y: -110, w: 220, d: 220, r: 10 };
const ZT = 110;                 // top of the safe
const DOOR_R = 72, RIM_R = 80, PIN_R = 92, PIN_H = 34, LIFT = 120;
const NAMES = ["ROL", "CONTEXTO", "TAREA", "EJEMPLO", "FORMATO", "LÍMITES"];

const P = k.fitProjection([...k.boxCorners(BOX, -14, ZT + LIFT + PIN_H + 10)], W, H, { pad: 30, azimuth: 45 });
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (pts, style) => k.dotsSvg(pts, style);
const zUnit = k.screenRise(1, P);
const toward = k.towardViewer(P);
const FX = toward[0] > 0 ? BOX.x + BOX.w : BOX.x, FY = toward[1] > 0 ? BOX.y + BOX.d : BOX.y;
const sx = Math.sign(FX), sy = Math.sign(FY);
const ang = (i) => -Math.PI / 2 + (i * Math.PI * 2) / 6 + Math.PI / 6;
const pinAt = (i) => [Math.cos(ang(i)) * PIN_R, Math.sin(ang(i)) * PIN_R];

const out = [];
out.push(`<path class="iso-halo" d="${k.haloOf(BOX, -14, 8, P)}"/>`);
for (const [x, y] of k.corners(BOX, 22)) out.push(S(k.cylinder(x, y, 11, -14, 14, P, 28), { tone: "lo" }));
// body: rim, purple band, body
out.push(S(k.slabOf(BOX, 0, 6, P, 8, 0.8), { tone: "mid" }));
out.push(`<g class="band">${S(k.slabOf(k.insetPlan(BOX, -0.4), 6, 6, P, 8), { tone: "hi", crease: "none" })}</g>`);
out.push(S(k.slabOf(BOX, 12, ZT - 12, P, 8, 1.6), { tone: "mid" }));
// side details: hinge blocks, label plate, dial, bolts heads
out.push(S(k.slabOf({ x: BOX.x + 30, y: FY - (sy > 0 ? 0 : 8), w: 60, d: 8, r: 2 }, 40, 26, P, 3, 0.6), { tone: "lo" }));
out.push(k.faceTextSvg(k.sideMatrix([BOX.x + 36, FY + sy * 8.6], 60, P, sy > 0 ? "right" : "left"), "BRC", { size: 14, tone: "hi" }));
out.push(L(k.sideRing([FX + sx * 0.5, 30, 60], 18, "x", P, 32), { tone: "hi" }));
out.push(L(k.sideRing([FX + sx * 0.5, 30, 60], 12, "x", P, 28), { tone: "lo" }));
out.push(D([at([FX + sx * 0.6, 30, 60])], { size: 2 }));
const rivets = [];
for (let i = 0; i < 9; i++) { rivets.push(at([BOX.x + 14 + i * 24, FY + sy * 0.6, 22])); rivets.push(at([FX + sx * 0.6, BOX.y + 14 + i * 24, 22])); }
out.push(D(rivets, { size: 0.9, tone: "lo" }));
// top plate: screws, ticks ring, the door frame and the six holes
out.push(L(k.planOutline(k.insetPlan(BOX, 8), ZT, P), { tone: "lo" }));
const sc = k.corners(BOX, 16);
out.push(L(sc.map(([x, y]) => k.ring(x, y, 4, ZT, P, 16)).join(""), { tone: "lo" }));
out.push(D(sc.map(([x, y]) => at([x, y, ZT])), { size: 0.8 }));
out.push(L(k.ring(0, 0, RIM_R + 26, ZT, P, 96), { tone: "faint" }));
const tk = k.radialTicks(0, 0, RIM_R + 26, 60, 5, ZT, [3, 7], P);
out.push(L(tk.minor, { tone: "lo" }), L(tk.major, { tone: "mid" }));
out.push(S(k.cylinder(0, 0, RIM_R, ZT - 3, 3, P, 96, 0.6), { tone: "lo", flat: true }));
const holes = [];
for (let i = 0; i < 6; i++) {
  const [x, y] = pinAt(i);
  holes.push(`<g class="hole" data-hole="${i}">${S(k.cylinder(x, y, 9, ZT - 2, 2, P, 28), { tone: "lo", flat: true })}${L(k.ring(x, y, 12, ZT, P, 28), { tone: "mid" })}</g>`);
}
out.push(holes.join(""));
// light inside (shown when the door opens)
out.push(`<g class="vault-light">${S(k.cylinder(0, 0, DOOR_R - 4, ZT - 2.5, 0.5, P, 64), { tone: "hi", flat: true })}</g>`);
// the door: thick disc + wheel with spokes + hub (lifts when it opens)
const door = [];
door.push(S(k.cylinder(0, 0, DOOR_R, ZT, 14, P, 96, 1.2), { tone: "hi" }));
door.push(L(k.ring(0, 0, DOOR_R - 8, ZT + 14, P, 96), { tone: "lo" }));
door.push(L(k.ring(0, 0, DOOR_R - 12, ZT + 14, P, 96), { tone: "faint" }));
door.push(D([...Array(12)].map((_, i) => at([Math.cos(i * Math.PI / 6) * (DOOR_R - 4), Math.sin(i * Math.PI / 6) * (DOOR_R - 4), ZT + 14])), { size: 0.9 }));
const wheel = [];
wheel.push(L(k.ring(0, 0, 40, ZT + 22, P, 64), { tone: "hi" }));
wheel.push(L(k.ring(0, 0, 36, ZT + 22, P, 64), { tone: "lo" }));
for (let i = 0; i < 6; i++) {
  const a = i * Math.PI / 3;
  wheel.push(L(k.lineOnTop([0, 0], [Math.cos(a) * 38, Math.sin(a) * 38], ZT + 22, P), { tone: "hi" }));
  wheel.push(D([at([Math.cos(a) * 46, Math.sin(a) * 46, ZT + 22])], { size: 3.2, tone: "hi" }));
}
door.push(S(k.cylinder(0, 0, 8, ZT + 14, 8, P, 32), { tone: "mid" }));
door.push(`<g class="wheel">${wheel.join("")}</g>`);
door.push(S(k.cylinder(0, 0, 11, ZT + 22, 6, P, 32, 1.5), { tone: "hi" }));
out.push(`<g class="door">${door.join("")}</g>`);
// the six pins, drawn back to front, each in its own group (starts up high, drops into its hole)
const order = [...Array(6).keys()].sort((a, b) => k.depthOf([...pinAt(a), ZT], P) - k.depthOf([...pinAt(b), ZT], P));
const pins = [];
for (const i of order) {
  const [x, y] = pinAt(i);
  out.push(`<g class="pin" data-pin="${i}">${S(k.cylinder(x, y, 8, ZT - 2, PIN_H, P, 32, 1.2), { tone: "hi" })}${S(k.cylinder(x, y, 11, ZT - 2 + PIN_H, 4, P, 32, 1), { tone: "hi" })}${L(k.knurl(x, y, 11, ZT - 2 + PIN_H, ZT + 2 + PIN_H, 24, P), { tone: "lo" })}</g>`);
}
for (let i = 0; i < 6; i++) {
  const [x, y] = pinAt(i);
  pins.push({ i, name: NAMES[i], top: at([x, y, ZT + PIN_H + 4]), base: at([x, y, ZT]) });
}
const svg = k.figureSvg({ width: W, height: H, label: "Caja fuerte de las 6 piezas de un prompt", body: out });
writeFileSync(join(HERE, "..", "assets", "caja.json"), JSON.stringify({ svg, W, H, zUnit, pins, hub: at([0, 0, ZT + 22]), doorLift: -LIFT * zUnit }));
console.log("caja ok", W, H, zUnit.toFixed(2));
