# Motion

Motion explains a change. If nothing is explained, leave it out.

| Token | Value | Use |
|---|---|---|
| `--nb-dur-fast` | 120 ms | Hover, press, colour |
| `--nb-dur-base` | 180 ms | Menus, tabs, small panels |
| `--nb-dur-slow` | 240 ms | Dialogs, drawers |
| `--nb-ease-standard` | `cubic-bezier(0.2, 0, 0, 1)` | Changes in place |
| `--nb-ease-enter` | `cubic-bezier(0.16, 1, 0.3, 1)` | Coming in |
| `--nb-ease-exit` | `cubic-bezier(0.4, 0, 1, 1)` | Going out |

## Rules

- Animate `transform` and `opacity`. Hover changes colour only.
- Never make a person wait for an animation. It can be interrupted.
- Something new comes from where it was opened. Leaving is quicker than coming in.
- Loops only while something is really working, such as a loader.
- Show a loader after 300 ms. If the length is known, show progress instead.
- The builder keeps still in tools. A sleeping loop belongs on a landing page or a first run.
- With reduced motion, the three speeds become 0 and loops stop. The loader stays still and keeps its words.
