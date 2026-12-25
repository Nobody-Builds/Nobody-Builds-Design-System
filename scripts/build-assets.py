"""Build logo masters, icons, the social card and mascot PNGs from brand/source/*.svg."""
import io
import json
import subprocess
from copy import deepcopy
from math import ceil
from pathlib import Path
from xml.etree import ElementTree as ET

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "brand" / "source"
RSVG = "/opt/homebrew/bin/rsvg-convert"
tokens = json.loads((ROOT / "tokens/tokens.json").read_text())
BRAND = tokens["brand"]
NIGHT, BLUEPRINT, HARD_HAT, SKY, PAPER = (
    BRAND[name] for name in ("night-shift", "blueprint", "hard-hat", "sky", "paper")
)
NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
BUILDER = "Builder in a yellow hard hat and blue hoodie, asleep on a brick wall with two blue Zs"


def font(name, size):
    """Decode a webfont to TrueType for Pillow."""
    tt = TTFont(ROOT / "fonts" / name)
    tt.flavor = None
    buf = io.BytesIO()
    tt.save(buf)
    buf.seek(0)
    return ImageFont.truetype(buf, size)


def svg(w, h, title, *children):
    root = ET.Element("svg", xmlns=NS, viewBox=f"0 0 {w} {h}", width=str(w), height=str(h), role="img")
    ET.SubElement(root, "title").text = title
    root.extend(children)
    return ET.tostring(root, encoding="utf-8") + b"\n"


def render(drawing, *args):
    png = subprocess.run([RSVG, *args], input=drawing, capture_output=True, check=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGBA")


def save(drawing, name, zoom="1"):
    path = ROOT / name
    path.with_suffix(".svg").write_bytes(drawing)
    render(drawing, "--zoom", zoom).save(path.with_suffix(".png"), optimize=True)


source = ET.parse(SRC / "symbol.svg").getroot()
X, Y, W, H = map(int, source.attrib["viewBox"].split())
for node in source.iter():
    node.tag = node.tag.removeprefix(f"{{{NS}}}")
art = [node for node in source if node.tag != "title"]
border = deepcopy(art[0])
border.attrib.update(fill=PAPER, stroke=PAPER, **{"stroke-width": "55"})


def mark(h, x, y, dark=False):
    scale = h / H
    group = ET.Element("g", transform=f"translate({x} {y}) scale({scale:.8f}) translate({-X} {-Y})")
    group.extend([border, *art] if dark else art)
    return group


wordmark_font = TTFont(ROOT / "fonts/Gilroy-Bold.woff")
glyphs = wordmark_font.getGlyphSet()
cmap = wordmark_font.getBestCmap()
em = wordmark_font["head"].unitsPerEm
metrics = font("Gilroy-Bold.woff", em)


def wordmark(lines, colour, h, x, mid_y):
    """Keep Gilroy Bold as outlines so downloaded lockups need no installed font."""
    group = ET.Element("g", fill=colour)
    bounds = []
    for row, line in enumerate(lines):
        for i, letter in enumerate(line):
            if letter == " ":
                continue
            glyph = glyphs[cmap[ord(letter)]]
            left = metrics.getlength(line[:i + 1]) - metrics.getlength(letter)
            transform = (1, 0, 0, -1, left, round(em * 0.92 * row))
            path, box = SVGPathPen(glyphs), BoundsPen(glyphs)
            glyph.draw(TransformPen(path, transform))
            glyph.draw(TransformPen(box, transform))
            ET.SubElement(group, "path", d=path.getCommands())
            bounds.append(box.bounds)
    left, top = min(b[0] for b in bounds), min(b[1] for b in bounds)
    right, bottom = max(b[2] for b in bounds), max(b[3] for b in bounds)
    scale = h / (bottom - top)
    group.set("transform", f"translate({x} {mid_y - h / 2:g}) scale({scale:.8f}) translate({-left:g} {-top:g})")
    return group, ceil((right - left) * scale)


def lockup(h, lines, dark=False, pad=0):
    text_h = round(h * (0.8 if len(lines) == 2 else 0.42))
    text_x = pad + round(h * W / H) + round(h / 6)
    text, width = wordmark(lines, PAPER if dark else NIGHT, text_h, text_x, pad + h / 2)
    return svg(text_x + width + pad, h + 2 * pad, "Nobody Builds", mark(h, pad, pad, dark), text)


for suffix, dark, pad in (("", False, 24), ("-dark", True, 24)):
    drawing = svg(round(280 * W / H) + 2 * pad, 280 + 2 * pad, BUILDER, mark(280, pad, pad, dark))
    save(drawing, f"logo/symbol{suffix}", "2")
    folder = "dark/" if dark else ""
    render(drawing, "--zoom", "2").save(ROOT / f"mascot/{folder}builder.png", optimize=True)

for suffix, dark in (("", False), ("-reversed", True)):
    for form, lines in (("stacked", ("nobody", "builds")), ("horizontal", ("nobody builds",))):
        save(lockup(280, lines, dark, pad=24), f"logo/lockup-{form}{suffix}", "2")

icon = ET.parse(SRC / "icon.svg").getroot()
icon.attrib.update(width="512", height="512")
save(ET.tostring(icon, encoding="utf-8") + b"\n", "logo/app-icon")

small = (SRC / "icon-small.svg").read_bytes()
square = (SRC / "square.svg").read_bytes()
(ROOT / "icons/favicon.svg").write_bytes(small)
for size in (16, 32, 180, 192, 512):
    side = str(size)
    render(small if size <= 64 else square, "-w", side, "-h", side).save(
        ROOT / f"icons/icon-{size}.png", optimize=True
    )
render(square).save(ROOT / "mascot/original/builder.png", optimize=True)

og = Image.new("RGBA", (1200, 630), PAPER)
d = ImageDraw.Draw(og)
d.rounded_rectangle([40, 40, 1160, 590], 32, fill=SKY)
lk = render(lockup(330, ("nobody", "builds")))
og.alpha_composite(lk, ((1200 - lk.width) // 2, 120))
d.text((600, 535), "Design system", font=font("Gilroy-Medium.woff", 40), fill=BLUEPRINT, anchor="mm")
og.convert("RGB").save(ROOT / "icons/og-1200x630.png", optimize=True)

# One-page overview, like the Space Works logo library.
sheet = Image.new("RGBA", (1440, 1150), PAPER)
d = ImageDraw.Draw(sheet)
d.text((64, 100), "Logo masters", font=font("Gilroy-Bold.woff", 56), fill=NIGHT, anchor="ls")
d.text((64, 150), "The builder, as supplied. Keep the master proportions.", font=font("Gilroy-Regular.woff", 26),
       fill=NIGHT, anchor="ls")
small_font = font("Gilroy-Medium.woff", 20)
d.text((64, 215), "Full colour", font=small_font, fill=BLUEPRINT, anchor="ls")
d.rounded_rectangle([720, 190, 1376, 760], 24, fill=NIGHT)
d.text((752, 230), "Reversed", font=small_font, fill=HARD_HAT, anchor="ls")
for x, dark, label in ((64, False, NIGHT), (752, True, PAPER)):
    sheet.alpha_composite(render(lockup(185, ("nobody", "builds"), dark)), (x, 250))
    d.text((x, 485), "Primary", font=small_font, fill=label, anchor="ls")
    sheet.alpha_composite(render(lockup(110, ("nobody builds",), dark)), (x, 520))
    d.text((x, 660), "Horizontal", font=small_font, fill=label, anchor="ls")
d.line([64, 800, 1376, 800], fill=tokens["light"]["line"], width=2)
d.rounded_rectangle([40, 820, 330, 1080], 12, fill="white")
sheet.alpha_composite(render((SRC / "icon.svg").read_bytes(), "-w", "240", "-h", "240"), (65, 830))
d.text((64, 1110), "App tile", font=small_font, fill=NIGHT, anchor="ls")
d.text((400, 880), "Seven colour styles", font=font("Gilroy-SemiBold.woff", 28), fill=NIGHT, anchor="ls")
for i, c in enumerate(BRAND.values()):
    x = 400 + i * 136
    d.rounded_rectangle([x, 905, x + 116, 1005], 10, fill=c, outline=NIGHT if c == PAPER else None)
    d.text((x, 1035), c, font=font("Gilroy-Regular.woff", 18), fill=NIGHT, anchor="ls")
d.text((400, 1100), "Gilroy / primary", font=font("Gilroy-SemiBold.woff", 28), fill=NIGHT, anchor="ls")
d.text((860, 1100), "Unbounded / accent", font=font("Unbounded-Variable.woff2", 28), fill=NIGHT, anchor="ls")
sheet.convert("RGB").save(ROOT / "brand/logo-masters.png", optimize=True)
print("build-assets: logo/, icons/, mascot/ and brand/logo-masters.png written")
