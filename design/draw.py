"""Draws every image on the profile.

    pip install fonttools uharfbuzz
    python design/draw.py

Change the settings below, run it, and the files in assets/ are redrawn.
"""
import math
import os

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
import uharfbuzz as hb

# ---- settings ---------------------------------------------------------------

RED = "#d5321c"
CREAM = "#fff4ea"
HEADING_LIGHT = "#1a1614"   # heading color when GitHub is in light mode
HEADING_DARK = "#f6eee8"    # heading color when GitHub is in dark mode

NAME = "Vasu Khan"
LINE = "Physics, University of Miami"

HEADINGS = ["Background", "University research", "Independent software",
            "Where this is going", "Contact"]

# Each project picture is two sets of lines laid over each other.
#   rings(x, y)      circles around a point
#   lines(angle)     straight parallel lines
#   boxes(angle)     nested squares, turned by an angle
#   bends(flip)      one line bent more and more, like a soft finger
# x and y are measured from the middle of the picture. gap is the line spacing.
PICTURES = {
    "radio-sources":     lambda: rings(-17, 0) + rings(17, 0),
    "light-propagation": lambda: lines(90, gap=6) + rings(-62, 0, gap=6),
    "telescope-cryostat": lambda: boxes(0) + boxes(9),
    "radphot":           lambda: rings(0, 0, gap=5.2, to=25) + rings(0, 0, start=37) + rings(9, 0, start=37),
    # not used yet, ready for the next projects
    "spare-soft-robot":  lambda: bends(1) + bends(-1),
    "spare-learning":    lambda: lines(84, gap=5.4) + lines(96, gap=5.4),
    "spare-signal":      lambda: lines(0, gap=5.6) + rings(0, 34, gap=5.6),
}

# ---- patterns ---------------------------------------------------------------

def n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")

def rings(x, y, gap=6.0, start=0, to=140):
    out, r = "", start + gap / 2
    while r < to:
        out += f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}"/>'
        r += gap
    return out

def lines(angle, gap=6.0):
    d = "".join(f"M-90 {n(k * gap)}H90" for k in range(-20, 21))
    return f'<path d="{d}" transform="rotate({angle})"/>'

def boxes(angle, gap=6.0):
    d, r = "", gap / 2
    while r < 84:
        d += f"M{n(-r)} {n(-r)}H{n(r)}V{n(r)}H{n(-r)}Z"
        r += gap
    return f'<path d="{d}" transform="rotate({angle})"/>'

def bends(flip, count=11, length=150):
    d = ""
    for i in range(count):
        k = flip * (0.18 + 0.47 * i) / length
        pts = [(math.sin(k * s) / k - 30, (1 - math.cos(k * s)) / k) for s in range(0, length + 1, 5)]
        d += "M" + "L".join(f"{n(x)} {n(-y)}" for x, y in pts)
    return f'<path d="{d}"/>'

# ---- lettering, drawn as outlines so GitHub needs no font ---------------------

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
_fonts = {}

def font(weight):
    if weight not in _fonts:
        f = instantiateVariableFont(TTFont(os.path.join(HERE, "FamiljenGrotesk.ttf")), {"wght": weight})
        path = os.path.join(HERE, f".{weight}.ttf")
        f.save(path)
        with open(path, "rb") as fh:
            shaper = hb.Font(hb.Face(fh.read()))
        os.remove(path)
        _fonts[weight] = (f, shaper)
    return _fonts[weight]

def letters(s, x, y, size, weight, color):
    f, shaper = font(weight)
    glyphs, order, k = f.getGlyphSet(), f.getGlyphOrder(), size / f["head"].unitsPerEm
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(shaper, buf, {"kern": True})
    pen = SVGPathPen(glyphs, ntos=n)
    start = x
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        glyphs[order[info.codepoint]].draw(TransformPen(pen, (k, 0, 0, -k, x + pos.x_offset * k, y)))
        x += pos.x_advance * k
    return f'<path d="{pen.getCommands()}" fill="{color}"/>', x - start

# ---- the images ---------------------------------------------------------------

def save(name, w, h, body, title):
    with open(os.path.join(ASSETS, name), "w", encoding="utf-8") as fh:
        fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(w)} {n(h)}" width="{n(w)}" height="{n(h)}" '
                 f'role="img" aria-label="{title}"><title>{title}</title>{body}</svg>\n')

def disc(cx, cy, radius, apart, gap, width, angle, clip="d"):
    """two ring sets, their centers `apart` from each other, cut to a circle"""
    a = math.radians(angle)
    dx, dy = apart / 2 * math.cos(a), apart / 2 * math.sin(a)
    both = rings(-dx, -dy, gap, to=radius + apart) + rings(dx, dy, gap, to=radius + apart)
    return (f'<clipPath id="{clip}"><circle r="{n(radius)}"/></clipPath><g transform="translate({n(cx)} {n(cy)})">'
            f'<g clip-path="url(#{clip})" fill="none" stroke="{CREAM}" stroke-width="{width}">{both}'
            f'<circle r="{n(radius - width / 2)}"/></g></g>')

def header(phone):
    if phone:
        w, h, size, sub, left = 390, 470, 75, 21, 20
        art = disc(212, 168, 196, 58, 8.4, 3, -29)
        block_w, block_h, name_y, sub_y = w, 126, h - 58, h - 25
    else:
        w, h, size, sub, left = 846, 430, 92, 23, 30
        art = disc(618, 192, 292, 78, 9.4, 3.3, -29)
        _, name_w = letters(NAME, 0, 0, size, 700, CREAM)
        block_w, block_h, name_y, sub_y = left * 2 + name_w, 144, h - 70, h - 31
    name, _ = letters(NAME, left - size * .04, name_y, size, 700, CREAM)
    line, _ = letters(LINE, left, sub_y, sub, 500, CREAM)
    body = (f'<rect width="{w}" height="{h}" fill="{RED}"/>{art}'
            f'<rect y="{h - block_h}" width="{n(block_w)}" height="{block_h}" fill="{RED}"/>{name}{line}')
    save("header-phone.svg" if phone else "header.svg", w, h, body, f"{NAME}. {LINE}")

def picture(name, pattern):
    # the empty strip below keeps projects apart; GitHub adds the gap on the right
    s = 132
    save(f"project-{name}.svg", s, s + 26,
         f'<rect width="{s}" height="{s}" fill="{RED}"/><clipPath id="c"><circle r="54"/></clipPath>'
         f'<g transform="translate({s / 2} {s / 2})"><g clip-path="url(#c)" fill="none" stroke="{CREAM}" stroke-width="2.1">{pattern}<circle r="52.95"/></g></g>',
         "")

def avatar():
    s = 800
    body = f'<rect width="{s}" height="{s}" fill="{RED}"/>' + disc(s / 2, s / 2, 330, 150, 44, 17, -29)
    with open(os.path.join(HERE, "avatar.svg"), "w", encoding="utf-8") as fh:
        fh.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s} {s}" width="{s}" height="{s}">{body}</svg>\n')

def heading(s):
    for mode, color in (("light", HEADING_LIGHT), ("dark", HEADING_DARK)):
        path, w = letters(s, -1, 30, 32, 700, color)
        save(f"heading-{s.lower().replace(' ', '-')}-{mode}.svg", w + 2, 42, path, s)

if __name__ == "__main__":
    os.makedirs(ASSETS, exist_ok=True)
    header(False)
    header(True)
    avatar()
    for key, make in PICTURES.items():
        picture(key, make())
    for s in HEADINGS:
        heading(s)
    print("drew", len(os.listdir(ASSETS)), "files")
