// Download every image tile of the open Flow project that is not yet in the output folder (matched by media id).
import fs from "node:fs"; import path from "node:path";
import { flowPage, tiles } from "./lib.mjs"; import { downloadByTitle } from "./download.mjs";
const out = process.argv[2] || "flow_all"; fs.mkdirSync(out, { recursive: true });
const idx = path.join(out, "_ids.json"); const have = fs.existsSync(idx) ? JSON.parse(fs.readFileSync(idx, "utf8")) : {};
const p = await flowPage(); const t = await tiles(p);
console.log("tiles", t.length);
for (const x of t) {
  if (have[x.id] || /^ref_/.test(x.title)) continue;
  const name = (x.title.replace(/[^\w -]+/g, "").trim().replace(/\s+/g, "_").slice(0, 40) || "image") + "_" + x.id.slice(0, 6);
  const f = path.join(out, name + ".png");
  for (let k = 0; k < 3; k++) {
    try { await downloadByTitle(p, x.title, f, x.id); have[x.id] = f; console.log("saved", f); break; }
    catch (e) { console.log("retry", x.title, e.message.split("\n")[0]); await p.waitForTimeout(2000); }
  }
  fs.writeFileSync(idx, JSON.stringify(have, null, 1));
}
console.log("done", Object.keys(have).length); process.exit(0);
