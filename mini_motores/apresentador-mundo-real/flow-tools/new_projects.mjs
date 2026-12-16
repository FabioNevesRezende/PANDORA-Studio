// Opens N new Google Flow projects (one tab each) for parallel generation, then writes the id of EVERY open Flow
// project tab to projects.txt (used by scripts/flow_jobs.py). Usage: node new_projects.mjs 8
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright-core";
import { PORT } from "./lib.mjs";
const n = +(process.argv[2] || 5);
const b = await chromium.connectOverCDP(`http://127.0.0.1:${PORT}`, { timeout: 240000 });
const ctx = b.contexts()[0];
for (let i = 0; i < n; i++) {
  const p = await ctx.newPage();
  await p.goto("https://flow.google.com/?hl=en", { waitUntil: "domcontentloaded" });
  await p.waitForTimeout(4000);
  await p.getByRole("button", { name: /new project/i }).first().click();
  await p.waitForURL(/\/project\//, { timeout: 30000 });
  await p.waitForTimeout(3000);
  console.log(p.url());
}
const ids = new Set();
for (const c of b.contexts()) for (const p of c.pages()) { const m = p.url().match(/project\/([0-9a-f-]+)/); if (m) ids.add(m[1]); }
fs.writeFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), "projects.txt"), [...ids].join("\n") + "\n");
console.log(ids.size, "project tabs -> projects.txt");
process.exit(0);
