// video-shots.ts — split a frame sequence into shots and measure the camera (zoom + pan) frame to frame. Deterministic: same frames in, same shots.json out.
//
//   bun video-shots.ts --frames ref/frames --fps 12 --out ref/shots.json [--cut-error 0.12]
//
// Camera model per frame f: a similarity A_f (scale s, offset ox, oy) mapping frame-f pixels to the
// shot's reference space (its first frame): ref = s * p + o.
// A cut is a frame that no camera move of the previous frame explains (tracking error above --cut-error).
// video-build.ts uses the camera to move key frames between traced frames at the lighter qualities.
import { readFileSync, readdirSync, writeFileSync } from "fs";
import { PNG } from "pngjs";

const args = process.argv.slice(2);
const opt = (name: string, def?: string) => { const i = args.indexOf("--" + name); return i >= 0 ? args[i + 1] : def; };
if (args.includes("--help") || !opt("frames")) {
  console.log("usage: bun video-shots.ts --frames <dir> --fps <n> --out <shots.json> [--cut-error 0.12]");
  process.exit(0);
}
const dir = opt("frames")!, fps = +opt("fps", "12")!, out = opt("out", "shots.json")!;
const CUT_ERR = +opt("cut-error", "0.12")!;

type Img = { w: number; h: number; d: Float32Array };
const files = readdirSync(dir).filter(f => f.endsWith(".png")).sort();
if (!files.length) throw new Error("no png frames in " + dir);
const first = PNG.sync.read(readFileSync(`${dir}/${files[0]}`));
const FW = first.width, FH = first.height;

// luminance pyramid level: box-downscale by `k`
function load(f: string, k: number): Img {
  const p = PNG.sync.read(readFileSync(`${dir}/${f}`));
  const w = Math.floor(p.width / k), h = Math.floor(p.height / k), d = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    let s = 0;
    for (let yy = 0; yy < k; yy++) for (let xx = 0; xx < k; xx++) {
      const o = ((y * k + yy) * p.width + x * k + xx) * 4;
      s += 0.299 * p.data[o] + 0.587 * p.data[o + 1] + 0.114 * p.data[o + 2];
    }
    d[y * w + x] = s / (k * k * 255);
  }
  return { w, h, d };
}
function sample(im: Img, x: number, y: number) {
  if (x < 0 || y < 0 || x > im.w - 1 || y > im.h - 1) return -1;
  const x0 = Math.floor(x), y0 = Math.floor(y), x1 = Math.min(im.w - 1, x0 + 1), y1 = Math.min(im.h - 1, y0 + 1), fx = x - x0, fy = y - y0;
  const a = im.d[y0 * im.w + x0], b = im.d[y0 * im.w + x1], c = im.d[y1 * im.w + x0], e = im.d[y1 * im.w + x1];
  return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + e * fx) * fy;
}
// error of explaining `cur` by `src` sampled at q = s*p + o (in this level's pixel units).
// penalize=true: uncovered pixels count as full error.
// penalize=false: mean over covered pixels only, needing >= 50% overlap (used for tracking, so the
// search is not biased towards zooming out).
function err(cur: Img, src: Img, s: number, ox: number, oy: number, step = 1, penalize = true) {
  let e = 0, n = 0, all = 0;
  for (let y = 0; y < cur.h; y += step) for (let x = 0; x < cur.w; x += step) {
    const v = sample(src, s * x + ox, s * y + oy); all++;
    if (v < 0) { if (penalize) { e += 1; n++; } continue; }
    e += Math.abs(v - cur.d[y * cur.w + x]); n++;
  }
  if (!penalize && n < all * 0.5) return 1;
  return e / n;
}
// best similarity mapping cur -> prev, searched about the frame centre, coarse to fine
function track(prevS: Img, curS: Img, prevL: Img, curL: Img) {
  const k = curL.w / curS.w; // level ratio
  const cx = curS.w / 2, cy = curS.h / 2;
  let best = { e: Infinity, s: 1, tx: 0, ty: 0 };
  for (let s = 0.76; s <= 1.24 + 1e-9; s += 0.02) for (let tx = -5; tx <= 5; tx++) for (let ty = -5; ty <= 5; ty++) {
    const e = err(curS, prevS, s, cx - s * cx + tx, cy - s * cy + ty, 1, false);
    if (e < best.e) best = { e, s, tx, ty };
  }
  // refine on the larger level
  const CX = curL.w / 2, CY = curL.h / 2;
  let fine = { e: Infinity, s: best.s, tx: best.tx * k, ty: best.ty * k };
  const c0 = { ...fine };
  for (let ds = -0.02; ds <= 0.02 + 1e-9; ds += 0.005) for (let dx = -k; dx <= k; dx += k / 4) for (let dy = -k; dy <= k; dy += k / 4) {
    const s = c0.s + ds, tx = c0.tx + dx, ty = c0.ty + dy;
    const e = err(curL, prevL, s, CX - s * CX + tx, CY - s * CY + ty, 2, false);
    if (e < fine.e) fine = { e, s, tx, ty };
  }
  // a still camera wins unless motion explains the frame clearly better (no drift on static shots)
  const still = err(curL, prevL, 1, 0, 0, 2, false);
  if (still <= fine.e * 1.03 + 0.0005) fine = { e: still, s: 1, tx: 0, ty: 0 };
  // express in full-resolution pixels: q = s*p + o
  const K = FW / curL.w;
  return { e: fine.e, s: fine.s, ox: (CX - fine.s * CX + fine.tx) * K, oy: (CY - fine.s * CY + fine.ty) * K };
}

const SMALL = 16, LARGE = 8; // downscale factors (720x1280 -> 45x80 and 90x160)
const small = files.map(f => load(f, SMALL)), large = files.map(f => load(f, LARGE));

type Frame = { i: number; t: number; shot: number; s: number; ox: number; oy: number; trackError: number };
const frames: Frame[] = [];
let shot = 0, A = { s: 1, ox: 0, oy: 0 };
for (let i = 0; i < files.length; i++) {
  if (i === 0) { frames.push({ i, t: 0, shot, ...A, trackError: 0 }); continue; }
  const m = track(small[i - 1], small[i], large[i - 1], large[i]);
  if (m.e > CUT_ERR) { shot++; A = { s: 1, ox: 0, oy: 0 }; }
  else A = { s: A.s * m.s, ox: A.s * m.ox + A.ox, oy: A.s * m.oy + A.oy };
  frames.push({ i, t: i / fps, shot, ...A, trackError: +m.e.toFixed(4) });
}

const shots = [...new Set(frames.map(f => f.shot))].map(n => {
  const fs = frames.filter(f => f.shot === n);
  return { shot: n, start: +fs[0].t.toFixed(4), end: +(fs[fs.length - 1].t + 1 / fps).toFixed(4), firstFrame: fs[0].i, lastFrame: fs[fs.length - 1].i };
});
const camera = frames.map(f => ({ i: f.i, t: +f.t.toFixed(4), shot: f.shot, s: +f.s.toFixed(6), ox: +f.ox.toFixed(2), oy: +f.oy.toFixed(2), trackError: f.trackError }));
writeFileSync(out, JSON.stringify({ fps, width: FW, height: FH, files, cutError: CUT_ERR, shots, frames: camera }, null, 1));
console.log(JSON.stringify({ shots, frames: frames.length }, null, 1));
