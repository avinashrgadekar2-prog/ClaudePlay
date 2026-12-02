// video-trace.ts — trace frames into vector SVG with fixed settings (same frame in, same SVG out).
//
//   bun video-trace.ts --frames ref/frames --out build/keys [--quality max|high|balanced|light] [--only 1,7,13]
//
// Writes <out>/NNNN.svg.gz (NNNN = 1-based frame file number). Existing outputs are reused.
import { vectorize, ColorMode, Hierarchical, PathSimplifyMode } from "@neplex/vectorizer";
import { readFileSync, readdirSync, writeFileSync, existsSync, mkdirSync } from "fs";
import { gzipSync } from "zlib";

export const PRESETS = {
  // colorPrecision / layerDifference decide fidelity; keyEvery is used by video-build.ts
  max:      { colorPrecision: 8, layerDifference: 2, keyEvery: 1 },
  high:     { colorPrecision: 8, layerDifference: 2, keyEvery: 2 },
  balanced: { colorPrecision: 7, layerDifference: 4, keyEvery: 6 },
  light:    { colorPrecision: 7, layerDifference: 4, keyEvery: 12 },
} as const;
export type Quality = keyof typeof PRESETS;

export async function traceFile(png: string, q: Quality) {
  const p = PRESETS[q];
  return vectorize(readFileSync(png), {
    colorMode: ColorMode.Color, hierarchical: Hierarchical.Stacked, mode: PathSimplifyMode.Spline,
    colorPrecision: p.colorPrecision, layerDifference: p.layerDifference,
    filterSpeckle: 4, cornerThreshold: 60, lengthThreshold: 4, maxIterations: 2, spliceThreshold: 45, pathPrecision: 1,
  });
}

if (import.meta.main) {
  const args = process.argv.slice(2);
  const opt = (n: string, d?: string) => { const i = args.indexOf("--" + n); return i >= 0 ? args[i + 1] : d; };
  if (args.includes("--help") || !opt("frames") || !opt("out")) {
    console.log("usage: bun video-trace.ts --frames <dir> --out <dir> [--quality max|high|balanced|light] [--only 1,7,13]"); process.exit(0);
  }
  const q = (opt("quality", "max") as Quality); if (!PRESETS[q]) throw new Error("unknown quality " + q);
  const dir = opt("frames")!, out = opt("out")!; mkdirSync(out, { recursive: true });
  const files = readdirSync(dir).filter(f => f.endsWith(".png")).sort();
  const only = opt("only") ? new Set(opt("only")!.split(",").map(Number)) : null;
  let n = 0, bytes = 0; const t0 = performance.now();
  for (const f of files) {
    const num = parseInt(f, 10); if (only && !only.has(num)) continue;
    const dst = `${out}/${f.replace(/\.png$/, "")}.svg.gz`;
    if (!existsSync(dst)) writeFileSync(dst, gzipSync(await traceFile(`${dir}/${f}`, q), { level: 9 }));
    bytes += readFileSync(dst).length; n++;
    if (n % 20 === 0) console.log(`${n} traced, ${(bytes / 1048576).toFixed(0)} MB, ${((performance.now() - t0) / 1000).toFixed(0)} s`);
  }
  console.log(`done: ${n} frames, ${(bytes / 1048576).toFixed(1)} MB gzipped, quality ${q}`);
}
