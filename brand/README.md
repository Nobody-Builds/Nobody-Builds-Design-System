# Brand sources

| File | What it is |
|---|---|
| `nobody-builds-brand-guidelines-v1.pdf` | The brand guidelines, all 17 pages in one PDF |
| `guidelines/png/01.png` … `17.png` | The same pages as 1440 × 1000 PNGs |
| `logo-masters.png` | The one-page logo overview: lockups in full colour and reversed, the app tile, the seven colours, Gilroy and Unbounded |
| `source/symbol.svg` | Background-free builder, used for symbols and lockups |
| `source/icon.svg` | Rounded Night Shift app tile |
| `source/icon-small.svg` | Simplified tile drawn for 16–64 px, including the favicon |
| `source/square.svg` | Full-bleed Night Shift square for larger icon PNGs and the square mascot export |

Run `python scripts/build-tokens.py` before `python scripts/build-assets.py`. The asset script renders
the four SVGs with `/opt/homebrew/bin/rsvg-convert` and writes the artwork in `logo/`, `icons/`, `mascot/`
and `logo-masters.png`. Run `python scripts/build-guidelines.py` last to regenerate the pages and PDF.
