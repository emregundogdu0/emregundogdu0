"""Shared drawing tools for the Orbital profile. Standard library only."""
import json
import math
import os
import random
from datetime import datetime, timezone
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS, DATA = os.path.join(ROOT, "assets"), os.path.join(ROOT, "data")
WIDE, NARROW = 1086, 400            # drawing width of the desktop and the phone pictures
BLACK, WHITE, ORANGE = "#000", "#fff", "#ff7900"
GREY, DIM, LINE = "#a6a6a6", "#3a3a3a", "#6f6f6f"
# contribution colours: 0, 1-2, 3-5, 6-10, 11+
LEVELS = ("#4a4a4a", "#ffffff", "#ffc38a", "#dd6a00", "#ff8f0f")
LIMITS = (0, 2, 5, 10)


def n(value):
    """Short number for SVG."""
    return f"{value:.2f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(value) < 0.005 else f"{value:.2f}".rstrip("0").rstrip(".")


def load(name, default=None):
    path = os.path.join(DATA, name)
    if default is not None and not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as file:
        return json.load(file)


def save_json(name, value):
    write(os.path.join(DATA, name), json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def write(path, text):
    """Writes only when something changed, so git sees no noise."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        with open(path, encoding="utf-8", newline="") as file:
            if file.read() == text:
                return False
    with open(path, "w", encoding="utf-8", newline="") as file:
        file.write(text)
    return True


def level(count):
    return sum(count > limit for limit in LIMITS)


def parse_time(value):
    return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)


def stamp(value):
    return parse_time(value).strftime("%Y-%m-%d %H:%M UTC")


with open(os.path.join(ASSETS, "fonts.json"), encoding="utf-8") as _file:
    FONTS = json.load(_file)
with open(os.path.join(ASSETS, "icons.json"), encoding="utf-8") as _file:
    ICONS = json.load(_file)


def measure(text, size, font="mono", track=0):
    glyphs = FONTS[font]
    return sum(glyphs.get(c, glyphs["?"])[0] for c in text) * size / 1000 + track * max(len(text) - 1, 0)


class Picture:
    """An SVG that carries its letters as outlines, so it looks the same on every device."""

    def __init__(self, width, height, title, origin=0):
        self.width, self.height, self.title, self.origin = width, height, title, origin
        self.parts, self.glyphs, self.defs, self.css = [], {}, [], []

    def add(self, markup):
        self.parts.append(markup)

    def rect(self, x, y, w, h, fill="none", stroke=None, width=1, extra=""):
        line = f' stroke="{stroke}" stroke-width="{n(width)}"' if stroke else ""
        self.add(f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{fill}"{line}{extra}/>')

    def line(self, *points, stroke=WHITE, width=1, extra=""):
        d = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in points)
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{n(width)}"{extra}/>')

    def text(self, x, y, text, size, font="mono", fill=WHITE, anchor="start", track=0, extra=""):
        """Returns the x position after the text."""
        glyphs, k = FONTS[font], size / 1000
        total = measure(text, size, font, track)
        x -= {"start": 0, "middle": total / 2, "end": total}[anchor]
        cursor, uses = 0, []
        for char in text:
            char = char if char in glyphs else "?"
            advance, outline = glyphs[char]
            if outline:
                key = f"{font}{ord(char):x}"
                self.glyphs[key] = outline
                uses.append(f'<use href="#{key}" x="{n(cursor)}"/>')
            cursor += advance + track / k
        self.add(f'<g fill="{fill}" transform="translate({n(x)} {n(y)}) scale({k:.5g})"{extra}>{"".join(uses)}</g>')
        return x + total

    def icon(self, name, x, y, size, fill=WHITE):
        self.add(f'<path d="{ICONS[name]}" fill="{fill}" transform="translate({n(x)} {n(y)}) scale({size / 24:.4g})"/>')

    def arrow(self, x, y, size, stroke=WHITE, width=1.5):
        """Arrow to the upper right; x, y is the lower left corner."""
        self.add(f'<path d="M{n(x)} {n(y)}l{n(size)} {n(-size)}m{n(-size * .72)} 0h{n(size * .72)}v{n(size * .72)}" fill="none" stroke="{stroke}" stroke-width="{width}"/>')

    def cross(self, x, y, size=9, stroke="#d0d0d0"):
        self.add(f'<path d="M{n(x - size)} {n(y)}h{n(size * 2)}M{n(x)} {n(y - size)}v{n(size * 2)}" stroke="{stroke}" stroke-width="1.2"/>')

    def arc_text(self, cx, cy, r, text, size, font="monob", fill=WHITE, bottom=False, track=1.5):
        """Letters along a circle: over the top, or under the bottom."""
        k = size / 1000
        angle = -measure(text, size, font, track) / 2 / r
        for char in text:
            advance, shape = FONTS[font].get(char, FONTS[font]["?"])
            half = (advance * k + track) / 2 / r
            angle += half
            if shape:
                key = f"{font}{ord(char):x}"
                self.glyphs[key] = shape
                side = -1 if bottom else 1
                x, y = cx + math.sin(angle) * r, cy - side * math.cos(angle) * r
                turn = side * math.degrees(angle)
                self.add(f'<use href="#{key}" fill="{fill}" transform="translate({n(x)} {n(y)}) rotate({n(turn)}) scale({k:.4g}) translate({n(-advance / 2)} 0)"/>')
            angle += half

    def heading(self, y, text, small=False):
        """Rule, orange square and section title."""
        x, size = (12, 19) if small else (31, 30)
        edge = 8 if small else 20
        self.line((edge, y), (self.width - edge, y), stroke="#bdbdbd", width=1.2)
        box = 9 if small else 15
        self.rect(x, y + (17 if small else 27), box, box, ORANGE)
        self.text(x + (18 if small else 31), y + (28 if small else 44) + (0 if small else 1), text, size, "sans")

    def svg(self):
        glyphs = "".join(f'<path id="{key}" d="{d}"/>' for key, d in sorted(self.glyphs.items()))
        css = "".join(self.css)
        css += "@media(prefers-reduced-motion:reduce){*{animation:none!important}.move{display:none}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {n(self.width)} {n(self.height)}" width="{n(self.width)}" height="{n(self.height)}" preserveAspectRatio="none" role="img">'
                f"<title>{escape(self.title)}</title><style>{css}</style><defs>{glyphs}{''.join(self.defs)}</defs>"
                f'<rect width="{n(self.width)}" height="{n(self.height)}" fill="{BLACK}"/>{"".join(self.parts)}</svg>\n')

    def save(self, *path):
        text = self.svg()
        write(os.path.join(ASSETS, *path), text)
        return text


def scatter(seed, width, height, count, keep_out=()):
    """Star positions (x, y, radius, brightness, twinkle delay or None); keep_out is a list of (x0, y0, x1, y1)."""
    rng, out, tries = random.Random(seed), [], 0
    while len(out) < count and tries < count * 20:
        tries += 1
        x, y = rng.uniform(4, width - 4), rng.uniform(4, height - 4)
        if any(a < x < c and b < y < d for a, b, c, d in keep_out):
            continue
        out.append((x, y, rng.choice((.5, .6, .7, .9, 1.25)), rng.uniform(.25, .95), rng.uniform(0, 7) if rng.random() < .35 else None))
    return out


def draw_stars(picture, stars, shift=0, scale=1):
    for x, y, r, glow, delay in stars:
        twinkle = "" if delay is None else f' class="tw" style="animation-delay:-{n(delay)}s"'
        picture.add(f'<circle cx="{n(x - shift)}" cy="{n(y)}" r="{n(r * scale)}" fill="#fff" opacity="{n(glow)}"{twinkle}/>')
    picture.css.append("@keyframes tw{50%{opacity:.08}}.tw{animation:tw 5.5s ease-in-out infinite}")


def rotate(point, yaw=0, pitch=0, roll=0):
    """Turns a 3D point: yaw around the axis, pitch toward the viewer, roll in the picture plane. y is up, z to the viewer."""
    x, y, z = point
    c, s = math.cos(yaw), math.sin(yaw)
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(pitch), math.sin(pitch)
    y, z = y * c - z * s, y * s + z * c
    c, s = math.cos(roll), math.sin(roll)
    return x * c - y * s, x * s + y * c, z
