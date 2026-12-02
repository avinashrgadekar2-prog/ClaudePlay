// render.ts — capture a page that exposes `window.renderAt(t)` (sync or async) at exact timestamps.
// Deterministic alternative to capture.ts for clones that draw a frame on demand (canvas / video builds).
//
//   bun render.ts --url file:///abs/path/index.html --out clone-1 --frames 187 --fps 12 [--width 720 --height 1280] [--canvas c]
//
// Writes <out>/frames/0001.png … where frame i is t = (i-1)/fps, matching frames.ts output for the reference.
import { chromium } from "playwright";
import { mkdirSync, writeFileSync } from "fs";
const args = process.argv.slice(2);
const opt = (n: string, d?: string) => { const i = args.indexOf("--" + n); return i >= 0 ? args[i + 1] : d; };
if (args.includes("--help") || !opt("url") || !opt("out")) { console.log("usage: bun render.ts --url <url> --out <dir> --frames <n> --fps <fps> [--width 720 --height 1280] [--canvas <id>]"); process.exit(0); }
const url = opt("url")!, out = opt("out")!, n = +opt("frames", "60")!, fps = +opt("fps", "12")!;
const width = +opt("width", "720")!, height = +opt("height", "1280")!, canvasId = opt("canvas", "c")!;
mkdirSync(`${out}/frames`, { recursive: true });
const browser = await chromium.launch({ executablePath: process.env.REANIMATE_CHROMIUM || undefined });
const page = await browser.newPage({ viewport: { width, height } });
const errors: string[] = []; page.on("pageerror", e => errors.push(String(e)));
await page.goto(url + (url.includes("?") ? "&" : "?") + "capture=1");
await page.waitForFunction(() => typeof (window as any).renderAt === "function");
for (let i = 1; i <= n; i++) {
  const data = await page.evaluate(async ([t, id]) => {
    await (window as any).renderAt(t);
    return (document.getElementById(id as string) as HTMLCanvasElement).toDataURL("image/png");
  }, [(i - 1) / fps, canvasId] as const);
  writeFileSync(`${out}/frames/${String(i).padStart(4, "0")}.png`, Buffer.from(data.split(",")[1], "base64"));
  if (i % 50 === 0) console.log(`${i}/${n}`);
}
await browser.close();
if (errors.length) { console.error(errors.join("\n")); process.exit(1); }
console.log(`rendered ${n} frames to ${out}/frames`);
