"""Paints the four planets from scratch and bakes them into small files.

Every texture is generated here with noise, so there is nothing to license.
Only the coastlines are real data (tools/land.png, drawn from Natural Earth,
public domain).

You only need this if you want to change how the planets look. The daily
workflow uses the finished files and never runs it.

Usage: pip install -r requirements.txt && python tools/bake_planets.py [earth mars saturn neptune]
Writes: assets/planets/<name>.webp (animation), docs/textures/<name>.webp (flat maps)
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1536, 768          # texture size
SIZE = 208                # planet picture size in the animation
FPS = 8
LIGHT = np.array([-0.52, 0.42, 0.74])


# ---------------------------------------------------------------- noise
def noise3(x, y, z, seed):
    """Smooth value noise on a 3D lattice."""
    table = np.random.default_rng(seed).random(4096, dtype=np.float32)
    xi, yi, zi = (np.floor(v).astype(np.int64) for v in (x, y, z))
    fx, fy, fz = x - xi, y - yi, z - zi
    fx, fy, fz = (f * f * f * (f * (f * 6 - 15) + 10) for f in (fx, fy, fz))

    def at(a, b, c):
        h = (xi + a) * 73856093 ^ (yi + b) * 19349663 ^ (zi + c) * 83492791
        return table[(h ^ (h >> 13)) & 4095]

    def mix(a, b, t):
        return a + (b - a) * t

    return mix(mix(mix(at(0, 0, 0), at(1, 0, 0), fx), mix(at(0, 1, 0), at(1, 1, 0), fx), fy),
               mix(mix(at(0, 0, 1), at(1, 0, 1), fx), mix(at(0, 1, 1), at(1, 1, 1), fx), fy), fz)


def fbm(p, scale, octaves, seed, gain=0.5):
    total, amp, norm = 0, 1.0, 0.0
    for i in range(octaves):
        s = scale * 2 ** i
        total = total + amp * noise3(p[0] * s + 31.7 * i + 50, p[1] * s + 17.3 * i + 50, p[2] * s + 9.1 * i + 50, seed + i)
        norm += amp
        amp *= gain
    return total / norm


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def blend(base, color, mask):
    return base + (np.asarray(color, np.float32) - base) * mask[..., None]


LON, LAT = np.meshgrid((np.arange(W) + 0.5) / W * 360 - 180, 90 - (np.arange(H) + 0.5) / H * 180)
RLON, RLAT = np.radians(LON), np.radians(LAT)
SPHERE = (np.cos(RLAT) * np.cos(RLON), np.cos(RLAT) * np.sin(RLON), np.sin(RLAT))


def turns(k):
    """Sphere coordinates that repeat k times around the planet, so the loop can be k times shorter."""
    a = RLON * k
    return np.cos(RLAT) * np.cos(a), np.cos(RLAT) * np.sin(a), np.sin(RLAT) * 1.0


def spot(lon, lat, rx, ry, wobble=0.0):
    dx = (LON - lon + 180) % 360 - 180
    return np.exp(-((dx * np.cos(np.radians(lat)) / rx) ** 2 + ((LAT - lat) / ry) ** 2) * (1 + wobble))


def ramp(t, stops):
    xs = [s[0] for s in stops]
    return np.stack([np.interp(t, xs, [s[1][c] for s in stops]) for c in range(3)], -1).astype(np.float32)


def relief(height, strength):
    """Light from the west on a height map, painted into the texture."""
    dx = (np.roll(height, -1, 1) - np.roll(height, 1, 1)) * W / 200
    dy = np.gradient(height, axis=0) * W / 100
    return np.clip(1 + strength * (dx * 0.8 + dy * 0.6), 0.45, 1.6)


# ---------------------------------------------------------------- textures (linear-ish 0..1 RGB)
def earth():
    land = np.asarray(Image.open(os.path.join(ROOT, "tools", "land.png")).resize((W, H), Image.LANCZOS), np.float32) / 255
    n = fbm(SPHERE, 5, 6, 11)
    fine = fbm(SPHERE, 22, 5, 23)
    desert = np.zeros_like(n)
    for lon, lat, rx, ry, s in ((5, 23, 30, 8, 1.3), (28, 23, 14, 8, 1.2), (46, 23, 11, 8, 1.2), (60, 30, 12, 6, .9), (62, 41, 14, 5, .7),
                                (85, 39, 12, 4, .9), (104, 42, 12, 5, .8), (133, -25, 15, 8, 1.25), (-112, 33, 9, 7, .8), (-104, 26, 6, 5, .6),
                                (20, -24, 7, 7, .8), (-69, -24, 3, 9, .9), (-68, -43, 4, 8, .6), (46, 7, 6, 5, .6), (71, 27, 5, 4, .7)):
        desert = np.maximum(desert, s * spot(lon, lat, rx, ry))
    lush = np.zeros_like(n)
    for lon, lat, rx, ry, s in ((-62, -5, 15, 9, 1.2), (20, 0, 13, 6, 1.1), (110, 2, 22, 9, 1.1), (100, 20, 10, 8, .7), (-80, 35, 10, 8, .6), (-85, 13, 8, 5, .8)):
        lush = np.maximum(lush, s * spot(lon, lat, rx, ry))
    mountain = np.zeros_like(n)
    for points, width in ((((-150, 62), (-125, 52), (-115, 44), (-107, 36), (-104, 24), (-98, 18)), 4.5),
                          (((-77, 5), (-79, -8), (-70, -18), (-69, -30), (-71, -42), (-73, -50)), 2.6),
                          (((72, 36), (80, 32), (90, 29), (98, 29)), 4), (((6, 45), (12, 47)), 2), (((45, 41), (52, 36), (60, 33)), 2.5), (((38, 8), (36, -3), (30, -10)), 2.5)):
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            for t in np.linspace(0, 1, 7):
                mountain = np.maximum(mountain, spot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width, width))
    boreal = smooth(42, 56, LAT + 14 * (n - .5)) * (1 - smooth(64, 74, LAT + 18 * (n - .5)))
    wobble = (n - .5) * 1.5
    ground = np.full((H, W, 3), (.27, .33, .13), np.float32)
    ground = blend(ground, (.34, .36, .17), smooth(.45, .62, fine))
    ground = blend(ground, (.07, .21, .06), smooth(.25, .75, lush + wobble))
    ground = blend(ground, (.13, .22, .10), np.clip(boreal * .85, 0, 1))
    ground = blend(ground, (.72, .56, .34), smooth(.3, .8, desert + wobble * .8))
    ground = blend(ground, (.56, .38, .22), smooth(.5, .75, desert * fine * 1.3))
    ridges = 1 - np.abs(fbm(SPHERE, 16, 5, 77) * 2 - 1)
    ground = blend(ground, (.42, .33, .23), np.clip(mountain * 1.1 * smooth(.55, .95, ridges + .1), 0, 1))
    ground *= relief(fine * (.35 + mountain), .9)[..., None]
    snow = np.maximum(smooth(66, 76, LAT + 16 * (n - .5)), smooth(.62, .9, mountain * ridges))
    snow = np.maximum(snow, smooth(58, 62, -LAT))
    snow = np.maximum(snow, 1.2 * spot(-42, 73, 14, 11))
    ground = blend(ground, (.90, .93, .96), np.clip(snow, 0, 1))
    from PIL import ImageFilter
    shelf = np.asarray(Image.fromarray((land * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), np.float32) / 255
    sea = ramp(np.clip(shelf * 1.3 + (n - .5) * .25, 0, 1), ((0, (.010, .045, .135)), (.35, (.020, .095, .225)), (.9, (.07, .27, .36))))
    sea = blend(sea, (.85, .9, .95), np.clip(smooth(72, 82, LAT + 14 * (n - .5)) + smooth(66, 72, -LAT), 0, 1))
    color = sea + (ground - sea) * smooth(.35, .65, land)[..., None]
    # clouds: bent noise, thick at the equator and in the storm tracks
    bend = [fbm(SPHERE, 2.6, 4, s) - .5 for s in (301, 302, 303)]
    warped = [c + 1.15 * b for c, b in zip(SPHERE, bend)]
    warped[2] = warped[2] * 2.1
    cloud = fbm(warped, 3.4, 7, 401, .56)
    belts = .10 * np.exp(-((LAT - 6) / 8) ** 2) + .13 * np.exp(-((np.abs(LAT) - 52) / 15) ** 2) - .09 * np.exp(-((np.abs(LAT) - 23) / 9) ** 2)
    cloud = smooth(.52, .74, cloud + belts) ** 1.1
    shadow = np.roll(np.roll(cloud, 3, 1), 2, 0)
    color *= (1 - .38 * shadow * (1 - cloud))[..., None]
    return np.clip(blend(color, (.95, .97, 1.0), cloud * .93), 0, 1)


def mars():
    n, fine = fbm(SPHERE, 2.2, 7, 51, .58), fbm(SPHERE, 18, 6, 62, .6)
    color = ramp(np.clip((n - .28) / .44, 0, 1), ((0, (.24, .095, .05)), (.3, (.46, .18, .085)), (.6, (.68, .30, .14)), (1, (.84, .47, .25))))
    dark = np.zeros_like(n)
    for lon, lat, rx, ry, s in ((70, 10, 9, 17, 1.2), (20, -8, 26, 6, .9), (-30, 42, 20, 9, 1), (-85, -28, 20, 7, .9), (-20, -25, 18, 9, .8),
                                (110, -22, 28, 7, .9), (-150, -33, 30, 7, .85), (165, -25, 22, 7, .8), (150, 32, 18, 7, .5)):
        dark = np.maximum(dark, s * spot(lon, lat, rx, ry))
    color = blend(color, (.17, .075, .05), .74 * smooth(.25, 1.0, dark + (n - .5) * 2.2 + (fine - .5) * 1.1))
    height = fine * .5 + n * .9
    rng = np.random.default_rng(8)
    for _ in range(420):
        lon, lat = rng.uniform(-180, 180), np.degrees(np.arcsin(rng.uniform(-.95, .8)))
        r = min(1.0 + rng.pareto(1.9) * .9, 9)
        pad = int(r * 2 / 360 * W / max(.25, np.cos(np.radians(lat)))) + 2
        cx, cy = int((lon + 180) / 360 * W), int((90 - lat) / 180 * H)
        ys = np.arange(max(0, cy - int(r * 2 / 180 * H) - 2), min(H, cy + int(r * 2 / 180 * H) + 3))
        xs = np.arange(cx - pad, cx + pad + 1) % W
        patch = np.ix_(ys, xs)
        dx = ((LON[patch] - lon + 180) % 360 - 180) * np.cos(np.radians(lat))
        d = np.hypot(dx, LAT[patch] - lat) / r
        depth = min(.10 + r * .035, .34)
        height[patch] += np.where(d < 1, (d ** 2 - 1) * depth, 0) + depth * .55 * np.exp(-((d - 1.02) / .17) ** 2)
    canyon = np.zeros_like(n)
    points = ((-96, -7), (-84, -8), (-74, -10), (-62, -13), (-50, -13), (-40, -9), (-32, -2))
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        for t in np.linspace(0, 1, 9):
            canyon = np.maximum(canyon, spot(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, 1.9, 1.5 + 1.1 * np.sin(np.pi * np.clip((x0 + 96) / 64, 0, 1))))
    canyon = smooth(.25, .7, canyon + (fine - .5) * .9)
    height -= canyon * .5
    for lon, lat, r in ((-134, 18, 7), (-113, 1, 4), (-104, 11, 4), (-121, -9, 4), (147, 25, 4)):
        d = np.hypot(((LON - lon + 180) % 360 - 180) * np.cos(np.radians(lat)), LAT - lat) / r
        height += .55 * np.exp(-(d * 1.1) ** 2) - .32 * np.exp(-(d / .2) ** 2)
        color = blend(color, (.80, .46, .27), .5 * np.exp(-(d * .9) ** 2))
    color = blend(color, (.12, .045, .03), canyon * .75)
    color *= relief(height, 1.25)[..., None]
    caps = np.maximum(smooth(76, 81, LAT + 9 * (fine - .5)), smooth(79, 84, -LAT + 9 * (fine - .5)))
    return np.clip(blend(color, (.93, .90, .87), caps), 0, 1)


def saturn():
    p = turns(3)
    wave = (fbm(p, 3, 4, 90) - .5)
    swirl = fbm((p[0] + wave, p[1] + wave, p[2] * 7 + wave * .7), 2.4, 5, 91)
    lat = LAT + wave * 5 + (swirl - .5) * 5.5
    stops = ((-90, (.34, .24, .15)), (-72, (.52, .38, .23)), (-60, (.68, .52, .32)), (-50, (.55, .38, .21)), (-43, (.78, .62, .40)), (-33, (.62, .42, .23)),
             (-27, (.86, .72, .50)), (-18, (.72, .50, .28)), (-13, (.50, .29, .13)), (-8, (.84, .68, .45)), (0, (.94, .84, .64)), (7, (.88, .71, .46)),
             (12, (.55, .32, .15)), (18, (.70, .46, .24)), (24, (.90, .76, .53)), (33, (.66, .45, .25)), (39, (.82, .66, .43)), (50, (.58, .41, .24)),
             (62, (.70, .54, .34)), (75, (.47, .34, .21)), (90, (.30, .22, .15)))
    color = ramp(lat, stops)
    streak = fbm((p[0] * .8, p[1] * .8, p[2] * 22), 3, 5, 92)
    return np.clip((color * (.72 + .56 * streak)[..., None]) ** 1.25, 0, 1)


def neptune():
    p = turns(2)
    wave = fbm(p, 2, 5, 120) - .5
    swirl = fbm((p[0] + wave * 1.3, p[1] + wave * 1.3, p[2] * 5 + wave), 2.2, 6, 121)
    color = ramp(LAT + wave * 16 + (swirl - .5) * 26, ((-90, (.03, .08, .30)), (-60, (.05, .15, .52)), (-42, (.09, .27, .74)), (-28, (.06, .18, .60)), (-12, (.10, .30, .80)),
                                                      (4, (.13, .38, .88)), (18, (.08, .23, .70)), (34, (.12, .33, .82)), (55, (.05, .16, .55)), (90, (.03, .09, .34))))
    color *= (.70 + .6 * swirl)[..., None]
    for lon in (-60, 120):
        dx = ((LON - lon + 180) % 360 - 180) * .9
        d = np.hypot(dx / 15, (LAT + 12 + wave * 4) / 7)
        color = blend(color, (.02, .06, .30), .85 * np.exp(-(d ** 4)))
        color = blend(color, (.72, .86, 1), .85 * np.exp(-((d - 1.25) / .13) ** 2) * smooth(.35, .6, swirl + .12) * smooth(3, -9, LAT + 12))
    wisps = fbm((p[0] * 1.2 + wave * 2, p[1] * 1.2 + wave * 2, p[2] * 11), 2, 5, 125, .42)
    return np.clip(blend(color, (.80, .91, 1), .55 * smooth(.66, .84, wisps + .05 * np.sin(RLAT * 9))), 0, 1)


# ---------------------------------------------------------------- sphere
def sample(texture, lon, lat):
    u, v = (lon / 360 + .5) % 1 * W - .5, np.clip((90 - lat) / 180 * H - .5, 0, H - 1.001)
    x0, y0 = np.floor(u).astype(int), v.astype(int)
    fx, fy = (u - x0)[..., None], (v - y0)[..., None]
    a, b = x0 % W, (x0 + 1) % W
    return (texture[y0, a] * (1 - fx) + texture[y0, b] * fx) * (1 - fy) + (texture[y0 + 1, a] * (1 - fx) + texture[y0 + 1, b] * fx) * fy


PLANETS = {  # texture, axis tilt to the side, tilt to the viewer, first longitude, seconds per turn, repeats, fill light, rim colour
    "earth": (earth, 23, 14, -95, 36, 1, .035, (.25, .52, 1.0)),
    "mars": (mars, 20, 8, -75, 36, 1, .035, (.75, .36, .18)),
    "saturn": (saturn, 18, 16, 0, 27, 3, .05, (.45, .32, .18)),
    "neptune": (neptune, 24, 8, -40, 32, 2, .05, (.25, .48, 1.0)),
}


def frames(name, texture):
    _, tilt, pitch, start, seconds, repeats, fill, rim = PLANETS[name]
    ss = 2
    size = SIZE * ss
    # the disc is a touch larger than the clip circle in the SVG, so its edge is never visible
    x, y = np.meshgrid((np.arange(size) + .5) / size * 2 - 1, 1 - (np.arange(size) + .5) / size * 2)
    r = np.hypot(x, y)
    k = np.where(r > .995, .995 / np.maximum(r, 1e-6), 1)
    x, y = x * k, y * k
    z = np.sqrt(1 - x * x - y * y)
    light = LIGHT / np.linalg.norm(LIGHT)
    lit = x * light[0] + y * light[1] + z * light[2]
    day = smooth(-.10, .95, lit) * 1.3 + fill
    edge = (1 - z) ** 3
    t, q = np.radians(tilt), np.radians(pitch)
    px, py = x * np.cos(t) + y * np.sin(t), -x * np.sin(t) + y * np.cos(t)
    py, pz = py * np.cos(q) + z * np.sin(q), -py * np.sin(q) + z * np.cos(q)
    lat, lon = np.degrees(np.arcsin(np.clip(py, -1, 1))), np.degrees(np.arctan2(px, pz))
    count = seconds * FPS // repeats
    halfway = np.array([0, 0, 1]) + light
    halfway = halfway / np.linalg.norm(halfway)
    glint = np.clip(x * halfway[0] + y * halfway[1] + z * halfway[2], 0, 1) ** 60
    for i in range(count):
        c = sample(texture, lon + start - i * 360 / repeats / count, lat)
        if name == "earth":
            water = np.clip((c[..., 2] - c[..., 0]) * 5, 0, 1)
            c = c + (water * glint * .28)[..., None]
        c = c * day[..., None] * (1 - .35 * edge)[..., None]
        c = c + np.array(rim) * (edge * smooth(-.25, .7, lit) * (1.15 if name in ("earth", "neptune") else .35))[..., None]
        c = np.clip(c, 0, 1) ** (1 / 1.45) * (r < 1.03)[..., None]
        c = c.reshape(SIZE, ss, SIZE, ss, 3).mean((1, 3))
        yield Image.fromarray((c * 255 + .5).astype(np.uint8))


def main():
    for folder in ("assets/planets", "docs/textures"):
        os.makedirs(os.path.join(ROOT, folder), exist_ok=True)
    for name in sys.argv[1:] or PLANETS:
        texture = PLANETS[name][0]().astype(np.float32)
        flat = Image.fromarray((np.clip(texture, 0, 1) ** (1 / 1.25) * 255).astype(np.uint8)).resize((1024, 512), Image.LANCZOS)
        flat.save(os.path.join(ROOT, "docs/textures", name + ".webp"), quality=80, method=6)
        pictures = list(frames(name, texture))
        path = os.path.join(ROOT, "assets/planets", name + ".webp")
        pictures[0].save(path, save_all=True, append_images=pictures[1:], duration=1000 // FPS, loop=0, quality=40, method=4)
        small = [p.resize((112, 112), Image.LANCZOS) for p in pictures[::2]]
        small[0].save(path.replace(".webp", "-small.webp"), save_all=True, append_images=small[1:], duration=2000 // FPS, loop=0, quality=42, method=4)
        print(name, len(pictures), "frames", os.path.getsize(path) // 1024, "KB, small", os.path.getsize(path.replace(".webp", "-small.webp")) // 1024, "KB")


if __name__ == "__main__":
    main()
