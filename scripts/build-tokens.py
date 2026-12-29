"""Writes tokens/tokens.css and tokens/tokens.json from the values below, and refuses to write them if any
documented text pair falls under WCAG 2.2 contrast (4.5:1 text, 3:1 non-text UI).

    python scripts/build-tokens.py

The token names are the same as the Space Works kit, so a consumer can switch kits without code changes.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BRAND = {
    "night-shift": "#0D172E",
    "blueprint": "#2A62AB",
    "hard-hat": "#FECB38",
    "sky": "#D0E1F7",
    "butter": "#FDDCB7",
    "brick": "#FB804C",
    "paper": "#F5F7FB",
}
FONTS = {
    "display": "Gilroy (600–700)",
    "sans": "Gilroy (400–700)",
    "accent": "Unbounded (500–600), one short phrase per layout",
}


def family(name, fill, hover, active, on, soft, ink=None):
    t = {name: fill, f"{name}-hover": hover, f"{name}-active": active, f"on-{name}": on, f"{name}-soft": soft}
    return t | ({f"{name}-ink": ink} if ink else {})


NIGHT_SHIFT, BLUEPRINT, HARD_HAT, SKY, BRICK, PAPER = (
    BRAND[name] for name in ("night-shift", "blueprint", "hard-hat", "sky", "brick", "paper")
)

LIGHT = {
    "bg": PAPER, "surface": "#ECF0F7", "panel": "#FFFFFF", "hover": "#E4E9F2", "line": "#D3DAE6",
    "outline": "#7D8699", "ink": NIGHT_SHIFT, "muted": "#4F5A70", "focus": BLUEPRINT,
    **family("accent", BLUEPRINT, "#245698", "#1E4985", PAPER, "#E3ECF8", BLUEPRINT),
    **family("brand", BLUEPRINT, "#245698", "#1E4985", PAPER, "#E3ECF8", BLUEPRINT),
    "brand-boundary": BLUEPRINT,
    **family("emphasis", HARD_HAT, "#FED356", "#FEDB74", NIGHT_SHIFT, "#FFF6D6"),
    **family("success", "#A6D98F", "#95CA7E", "#84BA6E", NIGHT_SHIFT, "#F1F9EC", "#3B6B2B"),
    **family("warn", BRICK, "#FC9064", "#FDA07D", NIGHT_SHIFT, "#FCEBE4", "#A3412A"),
    **family("info", SKY, "#BDD3F1", "#ABC6EB", NIGHT_SHIFT, "#EEF4FC", BLUEPRINT),
    "danger": "#B91C1C", "danger-hover": "#991B1B", "danger-active": "#851E1D", "on-danger": PAPER,
    "danger-line": "#FCA5A5",
    "sidebar": SKY, "sidebar-hover": "#E0EBFA", "sidebar-active": BLUEPRINT,
    "scrim": NIGHT_SHIFT, "shadow-color": NIGHT_SHIFT,
}
DARK = {
    "bg": NIGHT_SHIFT, "surface": "#15213A", "panel": "#1A2945", "hover": "#223453", "line": "#374968",
    "outline": "#8592AD", "ink": PAPER, "muted": "#C3C8D2", "focus": HARD_HAT,
    **family("accent", "#3B8BE5", "#5C9DEC", "#7DAFF1", NIGHT_SHIFT, "#203555", "#A9C8F0"),
    **family("brand", "#3B8BE5", "#5C9DEC", "#7DAFF1", NIGHT_SHIFT, "#203555", "#A9C8F0"),
    "brand-boundary": "#A9C8F0",
    **family("emphasis", HARD_HAT, "#FED356", "#FEDB74", NIGHT_SHIFT, "#3A3424"),
    **family("success", "#A6D98F", "#95CA7E", "#84BA6E", NIGHT_SHIFT, "#26382F", "#A6D98F"),
    **family("warn", BRICK, "#FC9064", "#FDA07D", NIGHT_SHIFT, "#3B2C2B", "#F2A88E"),
    **family("info", SKY, "#BDD3F1", "#ABC6EB", NIGHT_SHIFT, "#24344F", SKY),
    "danger": "#FCA5A5", "danger-hover": "#FDB9B6", "danger-active": "#FDC9C3", "on-danger": NIGHT_SHIFT,
    "danger-line": "#7C6261",
    "sidebar": "#091022", "sidebar-hover": "#223453", "sidebar-active": "#3B8BE5",
    "scrim": "#000000", "shadow-color": NIGHT_SHIFT,
}
# Chart series are the same in both themes. The edge carries the 3:1 contrast.
CHART = {"1": BLUEPRINT, "2": BRICK, "3": HARD_HAT, "4": SKY, "5": BRAND["butter"]}
CHART_EDGE = {"light": NIGHT_SHIFT, "dark": PAPER}
MOTION = {
    "dur-fast": "120ms", "dur-base": "180ms", "dur-slow": "240ms",
    "ease-standard": "cubic-bezier(0.2, 0, 0, 1)",
    "ease-enter": "cubic-bezier(0.16, 1, 0.3, 1)",
    "ease-exit": "cubic-bezier(0.4, 0, 1, 1)",
}


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    a, b = lum(a), lum(b)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def pairs(t):
    """(foreground, background, minimum) for every pair the kit promises."""
    out = [(fg, bg, 4.5) for fg in ("ink", "muted") for bg in ("bg", "surface", "panel", "hover")]
    for fam in ("accent", "brand", "emphasis", "success", "warn", "info", "danger"):
        out += [(f"on-{fam}", f"{fam}{s}", 4.5) for s in ("", "-hover", "-active")]
    for fam in ("accent", "brand", "success", "warn", "info"):
        out += [(f"{fam}-ink", bg, 4.5) for bg in ("bg", "panel", f"{fam}-soft")]
    out += [("ink", "sidebar", 4.5), ("ink", "sidebar-hover", 4.5), ("on-accent", "sidebar-active", 4.5)]
    out += [("focus", "bg", 3), ("focus", "panel", 3), ("outline", "bg", 3), ("brand-boundary", "bg", 3)]
    return out


failures = []
report = []
for theme, t in (("light", LIGHT), ("dark", DARK)):
    for fg, bg, need in pairs(t):
        r = ratio(t[fg], t[bg])
        report.append(f"{theme:5} {fg:>15} on {bg:<15} {r:5.2f}:1")
        if r < need:
            failures.append(f"{theme}: {fg} {t[fg]} on {bg} {t[bg]} = {r:.2f}:1 (needs {need}:1)")
    for bg in ("bg", "panel"):
        r = ratio(CHART_EDGE[theme], t[bg])
        report.append(f"{theme:5} {'chart-edge':>15} on {bg:<15} {r:5.2f}:1")
        if r < 3:
            failures.append(f"{theme}: chart-edge on {bg} = {r:.2f}:1 (needs 3:1)")
if "-v" in sys.argv:
    print("\n".join(report))
if failures:
    sys.exit("contrast check failed:\n  " + "\n  ".join(failures))

# tokens.css: keep the @font-face header, regenerate the variables.
css_path = ROOT / "tokens" / "tokens.css"
header = css_path.read_text(encoding="utf-8").split(":root {", 1)[0]
header = re.sub(r"^/\*.*?\*/", "/* Nobody Builds design tokens.\n Colours are space-separated sRGB triplets: "
                "use as rgb(var(--color-accent)) or rgb(var(--color-accent) / 0.5).\n Light is the default; add "
                "class \"dark\" on <html> for dark mode. Generated by scripts/build-tokens.py. */", header, flags=re.S)


def triplet(h):
    return " ".join(str(int(h[i:i + 2], 16)) for i in (1, 3, 5))


def block(t):
    return "\n".join(f"  --{'shadow-color' if k == 'shadow-color' else 'color-' + k}: {triplet(v)};"
                     for k, v in t.items())


fonts = ('  --font-display: "Gilroy", sans-serif;\n  --font-sans: "Gilroy", sans-serif;\n'
         '  --font-accent: "Unbounded", "Gilroy", sans-serif;\n')
brand = "\n".join(f"  --brand-{k}: {v};" for k, v in BRAND.items())
chart = "\n".join(f"  --chart-{k}: {triplet(v)};" for k, v in CHART.items())
motion = "\n".join(f"  --nb-{k}: {v};" for k, v in MOTION.items())
still = " ".join(f"--nb-{k}: 0ms;" for k in MOTION if k.startswith("dur"))
css = (
    f"{header}:root {{\n{fonts}{brand}\n\n{block(LIGHT)}\n\n{chart}\n  --chart-edge: {triplet(CHART_EDGE['light'])};"
    f"\n\n{motion}\n}}\n\n:root.dark {{\n{block(DARK)}\n  --chart-edge: {triplet(CHART_EDGE['dark'])};\n}}\n\n"
    f"@media (prefers-reduced-motion: reduce) {{\n  :root {{ {still} }}\n}}\n")


def without_shadow(t):  # the JSON carries colours only, like the Space Works kit
    return {k: v for k, v in t.items() if k != "shadow-color"}


json_path = ROOT / "tokens" / "tokens.json"
data = json.dumps({"brand": BRAND, "fonts": FONTS, "light": without_shadow(LIGHT), "dark": without_shadow(DARK),
                "chart": CHART | {"edge": CHART_EDGE}, "motion": MOTION}, indent=2, ensure_ascii=False) + "\n"
if "--check" in sys.argv:
    if css_path.read_text(encoding="utf-8") != css or json_path.read_text(encoding="utf-8") != data:
        sys.exit("tokens/ is out of date: run python3 scripts/build-tokens.py")
    sys.exit()
css_path.write_text(css, encoding="utf-8")
json_path.write_text(data, encoding="utf-8")
print(f"build-tokens: {len(report)} contrast pairs pass; tokens.css and tokens.json written")
