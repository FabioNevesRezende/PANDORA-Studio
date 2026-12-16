// Parallel Flow generation across several project tabs in ONE browser:
// phase 1 brings each tab to the front only to attach the frame + send (Flow then generates server-side),
// phase 2 polls every tab and downloads its new images. One shot per project tab per round.
// Usage: node multi.mjs jobs.json      jobs = [{project, frame|null, msgFile, n, prefix, outDir}]  (frame = image attached as reference)
import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright-core";
import { PORT, tiles } from "./lib.mjs";
import { downloadByTitle } from "./download.mjs";
const jobs = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const b = await chromium.connectOverCDP(`http://127.0.0.1:${PORT}`, { timeout: 240000 });
const pages = b.contexts().flatMap((c) => c.pages());
const pageFor = (id) => pages.find((p) => p.url().includes(id));
const topIds = (p) => p.evaluate(() => [...document.querySelectorAll("flow-grid-tile-container")].slice(0, 40).map((t) => t.querySelector("img[data-media-id],video[data-media-id]")?.getAttribute("data-media-id")).filter(Boolean));
const state = [];
for (const j of jobs) {
  const p = pageFor(j.project);
  if (!p) { console.log("no tab for", j.project); continue; }
  try {
    await p.bringToFront();
    await p.reload({ waitUntil: "domcontentloaded" }); await p.waitForTimeout(6000);
    await p.keyboard.press("Escape").catch(() => {}); await p.waitForTimeout(400);
    await p.evaluate(() => document.querySelectorAll(".page-container").forEach((e) => (e.scrollTop = 0)));
    const before = new Set(await topIds(p));
    if (j.frame) {
    await p.getByRole("button", { name: "Add ingredients to the prompt box" }).click();
    await p.waitForTimeout(700);
    const [fc] = await Promise.all([p.waitForEvent("filechooser", { timeout: 15000 }), p.getByText("Upload media").first().click()]);
    await fc.setFiles(path.resolve(j.frame));
    const base = path.basename(j.frame);
    const item = p.locator(".cdk-overlay-container").getByText(base, { exact: false }).first();
    await item.waitFor({ timeout: 30000 });
    await p.waitForTimeout(2500);
    await item.click();
    await p.waitForTimeout(600);
    await p.locator(".cdk-overlay-container").getByText("Add to prompt").first().click();
    await p.waitForTimeout(1500);
    }
    const box = p.getByRole("textbox", { name: "What do you want to create?" });
    await box.click(); await box.fill(fs.readFileSync(j.msgFile, "utf8"));
    await p.getByRole("button", { name: "Start generation" }).click();
    state.push({ j, p, before, fresh: [], done: false, t0: Date.now(), lastN: 0, lastChange: Date.now() });
    console.log("sent", j.prefix, "->", j.project);
  } catch (e) { console.log("SEND FAIL", j.prefix, e.message.split("\n")[0]); }
}
const T0 = Date.now();
while (state.some((s) => !s.done) && Date.now() - T0 < 15 * 60000) {
  for (const s of state.filter((x) => !x.done)) {
    await s.p.bringToFront();
    await s.p.evaluate(() => document.querySelectorAll(".page-container").forEach((e) => (e.scrollTop = 0)));
    await s.p.waitForTimeout(1500);
    s.fresh = (await topIds(s.p)).filter((id) => !s.before.has(id));
    const titled = new Map((await tiles(s.p)).map((x) => [x.id, x.title]));
    const gen = s.fresh.filter((id) => !/\.(png|jpe?g)$/i.test(titled.get(id) || "") && !/^ref_/i.test(titled.get(id) || ""));
    if (gen.length !== s.lastN) { s.lastN = gen.length; s.lastChange = Date.now(); }
    if (gen.length >= s.j.n || (gen.length > 0 && Date.now() - s.lastChange > 90000)) {
      let k = 0; const log = [];
      for (const id of gen) {
        k++; const title = titled.get(id) || "";
        const out = path.join(s.j.outDir, `${s.j.prefix}_${String(k).padStart(2, "0")}.png`);
        try { await downloadByTitle(s.p, title, out, id); log.push({ id, title, out }); } catch (e) { console.log("  DL FAIL", s.j.prefix, title); }
      }
      fs.mkdirSync(s.j.outDir, { recursive: true }); fs.writeFileSync(path.join(s.j.outDir, `${s.j.prefix}_log.json`), JSON.stringify(log, null, 1));
      s.done = true; console.log("done", s.j.prefix, log.length, "images", Math.round((Date.now() - s.t0) / 1000) + "s");
    }
  }
  await new Promise((r) => setTimeout(r, 4000));
}
for (const s of state.filter((x) => !x.done)) console.log("TIMEOUT", s.j.prefix);
process.exit(0);
