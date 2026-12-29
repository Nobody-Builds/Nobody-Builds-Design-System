# Logo family

How every Nobody Builds logo is made: the organisation's and each product's. It is one builder, asleep, on a
different thing. The organisation's drawing in `brand/source/` is the standard. Start from it, not from memory.

## What never changes

- **The same sleeping builder.** Head down on folded arms, with the same face, black hair and blue hoodie.
- **The yellow hard hat,** with its two dark ridges, sitting at a tilt.
- **Closed eyes.** He never smiles.
- **A thick dark outline** around every shape, with rounded joins. It is about 1.7 % of the tile's width.
- **Two blue Zs,** up and to the right, the second higher than the first.
- **The Night Shift tile.** Corner radius 230 on a 1024 square (22.5 %).
- **Flat colour.** No shadows, gradients or glows.

## The one thing that changes

**What he sleeps on.** It shows what the product works on. The organisation's builder sleeps on a half-built
brick wall. A product that sends letters might give him a pile of envelopes.

- Use one object, with a few large shapes that still read at 48 px.
- He rests his arms on it, so the top is wide and level.
- Draw it with the same outline and palette.
- No words, screenshots or other companies' marks on it.

## Palette

| Colour | Hex | Role in the drawing |
|---|---|---|
| Night Shift | `#0D172E` | The tile |
| Outline | `#091022` | Outline, hair, closed eyes and fold lines |
| Blueprint | `#2A62AB` | Hoodie; blue parts of the object |
| Hard Hat | `#FECB38` | Hard hat; a small bright detail on the object |
| Butter | `#FDDCB7` | Face and hands |
| Z blue | `#3B8BE5` | The two Zs |
| Brick | `#FB804C` | The organisation's bricks; warm parts of an object |
| Brick shade | `#D15E35` | The shaded side of a brick |
| Paper | `#F5F7FB` | Light parts of an object; the edge on dark backgrounds |

Use these exact values. Interface colours come from the tokens in the [UI brand spec](ui-brand-spec.md).

## Versions

| Version | What it is |
|---|---|
| Symbol | The builder and his object, with no background |
| Symbol, dark | The same, with a thin Paper edge behind the outline |
| App icon | The symbol on the rounded Night Shift tile |
| Small icon | The tile with the builder drawn larger and no Zs |
| Square | Full-bleed Night Shift, for large app icon files that the system rounds itself |

Use the small icon at 32 px and below. The organisation's small master may also be used up to 64 px.

## Lockup

The builder, then the name in lowercase, set in Gilroy Bold and saved as outlines. **H** is the builder's height.

| Rule | Value |
|---|---|
| Stacked name, on two lines | 0.8 × H tall |
| Horizontal name, on one line | 0.42 × H tall |
| Gap between builder and name | H ÷ 6 |
| Clear space on every side | H ÷ 4 |

The name is Night Shift on light backgrounds and Paper on dark ones.

## Before a new logo is accepted

1. Put it beside the organisation's icon. It must be plainly the same person.
2. Zoom in on the face: eyes closed, no smile.
3. Check each colour against the palette.
4. View it at 512, 48, 32 and 16 px. The builder and the object still read.
5. View the symbol on Paper and on Night Shift.
6. It is a vector drawing, and every PNG is made from it.
7. The object gives away nothing private.

## Do and don't

| Do | Don't |
|---|---|
| Reuse the builder's shapes from the master | Redraw him or change his clothes |
| Change only what he sleeps on | Change the palette or the tile to stand out |
| Keep two Zs, or none on the small icon | Add a third Z or move them to the left |
| Keep him asleep | Open his eyes or make him smile |
| Keep it flat, upright and in proportion | Stretch, rotate, mirror or add effects |

Sizes, backgrounds and misuse of the organisation's logo are on the [Logo page](https://nobody-builds.github.io/Nobody-Builds-Design-System/brand/logo/).
A product's logo files live in that product's own repository.
