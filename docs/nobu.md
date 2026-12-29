# Nobu

Nobu is the Nobody Builds mascot: the sleeping builder from the logo, in 3D. The flat symbol is still the logo. 3D Nobu never replaces it, and never stands in a lockup.

## Who he is

| | |
|---|---|
| **Job** | Says the small human things: welcome, nothing here yet, that's done. |
| **Wants** | Five more minutes. |
| **Flaw** | Lazy. Always sleepy. |
| **Speaks** | Short, dry and unhurried. Never mean. |
| **Never** | Smiles, blames a person, gets in the way or uses an exclamation mark. |

- "Nothing built yet. Wake me when there's a brick."
- "Morning. Or whatever this is. Lay the first one."
- "No match. I looked with one eye."
- "Done already? Good. Back to sleep."

The words must make sense without him, and follow [Voice and content](voice-and-content.md).

## The files

All in `mascot/nobu/`. Pictures are PNG and WebP with transparent backgrounds.

| Folder | What is in it |
|---|---|
| `nobu`, `icon` | The hero, asleep on the wall, and a small crop for avatars |
| `views/` | `front`, `three-quarter`, `side`, `back` |
| `faces/` | A still for each of the eight emotions |
| `poses/` | Seven poses |
| `loops/` | Five body animations, each as animated WebP and GIF |
| `loops/emotions/` | Eight emotion animations, named like the faces, as WebP and GIF |
| `dark/` | The same tree with a thin Paper edge, for dark surfaces. Loops are WebP only |
| `3d/` | `nobu.blend`, `nobu.glb`, `build.py` (builds him) and `render.py` (draws the pictures) |

## Poses

| Pose | Use it for | Body loop |
|---|---|---|
| `on-the-wall` | Empty states | `sleeping` |
| `standing-nap` | A quiet corner of a landing page | `sleepwalking`, `nodding-off` |
| `carrying-a-brick` | First run, the first step | |
| `sitting` | About pages, docs, social posts | |
| `lazy-wave` | Welcome | `lazy-wave` |
| `shrug` | No match | |
| `pointing` | A hint or the next step | |

The `yawning` body loop goes on a landing page or a social post.

## Eyes

Each eye is always one thick rounded line, as in the logo. Never eyeballs, pupils or open eyes. Feeling comes from the curve, tilt and height of the line, plus brows, head and hat. No upside-down U shapes: they look like smiling eyes.

## Emotions

| Name | Eyes | Body and movement | Use it for | Don't use it for |
|---|---|---|---|---|
| `asleep` | Soft U curves | Slow breathing | Empty states, avatars | Something still loading |
| `sleepy` | Nearly flat, one lower | Sinks, then jerks up | First run, welcome back | A form being filled in |
| `yawn` | Short, slanted, squeezed | Open mouth | Late-night social posts, merch | Onboarding steps, which read as boring |
| `grumpy` | Straight, tilted to the nose, low brows | A huff | Stickers, social posts | Anything aimed at a person |
| `surprised` | Short and lifted, brows high | Small round mouth, hat hops | The first thing someone builds | Warnings |
| `thinking` | Uneven, shifted to one side | Head tilts, drifts off | A long wait during first-run setup | Progress you can measure |
| `proud` | Logo curves, flat mouth | Chin up, then nods off | Finished, all done | A finished payment or deletion |
| `sad` | Tilted down on the outside | Head sinks | Nothing found on a public page | Failures and lost work |

Every emotion follows the same rule: never beside an error, payment, deletion or approval. In a working tool, use the still.

## How he moves

- Slow is his normal speed.
- The head moves first. The hat follows a few frames later.
- Ease in and out, with a small anticipation before a bigger move.
- Loops last 2 to 4 seconds and join without a jump.
- One loop per screen. Nothing waits for it. If it plays for more than 5 seconds, give people a way to stop it.
- For a finished moment, play once and rest on the still. The files loop, so swap in the still after one cycle.
- With reduced motion, loops stop: show the matching still.
- No loops in working tools. They belong on a landing page or a first run.

His character timing is separate from the 120, 180 and 240 ms interface tokens in [Motion](motion.md). Those are for controls, not for him.

The still for a body loop is its pose: `sleeping` uses `on-the-wall`, `lazy-wave` uses `lazy-wave`, `sleepwalking` uses `standing-nap`, and `yawning` and `nodding-off` use `views/front`. An emotion loop uses the face with the same name.

The clean outline is drawn by `render.py`. The `.glb` and a plain Blender render have a rougher one, so use the pictures wherever you can.

A GIF can't respect reduced motion. Use it only where WebP won't play.

## Using him

```html
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="mascot/nobu/faces/proud.webp">
  <img src="mascot/nobu/loops/emotions/proud.webp" width="256" height="256" loading="lazy"
       alt="Nobu, a sleepy builder in a yellow hard hat, lifting his chin and nodding off">
</picture>
```

On a dark surface, use the same paths under `mascot/nobu/dark/`. Choose by the theme shown, not only the device setting.

**Alt text** says who and what he is doing: "Nobu asleep on a half-built brick wall". If the words beside him already say it all, use `alt=""`.

| Do | Don't |
|---|---|
| Show one Nobu per screen | Put him beside an error, a payment, a deletion or an approval |
| Let him be the one bold moment | Give him a smile, in any drawing or edit |
| Use the files as supplied | Recolour, stretch, mirror or add effects |
| Keep a quarter of his height clear around him | Crop through his face or hat |
| Keep real words beside him | Swap him in for the logo |

## Anatomy and colours

| Part | What it is | Colour |
|---|---|---|
| **Hard hat** | Yellow, big, over messy hair. The signature shape | `#fecb38` |
| **Hair** | Dark and messy | `#091022` |
| **Skin** | Warm and soft | `#fddcb7` |
| **Hoodie** | Blue, loose | `#2a62ab` |
| **Wall** | Orange bricks, unfinished, with darker ends | `#fb804c`, `#d15e35` |
| **Zs** | Two, blue | `#3b8be5` |
| **Lines** | Eyes, mouth and outline | `#091022` |

His navy trousers and brick-coloured boots exist only in 3D. The other colours are those of `brand/source/symbol.svg`. Light and shade change them in a 3D picture. In a product, take UI colours from `tokens/`.
