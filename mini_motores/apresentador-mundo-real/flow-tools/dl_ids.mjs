import fs from "node:fs"; import path from "node:path";
import { flowPage } from "./lib.mjs"; import { downloadByTitle } from "./download.mjs";
const [mapFile, outDir] = process.argv.slice(2);
const m = JSON.parse(fs.readFileSync(mapFile, "utf8")); fs.mkdirSync(outDir, { recursive: true });
const p = await flowPage();
for (const [name, [id, title]] of Object.entries(m)) {
  const out = path.join(outDir, name + ".png");
  if (fs.existsSync(out)) continue;
  try { await downloadByTitle(p, title, out, id); console.log("saved", name); } catch (e) { console.log("FAIL", name, e.message.split("\n")[0]); }
}
process.exit(0);
