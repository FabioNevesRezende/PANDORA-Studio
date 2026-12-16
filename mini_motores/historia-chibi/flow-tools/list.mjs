import { flowPage, tiles } from "./lib.mjs";
const p = await flowPage(); const t = await tiles(p); console.log(t.length, JSON.stringify(t.slice(0, 30))); process.exit(0);
