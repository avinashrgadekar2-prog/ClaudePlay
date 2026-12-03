// Writes ../index.html: the Vishwaroopam film as one HyperFrames composition.
// Every drawing is written out as static SVG; the only series (stars, armies) come
// from a seeded generator here, so the film itself holds plain numbers.
// Run: node films/krishna-reveals-vishwaroopam-arjuna/tools/build.mjs
import { writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// The sheet's colour script (Indigo moon). No other hex appears in the film.
const C = {
  sky: "#1b2d6b",
  ink: "#101628",
  moon: "#d5e2ff",
  accent: "#e23b4a",
  practical: "#f0c36a",
  iris: "#e7a04a",
  skin: "#f0c2ae",
  hair: "#16141c",
  sclera: "#f6f3ee",
  line: "#e7eefc",
};

const FPS = 24;
const r1 = (n) => Math.round(n * 10) / 10;

function seeded(seed) {
  let s = seed >>> 0;
  return () => {
    s = (Math.imul(s, 1664525) + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

function stars(seed, n, x0, x1, y0, y1, rmin, rmax, opacity = 0.8) {
  const rnd = seeded(seed);
  let out = "";
  for (let i = 0; i < n; i += 1) {
    out += `<circle cx="${r1(x0 + rnd() * (x1 - x0))}" cy="${r1(y0 + rnd() * (y1 - y0))}" r="${r1(rmin + rnd() * (rmax - rmin))}"/>`;
  }
  return `<g fill="${C.moon}" opacity="${opacity}">${out}</g>`;
}

const letterbox = `<rect width="1920" height="56" fill="${C.ink}"/><rect y="1000" width="1920" height="80" fill="${C.ink}"/>`;

// A limb is a stroked path: a wide line stroke under a narrower fill stroke, so the
// contour sits on top of flat paint without a filter.
function limb(d, w, fill = C.sky, edge = 5) {
  return (
    `<path d="${d}" fill="none" stroke="${C.line}" stroke-width="${w + edge * 2}" stroke-linecap="round" stroke-linejoin="round"/>` +
    `<path d="${d}" fill="none" stroke="${fill}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`
  );
}

function starburst(cx, cy, rin, rout, points, fill, extra = "") {
  let d = "";
  for (let i = 0; i < points * 2; i += 1) {
    const a = (Math.PI * i) / points - Math.PI / 2;
    const r = i % 2 === 0 ? rout : rin;
    d += `${i ? "L" : "M"}${r1(cx + Math.cos(a) * r)},${r1(cy + Math.sin(a) * r)} `;
  }
  return `<path d="${d}Z" fill="${fill}" ${extra}/>`;
}

function rayField(cx, cy, rin, long, short, count) {
  let d = "";
  for (let i = 0; i < count; i += 1) {
    const a = (2 * Math.PI * i) / count;
    const len = i % 2 === 0 ? long : short;
    const half = (Math.PI / count) * 0.42;
    const p = (ang, r) => `${r1(cx + Math.cos(ang) * r)},${r1(cy + Math.sin(ang) * r)}`;
    d += `M${p(a - half, rin)} L${p(a, len)} L${p(a + half, rin)} Z `;
  }
  return `<path d="${d}" fill="${C.practical}"/>`;
}

// ---------------------------------------------------------------- heads

// Side head, facing right, origin at the face centre. `s` is the scale it will be
// drawn at, so contours stay near 6px and interior lines near 3px on screen.
function headSide(o) {
  const s = o.scale ?? 1;
  const cw = 6 / s;
  const iw = 3 / s;
  const skin = o.skin;
  const lineAttr = `stroke="${C.line}" stroke-width="${cw}" stroke-linejoin="round"`;
  let g = "";
  // hair behind
  if (o.krishna) {
    g += `<path fill="${C.hair}" d="M-56,-4 C-66,-58 -26,-92 14,-88 C44,-86 60,-62 56,-40 L-20,-30 C-30,20 -36,70 -40,118 C-62,112 -80,80 -74,40 C-70,18 -60,8 -56,-4 Z"/>`;
    g += `<path fill="${C.hair}" d="M-30,30 C-20,70 -10,100 -4,128 C-20,130 -34,110 -40,80 Z"/>`;
  } else {
    g += `<path fill="${C.hair}" d="M-56,-4 C-66,-58 -26,-92 14,-88 C44,-86 60,-62 56,-40 L-20,-30 C-30,10 -38,30 -50,44 C-60,30 -60,14 -56,-4 Z"/>`;
    g += `<circle cx="-16" cy="-98" r="21" fill="${C.hair}"/>`;
    g += `<path d="M-34,-86 Q-16,-78 2,-86" fill="none" stroke="${C.accent}" stroke-width="${6 / s + 2}" stroke-linecap="round"/>`;
  }
  // neck, ear, face
  g += `<path fill="${skin}" ${lineAttr} d="M-26,40 L-22,96 L30,96 L32,44 Z"/>`;
  g += `<path fill="${skin}" ${lineAttr} d="M-38,-52 C-12,-74 34,-70 50,-38 C56,-24 58,-8 56,6 L66,16 L56,22 C54,34 46,46 34,54 C18,64 -4,62 -20,50 C-40,34 -50,-14 -38,-52 Z"/>`;
  g += `<path fill="${C.ink}" opacity="0.2" d="M-38,-52 C-50,-14 -40,34 -20,50 C-6,58 6,60 14,57 C-8,40 -20,10 -16,-34 Z"/>`;
  if (o.rim) {
    g += `<path d="M50,-38 C56,-24 58,-8 56,6 L66,16 L56,22 C54,34 46,46 34,54" fill="none" stroke="${C.practical}" stroke-width="${7 / s}" stroke-linejoin="round" stroke-linecap="round"/>`;
  }
  g += `<ellipse cx="-24" cy="4" rx="10" ry="14" fill="${skin}" ${lineAttr}/>`;
  g += `<path d="M-26,-2 Q-20,4 -26,10" fill="none" stroke="${C.hair}" stroke-width="${iw}"/>`;
  g += `<circle cx="-26" cy="24" r="${o.krishna ? 8 : 5.5}" fill="${C.iris}"/>`;
  // bangs over the face, sheen band
  g += `<path fill="${C.hair}" d="M-44,-40 C-50,-80 0,-98 40,-80 C54,-72 60,-56 58,-38 L46,-50 L40,-24 L28,-52 L16,-26 L4,-56 L-8,-30 L-18,-50 L-26,-22 Z"/>`;
  g += `<path fill="${C.moon}" d="M-30,-72 Q4,-88 36,-74 L32,-66 Q4,-79 -28,-64 Z"/>`;
  // eye
  if (o.closed) {
    g += `<path d="M12,-6 Q28,4 44,-6" fill="none" stroke="${C.hair}" stroke-width="${4 / s + 1}" stroke-linecap="round"/>`;
    g += `<path d="M18,0 L14,8 M28,3 L27,11 M38,0 L41,8" stroke="${C.hair}" stroke-width="${iw}" stroke-linecap="round"/>`;
  } else {
    const ry = o.wide ? 11 : 9;
    g += `<ellipse cx="28" cy="-6" rx="13" ry="${ry}" fill="${C.sclera}"/>`;
    g += `<circle cx="31" cy="-5" r="${o.wide ? 7.5 : 7}" fill="${C.iris}"/>`;
    g += `<circle cx="31.5" cy="-4.5" r="3.4" fill="${C.hair}"/>`;
    if (o.reflect) {
      g += `<circle cx="31.5" cy="-4.5" r="2.2" fill="none" stroke="${C.practical}" stroke-width="${2.4 / s}"/>`;
      g += `<path d="M31.5,-8.4 L31.5,-0.6 M27.6,-4.5 L35.4,-4.5 M28.7,-7.3 L34.3,-1.7 M34.3,-7.3 L28.7,-1.7" stroke="${C.practical}" stroke-width="${1.6 / s}"/>`;
    }
    g += `<rect x="26" y="-11" width="3.6" height="3.2" fill="${C.line}"/>`;
    g += `<rect x="34.4" y="-2.2" width="1.8" height="1.6" fill="${C.line}"/>`;
    const lid = o.wide ? -19 : -16;
    g += `<path d="M13,-8 Q28,${lid - 6} 44,-9" fill="none" stroke="${C.hair}" stroke-width="${4 / s + 1}" stroke-linecap="round"/>`;
    if (o.lower) g += `<path d="M17,5 Q30,10 41,2" fill="none" stroke="${C.hair}" stroke-width="${iw * 0.8}" stroke-linecap="round"/>`;
  }
  const by = o.wide ? -34 : o.closed ? -26 : -28;
  g += `<path d="M10,${by + 4} Q28,${by - 6} 46,${by + 2}" fill="none" stroke="${C.hair}" stroke-width="${4 / s + 1}" stroke-linecap="round"/>`;
  // nose and mouth
  g += `<path d="M58,6 L52,16" fill="none" stroke="${C.hair}" stroke-width="${iw}" stroke-linecap="round" opacity="0.6"/>`;
  if (o.open) {
    g += `<path d="M36,35 Q42,33 47,34 Q44,40 38,39 Z" fill="${C.hair}"/>`;
  } else {
    g += `<path d="M38,36 Q46,38 52,34" fill="none" stroke="${C.hair}" stroke-width="${iw}" stroke-linecap="round"/>`;
  }
  if (o.tear) {
    g += `<path d="M30,10 Q31,24 34,34" fill="none" stroke="${C.line}" stroke-width="${2.2 / s}" opacity="0.7"/>`;
    g += `<path d="M34,30 C30,36 31,42 35,42 C39,42 40,36 34,30 Z" fill="${C.moon}" stroke="${C.line}" stroke-width="${1.6 / s}"/>`;
  }
  // crown and feather
  if (o.krishna) {
    g += `<path fill="${C.practical}" stroke="${C.line}" stroke-width="${3 / s}" stroke-linejoin="round" d="M-40,-74 L-36,-132 L-18,-112 L-2,-154 L14,-112 L32,-132 L36,-76 C10,-92 -16,-92 -40,-74 Z"/>`;
    g += `<path d="M-38,-86 Q-2,-100 34,-88" fill="none" stroke="${C.iris}" stroke-width="${5 / s + 1}"/>`;
    g += `<circle cx="-2" cy="-104" r="8" fill="${C.iris}"/>`;
    g += `<path d="M18,-120 Q38,-170 52,-198" fill="none" stroke="${C.hair}" stroke-width="${3 / s + 1}"/>`;
    g += `<g transform="rotate(24 56 -210)"><ellipse cx="56" cy="-210" rx="15" ry="23" fill="${C.hair}"/><ellipse cx="56" cy="-208" rx="10" ry="16" fill="${C.iris}"/><ellipse cx="56" cy="-206" rx="5.5" ry="9" fill="${C.sky}"/></g>`;
  }
  return g;
}

// Front head, origin at the face centre.
function headFront(o) {
  const skin = o.skin ?? C.sky;
  const lineAttr = `stroke="${C.line}" stroke-width="6" stroke-linejoin="round"`;
  let g = "";
  g += `<path fill="${C.hair}" d="M-72,-56 C-82,-112 -34,-134 0,-132 C34,-134 82,-112 72,-56 L84,50 C86,86 72,112 56,124 L44,40 L-44,40 L-56,124 C-72,112 -86,86 -84,50 Z"/>`;
  g += `<path fill="${skin}" ${lineAttr} d="M-20,40 L-22,96 L22,96 L20,40 Z"/>`;
  for (const sx of [-1, 1]) {
    g += `<ellipse cx="${sx * 55}" cy="-6" rx="10" ry="16" fill="${skin}" stroke="${C.line}" stroke-width="3"/>`;
    g += `<circle cx="${sx * 57}" cy="20" r="10" fill="${C.iris}" stroke="${C.line}" stroke-width="2"/>`;
  }
  g += `<path fill="${skin}" ${lineAttr} d="M-54,-44 C-56,-86 -28,-100 0,-100 C28,-100 56,-86 54,-44 C52,0 42,38 20,58 C10,66 -10,66 -20,58 C-42,38 -52,0 -54,-44 Z"/>`;
  g += `<path fill="${C.ink}" opacity="0.2" d="M54,-44 C52,0 42,38 20,58 C12,64 6,65 2,64 C22,30 30,-12 26,-64 C38,-70 50,-60 54,-44 Z"/>`;
  g += `<path fill="${C.hair}" d="M-60,-46 C-58,-104 58,-104 60,-46 L46,-62 L34,-36 L20,-70 L4,-42 L-12,-72 L-26,-38 L-40,-66 Z"/>`;
  g += `<path fill="${C.moon}" d="M-40,-86 Q0,-102 40,-86 L36,-78 Q0,-93 -36,-78 Z"/>`;
  g += `<path fill="${C.practical}" stroke="${C.line}" stroke-width="3" stroke-linejoin="round" d="M-58,-92 L-52,-168 L-28,-138 L0,-202 L28,-138 L52,-168 L58,-92 C20,-108 -20,-108 -58,-92 Z"/>`;
  g += `<path d="M-56,-104 Q0,-120 56,-104" fill="none" stroke="${C.iris}" stroke-width="7"/>`;
  g += `<circle cx="0" cy="-132" r="11" fill="${C.iris}" stroke="${C.line}" stroke-width="2"/>`;
  if (o.feather) {
    g += `<path d="M24,-150 Q44,-210 54,-238" fill="none" stroke="${C.hair}" stroke-width="4"/>`;
    g += `<g transform="rotate(14 56 -252)"><ellipse cx="56" cy="-252" rx="18" ry="28" fill="${C.hair}"/><ellipse cx="56" cy="-250" rx="12" ry="19" fill="${C.iris}"/><ellipse cx="56" cy="-248" rx="6.5" ry="11" fill="${C.sky}"/></g>`;
  }
  // tilak
  g += `<path d="M-9,-72 Q0,-50 9,-72" fill="none" stroke="${C.line}" stroke-width="3"/>`;
  g += `<path d="M0,-74 L0,-56" stroke="${C.accent}" stroke-width="3"/>`;
  for (const sx of [-1, 1]) {
    const ex = sx * 25;
    if (o.closed) {
      g += `<path d="M${ex - 15},-18 Q${ex},-8 ${ex + 15},-18" fill="none" stroke="${C.hair}" stroke-width="5" stroke-linecap="round"/>`;
    } else {
      g += `<ellipse cx="${ex}" cy="-18" rx="15" ry="${o.wide ? 12 : 10}" fill="${C.sclera}"/>`;
      g += `<circle cx="${ex - sx * 1}" cy="-17" r="8.5" fill="${o.fierce ? C.accent : C.iris}"/>`;
      g += `<circle cx="${ex - sx * 1}" cy="-17" r="4.2" fill="${C.hair}"/>`;
      g += `<rect x="${ex - sx * 1 - 6}" y="-24" width="4.5" height="4" fill="${C.line}"/>`;
      g += `<path d="M${ex - 18},-20 Q${ex},${o.wide ? -38 : -34} ${ex + 18},-20" fill="none" stroke="${C.hair}" stroke-width="5" stroke-linecap="round"/>`;
    }
    if (o.fierce) {
      g += `<path d="M${sx * 8},-34 L${sx * 46},-52" stroke="${C.hair}" stroke-width="7" stroke-linecap="round"/>`;
    } else {
      g += `<path d="M${sx * 10},-40 Q${sx * 26},-50 ${sx * 44},-42" fill="none" stroke="${C.hair}" stroke-width="4" stroke-linecap="round"/>`;
    }
  }
  g += `<path d="M2,4 Q7,12 0,15" fill="none" stroke="${C.hair}" stroke-width="3" stroke-linecap="round" opacity="0.6"/>`;
  if (o.fierce) {
    g += `<path d="M-20,28 Q0,52 20,28 Q0,36 -20,28 Z" fill="${C.hair}"/>`;
    g += `<path d="M-14,30 L-10,40 L-6,31 Z M14,30 L10,40 L6,31 Z" fill="${C.line}"/>`;
  } else {
    g += `<path d="M-12,34 Q0,41 12,34" fill="none" stroke="${C.hair}" stroke-width="3" stroke-linecap="round"/>`;
  }
  return g;
}

// ---------------------------------------------------------------- shot 1: establish

function horse(x, y) {
  return `<g transform="translate(${x} ${y})"><path d="M70,-58 C72,-72 40,-78 10,-72 L-18,-74 L-40,-104 L-46,-112 L-50,-102 L-72,-86 L-76,-76 L-60,-72 L-30,-60 L-24,-40 L-28,0 L-19,0 L-12,-34 L-4,-34 L-2,0 L7,0 L6,-38 L50,-38 L52,0 L61,0 L62,-34 L68,-34 L74,0 L83,0 L78,-44 C84,-50 82,-56 70,-58 Z M74,-58 C92,-56 98,-36 90,-18 L84,-20 C86,-36 84,-48 72,-52 Z"/></g>`;
}

function army(seed, x0, x1, faceRight) {
  const rnd = seeded(seed);
  let top = `M${x0},820 `;
  let spears = "";
  let banners = "";
  let torches = "";
  for (let x = x0; x <= x1; x += 16) {
    const y = 742 + rnd() * 12;
    top += `L${x},${r1(y)} L${x + 8},${r1(y - 6 - rnd() * 6)} `;
    if (rnd() < 0.7) {
      const h = 40 + rnd() * 50;
      spears += `M${x + 4},${r1(y)} L${x + 4},${r1(y - h)} `;
      if (rnd() < 0.16) {
        const dir = faceRight ? 1 : -1;
        banners += `M${x + 4},${r1(y - h)} L${x + 4 + dir * 26},${r1(y - h + 8)} L${x + 4},${r1(y - h + 18)} Z `;
      }
    }
    if (rnd() < 0.07) torches += `<rect x="${x}" y="${r1(y - 18)}" width="6" height="10"/>`;
  }
  top += `L${x1},820 Z`;
  // elephants: domes with a howdah, few and far
  let elephants = "";
  for (let i = 0; i < 3; i += 1) {
    const ex = x0 + 80 + rnd() * (x1 - x0 - 160);
    elephants += `<path d="M${r1(ex - 52)},760 C${r1(ex - 52)},700 ${r1(ex + 52)},700 ${r1(ex + 52)},760 Z M${r1(ex - 22)},716 L${r1(ex - 18)},688 L${r1(ex + 18)},688 L${r1(ex + 22)},716 Z"/>`;
  }
  return (
    `<g fill="${C.ink}" opacity="0.62">${elephants}<path d="${top}"/></g>` +
    `<path d="${spears}" stroke="${C.ink}" stroke-width="3" opacity="0.62"/>` +
    `<path d="${banners}" fill="${C.ink}" opacity="0.62"/>` +
    `<g fill="${C.practical}">${torches}</g>`
  );
}

const flagPaths = [
  "M1220,552 C1250,540 1282,562 1316,552 L1310,592 C1278,600 1250,580 1220,592 Z",
  "M1220,552 C1252,560 1284,540 1318,556 L1312,596 C1282,582 1250,602 1220,592 Z",
  "M1220,552 C1246,546 1276,548 1312,560 C1300,572 1302,584 1306,600 C1276,590 1248,588 1220,592 Z",
];

function shot1() {
  let g = `<defs><linearGradient id="sky1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${C.ink}"/><stop offset="0.72" stop-color="${C.sky}"/><stop offset="1" stop-color="${C.ink}"/></linearGradient></defs>`;
  g += `<rect width="1920" height="1080" fill="url(#sky1)"/>`;
  g += stars(11, 70, 0, 1920, 60, 560, 1.2, 2.8, 0.75);
  g += `<circle cx="560" cy="250" r="118" fill="${C.moon}" opacity="0.12"/><circle cx="560" cy="250" r="66" fill="${C.moon}"/>`;
  g += army(3, 0, 880, true);
  g += army(7, 1380, 1920, false);
  // ground
  g += `<path fill="${C.ink}" d="M0,792 C400,780 900,802 1300,794 C1600,788 1800,798 1920,792 L1920,1080 L0,1080 Z"/>`;
  g += `<path d="M0,792 C400,780 900,802 1300,794 C1600,788 1800,798 1920,792" fill="none" stroke="${C.line}" stroke-width="3" opacity="0.3"/>`;
  // chariot, horses, the two figures: one silhouette, rimmed
  let ch = "";
  ch += horse(1006, 798) + horse(1026, 804) + horse(1048, 798);
  ch += `<path d="M1128,756 L1060,744 L1062,738 L1130,748 Z"/>`;
  ch += `<path d="M1132,720 L1232,720 L1238,762 L1128,762 Z"/>`;
  ch += `<circle cx="1180" cy="766" r="34"/>`;
  // Krishna at the reins, Arjuna standing with the bow
  ch += `<path d="M1138,720 L1140,692 Q1150,682 1160,692 L1162,720 Z"/><circle cx="1150" cy="678" r="10"/><path d="M1142,670 L1150,650 L1158,670 Z"/>`;
  ch += `<path d="M1182,720 L1184,668 Q1195,656 1208,668 L1210,720 Z"/><circle cx="1196" cy="650" r="11"/><circle cx="1194" cy="636" r="6"/>`;
  ch += `<rect x="1217" y="552" width="6" height="170"/>`;
  g += `<g fill="${C.ink}" stroke="${C.line}" stroke-width="2" stroke-opacity="0.45" stroke-linejoin="round">${ch}</g>`;
  g += `<path d="M1222,640 Q1246,690 1220,722" fill="none" stroke="${C.ink}" stroke-width="5"/>`;
  g += `<path d="M1180,736 L1180,796 M1150,766 L1210,766 M1159,745 L1201,787 M1201,745 L1159,787" stroke="${C.line}" stroke-width="2" opacity="0.4"/>`;
  flagPaths.forEach((d, i) => {
    g += `<path id="flag${"ABC"[i]}" class="draw${i === 0 ? " on" : ""}" d="${d}" fill="${C.accent}"/>`;
  });
  return `<svg class="world" id="cam1" viewBox="0 0 1920 1080">${g}${letterbox}</svg>`;
}

// ---------------------------------------------------------------- shot 2: approach

function arjunaSeated(raised) {
  let g = "";
  // the bow, leaning against the rail behind him
  g += `<path d="M-250,-360 Q-160,-170 -230,0" fill="none" stroke="${C.line}" stroke-width="14" stroke-linecap="round"/>`;
  g += `<path d="M-250,-360 Q-160,-170 -230,0" fill="none" stroke="${C.hair}" stroke-width="8" stroke-linecap="round"/>`;
  g += `<path d="M-250,-360 L-230,0" stroke="${C.line}" stroke-width="2" opacity="0.7"/>`;
  // armour and sash
  g += `<path fill="${C.ink}" stroke="${C.line}" stroke-width="6" stroke-linejoin="round" d="M-120,0 L-100,-140 Q-80,-178 -30,-186 L40,-182 Q86,-172 96,-132 L116,0 Z"/>`;
  g += `<path fill="${C.accent}" d="M-88,-152 L-62,-172 L104,-12 L78,0 Z"/>`;
  g += `<path d="M-92,-120 Q-60,-150 -30,-176" fill="none" stroke="${C.iris}" stroke-width="5"/>`;
  // near arm
  g += limb("M54,-168 Q84,-130 80,-60 L70,-6", 30, C.skin, 4);
  g += `<path d="M62,-70 L96,-66" stroke="${C.iris}" stroke-width="10"/>`;
  // head
  const head = headSide({ skin: C.skin, scale: 1 });
  g += raised
    ? `<g transform="translate(22 -252) rotate(-14)">${head}</g>`
    : `<g transform="translate(18 -224) rotate(30)">${head}</g>`;
  return `<g transform="translate(700 820)">${g}</g>`;
}

function krishnaStanding(raised) {
  // drawn facing right in local space, mirrored to face Arjuna
  let g = "";
  g += `<path fill="${C.iris}" stroke="${C.line}" stroke-width="6" stroke-linejoin="round" d="M-74,-215 L76,-215 L88,0 L-86,0 Z"/>`;
  g += `<path fill="${C.ink}" opacity="0.2" d="M10,-210 L30,0 L60,0 L40,-210 Z"/>`;
  g += `<path fill="${C.sky}" stroke="${C.line}" stroke-width="6" stroke-linejoin="round" d="M-70,-210 L-74,-292 Q-62,-380 -10,-394 L36,-392 Q78,-380 82,-300 L76,-210 Z"/>`;
  g += `<path fill="${C.ink}" opacity="0.2" d="M-70,-210 L-74,-292 Q-62,-380 -10,-394 Q-40,-330 -36,-210 Z"/>`;
  g += `<path fill="${C.accent}" d="M-78,-228 L80,-228 L78,-200 L-76,-200 Z"/>`;
  g += `<path fill="${C.accent}" d="M-56,-382 L-28,-392 L70,-236 L46,-222 Z"/>`;
  g += `<path d="M-46,-386 Q4,-250 50,-382" fill="none" stroke="${C.moon}" stroke-width="7" stroke-dasharray="1 12" stroke-linecap="round"/>`;
  g += `<path d="M-30,-388 Q4,-330 34,-388" fill="none" stroke="${C.iris}" stroke-width="5"/>`;
  g += `<g transform="translate(6 -468)">${headSide({ skin: C.sky, krishna: true, scale: 1 })}</g>`;
  if (raised) {
    g += limb("M48,-374 L114,-298 L124,-424", 28);
    g += `<circle cx="124" cy="-424" r="15" fill="none" stroke="${C.iris}" stroke-width="7"/>`;
    g += `<path fill="${C.sky}" stroke="${C.line}" stroke-width="4" stroke-linejoin="round" d="M110,-440 L108,-478 Q108,-486 115,-486 L117,-470 L119,-492 Q120,-498 126,-497 L127,-472 L130,-490 Q132,-495 137,-492 L136,-466 L141,-478 Q145,-481 148,-477 L144,-446 Q140,-428 124,-428 Q112,-430 110,-440 Z"/>`;
  } else {
    g += limb("M50,-378 Q88,-350 88,-290 L80,-196", 28);
    g += `<circle cx="81" cy="-206" r="15" fill="none" stroke="${C.iris}" stroke-width="7"/>`;
    g += `<ellipse cx="80" cy="-180" rx="15" ry="19" fill="${C.sky}" stroke="${C.line}" stroke-width="4"/>`;
  }
  return `<g transform="translate(1300 820) scale(-1 1)">${g}</g>`;
}

function shot2() {
  let g = `<defs><linearGradient id="sky2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${C.ink}"/><stop offset="0.68" stop-color="${C.sky}"/><stop offset="1" stop-color="${C.ink}"/></linearGradient></defs>`;
  g += `<rect width="1920" height="1080" fill="url(#sky2)"/>`;
  g += stars(23, 50, 0, 1920, 60, 520, 1.2, 2.6, 0.7);
  g += `<circle cx="1330" cy="330" r="190" fill="${C.moon}" opacity="0.1"/><circle cx="1330" cy="330" r="128" fill="${C.moon}"/>`;
  g += `<g transform="translate(0 40) scale(1 1)">${army(41, 0, 1920, true)}</g>`;
  // canopy poles
  g += `<path fill="${C.ink}" stroke="${C.line}" stroke-width="4" d="M286,830 L286,56 L306,56 L306,830 Z M1690,830 L1690,56 L1710,56 L1710,830 Z"/>`;
  g += `<g id="arjA" class="draw on">${arjunaSeated(false)}</g>`;
  g += `<g id="arjB" class="draw">${arjunaSeated(true)}</g>`;
  g += `<g id="krA" class="draw on">${krishnaStanding(false)}</g>`;
  g += `<g id="krC" class="draw">${krishnaStanding(true)}</g>`;
  // the chariot's side panel, over both figures' legs
  g += `<path fill="${C.ink}" stroke="${C.line}" stroke-width="6" stroke-linejoin="round" d="M230,820 L1770,820 L1790,1010 L210,1010 Z"/>`;
  g += `<path d="M240,856 L1762,856" stroke="${C.iris}" stroke-width="4"/>`;
  let orn = "";
  for (let x = 330; x < 1700; x += 120) orn += `M${x},890 L${x + 14},906 L${x},922 L${x - 14},906 Z `;
  g += `<path d="${orn}" fill="${C.iris}"/>`;
  return `<svg class="world" viewBox="0 0 1920 1080">${g}${letterbox}</svg>`;
}

// ---------------------------------------------------------------- shot 3: sakuga

const CX = 1080;
const torsoPath = "M-130,440 Q0,412 130,440 L122,560 Q108,680 70,770 L-70,770 Q-108,680 -122,560 Z";

function torso(cosmos) {
  let g = "";
  g += `<path fill="${C.iris}" stroke="${C.line}" stroke-width="6" stroke-linejoin="round" d="M-76,760 L76,760 L112,1010 L-112,1010 Z"/>`;
  g += `<path fill="${C.ink}" opacity="0.2" d="M10,770 L30,1010 L64,1010 L42,770 Z"/>`;
  if (cosmos) {
    g += `<path fill="${C.ink}" d="${torsoPath}"/>`;
    g += `<g clip-path="url(#torsoClip)">`;
    g += stars(97, 70, -130, 130, 420, 770, 1.2, 3.4, 0.95);
    g += `<g transform="translate(-24 610) rotate(-24)" fill="none" stroke="${C.moon}" stroke-width="3" opacity="0.8"><ellipse rx="70" ry="22"/><ellipse rx="44" ry="13"/></g>`;
    g += `<circle cx="-24" cy="610" r="9" fill="${C.line}"/>`;
    g += `<circle cx="52" cy="510" r="14" fill="${C.practical}"/><circle cx="52" cy="510" r="22" fill="none" stroke="${C.practical}" stroke-width="2"/>`;
    g += `<circle cx="-60" cy="700" r="10" fill="${C.accent}"/><circle cx="64" cy="690" r="7" fill="${C.iris}"/>`;
    g += `</g>`;
    g += `<path fill="none" stroke="${C.line}" stroke-width="6" stroke-linejoin="round" d="${torsoPath}"/>`;
  } else {
    g += `<path fill="${C.sky}" stroke="${C.line}" stroke-width="6" stroke-linejoin="round" d="${torsoPath}"/>`;
    g += `<path fill="${C.ink}" opacity="0.2" d="M130,440 L122,560 Q108,680 70,770 L40,770 Q82,650 92,446 Z"/>`;
    g += `<path d="M-64,540 Q-34,556 -6,544 M64,540 Q34,556 6,544" fill="none" stroke="${C.hair}" stroke-width="3" opacity="0.6"/>`;
  }
  g += `<path fill="${C.accent}" d="M-82,748 L82,748 L80,780 L-80,780 Z"/>`;
  g += `<path d="M-70,446 Q0,524 70,446" fill="none" stroke="${C.iris}" stroke-width="5"/>`;
  g += `<circle cx="0" cy="500" r="12" fill="${C.iris}" stroke="${C.line}" stroke-width="3"/>`;
  g += `<path d="M-112,452 Q-60,700 0,716 Q60,700 112,452" fill="none" stroke="${C.moon}" stroke-width="8" stroke-dasharray="1 13" stroke-linecap="round"/>`;
  g += `<path d="M-112,452 Q-60,700 0,716 Q60,700 112,452" fill="none" stroke="${C.accent}" stroke-width="9" stroke-dasharray="1 41" stroke-linecap="round"/>`;
  return g;
}

function bracelet(x, y) {
  return `<circle cx="${x}" cy="${y}" r="15" fill="none" stroke="${C.iris}" stroke-width="6"/>`;
}
function palm(x, y, r = 20) {
  return `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r * 1.3}" fill="${C.sky}" stroke="${C.line}" stroke-width="4"/>`;
}

// held objects, drawn at the origin
const items = {
  chakra: (s = 1) =>
    `<g transform="scale(${s})"><circle r="34" fill="${C.practical}" stroke="${C.line}" stroke-width="3"/><circle r="40" fill="none" stroke="${C.practical}" stroke-width="5" stroke-dasharray="4 6"/><path d="M0,-30 L0,30 M-30,0 L30,0 M-21,-21 L21,21 M21,-21 L-21,21" stroke="${C.hair}" stroke-width="3"/><circle r="10" fill="${C.iris}"/></g>`,
  conch: (s = 1) =>
    `<g transform="scale(${s})"><path d="M-24,22 C-34,-10 -12,-42 20,-38 C42,-32 38,0 22,10 C10,18 -2,26 -24,22 Z" fill="${C.moon}" stroke="${C.line}" stroke-width="3"/><path d="M-12,12 C-12,-14 8,-26 22,-20 C30,-12 22,-2 12,0" fill="none" stroke="${C.hair}" stroke-width="3"/></g>`,
  lotus: (s = 1) =>
    `<g transform="scale(${s})" fill="${C.accent}" stroke="${C.line}" stroke-width="3" stroke-linejoin="round"><path d="M0,10 C-14,-6 -10,-28 0,-40 C10,-28 14,-6 0,10 Z"/><path d="M0,12 C-24,6 -36,-12 -34,-24 C-18,-22 -6,-10 0,12 Z"/><path d="M0,12 C24,6 36,-12 34,-24 C18,-22 6,-10 0,12 Z"/></g>`,
  mace: (s = 1) =>
    `<g transform="scale(${s})"><path d="M0,30 L0,-40" stroke="${C.hair}" stroke-width="9"/><circle cy="-54" r="24" fill="${C.iris}" stroke="${C.line}" stroke-width="3"/></g>`,
  sword: (s = 1) =>
    `<g transform="scale(${s})"><path d="M-5,20 L-6,-90 L0,-104 L6,-90 L5,20 Z" fill="${C.line}"/><path d="M-18,22 L18,22" stroke="${C.iris}" stroke-width="8"/></g>`,
  flame: (s = 1) =>
    `<g transform="scale(${s})"><path d="M0,24 C-26,10 -20,-20 0,-50 C20,-20 26,10 0,24 Z" fill="${C.practical}" stroke="${C.line}" stroke-width="3"/></g>`,
};

// The four-arm figure and the full form share these front arms.
function frontArms(withItems) {
  let g = "";
  g += limb("M-125,455 L-200,600 L-196,446", 30);
  g += bracelet(-197, 470) + palm(-196, 424, 22);
  g += limb("M125,455 L172,600 L162,724", 30);
  g += bracelet(163, 712) + palm(160, 748, 21);
  if (withItems) g += `<g transform="translate(166 772)">${items.lotus(1)}</g>`;
  return g;
}

function upperArms() {
  let g = "";
  g += limb("M-110,452 L-250,340 L-306,214", 28);
  g += bracelet(-302, 226) + palm(-308, 196, 20);
  g += `<g transform="translate(-312 156)">${items.chakra(1)}</g>`;
  g += limb("M110,452 L250,340 L306,214", 28);
  g += bracelet(302, 226) + palm(308, 196, 20);
  g += `<g transform="translate(316 158)">${items.conch(1)}</g>`;
  return g;
}

function armFan() {
  // two layers of arms on two shoulder pivots, angles mirrored left to right
  const itemCycle = ["chakra", "sword", "lotus", "mace", "flame", "conch", "sword", "flame"];
  let back = "";
  let front = "";
  const layers = [
    { angles: [146, 166, 186, 206, 226, 246, 266], len: 470, w: 24, layer: "back" },
    { angles: [136, 156, 176, 196, 216, 236, 256], len: 392, w: 28, layer: "front" },
  ];
  let k = 0;
  for (const L of layers) {
    for (const side of [-1, 1]) {
      const px = side * 112;
      const py = 470;
      for (const a0 of L.angles) {
        const a = side < 0 ? a0 : 180 - a0;
        const rad = (a * Math.PI) / 180;
        const ex = px + Math.cos(rad) * L.len * 0.5 + Math.cos(rad + side * 0.25) * 8;
        const ey = py + Math.sin(rad) * L.len * 0.5;
        const hx = px + Math.cos(rad) * L.len;
        const hy = py + Math.sin(rad) * L.len;
        let s = limb(`M${px},${py} L${r1(ex)},${r1(ey)} L${r1(hx)},${r1(hy)}`, L.w, C.sky, 4);
        s += bracelet(r1(px + Math.cos(rad) * (L.len - 30)), r1(py + Math.sin(rad) * (L.len - 30)));
        s += palm(r1(hx + Math.cos(rad) * 10), r1(hy + Math.sin(rad) * 10), 16);
        const item = items[itemCycle[k % itemCycle.length]];
        k += 1;
        if (L.layer === "back" || k % 2 === 0) {
          s += `<g transform="translate(${r1(hx + Math.cos(rad) * 44)} ${r1(hy + Math.sin(rad) * 44)}) rotate(${r1(a + 90)})">${item(0.72)}</g>`;
        }
        if (L.layer === "back") back += s;
        else front += s;
      }
    }
  }
  return { back, front };
}

function cosmicForm() {
  const fan = armFan();
  let g = "";
  g += fan.back;
  g += fan.front;
  // side heads behind the centre head: the outer pair are the terrible faces
  g += `<g transform="translate(-282 392) scale(0.66)">${headFront({ fierce: true })}</g>`;
  g += `<g transform="translate(282 392) scale(0.66)">${headFront({ fierce: true })}</g>`;
  g += `<g transform="translate(-152 360) scale(0.8)">${headFront({})}</g>`;
  g += `<g transform="translate(152 360) scale(0.8)">${headFront({})}</g>`;
  g += torso(true);
  g += upperArms();
  g += `<g transform="translate(0 330)">${headFront({ feather: true, wide: true })}</g>`;
  g += frontArms(true);
  return g;
}

function smearArms(count, len, spread) {
  let g = "";
  for (const side of [-1, 1]) {
    const px = side * 112;
    const py = 470;
    for (let i = 0; i < count; i += 1) {
      const a0 = 180 - spread / 2 + (spread * i) / (count - 1);
      const a = side < 0 ? a0 : 180 - a0;
      const rad = (a * Math.PI) / 180;
      const nx = -Math.sin(rad);
      const ny = Math.cos(rad);
      const p1 = `${r1(px + nx * 16)},${r1(py + ny * 16)}`;
      const p2 = `${r1(px - nx * 16)},${r1(py - ny * 16)}`;
      const tip = `${r1(px + Math.cos(rad) * len)},${r1(py + Math.sin(rad) * len)}`;
      g += `<path d="M${p1} L${tip} L${p2} Z" fill="${C.sky}" stroke="${C.line}" stroke-width="4" stroke-linejoin="round"/>`;
    }
  }
  return g;
}

function shot3() {
  let g = `<defs><linearGradient id="sky3" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${C.ink}"/><stop offset="0.6" stop-color="${C.sky}"/><stop offset="1" stop-color="${C.ink}"/></linearGradient><clipPath id="torsoClip"><path transform="translate(${CX} 0)" d="${torsoPath}"/></clipPath></defs>`;
  g += `<rect width="1920" height="1080" fill="url(#sky3)"/>`;
  g += stars(61, 90, 0, 1920, 60, 760, 1.2, 3, 0.75);

  // the light of the full form: disc and rays, shown from drawing 7; the rays step on ones
  g += `<g id="glory" class="draw"><circle cx="${CX}" cy="420" r="440" fill="${C.practical}" opacity="0.18"/><g id="rays">${rayField(CX, 420, 330, 900, 640, 40)}</g><circle cx="${CX}" cy="420" r="330" fill="${C.practical}"/></g>`;

  const fig = (inner, extra = "") => `<g transform="translate(${CX} 0)${extra}">${inner}</g>`;
  const headAt = (o, y = 330) => `<g transform="translate(0 ${y})">${headFront({ feather: true, ...o })}</g>`;

  // 1 · hero frame: abhaya raised, the other hand low
  let d1 = fig(torso(false) + headAt({}) + frontArms(false));
  // 2 · anticipation: draw in, head bowed, arms crossed
  let d2 = fig(
    torso(false) +
      headAt({ closed: true }, 356) +
      limb("M-125,470 L-46,606 L92,520", 30) +
      limb("M125,470 L46,606 L-92,520", 30) +
      palm(96, 516, 20) +
      palm(-96, 516, 20),
    " translate(0 26) scale(0.97 0.95) translate(0 30)",
  );
  // 3 · the burst: arms flung wide, a first star of light, speed lines
  let speed = "";
  for (let i = 0; i < 10; i += 1) {
    const a = (Math.PI * 2 * i) / 10 + 0.2;
    speed += `M${r1(CX + Math.cos(a) * 360)},${r1(400 + Math.sin(a) * 360)} L${r1(CX + Math.cos(a) * 760)},${r1(400 + Math.sin(a) * 760)} `;
  }
  let d3 =
    starburst(CX, 400, 130, 300, 16, C.practical) +
    `<path d="${speed}" stroke="${C.line}" stroke-width="5" stroke-linecap="round"/>` +
    fig(
      torso(false) +
        headAt({ wide: true }, 318) +
        limb("M-125,450 L-300,384 L-450,300", 30) +
        limb("M125,450 L300,384 L450,300", 30) +
        palm(-470, 290, 22) +
        palm(470, 290, 22),
      " translate(0 -14)",
    );
  // 4 · smear: the figure stretched upward, arms smeared into a fan, heads into a band
  let d4 =
    starburst(CX, 420, 420, 1400, 24, C.practical) +
    `<g transform="translate(0 1000) scale(1 1.12) translate(0 -1000)">` +
    fig(
      smearArms(7, 560, 150) +
        `<ellipse cx="0" cy="340" rx="270" ry="70" fill="${C.sky}" stroke="${C.line}" stroke-width="4"/>` +
        torso(false) +
        headAt({ wide: true }, 330),
    ) +
    `</g>`;
  // 5 · four arms: chakra and conch above, lotus below; the disc opens
  let d5 =
    `<circle cx="${CX}" cy="400" r="300" fill="${C.practical}"/>` +
    fig(torso(false) + upperArms() + headAt({ wide: true }) + frontArms(true));
  // 6 · smear: more arms as streaks, the heads multiplying into a band
  let d6 =
    starburst(CX, 410, 360, 470, 36, C.practical) +
    `<g transform="translate(0 1000) scale(1 1.05) translate(0 -1000)">` +
    fig(
      smearArms(9, 520, 170) +
        `<ellipse cx="0" cy="360" rx="360" ry="84" fill="${C.sky}" stroke="${C.line}" stroke-width="4"/>` +
        torso(true) +
        upperArms() +
        headAt({ wide: true }) +
        frontArms(true),
    ) +
    `</g>`;
  // 7 · the full form, overshooting; 8 · settled
  const form = cosmicForm();
  let d7 = `<g transform="translate(${CX} 560) scale(1.045) translate(${-CX} -560)">${fig(form)}</g>`;
  let d8 = fig(form);

  [d1, d2, d3, d4, d5, d6, d7, d8].forEach((d, i) => {
    g += `<g id="k${i + 1}" class="draw${i === 0 ? " on" : ""}">${d}</g>`;
  });

  // Arjuna in the foreground, his back to us, looking up
  g += `<path fill="${C.ink}" stroke="${C.line}" stroke-width="5" stroke-linejoin="round" d="M-20,1010 L-20,930 C60,904 150,900 210,930 C200,890 196,846 214,808 C200,770 214,744 240,730 C224,700 236,664 270,658 C304,654 326,682 316,712 C358,722 392,760 396,812 C400,860 380,900 352,924 C410,940 460,972 480,1010 Z"/>`;
  g += `<path d="M234,736 Q268,722 312,732" fill="none" stroke="${C.accent}" stroke-width="8"/>`;
  return `<svg class="world" viewBox="0 0 1920 1080">${g}${letterbox}</svg>`;
}

// ---------------------------------------------------------------- shot 4: button

function shot4() {
  let g = `<defs><linearGradient id="sky4" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="${C.ink}"/><stop offset="1" stop-color="${C.sky}"/></linearGradient></defs>`;
  g += `<rect width="1920" height="1080" fill="url(#sky4)"/>`;
  g += stars(83, 60, 0, 1920, 60, 1000, 1.2, 2.6, 0.6);
  // the edge of the form's disc, off right: the shot's one practical light
  g += `<circle cx="2330" cy="380" r="560" fill="${C.practical}"/>`;
  // armour
  g += `<path fill="${C.ink}" stroke="${C.line}" stroke-width="6" stroke-linejoin="round" d="M250,1010 L300,800 Q340,720 440,700 L560,694 Q700,700 780,756 Q850,810 880,1010 Z"/>`;
  g += `<path d="M440,714 Q580,770 760,730" fill="none" stroke="${C.iris}" stroke-width="8"/>`;
  g += `<path fill="${C.accent}" d="M470,720 L530,708 L880,1010 L800,1010 Z"/>`;
  const s = 3;
  const head = (o) => `<g transform="translate(560 432) scale(${s})">${headSide({ skin: C.skin, scale: s, rim: true, lower: true, reflect: true, ...o })}</g>`;
  g += `<g id="bA" class="draw on">${head({ wide: true, open: true })}</g>`;
  g += `<g id="bB" class="draw">${head({ closed: true })}</g>`;
  g += `<g id="bC" class="draw">${head({ wide: true, tear: true })}</g>`;
  return `<svg class="world" viewBox="0 0 1920 1080">${g}${letterbox}</svg>`;
}

// ---------------------------------------------------------------- timeline

// Clip windows straddle each cut by the dip: the outgoing shot ends 0.05s after the
// cut, under a full dip; the incoming one starts 0.1s before, underneath it.
const script = `
      const tl = gsap.timeline({ paused: true });
      const f = (n) => n / ${FPS};

      function dip(id, cut) {
        tl.to(id, { opacity: 1, duration: 0.25, ease: "power2.in" }, cut - 0.25);
        tl.to(id, { opacity: 0, duration: 0.35, ease: "power2.out" }, cut + 0.05);
      }
      function swap(out, into, frame) {
        tl.set(out, { opacity: 0 }, f(frame));
        tl.set(into, { opacity: 1 }, f(frame));
      }

      // 1 · establish: the one camera move, and the flag on twos
      tl.fromTo("#cam1", { scale: 1 }, { scale: 1.06, duration: 2.5, ease: "power1.inOut" }, 0);
      const flags = ["#flagA", "#flagB", "#flagC"];
      for (let n = 2; n < 60; n += 2) {
        tl.set(flags, { opacity: 0 }, f(n));
        tl.set(flags[(n / 2) % 3], { opacity: 1 }, f(n));
      }
      dip("#dip1", 2.5);

      // 2 · approach: Arjuna looks up, then Krishna raises his hand. Camera locked.
      swap("#arjA", "#arjB", 84);
      swap("#krA", "#krC", 100);
      dip("#dip2", 5);

      // 3 · sakuga: anticipate, burst, smear, four arms, smear, overshoot, settle
      const draws = [["#k1", 120], ["#k2", 132], ["#k3", 136], ["#k4", 138], ["#k5", 140], ["#k6", 144], ["#k7", 146], ["#k8", 150]];
      for (let i = 1; i < draws.length; i += 1) swap(draws[i - 1][0], draws[i][0], draws[i][1]);
      tl.set("#glory", { opacity: 1 }, f(146));
      for (let n = 147; n < 218; n += 1) {
        tl.set("#rays", { attr: { transform: "rotate(" + ((n - 146) * 0.6).toFixed(1) + " ${CX} 420)" } }, f(n));
      }
      dip("#dip3", 9);

      // 4 · button: a blink inside the hold, then the tear; last 8 frames to ink
      swap("#bA", "#bB", 252);
      swap("#bB", "#bC", 254);
      tl.to("#s4", { opacity: 0, duration: f(8), ease: "none" }, f(280));

      window.__timelines = window.__timelines || {};
      window.__timelines["film"] = tl;
`;

const html = `<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <title>Vishwaroopam — html-anime</title>
    <!-- Built by tools/build.mjs. Edit that, then rebuild. -->
    <style>
      html,
      body {
        margin: 0;
        background: ${C.ink};
      }
      #root {
        position: relative;
        width: 1920px;
        height: 1080px;
        overflow: hidden;
        background: ${C.ink};
      }
      .clip {
        position: absolute;
        inset: 0;
        overflow: hidden;
      }
      .world {
        width: 1920px;
        height: 1080px;
      }
      #cam1 {
        transform-origin: 62% 68%;
      }
      #s1 { z-index: 4; }
      #s2 { z-index: 3; }
      #s3 { z-index: 2; }
      #s4 { z-index: 1; }
      .dip {
        z-index: 10;
        opacity: 0;
        background: ${C.ink};
      }
      #dip3 {
        background: ${C.accent};
      }
      .draw {
        opacity: 0;
      }
      .draw.on {
        opacity: 1;
      }
    </style>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
  </head>
  <body>
    <div id="root" data-composition-id="film" data-start="0" data-duration="12" data-width="1920" data-height="1080">
      <div id="s1" class="clip" data-start="0" data-duration="2.55" data-track-index="1">
        ${shot1()}
      </div>
      <div id="s2" class="clip" data-start="2.4" data-duration="2.65" data-track-index="2">
        ${shot2()}
      </div>
      <div id="s3" class="clip" data-start="4.9" data-duration="4.15" data-track-index="1">
        ${shot3()}
      </div>
      <div id="s4" class="clip" data-start="8.9" data-duration="3.1" data-track-index="2">
        ${shot4()}
      </div>
      <div id="dip1" class="clip dip" data-start="2.25" data-duration="0.7" data-track-index="3"></div>
      <div id="dip2" class="clip dip" data-start="4.75" data-duration="0.7" data-track-index="3"></div>
      <div id="dip3" class="clip dip" data-start="8.75" data-duration="0.7" data-track-index="3"></div>
    </div>
    <script>${script}    </script>
  </body>
</html>
`;

const out = join(dirname(fileURLToPath(import.meta.url)), "..", "index.html");
writeFileSync(out, html);

// The sheet's rule: no hex that is not on it.
const used = new Set(html.match(/#[0-9a-fA-F]{6}\b/g));
const allowed = new Set(Object.values(C));
const stray = [...used].filter((h) => !allowed.has(h.toLowerCase()));
if (stray.length) throw new Error("Hex not on the sheet: " + stray.join(", "));
console.log(`wrote ${out} (${(html.length / 1024).toFixed(0)} KB), ${used.size} hexes, all on the sheet`);
