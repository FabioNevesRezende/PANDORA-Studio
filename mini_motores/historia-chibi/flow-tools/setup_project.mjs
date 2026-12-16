// One-time setup of the open Flow project: the agent never asks before generating, image defaults 9:16 x1,
// and a project memory with the house style (style.txt) plus up to two style reference images of your own.
// Usage: node setup_project.mjs style.txt [ref1.png ref2.png]
import fs from "node:fs";
import path from "node:path";
import { flowPage } from "./lib.mjs";
const [styleFile, ...refs] = process.argv.slice(2);
if (!styleFile) { console.error("usage: node setup_project.mjs style.txt [ref1.png ref2.png]"); process.exit(1); }
const p = await flowPage();
await p.getByRole("button", { name: "Agent settings" }).first().click();
await p.waitForTimeout(1200);
await p.getByText("Never", { exact: true }).first().click().catch(() => console.log("note: could not set 'Never' (already set?)"));
await p.getByText("Image defaults").first().click();
await p.waitForTimeout(1000);
await p.getByRole("radio", { name: /9:16/ }).click();
await p.getByRole("radio", { name: "x1" }).click();
await p.getByRole("button", { name: "Back" }).last().click();
await p.waitForTimeout(800);
await p.getByText("Add new").first().click();
await p.waitForTimeout(1000);
await p.getByRole("textbox", { name: "Memory title" }).fill("House style");
await p.getByRole("textbox", { name: "Memory description" }).fill(fs.readFileSync(styleFile, "utf8"));
for (const r of refs.slice(0, 2)) {
  await p.getByRole("button", { name: "Add reference" }).click();
  await p.waitForTimeout(1200);
  const [fc] = await Promise.all([p.waitForEvent("filechooser", { timeout: 10000 }), p.getByText("Upload media").first().click()]);
  await fc.setFiles([path.resolve(r)]);
  for (let k = 0; k < 30; k++) { if (!(await p.getByRole("option", { name: /Uploading/ }).count())) break; await p.waitForTimeout(1500); }
  const name = path.basename(r).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  await p.getByRole("option", { name: new RegExp(name) }).first().click();
  await p.getByRole("button", { name: "Add to memory" }).click();
  await p.waitForTimeout(1500);
}
await p.getByRole("button", { name: "Back" }).last().click().catch(() => {});
console.log("Project set up: no confirmations, 9:16 x1 images, house-style memory with", Math.min(2, refs.length), "references.");
process.exit(0);
