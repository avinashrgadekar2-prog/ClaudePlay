import { vectorize, ColorMode, Hierarchical, PathSimplifyMode } from "/home/user/ClaudePlay/.claude/skills/reanimate/scripts/node_modules/@neplex/vectorizer/index.js";
import { readFileSync, writeFileSync } from "fs";
for (const f of process.argv.slice(2)) {
  const svg = await vectorize(readFileSync(f), { colorMode: ColorMode.Color, hierarchical: Hierarchical.Stacked, mode: PathSimplifyMode.Spline,
    colorPrecision: 8, layerDifference: 2, filterSpeckle: 4, cornerThreshold: 60, lengthThreshold: 4, maxIterations: 2, spliceThreshold: 45, pathPrecision: 1 });
  writeFileSync(f.replace(/\.png$/, ".svg"), svg); console.log(f, Math.round(svg.length / 1024), "KB");
}
