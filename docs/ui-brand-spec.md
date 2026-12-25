# Nobody Builds brand → UI: design-system spec

How the Nobody Builds brand becomes an interface: every token and where it comes from, contrast, states,
status pills, type scale, shape and logo use.

**Source rule.** The four SVGs in `brand/source/` are the artwork masters. The seven brand colours come from
the navy field, hoodie, hard hat, bricks and face, with a tint of the blue Zs for Sky and a cool Paper canvas.
The darker orange `#D15E35` stays in the artwork as brick shading. Green and red are reserved for statuses.

**Reproducibility.** The token values and contrast ratios come from `scripts/build-tokens.py`. It holds the values,
checks every documented text pair against WCAG 2.2 (4.5:1 text, 3:1 non-text UI) and refuses to write
`tokens/tokens.css` and `tokens/tokens.json` if any pair fails. Run `python scripts/build-tokens.py -v` to print
every ratio.

---

## 0. Key decisions

| # | Decision | Why |
|---|---|---|
| D1 | Paper in light mode, Night Shift in dark mode. | Navy comes from the logo. |
| D2 | Blueprint for light actions, bright Z blue for dark actions. | Both labels clear 4.5:1. |
| D3 | `brand` defaults to the accent and may be overridden per project. **`emphasis` = Hard Hat**, Nobody Builds' own, never overridden: one bold moment per layout. | Same contract as the Space Works kit. Yellow is louder as one moment than as every button. |
| D4 | Sky fills large areas. Butter is a small highlight. | Both take Night Shift text above 13:1. |
| D5 | `warn` = **Brick**. `success` is a soft green and `danger` a red, outside the seven. | The drawing has no green or red; status needs them. |
| D6 | Token names are identical to the Space Works kit (53 per theme). | A project can switch kits without code changes. |

Paper `#F5F7FB` is the light canvas with white cards. The dark canvas is the logo's Night Shift `#0D172E`.
The sidebar uses the drawing's outline `#091022`, with raised surfaces stepped toward blue-grey.

Paper on Blueprint `#2A62AB` reaches 5.70:1. Night Shift on the Z blue `#3B8BE5` reaches 5.10:1.
That bright blue reaches 3.26:1 on Paper, so body links in light mode use Blueprint.

Sky `#D0E1F7` blends 20% of the blue Zs into Paper. It fills the hero, light sidebar and `info`. Butter
`#FDDCB7` comes from the warm skin tone. Night Shift reaches 13.40:1 on Sky and 13.65:1 on Butter.

## A. Tokens

Light and dark, with the contrast that matters for each. `on-*` is measured against its fill; `*-ink` against
`bg` and its own soft fill.

| Token | Light | Light contrast | Dark | Dark contrast |
|---|---|---|---|---|
| `bg` | `#F5F7FB` |  | `#0D172E` |  |
| `surface` | `#ECF0F7` |  | `#15213A` |  |
| `panel` | `#FFFFFF` |  | `#1A2945` |  |
| `hover` | `#E4E9F2` |  | `#223453` |  |
| `line` | `#D3DAE6` |  | `#374968` |  |
| `outline` | `#7D8699` | 3.41 on `bg` (non-text) | `#8592AD` | 5.69 on `bg` (non-text) |
| `ink` | `#0D172E` | 16.61 on `bg`, 17.81 on `panel` | `#F5F7FB` | 16.61 on `bg`, 13.53 on `panel` |
| `muted` | `#4F5A70` | 6.46 on `bg`, 6.93 on `panel` | `#C3C8D2` | 10.61 on `bg`, 8.65 on `panel` |
| `focus` | `#2A62AB` | 5.70 on `bg` (non-text) | `#FECB38` | 11.72 on `bg` (non-text) |
| `accent` | `#2A62AB` |  | `#3B8BE5` |  |
| `accent-hover` | `#245698` |  | `#5C9DEC` |  |
| `accent-active` | `#1E4985` |  | `#7DAFF1` |  |
| `on-accent` | `#F5F7FB` | 5.70 on `accent` | `#0D172E` | 5.10 on `accent` |
| `accent-soft` | `#E3ECF8` |  | `#203555` |  |
| `accent-ink` | `#2A62AB` | 5.70 on `bg`, 5.13 on `accent-soft` | `#A9C8F0` | 10.35 on `bg`, 7.17 on `accent-soft` |
| `brand` | `#2A62AB` |  | `#3B8BE5` |  |
| `brand-hover` | `#245698` |  | `#5C9DEC` |  |
| `brand-active` | `#1E4985` |  | `#7DAFF1` |  |
| `on-brand` | `#F5F7FB` | 5.70 on `brand` | `#0D172E` | 5.10 on `brand` |
| `brand-soft` | `#E3ECF8` |  | `#203555` |  |
| `brand-ink` | `#2A62AB` | 5.70 on `bg`, 5.13 on `brand-soft` | `#A9C8F0` | 10.35 on `bg`, 7.17 on `brand-soft` |
| `brand-boundary` | `#2A62AB` | 5.70 on `bg` (non-text) | `#A9C8F0` | 10.35 on `bg` (non-text) |
| `emphasis` | `#FECB38` |  | `#FECB38` |  |
| `emphasis-hover` | `#FED356` |  | `#FED356` |  |
| `emphasis-active` | `#FEDB74` |  | `#FEDB74` |  |
| `on-emphasis` | `#0D172E` | 11.72 on `emphasis` | `#0D172E` | 11.72 on `emphasis` |
| `emphasis-soft` | `#FFF6D6` |  | `#3A3424` |  |
| `success` | `#A6D98F` |  | `#A6D98F` |  |
| `success-hover` | `#95CA7E` |  | `#95CA7E` |  |
| `success-active` | `#84BA6E` |  | `#84BA6E` |  |
| `on-success` | `#0D172E` | 10.98 on `success` | `#0D172E` | 10.98 on `success` |
| `success-soft` | `#F1F9EC` |  | `#26382F` |  |
| `success-ink` | `#3B6B2B` | 5.89 on `bg`, 5.87 on `success-soft` | `#A6D98F` | 10.98 on `bg`, 7.66 on `success-soft` |
| `warn` | `#FB804C` |  | `#FB804C` |  |
| `warn-hover` | `#FC9064` |  | `#FC9064` |  |
| `warn-active` | `#FDA07D` |  | `#FDA07D` |  |
| `on-warn` | `#0D172E` | 7.03 on `warn` | `#0D172E` | 7.03 on `warn` |
| `warn-soft` | `#FCEBE4` |  | `#3B2C2B` |  |
| `warn-ink` | `#A3412A` | 5.85 on `bg`, 5.42 on `warn-soft` | `#F2A88E` | 9.13 on `bg`, 6.81 on `warn-soft` |
| `info` | `#D0E1F7` |  | `#D0E1F7` |  |
| `info-hover` | `#BDD3F1` |  | `#BDD3F1` |  |
| `info-active` | `#ABC6EB` |  | `#ABC6EB` |  |
| `on-info` | `#0D172E` | 13.40 on `info` | `#0D172E` | 13.40 on `info` |
| `info-soft` | `#EEF4FC` |  | `#24344F` |  |
| `info-ink` | `#2A62AB` | 5.70 on `bg`, 5.53 on `info-soft` | `#D0E1F7` | 13.40 on `bg`, 9.41 on `info-soft` |
| `danger` | `#B91C1C` |  | `#FCA5A5` |  |
| `danger-hover` | `#991B1B` |  | `#FDB9B6` |  |
| `danger-active` | `#851E1D` |  | `#FDC9C3` |  |
| `on-danger` | `#F5F7FB` | 6.03 on `danger` | `#0D172E` | 9.38 on `danger` |
| `danger-line` | `#FCA5A5` |  | `#7C6261` |  |
| `sidebar` | `#D0E1F7` |  | `#091022` |  |
| `sidebar-hover` | `#E0EBFA` |  | `#223453` |  |
| `sidebar-active` | `#2A62AB` |  | `#3B8BE5` |  |

`--shadow-color` is Night Shift in both themes (CSS only; shadows are off by default, see E).

## B. Interaction states

- **Hover and active** are two small steps of the same fill: darker for Blueprint in light mode and for the
  green and Sky fills, lighter for Hard Hat, Brick and the dark-mode blue. Every label still passes 4.5:1 on
  every state; the script checks all three.
- **Focus** is a 2 px outline, offset 3 px: Blueprint on light, Hard Hat on dark. Both clear 3:1 against
  `bg` and `panel`.
- **Disabled** controls use `muted` text on `surface`, and never rely on opacity alone.

## C. Status pills

Every status is a word (or an icon with a label) on a soft fill, never colour alone.

| Status | Fill | Text |
|---|---|---|
| Success | `success-soft` | `success-ink` |
| Warning | `warn-soft` | `warn-ink` |
| Info | `info-soft` | `info-ink` |
| Danger | `danger` | `on-danger` |
| Brand / selected | `accent-soft` | `accent-ink` |

## D. Typography

| Role | Face | Size / line |
|---|---|---|
| Display | Gilroy Semibold | 72 / 76 |
| Heading | Gilroy Semibold | 48 / 52 |
| Subheading | Gilroy Semibold | 32 / 38 |
| Body | Gilroy Regular | 16 / 24 |
| Label | Gilroy Semibold | 14 / 20 |
| Accent | Unbounded Semibold | 48 / 56, one short phrase per layout |

Headings use letter-spacing −0.025em. The wordmark is Gilroy Bold, lowercase, and only ever appears as logo
artwork.

## E. Shape, borders, shadow, spacing, motion

| Element | Rule |
|---|---|
| Controls | 10 px radius |
| Cards and windows | 16 px radius |
| Tags and pills | Fully round |
| Hairlines | `line`, or Night Shift at 18 % on brand fills |
| Shadows | None |
| Motion | Short and functional; respect `prefers-reduced-motion` |

## F. Logo in product

- **Header:** `logo/lockup-horizontal` on light, `lockup-horizontal-reversed` on dark.
- **Favicon and app icon:** the tuned `icon-small.svg` master at 16–64 px, the rounded navy app tile for
  launchers and the full-bleed navy square for the larger PNG icons.
- **Empty states and errors:** use the builder's original outline on Paper. On Night Shift use
  `mascot/dark/`, which adds a thin Paper edge behind that outline.
- Use SVG for larger artwork or render a PNG at the final size.

## G. Icons

24 px grid, 2 px stroke, rounded ends. Icons use `ink` or `muted`; never yellow or Brick for small icons that
carry meaning on Paper. Pair unfamiliar icons with labels.

## J. Open decisions

- What Nobody Builds makes, and for whom (copy on the introduction page and README).
- The builder's name.
