# Nobody-Builds-Design-System

The design system for Nobody Builds, modelled on SpaceWorks-Labs/SpaceWorks-Design-System (same folders, token
names and Starlight site). The brand is Nobody Builds' own. This file and `AGENTS.md` are identical: change both.

## Start here

1. `docs/current-rules.md`: the short list that wins when pages disagree.
2. `docs/decisions.md`: why. Read it before changing a rule, and add an entry when you do.
3. The page for your task: `product-rules`, `ux-spec`, `components`, `voice-and-content`, `accessibility`,
   `theming`, `motion` or `delivery`, all in `docs/`.

## Rules for this repository

- **It is public.** Never add screens, numbers, plans, names or keys from a private product. Write "a tool".
- **Keep it small.** Add a page or a part only when real work needs it.
- **Every change to `main` has a version:** raise `VERSION`, the `README.md` and `site/package.json` (run `npm install` in `site/`
  so the lock file follows) and add an entry to `docs/changelog.md`. The workflow makes the tag and release.
- **Before pushing:** `python3 scripts/check.py && (cd site && npm run build)`.
- British English, sentence case, plain words. Unknown stays marked as unknown.

## How it works

- **Artwork is vector.** The four SVG masters live in `brand/source/`. Rebuild `logo/`, `icons/`, `mascot/` and
  `brand/logo-masters.png` with `python scripts/build-assets.py`. It uses `/opt/homebrew/bin/rsvg-convert`.
- **Tokens are generated.** Edit `scripts/build-tokens.py` and run it. It refuses to write if a colour pair fails.
  Keep the 54 colour names per theme identical to the Space Works kit.
- **Site:** `site/` (Astro 7 and Starlight). `npm run build` first runs `scripts/sync-kit.mjs`, which copies the kit
  into git-ignored folders and publishes every page in `docs/`. A new page there goes in its `specPages` list.
  CSS prefix is `nb-`. The palette in `site/src/styles/custom.css` is kept by hand to match the tokens.
- **Base path** is `/Nobody-Builds-Design-System`. Frontmatter links and raw `<img src>` must include it.
- **Examples:** `examples/web/` shows every component. Plain HTML and CSS, colours only from the tokens.
- **Guidelines:** `python scripts/build-guidelines.py` (after build-assets) draws the 17 pages and the PDF.
- **Python packages:** `scripts/requirements.txt`. `check.py` and `build-tokens.py` need none.
- **Theme button:** `site/src/components/ThemeSelect.astro` and the `nb-theme-*` rules at the end of `custom.css`.
- **Placeholders** (`nb-todo`): screenshots of real screens.
