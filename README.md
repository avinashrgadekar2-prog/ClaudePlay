# ClaudePlay

## Skills

- **reanimate** (`.claude/skills/reanimate/`): clone an animation from a live site, screen recording, video, gif or Lottie file into this codebase, then record the copy and compare it frame by frame against the original until it matches. Vendored from [NiazMorshed2007/reanimate](https://github.com/NiazMorshed2007/reanimate) at commit `3f7a55a` (MIT, see the skill's `LICENSE`).

  Usage in Claude Code: `/reanimate the hero entrance on https://example.com, into components/Hero.tsx`

  Needs [Bun](https://bun.sh) 1.1+. The first run executes `scripts/setup.sh`, which installs Playwright, Chromium and a static ffmpeg (~250 MB).
