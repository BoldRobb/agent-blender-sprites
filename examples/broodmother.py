"""The mother of all spiders: a belly like a lantern of stained glass with her brood inside, a crown over nine eyes, and two scythes of bone.

blender -b -P examples/broodmother.py -- build/broodmother
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/blender-sprites/scripts"))

from creature import SKEW, Creature, heading, rotate, run, shortest  # noqa: E402
from effects import puffs, show, stages, star, streaks, wave  # noqa: E402
from poses import SIDES  # noqa: E402

RAMPS = {
    "chitin": ["#170c2b", "#2d184d", "#4a2773", "#6f3c9b", "#a55fc0", "#ff8fcf"],
    "hide": ["#170c2b", "#2d184d", "#4a2773", "#6f3c9b", "#a55fc0", "#ff8fcf"],
    "plate": ["#130d2a", "#251a4b", "#3d2f74", "#5f4fa3", "#9384d2", "#ff9fd6"],
    "shell": ["#130d2a", "#251a4b", "#3d2f74", "#5f4fa3", "#9384d2", "#ff9fd6"],
    "joint": ["#3b1038", "#72204f", "#ad3a66", "#e5677e", "#ffb7a0"],
    "hair": ["#241036", "#4a215c", "#80408a", "#c06cb0", "#ffb0da"],
    "bone": ["#4b3a55", "#877083", "#bfa8a4", "#e6d6c0", "#f9f0dc", "#ffffff"],
    "edge": ["#d9ccd0", "#f3eae0", "#ffffff", "#ffffff"],
    "dark": ["#0b0616", "#0b0616", "#170d28", "#170d28"],
    "glass_0": ["#2e1459", "#451c80", "#632ba6", "#8d4acb"],
    "glass_1": ["#651a72", "#982689", "#cc4092", "#f07aa4"],
    "glass_2": ["#a52d50", "#d94f3f", "#f5823a", "#ffb65c"],
    "glass_3": ["#df761f", "#f99f2e", "#ffc64f", "#ffe491"],
    "glass_4": ["#ffc24a", "#ffe07e", "#fff5c0", "#ffffff"],
    "brood": ["#260a2e", "#260a2e", "#4f1540", "#4f1540"],
    "eye": ["#ff9a2a", "#ffd04c", "#fff4ac", "#ffffff"],
    "venom": ["#7d1f8c", "#d13bb4", "#ff86d8", "#ffe0f6", "#ffffff"],
    "flash": ["#fff1c4"] * 4, "spark": ["#ff9a2a", "#ffc64f", "#fff0b0", "#ffffff"],
    "trail_0": ["#5a2580"] * 4, "trail_1": ["#c04aa8"] * 4, "trail_2": ["#ffe3f4"] * 4,
    "stone": ["#2c2647", "#4b4469", "#756d90", "#a59db6", "#ddd6dc"],
    "dust": ["#51476f", "#7a6e92", "#a99db4", "#d8cdd3"],
    "silk": ["#6d6590", "#a49dc4", "#dcd8ee", "#ffffff"],
}
# The six legs she walks on: side, hip, foot, thigh, shin, tip, side of the knee, which half of the steps
LEGS = {
    "a_near": (-1, (8, 60), 38, 72, 92, 30, 1, 0.0), "b_near": (-1, (8, 59), -20, 82, 104, 32, -1, 0.5), "c_near": (-1, (-9, 60), -82, 88, 112, 34, -1, 0.0),
    "a_far": (1, (26, 60), 116, 74, 98, 32, 1, 0.5), "b_far": (1, (10, 60), 70, 68, 92, 32, 1, 0.0), "c_far": (1, (-8, 60), -150, 124, 116, 34, -1, 0.5),
}
ROOT, HEAD, FRONT, BACK = (-10, 62), (54, 0, 65), (-10, 66), (-114, 86)
BIG = 1.28  # her head, against the measures below
STEPS = 8


def kind(bone):
    """The stages of an effect share their groups, since only one of them is ever seen."""
    return bone[:bone.rindex("_")]


def between(a, b, t):
    """What lies between two sets of words for `pose`: the feet stay where they stand, since they are mixed and not the angles."""
    if isinstance(a, dict):
        return {k: between(a[k], b[k], t) for k in a}
    if isinstance(a, tuple):
        return tuple(between(x, y, t) for x, y in zip(a, b))
    return a + (b - a) * t


def tip_of(name, x, lift=0.0):
    """Where a foot points: outwards, and steeper the nearer it stands to the body."""
    return -90 + max(-26.0, min(26.0, (x - LEGS[name][1][0]) * 0.28)) + lift


def broodmother():
    c = Creature("broodmother", (400, 240), RAMPS, ground=8, center_x=30)
    c.glowing = ("glass_0", "glass_1", "glass_2", "glass_3", "glass_4", "brood", "eye", "venom", "flash", "spark", "trail_0", "trail_1", "trail_2")
    c.wear = 0.16
    c.textures = {"plate": ("hammered", 5.0, 0.22), "bone": ("scratches", 1.2, 0.35), "hide": ("scales", 3.6, 0.30)}
    # What lies on the ground hangs on `ground`; the two posts carry the breast to wherever it should be
    bones = {
        "ground": (None, (0, 0, -4), (0, 0, 0)),
        "post_0": ("ground", (0, 0, 0), (-46, 0, 40)),
        "post_1": ("post_0", (-46, 0, 40), (ROOT[0], 0, ROOT[1])),
        "thorax": ("post_1", (ROOT[0], 0, ROOT[1]), (30, 0, 62)),
        "belly": ("thorax", (FRONT[0], 0, FRONT[1]), (BACK[0], 0, BACK[1])),
        "head": ("thorax", (32, 0, 64), (50, 0, 64)),
    }
    yaw = math.radians(-24)

    def face(x, y, z):
        """A point of the head, which looks a little towards the camera."""
        return HEAD[0] + x * math.cos(yaw) - y * math.sin(yaw), x * math.sin(yaw) + y * math.cos(yaw), HEAD[2] + z

    grown = lambda p: tuple(o + (v - o) * BIG for v, o in zip(p, HEAD))
    for l, s in SIDES:
        bones[f"jaw_{l}"] = ("head", grown(face(9, s * 6, -5)), grown(face(17, s * 8, -19)))
        bones[f"fang_{l}"] = (f"jaw_{l}", grown(face(17, s * 8, -19)), grown(face(13, s * 4, -40)))
        bones[f"arm_{l}"] = ("thorax", (30, s * 12, 68), (44, s * 19, 118))
        bones[f"fore_{l}"] = (f"arm_{l}", (44, s * 19, 118), (78, s * 20, 136))
        bones[f"scythe_{l}"] = (f"fore_{l}", (78, s * 20, 136), (166, s * 20, 136))
    for name, (s, hip, foot, thigh, shin, tip, bend, _) in LEGS.items():
        dx, dz = rotate(tip, 0, tip_of(name, foot))
        ankle = (foot - dx, -dz)
        far = math.dist(hip, ankle)
        up = heading(hip, ankle) + bend * math.degrees(math.acos((thigh ** 2 + far ** 2 - shin ** 2) / (2 * thigh * far)))
        kx, kz = rotate(thigh, 0, up)
        knee = (hip[0] + kx, hip[1] + kz)
        wide = {"a": 26, "b": 42, "c": 46}[name[0]]  # the last two pairs go around the belly
        bones[f"thigh_{name}"] = ("thorax", (hip[0], s * 12, hip[1]), (knee[0], s * wide, knee[1]))
        bones[f"shin_{name}"] = (f"thigh_{name}", (knee[0], s * wide, knee[1]), (ankle[0], s * wide, ankle[1]))
        bones[f"tip_{name}"] = (f"shin_{name}", (ankle[0], s * wide, ankle[1]), (foot, s * wide, 0))

    # The belly is a surface around the line from the waist to the spinnerets
    long, slope = math.dist(FRONT, BACK), heading(FRONT, BACK)

    def skin(t, a, k=1.0, off=0.0):
        """`t`: 0 at the waist, 1 behind. `a`: 0 above, 90 towards the camera, 180 below. `k`, `off`: how far out."""
        r = max(math.sin(math.pi * t ** 0.86), 0.0) ** 0.66 * k
        up, side = (43 * r + off) * math.cos(math.radians(a)), (38 * r + off) * math.sin(math.radians(a))
        x, z = rotate(long * t, -up, slope)
        return FRONT[0] + x, -side, FRONT[1] + z

    threads = {}
    for n, t, a, drop in (("silk_a", 0.90, 160, (9, 9, 9, 6)), ("silk_b", 0.70, 176, (6, 6, 5)), ("silk_c", 0.99, 90, (8, 8, 8))):
        x, y, z = skin(t, a)
        points = [(x, y, z)]
        for d in drop:
            points.append((x, y, points[-1][2] - d))
        threads[n] = points
        c.chain(bones, n, "belly", points, stiffness=0.0, gravity=(0, -0.50), drag=0.86, floor=14)
    glow = stages(bones, "glow", "belly", (0, 0, 0), 4)
    brood = stages(bones, "brood", "belly", (0, 0, 0), 8)
    for n in (*glow, *brood):  # they breathe with the belly
        bones[n] = ("belly", *bones["belly"][1:])
    blink, flare = stages(bones, "blink", "head", HEAD, 1), stages(bones, "flare", "head", HEAD, 2)
    lips = grown(face(24, 0, -18))
    flow, gather, spurt = stages(bones, "flow", "thorax", (0, 0, 62), 3), stages(bones, "gather", "head", lips, 3), stages(bones, "spurt", "head", lips, 2)
    slash, boom, glint = stages(bones, "slash", "ground", (0, 0, 0), 3), stages(bones, "boom", "ground", (0, 0, 0), 7), stages(bones, "glint", "scythe_near", (160, -24, 122), 1)
    volley, rings, shake = stages(bones, "volley", "ground", (0, 0, 0), 6), stages(bones, "rings", "ground", (0, 0, 0), 7), stages(bones, "shake", "ground", (0, 0, 0), 5)
    c.skeleton(bones)
    c.hidden = (*glow, *brood, *blink, *flare, *flow, *gather, *spurt, *slash, *boom, *glint, *volley, *rings, *shake)
    luck = random.Random(5)

    # ---- the lantern ----
    def patch(bone, corners, material, group, k=1.0, rows=4, weight=1.0, smooth=True, lift=0.0, off=0.0):
        """A piece of the surface between four corners (t, a). `lift`: how much further out its rear edge is."""
        vertices, faces = [], []
        for i in range(rows + 1):
            for j in range(rows + 1):
                u, v = i / rows, j / rows
                t, a = (sum(w * p[m] for w, p in zip(((1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v), corners)) for m in (0, 1))
                vertices.append(skin(t, a, k, off + lift * u))
        for i in range(rows):
            for j in range(rows):
                n = i * (rows + 1) + j
                faces.append((n, n + 1, n + rows + 2, n + rows + 1))
        c.mesh(vertices, faces, [{bone: 1.0}] * len(vertices), material, group, smooth=smooth, weight=weight)

    ribs = (28, 58, 88, 118, 148, 178, 208)
    rows = (0.10, 0.25, 0.42, 0.60, 0.77, 0.92)
    for a in range(0, 360, 45):
        patch("belly", [(0.01, a), (0.99, a), (0.99, a + 45), (0.01, a + 45)], "dark", "lead", k=0.95, rows=12, weight=0.8)
    slant = {(i, j): luck.uniform(-0.035, 0.035) for i in range(len(rows)) for j in range(len(ribs))}
    panes = []
    for j, (a0, a1) in enumerate(zip(ribs, ribs[1:])):
        for i, (t0, t1) in enumerate(zip(rows, rows[1:])):
            gap, turn = 0.009, 1.7
            corners = [(t0 + slant[i, j] + gap, a0 + turn), (t1 + slant[i + 1, j] - gap, a0 + turn), (t1 + slant[i + 1, j + 1] - gap, a1 - turn), (t0 + slant[i, j + 1] + gap, a1 - turn)]
            heat = 3.7 - 5.6 * abs((t0 + t1) / 2 - 0.54) - max(abs((a0 + a1) / 2 - 102) - 12, 0) / 30 + luck.uniform(-0.6, 0.6)
            panes.append((corners, heat, i, j))
    for s, bone in enumerate(glow):
        for corners, heat, i, j in panes:
            patch(bone, corners, f"glass_{max(0, min(4, round(heat + 0.6 * s)))}", f"pane_{i}_{j}", off=0.4)
    for j, a in enumerate((-32, *ribs)):  # bars of the lantern, thickest behind
        line = [0.03 + 0.94 * k / 14 for k in range(15)]
        c.sweep("belly", [skin(t, a, 1.0, 1.0) for t in line], [1.3 + 1.7 * math.sin(math.pi * t) for t in line], "shell", f"rib_{j}", sides=6, weight=1.35)
        for t in (0.36, 0.56, 0.75):
            if 0 < a < 170:
                c.spike("belly", skin(t, a, 1.0, 1.5), skin(t + 0.06, a, 1.0, 8.5), 1.6, "bone", f"rib_thorn_{j}", sides=5, weight=1.7)
    for i, (t0, t1) in enumerate(((0.02, 0.26), (0.20, 0.44), (0.38, 0.62), (0.56, 0.80), (0.74, 0.96))):  # its roof: plates like tiles
        for a0, a1, part in ((-44, 0, "far"), (-2, 40, "near")):
            patch("belly", [(t0, a0), (t1, a0 * 0.8), (t1 + 0.03, a1 * 0.62), (t0 + 0.02, a1)] if part == "near" else [(t0, a0), (t1, a0), (t1 + 0.03, a1), (t0, a1)], "plate", f"roof_{i}", rows=5, weight=1.3, off=2.2, lift=3.6)
        c.tuft("belly", skin(t1 - 0.10, 2, 1.0, 3), skin(t1 + 0.06, 2, 1.0, 17 - 1.8 * abs(i - 2)), 3.4, "chitin", f"crest_{i}", curve=0.16, weight=1.4)
        for k in range(3):
            c.tuft("belly", skin(t1 - 0.02, 12 + 11 * k, 1.0, 4), skin(t1 + 0.09, 14 + 12 * k, 1.0, 9 - k), 1.1, "hair", f"roof_hair_{k % 2}", curve=0.2, weight=1.3)
    for k, (dx, dz) in enumerate(((-15, 7), (-17, -1), (-12, -9))):  # spinnerets
        x, _, z = skin(0.985, 0, 0.0)
        c.limb("belly", (x + 2, -2 + k, z + dz * 0.4), (x + dx, -2 + k, z + dz), 4.2 - 0.4 * k, 1.5, "joint" if k == 1 else "chitin", f"spinneret_{k}", weight=1.3)
    c.ring("belly", skin(0.955, 0, 0.0), 13, 2.2, "shell", "collar", axis=(-1, 0, 0.2), weight=1.3)
    c.ball("belly", (FRONT[0] - 3, 0, FRONT[1]), (9, 10, 10), "joint", "waist")
    for i, bone in enumerate(brood):  # what crawls behind the glass
        for k, (t, a, size, dt, da, first) in enumerate(((0.42, 74, 1.25, 0.05, 10, 0.0), (0.70, 104, 1.5, 0.05, 9, 0.3), (0.32, 126, 1.0, 0.04, 12, 0.6), (0.52, 138, 0.85, 0.05, 10, 0.8), (0.78, 62, 0.8, 0.04, 9, 0.5))):
            turn = 2 * math.pi * (i / 8 + first)
            t, a, look = t + dt * math.cos(turn), a + da * math.sin(turn), math.degrees(turn) + 90
            at = lambda dx, dz: skin(t + dx * size / long, a + dz * size * 1.6, 1.0, 0.7)
            x, y, z = at(0, 0)
            c.ball(bone, at(*rotate(-2.2, 0, look)), (3.6 * size, 1.2, 3.4 * size), "brood", f"brood_{k}", weight=1.5)
            c.ball(bone, at(*rotate(2.0, 0, look)), (2.2 * size, 1.2, 2.2 * size), "brood", f"brood_{k}", weight=1.5)
            for leg in range(4):
                for side in (-1, 1):
                    d = look + side * (38 + 34 * leg + 9 * (1 if (leg + i) % 2 else -1))
                    c.sweep(bone, [at(*rotate(1.4, 0, d)), at(*rotate(5.2, 0, d - side * 10)), at(*rotate(8.0, 0, d + side * 8))], [0.75 * size, 0.62 * size, 0.4 * size], "brood", f"brood_{k}", sides=4, weight=1.5)

    # ---- breast ----
    c.ball("thorax", (8, 0, 61), (27, 17, 14), "hide", "breast", weight=1.0)
    c.ball("thorax", (10, 0, 52), (18, 12, 7), "joint", "sternum", weight=0.9)
    for i, (x, z, rx, rz) in enumerate(((-7, 69, 13, 10), (7, 73, 15, 12), (22, 72, 13, 11))):
        c.plated("thorax", (x, -0.6, z), (rx, 16 + i, rz), "plate", f"carapace_{i}", tilt=(14, 2, -10)[i], sides=10, rows=7, weight=1.2)
        for s in (-1, 1):
            c.tuft("thorax", (x, s * 5, z + rz * 0.8), (x - 9, s * 7, z + rz + 11 + 2 * i), 3.0, "chitin", f"back_thorn_{i}{s}", curve=0.15, weight=1.5)
    for k in range(9):
        x = -10 + 4.4 * k
        c.tuft("thorax", (x, -10, 74), (x - 5, -13, 83 + 2.5 * (k % 3)), 1.3, "hair", f"mane_{k % 3}", curve=0.2, weight=1.2)

    # ---- head, its measures before it grows ----
    before = len(c.pieces)
    c.ball("head", face(-3, 0, 1), (15, 14, 13), "hide", "skull", weight=1.1)
    c.plated("head", face(-2, 0, 8), (14, 14.5, 7.5), "plate", "helmet", tilt=-12, sides=10, rows=6, weight=1.25)
    c.ball("head", face(9, 0, -7), (8, 9, 7), "joint", "mouth", weight=1.0)
    c.ball("head", face(13, 0, -8), (5.0, 5.5, 4.4), "dark", "gullet", weight=1.4)
    sockets = ((11.0, -5.9, 0.6, 4.7), (11.6, 5.0, 0.6, 4.3), (5.2, -12.2, 3.0, 2.5), (8.4, -8.6, 9.0, 1.7), (10.4, -2.6, 9.6, 2.2), (9.8, 3.8, 9.4, 1.8), (0.4, -14.0, 0.2, 1.7), (1.6, -12.9, 7.6, 1.4), (5.4, -10.8, -3.6, 1.4))
    for k, (x, y, z, r) in enumerate(sockets):
        c.ball("head", face(x, y, z), (r + 1.1, r + 0.4, r + 1.0), "dark", f"socket_{k}", weight=1.8)
        c.ball("head", face(x + 1.3, y * 1.06, z), (r, r, r * 0.95), "eye", f"eye_{k}", weight=3.5)
        if k in (2, 3, 5, 7):
            c.ball("blink_0", face(x + 1.7, y * 1.07, z), (r + 0.5, r + 0.4, r + 0.5), "chitin", f"lid_{k}", weight=4.5)
        for i, bone in enumerate(flare):
            c.ball(bone, face(x + 1.6, y * 1.07, z), (r, r, r * 0.95), "flash", f"flare_{k}", weight=4.5)
            if k == 0:
                fx, fy, fz = face(x + 5, y * 1.15, z)
                star(c, bone, (fx, fy - 3, fz), 19 - 5 * i, "flash", "flare_star", points=4, inner=0.09, turn=8 + 12 * i, seed=k, weight=3.0)
    for bone in flare:
        c.ball(bone, face(14, 0, -8), (4.6, 5.4, 4.0), "spark", "flare_throat", weight=1.8)
    for y, side in ((-6.6, -1), (5.4, 1)):  # a frown over the two that rule
        c.limb("head", face(13.0, y - side * 5.4, 3.2), face(8.4, y + side * 6.4, 8.0), 1.9, 2.4, "shell", f"brow_{side}", weight=2.2, smooth=False)
    for k in range(7):  # the crown
        a = math.radians(-105 + 35 * k)
        high = (15, 20, 25, 31, 25, 20, 15)[k]
        x, y = 1 + 8 * math.cos(a), 10.5 * math.sin(a)
        c.tuft("head", face(x, y, 11.5), face(x * 1.25 - 5, y * 1.55, 12 + high), 2.9, "bone", f"crown_{k}", curve=-0.12, weight=1.7)
    c.ring("head", face(0.5, 0, 12.4), 11.5, 1.8, "joint", "circlet", axis=(0.12, 0, 1), weight=1.6)
    for l, s in SIDES:
        c.limb(f"jaw_{l}", face(8, s * 6, -4), face(16.5, s * 8, -18), 6.8, 5.2, "chitin", f"mandible_{l}", weight=1.3)
        c.plated(f"jaw_{l}", face(13.5, s * 8.6, -11), (6.2, 6.0, 7.6), "shell", f"mandible_plate_{l}", tilt=22, weight=1.4)
        for k in range(4):
            c.tuft(f"jaw_{l}", face(12 + k * 1.8, s * 10, -13 - k * 2.6), face(8 + k * 2.4, s * 13, -21 - k * 3.0), 1.1, "hair", f"beard_{k % 2}_{l}", curve=0.2, weight=1.35)
        c.ball(f"fang_{l}", face(17, s * 8, -19), (4.4, 4.4, 4.4), "joint", f"fang_root_{l}", weight=1.45)
        c.sweep(f"fang_{l}", [face(*p) for p in ((17, s * 8, -19), (21.5, s * 8, -24), (23, s * 7, -30), (20, s * 5.4, -36), (13, s * 4, -40))], [3.5, 3.4, 2.7, 1.7, 0.1], "bone", f"fang_{l}", sides=8, weight=1.7)

    for piece in c.pieces[before:]:
        for vertex in piece.data.vertices:
            vertex.co = grown(vertex.co)

    # ---- legs ----
    def at(bone, t, off=0.0, aside=0.0):
        """A point along a bone; `off` above it as the camera sees it."""
        (ax, az), (bx, bz) = c.plane[bone][1:]
        ay, by = c.depths[bone]
        dx, dz = rotate(off, 0, heading((ax, az), (bx, bz)) + 90)
        return ax + (bx - ax) * t + dx, ay + (by - ay) * t + aside, az + (bz - az) * t + dz

    def tufts(bone, t, side, long, group, count=7, r=1.0):
        for k in range(count):
            u = t + 0.028 * (k - count / 2)
            c.tuft(bone, at(bone, u, side * 2.0, -2 + 0.7 * k), at(bone, u + 0.10, side * long * (1.0, 0.7, 0.9, 0.55)[k % 4], -3 + k), r, "hair", f"{group}_{k % 2}{bone[bone.index('_'):]}", curve=0.12 * side, weight=1.3)

    def segment(bone, t0, t1, radii, material, group, bow=0.0, aside=0.0, **more):
        """A limb that swings out by `bow` in the middle of its bone, with as many radii as one likes."""
        line = [t0 + (t1 - t0) * k / (len(radii) - 1) for k in range(len(radii))]
        c.sweep(bone, [at(bone, t, bow * math.sin(math.pi * t), aside) for t in line], radii, material, group, sides=9, **more)

    for name, (s, *_, bend, _) in LEGS.items():
        thigh, shin, tip = f"thigh_{name}", f"shin_{name}", f"tip_{name}"
        c.ball("thorax", at(thigh, 0.02), (6.8, 6.0, 6.6), "joint", f"hip_{name}", weight=1.15)
        segment(thigh, 0.02, 1.0, (4.6, 5.0, 4.6, 4.0, 3.4), "chitin", f"thigh_{name}", 3.0 * bend, weight=1.25)
        segment(thigh, 0.16, 0.56, (4.8, 6.0, 6.4, 6.2, 4.2), "shell", f"cuisse_{name}", 3.4 * bend, s, weight=1.35)
        segment(thigh, 0.50, 0.90, (4.0, 5.0, 5.4, 5.2, 3.6), "shell", f"cuisse_low_{name}", 3.4 * bend, s, weight=1.38)
        c.ball(shin, at(shin, 0.0), (4.4, 4.4, 4.4), "joint", f"knee_{name}", weight=1.4)
        c.plated(shin, at(shin, 0.0, 1.5 * bend, s * 2), (5.2, 4.8, 5.0), "shell", f"kneecap_{name}", weight=1.45)
        x, y, z = at(shin, 0.0)
        c.tuft(shin, (x, y, z + 2), (x - bend * 9, y, z + 19), 3.0, "bone", f"knee_thorn_{name}", curve=0.14 * bend, weight=1.6)
        segment(shin, 0.03, 1.0, (3.4, 3.5, 3.2, 2.8, 2.3), "chitin", f"shin_{name}", 4.0 * bend, weight=1.3)
        for k, (t, r) in enumerate(((0.07, 4.9), (0.33, 4.2), (0.59, 3.5))):
            segment(shin, t, t + 0.28, (r * 0.75, r, r * 1.06, r * 0.98, r * 0.6), "shell", f"greave_{k}_{name}", 4.4 * bend, s, weight=1.4)
            c.tuft(shin, at(shin, t + 0.12, (4.4 * math.sin(math.pi * (t + 0.12)) + r * 0.4) * bend), at(shin, t + 0.24, (4 + r + 7.5 - k) * bend), 1.7, "chitin", f"shin_thorn_{k}_{name}", curve=0.15 * bend, weight=1.6)
        c.ball(tip, at(tip, 0.0), (3.6, 3.6, 3.6), "joint", f"ankle_{name}", weight=1.45)
        segment(tip, 0.04, 0.66, (2.8, 3.6, 3.4, 2.2), "chitin", f"foot_{name}", weight=1.35)
        segment(tip, 0.56, 1.0, (2.0, 2.3, 1.5, 0.1), "bone", f"claw_{name}", weight=1.6)
        tufts(thigh, 0.92, bend, 15, "knee_hair")
        tufts(shin, 0.93, bend, 9, "ankle_hair", 5, 0.9)

    # ---- scythes ----
    for l, s in SIDES:
        arm, fore, blade = f"arm_{l}", f"fore_{l}", f"scythe_{l}"
        c.ball("thorax", at(arm, 0.0), (9.0, 7.5, 8.6), "joint", f"shoulder_{l}", weight=1.2)
        c.plated(arm, at(arm, 0.06, 0, s * 2), (9.4, 7.6, 8.6), "shell", f"pauldron_{l}", tilt=70, sides=9, rows=6, weight=1.4)
        c.limb(arm, at(arm, 0.05), at(arm, 1.0), 6.4, 4.8, "chitin", f"upper_{l}", weight=1.4)
        for k, t in enumerate((0.24, 0.50)):
            c.limb(arm, at(arm, t, 0, s), at(arm, t + 0.24, 0, s), 7.4 - 0.7 * k, 6.0 - 0.6 * k, "shell", f"arm_plate_{k}_{l}", smooth=False, weight=1.45)
            c.tuft(arm, at(arm, t + 0.12, 5), at(arm, t + 0.26, 15 - 2 * k), 2.3, "bone", f"arm_thorn_{k}_{l}", curve=-0.15, weight=1.6)
        c.ball(fore, at(fore, 0.0), (5.8, 5.6, 5.8), "joint", f"elbow_{l}", weight=1.45)
        c.tuft(fore, at(fore, 0.05, 2), at(fore, -0.45, 12), 3.4, "bone", f"elbow_thorn_{l}", curve=0.15, weight=1.6)
        c.limb(fore, at(fore, 0.05), at(fore, 1.0), 5.2, 4.4, "chitin", f"forearm_{l}", weight=1.4)
        c.limb(fore, at(fore, 0.22, 0, s), at(fore, 0.80, 0, s), 6.4, 5.2, "shell", f"bracer_{l}", smooth=False, weight=1.5)
        tufts(arm, 0.92, 1, 14, "elbow_hair")
        tufts(fore, 0.90, 1, 12, "wrist_hair")
        x, y, z = at(blade, 0.0)
        c.ball(blade, (x, y, z), (5.4, 5.2, 5.4), "joint", f"wrist_{l}", weight=1.5)
        back = [(-3, 5), (9, 13), (25, 20), (43, 21.5), (60, 16), (75, 4), (88, -17)]
        inner = [(78, -7), (64, 1.5), (49, 5), (33, 4), (18, -1), (6, -7), (-4, -4)]
        c.plate(blade, [(x + a, z + b) for a, b in back + inner], y, "bone", f"blade_{l}", ridge=[(x + a, z + b) for a, b in ((2, 1), (22, 10), (42, 14), (61, 9), (76, -1.5))], thick=2.0, weight=1.6)
        c.plate(blade, [(x + a, z + b) for a, b in [(88, -17)] + inner[:-1] + [(7, -4), (18, 2.4), (33, 7.6), (49, 8.6), (64, 5.0), (77, -3.5)]], y - 2.4, "edge", f"edge_{l}", thick=0.4, weight=1.9)
        c.sweep(blade, [(x + a, y, z + b) for a, b in [(-5, 0), (4, 7)] + [(p + 0.4, q + 0.6) for p, q in back[1:6]]], [4.6, 4.6, 4.2, 3.6, 3.0, 2.2, 0.4], "chitin", f"spine_{l}", sides=7, weight=1.7)
        for k, (a, b) in enumerate(((10, 15), (25, 22.5), (41, 24), (56, 20))):
            c.tuft(blade, (x + a, y, z + b - 1), (x + a - 7, y, z + b + 8 - k), 2.0, "shell", f"blade_thorn_{k % 2}_{l}", curve=0.15, weight=1.6)

    # ---- silk ----
    for n, points in threads.items():
        names = c.chains[n]["bones"]
        for bone, a, b in zip(names, points, points[1:]):
            c.limb(bone, a, b, 0.42, 0.42, "silk", n, weight=2.2)
        x, y, z = points[-1]
        size = {"silk_a": 1.0, "silk_b": 0.7, "silk_c": 0.8}[n]
        c.ball(names[-1], (x, y, z - 3 * size), (4.6 * size, 4.4 * size, 7.6 * size), "silk", f"{n}_cocoon", weight=1.6)
        for k in range(3):
            c.ring(names[-1], (x, y, z - 6.5 * size + 3.2 * k * size), (3.6, 4.6, 3.8)[k] * size, 0.45, "hair", f"{n}_wrap", axis=(0.3, 0, 1), weight=1.9)

    # ---- how she moves ----
    HOME = {n: (0.0, 0.0, 0.0) for n in LEGS}
    STAND = dict(at=(0.0, 0.0), lean=0.0, belly=0.0, head=-4.0, jaw=4.0, near=(52.0, 64.0, -54.0), far=(60.0, 60.0, -38.0), feet=HOME, breath=0.0)

    def words(**more):
        return {**STAND, **more, "feet": {**HOME, **more.get("feet", {})}}

    def pose(at, lean, belly, head, jaw, near, far, feet, breath):
        """`at`: how far she is from her place. `lean`, `head`: against the ground, more is backwards. `belly`: against the breast. `jaw`: how far
        it is open. `near`, `far`: each wrist from its shoulder, and where the blade points. `feet`: ahead, height, turn."""
        p = {"belly": belly, "head": head - lean, "jaw_near": -jaw, "jaw_far": jaw * 0.9, "fang_near": -jaw * 0.5, "fang_far": jaw * 0.7}
        p["root"], p["thorax"] = (0.0, -4.0), 0.0
        c.reach(p, "post_0", "post_1", (ROOT[0] + at[0], ROOT[1] + at[1]), 1)
        p["thorax"] = shortest(lean - c.angles(p)["post_1"])
        for (l, _), (x, z, aim) in zip(SIDES, (near, far)):
            shoulder = c.points(p)[f"arm_{l}"][0]
            c.reach(p, f"arm_{l}", f"fore_{l}", (shoulder[0] + x, shoulder[1] + z), 1)
            c.aim(p, f"scythe_{l}", aim)
        for name, (_, _, foot, _, _, tip, bend, _) in LEGS.items():
            x, z, turn = feet[name]
            points = tip_of(name, foot + x - at[0], turn)
            dx, dz = rotate(tip, 0, points)
            c.reach(p, f"thigh_{name}", f"shin_{name}", (foot + x - dx, z - dz), bend)
            c.aim(p, f"tip_{name}", points)
        p["breath"] = breath
        return p

    def alive(frames, heat):
        """Light in the lantern, the brood in it, and a belly that breathes."""
        poses = [pose(**f) for f in frames]
        for i, (p, h) in enumerate(zip(poses, heat)):
            seen = (glow[h], brood[i % 8])
            p["scale"] = {n: (1 + 0.035 * p["breath"], 1 + 0.02 * p["breath"]) for n in ("belly", *seen)}
        show(poses, {i: (glow[h], brood[i % 8]) for i, h in enumerate(heat)})
        return poses

    def quiet(i):
        s, t = 0.5 - 0.5 * math.cos(2 * math.pi * i / 8), math.sin(2 * math.pi * i / 8)
        return words(at=(1.6 * t, -3.0 * s), lean=1.2 * s, belly=-3.2 * s, head=-4 - 2 * s, jaw=4 + 7 * (0.5 - 0.5 * math.cos(4 * math.pi * i / 8)), near=(52 + 1.5 * t, 64 - 1.5 * s, -54 - 7 * s), far=(60 + 1.2 * s, 60 - 2.0 * t, -38 + 6 * t),
                     feet={"a_near": (0, 6.0 * (i == 5) + 3.0 * (i == 6), 5.0 * (i == 5))}, breath=s)

    TIP = heading((0, 0), (88, -17)), math.hypot(88, 17)

    def planted(w, **tips):
        """The same words with the points of the scythes in the ground. `tips`: side -> (x, where the blade points)."""
        w = {**w}
        p = pose(**w)
        for l, (x, aim) in tips.items():
            shoulder, back = c.points(p)[f"arm_{l}"][0], rotate(TIP[1], 0, aim + TIP[0])
            w[l] = (x - back[0] - shoulder[0], 0.5 - back[1] - shoulder[1], aim)
        return w

    def point_of(w, l):
        a, b = c.points(pose(**w))[f"scythe_{l}"]
        dx, dz = rotate(TIP[1], 0, heading(a, b) + TIP[0])
        return a[0] + dx, a[1] + dz

    calm = [quiet(i) for i in range(8)]
    idle = alive(calm, (0, 0, 1, 2, 2, 2, 1, 0))
    show(idle, {2: blink})
    c.animate("idle", idle, [9] * 8, loop=True)

    # Each foot stands for five of eight drawings and goes back seven units in each: sixty units a second
    def step(name, i):
        p = (i / STEPS + LEGS[name][7]) % 1 * STEPS
        if p < 5:
            return 7.0 * (2 - p), 0.0, 0.0
        x, z, turn = ((-12.0, 10.0, -14.0), (2.0, 17.0, 2.0), (14.0, 7.0, 10.0))[round(p) - 5]
        return x + 0.7 * z * LEGS[name][6], z, turn  # a leg that is lifted reaches out, or it would fold over the body

    def going(i):
        t = 2 * math.pi * i / STEPS
        fall, sway = math.cos(2 * t - 0.8), math.sin(t)
        return words(at=(1.5 * sway, -3.0 - 2.2 * fall), lean=-1.5 + 1.4 * math.sin(2 * t), belly=-1.0 + 2.6 * math.sin(2 * t - 1.3), head=-5 + 1.5 * fall, jaw=6 + 4 * sway,
                     near=(50 + 5 * sway, 62 + 2 * fall, -56 - 5 * sway), far=(60 - 5 * sway, 60 + 2 * fall, -40 + 5 * sway), feet={n: step(n, i) for n in LEGS}, breath=0.5 + 0.5 * math.sin(2 * t))

    c.animate("walk", alive([going(i) for i in range(STEPS)], (0, 1, 1, 0, 0, 1, 1, 0)), [7] * STEPS, loop=True, wind=(-0.03, 0))

    # ---- both scythes ----
    crouch = words(at=(-6, -6), lean=-1, belly=-3, head=-3, jaw=2, near=(38, 58, -70), far=(48, 54, -58), breath=1.0)
    rise = words(at=(-10, 5), lean=12, belly=-6, head=4, jaw=14, near=(20, 74, 60), far=(34, 72, 48), feet={"a_near": (2, 16, 12), "a_far": (-8, 20, 14)}, breath=0.6)
    top = words(at=(-15, 10), lean=22, belly=-10, head=12, jaw=26, near=(-2, 68, 152), far=(18, 68, 140), feet={"a_near": (4, 36, 24), "a_far": (-16, 46, 30)}, breath=0.3)
    over = words(at=(0, 2), lean=9, belly=-10, head=2, jaw=30, near=(44, 52, 62), far=(50, 46, 72), feet={"a_near": (14, 22, 10), "a_far": (0, 26, 14)})
    down = dict(a_near=(22, 0, 0), a_far=(8, 0, 0))
    first = planted(words(at=(10, -3), lean=-4, belly=-10, head=-2, jaw=28, far=(56, 58, 30), feet=down), near=(146, -42))
    both = planted(words(at=(14, -5), lean=-6, belly=-17, head=0, jaw=22, feet=down), near=(146, -47), far=(182, -40))
    sunk = planted(words(at=(13, -5), lean=-6, belly=-12, head=-1, jaw=12, feet=down, breath=0.6), near=(146, -46), far=(182, -39))
    drag = planted(words(at=(9, -5), lean=-4, belly=-4, head=-3, jaw=6, feet=down, breath=1.0), near=(144, -40), far=(179, -34))
    loose = words(at=(4, -3), lean=-2, belly=0, head=-4, jaw=8, near=(56, 56, -40), far=(64, 52, -28), feet={"a_near": (13, 9, 0), "a_far": (8, 0, 0)}, breath=0.7)
    strike = [between(calm[0], crouch, 0.6), crouch, rise, top, over, first, both, sunk, drag, loose, between(loose, calm[0], 0.55), between(loose, calm[0], 0.85)]
    strike[10]["feet"].update(a_near=(3.0, 3.0, 0.0), a_far=(4.0, 7.0, 0.0))
    strike[11]["feet"].update(a_near=(0.0, 0.0, 0.0), a_far=(0.0, 0.0, 0.0))

    # ---- venom ----
    swell = words(at=(-5, -5), lean=1, belly=8, head=-6, jaw=0, near=(40, 56, -76), far=(50, 54, -62), breath=2.0)
    curl = words(at=(-11, 3), lean=9, belly=13, head=6, jaw=12, near=(34, 68, -20), far=(56, 58, -14), feet={"a_far": (-6, 10, 8)}, breath=1.4)
    rear = words(at=(-16, 7), lean=16, belly=9, head=24, jaw=32, near=(20, 64, 48), far=(64, 50, 18), feet={"a_near": (6, 14, 10), "a_far": (-10, 26, 20)}, breath=0.4)
    spew = words(at=(13, -2), lean=-3, belly=-15, head=2, jaw=42, near=(4, 70, 112), far=(58, 58, 44), feet=dict(a_near=(20, 0, 0), a_far=(6, 0, 0)), breath=-1.0)
    spent = words(at=(8, -4), lean=-2, belly=-6, head=-4, jaw=26, near=(26, 68, 40), far=(62, 56, 0), feet=dict(a_near=(20, 0, 0), a_far=(6, 0, 0)))
    spit = [between(calm[0], swell, 0.6), swell, curl, between(curl, rear, 0.75), rear, between(rear, spew, 0.75), spew, {**spew, "at": (11, -3), "head": 0.0, "jaw": 38.0}, between(spew, spent, 0.6), spent,
            between(spent, calm[0], 0.5), between(spent, calm[0], 0.85)]
    spit[3]["feet"].update(a_near=(5.0, 9.0, 7.0))
    spit[5]["feet"].update(a_near=(16.0, 5.0, 0.0), a_far=(2.0, 8.0, 0.0))
    spit[10]["feet"].update(a_near=(9.0, 8.0, 0.0), a_far=(6.0, 0.0, 0.0))
    spit[11]["feet"].update(a_near=(0.0, 0.0, 0.0), a_far=(2.0, 5.0, 0.0))

    # ---- the cry ----
    hush = words(at=(-3, -7), lean=-1, belly=4, head=-8, jaw=0, near=(30, 50, -84), far=(36, 48, -70), breath=1.8)
    cry = words(at=(-11, 9), lean=20, belly=-9, head=34, jaw=46, near=(-22, 68, 146), far=(66, 54, 52), feet={"a_near": (6, 30, 20), "a_far": (0, 44, 26)}, breath=-0.6)

    def wail(i):
        k = 1 if i % 2 else -1
        return {**cry, "at": (-11 + 1.3 * k, 9 - 0.7 * k), "head": 34 + 3.0 * k, "jaw": 46 + 4.0 * k, "belly": -9 - 2.0 * k, "near": (-22, 68 + k, 146 + 4 * k), "far": (66, 54 - k, 52 + 5 * k),
                "feet": {**HOME, "a_near": (6, 30 + 3 * k, 20), "a_far": (0, 44 - 3 * k, 26)}}

    scream = [between(calm[0], hush, 0.6), hush, {**hush, "at": (-4, -8), "belly": 6.0}, *(wail(i) for i in range(5)), between(cry, calm[0], 0.6), between(cry, calm[0], 0.9)]
    scream[9]["feet"].update(a_near=(0.0, 0.0, 0.0), a_far=(0.0, 3.0, 0.0))

    # ---- what flies, cracks and splashes; along the ground, where nobody carries it away ----
    def beside(x, y, to):
        """The x at the depth `to` that the camera sees where `x` is at the depth `y`."""
        return x + (y - to) * SKEW

    def trail(bone, pivot, a, b, wide, y, since=0.0):
        """The way of a point from `a` to `b` as three bands of light, widest and hottest where it is now."""
        (a0, r0), (a1, r1) = ((heading(pivot, q), math.dist(pivot, q)) for q in (a, b))
        for n, (part, material) in enumerate(((1.0, "trail_0"), (0.62, "trail_1"), (0.24, "trail_2"))):
            outer, inner = [], []
            for k in range(29):
                t = since + (1 - since) * k / 28
                thick = part * wide * (k / 28) ** 1.3 * min(1.0, 0.25 + (28 - k) / 4)
                for line, d in ((outer, r0 + (r1 - r0) * t), (inner, r0 + (r1 - r0) * t - thick)):
                    dx, dz = rotate(d, 0, a0 + (a1 - a0) * t)
                    line.append((pivot[0] + dx, max(pivot[1] + dz, 0.0)))
            c.plate(bone, outer + inner[::-1][:-1], y - 0.8 * n, material, f"{kind(bone)}_{y}_{n}", thick=0.4, weight=0.9)

    ways = {l: [point_of(w, l) for w in (top, over, first, both)] for l in ("near", "far")}
    trail("slash_0", (12, 90), *ways["near"][:2], 26, -14, since=0.8)
    trail("slash_0", (24, 90), *ways["far"][:2], 20, 26, since=0.8)
    trail("slash_1", (12, 62), *ways["near"][1:3], 50, -14)
    trail("slash_1", (26, 70), *ways["far"][1:3], 26, 26)
    trail("slash_2", (30, 62), *ways["far"][2:], 46, 26)
    trail("slash_2", (12, 62), *ways["near"][1:3], 16, -14, since=0.55)

    def above(before):
        """Whatever was built since then ends at the ground."""
        for piece in c.pieces[before:]:
            for vertex in piece.data.vertices:
                vertex.co.z = max(vertex.co.z, 0.0)

    def struck(bone, x, y, age, seed):
        """The ground where a scythe went in, `age` drawings later."""
        luck, name, start = random.Random(seed), f"{kind(bone)}_{seed}", len(c.pieces)
        side = "" if y < 0 else "_far"
        if age < 2:
            star(c, bone, (x, y - 6, 4), (36, 20)[age], "flash" if age == 0 else "spark", f"{name}_star", points=11, inner=0.30, turn=11 * age, seed=seed + age, weight=2.0)
            streaks(c, bone, (x, y - 4, 2), (16, 32)[age], (46, 48)[age], "spark", f"{name}_ray", 13, arc=(8, 172), r=1.4 - 0.3 * age, seed=seed + age, weight=1.7)
        grown = (0.55, 1.0, 1.0, 0.92, 0.7, 0.4, 0.15)[age]
        for k in range(8):  # slabs that came up
            dx = (k - 3.5) * 5.2 + luck.uniform(-1.5, 1.5)
            tall = (29 - 3.6 * abs(k - 3.5) + luck.uniform(-3, 6)) * grown
            c.spike(bone, (x + dx, y + 3 * (k % 2) - 4, -0.5), (x + dx * 1.9, y + 3 * (k % 2) - 4, tall), 5.6 - 0.5 * abs(k - 3.5), "stone", f"{name}_slab_{k % 3}{side}", sides=5, weight=1.2)
        for k in range(14):  # chips, thrown once and falling since
            u, w, t, size = luck.uniform(-9, 7.5), luck.uniform(13, 31), age + 0.7, luck.uniform(1.3, 3.0)
            px, pz = x + u * t, 2 + w * t - 3.9 * t * t
            if pz > 0.8:
                c.plated(bone, (px, y - 3, pz), (size, size, size * 0.8), "stone", f"{name}_chip_{k % 3}{side}", tilt=70 * age + 40 * k, sides=5, rows=4, weight=1.5)
        if age > 0:
            for d in (-1, 1):
                for k in range(5):
                    size = (5.6, 7.0, 6.2, 4.6, 3.0, 1.7)[age - 1] * luck.uniform(0.6, 1.1)
                    px, pz = x + d * (8 + 6.5 * age ** 0.6 + 4.4 * k * luck.uniform(0.7, 1.2)), size * 0.6 + luck.uniform(0, 2.2) * age ** 0.8 * (1 if k < 3 else 0.4)
                    c.ball(bone, (px, y - 7 - k % 2, pz), (size * 1.25, size, size * 0.85), "dust", f"{name}_dust_{k % 3}{side}", weight=1.0)
        above(start)

    for i, bone in enumerate(boom):
        struck(bone, beside(146, -20, -28), -28, i, 11)
        if i:
            struck(bone, beside(182, 20, 26), 26, i - 1, 23)
    x, y, z = c.plane["scythe_near"][1][0] + 80, -24, c.plane["scythe_near"][1][1] - 9
    star(c, glint[0], (x, y, z), 17, "flash", "glint", points=4, inner=0.13, turn=20, weight=2.4)

    for i, names in enumerate((("thigh_c_near", "thigh_b_near"), ("thigh_a_near", "thigh_b_near"), ("thigh_a_near", "arm_near"))):  # the light on its way from the belly to the mouth
        for n in names:
            (px, pz), py = c.plane[n][1], c.depths[n][0]
            c.ball(flow[i], (px, py - 1.5, pz), (8.2, 7, 8), "venom", f"flow_{n}", weight=1.7)
        c.ball(flow[i], (-14 + 18 * i, -4, 53 + i), (12, 9.5, 6.5), "venom", "flow_low", weight=1.3)
    for i, bone in enumerate(gather):
        streaks(c, bone, lips, 48 - 7 * i, 25 - 4 * i, "venom", kind(bone), 12 + 3 * i, arc=(-110, 130), r=1.2 + 0.2 * i, seed=i, weight=1.7)
        c.ball(bone, (lips[0] - 2, lips[1] - 1, lips[2]), (4 + 3.2 * i, 3 + 2 * i, 4 + 3.0 * i), "venom", f"{kind(bone)}_drop", weight=1.8)
        if i:
            star(c, bone, (lips[0] - 2, lips[1] - 12, lips[2]), 7 + 5 * i, "trail_2", f"{kind(bone)}_star", points=4, inner=0.2, turn=30 * i, seed=i, weight=2.0)
    for i, bone in enumerate(spurt):
        star(c, bone, (lips[0] + 4, lips[1] - 14, lips[2]), 34 - 12 * i, "venom", f"{kind(bone)}_a", points=11, seed=i, weight=1.6)
        star(c, bone, (lips[0] + 4, lips[1] - 15, lips[2]), 20 - 7 * i, "trail_2", f"{kind(bone)}_b", points=8, turn=13, seed=5 + i, weight=1.9)
        streaks(c, bone, lips, 26 + 12 * i, 50 + 14 * i, "venom", kind(bone), 12, arc=(-32, 50), r=1.4, seed=9 + i, weight=1.7)

    def where(w, bone, point):
        """Where a point of a bone is in the picture once she stands like that."""
        p = pose(**w)
        head, rest = c.points(p)[bone][0], c.plane[bone][1]
        dx, dz = rotate(point[0] - rest[0], point[2] - rest[1], c.angles(p)[bone])
        return head[0] + dx, head[1] + dz

    out = where(spew, "head", lips)

    def splash(bone, x, y, age, seed):
        name, luck, before = f"{kind(bone)}_{seed}", random.Random(seed), len(c.pieces)
        if age == 0:
            star(c, bone, (x, y - 3, 4), 21, "venom", f"{name}_a", points=10, seed=seed, weight=1.7)
            star(c, bone, (x, y - 4, 4), 12, "trail_2", f"{name}_b", points=7, seed=seed + 1, weight=1.9)
        if age < 3:
            streaks(c, bone, (x, y - 2, 1), (10, 17, 25)[age], (30, 34, 34)[age], "venom", f"{name}_drop", 11 - 2 * age, arc=(18, 162), r=(1.9, 1.5, 1.0)[age], squash=(1.0, 1.0, 0.8)[age], seed=seed, weight=1.7)
            for k in range(7):  # the crown of the splash
                a = math.radians(30 + 20 * k)
                tall = (12, 20, 11)[age] * luck.uniform(0.7, 1.1)
                c.tuft(bone, (x + 9 * math.cos(a), y, 0.5), (x + (9 + tall * 0.8) * math.cos(a), y, tall * (0.5 + 0.6 * math.sin(a))), 3.0 - 0.5 * age, "venom", f"{name}_crown_{k % 2}", curve=0.2 * (1 if k < 3 else -1), weight=1.4)
        wide = (9, 15, 19, 17, 12)[age]
        c.ball(bone, (x, y - 5, 1.5), (wide, 6, 2.1), "venom", f"{name}_pool", weight=1.4)
        for k in range(3 if age else 0):
            c.ball(bone, (x + luck.uniform(-0.7, 0.7) * wide, y - 8, 2.4 + 1.2 * k), (1.8 - 0.3 * k, 1.5, 1.8 - 0.3 * k), "venom", f"{name}_bubble_{k}", weight=1.7)
        if age:  # threads that stay between the ground and nothing
            size = (0, 21, 25, 23, 17)[age]
            for k in range(6):
                a = math.radians(14 + 30.4 * k)
                c.limb(bone, (x, y + 2, 0.6), (x + size * math.cos(a), y + 2, 0.6 + size * math.sin(a) * 0.9), 0.5, 0.35, "silk", f"{name}_web", weight=2.0)
            for part in (0.45, 0.8):
                web = [(x + size * part * (1 if j % 2 == 0 else 0.86) * math.cos(math.radians(14 + 15.2 * j)), y + 2, 0.6 + size * part * (1 if j % 2 == 0 else 0.86) * math.sin(math.radians(14 + 15.2 * j)) * 0.9) for j in range(11)]
                c.sweep(bone, web, [0.4] * 11, "silk", f"{name}_web", sides=4, weight=2.0)
        above(before)

    for k, (goal, lasts, high, y, size) in enumerate(((150, 1, 4, -22, 1.0), (184, 2, 15, -16, 1.2), (216, 3, 30, -10, 0.95))):
        way = lambda f: (out[0] + 6 + (goal - out[0] - 6) * f, out[1] * (1 - f) + 4 * high * f * (1 - f) + 2)
        for i, bone in enumerate(volley):
            if i >= lasts:
                if i - lasts < 5:
                    splash(bone, goal, y, i - lasts, 40 + k)
                continue
            f = (i + 0.75) / lasts
            line = [way(max(f - 0.30 + 0.05 * j, 0.0)) for j in range(7)]
            c.sweep(bone, [(px, y, pz) for px, pz in line], [size * v for v in (0.3, 1.0, 1.9, 3.0, 4.2, 5.4, 5.0)], "venom", f"{kind(bone)}_glob_{k}", sides=8, weight=1.6)
            px, pz = line[-1]
            c.ball(bone, (px, y, pz), (6.6 * size, 5.5 * size, 5.6 * size), "venom", f"{kind(bone)}_glob_{k}", weight=1.6)
            c.ball(bone, (px + 1, y - 6 * size, pz + 0.6), (3.4 * size, 1.5, 2.8 * size), "trail_2", f"{kind(bone)}_core_{k}", weight=1.9)
            c.sweep(bone, [(*q[:1], y + 3, q[1] + 1.2 * math.sin(1.5 * n + k)) for n, q in enumerate(way(f * m / 12) for m in range(13))], [0.5] * 13, "silk", f"{kind(bone)}_thread_{k}", sides=4, weight=1.9)
            for j in range(4):
                qx, qz = way(max(f - 0.12 - 0.09 * j, 0.02))
                c.ball(bone, (qx, y - 2, qz + (5 + 2 * j) * (1 if (j + i) % 2 else -1)), (1.7 - 0.25 * j, 1.4, 1.5 - 0.2 * j), "venom", f"{kind(bone)}_bit_{k}{j % 2}", weight=1.8)

    mouth = where(cry, "head", lips)
    for i, bone in enumerate(rings):
        for n in range(3):
            age = i - n
            if not 0 <= age < 5:
                continue
            far, thick = 26 + 24 * age, (13, 12, 10, 8, 5)[age]
            low = -math.degrees(math.asin(min(1.0, (mouth[1] - 3) / far)))
            for part, shift, material in ((1.0, 0.0, ("spark", "trail_1", "trail_1", "trail_0", "trail_0")[age]), (0.42, 0.0, ("flash", "flash", "trail_2", "trail_1", "trail_1")[age])):
                y = 40 if part == 1.0 else 39
                wave(c, bone, (mouth[0], y, mouth[1]), far, thick * part, material, f"ring_{n}_{part}", arc=(max(low, -58), 76), weight=1.0)
                wave(c, bone, (mouth[0], y, mouth[1]), far, thick * part * 0.6, material, f"ring_{n}_{part}", arc=(84, 118), weight=1.0)
        if i < 4:
            streaks(c, bone, (mouth[0], -26, mouth[1]), 20 + 10 * i, 36 + 15 * i, "spark" if i < 2 else "venom", "ring_spray", 9, arc=(-42, 62), r=1.3 - 0.2 * i, seed=60 + i, weight=1.7)
    for i, bone in enumerate(shake):  # the ground jumps
        luck, start = random.Random(3), len(c.pieces)
        for k in range(16):
            px, tall, size = luck.uniform(-150, 190), luck.uniform(4, 15), luck.uniform(0.9, 2.2)
            c.plated(bone, (px, -34, 0.8 + tall * abs(math.sin(1.1 * i + k * 1.7))), (size, size, size * 0.8), "stone", f"{kind(bone)}_pebble_{k % 3}", tilt=50 * i + 30 * k, sides=5, rows=4, weight=1.5)
        for name in ("b_near", "c_near", "b_far", "c_far"):
            side, foot = LEGS[name][0], LEGS[name][2]
            puffs(c, bone, (foot, side * 32, 0.5), 5 + 3 * i, 9 + 4 * i, (3.2, 3.6, 3.0, 2.3, 1.5)[i], "dust", f"{kind(bone)}_{name}", 6, arc=(0, 180), squash=0.22, seed=i, weight=1.0)
        above(start)

    blows = alive(strike, (0, 1, 2, 3, 3, 3, 3, 2, 1, 0, 0, 0))
    show(blows, {3: (*glint, *flare[1:]), 4: slash[:1], 5: (*slash[1:2], *boom[:1]), 6: (*slash[2:], *boom[1:2]), **{i: boom[i - 5 : i - 4] for i in range(7, 12)}})
    c.animate("strike", blows, [5, 8, 6, 14, 2, 3, 3, 6, 8, 7, 7, 7], start=idle[0])
    spits = alive(spit, (1, 3, 3, 2, 1, 0, 0, 0, 0, 0, 0, 0))
    show(spits, {1: flow[:1], 2: (*flow[1:2], *gather[:1]), 3: (*flow[2:], *gather[1:2]), 4: gather[2:], 5: spurt[:1], 6: (*spurt[1:], *volley[:1]), **{i: volley[i - 6 : i - 5] for i in range(7, 12)}})
    c.animate("spit", spits, [6, 8, 6, 6, 12, 2, 3, 3, 4, 5, 7, 8], start=idle[0])
    cries = alive(scream, (0, 0, 0, 3, 2, 3, 2, 3, 1, 0))
    show(cries, {1: blink, 2: blink, **{i: (flare[(i + 1) % 2], shake[i - 3], rings[i - 3]) for i in range(3, 8)}, 8: rings[5:6], 9: rings[6:]})
    c.animate("scream", cries, [6, 7, 10, 3, 5, 5, 5, 5, 7, 8], start=idle[0])
    return c


if __name__ == "__main__":
    run(broodmother)
