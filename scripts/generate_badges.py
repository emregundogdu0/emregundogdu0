"""Draws earned GitHub achievements as mission patches.

The list comes from data/achievements.json. Only what is in that file is drawn.
"""
import math

from orbital import GREY, ORANGE, WHITE, Picture, load, n

INK = "#0b0b0b"


def shark():
    return ('<path d="M-34 15C-24 9-15 -3-9 -22C-6 -32 2 -37 14 -38C9 -27 10 -13 19 2C24 9 30 13 36 15Z" fill="#fff"/>'
            f'<path d="M8 -8c2 7 5 13 10 18M1 -5c2 7 4 12 8 16" fill="none" stroke="{INK}" stroke-width="2.4"/>'
            f'<path d="M-46 17q7.7 -7 15.300 0t15.300 0t15.300 0t15.300 0t15.300 0t15.300 0" fill="none" stroke="{ORANGE}" stroke-width="4"/>'
            '<path d="M-38 27q6.300 -6 12.700 0t12.700 0t12.700 0t12.700 0t12.700 0t12.700 0" fill="none" stroke="#fff" stroke-width="2.4"/>')


def quickdraw():
    ticks = "".join(f'<path d="M0 -25v5" transform="rotate({a})" stroke="#fff" stroke-width="2"/>' for a in range(0, 360, 30))
    return (f'<circle cy="3" r="31" fill="none" stroke="#fff" stroke-width="5"/><path d="M-6 -39h12M0 -39v10M24 -25l7 -7" stroke="#fff" stroke-width="5"/>'
            f'<g transform="translate(0 3)">{ticks}</g><path d="M6 -19L-13 7H-1L-6 26L14 -2H2Z" fill="{ORANGE}"/>')


def pair():
    helmet = lambda x, visor: (f'<g transform="translate({x} 0)"><circle r="22" fill="#fff" stroke="{INK}" stroke-width="3"/><rect x="-15" y="-11" width="30" height="20" rx="9" fill="{visor}"/>'
                               '<path d="M-9 -5q4 -4 9 -4" stroke="#fff" stroke-width="2.200" fill="none"/><path d="M-16 24h32l3 9h-38z" fill="#fff"/></g>')
    return f'<g transform="translate(0 -5)">{helmet(-18, INK)}{helmet(18, ORANGE)}</g>'


def yolo(p):
    p.text(0, 24, "YOLO", 31, "name", anchor="middle", track=.5)
    p.add(f'<g transform="translate(0 -20) rotate(38)"><path d="M0 -21C8 -13 9 -3 7 8H-7C-9 -3 -8 -13 0 -21Z" fill="#fff"/><circle cy="-6" r="3" fill="{INK}"/>'
          f'<path d="M-7 0l-6 9v4l7 -4zM7 0l6 9v4l-7 -4z" fill="#fff"/><path d="M-4 10h8L0 24Z" fill="{ORANGE}"/></g>')


def galaxy():
    out = ""
    for arm in range(3):
        points = [(8 + i * 1.15, arm * 2.094 + i * .17) for i in range(27)]
        d = "M" + "L".join(f"{n(r * math.cos(a))} {n(r * math.sin(a) * .8)}" for r, a in points)
        out += f'<path d="{d}" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
    return out + f'<circle r="9" fill="{ORANGE}"/>'


def star():
    d = "M" + "L".join(f"{n((36 if i % 2 == 0 else 16) * math.sin(i * math.pi / 5))} {n(-(36 if i % 2 == 0 else 16) * math.cos(i * math.pi / 5))}" for i in range(10)) + "Z"
    return f'<path d="{d}" fill="#fff" stroke="#fff" stroke-width="4" stroke-linejoin="round"/><path d="{d}" fill="{ORANGE}" transform="scale(.48)"/>'


def arctic():
    return ('<path d="M-42 24L-14 -24L2 2L12 -12L42 24Z" fill="#fff"/><path d="M-14 -24L-22 -10L-14 -14L-7 -8L-5 -12Z" fill="#9fb4c4"/>'
            f'<rect x="-9" y="8" width="18" height="16" fill="{INK}"/><rect x="-5" y="12" width="10" height="12" fill="{ORANGE}"/>')


def other():
    return f'<circle r="20" fill="#fff"/><ellipse rx="37" ry="11" fill="none" stroke="{ORANGE}" stroke-width="5" transform="rotate(-20)"/>'


EMBLEMS = {"Pull Shark": shark, "Quickdraw": quickdraw, "Pair Extraordinaire": pair, "YOLO": yolo, "Galaxy Brain": galaxy, "Starstruck": star, "Arctic Code Vault Contributor": arctic}
SHORT = {"Arctic Code Vault Contributor": "ARCTIC CODE VAULT"}


def patch(p, x, y, size, badge, index):
    """One patch with radius 92, scaled to size."""
    name, tier = badge["name"], badge["tier"]
    p.add(f'<g transform="translate({n(x)} {n(y)}) scale({n(size / 92)})"><circle r="91" fill="#fff"/><circle r="87" fill="{INK}"/>'
          '<circle r="82.500" fill="none" stroke="#8a8a8a" stroke-width="1.400" stroke-dasharray="4 3"/>'
          f'<circle r="55" fill="#141414" stroke="{ORANGE}" stroke-width="2.500"/>')
    p.add(f'<g class="ring" style="animation-delay:-{index * 5}s"><ellipse rx="53" ry="53" fill="none" stroke="#fff" stroke-width="1" stroke-dasharray="1 12"/></g>')
    label = SHORT.get(name, name.upper())
    p.arc_text(0, 0, 63.5, label, 15.5 if len(label) < 14 else 13, track=2.2 if len(label) < 14 else 1.2)
    p.arc_text(0, 0, 74, f"TIER ×{tier}" if tier > 1 else "EARNED", 13, fill=ORANGE, bottom=True, track=2)
    for side in (-1, 1):
        p.add(f'<path d="M{side * 69} 8l2.500 5.500h-5z" fill="{ORANGE}"/>')
    emblem = EMBLEMS.get(name, other)
    if emblem is yolo:
        yolo(p)
    else:
        p.add(emblem())
    p.add("</g>")


def draw(small, badges):
    width, columns = (400, 2) if small else (1086, 4)
    rows = [badges[i:i + columns] for i in range(0, len(badges), columns)]
    top, high, size = (44, 168, 74) if small else (72, 216, 92)
    names = ", ".join(b["name"] + (f" tier {b['tier']}" if b["tier"] > 1 else "") for b in badges)
    p = Picture(width, top + high * len(rows) + (4 if small else 8), f"Mission badges, earned on GitHub: {names}")
    p.heading(4 if small else 7, "Mission Badges", small)
    p.css.append("@keyframes ring{to{transform:rotate(360deg)}}.ring{animation:ring 60s linear infinite}")
    for r, row in enumerate(rows):
        step = width / columns if len(row) < columns or small else (width - 40) / columns
        left = (width - step * len(row)) / 2
        for c, badge in enumerate(row):
            x = left + step * (c + .5)
            if c and not small:
                p.line((x - step / 2, top + high * r + 40), (x - step / 2, top + high * (r + 1) - 40), stroke="#5a5a5a")
            patch(p, x, top + high * (r + .5) - 4, size, badge, r * columns + c)
    p.save("badges", f"mission-badges{'-mobile' if small else ''}.svg")


def main():
    badges = load("achievements.json")["achievements"]
    for small in (False, True):
        draw(small, badges)


if __name__ == "__main__":
    main()
