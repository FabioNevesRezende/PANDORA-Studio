// Download full-size images from the open Flow project by tile title (Flow's current UI).
// Usage: node download.mjs "<title or title prefix>" out.png
import fs from "node:fs";
import { flowPage } from "./lib.mjs";

async function toGrid(p) {
  if (/\/edit\//.test(p.url())) { await p.goBack().catch(() => {}); await p.waitForTimeout(1200); }
}
export async function downloadByTitle(p, title, out, mediaId) {
  await toGrid(p);
  await p.evaluate(() => document.querySelectorAll(".page-container").forEach((e) => (e.scrollTop = 0)));
  let idx = -1;
  for (let step = 0; step < 150; step++) {
    idx = await p.evaluate(([t, id]) => [...document.querySelectorAll("flow-grid-tile-container")].findIndex((e) => id ? !!e.querySelector(`[data-media-id="${id}"]`) : (e.getAttribute("aria-label") || "").toLowerCase().startsWith(t.toLowerCase())), [title, mediaId || ""]);
    if (idx >= 0) break;
    const moved = await p.evaluate(() => { const el = document.querySelector(".page-container"); if (!el) return false; const b = el.scrollTop; el.scrollTop = b + el.clientHeight * 0.7; return el.scrollTop > b; });
    if (!moved) break;
    await p.waitForTimeout(350);
  }
  if (idx < 0) throw new Error("no tile titled " + title);
  await p.locator("flow-grid-tile-container").nth(idx).click();
  let b64 = null;
  for (let k = 0; k < 40 && !b64; k++) {
    await p.waitForTimeout(500);
    b64 = await p.evaluate(async () => {
      const big = [...document.querySelectorAll("img")].filter((i) => i.complete && i.naturalWidth >= 600).sort((a, b) => b.naturalWidth - a.naturalWidth)[0];
      if (!big) return null;
      const r = await fetch(big.currentSrc || big.src);
      const buf = new Uint8Array(await r.arrayBuffer());
      let s = "";
      for (let i = 0; i < buf.length; i += 0x8000) s += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
      return btoa(s);
    });
  }
  if (!b64) throw new Error("full-size image did not load for " + title);
  fs.writeFileSync(out, Buffer.from(b64, "base64"));
  await toGrid(p);
  return out;
}
if (process.argv[1] && process.argv[1].endsWith("download.mjs")) {
  const [title, out] = process.argv.slice(2);
  const p = await flowPage();
  console.log("saved", await downloadByTitle(p, title, out));
  process.exit(0);
}
