// Render still frames of the current storyboard at given times (seconds), for fast look-and-compare loops.
// node stills.mjs --out stills --t 1.5 3 12.2 [--scale 0.5]     -> stills/f_<t>.png
// Times are storyboard time (seconds on the film). Look at the stills yourself, one by one.
import path from "node:path";
import fs from "node:fs";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const argv = process.argv.slice(2);
const val = (k, d) => { const i = argv.indexOf("--" + k); return i >= 0 ? argv[i + 1] : d; };
const OUT = path.resolve(process.cwd(), val("out", "stills")); // relative to where it is run (the motor folder)
const SCALE = +val("scale", 1);
const ti = argv.indexOf("--t");
const times = [];
if (ti >= 0) for (const x of argv.slice(ti + 1)) { if (x.startsWith("--")) break; times.push(Number(x)); }
if (!times.length) { console.error("usage: node stills.mjs --out stills --t 1.5 3 12.2 [--scale 0.5]"); process.exit(1); }
fs.mkdirSync(OUT, { recursive: true });
const sb = JSON.parse(fs.readFileSync(path.join(ROOT, "public/storyboard.json"), "utf8"));
const FPS = sb.meta.fps;
const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts"), publicDir: path.join(ROOT, "public"), onProgress: () => {} });
const composition = await selectComposition({ serveUrl, id: "Main", chromiumOptions: { gl: "angle" } });
for (const t of times) {
  const frame = Math.min(composition.durationInFrames - 1, Math.max(0, Math.round(t * FPS)));
  const output = path.join(OUT, `f_${t.toFixed(2).padStart(7, "0")}.png`);
  await renderStill({ composition: { ...composition, props: {} }, serveUrl, output, frame, scale: SCALE, chromiumOptions: { gl: "angle" } });
  console.log("wrote", output);
}
