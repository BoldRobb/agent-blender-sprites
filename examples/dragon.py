"""A dragon as large as a boss: neck, tail and wings of many bones, skin between the fingers, and fire.

blender -b -P examples/dragon.py -- build/dragon
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/blender-sprites/scripts"))

from creature import Creature, rotate, run  # noqa: E402
from effects import puffs, show, stages, star, streaks, wave  # noqa: E402
from poses import SIDES, mix  # noqa: E402

RAMPS = {
    "scale": ["#1a0d1f", "#3d1429", "#6e1d30", "#a82f34", "#dd5a3c", "#ffa868"],
    "back": ["#120a18", "#280f24", "#47162c", "#701f33", "#a3363a", "#dd6a4a"],
    "belly": ["#4a2a2c", "#7d4a3a", "#b5774d", "#dfa968", "#f7d697", "#fff4cf"],
    "skin": ["#2b0d26", "#541733", "#8a263c", "#c14440", "#ee7d48", "#ffc67c"],
    "horn": ["#2c2230", "#54424a", "#8c7468", "#c2a98a", "#ead9b4", "#fffbe6"],
    "mouth": ["#2a0714", "#5e1322", "#a02c33", "#e0645a"],
    "eye": ["#ffb52e", "#ffe76b", "#fffbd0", "#ffffff"],
    "dark": ["#0d0711", "#0d0711", "#1c0f20", "#1c0f20"],
    "fire": ["#ff5a1f", "#ff8c2b", "#ffc043", "#ffe98a", "#fffce0"],
    "heart": ["#ffe98a", "#fff6c4", "#ffffff", "#ffffff"],
    "smoke": ["#2a1a2c", "#4c3440", "#7a5c5c", "#a88a7c"],
    "gust": ["#6a4a5c", "#8c6a70", "#b89a90", "#d8c4b0"],
    "ember": ["#8f1b1c", "#c5301f", "#f0561f", "#ff8c2b", "#ffb84a"],
}
NECK = (58, 72, 74, 60, 38, 16)
TAIL = (212, 214, 208, 198, 188, 178, 168, 158)
FINGERS = 4


def dragon():
    c = Creature("dragon", (340, 200), RAMPS, ground=8, center_x=34)
    c.glowing = ("fire", "ember", "heart", "eye", "smoke", "gust")
    c.wear = 0.20
    c.textures = {"scale": ("scales", 3.4, 0.50), "back": ("scales", 2.8, 0.40), "horn": ("grain", 1.6, 0.22)}
    bones = {"hips": (None, (-22, 0, 45), (-4, 0, 48)), "chest": ("hips", (-4, 0, 48), (18, 0, 54))}

    def line(name, parent, start, directions, long):
        """Bones one after the other, each with its direction and length."""
        at = start
        for i, (d, l) in enumerate(zip(directions, long)):
            dx, dz = rotate(l, 0, d)
            to = (at[0] + dx, 0, at[2] + dz)
            bones[f"{name}_{i}"] = (f"{name}_{i - 1}" if i else parent, at, to)
            at = to
        return at

    top = line("neck", "chest", (15, 0, 59), NECK, (9.5, 9.5, 9, 8.5, 8, 7))
    x, z = top[0], top[2]
    bones["head"] = ("neck_5", (x, 0, z), (x + 20, 0, z - 4))
    bones["jaw"] = ("head", (x + 1, 0, z - 4), (x + 18, 0, z - 9))
    points = [(-24, 0, 47)]
    for d, l in zip(TAIL, (13, 13, 12, 12, 11, 11, 10, 10)):
        dx, dz = rotate(l, 0, d)
        points.append((points[-1][0] + dx, 0, points[-1][2] + dz))
    c.chain(bones, "tail", "hips", points, stiffness=0.16, drag=0.86, gravity=(0, -0.02), limits=(-40, 40), floor=5)
    for l, s in SIDES:
        y = s * 9.5
        bones[f"upper_{l}"] = ("chest", (13, y, 50), (6, y, 28))
        bones[f"lower_{l}"] = (f"upper_{l}", (6, y, 28), (12, y, 7))
        bones[f"paw_{l}"] = (f"lower_{l}", (12, y, 7), (20, y, 2.4))
        bones[f"thigh_{l}"] = ("hips", (-19, y, 44), (-8, y, 25))
        bones[f"shin_{l}"] = (f"thigh_{l}", (-8, y, 25), (-21, y, 8))
        bones[f"hind_{l}"] = (f"shin_{l}", (-21, y, 8), (-12, y, 2.4))
        # Wing: arm, forearm, and from the wrist four fingers that hold the skin
        y = s * 9
        bones[f"arm_{l}"] = ("chest", (9, y, 63), (-12, y * 1.5, 88))
        bones[f"fore_{l}"] = (f"arm_{l}", (-12, y * 1.5, 88), (7, y * 1.8, 122))
        for i, (dx, dz) in enumerate(((-50, 38), (-82, 17), (-90, -18), (-70, -48))):
            bones[f"finger{i}_{l}"] = (f"fore_{l}", (7, y * 1.8, 122), (7 + dx, y * (2.1 - 0.2 * i), 122 + dz))
    for n, dx in (("a", 0), ("b", 0), ("c", 0)):
        bones[f"fire_{n}"] = ("head", (x + 17, 0, z - 6), (x + 40, 0, z - 12))
    mouth = (x + 23, -9, z - 9)
    charge, blaze, smoke = stages(bones, "charge", "head", mouth, 3), stages(bones, "blaze", "head", mouth, 2), stages(bones, "smoke", "head", mouth, 3)
    breath_out = stages(bones, "nose", "head", (x + 26, -4, z - 2), 4)
    gust = stages(bones, "gust", "hips", (0, -14, 60), 3)
    for i in range(6):  # the fire climbs the neck before it comes out
        bones[f"glow_{i}"] = (f"neck_{i}", *bones[f"neck_{i}"][1:])
    glow = tuple(f"glow_{i}" for i in range(6))
    c.skeleton(bones)
    c.hidden = ("fire_a", "fire_b", "fire_c", *charge, *blaze, *smoke, *breath_out, *gust, *glow)

    # ---- body ----
    c.ball("hips", (-15, 0, 45), (17, 11.5, 14), "scale", "body", tilt=8)
    c.limb("hips", (-14, 0, 46), (4, 0, 49), 13, 13.5, "scale", "body")
    c.limb("chest", (0, 0, 49), (13, 0, 53), 13.5, 15, "scale", "body")
    c.ball("chest", (11, -7, 55), (10, 7, 11), "scale", "shoulder", tilt=-20, weight=1.1)
    for i, (px, pz, tilt) in enumerate(((23, 48, 62), (19.5, 42, 38), (13, 39, 14), (5.5, 37.4, 6), (-2, 36.2, 4), (-9.5, 34.6, 4), (-17, 34.2, -10))):  # plates below
        c.ball("chest" if px > 0 else "hips", (px, -1.0, pz), (4.8, 9.0, 3.0), "belly", f"belly_{i}", tilt=tilt, weight=1.25)
    # Neck: scales above, plates in front
    radii = (12.5, 10.6, 9.0, 7.8, 6.8, 6.2, 5.8)
    for i in range(6):
        a, b = c.plane[f"neck_{i}"][1:]
        c.limb(f"neck_{i}", (a[0], 0, a[1]), (b[0], 0, b[1]), radii[i], radii[i + 1], "scale", "neck")
        d = NECK[i] - 90
        for k in (0.25, 0.75):
            px, pz = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
            r = radii[i] + (radii[i + 1] - radii[i]) * k
            ox, oz = rotate(r * 0.62, 0, d)
            c.ball(f"neck_{i}", (px + ox, -1.0, pz + oz), (r * 0.52, r * 0.78, 2.9), "belly", f"throat_{i}{k}", tilt=d + 90, weight=1.35)
            c.ball(f"glow_{i}", (px + ox * 1.05, -1.6, pz + oz * 1.05), (r * 0.60, r * 0.86, 3.6), "fire", f"glow_{i}{k}", tilt=d + 90, weight=1.8)
        ox, oz = rotate(radii[i] * 0.8, 0, d + 180)
        px, pz = (a[0] + b[0]) / 2 + ox, (a[1] + b[1]) / 2 + oz
        tx, tz = rotate(10.5 - i * 0.9, 0, d + 205)
        c.tuft(f"neck_{i}", (px, -0.4, pz), (px + tx, -0.4, pz + tz), 2.7, "horn", f"crest_{i}", curve=0.18, weight=1.6)
    # Back
    for i, (px, pz, l) in enumerate(((9, 67, 10), (1, 63.5, 11), (-8, 60.5, 11), (-17, 58.5, 10), (-26, 55, 9))):
        c.tuft("chest" if px > -4 else "hips", (px + 2, -0.4, pz - 2), (px - l * 0.75, -0.4, pz + l * 0.75), 3.0, "horn", f"spine_{i}", curve=0.2, weight=1.5)
    # Tail
    size = (11.5, 9.4, 7.6, 6.2, 5.0, 4.0, 3.1, 2.4, 1.4)
    for i in range(8):
        a, b = c.plane[f"tail_{i}"][1:]
        c.limb(f"tail_{i}", (a[0], 0, a[1]), (b[0], 0, b[1]), size[i], size[i + 1], "scale", "tail")
        ux, uz = rotate(size[i] * 0.75, 0, TAIL[i] - 90)
        tx, tz = rotate(8.5 - i * 0.6, 0, TAIL[i] - 42)
        c.tuft(f"tail_{i}", (a[0] + ux, -0.3, a[1] + uz), (a[0] + ux + tx, -0.3, a[1] + uz + tz), 2.4 - i * 0.12, "horn", f"tail_spine_{i}", curve=0.15, weight=1.5)
        dx, dz = rotate(size[i] * 0.55, 0, TAIL[i] + 90)
        c.ball(f"tail_{i}", ((a[0] + b[0]) / 2 + dx, -1.4, (a[1] + b[1]) / 2 + dz), (5.6, size[i] * 0.7, size[i] * 0.42), "belly", f"tail_belly_{i}", tilt=TAIL[i] - 180, weight=1.2)
    a, b = c.plane["tail_7"][1:]
    for dx, dz, r in ((-15, 9, 3.2), (-17, 1, 3.0), (-11, -6, 2.4)):
        c.tuft("tail_7", (b[0] + 2, -0.5, b[1]), (b[0] + dx, -0.5, b[1] + dz), r, "horn", f"blade{dz}", curve=0.12, flat=0.35, weight=1.6)
    # Legs
    for l, s in SIDES:
        y = s * 9.5
        c.limb(f"upper_{l}", (12, y, 48), (6.5, y, 29), 9.6, 6.2, "scale", f"foreleg_{l}", weight=1.1)
        c.ball(f"upper_{l}", (11, y + s * 1.6, 46), (9.0, 5.4, 11.0), "scale", f"foreleg_{l}", tilt=14, weight=1.1)
        c.limb(f"lower_{l}", (6, y, 28), (11.4, y, 9), 6.4, 4.4, "back", f"forearm_{l}", weight=1.15)
        c.spike(f"lower_{l}", (4, y, 28), (-3.5, y, 33), 2.4, "horn", f"elbow_{l}", weight=1.6)
        c.ball(f"paw_{l}", (15, y, 4.8), (7.6, 6.2, 4.6), "back", f"forearm_{l}")
        c.limb(f"thigh_{l}", (-18, y, 43), (-9, y, 26), 13.0, 7.4, "scale", f"haunch_{l}", weight=1.1)
        c.limb(f"shin_{l}", (-8.4, y, 25), (-20, y, 10), 6.8, 4.6, "back", f"shank_{l}", weight=1.15)
        c.spike(f"shin_{l}", (-19, y, 11), (-27, y, 14), 2.0, "horn", f"heel_{l}", weight=1.6)
        c.ball(f"hind_{l}", (-16.5, y, 4.8), (8.0, 6.4, 4.6), "back", f"shank_{l}")
        for k in range(4):
            t = k / 3
            c.plated(f"lower_{l}", (9.6 + 3.8 * t, y - 1.0, 25 - 15 * t), (3.0, 4.4 - t, 3.0), "horn" if k == 0 else "scale", f"greave_{k}_{l}", sides=6, rows=4, weight=1.3)
            c.plated(f"shin_{l}", (-7.0 - 9.5 * t, y - 1.6, 22 - 12 * t), (3.2, 4.4 - t, 3.0), "scale", f"shinplate_{k}_{l}", sides=6, rows=4, weight=1.3)
        for k, dy in enumerate((-4.0, 0.0, 4.0)):
            c.tuft(f"paw_{l}", (19, y + dy, 5.2), (30, y + dy * 1.4, 0.4), 2.6, "horn", f"claw_{k}_{l}", curve=0.28, weight=1.9)
            c.tuft(f"hind_{l}", (-12, y + dy, 5.0), (-1.4, y + dy * 1.4, 0.4), 2.6, "horn", f"talon_{k}_{l}", curve=0.28, weight=1.9)
    # ---- head ----
    before = len(c.pieces)
    c.ball("head", (x + 3, 0, z), (8.2, 6.6, 6.6), "scale", "skull", tilt=-8, weight=1.1)
    c.limb("head", (x + 6, 0, z - 0.4), (x + 21, 0, z - 4.0), 5.2, 3.1, "scale", "snout", weight=1.15, flat=0.95)
    c.ball("head", (x + 21, -1.0, z - 2.2), (2.8, 2.9, 2.2), "back", "nose", weight=1.3)
    c.ball("head", (x + 22.4, -2.6, z - 1.8), (0.9, 0.6, 0.7), "dark", "nostril", weight=2.6)
    c.limb("head", (x + 3.6, -4.8, z + 2.6), (x + 12, -4.0, z + 1.0), 1.9, 1.2, "back", "brow", weight=1.8)
    c.ball("head", (x + 8.0, -5.4, z - 0.2), (2.0, 0.9, 1.25), "eye", "eye", tilt=-14, weight=4.5)
    c.ball("head", (x + 8.7, -6.2, z - 0.2), (0.55, 0.5, 1.2), "dark", "pupil", weight=6.0)
    c.limb("head", (x + 1, -2.0, z - 4.4), (x + 19.4, -1.2, z - 6.4), 2.2, 1.2, "mouth", "palate", weight=0.9)
    c.limb("jaw", (x - 0.5, 0, z - 6.0), (x + 17.4, 0, z - 9.0), 4.2, 2.1, "scale", "jaw", weight=1.1, flat=1.05)
    c.limb("jaw", (x + 1.5, 0, z - 8.4), (x + 15, 0, z - 10.4), 3.0, 1.6, "belly", "chin", weight=1.2)
    c.limb("jaw", (x + 3, -0.8, z - 5.2), (x + 15.4, -0.6, z - 7.0), 1.7, 0.9, "mouth", "tongue", weight=1.2)
    for k in range(6):
        c.spike("head", (x + 8.4 + k * 2.2, -3.1 + k * 0.14, z - 4.4 - k * 0.36), (x + 8.8 + k * 2.2, -3.2 + k * 0.14, z - 7.6 - k * 0.3 - (1.4 if k == 4 else 0)), 0.85, "horn", "teeth", sides=4, weight=2.0)
        if k < 5:
            c.spike("jaw", (x + 8.0 + k * 2.1, -2.7 + k * 0.14, z - 7.0 - k * 0.36), (x + 8.3 + k * 2.1, -2.8 + k * 0.14, z - 4.5 - k * 0.3), 0.75, "horn", "teeth_low", sides=4, weight=1.9)
    c.tuft("jaw", (x + 13, 0, z - 10), (x + 9, 0, z - 17), 1.7, "horn", "beard", curve=-0.2, weight=1.6)
    for l, s in SIDES:
        y = s * 3.6
        c.sweep("head", [(x + 1, y, z + 4), (x - 6, y * 1.4, z + 9), (x - 15, y * 1.9, z + 11), (x - 24, y * 2.1, z + 9), (x - 31, y * 2.0, z + 13)], [2.8, 2.6, 2.1, 1.4, 0.2], "horn", f"horn_{l}", sides=7, weight=1.6)
        c.sweep("head", [(x - 1, y * 1.5, z - 0.5), (x - 8, y * 2.0, z - 1), (x - 15, y * 2.2, z + 2.5)], [2.1, 1.6, 0.2], "horn", f"horn_low_{l}", sides=6, weight=1.5)
        c.tuft("head", (x - 2, y * 1.5, z - 3), (x - 12, y * 2.2, z - 8), 2.6, "skin", f"frill_{l}", curve=0.2, flat=0.4, weight=1.2)
    for piece in c.pieces[before:]:  # a dragon is mostly head
        for vertex in piece.data.vertices:
            vertex.co = [o + (v - o) * 1.24 for v, o in zip(vertex.co, (x, 0, z))]
    # ---- wings ----
    for l, s in SIDES:
        for bone, ra, rb in ((f"arm_{l}", 4.6, 3.4), (f"fore_{l}", 3.5, 2.7)):
            (ax, az), (bx, bz) = c.plane[bone][1:]
            ay, by = c.depths[bone]
            c.limb(bone, (ax, ay, az), (bx, by, bz), ra, rb, "back", f"wing_arm_{l}", weight=1.4)
        wrist, wy = c.plane[f"fore_{l}"][2], c.depths[f"fore_{l}"][1]
        c.tuft(f"fore_{l}", (wrist[0], wy - 0.5, wrist[1]), (wrist[0] + 9, wy - 0.5, wrist[1] + 9), 2.2, "horn", f"wing_claw_{l}", curve=-0.3, weight=1.8)
        lines = []
        for i in range(FINGERS):
            f = f"finger{i}_{l}"
            (ax, az), (bx, bz) = c.plane[f][1:]
            ay, by = c.depths[f]
            c.sweep(f, [(ax + (bx - ax) * t, ay + (by - ay) * t - 0.8, az + (bz - az) * t + 5 * math.sin(math.pi * t) * (1 - i * 0.25)) for t in (0, 0.25, 0.5, 0.75, 1.0)], [2.3, 1.9, 1.5, 1.1, 0.4], "back", f"finger{i}_{l}", weight=1.5)
            lines.append((f, [(ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t + 5 * math.sin(math.pi * t) * (1 - i * 0.25)) for t in (k / 8 for k in range(9))]))
        # The last panel ends at the body, along arm and flank
        flank = [(7 - 32 * t, s * (16 - 7 * t), 122 - 34 * math.sin(math.pi * min(t, 0.5)) - 30 * t) for t in (k / 8 for k in range(9))]
        lines.append((f"arm_{l}", flank))
        for i, ((one, p), (two, q)) in enumerate(zip(lines, lines[1:])):
            vertices, shares, faces, wide = [], [], [], 7
            for a in range(9):
                for b in range(wide):
                    v = b / (wide - 1)
                    # The free edge is cut in a bow, and the skin is full of wind
                    t = a / 8 * (1 - 0.26 * math.sin(math.pi * v) * (a / 8) ** 2)
                    k = min(int(t * 8), 7)
                    r = t * 8 - k
                    pa, qa = ([m[k][j] + (m[k + 1][j] - m[k][j]) * r for j in range(3)] for m in (p, q))
                    bow = math.sin(math.pi * v) * math.sin(math.pi * min(1.0, 0.15 + t * 0.8)) * 5.5
                    vertices.append((pa[0] + (qa[0] - pa[0]) * v, pa[1] + (qa[1] - pa[1]) * v + bow, pa[2] + (qa[2] - pa[2]) * v))
                    shares.append({one: 1 - v, two: v} if 0 < v < 1 else {one if v == 0 else two: 1.0})
            for a in range(8):
                for b in range(wide - 1):
                    n = a * wide + b
                    faces.append((n, n + 1, n + wide + 1, n + wide))
            c.mesh(vertices, faces, shares, "skin", f"web{i}_{l}", smooth=True, weight=0.9)

    # ---- fire: three plumes that take turns ----
    fx, fz = x + 22, z - 8
    for n, seed in (("a", 1), ("b", 2), ("c", 3)):
        def along(t, seed=seed):
            return fx + 5 + 74 * t, fz - 1 - 17 * t + 2.6 * math.sin(5 * t + seed * 2.1) * t

        for k in range(12):
            t = k / 11
            px, pz = along(t)
            r = 2.4 + 13 * math.sin(math.pi * min(t, 0.86) * 0.58) ** 1.1
            side = 1 if (k + seed) % 2 else -1
            wild = math.sin(seed * 2.1 + k * 1.9)
            c.ball(f"fire_{n}", (px, -3.0, pz + side * r * 0.30), (r * 0.95, r * 0.6, r * 0.86), "ember", f"smoke_{n}{k % 3}", weight=1.4)
            c.ball(f"fire_{n}", (px - 2, -7.0 - r * 0.3, pz + wild * r * 0.16), (r * 0.92, r * 0.4, r * 0.62), "fire", f"flame_{n}{k % 2}", weight=1.7)
            if t < 0.8:
                c.ball(f"fire_{n}", (px - 3, -11.0 - r * 0.4, pz + wild * r * 0.08), (r * 0.8, r * 0.3, r * 0.30), "heart", f"heart_{n}", weight=2.0)
        for k in range(13):
            t = 0.22 + 0.06 * k
            px, pz = along(t)
            side = 1 if (k + seed) % 2 else -1
            l = 17 + 9 * math.sin(seed * 1.7 + k * 2.3)
            c.tuft(f"fire_{n}", (px, -3.6, pz + side * 9 * t), (px + l, -3.6, pz + side * (9 * t + 5 + 11 * t)), 5.6, "ember" if k % 3 else "fire", f"tongue_{n}{k % 4}", curve=-0.25 * side, flat=0.5, weight=1.4)
        for k in range(9):  # what flies off
            a = seed * 1.3 + k * 2.4
            px, pz = along(0.45 + 0.07 * k)
            c.ball(f"fire_{n}", (px + 6 * math.cos(a), -6, pz + 21 * math.sin(a)), (1.5, 1.0, 1.1), "fire", f"spark_{n}{k % 3}", weight=2.2)

    # ---- sparks and smoke ----
    for i, bone in enumerate(charge):  # it draws in air, and what burns in it
        streaks(c, bone, mouth, 48 - 11 * i, 26 - 9 * i, "ember" if i == 0 else "fire", bone, 12 + 3 * i, arc=(-95, 95), r=1.1 + 0.2 * i, seed=i)
        c.ball(bone, (mouth[0] - 6, -10, mouth[2] + 1), (2.5 + 2.4 * i, 2, 2.2 + 2.0 * i), "heart" if i else "fire", bone, weight=2.0)
    for i, bone in enumerate(blaze):
        star(c, bone, (mouth[0] + 2, -16, mouth[2]), 34 - 10 * i, "fire", f"{bone}_a", points=11, seed=4 + i)
        star(c, bone, (mouth[0] + 2, -17, mouth[2]), 20 - 6 * i, "heart", f"{bone}_b", points=9, turn=11, seed=8 + i)
        streaks(c, bone, mouth, 30 + 10 * i, 46 + 16 * i, "fire", bone, 13, arc=(-80, 80), r=1.1, seed=20 + i)
    for i, bone in enumerate(smoke):
        puffs(c, bone, (mouth[0] - 2, -9, mouth[2] + 5 * i), 3 + 4 * i, 9 + 8 * i, 4.6 - 0.8 * i, "smoke", bone, 8 - i, arc=(5, 130), seed=i)
    for i, bone in enumerate(breath_out):
        puffs(c, bone, (x + 28 + 2 * i, -4, z + 1 + 4 * i), 0.5, 2 + 2.2 * i, 2.2 - 0.3 * i, "smoke", bone, 3, arc=(0, 170), seed=30 + i)
    for i, bone in enumerate(gust):  # what the wings push down
        for s in (-1, 1):
            wave(c, bone, (-26 + s * 20, 14, 24 - 9 * i), 26 + 9 * i, 3.2 - 0.7 * i, "gust", f"{bone}{s}", arc=(200 if s < 0 else 285, 255 if s < 0 else 340), squash=0.55, weight=0.8)

    # ---- how it moves ----
    def pose(front=((12, 0, 0), (19, 0, 0)), back=((-21, 0, 0), (-13, 0, 0)), at=(0.0, 0.0), hips=0.0, chest=0.0, neck=NECK, head=-10.0, jaw=0.0, wings=((0.0, 1.0), (0.0, 1.0)), visible=(), fire=1.0):
        """`neck`: where each of its bones points. `wings`: for each how far it is lifted (degrees) and how wide it is open (0 to 1)."""
        p = {"root": (-22 + at[0], 45 + at[1]), "hips": hips, "chest": chest, "jaw": jaw, "visible": visible, "scale": {n: (fire, fire) for n in visible}}
        for i, d in enumerate(neck):
            c.aim(p, f"neck_{i}", d)
        c.aim(p, "head", head)
        for (l, _), f, b, (lift, wide) in zip(SIDES, front, back, wings):
            for (px, pz, turn), upper, lower, paw, bend in ((f, "upper", "lower", "paw", -1), (b, "thigh", "shin", "hind", 1)):
                c.reach(p, f"{upper}_{l}", f"{lower}_{l}", (px, pz + (7 if paw == "paw" else 8)), bend)
                p[f"{paw}_{l}"] = 0.0
                p[f"{paw}_{l}"] = turn - c.angles(p)[f"{paw}_{l}"]
            c.aim(p, f"arm_{l}", 131 + lift * 0.8 + 18 * (1 - wide))
            c.aim(p, f"fore_{l}", 59 + lift + 46 * (1 - wide))
            for i in range(FINGERS):
                own = c.own_heading(f"finger{i}_{l}") % 360
                c.aim(p, f"finger{i}_{l}", own + lift * (1.25 + 0.1 * i) + (1 - wide) * (222 + i * 5 - own) * 0.8)
        return p

    def neck_of(bend=0.0, lean=0.0, curl=0.0):
        """`lean` turns it forward as a whole, `bend` more towards the head, `curl` pulls it into an S."""
        return [d - lean - bend * i / 5 + curl * math.cos(math.pi * i / 5) for i, d in enumerate(NECK)]

    def breath(s, wing=0.0):
        return pose(at=(0, -1.0 * s), chest=1.0 * s, neck=neck_of(bend=-3 * s, curl=3 * s), head=-10 + 2.5 * s, jaw=-2 - 3 * s, wings=((-4 * s + wing, 0.60 + 0.05 * s), (-5 * s + 8 + wing, 0.56 + 0.05 * s)))

    idle = [breath(0.5 - 0.5 * math.cos(2 * math.pi * i / 8)) for i in range(8)]
    calm = list(idle)
    show(calm, {i + 3: breath_out[i : i + 1] for i in range(4)})
    c.animate("idle", calm, [8] * 8, loop=True)

    keys = [
        idle[0],
        pose(at=(-4, -3), hips=4, chest=5, neck=neck_of(lean=-14, curl=16), head=-4, jaw=-3, wings=((8, 0.8), (16, 0.76))),
        pose(at=(-7, -4), hips=7, chest=9, neck=neck_of(lean=-30, curl=30), head=6, jaw=-4, wings=((18, 1.0), (26, 0.96))),
        pose(at=(-8, -4.4), hips=8, chest=10, neck=neck_of(lean=-34, curl=33), head=10, jaw=-6, wings=((21, 1.0), (29, 1.0))),
    ]
    blast = [pose(at=(3 + 0.8 * (i % 2), -5), hips=-3, chest=-4, neck=neck_of(lean=24, bend=20 + 2 * (i % 2), curl=-6), head=-12 + 1.5 * (i % 2), jaw=-27, wings=((-10 - 5 * (i % 2), 1.0), (-2 - 5 * (i % 2), 1.0)),
                  visible=(f"fire_{'abcacb'[i]}",), fire=(0.62, 0.95, 1.05, 1.0, 1.06, 0.8)[i]) for i in range(6)]
    after = pose(at=(1, -3), hips=-1, chest=-1, neck=neck_of(lean=12, bend=10), head=-14, jaw=-12, wings=((-3, 0.85), (5, 0.8)))
    fire = [mix(idle[0], keys[1], 0.5), keys[1], keys[2], keys[3], mix(keys[3], blast[0], 0.55), *blast, after, mix(after, idle[0], 0.6)]
    show(fire, {1: (*charge[:1], *glow[:2]), 2: (*charge[1:2], *glow[1:4]), 3: (*charge[2:], *glow[3:]), 4: (*blaze[:1], *glow[4:]), 5: (*blaze[1:], *glow), 6: glow[2:], 7: glow, 8: glow[2:], 9: glow[3:],
                11: smoke[:1], 12: smoke[1:2]})
    c.animate("fire", fire, [5, 6, 7, 10, 2, 4, 5, 5, 5, 5, 5, 8, 8], start=idle[0])

    def fly(t):
        """The stroke down is quick and wide, the one up slow with half-closed wings; the body goes against it."""
        down = math.cos(2 * math.pi * t)
        wide = 0.94 if math.sin(2 * math.pi * t) > 0 else 0.94 - 0.30 * abs(math.sin(2 * math.pi * t))
        rise = 6 * math.sin(2 * math.pi * (t - 0.12))
        return pose(front=((2, 14 + rise, -50), (7, 16 + rise, -44)), back=((-42, 10 + rise, -66), (-37, 13 + rise, -60)), at=(0, 12 + rise), hips=4, chest=4,
                    neck=neck_of(lean=26, bend=16 + 5 * down), head=-8 - 3 * down, jaw=-6, wings=((40 * down + 4, wide), (40 * down + 14, wide)))

    beat = [fly(i / 10) for i in range(10)]
    show(beat, {3: gust[:1], 4: gust[1:2], 5: gust[2:]})
    c.animate("fly", beat, [5] * 10, loop=True, wind=(-0.05, 0.015))
    return c


if __name__ == "__main__":
    run(dragon)
