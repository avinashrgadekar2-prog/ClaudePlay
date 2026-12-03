# ClaudePlay

## Skills

- **reanimate** (`.claude/skills/reanimate/`): clone an animation from a live site, screen recording, video, gif or Lottie file into this codebase, then record the copy and compare it frame by frame against the original until it matches. Vendored from [NiazMorshed2007/reanimate](https://github.com/NiazMorshed2007/reanimate) at commit `3f7a55a` (MIT, see the skill's `LICENSE`).

  Usage in Claude Code: `/reanimate the hero entrance on https://example.com, into components/Hero.tsx`

  Needs [Bun](https://bun.sh) 1.1+. The first run executes `scripts/setup.sh`, which installs Playwright, Chromium and a static ffmpeg (~250 MB).

- **html-anime** (`.claude/skills/html-anime-{direct,cel,timing,camera,render}/`): draw a short anime film as one HTML file (SVG cels plus a GSAP timeline) that [HyperFrames](https://github.com/heygen-com/hyperframes) seeks and renders. A logline becomes a shot sheet (8, 12 or 20 s, one sakuga shot, a closed colour script); the agent draws the sheet into `films/<slug>/index.html`. `films/roof/` is the 8 s reference film. It shows the file shape and the colour-dip cut and is not meant to be remixed. Vendored from [wasely/html-anime](https://github.com/wasely/html-anime) at commit `cc2b48c` (MIT, see `.claude/skills/html-anime-direct/LICENSE`; the reference film's font is OFL, see `films/roof/fonts/NOTICE.txt`). Skill-to-skill paths now point at `.claude/skills/`, and the sheet compiler lives in `.claude/skills/html-anime-direct/harness/` (test: `npm test` there).

  Usage in Claude Code: write a logline (`an html-anime: on a temple roof at dusk, a boy lifts a flute`) or paste a sheet from [the html-anime site](https://wasely.github.io/html-anime/). A film is done when `npx hyperframes lint` and `npx hyperframes validate` pass in its folder. `npx hyperframes preview` plays it.
