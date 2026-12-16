// Shared helpers: connect to the Chrome/Edge window started by launch.mjs (DevTools port 9333) and find the Flow project tab.
import { chromium } from "playwright-core";
export const PORT = Number(process.env.FLOW_CDP_PORT || 9333);
export async function flowPage() {
  const b = await chromium.connectOverCDP(`http://127.0.0.1:${PORT}`, { timeout: 240000 });
  const cands = [];
  const want = process.env.FLOW_PROJECT || "";
  for (const c of b.contexts()) for (const p of c.pages()) if (p.url().includes("flow.google.com/project") && (!want || p.url().includes(want))) cands.push(p);
  if (want && cands.length) return cands[0];
  for (const p of cands) if ((await p.evaluate(() => document.visibilityState)) === "visible") return p;
  if (cands.length) { await cands[0].bringToFront(); return cands[0]; }
  throw new Error("No Flow project tab is open. In the Flow window, open or create a project, then run this again.");
}
// every tile title in the project grid (the grid is virtual, so it scrolls through it)
export const tileTitles = (p) => p.evaluate(async () => {
  const seen = new Set();
  const el = document.querySelector(".page-container");
  if (el) el.scrollTop = 0;
  for (let k = 0; k < 150; k++) {
    document.querySelectorAll("flow-grid-tile-container").forEach((t) => { const a = t.getAttribute("aria-label"); if (a) seen.add(a); });
    if (!el) break;
    const b = el.scrollTop; el.scrollTop = b + el.clientHeight * 0.7;
    await new Promise((r) => setTimeout(r, 250));
    if (el.scrollTop <= b) break;
  }
  if (el) el.scrollTop = 0;
  return [...seen];
});

// every tile as {id, title}: id is Flow's media id (unique even when titles repeat)
export const tiles = (p) => p.evaluate(async () => {
  const seen = new Map();
  const el = document.querySelector(".page-container");
  if (el) el.scrollTop = 0;
  for (let k = 0; k < 150; k++) {
    document.querySelectorAll("flow-grid-tile-container").forEach((t) => {
      const m = t.querySelector("img[data-media-id], video[data-media-id]");
      const id = m && m.getAttribute("data-media-id");
      if (id) seen.set(id, t.getAttribute("aria-label") || "");
    });
    if (!el) break;
    const b = el.scrollTop; el.scrollTop = b + el.clientHeight * 0.7;
    await new Promise((r) => setTimeout(r, 250));
    if (el.scrollTop <= b) break;
  }
  if (el) el.scrollTop = 0;
  return [...seen].map(([id, title]) => ({ id, title }));
});
