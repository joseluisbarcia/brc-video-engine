// La máquina de reels de BRC: torre isométrica de 6 módulos que se despieza y se vuelve a montar.
// Escribe engine/assets/maquina.json: { svg, mods: [{id, name, dy, lidDy, label:[x,y]}], phone:[x,y] }
// Geometría con el kit de Anatomy (MIT, github.com/wheresryan22/anatomy).
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as k from "./iso-kit.mjs";

const HERE = dirname(fileURLToPath(import.meta.url));
const W = 960, H = 1500;
const PLAN = { x: -60, y: -60, w: 120, d: 120, r: 7 };
const GAP = 46, LID_GAP = 20;
// id, name, z0, height
const MODS = [
  ["horno", "Render y salida", 0, 66],
  ["control", "Control de calidad", 66, 38],
  ["subs", "Subtítulos", 104, 38],
  ["motor", "Motor de animación", 142, 56],
  ["voz", "Voz", 198, 38],
  ["tolva", "Guion", 236, 44],
];
const TOP = 236 + 44 + 34;
const EXPLODED_TOP = TOP + GAP * 5 + LID_GAP;

const P = k.fitProjection(
  [...k.boxCorners(PLAN, -10, EXPLODED_TOP), [PLAN.x, PLAN.y + PLAN.d + 70, 20], [PLAN.x + PLAN.w + 40, 0, 0]],
  W, H, { pad: 30, azimuth: 40 },
);
const at = (p) => k.iso(p, P);
const S = (paths, style) => k.solidSvg(paths, style);
const L = (d, style) => k.lineSvg(d, style);
const D = (pts, style) => k.dotsSvg(pts, style);
const inset = (p, n) => k.insetPlan(p, n);
const toward = k.towardViewer(P);           // which side faces we see
const FX = toward[0] > 0 ? PLAN.x + PLAN.w : PLAN.x;   // visible x face
const FY = toward[1] > 0 ? PLAN.y + PLAN.d : PLAN.y;   // visible y face
const sx = Math.sign(FX), sy = Math.sign(FY);

let NUM = 0;
function body(z0, h, tone = "mid") {
  const out = [];
  // bottom rim, accent band (BRC purple), then the body: drawn bottom to top so the band shows only its sides
  out.push(S(k.slabOf(PLAN, z0, 3, P, 8, 0.6), { tone }));
  out.push(`<g class="band">${S(k.slabOf(k.insetPlan(PLAN, -0.3), z0 + 3, 4, P, 8), { tone: "hi", crease: "none" })}</g>`);
  out.push(S(k.slabOf(PLAN, z0 + 7, h - 13, P, 8, 1.2), { tone }));
  NUM += 1;
  out.push(k.faceTextSvg(k.sideMatrix([FX + sx * 0.6, PLAN.y + PLAN.d - 22 * (sy > 0 ? 1 : 0) + (sy > 0 ? 0 : 8)], z0 + h - 12, P, sx > 0 ? "right" : "left"), "0" + NUM, { size: 9, tone: "mid" }));
  // seams and screws on the visible faces
  out.push(L(k.lineOnTop([PLAN.x + 6, FY], [PLAN.x + PLAN.w - 6, FY], z0 + 5, P), { tone: "faint" }));
  out.push(L(k.lineOnTop([FX, PLAN.y + 6], [FX, PLAN.y + PLAN.d - 6], z0 + 5, P), { tone: "faint" }));
  out.push(D([at([PLAN.x + 8, FY, z0 + h - 12]), at([PLAN.x + PLAN.w - 8, FY, z0 + h - 12]), at([FX, PLAN.y + 8, z0 + h - 12]), at([FX, PLAN.y + PLAN.d - 8, z0 + h - 12])], { size: 0.5 }));
  return out.join("");
}
function lid(z0) {   // top plate, 6 tall, separates in the explode
  const out = [];
  out.push(S(k.slabOf(inset(PLAN, 1), z0, 6, P, 8, 1), { tone: "mid" }));
  out.push(L(k.planOutline(inset(PLAN, 7), z0 + 6, P), { tone: "lo" }));
  const sc = k.corners(PLAN, 9);
  out.push(L(sc.map(([x, y]) => k.ring(x, y, 2.4, z0 + 6, P, 16)).join(""), { tone: "lo" }));
  out.push(D(sc.map(([x, y]) => at([x, y, z0 + 6])), { size: 0.55 }));
  return out.join("");
}
const faceX = (y, z) => [FX + sx * 0.4, y, z];
const faceY = (x, z) => [x, FY + sy * 0.4, z];

// ---- modules ----
function horno(z0, h) {
  const out = [];
  for (const [x, y] of k.corners(PLAN, 12)) out.push(S(k.cylinder(x, y, 7, z0 - 10, 10, P, 24), { tone: "lo" }));
  out.push(body(z0, h, "mid"));
  // oven door on the y face with a glowing window
  const door = { x: -44, y: FY - (sy > 0 ? 0 : 6), w: 60, d: 6, r: 2 };
  out.push(S(k.slabOf(door, z0 + 10, 40, P, 3, 0.6), { tone: "hi" }));
  out.push(`<g class="oven-glow">${S(k.slabOf({ x: -38, y: door.y + (sy > 0 ? 3.5 : -0.5), w: 48, d: 3, r: 1 }, z0 + 18, 22, P, 2), { tone: "lo", flat: true })}</g>`);
  out.push(S(k.cylinder(door.x + door.w + 8, FY + sy * 3, 3, z0 + 28, 4, P, 16), { tone: "mid" }));
  const vents = [];
  for (let i = 0; i < 7; i++) for (let j = 0; j < 2; j++) vents.push(at(faceX(-46 + i * 7, z0 + 48 + j * 6)));
  out.push(D(vents, { size: 1, tone: "lo" }));
  // output tray on the x face
  const tray = { x: FX - (sx > 0 ? 0 : 56), y: -34, w: 56, d: 68, r: 3 };
  out.push(S(k.slabOf(tray, z0 + 14, 4, P, 4, 0.6), { tone: "mid" }));
  out.push(S(k.slabOf({ ...tray, x: tray.x + (sx > 0 ? tray.w - 4 : 0), w: 4 }, z0 + 18, 5, P, 2), { tone: "mid" }));
  // the phone (lit part): lies on the tray, screen on top
  const ph = { x: FX + sx * 10 - (sx > 0 ? 0 : 30), y: -24, w: 30, d: 50, r: 4 };
  out.push(`<g class="phone">${S(k.slabOf(ph, z0 + 18, 3, P, 6, 0.6), { tone: "hi", lit: true })}`
    + `<image href="assets/img/screens/render.jpg" width="26" height="46" preserveAspectRatio="xMidYMid slice" transform="${k.topMatrix([ph.x + 2, ph.y + 2], z0 + 21.05, P, "y")}" class="phone-screen"/></g>`);
  // label plate with rule lines
  out.push(S(k.slabOf({ x: 14, y: FY - (sy > 0 ? 0 : 2), w: 30, d: 2, r: 0.6 }, z0 + 46, 10, P, 2), { tone: "lo" }));
  return out.join("");
}
function control(z0, h) {
  const out = [body(z0, h)];
  // traffic light on the x face: three lamps (red, amber, green)
  ["r", "a", "g"].forEach((c, i) => {
    out.push(`<g class="lamp lamp-${c}">${L(k.sideRing([FX + sx * 0.5, -30 + i * 14, z0 + 18], 5, "x", P), { tone: "mid" })}${D([at(faceX(-30 + i * 14, z0 + 18))], { size: 2.2, tone: "lo" })}</g>`);
  });
  // magnifier on the y face
  out.push(L(k.sideRing([10, FY + sy * 0.5, z0 + 18], 11, "y", P, 28), { tone: "hi" }));
  out.push(L(k.sideRing([10, FY + sy * 0.5, z0 + 18], 8, "y", P, 24), { tone: "lo" }));
  out.push(L(k.segment ? k.pathOf([at(faceY(18, z0 + 10)), at(faceY(30, z0 + 2))]) : "", { tone: "hi" }));
  return out.join("");
}
function subs(z0, h) {
  const out = [body(z0, h)];
  // paper slot and a strip of printed subtitles coming out of the y face
  out.push(S(k.slabOf({ x: -40, y: FY - (sy > 0 ? 1 : 1), w: 80, d: 2, r: 0.6 }, z0 + 15, 4, P, 2), { tone: "lo" }));
  const strip = { x: -34, y: sy > 0 ? FY : FY - 46, w: 68, d: 46, r: 1 };
  out.push(`<g class="strip">${S(k.slabOf(strip, z0 + 16, 1, P, 2), { tone: "hi", crease: "none" })}`);
  for (let i = 0; i < 4; i++) {
    const y = strip.y + 10 + i * 9;
    out.push(L(k.lineOnTop([strip.x + 8, y], [strip.x + 8 + [44, 30, 50, 22][i], y], z0 + 17.1, P), { tone: i === 1 ? "lit" : "mid", free: "both" }));
  }
  out.push(`</g>`);
  // feed knob on the x face
  out.push(L(k.sideRing([FX + sx * 0.5, 30, z0 + 18], 6, "x", P), { tone: "mid" }));
  return out.join("");
}
function motor(z0, h) {
  const out = [body(z0, h)];
  // screen inset on the y face: HTML → MP4
  out.push(S(k.slabOf({ x: -46, y: FY - (sy > 0 ? 0 : 2), w: 70, d: 2, r: 1.5 }, z0 + 10, 34, P, 3, 0.4), { tone: "lo" }));
  out.push(`<g class="motor-screen">${k.faceTextSvg(k.sideMatrix([-40, FY + sy * 2.2], z0 + 36, P, sy > 0 ? "right" : "left"), "HTML→MP4", { size: 6, tone: "lit" })}</g>`);
  // gauge on the x face
  out.push(L(k.sideRing([FX + sx * 0.5, 20, z0 + 28], 10, "x", P, 28), { tone: "hi" }));
  return out.join("");
}
function gears(z) {   // two gears on top of the motor, visible when the lid lifts
  const out = [];
  [[-22, -14, 20], [16, 18, 15]].forEach(([x, y, r], i) => {
    out.push(`<g class="gear gear-${i}">${S(k.cylinder(x, y, r, z, 7, P, 48, 0.6), { tone: "hi" })}${L(k.knurl(x, y, r, z, z + 7, 28, P), { tone: "lo" })}${L(k.ring(x, y, r * 0.35, z + 7, P, 20), { tone: "lo" })}${D([at([x, y, z + 7])], { size: 1 })}</g>`);
  });
  return out.join("");
}
function voz(z0, h) {
  const out = [body(z0, h)];
  // speaker grille on the y face
  const pts = [];
  for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) pts.push(at(faceY(-40 + i * 9, z0 + 12 + j * 7)));
  out.push(D(pts, { size: 1.1, tone: "lo" }));
  out.push(`<g class="waves">${[8, 13, 18].map((r) => L(k.sideRing([24, FY + sy * 0.5, z0 + 19], r, "y", P, 28), { tone: "mid" })).join("")}</g>`);
  return out.join("");
}
function mic(z) {
  return S(k.cylinder(28, 26, 4, z, 16, P, 20), { tone: "mid" }) + S(k.cylinder(28, 26, 8, z + 16, 12, P, 32, 3), { tone: "hi" }) + L(k.knurl(28, 26, 8, z + 18, z + 26, 24, P), { tone: "lo" });
}
function tolva(z0, h) {
  const out = [body(z0, h)];
  return out.join("");
}
function hopper(z) {   // funnel + sheets of script falling in
  const out = [];
  out.push(S(k.slabOf(inset(PLAN, 14), z, 14, P, 8, 1), { tone: "mid" }));
  out.push(S(k.slabOf(inset(PLAN, 6), z + 14, 10, P, 8, 1), { tone: "mid" }));
  out.push(L(k.planOutline(inset(PLAN, 10), z + 24, P), { tone: "lo" }));
  const sheet = { x: -26, y: -32, w: 52, d: 64, r: 1 };
  out.push(`<g class="sheet">${S(k.slabOf(sheet, z + 26, 1.5, P, 2), { tone: "hi", lit: true, crease: "none" })}`);
  for (let i = 0; i < 6; i++) out.push(L(k.lineOnTop([sheet.x + 7, sheet.y + 10 + i * 8], [sheet.x + 7 + [38, 30, 36, 24, 34, 18][i], sheet.y + 10 + i * 8], z + 27.6, P), { tone: "mid", free: "both" }));
  out.push(`</g>`);
  return out.join("");
}

const build = { horno, control, subs, motor, voz, tolva };
const extra = { motor: gears, voz: mic, tolva: hopper };
const zUnit = k.screenRise(1, P);
const groups = [], mods = [];
MODS.forEach(([id, name, z0, h], i) => {
  const lidZ = z0 + h - 6;
  const inner = build[id](z0, h) + (extra[id] ? `<g class="xtra">${extra[id](lidZ + (id === "tolva" ? 6 : 0))}</g>` : "");
  const lidSvg = id === "tolva" ? lid(lidZ) : lid(lidZ);
  const order = id === "tolva" ? inner.replace(`<g class="xtra">`, `${lidSvg}<g class="xtra">`) : inner + `<g class="lid" data-lid="${id}">${lidSvg}</g>`;
  groups.push(`<g data-mod="${id}">${order}</g>`);
  const mid = at([FX, 0, z0 + h / 2]);
  mods.push({ id, name, dy: -(i * GAP) * zUnit, lidDy: -LID_GAP * zUnit, label: [mid[0] + 40, mid[1]] });
});
const svg = k.figureSvg({ width: W, height: H, label: "La máquina de reels de BRC", body: [`<path class="iso-halo" d="${k.haloOf(PLAN, -10, 6, P)}"/>`, ...groups] });
writeFileSync(join(HERE, "..", "assets", "maquina.json"), JSON.stringify({ svg, mods, W, H, zUnit, phone: at([FX + sx * 25, 0, 21]) }));
console.log("maquina ok", mods.map((m) => m.id + ":" + Math.round(m.dy)).join(" "));
