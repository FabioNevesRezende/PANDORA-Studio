// Portable renderer: resumable segments -> concat -> mux the narration.
// Frames are captured by the browser (Remotion, part of it runs on the processor: tell the person before a long render)
// and then ENCODED BY THE GPU encoder PANDORA chose (env PANDORA_CODIFICADOR, e.g. h264_amf). There is no software encoder here:
// without PANDORA_CODIFICADOR the script stops. Never add libx264 or similar as a fallback.
// node render.mjs [--out out/final.mp4] [--seg 30] [--conc 4] [--scale 1] [--from 0 --to <sec>] [--bitrate 12M]
import path from "node:path";
import fs from "node:fs";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";
import { bundle } from "@remotion/bundler";
import { renderFrames, selectComposition } from "@remotion/renderer";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const SEG = +arg("seg", 30), CONC = arg("conc", null), SCALE = +arg("scale", 1), BITRATE = arg("bitrate", "12M");
const ENC = process.env.PANDORA_CODIFICADOR;
if (!ENC) { console.error("PANDORA_CODIFICADOR is not set. This script only runs inside PANDORA and never falls back to a software encoder."); process.exit(1); }
const OUT = path.resolve(process.cwd(), arg("out", "out/final.mp4")); // relative to where it is run (the motor folder)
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
  const frameDir = path.join(SEGDIR, `frames_${f0}`); fs.rmSync(frameDir, { recursive: true, force: true }); fs.mkdirSync(frameDir, { recursive: true });
  await renderFrames({
    composition: { ...composition, props: {} }, serveUrl, outputDir: frameDir, imageFormat: "jpeg", jpegQuality: 92,
    frameRange: [f0, f1], scale: SCALE, chromiumOptions: { gl: "angle" }, concurrency: CONC ? +CONC : null,
    onStart: () => {},
    onFrameUpdate: (done) => { const pc = Math.floor((done / (f1 - f0 + 1)) * 10) * 10; if (pc !== lastPc) { lastPc = pc; process.stdout.write(`${path.basename(file)} ${pc}%\n`); } },
  });
  // rename the captured frames to a plain sequence (their padding depends on the composition length)
  const got = fs.readdirSync(frameDir).filter((n) => n.endsWith(".jpeg")).sort((a, b) => parseInt(a.replace(/\D/g, ""), 10) - parseInt(b.replace(/\D/g, ""), 10));
  got.forEach((n, i) => fs.renameSync(path.join(frameDir, n), path.join(frameDir, `f${String(i).padStart(6, "0")}.jpeg`)));
  const r0 = spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(FPS), "-i", path.join(frameDir, "f%06d.jpeg"), "-c:v", ENC, "-b:v", BITRATE, "-pix_fmt", "yuv420p", file], { stdio: "inherit" });
  if (r0.status !== 0) { console.error(`encoding with ${ENC} failed (segment ${path.basename(file)}). Stop and tell the person; do not switch to another encoder.`); process.exit(1); }
  fs.rmSync(frameDir, { recursive: true, force: true });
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
const r = spawnSync("ffmpeg", args, { stdio: "inherit" });
if (r.status !== 0) { console.error("ffmpeg mux failed"); process.exit(1); }
console.log("wrote", OUT);
