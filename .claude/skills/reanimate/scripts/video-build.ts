// video-build.ts — build a standalone HTML page that plays a video reference as traced vector frames.
//
//   bun video-build.ts --frames ref/frames --shots ref/shots.json --out <dir> [--quality max|high|balanced|light] [--keys <dir>] [--title "Name"] [--still 2.5]
//
// Key frames (every frame at max, every 2nd/6th/12th at high/balanced/light, plus the first and last frame
// of every shot) are traced with video-trace.ts (reused when already in --keys). Between key frames the
// page moves each key by the measured camera (video-shots.ts) and cross-fades to the next key.
// Output: <out>/index.html + <out>/data/*.js (plain scripts, so the page also opens from file://).
// The page exposes `await window.renderAt(t)` for capture, like the other reanimate clones.
import { readFileSync, writeFileSync, mkdirSync, existsSync, rmSync } from "fs";
import { gzipSync } from "zlib";
import { PNG } from "pngjs";
import { PRESETS, traceFile, type Quality } from "./video-trace.ts";

const args = process.argv.slice(2);
const opt = (n: string, d?: string) => { const i = args.indexOf("--" + n); return i >= 0 ? args[i + 1] : d; };
if (args.includes("--help") || !opt("frames") || !opt("shots") || !opt("out")) {
  console.log("usage: bun video-build.ts --frames <dir> --shots <shots.json> --out <dir> [--quality max|high|balanced|light] [--keys <dir>] [--title Name] [--still 2.5]");
  process.exit(0);
}
const q = opt("quality", "max") as Quality; if (!PRESETS[q]) throw new Error("unknown quality " + q);
const framesDir = opt("frames")!, out = opt("out")!, keysDir = opt("keys", `${out}/../keys-${q}`)!, title = opt("title", "Reanimated video")!;
const S = JSON.parse(readFileSync(opt("shots")!, "utf8"));
const every = PRESETS[q].keyEvery;

// key frames per shot: at most every `every` frames, and only once the reference has changed by more than
// --still (mean absolute RGB difference, 0-255) since the last key. Re-tracing a frame that barely changed
// only adds tracing shimmer; holding the previous key (moved by the camera) is closer to the reference.
const STILL = +opt("still", "2.5")!;
const px = (f: number) => PNG.sync.read(readFileSync(`${framesDir}/${S.files[f]}`)).data;
function diff(a: Buffer, b: Buffer) { let e = 0, n = 0; for (let o = 0; o < a.length; o += 16) { e += Math.abs(a[o] - b[o]) + Math.abs(a[o + 1] - b[o + 1]) + Math.abs(a[o + 2] - b[o + 2]); n += 3; } return e / n; }
const keys: number[] = [];
for (const sh of S.shots) {
  let last = sh.firstFrame, lastPx = px(last); keys.push(last);
  for (let f = sh.firstFrame + 1; f < sh.lastFrame; f++) {
    if (f - last < every) continue;
    const cur = px(f); if (diff(cur, lastPx) <= STILL) continue;
    keys.push(f); last = f; lastPx = cur;
  }
  if (sh.lastFrame !== sh.firstFrame) keys.push(sh.lastFrame);
}
mkdirSync(keysDir, { recursive: true }); rmSync(`${out}/data`, { recursive: true, force: true }); mkdirSync(`${out}/data`, { recursive: true });
let bytes = 0; const t0 = performance.now();
for (const [n, f] of keys.entries()) {
  const file = S.files[f], dst = `${keysDir}/${file.replace(/\.png$/, "")}.svg.gz`;
  if (!existsSync(dst)) writeFileSync(dst, gzipSync(await traceFile(`${framesDir}/${file}`, q), { level: 9 }));
  const gz = readFileSync(dst); bytes += gz.length;
  writeFileSync(`${out}/data/k${String(n).padStart(4, "0")}.js`, `RV_K(${n},"${gz.toString("base64")}");\n`);
  if ((n + 1) % 20 === 0) console.log(`${n + 1}/${keys.length} key frames, ${((performance.now() - t0) / 1000).toFixed(0)} s`);
}
const manifest = {
  fps: S.fps, width: S.width, height: S.height, duration: +(S.frames.length / S.fps).toFixed(4), quality: q,
  shots: S.shots.map((s: any) => [s.firstFrame, s.lastFrame]), keys,
  cam: S.frames.map((f: any) => [f.s, f.ox, f.oy]),
};
writeFileSync(`${out}/data/manifest.js`, `window.RV=${JSON.stringify(manifest)};\n`);
writeFileSync(`${out}/index.html`, page(title));
console.log(`built ${out}: ${keys.length} key frames (quality ${q}), ${(bytes / 1048576).toFixed(1)} MB of vector data`);

function page(title: string) { return `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title.replace(/</g, "&lt;")}</title>
<style>
:root{--bg:#0b0910;--fg:#e9e4f0;--muted:#9a93a8;--accent:#8f7cff}
html,body{margin:0;height:100%;background:var(--bg);color:var(--fg);font:14px/1.4 system-ui,sans-serif}
body{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:0 16px;box-sizing:border-box}
.stage{position:relative}
canvas{height:min(88vh,calc((100vw - 32px) * ${S.height} / ${S.width}));aspect-ratio:${S.width}/${S.height};width:auto;max-width:calc(100vw - 32px);display:block;background:#000}
.over{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;background:rgba(0,0,0,.6);color:var(--fg)}
.over[hidden]{display:none}.meter{width:60%;height:4px;background:#2a2533;border-radius:2px;overflow:hidden}.meter i{display:block;height:100%;width:0;background:var(--accent)}
.bar{display:flex;gap:10px;align-items:center;color:var(--muted);font-variant-numeric:tabular-nums}
button{background:none;border:1px solid #3a3446;color:var(--fg);border-radius:6px;padding:4px 10px;cursor:pointer}
input[type=range]{width:min(60vw,320px)}
body.capture{display:block;padding:0}body.capture .bar,body.capture .over{display:none}body.capture canvas{width:${S.width}px;height:${S.height}px;max-width:none}
</style></head><body>
<div class="stage"><canvas id="c" width="${S.width}" height="${S.height}"></canvas>
<div class="over" id="over"><span id="msg">Loading…</span><div class="meter"><i id="meter"></i></div></div></div>
<div class="bar"><button id="play" disabled>Play</button><input id="seek" type="range" min="0" max="${manifest.duration}" step="0.01" value="0"><span id="time">0.00 s</span></div>
<script src="data/manifest.js"></script>
<script>
"use strict";
const R = window.RV, W = R.width, H = R.height, N = R.keys.length;
const cv = document.getElementById("c"), ctx = cv.getContext("2d");
const raw = new Array(N), blobs = new Array(N), bmp = new Map();
window.RV_K = (i, b64) => { raw[i] = b64; };
const capture = new URLSearchParams(location.search).has("capture");
if (capture) document.body.classList.add("capture");
const loadScript = src => new Promise((ok, no) => { const s = document.createElement("script"); s.src = src; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
const pad = n => String(n).padStart(4, "0");

// key frame number -> index in R.keys, per shot
const shotOf = f => R.shots.findIndex(([a, b]) => f >= a && f <= b);
function keysAround(f) { // f: fractional source frame
  const fi = Math.floor(f), sh = R.shots[shotOf(Math.min(fi, R.cam.length - 1))];
  let k0 = 0; for (let i = 0; i < N; i++) if (R.keys[i] <= f && R.keys[i] >= sh[0]) k0 = i;
  const k1 = k0 + 1 < N && R.keys[k0 + 1] <= sh[1] ? k0 + 1 : k0;
  const w = k1 === k0 ? 0 : Math.min(1, (f - R.keys[k0]) / (R.keys[k1] - R.keys[k0]));
  return { k0, k1, w, sh };
}
function camAt(f, sh) { // camera at fractional frame f, clamped to its shot
  f = Math.max(sh[0], Math.min(sh[1], f)); const a = Math.floor(f), b = Math.min(sh[1], a + 1), u = f - a;
  return R.cam[a].map((v, j) => v + (R.cam[b][j] - v) * u);
}
async function svgImage(i) {
  if (!raw[i]) await loadScript("data/k" + pad(i) + ".js");
  const bin = Uint8Array.from(atob(raw[i]), c => c.charCodeAt(0));
  const txt = await new Response(new Blob([bin]).stream().pipeThrough(new DecompressionStream("gzip"))).text();
  const img = new Image(); img.src = URL.createObjectURL(new Blob([txt], { type: "image/svg+xml" }));
  await img.decode(); return img;
}
async function bitmap(i) {
  if (bmp.has(i)) { const b = bmp.get(i); bmp.delete(i); bmp.set(i, b); return b; }
  let b;
  if (blobs[i]) b = await createImageBitmap(blobs[i]);
  else { const img = await svgImage(i); b = await createImageBitmap(img, { resizeWidth: W, resizeHeight: H }); URL.revokeObjectURL(img.src); }
  bmp.set(i, b); while (bmp.size > 24) { const [k, old] = bmp.entries().next().value; bmp.delete(k); old.close(); }
  return b;
}
function drawKey(b, k, f, sh, alpha) {
  const ck = R.cam[R.keys[k]], cf = camAt(f, sh), s = cf[0] / ck[0], ox = (cf[1] - ck[1]) / ck[0], oy = (cf[2] - ck[2]) / ck[0];
  ctx.globalAlpha = alpha; ctx.setTransform(1 / s, 0, 0, 1 / s, -ox / s, -oy / s); ctx.drawImage(b, 0, 0);
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1;
}
function draw(t, b0, b1, a) { // synchronous draw when the bitmaps are ready
  const f = Math.min(Math.max(0, t) * R.fps, R.cam.length - 1), { k0, k1, w, sh } = a;
  ctx.fillStyle = "#000"; ctx.fillRect(0, 0, W, H);
  drawKey(b0, k0, f, sh, 1); if (w > 0 && b1) drawKey(b1, k1, f, sh, w);
}
window.renderAt = async t => { const f = Math.min(Math.max(0, t) * R.fps, R.cam.length - 1), a = keysAround(f); draw(t, await bitmap(a.k0), a.w > 0 ? await bitmap(a.k1) : null, a); };

if (capture) { window.ready = Promise.resolve(); }
else {
  const over = document.getElementById("over"), msg = document.getElementById("msg"), meter = document.getElementById("meter");
  const playBtn = document.getElementById("play"), seek = document.getElementById("seek"), label = document.getElementById("time");
  let playing = false, cur = 0, t0 = 0, busy = false;
  (async () => {
    // one pass over the key frames: trace -> pixels -> compact lossless cache, so playback only blits
    const off = new OffscreenCanvas(W, H), octx = off.getContext("2d");
    for (let i = 0; i < N; i++) {
      msg.textContent = "Preparing frame " + (i + 1) + " of " + N; meter.style.width = (100 * i / N) + "%";
      const img = await svgImage(i); octx.clearRect(0, 0, W, H); octx.drawImage(img, 0, 0, W, H); URL.revokeObjectURL(img.src);
      blobs[i] = await off.convertToBlob({ type: "image/webp", quality: 1 }); raw[i] = null;
      if (i === 0) await window.renderAt(0);
    }
    over.hidden = true; playBtn.disabled = false;
    playing = !matchMedia("(prefers-reduced-motion: reduce)").matches; playBtn.textContent = playing ? "Pause" : "Play"; t0 = performance.now();
  })().catch(e => { msg.textContent = "Could not load: " + e.message; });
  const show = async t => { if (busy) return; busy = true; try { await window.renderAt(t); } finally { busy = false; } seek.value = t; label.textContent = t.toFixed(2) + " s"; };
  function frame(now) {
    if (playing) { cur = Math.max(0, (now - t0) / 1000) % R.duration; show(cur);
      const f = cur * R.fps, a = keysAround(f); for (let i = a.k0; i < Math.min(N, a.k0 + 6); i++) if (blobs[i] && !bmp.has(i)) bitmap(i); }
    requestAnimationFrame(frame);
  }
  playBtn.onclick = () => { playing = !playing; playBtn.textContent = playing ? "Pause" : "Play"; t0 = performance.now() - cur * 1000; };
  seek.oninput = () => { cur = +seek.value; t0 = performance.now() - cur * 1000; if (!playing) show(cur); };
  cv.onclick = () => { cur = 0; t0 = performance.now(); };
  requestAnimationFrame(frame);
}
</script></body></html>
`; }
