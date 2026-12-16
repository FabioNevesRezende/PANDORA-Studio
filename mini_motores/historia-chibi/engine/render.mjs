// Renderer: resumable segments -> concat -> mux the narration.
// The browser draws every frame (jpeg files inside this folder); FFmpeg then encodes each segment with the
// encoder PANDORA chose for this PC (env PANDORA_CODIFICADOR, normally a graphics-card encoder).
// node render.mjs [--out out/final.mp4] [--seg 10] [--conc 2] [--scale 1] [--from 0 --to <sec>]
import path from "node:path";
import fs from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderFrames, selectComposition } from "@remotion/renderer";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
// every temporary file stays inside this folder (never the Windows system disk)
const TMP = path.join(ROOT, ".tmp"); fs.mkdirSync(TMP, { recursive: true });
process.env.TEMP = process.env.TMP = process.env.TMPDIR = TMP;

const ENC = process.env.PANDORA_CODIFICADOR;
if (!ENC) { console.error("PANDORA_CODIFICADOR is not set: PANDORA says which encoder to use. Stop and tell the person."); process.exit(1); }
const FF = process.env.PANDORA_FFMPEG || "ffmpeg";

const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const SEG = +arg("seg", 10), CONC = +arg("conc", 2), SCALE = +arg("scale", 1);
const OUT = path.resolve(ROOT, arg("out", "out/final.mp4"));
const SEGDIR = path.join(path.dirname(OUT), "segs"); fs.mkdirSync(SEGDIR, { recursive: true });
const sb = JSON.parse(fs.readFileSync(path.join(ROOT, "public/storyboard.json"), "utf8"));
const FPS = sb.meta.fps, TOTAL = Math.round(sb.meta.duration * FPS);
const FROM = Math.round(+arg("from", 0) * FPS), TO = Math.min(TOTAL, Math.round(+arg("to", sb.meta.duration) * FPS));

console.log("bundling...");
const serveUrl = await bundle({ entryPoint: path.join(ROOT, "src/index.ts"), publicDir: path.join(ROOT, "public"), onProgress: () => {} });
const composition = await selectComposition({ serveUrl, id: "Main", chromiumOptions: { gl: "angle" } });
const files = [];
for (let f0 = FROM; f0 < TO; f0 += SEG * FPS) {
  const f1 = Math.min(TO, f0 + SEG * FPS) - 1;
  const file = path.join(SEGDIR, `seg_${String(f0).padStart(7, "0")}.mp4`); files.push(file);
  if (fs.existsSync(file + ".ok")) { console.log("skip", path.basename(file)); continue; }
  const t0 = Date.now(); let lastPc = -1;
  const dir = path.join(SEGDIR, `q_${f0}`);
  fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true });
  await renderFrames({
    composition: { ...composition, props: {} }, serveUrl, outputDir: dir, inputProps: {}, imageFormat: "jpeg", jpegQuality: 92,
    frameRange: [f0, f1], scale: SCALE, chromiumOptions: { gl: "angle" }, concurrency: CONC,
    onStart: () => {},
    onFrameUpdate: (n) => { const pc = Math.floor((n / (f1 - f0 + 1)) * 10) * 10; if (pc !== lastPc) { lastPc = pc; process.stdout.write(`${path.basename(file)} ${pc}%\n`); } },
  });
  // frame file names depend on the Remotion version: renumber them 1..n in frame order
  const frames = fs.readdirSync(dir).map((n) => ({ n, k: +(n.match(/(\d+)\.jpe?g$/i) || [])[1] })).filter((x) => Number.isFinite(x.k)).sort((a, b) => a.k - b.k);
  if (frames.length !== f1 - f0 + 1) { console.error(`expected ${f1 - f0 + 1} frames, found ${frames.length}`); process.exit(1); }
  frames.forEach((x, i) => fs.renameSync(path.join(dir, x.n), path.join(dir, `f_${String(i + 1).padStart(6, "0")}.jpg`)));
  const enc = spawnSync(FF, ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(dir, "f_%06d.jpg"), "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:v", ENC, "-b:v", "14M", "-pix_fmt", "yuv420p", file], { stdio: "inherit" });
  if (enc.status !== 0) { console.error("encoding failed with " + ENC); process.exit(1); }
  fs.rmSync(dir, { recursive: true, force: true });
  fs.writeFileSync(file + ".ok", "");
  console.log(`\n${path.basename(file)} done in ${((Date.now() - t0) / 1000).toFixed(0)}s`);
}
const list = path.join(SEGDIR, "list.txt");
fs.writeFileSync(list, files.map((f) => `file '${f.split(path.sep).join("/")}'`).join("\n"));
const audio = sb.meta.audio ? path.join(ROOT, "public", sb.meta.audio) : null;
const args = ["-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", list];
if (audio && fs.existsSync(audio) && !sb.meta.muted) args.push("-i", audio, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-shortest");
else args.push("-c", "copy");
args.push("-movflags", "+faststart", OUT);
const r = spawnSync(FF, args, { stdio: "inherit" });
if (r.status !== 0) { console.error("ffmpeg mux failed"); process.exit(1); }
console.log("wrote", OUT);
