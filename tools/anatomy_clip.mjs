// Deterministic capture of a live Anatomy page into PNG frames: fake clock, step 1/fps, screenshot.
import { createRequire } from "node:module";
const req = createRequire(import.meta.url);
let pw; try { pw = req("playwright"); } catch { pw = req("/opt/npm-tools/node_modules/playwright/index.js"); }
const { chromium } = pw;
const [, , url, outDir, dur = "3", fps = "30", clickAt = ""] = process.argv;
const b = await chromium.launch({ executablePath: process.env.HYPERFRAMES_BROWSER_PATH, args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader"] });
const p = await b.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
await p.clock.install({ time: 0 });
await p.goto(url); await p.clock.runFor(500);
const card = await p.$(process.env.CLIP_SELECTOR || "figure, .plate, .iso-card, svg");
const box = await card.boundingBox();
const clicks = clickAt ? clickAt.split(",").map(Number) : [];
const n = Math.round(+dur * +fps);
for (let i = 0; i < n; i++) {
  const t = i / +fps;
  if (clicks.length && t >= clicks[0]) { clicks.shift(); await p.mouse.click(box.x + box.width / 2, box.y + box.height / 2); }
  await p.clock.runFor(1000 / +fps);
  await p.screenshot({ path: `${outDir}/f${String(i).padStart(4, "0")}.png`, clip: box });
}
await b.close();
console.log("frames", n, box);
