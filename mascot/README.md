# Nobu, the builder

Nobu, the Nobody Builds mascot, wears a yellow hard hat and a blue hoodie, fast asleep on an unfinished orange
brick wall with two blue Zs overhead. It's the name, drawn.

## Logo art

The flat drawing is the logo symbol. These files are that drawing.

| File | What it is | Use it for |
|---|---|---|
| `builder.png` | Transparent export of `brand/source/symbol.svg`, 782 × 656 | Paper, white and other pale surfaces |
| `dark/builder.png` | The same drawing with a thin Paper edge behind its dark outline | Night Shift and dark panels |
| `original/builder.png` | A 1024 × 1024 export of `brand/source/square.svg` on Night Shift | Square artwork |

All three are made by `scripts/build-assets.py` from `brand/source/`. The source drawing keeps its colours.

## Rules for the logo art

1. Keep the builder's colours, proportions and pose. Asleep, and never smiling.
2. Use the supplied dark treatment for the Paper edge. Keep the artwork flat and free of effects.
3. Use `logo/symbol.svg` or `logo/symbol-dark.svg` for large artwork, or render a PNG at the size you need.
4. Keep a quarter of the visible builder's height clear on every side.

## 3D Nobu

`nobu/` holds the 3D mascot: the hero and icon, views, faces, poses, body and emotion loops, their `dark/` versions
and the source in `3d/`. It sits beside the logo and never replaces it. How and when to use him:
[docs/nobu.md](../docs/nobu.md).
