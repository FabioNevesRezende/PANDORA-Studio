// Sends an image list to Flow's agent in batches (10 per request: Flow loses or repeats images in bigger batches), waits for each batch,
// then downloads every new image at full size into the output folder, named after Flow's own titles.
// Usage: node generate.mjs prompts.txt out_folder
//   prompts.txt: one image per line, "name | description". Lines starting with # are ignored.
//   Characters for cut-outs must end with: "Isolated on a flat pure green #00FF00 background."
import fs from "node:fs";
import path from "node:path";
import { flowPage, tiles } from "./lib.mjs";
import { downloadByTitle } from "./download.mjs";

const [file, outDir = "flow_images"] = process.argv.slice(2);
if (!file) { console.error("usage: node generate.mjs prompts.txt out_folder"); process.exit(1); }
const items = fs.readFileSync(file, "utf8").split(/\r?\n/).map((l) => l.trim()).filter((l) => l && !l.startsWith("#"));
fs.mkdirSync(outDir, { recursive: true });
const p = await flowPage();
const HEAD = "Generate all of the following images now, one image each, without asking me any questions. Use the project memory style and keep every recurring character identical to the memory description. Vertical 9:16. No text, letters or signs with writing in any image.\n\n";
const log = [];
for (let b = 0; b < items.length; b += 10) {
  const batch = items.slice(b, b + 10);
  const before = new Set((await tiles(p)).map((x) => x.id));
  const msg = HEAD + batch.map((l, i) => {
    const [name, ...rest] = l.split("|");
    return rest.length ? `${i + 1} [${name.trim()}] ${rest.join("|").trim()}` : `${i + 1} ${l}`;
  }).join("\n");
  const box = p.getByRole("textbox", { name: "What do you want to create?" });
  await box.click();
  await box.fill(msg);
  await p.getByRole("button", { name: "Start generation" }).click();
  console.log(`batch ${b / 10 + 1}: sent ${batch.length} images`);
  // finished when every image of the batch exists, or nothing new has appeared for 90 s after the first one
  const t0 = Date.now();
  let lastCount = 0, lastChange = Date.now(), fresh = [];
  while (Date.now() - t0 < 25 * 60000) {
    await p.waitForTimeout(8000);
    fresh = (await tiles(p)).filter((x) => !before.has(x.id));
    if (fresh.length !== lastCount) { lastCount = fresh.length; lastChange = Date.now(); console.log(`  ${fresh.length}/${batch.length} ready`); }
    if (fresh.length >= batch.length || (fresh.length > 0 && Date.now() - lastChange > 90000)) break;
  }
  await p.waitForTimeout(5000); // let Flow finish renaming the new tiles
  const titled = new Map((await tiles(p)).map((x) => [x.id, x.title]));
  let k = 0;
  for (const x of fresh) {
    k++;
    const title = titled.get(x.id) || x.title;
    const name = `b${b / 10 + 1}_${String(k).padStart(2, "0")}_` + (title.replace(/[^\w -]+/g, "").trim().replace(/\s+/g, "_").slice(0, 40) || "image");
    const out = path.join(outDir, `${name}.png`);
    try { await downloadByTitle(p, title, out, x.id); console.log("  saved", out); log.push({ title, id: x.id, file: out, batch: b / 10 + 1 }); }
    catch (e) { console.log("  could not download", title, "-", e.message); }
  }
}
fs.writeFileSync(path.join(outDir, "flow_titles.json"), JSON.stringify(log, null, 1));
console.log("Done. Flow picks its own titles: match each file to your shot list (flow_titles.json lists them).");
process.exit(0);
