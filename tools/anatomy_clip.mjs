// Deterministic capture of a live Anatomy figure into an MP4 clip for the reels.
// Fake clock (Playwright), step 1/fps, screenshot the selector's box each step, then ffmpeg.
// usage: node tools/anatomy_clip.mjs <page.html> <out.mp4> [--dur 4] [--fps 30] [--sel .iso-plate]
//        [--actions '[{"t":0.3,"click":"[data-fire]"},{"t":2,"hover":".rp-stage"},{"t":3,"mouse":[5,5]}]'] [--w 1080] [--h 1350] [--notour 1]
import { createRequire } from "node:module";
import { mkdtempSync, rmSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
const req = createRequire(import.meta.url);
let pw; try { pw = req("playwright"); } catch { pw = req("/opt/npm-tools/node_modules/playwright/index.js"); }
const [, , page, out, ...rest] = process.argv;
const o = { dur: "4", fps: "30", sel: ".iso-plate", actions: "[]", w: "1080", h: "1350" };
for (let i = 0; i < rest.length; i += 2) o[rest[i].replace(/^--/, "")] = rest[i + 1];
const fps = +o.fps, n = Math.round(+o.dur * fps), actions = JSON.parse(o.actions).sort((a, b) => a.t - b.t);
const dir = mkdtempSync(join(tmpdir(), "clip-"));
const b = await pw.chromium.launch({ executablePath: process.env.HYPERFRAMES_BROWSER_PATH, args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
const p = await b.newPage({ viewport: { width: +o.w, height: +o.h }, deviceScaleFactor: 1 });
await p.clock.install({ time: 0 });
if (o.notour) {  // --notour 1: start with prefers-reduced-motion "on" so the idle tour never starts, then switch it off
  await p.addInitScript(() => {
    window.__still = true; const mm = window.matchMedia.bind(window);
    window.matchMedia = (q) => q.includes("reduced-motion") ? { get matches() { return window.__still; }, media: q, addEventListener() {}, removeEventListener() {}, addListener() {}, removeListener() {} } : mm(q);
  });
}
await p.goto(page.startsWith("file:") || page.startsWith("http") ? page : "file://" + resolve(page));
await p.clock.runFor(600);
if (o.notour) await p.evaluate(() => { window.__still = false; });
const box = await (await p.$(o.sel)).boundingBox();
const clip = { x: Math.round(box.x), y: Math.round(box.y), width: Math.round(box.width / 2) * 2, height: Math.round(box.height / 2) * 2 };
for (let i = 0; i < n; i++) {
  const t = i / fps;
  while (actions.length && t >= actions[0].t) {
    const a = actions.shift();
    if (a.click) await p.click(a.click, { force: true });
    if (a.hover) await p.hover(a.hover, { force: true });
    if (a.mouse) await p.mouse.move(a.mouse[0], a.mouse[1]);
    if (a.key) await p.keyboard.press(a.key);
    if (a.type) await p.keyboard.type(a.type);
  }
  await p.clock.runFor(1000 / fps);
  await p.screenshot({ path: join(dir, `f${String(i).padStart(4, "0")}.png`), clip , timeout: 180000 });
}
await b.close();
execFileSync("ffmpeg", ["-v", "error", "-y", "-framerate", String(fps), "-i", join(dir, "f%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-movflags", "+faststart", out]);
rmSync(dir, { recursive: true });
console.log("clip", out, n, "frames", clip.width + "x" + clip.height);
