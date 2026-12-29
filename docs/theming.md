# Theming

## The switch

Three choices: **Light, Dark, System**. Light until the person chooses. Add the class `dark` to `<html>` for dark mode, before the first paint, so the page never flashes:

```html
<script>
  const saved = localStorage.getItem('nb-theme');
  const dark = saved === 'dark' ||
    (saved === 'system' && matchMedia('(prefers-color-scheme: dark)').matches);
  document.documentElement.classList.toggle('dark', dark);
</script>
```

## Pairing colours

A fill always takes its own `on-` colour. Coloured text on a page uses the `-ink` colour, never the fill.

| You need | Use |
|---|---|
| The page, a section, a card | `bg`, `surface`, `panel` with `ink` or `muted` |
| The main button | `accent` with `on-accent` |
| A link or selected text | `accent-ink` |
| One bold moment | `emphasis` with `on-emphasis` |
| A status | `success-soft` with `success-ink`, and the same for `warn` and `info` |
| A final delete button | `danger` with `on-danger` |
| The edge of a control | `outline` |
| A line between things | `line`, only for decoration |
| Behind a dialog | `scrim`, at 60% |

`line` is too faint to be the only edge of a control.

## Charts

Use `--chart-1` to `--chart-5` in that order. They are the same in both themes. Give each bar or slice a 1 px edge in `--chart-edge`, and a line a 4 px edge under its 2 px stroke. Shapes never touch: leave a 2 px gap in the page colour, because two pale slices look alike. Label the lines directly, or add a pattern: colour alone is not enough. Red is for errors, not for a series.

## Without CSS

A native Rust GUI reads `tokens/tokens.json`: `light`, `dark`, `chart` and `motion`. Generate its constants from that file and never copy the values by hand.
