"""Draws the animated header (five tiles that sit next to each other) and the link bar.

Each planet is its own picture, because GitHub only allows links around whole
pictures. The tiles share one drawing plane, so the flight path runs through.
"""
import base64
import math
import os
import random
from datetime import timedelta

from generate_sections import public_repos
from orbital import (ASSETS, BLACK, GREY, ORANGE, WHITE, Picture, draw_stars, load, measure, n, parse_time, rotate, scatter)

TILES = ("name", "earth", "mars", "saturn", "neptune")
# x edges of the tiles, planet centres and radii, label side; the phone plane is its own layout
WIDE_PLAN = {"id": "", "width": 1086, "height": 385, "edges": (0, 356, 520, 682, 914, 1086), "small": False,
             "planets": {"earth": (438, 156, 63), "mars": (601, 236, 60), "saturn": (798, 152, 57), "neptune": (996, 230, 58)}}
NARROW_PLAN = {"id": "-mobile", "width": 400, "height": 196, "small": True,
               "edges": tuple(e * 400 / 1086 for e in WIDE_PLAN["edges"]),
               "planets": {"earth": (161.4, 84, 24), "mars": (221.5, 112, 23), "saturn": (294, 84, 21), "neptune": (368, 112, 23.5)}}
LABELS = {"earth": ("01", "AWARDS"), "mars": ("02", "REPOS"), "saturn": ("03", "ACHIEVEMENTS"), "neptune": ("04", "TECH STACK")}
TITLES = {"earth": "Earth: honors and awards", "mars": "Mars: public repositories", "saturn": "Saturn: competition results", "neptune": "Neptune: tech stack"}
HALO = {"earth": "#4b93ff", "mars": "#c9602e", "saturn": "#c79a5e", "neptune": "#3f74ff"}
TRIP = 64  # seconds between two departures of the spacecraft


def flight_path(plan):
    """Smooth curve through the planets, as a list of points."""
    p = [plan["planets"][k] for k in TILES[1:]]
    points = [(x, y) for x, y, _ in p]
    step = points[1][0] - points[0][0]
    points = [(points[0][0] - step, points[1][1])] + points + [(points[-1][0] + step, points[-2][1])] * 1
    points = points + [(points[-1][0] + step, points[-1][1])]
    out = []
    for i in range(1, len(points) - 2):
        a, b, c, d = points[i - 1:i + 3]
        for s in range(24):
            t = s / 24
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                                   + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    return out


def spacecraft(picture, plan, path, left, right):
    """A small ship that crosses this tile during its share of the trip."""
    lengths = [0]
    for a, b in zip(path, path[1:]):
        lengths.append(lengths[-1] + math.dist(a, b))
    inside = [i for i, (x, _) in enumerate(path) if left - 6 <= x <= right + 6]
    if len(inside) < 2:
        return
    first, last, total = lengths[inside[0]], lengths[inside[-1]], lengths[-1]
    busy = .55  # share of the loop with a ship on the way
    t0, t1 = first / total * busy, last / total * busy
    d = "M" + "L".join(f"{n(path[i][0] - left)} {n(path[i][1])}" for i in inside)
    k = .62 if plan["small"] else 1
    eps = min(.012, (t1 - t0) / 4)
    t0 = max(t0, .0001)
    picture.add(
        f'<g class="move" opacity="0"><g><path d="M9 0L-3 -3.4L-1 0L-3 3.4Z" fill="#fff" transform="scale({k})"/>'
        f'<path d="M-2.4 0L-12 0" stroke="{ORANGE}" stroke-width="{n(1.7 * k)}" transform="scale({k})" stroke-linecap="round"/>'
        f'<path d="M-12 0L-24 0" stroke="{ORANGE}" stroke-width="1" opacity=".4" transform="scale({k})"/>'
        f'<animateMotion path="{d}" rotate="auto" dur="{TRIP}s" repeatCount="indefinite" calcMode="linear" '
        f'keyPoints="0;0;1;1" keyTimes="0;{t0:.4f};{t1:.4f};1"/></g>'
        f'<animate attributeName="opacity" dur="{TRIP}s" repeatCount="indefinite" values="0;0;1;1;0;0" '
        f'keyTimes="0;{t0:.4f};{t0 + eps:.4f};{t1 - eps:.4f};{t1:.4f};1"/></g>')


def planet_image(name, plan):
    file = name + ("-small" if plan["small"] else "") + ".webp"
    with open(os.path.join(ASSETS, "planets", file), "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode()


def ring_path(rx, ry):
    return f"M{n(-rx)} 0A{n(rx)} {n(ry)} 0 0 0 {n(rx)} 0A{n(rx)} {n(ry)} 0 0 0 {n(-rx)} 0"


def saturn_rings(r, lit, slots):
    """Returns (behind, in front). Lit arcs on the outer ring stand for competitions."""
    rng, body, css = random.Random("rings"), "", ""
    squash = .285
    k = 1.24
    while k < 1.93:
        gap = 1.66 < k < 1.72
        shade = rng.uniform(.25, .9) * (.45 if k < 1.4 else 1)
        if not gap:
            body += f'<path d="{ring_path(r * k, r * k * squash)}" stroke="#e2c69c" stroke-width="{n(r * .027)}" opacity="{n(shade)}"/>'
        k += .025
    for k, size, seconds, count in ((1.33, 1.1, 21, 3), (1.52, 1.3, 27, 4), (1.80, 1.1, 34, 3)):
        part = 100 / count
        body += (f'<path class="spin" style="animation-duration:{seconds}s" d="{ring_path(r * k, r * k * squash)}" pathLength="100" stroke="#fff" '
                 f'stroke-width="{n(size * max(r / 57, .7))}" stroke-linecap="round" stroke-dasharray=".01 {n(part - .01)}"/>')
    slot = 100 / slots
    outer = ring_path(r * 2.0, r * 2.0 * squash)
    body += f'<path class="spin" d="{outer}" pathLength="100" stroke="#6b6b6b" stroke-width="{n(r * .03)}" stroke-dasharray="{n(slot * .72)} {n(slot * .28)}"/>'
    if lit:
        dash = " ".join(f"{n(slot * .72)} {n(slot * .28)}" for _ in range(lit - 1))
        dash = f"{dash} {n(slot * .72)} {n(100 - slot * lit + slot * .28)}".strip()
        body += f'<path class="spin" d="{outer}" pathLength="100" stroke="{ORANGE}" stroke-width="{n(r * .05)}" stroke-dasharray="{dash}"/>'
    css = "@keyframes spin{to{stroke-dashoffset:-100}}.spin{animation:spin 80s linear infinite}"
    return body, css


def moons(r, count):
    """Square satellites on tilted paths around Neptune."""
    body = ""
    for i in range(count):
        k, seconds = 1.2 + i * .055, 15 + i * 6
        squash = .22 + .05 * (i % 3)
        size = max(r * .07, 2.2)
        d = ring_path(r * k, r * k * squash)
        around = 2 * math.pi * r * k * math.sqrt((1 + squash ** 2) / 2)
        part = size / around * 100
        body += f'<path d="{d}" stroke="#fff" stroke-width=".6" opacity=".28"/>'
        body += (f'<path class="spin" style="animation-duration:{seconds}s;animation-delay:-{i * 4.7:.1f}s" d="{d}" pathLength="100" '
                 f'stroke="{ORANGE if i >= 3 else WHITE}" stroke-width="{n(size)}" stroke-dasharray="{n(part)} {n(100 - part)}"/>')
    return body


def stations(r, count, seconds):
    """Small research stations that turn with the surface of Mars."""
    spots = ((-64, 12), (-10, -22), (48, 20), (100, -8), (150, 26), (-118, -18), (-40, 34), (78, -34))[:count]
    steps, out = 32, ""
    for i, (lon, lat) in enumerate(spots):
        place, seen = [], []
        for s in range(steps + 1):
            a = math.radians(lon + 360 * s / steps)
            b = math.radians(lat)
            x, y, z = rotate((math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)), 0, math.radians(8), math.radians(-20))
            place.append(f"{n(x * r)} {n(-y * r)}")
            seen.append("1" if z > .22 else "0")
        k = max(r / 60, .6)
        out += (f'<g opacity="0"><g transform="scale({n(k)})"><path d="M-3.6 1.4a3.6 3.6 0 0 1 7.2 0z" fill="#fff"/><path d="M-5 1.9h10" stroke="#fff" stroke-width="1"/>'
                f'<path d="M0 -2.2v-4.2" stroke="#fff" stroke-width=".8"/><circle class="tw" style="animation-duration:2.4s;animation-delay:-{i * .7:.1f}s" cy="-6.8" r="1.5" fill="{ORANGE}"/></g>'
                f'<animateTransform attributeName="transform" type="translate" dur="{seconds}s" repeatCount="indefinite" values="{";".join(place)}"/>'
                f'<animate attributeName="opacity" dur="{seconds}s" repeatCount="indefinite" values="{";".join(seen)}"/></g>')
    return out


def night(picture, x, y, r, updated, longitude):
    """A soft shadow that grows with the night at home, at the time of the last update."""
    hour = (updated.hour + updated.minute / 60 + longitude / 15) % 24
    sun = math.cos((hour - 12) / 12 * math.pi)          # 1 at noon, -1 at midnight
    reach = 1.15 + .95 * (sun + 1) / 2                  # how far away the shadow circle is, in radii
    dx, dy = x + r * reach * .74, y + r * reach * .62
    picture.defs.append('<radialGradient id="night"><stop offset=".55" stop-color="#000" stop-opacity=".78"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
    picture.add(f'<circle cx="{n(dx)}" cy="{n(dy)}" r="{n(r * 1.45)}" fill="url(#night)" clip-path="url(#disc)"/>')


def label(picture, name, plan, x, y, r, width):
    number, words = LABELS[name]
    above = name in ("earth", "saturn")
    if plan["small"]:
        size = 9.2 if name in ("neptune", "earth", "mars") else 9.6
        half = measure(words, size, "monob") / 2
        x_text = min(max(x, half + 2), width - half - 2)
        base = y - r - 25 if above else y + r + 22
        picture.line((x, y - r * .93 if above else y + r * .93), (x, base + 15 if above else base - 9), stroke="#ddd", width=.8)
        picture.text(x_text, base, number, 9.2, "monob", ORANGE, "middle")
        picture.text(x_text, base + 11, words, size, "monob", WHITE, "middle")
        return
    size = 16
    total = measure(number + " ", size, "monob") + measure(words, size, "monob")
    start = min(x - r * .35 + 14, width - total - 6)
    rule = y - r - 30 if above else y + r + 27
    dot = start - 14
    dot = (dot, y + math.sqrt(max((r * .97) ** 2 - (dot - x) ** 2, 0)) * (-1 if above else 1))
    picture.line(dot, (start, rule), (start + total, rule), stroke=WHITE, width=1.3)
    picture.add(f'<circle cx="{n(dot[0])}" cy="{n(dot[1])}" r="4" fill="#fff"/>')
    after = picture.text(start, rule - 10 if above else rule + 20, number + " ", size, "monob", ORANGE)
    picture.text(after, rule - 10 if above else rule + 20, words, size, "monob")


def name_tile(plan, profile, stars):
    width, height = plan["edges"][1], plan["height"]
    first, last = profile["name"]
    p = Picture(width, height, f"{first} {last}. {profile['role']}. {profile['place']}.")
    draw_stars(p, [s for s in stars if s[0] < width - 1], 0, .8 if plan["small"] else 1)
    if plan["small"]:
        p.rect(10, 15, 6, 6, ORANGE)
        p.text(21, 22, "ORBITAL", 10, "monob", track=.6)
        size = 24
        size *= 115 / measure(last, size, "name", -.6)
        p.text(9, 65, first, size, "name", track=-.6)
        p.text(9, 65 + size * 1.08, last, size, "name", track=-.6)
        p.rect(10, 102, 26, 2.5, ORANGE)
        for i, row in enumerate(("AI & Software", "Developer")):
            p.text(10, 121 + i * 12.5, row, 10.4, "mono")
        for i, row in enumerate(("METU Northern", "Cyprus Campus")):
            p.text(10, 151 + i * 12, row, 9.6, "mono", GREY)
        p.cross(5, 190, 4)
        p.cross(5, 5, 4)
        return p
    p.cross(18, 27)
    p.cross(18, 373)
    p.line((15, 42), (15, 137), stroke="#888", width=1)
    p.rect(46, 43, 13, 13, ORANGE)
    end = p.text(69, 57, "ORBITAL", 24, "monob", track=1)
    p.line((end + 20, 49), (width - 46, 49), stroke="#ccc", width=1.1)
    p.line((width - 46, 42), (width - 46, 57), stroke="#ccc", width=1.1)
    size = 60
    size *= 303 / measure(last, size, "name", -1.5)
    p.text(43, 157, first, size, "name", track=-1.5)
    p.text(43, 157 + size * 1.08, last, size, "name", track=-1.5)
    p.rect(48, 246, 75, 5, ORANGE)
    p.text(47, 291, profile["role"], 20.5, "mono")
    p.text(47, 318, profile["place"], 17.3, "mono", "#d4d4d4")
    return p


def planet_tile(name, index, plan, path, stars, github, profile, counts, active):
    left, right = plan["edges"][index], plan["edges"][index + 1]
    width, height = right - left, plan["height"]
    cx, cy, r = plan["planets"][name]
    x = cx - left
    p = Picture(width, height, f"{TITLES[name]}. Open this section.")
    draw_stars(p, [s for s in stars if left + 1 < s[0] < right - 1], left, .8 if plan["small"] else 1)
    p.line(*[(a - left, b) for a, b in path if left - 20 < a < right + 20], stroke="#c9c9c9", width=.8 if plan["small"] else 1.1)
    spacecraft(p, plan, path, left, right)
    if active:
        p.add(f'<circle class="pulse" cx="{n(x)}" cy="{n(cy)}" r="{n(r)}" fill="none" stroke="{ORANGE}" stroke-width="{n(r * .04)}"/>')
        p.css.append(f"@keyframes pulse{{0%{{transform:scale(1);opacity:.9}}60%,100%{{transform:scale(1.32);opacity:0}}}}"
                     f".pulse{{transform-origin:{n(x)}px {n(cy)}px;animation:pulse 5s ease-out infinite}}")
    p.defs.append(f'<radialGradient id="halo"><stop offset=".78" stop-color="{HALO[name]}" stop-opacity=".55"/><stop offset="1" stop-color="{HALO[name]}" stop-opacity="0"/></radialGradient>'
                  f'<clipPath id="disc"><circle cx="{n(x)}" cy="{n(cy)}" r="{n(r)}"/></clipPath>')
    if name in ("earth", "neptune"):
        p.add(f'<circle cx="{n(x - r * .07)}" cy="{n(cy - r * .06)}" r="{n(r * 1.15)}" fill="url(#halo)"/>')
    ring = ""
    if name == "saturn":
        ring, css = saturn_rings(r, counts["competitions"], max(12, counts["competitions"]))
        tilt = -18
    if name == "neptune":
        ring, css = moons(r, counts["satellites"]), "@keyframes spin{to{stroke-dashoffset:-100}}.spin{animation:spin 80s linear infinite}"
        tilt = -24
    if ring:
        p.css.append(css)
        big = r * 2.4
        p.defs.append(f'<clipPath id="back"><path d="M{n(-big)} {n(-big)}h{n(big * 2)}v{n(big)}h{n(-big * 2)}z"/></clipPath>'
                      f'<clipPath id="front"><path d="M{n(-big)} 0h{n(big * 2)}v{n(big)}h{n(-big * 2)}z"/></clipPath><g id="ring" fill="none">{ring}</g>')
        place = f'transform="translate({n(x)} {n(cy)}) rotate({tilt})"'
        p.add(f'<g {place}><use href="#ring" clip-path="url(#back)"/></g>')
    # the picture is a little larger than the clip circle, that keeps the edge clean
    half = r / .985
    p.add(f'<g clip-path="url(#disc)"><image x="{n(x - half)}" y="{n(cy - half)}" width="{n(half * 2)}" height="{n(half * 2)}" href="{planet_image(name, plan)}"/></g>')
    if name == "earth":
        night(p, x, cy, r, parse_time(github["updated_at"]), profile["home_longitude"])
    if name == "mars":
        p.add(f'<g transform="translate({n(x)} {n(cy)})">{stations(r, counts["stations"], 36)}</g>')
    if ring:
        p.add(f'<g {place}><use href="#ring" clip-path="url(#front)"/></g>')
    label(p, name, plan, x, cy, r, width)
    if name == "neptune":
        s = 4 if plan["small"] else 9
        p.cross(width - (5 if plan["small"] else 18), 5 if plan["small"] else 27, s)
        p.cross(width - (5 if plan["small"] else 18), 190 if plan["small"] else 373, s)
    return p


def activity(github, competitions):
    """Which planets pulse: something public happened there lately."""
    now = parse_time(github["updated_at"])
    recent = lambda day, days: now - parse_time(day + "T00:00:00Z") < timedelta(days=days)
    commit = github["last_commit"]
    return {"earth": False, "saturn": False,
            "mars": bool(commit) and now - parse_time(commit["at"]) < timedelta(days=14),
            "neptune": any(recent(r["created"], 30) for r in github["repositories"])}


def links(profile):
    """The link bar: one picture per link."""
    for plan, width, height, size in (("", 1086 / 4, 52, 22), ("-mobile", 100, 34, 10.8)):
        small = bool(plan)
        for i, link in enumerate(profile["links"]):
            p = Picture(width, height, link["label"])
            words = measure(link["label"], size, "sans")
            head = size * .58
            gap = 4 if small else 14
            x = (width - words - gap - head) / 2
            base = height / 2 + size * .33
            p.line((0, .8), (width, .8), stroke="#cfcfcf", width=1.3)
            p.line((0, height - .8), (width, height - .8), stroke="#cfcfcf", width=1.3)
            if i:
                p.line((.7, height * .25), (.7, height * .75), stroke="#cfcfcf", width=1.3)
            p.text(x, base, link["label"], size, "sans")
            p.arrow(x + words + gap, base, head, width=1.1 if small else 1.7)
            p.save("nav", f"{link['id']}{plan}.svg")


def main():
    profile, github, competitions = load("profile.json"), load("github.json"), load("competitions.json")["competitions"]
    now = parse_time(github["updated_at"])
    fresh = sum(now - parse_time(r["created"] + "T00:00:00Z") < timedelta(days=90) for r in github["repositories"])
    counts = {"competitions": len(competitions), "satellites": min(3 + fresh, 6), "stations": min(len(public_repos(github)), 8)}
    active = activity(github, competitions)
    for plan in (WIDE_PLAN, NARROW_PLAN):
        small = plan["small"]
        keep_out = [(0, 60, 350, 340)] if not small else [(0, 8, 128, 175)]
        keep_out += [(x - r - 30, y - r - 60, x + r + 30, y - r) if y < 160 and not small else (x - r - 30, y + r, x + r + 30, y + r + 60) if not small else
                     (x - 32, y - r - 36, x + 32, y - r) if y < 100 else (x - 32, y + r, x + 32, y + r + 36) for x, y, r in plan["planets"].values()]
        keep_out += [(x - r * 1.25, y - r * 1.25, x + r * 1.25, y + r * 1.25) for x, y, r in plan["planets"].values()]
        amount = min(150 + github["stars"] * 4, 420) * (.5 if small else 1)
        stars = scatter("orbital", plan["width"], plan["height"], int(amount), keep_out)
        path = flight_path(plan)
        name_tile(plan, profile, stars).save("hero", f"name{plan['id']}.svg")
        for i, name in enumerate(TILES[1:], 1):
            planet_tile(name, i, plan, path, stars, github, profile, counts, active[name]).save("hero", f"{name}{plan['id']}.svg")
    links(profile)


if __name__ == "__main__":
    main()
