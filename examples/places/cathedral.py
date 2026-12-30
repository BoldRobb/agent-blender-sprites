"""A ruined nave at night: pointed arches with the town of spires behind them, a rose window that still glows, knights of stone on their knees.

blender -b -P examples/places/cathedral.py -- build/cathedral

Layers from back to front: far, mid, near, fire (six drawings, belongs to near and mid), then the creatures, then front.
Lights, in pixels from the upper left corner of 1280 x 540:
    braziers      (124, 340) and (1156, 340)   orange, 190, flicker
    candles       (74, 432), (246, 446), (396, 456), (852, 452), (1210, 430)   amber, 60, flicker
    chandeliers   (314, 170) and (946, 120)   amber, 90, flicker weakly
    rose window   (640, 146)   violet blue, 230, steady
    moon          (1176, 56)   pale blue, 240, steady
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "skills/blender-sprites/scripts"))

from creature import Creature, run  # noqa: E402

RAMPS = {
    "haze": ["#33426c", "#3b4c78", "#465985", "#566b97"],
    "stone_far": ["#1f2a4e", "#27345a", "#313f69", "#40507c"],
    "moon": ["#7f97bd", "#a9c0da", "#cfe0ec", "#e6f0f4"],
    "moon_sea": ["#8ba3c6", "#9ab2d0", "#a9c0da", "#cfe0ec"],
    "mist": ["#26345c", "#2f3f6a", "#3b4e7c", "#4b6190"],
    "window_far": ["#46608f", "#6283b0", "#8babd0", "#b4cfe6"],
    "stone_deep": ["#090a18", "#0e1023", "#14172e", "#1b203b", "#252b4a"],
    "stone_mid": ["#0b0c1c", "#14162b", "#1e223d", "#2b3152", "#3f486b", "#5f6b8c"],
    "stone_mid_dusk": ["#0f0c1c", "#1b162c", "#2c223a", "#40304a", "#5a465c", "#7d6672"],
    "stone_mid_rose": ["#100d26", "#1c1840", "#2c2658", "#423a78", "#6258a0", "#8c82c4"],
    "trim": ["#0c0e20", "#181d3a", "#273052", "#3d4a72", "#5e7095", "#8b9fbe"],
    "trim_dusk": ["#120e20", "#231c34", "#3b2e48", "#584458", "#7c6470", "#a48c8c"],
    "stone_mid_warm": ["#120d1c", "#231828", "#392534", "#56383f", "#7d5548", "#a97b58"],
    "statue": ["#10132a", "#1d2340", "#313a5c", "#4b577a", "#6d7c99", "#98a8b8"],
    "stone": ["#0c0b18", "#19182c", "#2a2a44", "#40415f", "#5e607c", "#878a9c"],
    "stone_dusk": ["#110d18", "#211a2a", "#382b3c", "#54404c", "#775e60", "#9c8478"],
    "stone_warm": ["#170f1b", "#2f1c26", "#523230", "#7d4e3b", "#ad7a4c", "#d8ac6c"],
    "stone_rose": ["#120e2a", "#221c48", "#383068", "#554a8c", "#7c70ac", "#a89ec8"],
    "iron": ["#07070f", "#11111d", "#1e1f2f", "#343648", "#5c5f70"],
    "gold": ["#23131a", "#54301f", "#8c5a28", "#c48e3c", "#efc868"],
    "banner": ["#1a0a1c", "#33102a", "#561832", "#7f2438", "#a83c40"],
    "ivy": ["#0a1622", "#10262c", "#1a3c36", "#2c5a40", "#4c7c4a"],
    "wax": ["#5c3a34", "#94684a", "#c8a06c", "#ecd6a0"],
    "coal": ["#5a1414", "#b4321a", "#f07828", "#ffd070"],
    "flame": ["#a02c18", "#e8641e", "#ffa234", "#ffd866"],
    "flame_core": ["#ffb03c", "#ffd860", "#fff2b4", "#fffef0"],
    "glass_blue": ["#152462", "#2546a0", "#3f7ad0", "#86c2f0"],
    "glass_violet": ["#2c1a62", "#4c2c92", "#7a4cbc", "#b48ce0"],
    "glass_red": ["#4a1038", "#86204c", "#c23c56", "#f08c78"],
    "glass_gold": ["#6a3420", "#b06a2a", "#e4a84a", "#ffe49c"],
    "front": ["#04040b", "#080914", "#0f111f", "#191d30", "#2a3048"],
}
LAYERS = ("far", "mid", "near", "front")
FIRE = tuple(f"fire_{i}" for i in range(6))
COLUMNS = (-316, -214, -112, 112, 214, 316)
BRAZIERS = (-258, 258)
CHANDELIERS = ((-163, 147, 23), (153, 172, 19))
SPRING, HALF, ROUND = 118, 39, 80      # the arches between two columns: where they begin, half their width, the radius of their curves
ROSE = (0, 166, 57)
# Facing the camera means this much light; a face leant back or forth gets more or less.
FRONT = math.radians(32.9)


def lean(light):
    return math.asin(max(-0.12, min(0.9, light)) / 0.945) - FRONT


def inset(line, d):
    """A convex outline, smaller by `d` on each side."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(line, line[1:] + line[:1]))
    out = []
    for i, p in enumerate(line):
        sides = []
        for a, b in ((line[i - 1], p), (p, line[(i + 1) % len(line)])):
            long = math.dist(a, b) or 1.0
            sides.append((-(b[1] - a[1]) / long * math.copysign(1, area), (b[0] - a[0]) / long * math.copysign(1, area)))
        (ax, az), (bx, bz) = sides
        k = d / max(0.35, 1 + ax * bx + az * bz)
        out.append((p[0] + (ax + bx) * k, p[1] + (az + bz) * k))
    return out


def cathedral():
    c = Creature("cathedral", (640, 270), RAMPS, ground=31, center_x=0)
    c.glowing = ("coal", "flame", "flame_core", "glass_blue", "glass_violet", "glass_red", "glass_gold", "window_far", "moon", "moon_sea")
    c.wear = 0.15
    c.textures = {"stone": ("hammered", 4.5, 0.10), "stone_dusk": ("hammered", 4.5, 0.10), "stone_warm": ("hammered", 4.5, 0.10), "statue": ("cracks", 10.0, 0.16),
                  "iron": ("scratches", 1.0, 0.35), "banner": ("grain", 2.2, 0.16), "ivy": ("hammered", 2.4, 0.35), "front": ("hammered", 5.0, 0.2)}
    # What is hidden shrinks to a point at the head of its bone: that point lies below the picture.
    bones = {"place": (None, (0, 0, 0), (0, 0, 10))}
    for layer in (*LAYERS, *FIRE):
        bones[layer] = ("place", (0, 0, -300), (0, 0, -290))
    c.skeleton(bones)
    c.rig.rotation_euler.z = 0      # a place is seen straight from the front
    c.hidden = (*LAYERS, *FIRE)
    luck = random.Random(12)

    # ---- tools ----
    def facets(bone, shapes, material, group, bevel=0.55, weight=1.0):
        """Many cut stones as one piece. `shapes`: (outline of (x, z), y, light) of each; its face leans until it gets that light."""
        vertices, faces = [], []
        for line, y, light in shapes:
            zs, xs = [p[1] for p in line], [p[0] for p in line]
            middle, slope = (min(zs) + max(zs)) / 2, math.tan(lean(light))
            d, first, n = min(bevel, 0.22 * min(max(zs) - min(zs), max(xs) - min(xs))), len(vertices), len(line)
            vertices += [(x, y + d + (z - middle) * slope, z) for x, z in line]
            vertices += [(x, y + (z - middle) * slope, z) for x, z in inset(line, d)]
            faces.append([first + n + k for k in range(n)])
            faces += [[first + k, first + (k + 1) % n, first + n + (k + 1) % n, first + n + k] for k in range(n)]
        if shapes:
            c.mesh(vertices, faces, [{bone: 1.0}] * len(vertices), material, group, weight=weight)

    def box(x0, z0, x1, z1):
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]

    def lathe(bone, x, y, profile, material, group, sides=12, smooth=True, weight=1.0):
        """Something turned: `profile` is (z, radius) from the foot up."""
        c.sweep(bone, [(x, y, z) for z, _ in profile], [r for _, r in profile], material, group, sides=sides, smooth=smooth, weight=weight)

    def warmth(x, z, reach=74):
        return max(0.0, 1 - min(math.hypot((x - b) * 0.9, z - 74) for b in BRAZIERS) / reach)

    def masonry(bone, stones, y, light, materials, group, rough=0.10, bevel=0.55, warm=True):
        """Stones that take the light of the place where they lie. `materials`: far from the fires, half way, next to them."""
        kinds = [[] for _ in materials]
        for line in stones:
            x, z = sum(p[0] for p in line) / len(line), sum(p[1] for p in line) / len(line)
            w = warmth(x, z) if warm else 0.0
            one = (line, y + luck.uniform(-0.6, 0.6), light(x, z) + 0.26 * w + luck.gauss(0, rough))
            kinds[near_fire(w)].append(one)
        for material, shapes in zip(materials, kinds):
            facets(bone, shapes, material, group, bevel)

    def near_fire(w):
        w += luck.uniform(-0.10, 0.10)
        return 2 if w > 0.44 else 1 if w > 0.18 else 0

    def crack(bone, x, y, z, long, degrees, seed, r=0.62):
        """A dark line that wanders and forks."""
        own, a = random.Random(seed), degrees
        line = [(x, y, z)]
        for _ in range(max(3, int(long / 3.4))):
            a = degrees + own.uniform(-52, 52)
            line.append((line[-1][0] + 3.4 * math.cos(math.radians(a)), y, line[-1][2] + 3.4 * math.sin(math.radians(a))))
        n = len(line)
        c.sweep(bone, line, [r * (1 - 0.75 * k / n) for k in range(n)], "stone_deep", "crack", sides=4, weight=1.9)
        if long > 14:
            crack(bone, *line[n // 3], long * 0.42, degrees + own.choice((-55, 55)), seed + 100, r * 0.8)

    def courses(x0, x1, z0, z1, high, long, holes=(), top=None):
        """Rows of stones. `holes`: functions from a height to (left, right) or None. `top`: how high the ruin still stands at x."""
        out, z = [], z0
        while z < z1 - 0.5:
            up = min(z1, z + high * luck.uniform(0.85, 1.2))
            up = z1 if z1 - up < high * 0.4 else up
            free, start = [], (x0, x0)
            for low, above in sorted(((a, b) for a, b in ((h(z), h(up)) for h in holes) if a or b), key=lambda pair: pair[0] or pair[1]):
                low = low or (sum(above) / 2,) * 2
                above = above or (sum(low) / 2,) * 2
                free.append((start, (low[0], above[0])))
                start = (low[1], above[1])
            for (l0, l1), (r0, r1) in (*free, (start, (x1, x1))):
                wide = max(l0, l1), min(r0, r1)
                joints, x = [], wide[0] + long * luck.uniform(0.3, 1.0)
                while x < wide[1] - long * 0.35:
                    joints.append(x)
                    x += long * luck.uniform(0.7, 1.35)
                ends = [(l0, l1), *((j, j) for j in joints), (r0, r1)]
                for (a, b), (d, e) in zip(ends, ends[1:]):
                    if d - a > 0.4 and e - b > 0.4 and (top is None or (z + up) / 2 < top((a + d) / 2)):
                        out.append([(a, z), (d, z), (e, up), (b, up)])
            z = up
        return out

    def rib(cx, side, t, off=0.0, a=HALF, r=ROUND, z0=SPRING):
        """A point on a pointed arch, from its foot (t = 0) to its tip (1). `off`: how far outside of the opening."""
        phi = t * math.acos((r - a) / (r + off))
        return cx + side * (a - r + (r + off) * math.cos(phi)), z0 + (r + off) * math.sin(phi)

    def opening(cx, a=HALF, r=ROUND, z0=SPRING, off=0.0, low=-99):
        def at(z):
            if z < low:
                return None
            rise = max(0.0, z - z0)
            half = a - r + math.sqrt(max(0.0, (r + off) ** 2 - rise ** 2)) if rise < r + off else 0
            return (cx - half, cx + half) if half > 0.5 else None
        return at

    def voussoirs(cx, count, wide, off=0.0, sides=(-1, 1), until=(1.0, 1.0), **arch):
        out = []
        for side, end in zip(sides, until):
            for k in range(count):
                if (k + 0.5) / count < end:
                    out.append([rib(cx, side, k / count, off, **arch), rib(cx, side, k / count, off + wide, **arch), rib(cx, side, (k + 1) / count, off + wide, **arch), rib(cx, side, (k + 1) / count, off, **arch)])
        return out

    def moulding(bone, cx, y, off, thick, material, group, sides=(-1, 1), until=(1.0, 1.0), weight=1.3, **arch):
        for side, end in zip(sides, until):
            line = [rib(cx, side, end * k / 14, off, **arch) for k in range(15)]
            c.sweep(bone, [(x, y, z) for x, z in line], [thick] * 15, material, group, sides=6, weight=weight)

    def round_line(cx, cz, r, y, n=30, start=0, end=360):
        return [(cx + r * math.cos(a), y, cz + r * math.sin(a)) for a in (math.radians(start + (end - start) * k / n) for k in range(n + (end - start < 360)))]

    # ---- far: the moon, the town of spires in the haze, and before it the outer wall with its row of windows ----
    def spire(x, z, wide, high, y, material, group):
        """A tower with buttresses, a pointed roof with crockets, a cross."""
        body = [(box(x - wide, -14, x + wide, z), y, 0.5)]
        body += [(box(x + s * wide * 0.92 - wide * 0.16, -14, x + s * wide * 0.92 + wide * 0.16, z + wide * 0.4), y - 1, 0.5) for s in (-1, 1)]
        body += [(box(x - wide * 1.18, z * f - 1.2, x + wide * 1.18, z * f + 1.2), y - 2, 0.7) for f in (0.62, 0.8, 1.0)]
        facets("far", body, material, group)
        c.spike("far", (x, y, z), (x, y, z + high), wide * 0.95, material, group, sides=6)
        for s in (-1, 1):
            c.spike("far", (x + s * wide * 0.92, y - 2, z + wide * 0.3), (x + s * wide * 0.92, y - 2, z + high * 0.36), wide * 0.24, material, group, sides=4)
            for k in range(1, 6):
                px, pz = x + s * wide * 0.8 * (1 - k / 6), z + high * k / 6
                c.ball("far", (px, y - 1, pz), (0.9, 0.9, 1.3), material, group)
        c.block("far", (x, y, z + high + 2.5), (0.9, 0.9, 7), material, group)
        c.block("far", (x, y, z + high + 3), (3.6, 0.9, 0.9), material, group)

    for k, (x, z, wide, high) in enumerate(((-300, 118, 13, 62), (-262, 90, 9, 50), (-196, 150, 15, 78), (-150, 104, 10, 46), (-104, 126, 11, 60), (-46, 108, 12, 52), (12, 142, 15, 80), (66, 104, 10, 48),
                                            (118, 124, 11, 58), (172, 146, 13, 70), (212, 100, 9, 44), (252, 128, 15, 66), (300, 96, 11, 58))):
        spire(x, z, wide, high, 200 + 3 * (k % 2), "haze", f"spire_{k % 2}")
        facets("far", [([(x - wide * 0.3, z * f), (x + wide * 0.3, z * f), (x + wide * 0.3, z * f + 9), (x, z * f + 14), (x - wide * 0.3, z * f + 9)], 194, 0.0 if (k + j) % 3 else 0.7) for j, f in enumerate((0.64, 0.83))], "haze", "spire_slit")
    moon = (268, 211)       # in the gap of the fallen arch
    c.plated("far", (moon[0], 230, moon[1]), (15, 15, 15), "moon", "moon", sides=40, rows=20)
    for dx, dz, r in ((-5, 4, 3.4), (3, -4, 4.2), (6, 5, 2.0), (-7, -5, 2.2), (0, 9, 1.6)):
        c.ball("far", (moon[0] + dx, 214, moon[1] + dz), (r, 1, r * 0.9), "moon_sea", "moon_sea")
    facets("far", [([(-330 + 40 * k, -14), (-282 + 40 * k, -14), (-282 + 40 * k, h), (-291 + 40 * k, h + 17), (-321 + 40 * k, h + 17), (-330 + 40 * k, h)], 212 - k % 2, 0.05 + 0.25 * (k % 2))
                   for k in range(16) for h in (84 + 8 * math.sin(2.1 * k),)], "haze", "roofs")
    # The outer wall: lancets, buttresses between them, pinnacles on top
    lancets = [-312 + 26 * k for k in range(25)]
    facets("far", [(line, 150, 0.36 + 0.1 * math.sin(line[0][0] * 1.7 + line[0][1])) for line in courses(-322, 322, -14, 96, 7, 17, [opening(x, 6, 13, 66, low=22) for x in lancets], lambda x: 92 + 5 * math.sin(x * 0.05) - 20 * (60 < x < 96))], "stone_far", "wall_far", bevel=0.5)
    for k, x in enumerate(lancets):
        moulding("far", x, 148, 0.6, 1.0, "stone_far", "lancet_far", a=6, r=13, z0=66)
        c.sweep("far", [(x, 151, 22), (x, 151, 76)], [0.6, 0.6], "stone_far", "lancet_far", sides=4)
        if k % 2 == 0:
            facets("far", [(box(x + 10, -14, x + 16, 88), 145, 0.7), (box(x + 9, 88, x + 17, 91), 143, 0.8)], "stone_far", "buttress_far")
            c.spike("far", (x + 13, 145, 91), (x + 13, 145, 112), 3.6, "stone_far", "buttress_far", sides=4)
        for j in range(8):     # leaded panes, some of them out
            for s in (0, 1):
                if luck.random() < 0.80:
                    low = 23 + 6 * j
                    facets("far", [(box(x - 6 + 6 * s, low, x + 6 * s, low + 6), 154, luck.choice((0.0, 0.0, 0.3, 0.3, 0.5)) + 0.25 * (j / 8))], "window_far", f"pane_{(j + s) % 2}", bevel=0.35)

    own = random.Random(3)      # mist that lies in the yard behind the arches
    for k in range(70):
        x, r = -330 + 9.6 * k + own.uniform(-6, 6), own.uniform(9, 20)
        c.ball("far", (x, 120 + 6 * (k % 3), 6 + own.uniform(-6, 11) + 6 * math.sin(x * 0.03)), (r * 1.9, 4, r * 0.62), "mist", f"mist_{k % 3}", weight=1.1)

    # ---- mid: the wall of the nave, its columns and arches ----
    bays = [(a + b) / 2 for a, b in zip(COLUMNS, COLUMNS[1:]) if b - a < 120]
    rose_x, rose_z, rose_r = ROSE
    ruin = lambda x: 260 if x < 214 else 246 - (x - 214) * 1.05 + 7 * math.sin(x * 0.7) if x < 290 else 128 + 6 * math.sin(x)
    round_hole = lambda z: (rose_x - math.sqrt((rose_r + 4) ** 2 - (z - rose_z) ** 2), rose_x + math.sqrt((rose_r + 4) ** 2 - (z - rose_z) ** 2)) if abs(z - rose_z) < rose_r + 3.8 else None

    def light_mid(x, z):
        glow = 0.24 * max(0.0, 1 - abs(math.hypot(x - rose_x, z - rose_z) - rose_r) / 40)
        return 0.20 + glow + 0.10 * (z > 195) - 0.10 * (abs(x) < 105 and z < 96)

    stones, trims = ("stone_mid", "stone_mid_dusk", "stone_mid_warm"), ("trim", "trim_dusk", "stone_mid_warm")
    wall = courses(-322, 322, -14, 200, 8.5, 19, [opening(x, off=4) for x in bays] + [round_hole], ruin)
    lit = [math.hypot(sum(p[0] for p in w) / 4 - rose_x, sum(p[1] for p in w) / 4 - rose_z) < luck.choice((74, 86, 98, 116)) for w in wall]
    masonry("mid", [w for w, near in zip(wall, lit) if not near], 40, light_mid, stones, "wall")
    masonry("mid", [w for w, near in zip(wall, lit) if near], 40, light_mid, ("stone_mid_rose",) * 3, "wall")
    # A gallery of small arches on top of it
    niches = [x for x in range(-308, 226, 17)]
    masonry("mid", courses(-322, 322, 203, 241, 7.5, 13, [opening(x, 5, 9, 218, low=207) for x in niches] + [round_hole], ruin), 38, light_mid, stones, "gallery")
    facets("mid", [(box(x - 6, 206, x + 6, 228), 46, 0.0) for x in niches if abs(x) > 62 and ruin(x) > 220], "stone_deep", "gallery_dark")
    for x in niches:
        if abs(x) > 64 and ruin(x) > 226:
            moulding("mid", x, 35, 0.5, 1.0, "trim", "gallery_arch", a=5, r=9, z0=218)
    masonry("mid", [box(x, 199, x + 15, 204) for x in range(-322, 322, 15) if ruin(x + 7) > 205 and abs(x + 7) > 50], 32, lambda x, z: 0.52, trims, "cornice")

    # Under the rose: a calm wall with blind arches
    masonry("mid", [box(x, 94, x + 17, 101) for x in range(-102, 100, 17)], 30, lambda x, z: 0.42, trims, "ledge")
    blind = [-78 + 26 * k for k in range(7)]
    facets("mid", [([(x - 9.5, 12), (x + 9.5, 12), *[rib(x, 1, t, 0, a=9.5, r=16, z0=60) for t in (0, 0.35, 0.7)], (x, 74), *[rib(x, -1, t, 0, a=9.5, r=16, z0=60) for t in (0.7, 0.35, 0)]], 36, 0.10 + 0.08 * (k % 2)) for k, x in enumerate(blind)], "stone_deep", "blind")
    for k, x in enumerate(blind):
        moulding("mid", x, 33, 1.2, 1.5, "stone_mid", "blind_arch", a=9.5, r=16, z0=60, weight=1.1)
    for x in [b - 13 for b in blind] + [91]:
        lathe("mid", x, 32, [(8, 3.4), (11, 3.4), (12, 2.0), (54, 1.8), (56, 2.2), (60, 3.6), (62, 3.6)], "stone_mid", "blind_shaft", sides=8)

    # The great arch around the rose and the arches of the bays
    great = dict(a=99, r=121, z0=SPRING)
    masonry("mid", voussoirs(0, 17, 9, **great), 26, lambda x, z: 0.42, trims, "great_arch", bevel=0.7)
    moulding("mid", 0, 22, -0.5, 2.2, "trim", "great_roll", **great)
    moulding("mid", 0, 24, 10.5, 1.4, "trim", "great_roll", **great)
    for k, x in enumerate(bays):
        whole = (1.0, 1.0) if k < 3 else (0.62, 0.0)
        masonry("mid", voussoirs(x, 10, 10, off=1, until=whole), 26, lambda x, z: 0.44, trims, f"arch_{k % 2}", bevel=0.7)
        masonry("mid", voussoirs(x, 9, 5, off=-4.5, until=whole), 34, lambda x, z: 0.10, stones, f"arch_in_{k % 2}", bevel=0.5)
        moulding("mid", x, 23, 0.5, 1.7, "trim", "arch_roll", until=whole)
        moulding("mid", x, 23, 12.0, 1.3, "trim", "arch_roll", until=whole)
    # Tracery: whole in the first bay, broken in the next two
    for k, x in enumerate(bays[:3]):
        bars = lambda line, r=1.5: c.sweep("mid", line, [r] * len(line), "trim", f"tracery_{k % 2}", sides=6, weight=1.4)
        small = dict(a=16.5, r=28, z0=SPRING)
        for s in (-1, 1):
            if (k, s) == (1, 1):
                moulding("mid", x + 17.5 * s, 38, 0, 1.5, "trim", f"tracery_{k % 2}", weight=1.4, until=(1.0, 0.55), **small)
            else:
                moulding("mid", x + 17.5 * s, 38, 0, 1.5, "trim", f"tracery_{k % 2}", weight=1.4, **small)
                for f in (-1, 1):
                    moulding("mid", x + 17.5 * s + f * 7.6, 39, 0, 0.9, "trim", f"tracery_{k % 2}", weight=1.4, a=7.4, r=11, z0=SPRING - 6)
        bars(round_line(x, 158, 12.5, 38, 22) + round_line(x, 158, 12.5, 38, 22)[:1])
        for j in range(4 if k != 2 else 3):
            a = math.radians(45 + 90 * j)
            line = round_line(x + 6.2 * math.cos(a), 158 + 6.2 * math.sin(a), 5.0, 39, 10)
            bars(line + line[:1], 0.9)
        bars([(x, 38, SPRING + 2), (x + (0.5 if k else 0), 38, (22, 92, 74)[k])], 1.7)
        if k:
            bars([(x, 38, 20), (x - 0.6, 38, (0, 46, 38)[k])], 1.7)
            c.spike("mid", (x - 0.6, 38, (0, 45, 37)[k]), (x + 0.4, 38, (0, 51, 44)[k]), 1.7, "trim", f"tracery_{k % 2}", sides=5, weight=1.4)
        for s in (-1, 1):
            bars([(x + 35 * s, 38, 14), (x + 35 * s, 38, SPRING)], 1.4)
        if k == 0:
            for s in (-1, 1):
                bars([(x + 17.5 * s, 38, 22), (x + 17.5 * s, 38, SPRING + 6)], 0.9)
    masonry("mid", [box(x + d, 12, x + d + 19, 22) for x in bays for d in (-39, -20, -1, 19)], 30, lambda x, z: 0.42, trims, "sill")
    masonry("mid", courses(-322, 322, -14, 13, 9, 20, [opening(0, 98, 400, 400)]), 33, lambda x, z: 0.18, stones, "foot")

    # Columns: five shafts around a pier, in drums, with leaves on the capital
    for k, x in enumerate(COLUMNS):
        end = 92 if k == 5 else 240
        shafts = ((0, 6, 9.5), (-8.8, 2, 3.4), (8.8, 2, 3.4), (-4.6, -3, 3.0), (4.6, -3, 3.0))
        for j, (dx, y, r) in enumerate(shafts):
            z = 14.0
            while z < min(end, SPRING - 12):
                up = z + (17 if z > 14 else 9 + 5 * (j * 2 % 3))
                up = SPRING - 12 if up > SPRING - 20 else up
                if end < 200 and up > end - 14 * (j % 3):
                    c.plated("mid", (x + dx, y, z), (r * 1.05, r, 3.4), "stone_mid", f"shaft_{j}", tilt=25 * (-1) ** j, sides=6, rows=4)
                    break
                hot = near_fire(warmth(x + dx * 2.6, (z + up) / 2))
                lathe("mid", x + dx, y, [(z, r * 0.97), (z + 0.6, r), (up - 0.6, r), (up, r * 0.97)], stones[hot], f"shaft_{j}", sides=12 if r > 5 else 8)
                z = up
            if end > 200:
                lathe("mid", x + dx * 0.8, y + 4, [(SPRING + 6, r * 0.8), (242, r * 0.8)], "stone_mid", f"shaft_{j}", sides=10)
        for z, r in ((0, 17.5), (6, 15.5)):
            c.block("mid", (x, 4, z - 1), (2 * r, 30, 8), "stone_mid", "plinth", top=0.96)
        lathe("mid", x, 2, [(8, 14.6), (10, 15.0), (11.5, 13.4), (13, 13.0), (14.5, 12.0)], "trim", "base", sides=16)
        lathe("mid", x, 2, [(58, 12.8), (59.4, 13.8), (61, 13.8), (62.4, 12.8)], "trim", "belt", sides=16)
        if end < 200:
            continue
        lathe("mid", x, 2, [(SPRING - 13, 12.4), (SPRING - 11.6, 13.4), (SPRING - 10.4, 12.4), (SPRING - 8, 12.4), (SPRING + 1, 16.0)], "trim", "bell", sides=16)
        for j in range(7):      # leaves
            a = math.radians(200 + 140 * j / 6)
            dx, dy = math.cos(a), math.sin(a)
            c.tuft("mid", (x + 11.5 * dx, 2 + 11.5 * dy, SPRING - 9), (x + 18.5 * dx, 2 + 16 * dy, SPRING + 1.5), 2.6, "trim", f"leaf_{j % 2}", curve=-0.25 if dx > 0 else 0.25, weight=1.25)
        c.block("mid", (x, 2, SPRING + 4), (37, 34, 5), "trim", "abacus", weight=1.1)
        lathe("mid", x, 2, [(196, 9), (200, 13), (205, 13), (206, 10)], "trim", "belt", sides=16)

    # The rose: panes first, the stone that holds them before it
    gone = random.Random(5)
    at = lambda r, degrees: (rose_x + r * math.cos(math.radians(degrees)), rose_z + r * math.sin(math.radians(degrees)))
    colours = ("glass_blue", "glass_violet", "glass_red", "glass_gold")
    panes = {n: [] for n in colours}

    def pane(line, colour, light, chance=0.10):
        x, z = sum(p[0] for p in line) / len(line), sum(p[1] for p in line) / len(line)
        torn = math.hypot(x - 31, z - rose_z - 26) < 13 or math.hypot(x + 22, z - rose_z + 38) < 8
        if not torn and gone.random() > chance:
            panes[colour].append((line, 44, light + 0.17 + gone.uniform(-0.28, 0.28)))

    for k in range(12):
        a, step = 30 * k, 30
        pane([at(2, a), at(9, a), at(9.4, a + step / 2), at(9, a + step), at(2, a + step)], "glass_gold", 0.55, 0.0)
        for j, (r0, r1, colour, light) in enumerate(((11, 17, "glass_red", 0.10), (17, 23.5, "glass_violet", 0.20), (23.5, 30, "glass_blue", 0.45))):
            for s in (0, 1):
                pane([at(r0, a + 15 * s), at(r1, a + 15 * s), at(r1, a + 15 * s + 15), at(r0, a + 15 * s + 15)], colour if (k + s + j) % 5 else "glass_gold", light)
        for j, (r0, r1) in enumerate(((31.5, 38), (38, 44.5))):
            for s in range(3):
                pane([at(r0, a + 10 * s), at(r1, a + 10 * s), at(r1, a + 10 * s + 10), at(r0, a + 10 * s + 10)], ("glass_blue", "glass_violet", "glass_blue")[s] if j else ("glass_red", "glass_blue", "glass_red")[(s + k) % 3], 0.18 + 0.20 * (s == 1))
        for s in range(4):      # two of them behind each round opening
            pane([at(45.5, a + 7.5 * s), at(rose_r, a + 7.5 * s), at(rose_r, a + 7.5 * s + 7.5), at(45.5, a + 7.5 * s + 7.5)], "glass_gold" if s in (1, 2) and k % 2 else "glass_red" if s in (1, 2) else "glass_blue", 0.36 if s in (1, 2) else -0.05)
    for name, shapes in panes.items():
        for part in (0, 1):
            facets("mid", shapes[part::2], name, f"glass_{part}", bevel=0.3, weight=1.0)

    def bar(points, r, closed=False):
        c.sweep("mid", points, [r] * len(points), "stone_mid", "rose_bar", sides=6, weight=1.7, closed=closed)

    for r, thick in ((9.8, 1.4), (30.6, 1.1), (45.0, 1.5)):
        bar(round_line(rose_x, rose_z, r, 38, 48), thick, True)
    for k in range(12):
        a = 30 * k
        bar([(*(q := at(10, a))[:1], 38, q[1]), (*(q := at(45, a))[:1], 38, q[1])], 1.25)
        x, z = at(30.5, a + 15)
        bar(round_line(x, z, 7.4, 38, 12, a - 75, a + 105), 1.0)
        x, z = at(51.0, a + 15)
        bar(round_line(x, z, 5.6, 38, 16), 1.0, True)
        x, z = at(51.0, a)
        bar(round_line(x, z, 5.6, 38, 16), 1.0, True)
    masonry("mid", [[at(rose_r + 0.5, a), at(rose_r + 8, a), at(rose_r + 8, a + 10), at(rose_r + 0.5, a + 10)] for a in range(0, 360, 10)], 30, lambda x, z: 0.48, ("stone_mid_rose",) * 3, "rose_frame", bevel=0.7)
    bar(round_line(rose_x, rose_z, rose_r + 0.6, 27, 48), 1.9, True)
    bar(round_line(rose_x, rose_z, rose_r + 8.4, 27, 48), 1.3, True)

    # Knights of stone, on their knees before what is left of the altar
    def knight(x, y, z, f, k, head):
        p = lambda u, v, w: (x + f * u * k, y + v * k, z + w * k)
        ball = lambda at, radii, group, tilt=0.0, **more: c.plated("mid", p(*at), tuple(r * k for r in radii), "statue", f"knight_{group}", tilt=f * tilt, **more)
        limb = lambda a, b, ra, rb, group, **more: c.limb("mid", p(*a), p(*b), ra * k, rb * k, "statue", f"knight_{group}", **more)
        for j in range(6):      # cloak
            c.tuft("mid", p(-3 - 0.8 * j, 6 - 3.2 * j, 44 - j), p(-13 - 3.0 * j, 7 - 3.6 * j, 0.5), 6.0 * k, "statue", f"knight_cloak{j % 2}", curve=0.16 * f, flat=0.6)
        limb((-5, 5, 19), (-7, 6, 5), 6.0, 4.6, "leg_back")
        limb((-7, 6, 4.5), (-22, 6, 3.6), 4.2, 3.0, "leg_back")
        limb((-4, -5, 19), (13, -6, 22), 6.4, 5.0, "thigh")
        limb((13, -6, 21), (12, -6, 4), 4.4, 3.4, "shin")
        ball((13.6, -7, 22.5), (4.6, 4.6, 4.8), "knee", weight=1.2)
        limb((11, -6, 2.4), (18.5, -6.5, 1.8), 2.8, 2.0, "foot")
        ball((-3, 0, 21), (8.2, 8.6, 6.0), "hips")
        ball((-1, 0, 33), (8.6, 8.8, 11.0), "chest", tilt=-16)
        for j in range(3):
            ball((-1 + 2.2 * j, -5 + j, 19.5 - 1.6 * j), (5.0, 4.6, 5.0), f"tasset_{j % 2}", weight=1.1)
        limb((3, 6, 41), (15, 3, 34), 3.8, 3.2, "arm_back")
        limb((15, 3, 34), (24, -4, 41), 3.0, 2.6, "arm_back")
        limb((1, -9, 41), (11, -11, 32.5), 4.0, 3.6, "arm")
        limb((11, -11, 32.5), (23, -7, 41), 3.4, 2.6, "forearm", weight=1.1)
        ball((0.5, -9, 43), (6.4, 5.4, 5.8), "shoulder", tilt=-14, weight=1.2)
        ball((0.5, -10, 39.4), (5.6, 4.6, 3.6), "shoulder_low", tilt=-18, weight=1.1)
        # The sword stands before him; both hands lie on its pommel
        edge = lambda u, w: (x + f * u * k, z + w * k)
        c.plate("mid", [edge(25, -1), edge(27.8, 5), edge(27.8, 31), edge(22.2, 31), edge(22.2, 5)], y - 8 * k, "statue", "knight_blade", ridge=[edge(25, 3), edge(25, 29)], thick=1.6, weight=1.5)
        c.block("mid", p(25, -8, 32), (19 * k, 3 * k, 2.8 * k), "statue", "knight_guard", weight=1.6)
        limb((25, -8, 33), (25, -8, 41), 1.5, 1.5, "grip", weight=1.4)
        ball((25, -8, 46.5), (2.4, 2.4, 2.4), "pommel", weight=1.5)
        ball((24.4, -8, 42), (3.9, 3.6, 3.2), "hands", weight=1.4)
        if head:
            ball((8.0, -1, 49.5), (5.6, 5.4, 6.6), "helm", tilt=-26, sides=9, rows=6, weight=1.3)
            c.block("mid", p(12.4, -5, 48.4), (6.0 * k, 3 * k, 1.1 * k), "stone_deep", "knight_slit", tilt=-f * 26, weight=2.2)
            c.tuft("mid", p(5.4, -1, 55), p(-7.5, 1, 50), 2.6 * k, "statue", "knight_plume", curve=-0.35 * f, weight=1.2)
        else:
            limb((2, -2, 42), (6.4, -3, 50.5), 4.2, 3.0, "neck", smooth=False, weight=1.2)
            c.plated("mid", p(6.8, -4, 51.6), (3.0 * k, 3 * k, 1.5 * k), "stone_deep", "knight_cut", tilt=-f * 24, sides=6, rows=4, weight=1.8)

    for x, f, head in ((bays[1] - 2, 1, True), (bays[2] + 4, -1, False)):
        for z, wide in ((-4, 62), (4, 57), (17, 54)):
            c.block("mid", (x, -22, z), (wide, 40, 10 if z != 4 else 18), "stone_mid", f"pedestal_{z}", top=0.97, weight=1.05)
        facets("mid", [(box(x - 20 + 14 * j, 2, x - 9 + 14 * j, 11), -43, 0.06) for j in range(3)], "stone_mid", "pedestal_panel", bevel=1.0)
        knight(x - 8 * f, -22, 22, f, 1.12, head)

    for k, (x, y, z, long, degrees) in enumerate(((-96, 26, 90, 30, -70), (-52, 26, 97, 20, -110), (70, 26, 92, 34, -100), (98, 22, 88, 22, -60), (-216, -6, 100, 28, -80), (-112, -8, 66, 26, -100), (110, -8, 100, 40, -84),
                                                 (216, -8, 58, 24, -96), (-84, 26, 226, 24, -50), (86, 26, 214, 26, -130), (-198, 20, 214, 20, -60), (204, 20, 192, 22, -100), (-162, -46, 12, 14, -110), (150, -46, 14, 18, -60))):
        crack("mid", x, y, z, long, degrees, k)

    # Chandeliers on chains
    def chain(bone, x, y, z0, z1, material, group, link=5.0, r=0.62, sway=0.0):
        n = max(1, round((z1 - z0) / link))
        for k in range(n):
            z, px = z0 + (k + 0.5) * (z1 - z0) / n, x + sway * math.sin(math.pi * k / n)
            c.ring(bone, (px, y, z), link * 0.36, r, material, group, axis=(0, 1, 0) if k % 2 else (0.92, 0.4, 0), squash=1.7 if k % 2 else 1.0, sides=8, weight=2.0)
            if k % 2 == 0:
                c.limb(bone, (px, y, z - link * 0.5), (px, y, z + link * 0.5), r, r, material, group, weight=2.0)

    flames = []
    for x, z, r in CHANDELIERS:
        y = -44
        for off, thick, group in ((0, 1.5, "wheel"), (0.72, 1.0, "wheel_in")):
            c.ring("mid", (x, y, z), r * (1 - off * 0.55), thick, "iron", group, axis=(0, -0.30, 1), sides=26, weight=1.8)
        for j in range(8):
            a = math.radians(22.5 + 45 * j)
            px, py, pz = x + r * math.cos(a), y + r * math.sin(a), z + r * 0.29 * math.sin(a)
            c.limb("mid", (px, py, pz), (x, y, z), 0.7, 0.7, "iron", "wheel_spoke", weight=1.6)
            lathe("mid", px, py - 1, [(pz + 1, 1.0), (pz + 2.6, 2.6), (pz + 3.4, 2.6)], "gold", "cup", sides=8, weight=1.8)
            lathe("mid", px, py - 1, [(pz + 3.2, 1.3), (pz + 7.4, 1.2)], "wax", f"taper_{j % 2}", sides=8, weight=1.7)
            flames.append((px, py - 2, pz + 7.6, 0.85))
        for a in (-150, -30, 90):
            px, pz = x + r * math.cos(math.radians(a)), z + r * 0.29 * math.sin(math.radians(a))
            c.limb("mid", (px, y, pz), (x, y, z + r * 1.25), 0.55, 0.55, "iron", "stays", weight=1.6)
        lathe("mid", x, y, [(z - 7, 0.4), (z - 5, 2.0), (z - 2, 3.0), (z + 1, 1.6), (z + r * 1.1, 1.0), (z + r * 1.25, 2.2), (z + r * 1.4, 0.8)], "gold", "stem", sides=8, weight=1.6)
        chain("mid", x, y, z + r * 1.4, 242, "iron", "chain")

    # Ivy on the ruin
    def ivy(x, y, z, long, group):
        px = x
        for k in range(int(long / 2.1)):
            px += luck.uniform(-0.9, 0.9)
            s = luck.uniform(1.1, 2.5) * (1 - 0.55 * k * 2.1 / long)
            c.ball("mid", (px + luck.uniform(-1.6, 1.6), y + luck.uniform(-1, 1), z - 2.1 * k), (s * 1.15, 1.2, s), "ivy", f"ivy_{group}{k % 2}", weight=1.1)

    for x, z, long in ((233, 226, 40), (240, 216, 62), (247, 210, 34), (256, 200, 50), (261, 203, 44), (309, 92, 46), (320, 94, 60), (302, 88, 24), (-318, 199, 40), (-305, 199, 24), (206, 200, 30), (-100, 97, 14), (96, 98, 20), (104, 98, 34)):
        ivy(x, 0 if abs(x) > 290 else 14, z, long, int(x) % 2)

    # ---- near: the floor, seen a little from above, and what lies on it ----
    def light_floor(x, z):
        return 0.52 - 0.14 * max(0.0, 1 - abs(x) / 170)

    rows = ((3.4, 0.6), (0.6, -3.2), (-3.2, -8.6))
    for k, (back, front) in enumerate(rows):
        spread = lambda z: 1 + (3.4 - z) * 0.012
        x, flags = -330 + 11 * k, {"stone": [], "stone_dusk": [], "stone_warm": [], "stone_rose": []}
        while x < 330:
            wide = luck.uniform(19, 31)
            line = [(x * spread(front), front), ((x + wide) * spread(front), front), ((x + wide) * spread(back), back), (x * spread(back), back)]
            middle = x + wide / 2
            shine = 0.45 * max(0.0, 1 - min(abs(middle - b) for b in BRAZIERS) / 95)
            kind = ("stone", "stone_dusk", "stone_warm")[near_fire(shine * 1.7)]
            kind = kind if shine > 0.05 else "stone_rose" if abs(middle + 14 - 9 * k) < 48 and luck.random() < 0.72 else "stone"
            light = light_floor(middle, front) + shine * 0.32 + 0.05 * k + luck.gauss(0, 0.07)
            if luck.random() < 0.3:     # broken in two
                cut, slant = x + wide * luck.uniform(0.35, 0.65), luck.uniform(-4, 4)
                flags[kind].append(([line[0], (cut * spread(front), front), ((cut + slant) * spread(back), back), line[3]], 6 - 5 * k, light))
                flags[kind].append(([(cut * spread(front), front), line[1], line[2], ((cut + slant) * spread(back), back)], 6 - 5 * k, light - 0.14))
            else:
                flags[kind].append((line, 6 - 5 * k, light))
            x += wide
        for kind, shapes in flags.items():
            facets("near", shapes, kind, f"flags_{k}", bevel=0.5)
    rim, x = {"stone": [], "stone_dusk": [], "stone_warm": []}, -322
    while x < 322:
        wide = luck.uniform(22, 40)
        hot = min(abs(x + wide / 2 - b) for b in BRAZIERS)
        chip = luck.uniform(0.6, 2.4) if luck.random() < 0.45 else 0
        rim["stone_warm" if hot < 30 else "stone_dusk" if hot < 66 else "stone"].append(([(x, -13.6), (x + wide, -13.6), (x + wide, -8.4 - chip), (x + wide - 3 * chip, -8.4), (x, -8.4)], -12, 0.66 + luck.gauss(0, 0.06)))
        x += wide
    facets("near", [(box(-324, -15, 324, -7), 0, 0.1)], "stone", "base_wall")      # behind the chipped edges
    for kind, shapes in rim.items():
        facets("near", shapes, kind, "nosing", bevel=0.8, weight=1.1)
    facets("near", [(line, -8 + luck.uniform(-0.8, 0.8), 0.22 + luck.gauss(0, 0.13)) for line in courses(-322, 322, -33, -13.4, 9.6, 25)], "stone", "base_wall", bevel=0.9)
    for k in range(13):
        crack("near", -300 + 50 * k + luck.uniform(-14, 14), -14, -14, luck.uniform(10, 22), -90 + luck.uniform(-40, 40), 30 + k)
    for k in range(9):      # small arches of the crypt under the floor
        x = -288 + 72 * k
        facets("near", [([(x - 8, -33), (x + 8, -33), (x + 8, -26), (x + 5, -21.5), (x, -19), (x - 5, -21.5), (x - 8, -26)], -10, -0.12)], "stone", "crypt")
        c.sweep("near", [(x - 9, -11, -33), (x - 9, -11, -26), (x - 5.6, -11, -20.8), (x, -11, -17.8), (x + 5.6, -11, -20.8), (x + 9, -11, -26), (x + 9, -11, -33)], [1.3] * 7, "stone", "crypt_arch", sides=6, weight=1.2)
        for j in (-1, 0, 1):
            c.sweep("near", [(x + 4 * j, -12, -33), (x + 4 * j, -12, -20)], [0.5, 0.5], "iron", "crypt_bars", sides=5, weight=1.6)

    # Two broken steps at each side
    for s in (-1, 1):
        for k, (start, high) in enumerate(((236, 7), (272, 14))):
            x = start
            while x < 324:
                wide = luck.uniform(17, 27)
                hot = abs(x + wide / 2 - 258)
                kind = "stone_warm" if hot < 26 else "stone_dusk" if hot < 60 else "stone"
                a, b = sorted((s * x, s * (x + wide)))
                if not (s > 0 and k and 284 < x < 300):
                    facets("near", [(box(a, high - 7, b, high - 0.8 - luck.uniform(0, 0.8)), 24 + 9 * k, 0.36 + luck.gauss(0, 0.08)), (box(a - 0.6, high - 1.8, b + 0.6, high + 0.6), 21 + 9 * k, 0.72)], kind, f"step_{k}", bevel=0.6)
                x += wide

    # Rubble in heaps, larger towards the sides
    def heap(cx, wide, high, count, seed, warm=False):
        own = random.Random(seed)
        for k in range(count):
            u = own.uniform(-1, 1)
            r = own.uniform(1.4, 5.6) * (1.15 - 0.6 * abs(u))
            z = own.random() ** 1.3 * high * (1 - abs(u) ** 1.4)
            c.plated("near", (cx + u * wide, 15 + own.uniform(-7, 6) - z * 0.2, z + r * 0.5), (r * 1.25, r, r * 0.85), own.choice(("stone_warm", "stone_dusk", "stone_dusk", "stone")) if warm else "stone", f"rubble_{k % 6}", tilt=own.uniform(-35, 35), sides=own.choice((5, 6, 7)), rows=4, yaw=own.uniform(0, 60), weight=1.05)

    heap(-300, 26, 16, 24, 1, True)
    heap(-122, 30, 6, 13, 2)
    heap(146, 34, 11, 20, 3)
    heap(212, 26, 15, 20, 4, True)
    heap(304, 24, 24, 26, 5, True)
    for x, r, tilt in ((176, 8.5, 8), (199, 8.2, -14)):     # drums of the fallen column
        c.plated("near", (x, 4, r * 0.86), (r * 1.25, r, r), "stone", f"drum_{int(r * 10)}", tilt=tilt, sides=10, rows=4, weight=1.15)
        c.ring("near", (x + r * 0.2, 3, r * 0.86), r * 0.86, 0.9, "stone", f"drum_{int(r * 10)}b", axis=(0.8, -0.6, 0.1), sides=14, weight=1.2)
    # The head of the second knight has rolled away from him
    c.plated("near", (118, 0, 5.6), (6.4, 5.6, 5.8), "statue", "lost_helm", tilt=-52, sides=9, rows=6, weight=1.2)
    c.block("near", (121.5, -5.4, 4.2), (6.4, 2.0, 1.3), "stone_deep", "lost_slit", tilt=-50, weight=2.4)
    c.tuft("near", (114, 0, 9), (103, 2, 3), 2.6, "statue", "lost_plume", curve=-0.3, weight=1.2)

    # Candles, melted together in heaps
    for cx, count, seed in ((-197, 9, 3), (-122, 6, 8), (105, 6, 13), (-283, 6, 9), (285, 7, 2)):
        own = random.Random(seed)
        for k in range(count):
            u = own.uniform(-1, 1)
            x, y, high, r = cx + u * 13, 2 + own.uniform(-6, 4), own.uniform(4, 15) * (1.1 - 0.6 * abs(u)), own.uniform(1.4, 2.4)
            z0 = 14 if abs(cx) > 274 else 7 if abs(cx) > 238 else 0
            y -= 0 if z0 == 0 else -14
            lathe("near", x, y, [(z0 - 1, r * 2.0), (z0 + 0.4, r * 1.7), (z0 + 1.4, r * 1.06), (z0 + high, r), (z0 + high + 0.4, r * 0.7)], "wax", f"candle_{k % 4}", sides=9, weight=1.35)
            c.limb("near", (x - r * 0.7, y - r * 0.7, z0 + high), (x - r * 0.8, y - r * 0.8, z0 + high * 0.45), 0.55, 0.75, "wax", f"drip_{k % 2}", weight=1.7)
            flames.append((x, y - 2, z0 + high + 0.6, 1.0 + 0.25 * (r > 1.9)))

    # Braziers on three legs
    for x in BRAZIERS:
        y, foot = -4, 0
        for a in (-160, -90, -20):
            dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
            c.sweep("near", [(x + 17 * dx, y + 8 * dy, foot), (x + 13 * dx, y + 7 * dy, foot + 3), (x + 5 * dx, y + 4 * dy, 16), (x + 3.4 * dx, y + 3 * dy, 28), (x + 8 * dx, y + 6 * dy, 44)], [1.9, 1.5, 1.3, 1.3, 1.6], "iron", f"tripod_{a}", sides=6, weight=1.5)
            c.ball("near", (x + 17.4 * dx, y + 8 * dy, foot + 0.8), (3.0, 2.4, 1.6), "iron", f"tripod_{a}", weight=1.5)
        c.ring("near", (x, y, 24), 4.6, 1.2, "gold", "brazier_ring", axis=(0, -0.2, 1), weight=1.8)
        lathe("near", x, y, [(37, 1.0), (38, 6.0), (41, 12.0), (46, 16.5), (51, 18.0), (52.4, 18.0)], "iron", "bowl", sides=14, smooth=False, weight=1.2)
        c.ring("near", (x, y, 52.4), 18.2, 1.3, "gold", "bowl_rim", axis=(0, -0.16, 1), sides=22, weight=1.7)
        for j in range(5):
            px = x - 13.6 + 6.8 * j
            c.plate("near", [(px - 1.4, 47.6), (px, 42.8 + abs(j - 2) * 0.9), (px + 1.4, 47.6), (px, 49.4)], y - 17.5, "coal", "bowl_slits", weight=2.2)
        c.ball("near", (x, y - 3, 52.4), (16.4, 10, 2.6), "coal", "embers")
        for j in range(16):
            u = -1 + 2 * j / 15
            c.plated("near", (x + 15 * u, y - 4 + (j % 3) * 4, 53.6 + 2.6 * (1 - u * u) + (j % 2)), (3.2, 3, 2.5), "coal" if j % 3 else "iron", f"coal_{j % 3}", tilt=20 * j, sides=6, rows=4, weight=1.1)

    # Torn banners on poles
    def banner(x, z, wide, long, y, torn, group):
        n, m = 20, len(torn)
        vertices = []
        for j in range(n + 1):
            for k in range(m):
                t, u = j / n, k / (m - 1)
                fall = z - long * t * torn[k]
                vertices.append((x + wide * (u - 0.5) * (1 - 0.10 * t) + 1.4 * math.sin(3.1 * t + x), y + 2.6 * math.sin(u * 14 + 1.5 * t + x) * (0.35 + 0.65 * t), fall))
        faces = [(a, a + 1, a + m + 1, a + m) for j in range(n) for a in range(j * m, j * m + m - 1)]
        c.mesh(vertices, faces, [{"near": 1.0}] * len(vertices), "banner", group, smooth=True)
        c.sweep("near", [(x - wide * 0.62, y - 2, z + 1), (x + wide * 0.62, y - 2, z + 1)], [1.5, 1.5], "iron", f"{group}_pole", sides=7, weight=1.5)
        for s in (-1, 1):
            c.ball("near", (x + s * wide * 0.64, y - 2, z + 1), (2.6, 2.4, 2.6), "gold", f"{group}_knob", weight=1.7)
            c.sweep("near", [(x + s * wide * 0.44, y - 4.4, z), (x + s * wide * 0.41 + 0.6, y - 5, z - long * 0.62)], [0.8, 0.8], "gold", f"{group}_hem", sides=5, weight=1.7)
            chain("near", x + s * wide * 0.4, y - 2, z + 2, 243, "iron", f"{group}_chain")
        cz = z - long * 0.30        # a rose, like the window
        c.ring("near", (x, y - 6, cz), 7.6, 0.95, "gold", f"{group}_sign", axis=(0, 1, 0), sides=20, weight=1.8)
        for k in range(8):
            a = math.radians(45 * k)
            c.limb("near", (x + 2.6 * math.cos(a), y - 6, cz + 2.6 * math.sin(a)), (x + 5.4 * math.cos(a), y - 6, cz + 5.4 * math.sin(a)), 0.7, 1.15, "gold", f"{group}_sign", weight=1.8)

    banner(-214, 224, 30, 96, 10, [0.94, 0.90, 1.0, 0.96, 0.84, 0.88, 0.99, 1.0, 0.86, 0.80, 0.78, 0.92, 0.97, 0.90, 0.70, 0.66, 0.74, 0.62], "banner_a")
    banner(214, 230, 30, 84, 10, [0.60, 0.55, 0.62, 0.72, 0.68, 0.84, 0.80, 0.97, 1.0, 0.93, 0.72, 0.70, 0.78, 0.90, 0.88, 0.95, 0.80, 0.84], "banner_b")

    # ---- fire: only what moves ----
    def flame(bone, x, y, z, high, wide, t, seed):
        own = random.Random(seed)
        for part, (material, tall, size, count, r) in enumerate((("flame", 1.0, 1.0, 9, 3.6), ("flame_core", 0.60, 0.62, 5, 2.7))):
            for k in range(count):
                u = -1 + 2 * k / (count - 1)
                phase, beat = own.random(), own.choice((1, 2))
                tongue = high * tall * (1 - 0.62 * abs(u) ** 1.5) * (0.78 + 0.26 * math.sin(2 * math.pi * (beat * t + phase)))
                bend = wide * (0.10 + 0.16 * math.sin(2 * math.pi * (t + 0.6 * phase))) - u * wide * 0.42 * size
                c.tuft(bone, (x + u * wide * size * 0.78, y - 3 * part, z - 1.5), (x + u * wide * size * 0.78 + bend, y - 3 * part, z + tongue), r * wide / 16 * (1.1 - 0.35 * abs(u)), material, f"{bone}_{part}", curve=0.18 * math.sin(2 * math.pi * (t + phase)) - 0.30 * u, weight=1.2 + 0.2 * part)
        for k in range(4):      # tongues that tear off
            age = (t + k / 4 + own.uniform(0, 0.08)) % 1
            s = wide * 0.15 * (1 - age) ** 0.7
            px, pz = x + wide * 0.5 * math.sin(k * 2.4 + 3 * age), z + high * (0.78 + 0.62 * age)
            c.tuft(bone, (px, y - 1, pz), (px + s * 0.8, y - 1, pz + s * 3.6), s, "flame", f"{bone}_lick", curve=0.3 * (-1) ** k, weight=1.4)

    for i, bone in enumerate(FIRE):
        t = i / len(FIRE)
        for k, x in enumerate(BRAZIERS):
            flame(bone, x, -8, 54.5, 36, 16.5, (t + 0.4 * k) % 1, 40 + k)
            own = random.Random(70 + k)
            for j in range(12):      # embers
                age, px = (t + own.random()) % 1, x + own.uniform(-14, 14)
                s = 0.95 * (1 - age) ** 0.6
                c.ball(bone, (px + 7 * math.sin(4 * age + j), -12, 70 + 74 * age + own.uniform(-8, 8)), (s, s, s), "flame" if j % 3 else "flame_core", f"{bone}_ember", weight=2.0)
        for k, (x, y, z, s) in enumerate(flames):
            beat = math.sin(2 * math.pi * (t + k * 0.37)) + 0.5 * math.sin(4 * math.pi * (t + k * 0.21))
            tip = (x + 0.8 * s * math.sin(2 * math.pi * (t + k * 0.61)), y, z + (6.0 + 1.3 * beat) * s)
            c.tuft(bone, (x, y, z - 0.4), tip, 1.55 * s, "flame", f"{bone}_wick", curve=0.0, weight=1.5)
            c.tuft(bone, (x, y - 1, z), (tip[0], y - 1, z + (3.4 + 0.6 * beat) * s), 0.95 * s, "flame_core", f"{bone}_wick_core", curve=0.0, weight=2.0)

    # ---- front: dark shapes that pass before the camera ----
    def pier(side, foot, reach):
        """Half a vault: a pier that leaves the picture and a rib that leans into it."""
        X = lambda x: side * x
        for off, r, y in ((0, 10, -120), (-11, 5, -130), (-18, 3.2, -126)):
            line = [(X(foot + off), y, -36), (X(foot + off), y, 96)]
            line += [(X(foot + off - reach * (1 - math.cos(a))), y, 96 + (165 + off * 0.8) * math.sin(a)) for a in (math.radians(75 * k / 12) for k in range(1, 13))]
            c.sweep("front", line, [r] * len(line), "front", f"pier_{int(-off)}", sides=10, weight=1.0)
        for z in (92, 98):
            lathe("front", X(foot - 3), -126, [(z - 2, 17), (z, 19), (z + 2, 17)], "front", "pier_ring", sides=14)
        lathe("front", X(foot - 3), -126, [(-36, 24), (-20, 24), (-17, 21), (-10, 19)], "front", "pier_foot", sides=14)

    pier(-1, 322, 92)
    pier(1, 330, 70)
    for x0, x1, seed in ((-322, -232, 2), (238, 322, 6)):       # what is left of a railing
        own = random.Random(seed)
        bars = int((x1 - x0) / 11)
        for k in range(bars + 1):
            x, bent = x0 + 11 * k, own.uniform(-1.5, 1.5) if own.random() < 0.7 else own.uniform(-7, 7)
            high = 18 + own.uniform(-1, 1) - (9 if own.random() < 0.18 else 0)
            c.sweep("front", [(x, -150, -36), (x, -150, -8), (x + bent, -150, high)], [1.1, 1.1, 1.0], "front", "railing", sides=6, weight=1.5)
            c.spike("front", (x + bent, -150, high - 1), (x + bent * 1.3, -150, high + 9), 2.5, "front", "railing", sides=4, weight=1.5)
            c.ring("front", (x + 5.5, -150, -10), 3.6, 0.7, "front", "railing", axis=(0, 1, 0), sides=12, weight=1.5)
        for z in (-15, -5):
            c.sweep("front", [(x0 - 4, -152, z), (x1 + 2, -152, z)], [1.3, 1.3], "front", "rail", sides=6, weight=1.4)
    chain("front", 286, -140, 168, 246, "front", "hook_chain", link=9, r=1.2)
    c.sweep("front", [(286, -140, 170), (286, -140, 162), (291, -140, 156), (286, -140, 150), (280, -140, 155)], [1.4, 1.6, 1.8, 1.4, 0.4], "front", "hook", weight=1.5)

    still = lambda *visible: {"root": (0, 0), "visible": visible}
    for layer in LAYERS:
        c.animate(layer, [still(layer)], [1])
    c.animate("fire", [still(bone) for bone in FIRE], [6] * 6, loop=True)
    return c


if __name__ == "__main__":
    run(cathedral)
