"""A hollow knight on a horse that died before him: ivory plate, bare ribs, a crescent halberd, and cold fire for mane, tail and hoofs.

blender -b -P examples/horseman.py -- build/horseman
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/blender-sprites/scripts"))

from creature import Creature, heading, rotate, run, shortest  # noqa: E402
from effects import puffs, show, stages, star, streaks, wave  # noqa: E402
from poses import SIDES  # noqa: E402

RAMPS = {
    "coat": ["#211c3b", "#38365f", "#535884", "#7482ae", "#a2b6d8", "#dcedfb"],
    "hoof": ["#14111f", "#2b2740", "#4b4a68", "#7c84a4", "#b9cbe0"],
    "ivory": ["#41344a", "#7a6672", "#b09d98", "#dccfb8", "#f5edd6", "#ffffff"],
    "bone": ["#4a3b4c", "#86716f", "#bda78e", "#e4d5b2", "#fbf4dc"],
    "gold": ["#4d3029", "#8f6438", "#c99d4f", "#efd282", "#fff3bd", "#ffffff"],
    "cloth": ["#0d1c2b", "#143040", "#1c4757", "#2b6572", "#589499", "#b2dccf"],
    "seam": ["#8f6438", "#c99d4f", "#efd282", "#fff3bd"],
    "leather": ["#1e131c", "#3a242b", "#61403c", "#92684f", "#c79a70"],
    "steel": ["#27304e", "#48608a", "#7a9ac0", "#b2d1e6", "#e6f8ff", "#ffffff"],
    "mail": ["#1a1a2c", "#33364f", "#565d7c", "#8791ac", "#c1cde0"],
    "dark": ["#0a0814", "#0a0814", "#151226", "#151226"],
    "deep": ["#2348b8", "#2c69d6", "#3f94ee", "#6cc6fa"],
    "flame": ["#4cb6f6", "#74d6fd", "#a5efff", "#d6fdff"],
    "core": ["#dcfbff", "#f4ffff", "#ffffff", "#ffffff"],
    "mist": ["#3b4f86", "#5673b0", "#86a8d8", "#bfdcf4"],
}
FIRE = ("deep", "flame", "core")
NECK = (48, 56, 44)
FACE = -52
GRIP = (14, -30, 103)  # where the near hand holds the shaft
STAGES = 4


def horseman():
    c = Creature("horseman", (400, 298), RAMPS, ground=24, center_x=20)
    c.glowing = (*FIRE, "mist")
    c.wear = 0.17
    c.fur = {"coat": 0.13}
    c.textures = {"ivory": ("scratches", 1.0, 0.35), "steel": ("scratches", 1.0, 0.4), "cloth": ("grain", 1.6, 0.18), "mail": ("scales", 2.6, 0.45), "bone": ("cracks", 6.0, 0.35)}
    bones = {"hips": (None, (-36, 0, 80), (-8, 0, 82)), "chest": ("hips", (-8, 0, 82), (22, 0, 84))}
    at = (24, 0, 85)
    for i, (d, long) in enumerate(zip(NECK, (17, 16, 14))):
        dx, dz = rotate(long, 0, d)
        to = (at[0] + dx, 0, at[2] + dz)
        bones[f"neck_{i}"] = (f"neck_{i - 1}" if i else "chest", at, to)
        at = to
    poll = at

    def face(along, up, y=0.0):
        """A point of the head: `along` from the poll to the muzzle, `up` out of the forehead."""
        dx, dz = rotate(along, up, FACE)
        return poll[0] + dx, y, poll[2] + dz

    bones["head"] = ("neck_2", poll, face(40, 0))
    bones["jaw"] = ("head", face(9, -7), face(36, -8))
    for l, s in SIDES:
        y = s * 9.5
        bones[f"ear_{l}"] = ("head", face(-1, 4, s * 4), face(-13, 8, s * 5))
        bones[f"upper_{l}"] = ("chest", (16, y, 84), (23, y, 35))
        bones[f"cannon_{l}"] = (f"upper_{l}", (23, y, 35), (23.5, y, 12))
        bones[f"hoof_{l}"] = (f"cannon_{l}", (23.5, y, 12), (29, y, 4))
        bones[f"thigh_{l}"] = ("hips", (-34, y, 77), (-21, y, 55))
        bones[f"gaskin_{l}"] = (f"thigh_{l}", (-21, y, 55), (-45, y, 37))
        bones[f"shank_{l}"] = (f"gaskin_{l}", (-45, y, 37), (-43, y, 12))
        bones[f"hind_{l}"] = (f"shank_{l}", (-43, y, 12), (-37.5, y, 4))
    # The rider: `seat` is a lever that lifts him out of the saddle, `stirrup` tells the boot where to be
    bones["seat"] = ("chest", (-16, 0, 100), (-1, 0, 102))
    bones["pelvis"] = ("seat", (-1, 0, 102), (-1, 0, 111))
    bones["torso"] = ("pelvis", (-1, 0, 111), (0, 0, 122))
    bones["breast"] = ("torso", (0, 0, 122), (2, 0, 139))
    bones["helm"] = ("breast", (2.5, 0, 142), (3.5, 0, 163))
    for l, s in SIDES:
        deep = GRIP[1] if s < 0 else -8
        bones[f"arm_{l}"] = ("breast", (1, s * 17, 135), (-4, s * 19, 116))
        bones[f"forearm_{l}"] = (f"arm_{l}", (-4, s * 19, 116), (GRIP[0], deep, GRIP[2]))
        bones[f"hand_{l}"] = (f"forearm_{l}", (GRIP[0], deep, GRIP[2]), (GRIP[0] + 16, deep, GRIP[2]))
        bones[f"leg_{l}"] = ("pelvis", (1, s * 9, 103), (20, s * 18, 92))
        bones[f"greave_{l}"] = (f"leg_{l}", (20, s * 18, 92), (12, s * 20, 67))
        bones[f"boot_{l}"] = (f"greave_{l}", (12, s * 20, 67), (23, s * 20, 63))
        bones[f"stirrup_{l}"] = ("chest", (12, s * 20, 67), (12, s * 20, 60))
    # Two bones that find their way back to one place, so that what hangs on `ground` stays where it is while the horse moves
    bones["rail_0"] = ("hips", (-36, 0, 80), (74, 0, 200))
    bones["rail_1"] = ("rail_0", (74, 0, 200), (184, 0, 80))
    bones["ground"] = ("rail_1", (184, 0, 80), (184, 0, 90))

    # ---- what hangs and what burns ----
    c.chain(bones, "banner", "breast", [(-17, 7, 184), (-31, 7, 184), (-45, 7, 183), (-59, 7, 181), (-73, 7, 178), (-87, 7, 174)], stiffness=0.05, gravity=(0, -0.13), drag=0.84, limits=(-24, 58))
    c.chain(bones, "trapper", "hips", [(-33, -4, 97), (-35, -15, 90), (-37, -18.5, 79), (-40, -19.5, 68), (-43, -20, 57)], stiffness=0.06, gravity=(0, -0.14), limits=(-15, 18))
    c.chain(bones, "bard", "chest", [(22, -4, 98), (25, -14, 88), (27, -18, 76), (27, -19, 64), (25, -19, 51)], stiffness=0.06, gravity=(0, -0.14), limits=(-45, 22))
    c.chain(bones, "lantern", "chest", [(-17, -22, 95), (-18, -22, 85), (-18, -22, 68)], stiffness=0.02, gravity=(0, -0.2), drag=0.93, limits=(-60, 60))
    burning = []
    for name, parent, points, pull, will, *low in (
        ("tail", "hips", [(-49, 0, 88), (-60, 0, 91), (-71, 0, 86), (-80, 0, 76), (-87, 0, 64), (-93, 0, 51), (-100, 0, 40)], (-0.01, -0.015), 0.10, 16),
        ("plume", "helm", [(-1, 0, 160), (-7, 0, 170), (-16, 0, 176), (-27, 0, 178)], (-0.03, 0.05), 0.10),
        *((f"mane_{k}", f"neck_{min(k // 2, 2)}", None, (-0.02, 0.035), 0.12) for k in range(6)),
        *((f"heat_{n}_{l}", f"{n}_{l}", None, (-0.02, 0.10), 0.05) for l, _ in SIDES for n in ("hoof", "hind")),
    ):
        if name.startswith("mane"):
            k = int(name[-1])
            _, a, b = bones[parent]
            t, back = (k % 2) * 0.5 + 0.25, (13.5, 12, 11, 10, 9, 8)[k]
            ox, oz = rotate(back, 0, NECK[k // 2] + 90)
            x, z = a[0] + (b[0] - a[0]) * t + ox, a[2] + (b[2] - a[2]) * t + oz
            y = -3.0 if k % 2 else 2.0
            points = [(x, y, z), (x - 9, y, z + 8), (x - 20, y, z + 13), (x - 33, y, z + 14)]
        elif name.startswith("heat"):
            x, y, z = bones[parent][1]
            points = [(x - 1, y, z - 6), (x - 7, y, z - 1), (x - 13, y, z + 7), (x - 17, y, z + 16)]
        c.chain(bones, name, parent, points, stiffness=will, gravity=pull, drag=0.80, limits=(-100, 100), floor=low[0] if low else 0.5)
        burning.append(name)
    alive = [[] for _ in range(STAGES)]
    for name in burning:
        for b in c.chains[name]["bones"]:
            for i in range(STAGES):
                bones[f"{b}_s{i}"] = (b, *bones[b][1:])
                alive[i].append(f"{b}_s{i}")
    for n, parent, place in (("eye", "head", face(11, 3, -7)), ("lamp", "lantern_1", (-18, -22, 72)), ("ember", "chest", (-14, 0, 76)), ("rune", "hand_near", (76, -30, 95))):
        for i, b in enumerate(stages(bones, n, parent, place, STAGES)):
            alive[i].append(b)
    breath = stages(bones, "breath", "head", face(42, -2, -4), 4)
    neigh = stages(bones, "neigh", "head", face(38, -6, -6), 3)
    gather = [b for l, _ in SIDES for b in stages(bones, f"gather_{l}", f"hoof_{l}", (27, -14, 4), 3)]
    spark, cut = stages(bones, "spark", "ground", (110, -34, 4), 4), stages(bones, "cut", "ground", (60, -30, 100), 4)
    slam, dust = stages(bones, "slam", "ground", (44, -30, 0), 5), stages(bones, "dust", "ground", (40, -30, 0), 3)
    prints, rush = stages(bones, "prints", "ground", (0, 0, 0), 8), stages(bones, "rush", "ground", (0, 0, 80), STAGES)
    lance = stages(bones, "lance", "hand_near", (GRIP[0] + 100, GRIP[1], GRIP[2]), STAGES)
    c.skeleton(bones)
    c.loose = ("hand_near",)
    c.hidden = (*(b for stage in alive for b in stage), *breath, *neigh, *gather, *spark, *cut, *slam, *dust, *prints, *rush, *lance)

    def kind(bone):
        """The stages of an effect are never seen together and share their groups."""
        return bone.rsplit("_", 1)[0]

    def fire(knots, names, r, phase, group, wild=1.0, y=0.0, layers=FIRE, weight=1.2, flat=0.45, over=1):
        """A flame along a line of points, one bone for each part of it. It licks: four phases of a quarter make a whole."""
        n, m, sides = len(names), 11, 8

        def on(s):
            j = min(int(s * n), n - 1)
            a, b = knots[j], knots[j + 1]
            return [p + (q - p) * (s * n - j) for p, q in zip(a, b)], heading((a[0], a[2]), (b[0], b[2])) + 90

        for layer, material in enumerate(layers):
            wide, long = ((1.0, 1.0), (0.64, 0.80), (0.32, 0.56))[layer]
            vertices, shares, faces = [], [], []
            for f in range(m):
                t = f / (m - 1)
                s = t * long
                (x, py, z), side = on(s)
                off = wild * r * (0.25 + 0.95 * s) * math.sin(2 * math.pi * (1.15 * s - phase)) * min(1.0, s * 5)
                full = ((t + 0.10) / 0.38) ** 0.6 if t < 0.28 else ((1 - t) / 0.72) ** 0.85
                size = max(r * wide * full * (1 + 0.24 * math.sin(2 * math.pi * (2 * s - phase + 0.3))), 0.03)
                dx, dz = rotate(1, 0, side)
                place = max(0.0, min(n - 1.0, s * n - 0.5))
                k = min(int(place), max(n - 2, 0))
                w = place - k
                for e in range(sides):
                    a = 2 * math.pi * e / sides
                    out = off + size * math.cos(a)
                    vertices.append((x + dx * out, py + y - over * layer * (1.0 + 0.2 * r) + size * flat * math.sin(a), z + dz * out))
                    shares.append({names[k]: 1 - w, names[k + 1]: w} if n > 1 and names[k] != names[k + 1] else {names[k]: 1.0})
            for f in range(m - 1):
                for e in range(sides):
                    a, b = f * sides + e, f * sides + (e + 1) % sides
                    faces.append((a, b, b + sides, a + sides))
            faces += [tuple(range(sides)), tuple(range((m - 1) * sides, m * sides))]
            shares[0] = {names[0]: 1.0}
            c.mesh(vertices, faces, shares, material, f"{group}_{layer}", smooth=True, weight=weight + 0.25 * layer)
        rise = phase % 1.0  # what flies off its tip
        (x, py, z), side = on(1.0)
        dx, dz = rotate(r * (0.4 + 3.2 * rise), 0.5 * r * math.sin(7 * phase), side - 90)
        c.ball(names[-1], (x + dx, py + y - 1, z + dz), (min(1.7, r * 0.26) * (1.1 - rise),) * 3, layers[min(1, len(layers) - 1)], f"{group}_off", weight=1.9)

    def lick(bone, foot, high, r, phase, group, lean=0.0, **more):
        """A flame that stands on one bone."""
        x, y, z = foot
        fire([(x, y, z), (x + lean * 0.4, y, z + high * 0.5), (x + lean, y, z + high)], [bone, bone], r, phase, group, **more)

    # ---- the horse: body, and ribs with a fire behind them ----
    c.ball("hips", (-35, 0, 80), (16, 13.5, 15), "coat", "body", tilt=-10)
    c.limb("hips", (-32, 0, 90), (-8, 0, 91), 7.5, 7.0, "coat", "body")
    c.limb("chest", (-10, 0, 91), (12, 0, 93), 7.0, 8.0, "coat", "body")
    c.ball("chest", (15, 0, 78), (17, 13.5, 21), "coat", "body", tilt=8)
    c.ball("chest", (26, 0, 74), (10, 11, 13), "coat", "breast_horse", tilt=-15)
    c.limb("chest", (6, 0, 59), (-10, 0, 61), 5.5, 4.0, "coat", "belly", flat=1.3)
    c.limb("hips", (-10, 0, 61), (-26, 0, 66), 4.0, 5.0, "coat", "belly", flat=1.3)
    c.ball("chest", (-12, 1.5, 76), (15, 9.5, 15), "dark", "hollow", weight=0.8)
    for i in range(6):
        x0, line = -26.5 + 5.6 * i, []
        for k in range(8):
            a = math.radians(14 + 132 * k / 7)
            line.append((x0 + 1.5 - 5.0 * math.sin(a), -15.5 * math.sin(a) * (0.92 + 0.02 * i), 76 + (18 + 0.4 * i) * math.cos(a)))
        c.sweep("chest" if i > 1 else "hips", line, [1.9, 2.0, 2.0, 1.9, 1.8, 1.6, 1.4, 1.0], "bone", f"rib_{i}", sides=7, weight=1.45)
    for i in range(STAGES):
        for k, (x, high) in enumerate(((-21, 15), (-13, 20), (-5, 16))):
            lick(f"ember_{i}", (x, -9.5, 64), high, 4.4, i / STAGES + 0.37 * k, f"ember_{k}", lean=-2, flat=0.25, weight=1.1)
    # Neck, thick at the shoulder and arched at the poll
    radii = ((15.5, 12.6), (12.6, 10.4), (10.4, 8.6))
    for i, (ra, rb) in enumerate(radii):
        _, a, b = c.plane[f"neck_{i}"]
        c.limb(f"neck_{i}", (a[0], 0, a[1]), (b[0], 0, b[1]), ra, rb, "coat", "neck", flat=0.62, weight=1.02)
    c.limb("neck_0", (30, -6.5, 80), (41, -5.5, 99), 3.2, 2.4, "coat", "neck_cord", weight=1.05)
    c.limb("neck_1", (41, -5.5, 99), (51, -4.8, 111), 2.4, 2.0, "coat", "neck_cord", weight=1.05)
    for k in range(8):  # plates over the crest, each under the one before it
        i = min(int(k / 2.67), 2)
        _, a, b = c.plane[f"neck_{i}"]
        t = min(1.0, max(0.0, k / 2.67 - i))
        r = radii[i][0] + (radii[i][1] - radii[i][0]) * t
        d = NECK[i]
        ox, oz = rotate(r * 0.52, 0, d + 90)
        x, z = a[0] + (b[0] - a[0]) * t + ox, a[1] + (b[1] - a[1]) * t + oz
        c.plated(f"neck_{i}", (x, 0, z), (4.0, r * 0.62 + 1.6, r * 0.66), "ivory", f"crinet_{k}", tilt=d + 10, sides=10, rows=6, weight=1.3)
        ex, ez = rotate(3.0, 0, d)
        c.ring(f"neck_{i}", (x + ex, 0, z + ez), r * 0.60, 0.75, "gold", f"crinet_rim_{k}", axis=(*rotate(1, 0, d + 10)[:1], 0, rotate(1, 0, d + 10)[1]), squash=1.02, weight=1.6)
    # Head
    c.ball("head", face(5, -1), (8.6, 6.6, 8.2), "coat", "head", tilt=FACE, weight=1.1)
    c.ball("head", face(10, -6.5), (9.0, 5.8, 7.6), "coat", "jowl", tilt=FACE, weight=1.12)
    c.limb("head", face(8, 0.5), face(33, 0.4), 6.9, 4.5, "coat", "head", flat=0.82, weight=1.1)
    c.ball("head", face(35.5, -0.6), (5.2, 4.9, 5.2), "coat", "muzzle", tilt=FACE, weight=1.2)
    c.ball("head", face(37.0, 1.4, -4.2), (1.9, 1.0, 1.4), "dark", "nostril", tilt=FACE + 40, weight=2.6)
    c.limb("jaw", face(11, -9.5), face(33, -8.0), 4.4, 2.7, "coat", "jaw", flat=0.8, weight=1.1)
    c.ball("jaw", face(35, -7.6), (3.4, 3.4, 2.7), "coat", "jaw", tilt=FACE, weight=1.1)
    c.limb("head", face(22, -4.8, -2.6), face(36.5, -4.9, -2.4), 1.3, 1.2, "dark", "bite", weight=1.3)
    for k in range(6):
        c.limb("head", face(23.5 + 2.4 * k, -3.4, -4.0), face(23.5 + 2.4 * k, -5.4, -4.0), 0.85, 0.6, "bone", f"teeth_{k % 2}", weight=1.9)
        if k < 5:
            c.limb("jaw", face(25 + 2.2 * k, -7.6, -3.0), face(25 + 2.2 * k, -6.0, -3.0), 0.8, 0.6, "bone", f"teeth_low_{k % 2}", weight=1.8)
    c.ball("head", face(12.5, 1.8, -6.2), (3.6, 1.6, 2.7), "dark", "socket", tilt=FACE + 14, weight=1.9)
    c.ball("head", face(12.6, 1.8, -7.6), (2.0, 0.8, 1.3), "core", "eye", tilt=FACE + 20, weight=4.0)
    for i in range(STAGES):
        fire([face(12, 2.2, -8), face(6, 5.5, -8.6), face(-3, 10, -9)], [f"eye_{i}"] * 2, 1.9, i / STAGES, "eye_fire", layers=("flame", "core"), weight=2.4)
    for l, s in SIDES:
        c.spike(f"ear_{l}", face(1, 4, s * 4.4), face(-13, 8.5, s * 6), 3.4, "coat", f"ear_{l}", sides=6, flat=0.6, weight=1.35)
    # Its mask: brow, nose and cheek, a rim of gold, and the horn
    c.plated("head", face(7, 4.4), (9.0, 7.2, 4.6), "ivory", "mask_brow", tilt=FACE - 4, sides=10, rows=6, weight=1.4)
    c.limb("head", face(14, 4.0), face(31, 3.4), 4.4, 2.7, "ivory", "mask_nose", smooth=False, flat=1.15, weight=1.35)
    c.limb("head", face(15, 7.8), face(33, 6.0), 1.1, 0.8, "gold", "mask_ridge", weight=1.8)
    c.limb("head", face(15.5, 1.4, -5.6), face(30, 1.4, -4.4), 0.8, 0.7, "gold", "mask_rim", weight=1.7)
    c.plated("head", face(10, -7.2, -5.0), (6.6, 2.4, 5.2), "ivory", "mask_cheek", tilt=FACE, sides=8, rows=5, weight=1.35)
    c.ball("head", face(10, -7.0, -7.6), (2.0, 0.9, 2.0), "gold", "mask_boss", weight=1.9)
    c.limb("head", face(4, 3.6, -6.6), face(11, 5.4, -6.8), 1.1, 0.9, "gold", "mask_lid", weight=1.9)
    horn = [face(8, 7), face(9, 13), face(8.5, 20), face(6, 28), face(2, 36)]
    c.sweep("head", horn, [3.2, 2.7, 2.1, 1.3, 0.1], "bone", "horn", sides=7, weight=1.6)
    for k in range(4):
        a, b = horn[0 if k < 2 else 1], horn[1 if k < 2 else 2]
        t = (k % 2) * 0.5 + 0.2
        c.ring("head", tuple(p + (q - p) * t for p, q in zip(a, b)), 2.9 - 0.3 * k, 0.5, "gold", "horn_ring", axis=tuple(q - p for p, q in zip(a, b)), sides=10, weight=1.8)
    # Bridle: from the bit to the saddle
    c.ring("head", face(28, -1.6), 5.2, 0.7, "leather", "strap", axis=(*rotate(1, 0, FACE)[:1], 0, rotate(1, 0, FACE)[1]), squash=0.95, weight=1.6)
    c.ring("head", face(30, -4.6, -5.2), 1.7, 0.6, "gold", "bit", axis=(0, 1, 0), sides=10, weight=1.9)
    a, b = face(29, -6, -5.6), (17, -8, 108)
    line = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 5 * math.sin(math.pi * t), a[2] + (b[2] - a[2]) * t - 15 * math.sin(math.pi * t)) for t in (k / 10 for k in range(11))]
    ring = [(line[i][0], line[i][1] + 0.9 * math.cos(q), line[i][2] + 0.9 * math.sin(q)) for i in range(11) for q in (0.0, 2.1, 4.2)]
    c.mesh(ring, [(i * 3 + e, i * 3 + (e + 1) % 3, i * 3 + 3 + (e + 1) % 3, i * 3 + 3 + e) for i in range(10) for e in range(3)],
           [{"head": 1 - i / 10, "chest": i / 10} if i else {"head": 1.0} for i in range(11) for _ in range(3)], "leather", "rein", weight=1.7)
    # Legs
    for l, s in SIDES:
        y = s * 9.5
        c.ball(f"upper_{l}", (17, y + s * 1.0, 74), (9.5, 7.0, 15.5), "coat", f"fore_{l}", tilt=12, weight=1.1)
        c.limb(f"upper_{l}", (17, y, 64), (22, y, 41), 8.4, 4.5, "coat", f"fore_{l}", weight=1.1)
        c.limb(f"upper_{l}", (12, y, 63), (20, y, 46), 4.8, 3.0, "coat", f"fore_{l}", weight=1.1)
        c.ball(f"upper_{l}", (23.2, y, 35.5), (4.9, 4.6, 5.6), "coat", f"fore_{l}", weight=1.1)
        c.limb(f"cannon_{l}", (23.6, y, 33), (24.0, y, 15), 3.5, 2.9, "coat", f"fore_{l}", weight=1.1)
        c.limb(f"cannon_{l}", (20.9, y, 31), (21.4, y, 15), 1.7, 1.8, "coat", f"fore_{l}", weight=1.1)
        c.ball(f"cannon_{l}", (23.2, y, 12.4), (4.1, 3.9, 4.1), "coat", f"fore_{l}", weight=1.1)
        c.ball(f"thigh_{l}", (-34, y + s * 0.5, 74), (15, 8.5, 17), "coat", f"back_{l}", tilt=-24, weight=1.1)
        c.limb(f"thigh_{l}", (-31, y, 72), (-22.5, y, 57), 12.5, 8.2, "coat", f"back_{l}", weight=1.1)
        c.limb(f"gaskin_{l}", (-23, y, 55), (-42, y, 40), 8.0, 4.0, "coat", f"back_{l}", weight=1.1)
        c.limb(f"gaskin_{l}", (-32, y, 55), (-48.5, y, 42), 3.0, 2.0, "coat", f"back_{l}", weight=1.1)  # the sinew of the heel
        c.ball(f"shank_{l}", (-44.6, y, 37.5), (4.8, 4.4, 5.6), "coat", f"back_{l}", tilt=-20, weight=1.1)
        c.limb(f"shank_{l}", (-45, y, 38), (-49.4, y, 43.5), 3.0, 1.9, "coat", f"back_{l}", weight=1.1)
        c.limb(f"shank_{l}", (-44, y, 34), (-42.8, y, 15), 3.8, 3.0, "coat", f"back_{l}", weight=1.1)
        c.limb(f"shank_{l}", (-46.8, y, 33), (-45.4, y, 15), 1.8, 1.8, "coat", f"back_{l}", weight=1.1)
        c.ball(f"shank_{l}", (-43.2, y, 12.4), (4.2, 3.9, 4.2), "coat", f"back_{l}", weight=1.1)
        for n, x, part in (("hoof", 23.5, "fore"), ("hind", -43, "back")):
            c.limb(f"{n}_{l}", (x, y, 11.5), (x + 3.6, y, 6.6), 3.3, 3.5, "coat", f"{part}_{l}", weight=1.1)
            c.sweep(f"{n}_{l}", [(x + 2.6, y, 8.0), (x + 3.6, y, 5.6), (x + 5.4, y, 1.4), (x + 5.8, y, 0.1)], [3.6, 4.7, 6.2, 6.3], "hoof", f"{n}_{l}", sides=10, smooth=False, flat=0.9, weight=1.35)
            c.ring(f"{n}_{l}", (x + 3.2, y, 7.0), 4.2, 0.75, "gold", f"{n}_band_{l}", axis=(0.45, 0, 1), weight=1.7)
        # Knee and shin plates, a thorn at the hock
        c.plated(f"upper_{l}", (25.0, y + s * 0.6, 37.5), (4.6, 5.0, 6.2), "ivory", f"knee_{l}", sides=8, rows=6, weight=1.4)
        c.spike(f"upper_{l}", (27.6, y, 38), (33.5, y, 42), 1.9, "gold", f"knee_thorn_{l}", weight=1.7)
        for k in range(3):
            c.plated(f"cannon_{l}", (25.4, y + s * 0.5, 29.5 - 4.6 * k), (3.5, 4.0, 3.4), "ivory", f"shin_{k}_{l}", sides=8, rows=4, weight=1.35)
        c.plated(f"gaskin_{l}", (-25, y + s * 4.0, 57), (6.4, 4.8, 7.2), "ivory", f"stifle_{l}", tilt=30, weight=1.35)
        c.ring(f"gaskin_{l}", (-25, y + s * 6.4, 57), 4.4, 0.7, "gold", f"stifle_rim_{l}", axis=(0.2, 1, 0), squash=1.15, weight=1.7)
        c.spike(f"shank_{l}", (-48, y, 42), (-55, y, 49), 2.0, "bone", f"hock_{l}", weight=1.6)
        for k in range(3):
            c.plated(f"shank_{l}", (-42.0 + 0.3 * k, y + s * 0.5, 30.5 - 4.8 * k), (3.7, 4.2, 3.6), "ivory", f"splint_{k}_{l}", sides=8, rows=4, weight=1.35)
    # Plate on the croup and before the chest
    for k in range(4):
        x, z = -26 - 7.0 * k, 96.0 - 0.5 * k * k
        c.plated("hips", (x, 0, z - 4.0), (6.0, 14.5 - 0.8 * k, 7.6), "ivory", f"crupper_{k}", tilt=8 + 9 * k, sides=10, rows=6, weight=1.3)
        c.tuft("hips", (x, -1, z + 2.5), (x - 8, -1, z + 9.5 - k), 1.9, "gold", f"crupper_thorn_{k}", curve=0.2, weight=1.7)
    for k in range(3):
        c.plated("chest", (31.5 - 1.2 * k * k, 0, 85 - 7.5 * k), (6.6, 13.0 - 1.0 * k, 6.0), "ivory", f"peytral_{k}", tilt=-26 + 12 * k, sides=10, rows=6, weight=1.25)
    c.ball("chest", (37.5, -2.5, 80), (2.4, 3.4, 3.4), "gold", "boss", weight=1.9)
    c.ball("chest", (39.2, -3.0, 80), (1.2, 1.8, 1.8), "flame", "boss_gem", weight=2.6)

    def drape(name, top, bottom, torn, fold, group, width=1.1, weight=1.15):
        """Cloth with a hem of gold along both sides."""
        c.cloth(name, top, bottom, "cloth", group, torn=torn, fold=fold, rows=3, weight=weight)
        for n, i in (("a", 0), ("b", -1)):
            (a, y0), (b, y1) = top[i], bottom[i]
            inward = width if i == 0 else -width
            c.cloth(name, [(a, y0 - 0.9), (a + inward, y0 - 1.1)], [(b, y1 - 0.9), (b + inward, y1 - 1.1)], "gold", f"{group}_hem_{n}", torn=(torn[i], torn[i]), fold=0.0, rows=3, weight=1.7)

    drape("trapper", [(-15, 7), (-10, 1), (-5, 0), (0, 0), (5, 0), (10, 0)], [(-19, 6), (-12, 0), (-5, -1), (2, -1.5), (9, -1), (16, 0)], (0.34, 0.30, 0.0, 0.24, 0.06, 0.40), 2.0, "trapper")
    drape("bard", [(-9, 0), (-4, 0), (1, 0), (6, 1), (10, 3), (13, 7)], [(-15, -1), (-8, -1), (0, -1), (7, 0), (13, 3), (18, 8)], (0.42, 0.10, 0.26, 0.0, 0.20, 0.08), 2.0, "bard")

    # ---- saddle and lantern ----
    c.limb("chest", (-13, 0, 97), (12, 0, 98), 5.6, 5.4, "leather", "saddle", flat=2.3, weight=1.2)
    c.plated("chest", (-17, 0, 105), (3.4, 11, 9.5), "ivory", "cantle", tilt=14, weight=1.3)
    c.ring("chest", (-18.4, 0, 106), 8.4, 0.8, "gold", "cantle_rim", axis=(1, 0, 0.25), squash=1.2, weight=1.6)
    c.plated("chest", (17, 0, 104), (3.2, 7, 7.5), "ivory", "pommel", tilt=-14, weight=1.3)
    c.ball("chest", (18, 0, 112), (2.4, 2.4, 2.4), "gold", "pommel_knob", weight=1.7)
    c.limb("chest", (-16, -14, 97), (-17, -21.5, 95.5), 1.3, 1.1, "gold", "hook", weight=1.7)
    for k in range(4):
        c.ring("lantern_0", (-17.2 - 0.25 * k, -22, 94 - 2.5 * k), 1.35, 0.5, "gold", f"link_{k % 2}", axis=(0, 1, 0) if k % 2 else (1, 0.4, 0), sides=8, weight=1.8)
    c.spike("lantern_1", (-18, -22, 80.5), (-18, -22, 86.5), 5.6, "gold", "lamp_roof", sides=6, weight=1.6)
    c.limb("lantern_1", (-18, -22, 66.5), (-18, -22, 67.2), 4.8, 4.8, "gold", "lamp_foot", smooth=False, flat=1.0, weight=1.5)
    c.ball("lantern_1", (-18, -20, 73.6), (4.2, 2.0, 6.0), "dark", "lamp_back", weight=1.0)
    for dx in (-4.4, 0.0, 4.4):
        c.limb("lantern_1", (-18 + dx, -25.8 + abs(dx) * 0.5, 68), (-18 + dx, -25.8 + abs(dx) * 0.5, 80), 0.6, 0.6, "gold", "lamp_bar", weight=1.7)
    for i in range(STAGES):
        lick(f"lamp_{i}", (-18, -23, 68.5), 11, 3.4, i / STAGES + 0.2, "lamp_fire", flat=0.2, weight=1.6)

    # ---- the rider ----
    c.ball("pelvis", (-1, 0, 104), (8.5, 10.5, 6.5), "mail", "mail")
    c.limb("torso", (-1, 0, 109), (0, 0, 121), 7.0, 7.8, "mail", "mail", flat=1.15)
    c.ring("torso", (-0.6, 0, 112), 8.2, 1.5, "leather", "belt", squash=1.12, weight=1.5)
    c.plated("torso", (7.2, -4.5, 112), (2.4, 2.8, 2.8), "gold", "buckle", weight=1.9)
    c.plated("breast", (1.4, 0, 128.5), (11.0, 13.0, 12.0), "ivory", "cuirass", tilt=-4, sides=12, rows=7, weight=1.1)
    c.limb("breast", (10.8, -3, 121), (11.0, -3, 134), 1.0, 1.2, "gold", "keel", weight=1.7)
    c.ring("breast", (0.6, 0, 119.6), 9.3, 0.95, "gold", "cuirass_rim", axis=(-0.06, 0, 1), squash=1.12, weight=1.7)
    for k in range(3):
        c.plated("torso", (0.4, 0, 117.5 - 3.3 * k), (9.0 + 0.3 * k, 10.6 + 0.4 * k, 2.4), "ivory", f"fauld_{k}", sides=12, rows=4, weight=1.2)
    c.ring("breast", (2.2, 0, 138.8), 8.0, 2.0, "ivory", "gorget", axis=(0.12, 0, 1), squash=1.05, weight=1.35)
    c.ring("breast", (2.4, 0, 140.8), 7.2, 0.8, "gold", "gorget_rim", axis=(0.12, 0, 1), squash=1.05, weight=1.8)
    c.limb("helm", (2.6, 0, 140), (2.8, 0, 146), 4.4, 3.8, "flame", "throat", weight=1.2)
    # An empty helm: a slit, a brow of gold, and the moon it wears
    c.sweep("helm", [(3.2, 0, 144.4), (3.3, 0, 146.5), (3.4, 0, 153), (3.2, 0, 159), (2.6, 0, 164), (2.2, 0, 166.4)], [7.4, 8.2, 8.6, 8.2, 5.4, 1.4], "ivory", "helm", sides=10, smooth=False, flat=0.92, weight=1.15)
    c.ring("helm", (3.2, 0, 145.4), 8.0, 0.8, "gold", "helm_rim", squash=0.93, weight=1.7)
    c.limb("helm", (2.6, -8.0, 156.4), (12.2, -2.6, 152.6), 1.8, 1.7, "dark", "slit", weight=2.0)
    c.limb("helm", (12.2, -2.6, 152.6), (11.8, 3.5, 153.6), 1.7, 1.5, "dark", "slit", weight=2.0)
    c.limb("helm", (5.4, -8.2, 155.0), (9.4, -6.0, 153.4), 1.0, 1.3, "flame", "glare", weight=3.4)
    c.ball("helm", (12.4, -3.4, 152.8), (1.0, 1.0, 0.9), "flame", "glare", weight=3.4)
    c.limb("helm", (1.8, -8.6, 159.4), (12.8, -2.8, 155.2), 1.2, 1.2, "gold", "helm_brow", weight=1.9)
    c.limb("helm", (12.4, -1.8, 157.6), (12.0, -1.8, 146.2), 0.95, 0.8, "gold", "helm_keel", weight=1.8)

    def moon(at, r, middle, half, wide, power=0.8, n=20):
        """The outline of a crescent: its thickest place looks to `middle`, its horns are `half` degrees away."""
        outer, inner = [], []
        for i in range(n + 1):
            t = i / n
            a = middle - half + 2 * half * t
            for line, far in ((outer, r), (inner, r - wide * math.sin(math.pi * t) ** power)):
                dx, dz = rotate(far, 0, a)
                line.append((at[0] + dx, at[1] + dz))
        return outer, inner

    outer, inner = moon((2.6, 178.5), 14.5, -90, 118, 7.0)
    middle = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(outer, inner)]
    c.plate("helm", outer + inner[::-1][1:-1], -1.0, "gold", "crest", ridge=middle[2:-2:2], thick=1.6, weight=1.7)
    # Banner: a pole at his back, and his sign on the cloth
    c.limb("breast", (-10, 6, 118), (-18, 7, 194), 1.4, 1.2, "leather", "pole", weight=1.5)
    c.spike("breast", (-18, 7, 193), (-19.4, 7, 205), 2.4, "gold", "pole_tip", sides=4, weight=1.7)
    c.ball("breast", (-17.9, 7, 193), (2.1, 2.1, 1.6), "gold", "pole_ball", weight=1.8)
    c.ball("breast", (-11.5, 6, 131), (2.4, 2.4, 3.2), "gold", "pole_shoe", weight=1.5)
    # Across this chain, positive is down
    drape("banner", [(-7, 0), (-2, 0.8), (4, 0), (10, -0.8), (16, 0)], [(-6, 0), (-1, 1.5), (4, 0), (9, -1.5), (14, 0)], (0.20, 0.0, 0.34, 0.05, 0.26), 2.2, "banner", weight=1.1)
    joints = c.chains["banner"]["bones"]
    axis = [c.plane[joints[0]][1]] + [c.plane[b][2] for b in joints]

    def sewn(line, wide, group):
        """A stitch on the banner: `line` of (along, up) from the middle of the sign."""
        vertices, shares = [], []
        for n, (along, up) in enumerate(line):
            (ax, az), (bx, bz) = line[max(n - 1, 0)], line[min(n + 1, len(line) - 1)]
            size = math.dist((ax, az), (bx, bz))
            for e in (-0.5, 0.5):
                v = (0.36 + (along - (bz - az) / size * wide * e) / 73) * len(joints)
                j = min(int(v), len(joints) - 1)
                x, z = (axis[j][k] + (axis[j + 1][k] - axis[j][k]) * (v - j) for k in (0, 1))
                dx, dz = rotate(4.5 - up - (bx - ax) / size * wide * e, 0, c.own_heading(joints[j]) + 90)
                vertices.append((x + dx, 2.2, z + dz))
                k = max(0, min(int(v - 0.5), len(joints) - 2))
                w = max(0.0, min(1.0, v - 0.5 - k))
                shares.append({joints[k]: 1 - w, joints[k + 1]: w})
        shares[0] = {next(iter(shares[0])): 1.0}
        c.mesh(vertices, [(2 * n, 2 * n + 1, 2 * n + 3, 2 * n + 2) for n in range(len(line) - 1)], shares, "seam", group, weight=2.0)

    # His sign: a wheel that broke, one piece of it falling out
    around = lambda r, a, b, x=0.0, z=0.0: [(x + rotate(r, 0, a + (b - a) * n / 12)[0], z + rotate(r, 0, a + (b - a) * n / 12)[1]) for n in range(13)]
    sewn(around(8.2, -10, 250), 1.9, "sign")
    sewn(around(8.2, 272, 325, 2.6, -1.6), 1.9, "sign")
    sewn(around(1.5, 0, 360), 1.8, "sign_hub")
    for a in (20, 80, 140, 200):
        sewn([rotate(2.0, 0, a), rotate(7.6, 0, a)], 1.3, "sign")
    sewn([rotate(2.0, 0, 265), rotate(5.0, 0, 262)], 1.3, "sign")

    for l, s in SIDES:
        y = s * 18
        c.limb(f"leg_{l}", (1, s * 9.5, 103), (19, y, 92.4), 7.2, 5.0, "mail", f"thigh_mail_{l}")
        for k in range(3):
            t = 0.18 + 0.27 * k
            c.plated(f"leg_{l}", (1 + 19 * t, s * (11.5 + 9 * t), 105.5 - 11 * t), (6.6 - 0.5 * k, 3.6, 6.2 - 0.6 * k), "ivory", f"cuisse_{k}_{l}", tilt=-30, weight=1.25)
        c.plated(f"greave_{l}", (20.6, y + s * 0.8, 92), (5.2, 5.2, 5.6), "ivory", f"poleyn_{l}", weight=1.4)
        c.ring(f"greave_{l}", (20.6, y + s * 4.4, 92), 3.4, 0.7, "gold", f"poleyn_rim_{l}", axis=(0.1, 1, 0), weight=1.8)
        c.spike(f"greave_{l}", (24, y, 93), (31.5, y, 96.5), 2.1, "gold", f"poleyn_thorn_{l}", weight=1.7)
        c.limb(f"greave_{l}", (18.6, y + s * 0.5, 87), (12.6, s * 20, 69), 4.9, 3.6, "ivory", f"shinplate_{l}", smooth=False, weight=1.2)
        c.limb(f"greave_{l}", (21.4, y - 1.5, 86), (15.6, s * 20 - 1.5, 71), 0.9, 0.7, "gold", f"shin_keel_{l}", weight=1.6)
        c.limb(f"boot_{l}", (10.5, s * 20, 64.5), (20, s * 20.4, 62.6), 3.4, 2.6, "ivory", f"sabaton_{l}", smooth=False, weight=1.3)
        c.spike(f"boot_{l}", (20, s * 20.4, 62.8), (30, s * 21, 61), 2.2, "ivory", f"sabaton_tip_{l}", weight=1.5)
        c.spike(f"boot_{l}", (9, s * 20, 65), (2.5, s * 20, 66.5), 1.3, "gold", f"spur_{l}", weight=1.7)
        c.limb(f"stirrup_{l}", (12, s * 23.4, 59.2), (20, s * 23.4, 59.2), 1.1, 1.1, "gold", f"stirrup_{l}", weight=1.7)
        c.limb(f"stirrup_{l}", (15.5, s * 24, 59.6), (15.0, s * 23.6, 72), 0.8, 0.8, "gold", f"stirrup_{l}", weight=1.7)
        # Arms
        y, deep = s * 17, GRIP[1] if s < 0 else -8
        c.limb(f"arm_{l}", (1, y, 134), (-4, s * 19, 117), 4.9, 4.0, "mail", f"sleeve_{l}")
        c.plated(f"arm_{l}", (-2.6, s * 19.0, 121.5), (4.8, 4.8, 5.0), "ivory", f"rerebrace_{l}", weight=1.2)
        c.plated(f"forearm_{l}", (-4.2, s * 19.4, 115.6), (4.4, 4.4, 4.4), "ivory", f"couter_{l}", weight=1.35)
        c.spike(f"forearm_{l}", (-6, s * 19.6, 115.5), (-13, s * 20.5, 116.5), 2.0, "gold", f"couter_thorn_{l}", weight=1.7)
        at = lambda t, dz=0.0: (-4 + (GRIP[0] + 4) * t, s * 19 + (deep - s * 19) * t, 116 + (GRIP[2] - 116) * t + dz)
        c.limb(f"forearm_{l}", at(0.2), at(0.86), 4.5, 3.6, "ivory", f"vambrace_{l}", smooth=False, weight=1.25)
        c.ring(f"forearm_{l}", at(0.80), 4.4, 0.8, "gold", f"cuff_{l}", axis=(1, 0, -0.75), weight=1.8)
        c.ball(f"hand_{l}", (GRIP[0] + 1.4, deep, GRIP[2]), (3.9, 3.8, 3.9), "ivory", f"fist_{l}", weight=1.5)
        for k in range(4):
            c.limb(f"hand_{l}", (GRIP[0] - 1.2 + 1.9 * k, deep - 3.0, GRIP[2] + 2.4), (GRIP[0] - 1.2 + 1.9 * k, deep - 3.0, GRIP[2] - 2.2), 1.05, 1.05, "ivory", f"finger_{k % 2}_{l}", weight=1.9)
        for k in range(4):  # the shoulder: plates that open like a fan, the top one drawn out to a horn
            r = 10.6 - 1.4 * k
            c.plated(f"arm_{l}", (0.6 - 1.2 * k, y + s * (2.6 - 0.2 * k), 137 - 4.4 * k), (r, r * 0.82, 5.2), "ivory", f"pauldron_{k}_{l}", tilt=10, sides=10, rows=6, weight=1.3)
            c.ring(f"arm_{l}", (0.6 - 1.2 * k, y + s * (2.7 - 0.2 * k), 134.4 - 4.4 * k), r * 0.95, 0.7, "gold", f"pauldron_rim_{k}_{l}", axis=(-0.17, 0, 1), squash=0.84, weight=1.7)
        c.sweep(f"arm_{l}", [(-2, y + s * 3, 139), (-8, y + s * 5, 144), (-12, y + s * 6, 151), (-12, y + s * 6, 160)], [3.0, 2.5, 1.6, 0.1], "bone", f"pauldron_horn_{l}", weight=1.5)

    # ---- the halberd, along the hand ----
    hx, y, hz = GRIP
    c.limb("hand_near", (hx - 42, y, hz), (hx + 76, y, hz), 1.7, 1.7, "leather", "shaft", weight=1.45)
    for k in range(9):
        c.ring("hand_near", (hx - 30 + 8.0 * k, y, hz), 1.9, 0.55, "gold", "shaft_wire", axis=(1, 0, 0.35), sides=8, weight=1.7)
    c.spike("hand_near", (hx - 41, y, hz), (hx - 54, y, hz), 2.8, "steel", "butt", sides=6, weight=1.6)
    c.ball("hand_near", (hx - 41.5, y, hz), (2.8, 2.6, 2.8), "gold", "butt_ball", weight=1.7)
    outer, inner = moon((hx + 62, hz + 1.5), 32, -62, 96, 15, power=0.75, n=26)
    middle = [(a[0] * 0.42 + b[0] * 0.58, a[1] * 0.42 + b[1] * 0.58) for a, b in zip(outer, inner)]
    c.plate("hand_near", outer + inner[::-1][1:-1], y - 0.4, "steel", "blade", ridge=middle[1:-1], thick=2.6, weight=1.6)
    c.plate("hand_near", outer + inner[::-1][1:-1], y + 0.4, "steel", "blade", ridge=middle[1:-1], thick=-2.6, weight=1.6)
    band_out, band_in = moon((hx + 62, hz + 1.5), 24.5, -62, 62, 3.6, n=20)
    c.plate("hand_near", band_out + band_in[::-1][1:-1], y - 4.4, "gold", "blade_band", thick=1.2, weight=1.75)
    c.plate("hand_near", band_out + band_in[::-1][1:-1], y + 3.2, "gold", "blade_band", thick=1.2, weight=1.75)
    c.limb("hand_near", (hx + 62, y, hz), (hx + 71, y, hz - 15), 1.5, 1.5, "gold", "bracket", weight=1.6)
    c.limb("hand_near", (hx + 52, y, hz), (hx + 47, y, hz - 14), 1.3, 1.2, "gold", "bracket", weight=1.6)
    c.sweep("hand_near", [(hx + 66, y, hz + 1), (hx + 64, y, hz + 9), (hx + 58, y, hz + 15), (hx + 50, y, hz + 17)], [3.4, 2.8, 1.8, 0.1], "steel", "fluke", sides=5, smooth=False, weight=1.6)
    c.plated("hand_near", (hx + 64, y, hz), (4.6, 3.4, 3.6), "gold", "collar", weight=1.7)
    c.ball("hand_near", (hx + 64, y - 3.4, hz), (1.8, 1.0, 1.8), "core", "collar_gem", weight=3.0)
    c.plate("hand_near", [(hx + 74, hz + 3.0), (hx + 84, hz + 5.0), (hx + 102, hz), (hx + 84, hz - 5.0), (hx + 74, hz - 3.0)], y - 0.5, "steel", "spear", ridge=[(hx + 76, hz), (hx + 96, hz)], thick=2.2, weight=1.6)
    for i in range(STAGES):  # cold smoke off its edge
        for k, a in enumerate((-134, -100, -66, -32)):
            dx, dz = rotate(24, 0, a)
            px, pz = hx + 62 + dx, hz + 1.5 + dz
            fire([(px, y + 4, pz), (px - 5, y + 4, pz + 7), (px - 13, y + 4, pz + 12)], [f"rune_{i}"] * 2, 3.0, i / STAGES + 0.3 * k, f"rune_{k}", layers=("deep", "flame"), weight=1.0)

    # ---- mane, tail, plume, hoofs ----
    for i in range(STAGES):
        for n, name in enumerate(burning):
            links = c.chains[name]["bones"]
            names = [f"{b}_s{i}" for b in links]
            start = [(c.plane[links[0]][1][0], c.depths[links[0]][0], c.plane[links[0]][1][1])]
            knots = start + [(c.plane[b][2][0], c.depths[b][1], c.plane[b][2][1]) for b in links]
            side = "_far" if name.endswith("far") else ""
            if name == "tail":
                for k, (r, dy, part, off) in enumerate(((9.5, 0, 6, 0), (6.5, -5, 5, 6), (6.0, 4, 5, -6), (5.0, -8, 4, -1))):
                    moved = [(x, py + dy, z + off * math.sin(math.pi * min(1, j / 4))) for j, (x, py, z) in enumerate(knots[:part + 1])]
                    fire(moved, names[:part], r, i / STAGES + 0.29 * k, f"tail_{k}", wild=0.8)
            elif name.startswith("heat"):
                for k, (r, dy, dx) in enumerate(((4.4, 3.5, 0), (3.4, -4.5, 3))):
                    fire([(x + dx, py + dy, z - k * 1.5) for x, py, z in knots], names, r, i / STAGES + 0.21 * n + 0.4 * k, f"{name}_{k}{side}", weight=1.15)
            else:
                fire(knots, names, 5.6 if name == "plume" else 7.6 - 0.35 * int(name[-1]), i / STAGES + 0.23 * n, name)
    for i, bone in enumerate(breath):
        puffs(c, bone, face(42 + 3 * i, 1 - i, -5), 0.5, 2 + 2.4 * i, 2.8 - 0.4 * i, "mist", kind(bone), 4, arc=(-60, 120), seed=30 + i)

    # ---- how they move ----
    folded = shortest(c.own_heading("shank_near") - c.own_heading("thigh_near"))

    def leg_behind(p, l, target):
        """In the hind leg of a horse knee and hock bend together: thigh and shank keep their angle."""
        thigh, gaskin, shank = f"thigh_{l}", f"gaskin_{l}", f"shank_{l}"
        root = c.points(p)[thigh][0]
        long = [math.dist(*c.plane[b][1:]) for b in (thigh, gaskin, shank)]
        best = None
        for k in range(-1500, 200, 5):
            d = k / 10
            stifle, below = rotate(long[0], 0, d), rotate(long[2], 0, d + folded)
            gap = math.hypot(target[0] - below[0] - root[0] - stifle[0], target[1] - below[1] - root[1] - stifle[1])
            across = heading((root[0] + stifle[0], root[1] + stifle[1]), (target[0] - below[0], target[1] - below[1]))
            # The hock lies behind the knee
            if -175 < shortest(across - d) < 0 and (best is None or abs(gap - long[1]) < best[0]):
                best = abs(gap - long[1]), d, across
        c.aim(p, thigh, best[1])
        c.aim(p, gaskin, best[2])
        c.aim(p, shank, best[1] + folded)

    stand_front, stand_back = ((23.5, 0, 0), (31, 0, 0)), ((-46, 0, 0), (-34, 0, 0))

    def pose(front=stand_front, back=stand_back, at=(0.0, 0.0), hips=0.0, chest=0.0, neck=NECK, head=FACE, jaw=0.0, ears=0.0, seat=0.0, lean=-4.0, breast=-2.0, helm=-4.0,
             hand=(29, -27), holds=80.0, rein=(21, -25), grip=None, turned=1.0, visible=()):
        """`front`, `back`: (x, height, turn) of the near and the far hoof. `neck`, `head`, `lean`, `helm`: absolute, whatever is below them.
        `hand`, `rein`: the near and the far hand from its shoulder. `grip`: how far along the shaft the far hand is instead. `turned`: -1 has the blade on the upper side."""
        p = {"root": (-36 + at[0], 80 + at[1]), "hips": hips, "chest": chest, "jaw": jaw, "seat": seat, "visible": visible, "ear_near": ears, "ear_far": ears, "scale": {"hand_near": (turned, 1.0)}}
        for i, d in enumerate(neck):
            c.aim(p, f"neck_{i}", d)
        c.aim(p, "head", head)
        for (l, _), f, b in zip(SIDES, front, back):
            for (x, z, turn), hoof in ((f, f"hoof_{l}"), (b, f"hind_{l}")):
                target = (x, z - min(rotate(px, -12, turn)[1] for px in (-0.5, 11.5)))
                if hoof.startswith("hoof"):
                    c.reach(p, f"upper_{l}", f"cannon_{l}", target, 1)
                else:
                    leg_behind(p, l, target)
                c.aim(p, hoof, c.own_heading(hoof) + turn)
        p["pelvis"] = lean * 0.6 - hips - chest - seat
        p["torso"], p["breast"] = lean * 0.4, breast
        p["helm"] = helm - lean - breast
        places = c.points(p)
        for l, _ in SIDES:
            c.reach(p, f"leg_{l}", f"greave_{l}", places[f"stirrup_{l}"][0], 1)
            c.aim(p, f"boot_{l}", c.own_heading(f"boot_{l}") + hips + chest)
        for l, off in (("near", hand), ("far", rein)):
            shoulder = places[f"arm_{l}"][0]
            c.reach(p, f"arm_{l}", f"forearm_{l}", (shoulder[0] + off[0], shoulder[1] + off[1]), -1)
        c.aim(p, "hand_near", holds)
        c.aim(p, "hand_far", 0)
        if grip is not None:
            held, (dx, dz) = c.points(p)["hand_near"][0], rotate(grip, 0, holds)
            c.reach(p, "arm_far", "forearm_far", (held[0] + dx - (c.depths["hand_far"][0] - GRIP[1]) * 0.404, held[1] + dz), -1)
            c.aim(p, "hand_far", holds)
        c.reach(p, "rail_0", "rail_1", (184, 80), 1)
        c.aim(p, "ground", 90)
        return p

    names = pose.__code__.co_varnames[:pose.__code__.co_argcount]
    plain = dict(zip(names, pose.__defaults__))
    key = lambda **words: {**plain, **words}

    def between(a, b, t):
        """What lies between two poses is asked for again, not mixed from angles: so the hoofs stay on the ground."""
        if isinstance(a, dict):
            return {k: between(a[k], b[k], t) for k in a}
        if isinstance(a, tuple) and len(a) == len(b):
            return tuple(between(p, q, t) for p, q in zip(a, b))
        if isinstance(a, (int, float)) and isinstance(b, (int, float)):
            return a + (b - a) * t
        return a if t < 0.5 else b

    def play(name, keys, ticks, table=(), speed=0.0, **more):
        """Pose, fire and what flutters."""
        poses = [pose(**k) for k in keys]
        show(poses, {i: alive[i % STAGES] for i in range(len(poses))})
        show(poses, dict(table))
        for i, (p, k) in enumerate(zip(poses, keys)):
            for chain, size, late in (("banner", 9 + 5 * speed, 0.19), ("trapper", 2 + 5 * speed, 0.22), ("bard", 1.5 + 3 * speed, 0.22), ("tail", 4 + 3 * speed, 0.17)):
                for j, b in enumerate(c.chains[chain]["bones"]):
                    p[b] = size * math.sin(2 * math.pi * (i / 8 * (2 if speed else 1) - late * j)) * (0.4 + 0.2 * j)
            # The pole leans with him, his banner falls back
            p["banner_0"] += 0.9 * max(0.0, -k["lean"] - k["breast"] - 14)
        c.animate(name, poses, ticks, **more)

    curved = lambda lift=0.0, bend=0.0: tuple(n + lift + bend * i / 2 for i, n in enumerate(NECK))
    scrape = ((23.5, 0, 0), (26, 7, -50), (35, 13, -30), (41, 0, 4), (32, 0, -4), (21, 0, -18), (19, 5, -46), (22, 1.5, -12))
    toss = ((0, 0, 0), (2, 1, 2), (6, 4, 12), (10, 8, 26), (3, -3, 4), (-4, -7, -8), (-3, -4, -5), (-1, -1, -1))
    idle = []
    for i in range(8):
        w = 0.5 - 0.5 * math.cos(2 * math.pi * i / 8)
        lift, bend, nod = toss[i]
        idle.append(key(front=(scrape[i], (31, 0, 0)), at=(-1.0 * w, -0.8 * w), hips=0.4 * w, chest=0.9 * w, neck=curved(lift, bend), head=FACE + nod, jaw=-16 if i == 3 else -4 * w, ears=(0, 0, 8, 18, 6, 0, -6, 0)[i],
                        lean=-4 - 1.5 * w, breast=-2 + 1.2 * w, helm=-4 + 2 * w, hand=(29, -27 - 0.8 * w), holds=80 + 1.5 * w))
    rest = idle[0]

    # ---- gallop: hind feet, far fore, near fore, and then none on the ground ----
    STANCE, REACH, BACK = 0.27, 31, 27
    BEATS = {"hind_near": 0.0, "hind_far": 0.09, "hoof_far": 0.31, "hoof_near": 0.42}
    MIDDLE = {"hoof": 20, "hind": -38}
    PACE = (REACH + BACK) / (STANCE * 8)

    def step(t, name):
        p, middle = (t - BEATS[name]) % 1.0, MIDDLE[name[:4]]
        if p < STANCE:
            a = p / STANCE
            return middle + REACH - (REACH + BACK) * a, 0.0, 8 * max(0.0, 1 - 4 * a) - 48 * max(0.0, (a - 0.65) / 0.35)
        a = (p - STANCE) / (1 - STANCE)
        far = 0.5 - 0.5 * math.cos(math.pi * min(1.0, a * 1.12))
        turn = -48 - 50 * math.sin(math.pi * min(1.0, a / 0.55)) + 60 * max(0.0, (a - 0.45) / 0.55) if a < 1 else 8
        kick, throw = 9 * math.sin(math.pi * min(1.0, a / 0.35)), 13 * math.sin(math.pi * max(0.0, (a - 0.55) / 0.45))
        return middle - BACK + (REACH + BACK + 3) * far - kick + throw, (32 if name[:4] == "hoof" else 25) * math.sin(math.pi * a ** 0.85) ** 0.9, turn

    def gallop(t, low=0.0):
        """`low`: 0 a gallop, 1 the charge, with neck and lance stretched out."""
        turn = lambda late: math.cos(2 * math.pi * (t - late))
        neck = [n + (m - n) * low + 7 * turn(0.05) * (1 - 0.5 * low) for n, m in zip((36, 42, 26), (12, 20, 10))]
        return key(front=(step(t, "hoof_near"), step(t, "hoof_far")), back=(step(t, "hind_near"), step(t, "hind_far")),
                   at=(2 * turn(0.3), -6 - 2 * low + 3.4 * turn(0.86)), hips=7 * turn(0.10) - 1, chest=-3 + 6 * turn(0.30), neck=tuple(neck), head=FACE + 14 + 16 * low + 5 * turn(0.45), jaw=-10 - 6 * low, ears=26,
                   seat=9 * turn(0.7) * (1 - 0.5 * low), lean=-15 - 15 * low + 4 * turn(0.6), breast=-4, helm=-6 - 2 * low + 3 * turn(0.3),
                   hand=(26 - 2 * low, -26 + 17 * low + 2 * turn(0.6)), holds=66 - 69 * low + (3.5 - 1.5 * low) * turn(0.4), turned=1 - 2 * low, rein=(14 - 5 * low, -21 + 3 * low))

    # ---- the cut ----
    back_up = key(front=((25, 9, -40), (32, 0, 0)), at=(-6, -3), hips=5, chest=2, neck=curved(6, 4), head=FACE - 6, ears=14, lean=6, breast=4, helm=0, hand=(12, 0), holds=126, grip=-22)
    wound = key(front=((33, 30, -62), (42, 21, -48)), at=(-12, -8), hips=15, chest=5, neck=curved(14, 2), head=FACE - 4, jaw=-10, ears=24, lean=17, breast=7, helm=2, hand=(-4, 9), holds=166, grip=-22)
    first = key(front=((50, 5, -10), (60, 9, -16)), back=((-44, 0, -12), (-31, 0, -8)), at=(8, -4), hips=3, chest=-1, neck=curved(-2, -6), head=FACE + 6, jaw=-18, ears=28, lean=-18, breast=-8, helm=-8, hand=(36, -2), holds=22, grip=-24)
    last = key(front=((48, 0, 0), (59, 0, 0)), back=((-44, 0, -26), (-31, 0, -18)), at=(15, -13), hips=-8, chest=-4, neck=curved(-4, -8), head=FACE + 2, jaw=-12, ears=26, lean=-38, breast=-10, helm=-16, hand=(35, -25), holds=-35, grip=-24)
    stuck = key(front=((48, 0, 0), (59, 0, 0)), back=((-44, 0, -18), (-31, 0, -10)), at=(14, -14), hips=-8, chest=-3, neck=curved(0, -4), head=FACE - 4, jaw=-6, ears=18, lean=-36, breast=-9, helm=-14, hand=(34, -27), holds=-38, grip=-24)
    pull = key(front=((40, 7, -36), (46, 0, 0)), at=(5, -5), hips=-2, chest=0, neck=curved(2, 0), head=FACE, ears=8, lean=-16, breast=-5, helm=-6, hand=(29, -29), holds=8, grip=-23)
    cutting = [between(rest, back_up, 0.55), back_up, between(back_up, wound, 0.65), wound, between(wound, first, 0.62), first, between(first, last, 0.6), last, between(last, stuck, 0.7), stuck, between(stuck, pull, 0.6), between(pull, rest, 0.45)]

    def path(*keys):
        """Where the hand is and where the shaft points, all the way through some poses."""
        for a, b in zip(keys, keys[1:]):
            for k in range(12):
                p = pose(**between(a, b, k / 12))
                yield c.points(p)["hand_near"][0], c.angles(p)["hand_near"]
        p = pose(**keys[-1])
        yield c.points(p)["hand_near"][0], c.angles(p)["hand_near"]

    def trail(bone, line, wide, reach=100, dy=0.0, layers=FIRE):
        """What the edge leaves in the air: wide and dark, narrower, and a white rim that is hottest at the blade."""
        line = list(line)
        for n, material in enumerate(layers):
            outer, inner = [], []
            for k, ((x, z), a) in enumerate(line):
                t = k / (len(line) - 1)
                thick = wide * (1.0, 0.58, 0.20)[n] * t ** 1.2 * (1 - 0.55 * max(0.0, (t - 0.9) / 0.1))
                for side, far in ((outer, reach), (inner, reach - thick - 0.2)):
                    dx, dz = rotate(far, 0, a)
                    side.append((x + dx, z + dz))
            c.plate(bone, outer + inner[::-1][1:-1], GRIP[1] + 6 + dy - 1.5 * n, material, f"{kind(bone)}_{reach}{n}", thick=0.4, weight=0.95 + 0.1 * n)

    trail(cut[0], path(between(wound, first, 0.05), between(wound, first, 0.62)), 34)
    trail(cut[0], path(between(wound, first, 0.25), between(wound, first, 0.60)), 7, reach=58, layers=("deep", "flame"))
    trail(cut[1], path(between(wound, first, 0.18), first), 50)
    trail(cut[1], path(between(wound, first, 0.5), first), 8, reach=44, layers=("deep", "flame"))
    trail(cut[2], path(between(wound, first, 0.75), first, between(first, last, 0.6)), 44)
    trail(cut[2], path(between(wound, first, 0.9), first, between(first, last, 0.55)), 7, reach=50, layers=("deep", "flame"))
    trail(cut[3], path(first, last), 30)
    trail(cut[3], path(between(first, last, 0.3), last), 6, reach=62, layers=("deep", "flame"))
    end = pose(**last)
    dx, dz = rotate(84, -20, c.angles(end)["hand_near"])
    bite = (c.points(end)["hand_near"][0][0] + dx, -36, max(6.0, c.points(end)["hand_near"][0][1] + dz))
    for i, bone in enumerate(spark):
        if i < 2:
            star(c, bone, (bite[0], -40, bite[2]), 34 - 13 * i, "flame", f"{kind(bone)}_star", points=11, inner=0.22, turn=8, seed=3 + i, weight=1.9)
            star(c, bone, (bite[0], -42, bite[2]), 19 - 9 * i, "core", f"{kind(bone)}_heart", points=9, inner=0.3, seed=7 + i, weight=2.1)
        streaks(c, bone, bite, 16 + 13 * i, 34 + 15 * i, "flame" if i < 2 else "deep", kind(bone), 15 - 2 * i, arc=(-6, 186), r=1.5 - 0.25 * i, seed=5 + i, weight=1.8)
        wave(c, bone, (bite[0], -34, 1.5), 16 + 15 * i, 6 - i, "flame" if i < 2 else "deep", f"{kind(bone)}_ring", arc=(182, 358), squash=0.15, weight=1.2)
        for k in range(4):  # frost that stands up where it bit
            side = (-1, 1, -1, 1)[k] * (7 + 9 * k)
            high = (20, 30, 21, 9)[i] * (1.25 - 0.22 * k)
            lick(bone, (bite[0] + side, -34 if k % 2 else -20, 0), high, 4.6 - 0.5 * i, 0.31 * k + i / 4, f"{kind(bone)}_lick{k}", lean=side * 0.35)

    # ---- it rears, cries, and comes down ----
    crouch = key(front=((25, 0, 0), (33, 0, 0)), back=((-42, 0, 0), (-30, 0, 0)), at=(-7, -10), hips=5, chest=-6, neck=curved(-16, -10), head=FACE - 14, ears=22, lean=-10, helm=-8, hand=(20, -31), holds=74)
    half = key(front=((22, 34, -70), (32, 26, -60)), back=((-44, 0, 0), (-31, 0, 0)), at=(-14, -13), hips=30, chest=3, neck=(72, 70, 48), head=-44, jaw=-10, ears=20, lean=2, helm=-4, hand=(20, -18), holds=78, rein=(26, -16))
    high = lambda near, far, **more: key(**{**dict(front=(near, far), back=((-47, 0, 0), (-33, 0, 0)), at=(-20, -9), hips=46, chest=3, neck=(80, 66, 42), head=-16, jaw=-26, ears=-10, lean=20, breast=3, helm=8, hand=(25, -8), holds=88, rein=(30, -14)), **more})
    top = [high((32, 88, -52), (14, 74, -96), hips=42, head=-28, jaw=-14, lean=15, hand=(25, -14)), high((38, 100, -30), (10, 78, -100), head=-6, jaw=-34), high((18, 84, -96), (46, 106, -28), hips=49, neck=(84, 70, 46), head=2, jaw=-38, hand=(25, -3), holds=92),
           high((36, 104, -34), (24, 84, -86), hips=48, head=-14, jaw=-24, hand=(25, -4), holds=93)]
    fall = key(front=((50, 34, 10), (60, 42, 14)), back=((-46, 0, -10), (-33, 0, -6)), at=(-6, -8), hips=20, chest=-2, neck=(52, 56, 36), head=-40, jaw=-16, ears=24, lean=-10, breast=-4, helm=-8, hand=(26, -12), holds=58)
    down = key(front=((44, 0, 0), (54, 0, 0)), back=((-46, 0, -24), (-33, 0, -16)), at=(9, -13), hips=-10, chest=-4, neck=curved(-20, -14), head=FACE - 8, jaw=-8, ears=26, lean=-26, breast=-8, helm=-14, hand=(27, -30), holds=48)
    heavy = key(front=((44, 0, 0), (54, 0, 0)), back=((-46, 0, -10), (-33, 0, -6)), at=(7, -15), hips=-8, chest=-6, neck=curved(-14, -8), head=FACE - 12, jaw=-4, ears=16, lean=-22, breast=-6, helm=-10, hand=(26, -32), holds=54)
    rearing = [between(rest, crouch, 0.6), crouch, half, *top, fall, down, heavy, between(heavy, rest, 0.4), between(heavy, rest, 0.75), between(heavy, rest, 0.92)]
    hits = 49  # between the two hoofs
    for i, bone in enumerate(neigh):  # a cry that can be seen
        for k in range(3):
            wave(c, bone, face(26, -6, -8), 24 + 9 * k + 6 * i, 2.8 - 0.6 * k, "flame" if k == 0 else "mist", f"{kind(bone)}{k}", arc=(FACE - 26 + 6 * k, FACE + 26 - 4 * k), weight=1.5)
    for l, _ in SIDES:
        for i in range(3):
            y = -16 if l == "near" else 2
            streaks(c, f"gather_{l}_{i}", (27, y, 5), 30 - 7 * i, 15 - 5 * i, "flame", f"gather_{l}", 9, r=1.0 + 0.2 * i, seed=i + (l == "far") * 5, weight=1.7)
    for i, bone in enumerate(slam):
        if i < 2:
            star(c, bone, (hits, -40, 14), 38 - 12 * i, "flame", f"{kind(bone)}_star", points=13, inner=0.2, turn=6, seed=13 + i, weight=1.9)
            star(c, bone, (hits, -42, 14), 23 - 10 * i, "core", f"{kind(bone)}_heart", points=11, inner=0.3, seed=17 + i, weight=2.1)
        streaks(c, bone, (hits, -38, 3), 24 + 20 * i, 50 + 22 * i, "flame" if i < 3 else "deep", kind(bone), 16 - 2 * i, arc=(4, 176), r=1.7 - 0.25 * i, seed=25 + i, weight=1.7)
        for n, (more, material) in enumerate(((0, "deep"), (-2.5, "flame"), (-5, "core"))[: 3 if i < 2 else 2]):
            wave(c, bone, (hits, -36 - n, 2), 30 + 27 * i + more, (8 - 1.2 * i) * (1, 0.7, 0.35)[n], material, f"{kind(bone)}_ring{n}", arc=(181, 359), squash=0.13, weight=1.2 + 0.1 * n)
        for k in range(5):  # flames break out of the ground, further away each time
            for s in (-1, 1):
                born = k * 0.6
                age = i - born
                if not 0 <= age < 2.7:
                    continue
                tall = (88 - 7 * k) * (0.55 + 0.45 * min(1, age)) * (1 if age < 1 else max(0.12, 1 - (age - 1) / 1.6))
                far = 16 + 19 * k + 3 * math.sin(k * 2.3 + s)
                lick(bone, (hits + s * far, -36 if (k + (s > 0)) % 2 else 22, 0), tall, 9.5 - 0.6 * k - 1.2 * max(0, age - 1), 0.27 * k + 0.25 * i + 0.4 * (s > 0), f"{kind(bone)}_{k}{s}", lean=s * (6 + 2 * k), wild=0.9)
    for i, bone in enumerate(dust):
        puffs(c, bone, (32, -30, 3), 3 + 6 * i, 10 + 9 * i, 4.2 - 0.9 * i, "mist", kind(bone), 7 - i, arc=(20, 175), squash=0.6, seed=50 + i)
        streaks(c, bone, (36, -30, 1), 4 + 5 * i, 14 + 7 * i, "flame", f"{kind(bone)}_s", 6, arc=(100, 175), r=0.9, seed=60 + i)

    # ---- what the hoofs leave behind, and the wind of the charge ----
    for i, bone in enumerate(prints):
        for name, beat in BEATS.items():
            age = ((i / 8 - beat - STANCE * 0.5) % 1.0) * 8
            x, y = MIDDLE[name[:4]] - PACE * age, -9.5 if name.endswith("near") else 9.5
            if age < 5.2:
                size = min(1.0, 0.5 + age * 0.4) * (1 - age / 5.6)
                lick(bone, (x, y - 1, 0), 26 * size + 3, 5.4 * size + 0.8, 0.31 * i + beat * 3, f"{kind(bone)}_{name}", lean=-9 * size - 2)
                lick(bone, (x - 7, y + 2, 0), 15 * size + 2, 3.6 * size + 0.6, 0.31 * i + beat * 3 + 0.4, f"{kind(bone)}_{name}b", lean=-7 * size, layers=("deep", "flame"))
    for i, bone in enumerate(rush):
        for k in range(11):
            t = ((k * 0.618 + 0.25 * i * (1 + k % 2)) % 1.0)
            z, long = 12 + 15.5 * k + 4 * math.sin(k * 1.9), 34 + 22 * ((k * 0.37) % 1)
            x = 150 - 270 * t
            c.limb(bone, (x, -44 if k % 3 else 30, z), (x - long, -44 if k % 3 else 30, z), 0.9, 0.35, "flame" if k % 3 == 1 else "deep", f"{kind(bone)}_{k}", weight=1.7)
    tip = hx + 104
    for i, bone in enumerate(lance):
        # The air parts at its point, and burns. The shaft is turned over when this is seen, so here more y is nearer to the camera
        for s in (-1, 1):
            knots = [(px - 28, -100, hz + s * up) for px, up in ((tip + 10, 0), (tip - 10, 16), (tip - 40, 29), (tip - 84, 36))]
            fire(knots, [bone] * 3, 8.0, i / STAGES + 0.25 * (s + 1), f"{kind(bone)}_{s}", wild=0.7, weight=1.2, over=-1)
            knots = [(px, -25, hz + s * up) for px, up in ((tip + 4, 0), (tip - 8, 5), (tip - 24, 8), (tip - 40, 7))]
            fire(knots, [bone] * 3, 3.2, i / STAGES + 0.25 * (s + 1) + 0.4, f"{kind(bone)}_in{s}", wild=0.8, layers=("flame", "core"), weight=1.5, over=-1)
        far = 21 + 5 * (i % 2)
        for n, (material, more) in enumerate((("flame", 0), ("core", -1.0))):
            wave(c, bone, (tip - 6, -22 + n, hz), far + more, 5.0 - 2.4 * n, material, f"{kind(bone)}_bow{n}", arc=(-62, 62), weight=1.7 + 0.1 * n)
        star(c, bone, (tip + 2, -20, hz), 10 + 3 * (i % 2), "core", f"{kind(bone)}_star", points=6, inner=0.25, turn=22 * i, seed=70 + i, weight=2.0)
        streaks(c, bone, (tip - 4, -24, hz), 28 + 6 * (i % 3), 44 + 8 * (i % 2), "flame", kind(bone), 7, arc=(105, 255), r=0.9, seed=80 + i, weight=1.7)

    play("idle", idle, [9, 8, 7, 7, 5, 7, 8, 9], {**{i + 3: breath[i : i + 1] for i in range(4)}, 4: (breath[1], dust[0]), 5: (breath[2], dust[1]), 6: (breath[3], dust[2])}, loop=True, wind=(-0.05, 0.01))
    play("gallop", [gallop(i / 8) for i in range(8)], [5] * 8, {i: prints[i : i + 1] for i in range(8)}, speed=0.6, loop=True, wind=(-0.20, 0.0))
    play("sweep", cutting, [5, 7, 5, 12, 2, 3, 3, 4, 8, 8, 6, 6], {**{i + 4: cut[i : i + 1] for i in range(4)}, 7: (cut[3], spark[0]), 8: spark[1:2], 9: spark[2:3], 10: spark[3:]}, start=pose(**rest), wind=(-0.05, 0))
    play("rear", rearing, [6, 9, 5, 5, 7, 7, 9, 3, 4, 7, 7, 7, 7], {4: neigh[:1], 5: (neigh[1], "gather_near_0", "gather_far_0"), 6: (neigh[2], "gather_near_1", "gather_far_1"), 7: ("gather_near_2", "gather_far_2"), **{i + 8: slam[i : i + 1] for i in range(5)}}, start=pose(**rest), wind=(-0.05, 0))
    play("charge", [gallop(i / 8, 1.0) for i in range(8)], [4] * 8, {i: (prints[i], rush[i % STAGES], lance[i % STAGES]) for i in range(8)}, speed=1.0, loop=True, wind=(-0.32, 0.0))
    return c


if __name__ == "__main__":
    run(horseman)
