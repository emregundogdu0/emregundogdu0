"""Draws the contribution orbit: one square per calendar day on four orbits around a turning globe."""
import json
import math
import os
from datetime import date

from orbital import (ASSETS, GREY, LEVELS, ORANGE, WHITE, Picture, draw_stars, level, load, measure, n, rotate, scatter, stamp)

ORBITS = 4
TURN = 90             # seconds for one turn of the globe
AXIS = (math.radians(20), math.radians(-14))   # toward the viewer, to the side
CAMERA = 9.5          # distance in globe radii, decides how strong the perspective is
# radius in globe radii, tilt of the orbit, direction of the tilt
PLANES = ((1.66, 15, 96), (2.12, 11, -74), (2.60, 13, 64), (3.06, 8, -116))
CRAFT = 1             # the orbit that carries the satellite


def project(point):
    """3D point in globe radii to the picture plane; the last value is the depth."""
    k = CAMERA / (CAMERA - point[2])
    return point[0] * k, -point[1] * k, point[2], k


def orbit_point(plane, angle):
    radius, tilt, node = plane
    x, y, z = radius * math.cos(angle), 0, radius * math.sin(angle)
    # tilt around an axis in the orbital plane, then look down a little
    a, t = math.radians(node), math.radians(tilt)
    u, v = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
    y, v = -v * math.sin(t), v * math.cos(t)
    x, z = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
    return project(rotate((x, y, z), 0, math.radians(12), math.radians(-5)))


def even_steps(plane, count, fine=1440):
    """Places days at equal distances as seen on the picture, starting at the far left."""
    points = [orbit_point(plane, 2 * math.pi * i / fine + math.pi) for i in range(fine + 1)]
    length = [0]
    for a, b in zip(points, points[1:]):
        length.append(length[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    out, j = [], 0
    for i in range(count):
        goal = length[-1] * i / count
        while length[j + 1] < goal:
            j += 1
        out.append(points[j])
    return out


def surface(lon, lat, turn):
    a, b = math.radians(lon + turn), math.radians(lat)
    x, y, z = rotate((math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)), 0, *AXIS)
    if z < 0:  # behind the horizon: slide to the edge, so shapes can morph without jumps
        k = math.hypot(x, y) or 1
        x, y = x / k, y / k
    return x, y


def outline(points, r, close):
    d, last = "", None
    for x, y in points:
        now = (round(x * r * 2), round(-y * r * 2))
        d += f"{'M' if last is None else 'l'}{now[0] - (last[0] if last else 0)} {now[1] - (last[1] if last else 0)}"
        last = now
    return d + ("z" if close else "")


def globe(picture, cx, cy, r, line):
    """Wireframe Earth. Coast and meridians morph between key positions, so it stays sharp at any size."""
    with open(os.path.join(ASSETS, "land.json"), encoding="utf-8") as file:
        land = json.load(file)
    frames = 40
    coast = [" ".join(outline([surface(x, y, 360 * f / frames - 30) for x, y in ring], r, True) for ring in land) for f in range(frames + 1)]
    grid = []
    for f in range(5):
        grid.append("".join(outline([surface(lon, lat, 15 * f / 4) for lat in range(-90, 91, 10)], r, False) for lon in range(0, 360, 15)))
    parallels = ""
    for lat in range(-75, 90, 15):
        run = []
        for lon in range(0, 365, 5):
            a, b = math.radians(lon), math.radians(lat)
            x, y, z = rotate((math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)), 0, *AXIS)
            if z >= 0:
                run.append((x, y))
            elif run:
                parallels += outline(run, r, False)
                run = []
        if run:
            parallels += outline(run, r, False)
    picture.defs.append(
        '<radialGradient id="body" cx=".66" cy=".22" r=".85"><stop stop-color="#1b1b1b"/><stop offset="1" stop-color="#050505"/></radialGradient>'
        '<radialGradient id="soil" gradientUnits="userSpaceOnUse" cx="%d" cy="%d" r="%d"><stop stop-color="#bdbdbd"/><stop offset=".4" stop-color="#6a6a6a"/><stop offset=".85" stop-color="#262626"/></radialGradient>'
        % (r * .7, -r * 1.2, r * 3.2)
        + f'<pattern id="tone" width="6" height="6" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.25" opacity=".6"/><circle cx="4.5" cy="4.5" r="1.25" opacity=".6"/></pattern>')
    picture.add(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="url(#body)" fill-opacity=".86"/>')
    picture.defs.append(f'<path id="land" d="{coast[0]}"><animate attributeName="d" dur="{TURN}s" repeatCount="indefinite" values="{";".join(coast)}"/></path>')
    motion = lambda values, seconds: f'<animate attributeName="d" dur="{seconds:g}s" repeatCount="indefinite" values="{";".join(values)}"/>'
    picture.add(f'<g transform="translate({n(cx)} {n(cy)}) scale(.5)" stroke-linejoin="round"><g fill="url(#soil)" stroke="#f0f0f0" stroke-opacity=".5" stroke-width="{n(line * 1.4)}"><use href="#land"/></g>'
                f'<g fill="url(#tone)"><use href="#land"/></g>'
                f'<path d="{grid[0]}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="{n(line * 2)}">{motion(grid, TURN / 24)}</path>'
                f'<path d="{parallels}" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="{n(line * 2)}"/></g>')
    picture.add(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="{n(line * 1.7)}"/>')


def cell_size(count, room):
    """Quiet days are small, busy days fill the room between two days."""
    return room * (.36 if not count else min(.5 + .075 * math.log2(count), .88))


def round_trip(plane, fine=720):
    points = [orbit_point(plane, 2 * math.pi * i / fine) for i in range(fine + 1)]
    return sum(math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(points, points[1:]))


def satellite(size):
    s = size
    panel = "".join(f'<path d="M{n(side * (7 + i * 4.6))} -3.6h{n(side * 4)}v7.2h{n(-side * 4)}z" fill="#111" stroke="#fff" stroke-width=".9"/>' for side in (-1, 1) for i in range(4))
    return (f'<g transform="scale({n(s)}) rotate(24)"><path d="M-7 0h14" stroke="#fff" stroke-width="1.2"/>{panel}<rect x="-4" y="-5.5" width="8" height="11" fill="#fff"/>'
            f'<rect x="-2" y="-3" width="4" height="3" fill="{ORANGE}"/><path d="M0 5.5v4M-3 11.5a3.2 3.2 0 0 1 6 0z" fill="#fff" stroke="#fff" stroke-width=".8"/></g>')


def draw(small, github):
    width, height = (400, 306) if small else (1086, 478)
    cx, cy, r = (200, 150, 62) if small else (543, 250, 140)
    scale = .55 if small else 1
    days, total = github["days"], github["contributions_365"]
    first, last = days[0]["date"], days[-1]["date"]
    picture = Picture(width, height, f"Contribution orbit: {total} contributions from {first} to {last}. Every square is one day, {ORBITS} orbits around the Earth.")
    draw_stars(picture, scatter("orbit", width, height, int(min(110 + github["stars"] * 3, 320) * (.5 if small else 1)),
                                [(0, 0, width, 76 if not small else 42), (0, height - (70 if small else 50), width, height), (0, 90, 220, 130), (width - 220, 90, width, 130), (cx - r * 1.05, cy - r * 1.05, cx + r * 1.05, cy + r * 1.05)]), 0, .8 if small else .9)
    picture.heading(7 if not small else 4, "Contribution orbit", small)
    # legend
    box, gap, size = (7, 3, 8.4) if small else (13, 5, 16.5)
    y = 31 if small else 51
    right = width - (8 if small else 26)
    picture.text(right, y, "More", size, "mono", "#ddd", "end")
    x = right - measure("More", size) - (6 if small else 16) - (box + gap) * len(LEVELS) + gap
    for i, color in enumerate(LEVELS):
        picture.rect(x + i * (box + gap), y - box * .92, box, box, color)
    picture.text(x - (6 if small else 16), y, "Less", size, "mono", "#ddd", "end")

    behind, front, paths = [], [], []
    # every orbit gets as many days as fit, so the distance between two days is the same everywhere
    trips = [round_trip(plane) for plane in PLANES]
    room = sum(trips) * r / len(days)
    ends = [round(len(days) * sum(trips[:i + 1]) / sum(trips)) for i in range(ORBITS)]
    start = 0
    for o, plane in enumerate(PLANES):
        count = ends[o] - start
        part = days[start:start + count]
        start += count
        ring = [orbit_point(plane, 2 * math.pi * i / 180 + math.pi) for i in range(181)]
        for a, b in zip(ring, ring[1:]):
            (front if a[2] + b[2] > 0 else behind).append((-99, f'<path d="M{n(cx + a[0] * r)} {n(cy + a[1] * r)}L{n(cx + b[0] * r)} {n(cy + b[1] * r)}" stroke="#fff" stroke-opacity="{".3" if a[2] + b[2] > 0 else ".16"}" stroke-width="{".5" if small else ".7"}"/>'))
        for day, (px, py, depth, k) in zip(part, even_steps(plane, count)):
            side = cell_size(day["count"], room) * min(.45 + .55 * k, 1.12)
            mark = ' class="now"' if day["date"] == last else ""
            tone = LEVELS[level(day["count"])]
            fade = "" if depth > 0 else f' opacity="{n(max(.5, 1 + depth * .2))}"'
            (front if depth > 0 else behind).append((depth, f'<rect x="{n(cx + px * r - side / 2)}" y="{n(cy + py * r - side / 2)}" width="{n(side)}" height="{n(side)}" fill="{tone}"{fade}{mark}/>'))
        paths.append((part[0]["date"], part[-1]["date"], sum(d["count"] for d in part)))

    # satellite: one copy behind the globe, one in front, each visible on its half of the orbit
    steps, seconds = 96, 48
    ring = [orbit_point(PLANES[CRAFT], -2 * math.pi * i / steps) for i in range(steps + 1)]
    route = ";".join(f"{n(cx + p[0] * r)} {n(cy + p[1] * r)}" for p in ring)
    trail = min(3 + github["streak"], 40)      # grows with the streak
    craft = {"b": "", "f": ""}
    for side in craft:
        show = ";".join("1" if (p[2] > 0) == (side == "f") else "0" for p in ring)
        for i in range(trail, -1, -1):
            shape = satellite(.62 if small else 1.15) if i == 0 else f'<rect x="{n(-1.5 * scale)}" y="{n(-1.5 * scale)}" width="{n(3 * scale)}" height="{n(3 * scale)}" fill="{ORANGE}" opacity="{n(.95 * (1 - i / (trail + 1)))}"/>'
            # a negative start keeps the trail in place from the first moment
            lag = f' begin="{n(-seconds + i * .34 + (.55 if i else 0))}s"'
            craft[side] += (f'<g opacity="0">{shape}<animateTransform attributeName="transform" type="translate" dur="{seconds}s"{lag} repeatCount="indefinite" values="{route}"/>'
                            f'<animate attributeName="opacity" calcMode="discrete" dur="{seconds}s"{lag} repeatCount="indefinite" values="{show}"/></g>')
    picture.add(f'<g fill="none">{"".join(m for _, m in sorted(behind, key=lambda b: b[0]))}</g><g class="move">{craft["b"]}</g>')
    globe(picture, cx, cy, r, .45 if small else .75)
    picture.add(f'<g fill="none">{"".join(m for _, m in sorted(front, key=lambda b: b[0]))}</g><g class="move">{craft["f"]}</g>')
    picture.css.append("@keyframes now{50%{opacity:.25}}.now{animation:now 1.8s ease-in-out infinite;stroke:#fff;stroke-width:1.5}")

    # frame, ruler and readings
    low = height - (62 if small else 42)
    if not small:
        for side in (15, width - 15):
            picture.line((side, 92), (side, low - 22), stroke="#9a9a9a")
            sign = 1 if side < 100 else -1
            for i in range(25):
                picture.line((side + sign * 4, 104 + i * 12), (side + sign * (14 if i % 5 == 0 else 9), 104 + i * 12), stroke="#9a9a9a", width=.9)
            picture.cross(side + sign * 3, 78)
            picture.cross(side + sign * 3, low)
        picture.line((36, low), (width - 36, low), stroke="#8a8a8a", extra=' stroke-dasharray="88 12 260 12 130 12 130 12 260 12 88"')
        base = low + 28
        x = picture.text(36, base, f"{total:,}", 19, "monob", ORANGE)
        picture.text(x + 10, base, "contributions in the last 365 days", 14.5, "mono", "#ddd")
        picture.text(width - 36, base, f"Updated {stamp(github['updated_at'])}", 14.5, "mono", GREY, "end")
    else:
        picture.line((8, low + 14), (width - 8, low + 14), stroke="#8a8a8a", width=.8)
        x = picture.text(10, low + 33, f"{total:,}", 13, "monob", ORANGE)
        picture.text(x + 6, low + 33, "contributions in the last 365 days", 9.8, "mono", "#ddd")
        picture.text(10, low + 49, f"Updated {stamp(github['updated_at'])}", 9.4, "mono", GREY)
    # small label per orbit with its dates
    short = lambda d: date.fromisoformat(d).strftime("%b %d").upper()
    for i, (a, b, amount) in enumerate(paths):
        if small:
            continue
        x, y = (50, 106 + i * 19) if i < 2 else (width - 50, 106 + (i - 2) * 19)
        words = f"ORBIT {i + 1}  {short(a)}–{short(b)}"
        picture.text(x, y, words, 11.5, "mono", "#9d9d9d", "start" if i < 2 else "end")
    picture.save(f"contribution-orbit{'-mobile' if small else ''}.svg")


def main():
    github = load("github.json")
    for small in (False, True):
        draw(small, github)


if __name__ == "__main__":
    main()
