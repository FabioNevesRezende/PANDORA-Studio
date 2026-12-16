// Starts Chrome (or Edge) with its own profile folder (inside this motor, never on the system disk) and the DevTools
// port these tools use, and opens Google Flow. First run: the PERSON signs in to their Google account in that
// window (you never type a password or code), then opens or creates a Flow project.
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { PORT } from "./lib.mjs";
const candidates = process.platform === "win32"
  ? ["C:/Program Files/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Google/Chrome/Application/chrome.exe", "C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Microsoft/Edge/Application/msedge.exe"]
  : process.platform === "darwin"
    ? ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    : ["/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/microsoft-edge"];
const exe = process.env.FLOW_BROWSER || candidates.find((c) => fs.existsSync(c));
if (!exe) { console.error("Chrome or Edge not found. Set FLOW_BROWSER to the browser executable."); process.exit(1); }
const profile = path.join(path.dirname(fileURLToPath(import.meta.url)), "..", ".perfil-flow");
spawn(exe, [`--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`, "--no-first-run", "https://flow.google.com/"], { detached: true, stdio: "ignore" }).unref();
console.log("Opened the browser with a separate profile on port", PORT, "- sign in to Google there, then open a Flow project.");
