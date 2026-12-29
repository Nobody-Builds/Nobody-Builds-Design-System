# Nobody-Builds-Design-System

The Nobody Builds design system: brand, logo masters, the builder mascot, icons, fonts, design tokens, components
and product rules. Version [1.1.0](docs/changelog.md). Use it as a git submodule in any Nobody Builds project so every surface draws from one source.

```bash
git submodule add https://github.com/Nobody-Builds/Nobody-Builds-Design-System.git design
```

**Browse it at [nobody-builds.github.io/Nobody-Builds-Design-System](https://nobody-builds.github.io/Nobody-Builds-Design-System/)**:
the logo masters, the mascot, colours, type, voice, every design token, components and the rules, published from this
repository by `site/` on every push to `main`. To run it locally: `cd site && npm install && npm run dev`.

## Contents

| Folder | What it holds |
|---|---|
| `brand/` | Vector sources, the logo overview, and the 17-page brand guidelines in PNG and PDF |
| `logo/` | Seven vector and PNG masters for the symbol, lockups and app tile |
| `mascot/` | Nobu: the logo drawing as PNGs, and `nobu/`, the animated 3D character |
| `icons/` | `favicon.svg`, PNG app icons (16, 32, 180, 192, 512) and the 1200×630 social card |
| `fonts/` | Gilroy Regular, Medium, Semibold and Bold (WOFF), plus Unbounded (WOFF2). Legacy faces retained. See `fonts/README.md`. |
| `tokens/` | `tokens.css` (`@font-face` + light/dark colour variables as RGB triplets) and `tokens.json` (the same colours as hex, plus the seven brand colours) |
| `docs/` | The rules: start with [current rules](docs/current-rules.md). Also [product rules](docs/product-rules.md), [UX spec](docs/ux-spec.md), [components](docs/components.md), [decisions](docs/decisions.md) and more |
| `examples/web/` | Every component working, in light and dark. Open `index.html` in a browser |
| `screenshots/ux/` | Screenshots for the site's UX pages, once there are screens |
| `scripts/` | `build-assets.py`, `build-guidelines.py` and `build-tokens.py` for artwork, guidelines and tokens |
| `site/` | The Starlight website published to GitHub Pages; `scripts/sync-kit.mjs` copies the kit in at build time |

## Brand at a glance

- **Colours ("Daylight"):** Night Shift `#0D172E`, Blueprint `#2A62AB`, Hard Hat `#FECB38`, Sky `#D0E1F7`,
  Butter `#FDDCB7`, Brick `#FB804C`, Paper `#F5F7FB`. The colours come from the logo drawing. Every product logo follows the [logo family](docs/logo-family.md).
  Blue does the work, yellow is the one bold moment. Never yellow or Brick text on Paper. Every status
  pairs colour with a word or icon.
- **Type:** Gilroy Semibold/Bold for headings, Gilroy Regular/Medium for body and interface text,
  Unbounded for one short accent phrase per layout.
- **Logo:** the builder, used as supplied: no stretching, rotating, recolouring, redrawing or effects. Clear
  space is a quarter of the builder's height on every side. Start at 48 px tall for the symbol and 180 px
  wide for the primary lockup. Use the tuned app icon at 16–64 px and SVG for larger artwork.
- **Mascot:** Nobu, the same builder, asleep on the job on a half-built brick wall. It's the joke in the name. The
  friendly face for empty states, onboarding and merch. He never smiles. See [his guide](docs/nobu.md).
- **Voice:** clear, warm and specific, with a dry sense of humour, never in an error. "Nothing built yet. Lay
  the first brick." Brand name in copy: Nobody Builds. Wordmark: nobody builds.

Nobody Builds makes open-source projects nobody asked for, built for fun.

## Using the tokens

```css
@import "design/tokens/tokens.css";

body { background: rgb(var(--color-bg)); color: rgb(var(--color-ink)); font-family: var(--font-sans); }
h1, h2, h3 { font-family: var(--font-display); font-weight: 600; }
.button-primary { background: rgb(var(--color-accent)); color: rgb(var(--color-on-accent)); }
```

Add the class `dark` to `<html>` for dark mode. The font URLs in `tokens.css` are relative to the
`tokens/` folder. The token names match the Space Works kit, so a project can switch between the two.

## Changing it

Raise `VERSION`, add an entry to the [changelog](docs/changelog.md) and run the checks. A push to `main` publishes the
site, the tag and the release. See [delivery](docs/delivery.md) and [what differs from Space Works](docs/compared-with-space-works.md).

```bash
python3 scripts/check.py
```

## Rebuilding the kit

```bash
pip install -r scripts/requirements.txt
python scripts/build-tokens.py    # tokens.css + tokens.json, fails if any text pair loses contrast
python scripts/build-assets.py    # logo/, icons/, mascot/, brand/logo-masters.png
python scripts/build-guidelines.py  # brand/guidelines/png/01-17.png + the PDF
```

The artwork sources are in [brand/source](brand/source). PNG exports use `/opt/homebrew/bin/rsvg-convert`.
On Paper, the symbol uses the source outline as supplied. On Night Shift, the dark symbol adds a thin Paper
edge behind that outline so the hat, hoodie and bricks stay distinct.

## Credits

The structure of this kit and site follows the
[Space Works design system](https://github.com/SpaceWorks-Labs/SpaceWorks-Design-System). The site's light/dark switch uses the
same animation as [Space Works Events](https://github.com/SpaceWorks-Labs/SpaceWorks-Events): the new theme is
revealed as a soft-edged circle growing from the toggle (View Transitions), with a colour cross-fade where
that isn't supported and an instant switch for reduced motion. The visual identity — colour,
type, logo, mascot and voice — is Nobody Builds' own, taken from the builder illustration.

## License

Nobody Builds design assets in this repository are licensed under the
**[GNU Affero General Public License v3](LICENSE)** (`AGPL-3.0-or-later`).

Third-party material keeps its own licence and is not relicensed: the fonts in `fonts/` (see
`fonts/LICENSES/` and [fonts/README.md](fonts/README.md)).
