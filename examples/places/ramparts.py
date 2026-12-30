"""The battlements of a mountain castle at sunset: roofs of slate, flags in the wind, a siege engine that shot its last bolt.

blender -b -P examples/places/ramparts.py -- build/ramparts

Layers from far to near: far, flags (8 drawings), mid, near, fire (6 drawings), creatures, front.

Lights, in pixels from the upper left corner (x, y, radius):
  torches, flickering  #ff9a3a  (72, 356, 200)  (348, 356, 200)  (932, 356, 200)  (1216, 356, 200)
  windows, steady      #ffb452  (180, 233, 50)  (202, 306, 50)  (152, 348, 50)  (312, 297, 45)  (908, 273, 45)  (1057, 268, 45)  (1099, 340, 45)
  the sun, low and to the left behind the far castle  #ffb070  (396, 226, 44)
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "skills/blender-sprites/scripts"))

from mathutils import Matrix, Vector, noise  # noqa: E402

from creature import SKEW, TURN, Creature, run  # noqa: E402

RAMPS = {
    "peak_haze": ["#573462", "#643c67", "#75486e", "#a05f6c"],
    "peak": ["#432a56", "#4f325f", "#603d68", "#8c5469"],
    "city": ["#35234a", "#3e2a53", "#4a325e", "#5a3e68", "#a4626a"],
    "city_roof": ["#2f2348", "#372a51", "#42335d", "#524069", "#b0706c"],
    "far_light": ["#d07a50", "#eca05c", "#ffc878", "#ffe2a4"],
    "snow": ["#7a4a72", "#94586f", "#b46c70", "#d88a72"],
    "wall_deep": ["#231a3b", "#2b2045", "#362952", "#47365f", "#8c5668"],
    "wall": ["#151028", "#201838", "#2e244a", "#40325c", "#58466e", "#b8725f"],
    "wall_shade": ["#110d22", "#18122e", "#211939", "#2e2348", "#41325a", "#7c4c58"],
    "wall_warm": ["#4a2d4e", "#683e57", "#86505b", "#a3645d", "#c07e64", "#eaaa7a"],
    "wall_dusk": ["#251a3c", "#36254b", "#4b3359", "#624260", "#7e5568", "#cc886c"],
    "emblem": ["#c8783a", "#e29a48", "#f0b45c", "#ffd284"],
    "tile": ["#10142c", "#19213f", "#263258", "#384870", "#506288", "#cc8c74"],
    "wood": ["#190f1f", "#2d1b2b", "#482d37", "#6a4640", "#92664c", "#d89a66"],
    "wood_deep": ["#140e1e", "#231829", "#362432", "#4e343a", "#6c493f", "#ac7656"],
    "void": ["#0d0a1b", "#0d0a1b", "#120e24", "#120e24"],
    "window": ["#e8843c", "#ffb452", "#ffdc8c", "#fff4cc"],
    "stone": ["#110d1f", "#1e1930", "#302945", "#473e5c", "#625574", "#bd8474"],
    "stone_fire": ["#140e1f", "#261c2f", "#3f3046", "#5e4858", "#846464", "#e8a474"],
    "paving": ["#171226", "#28213c", "#3d3454", "#564a6b", "#726480", "#cf987e"],
    "iron": ["#0e0c1a", "#201e34", "#393a55", "#5d6179", "#9496a4", "#f0c4a0"],
    "red": ["#220c20", "#46142c", "#742236", "#a43a40", "#d46c50"],
    "blue": ["#101a38", "#1a2f58", "#2b4d7e", "#4a78a2", "#8cb4c0"],
    "cloth": ["#4a2030", "#7c3a32", "#b86034", "#e89644", "#ffd27c"],
    "sigil": ["#4c1230", "#741d34", "#a03038", "#cc5444"],
    "ivy": ["#121a28", "#1a2c30", "#294438", "#44623e", "#768448", "#d0ac5c"],
    "rope": ["#2a1c2a", "#4e3638", "#7e5c48", "#b48c62"],
    "flame_edge": ["#d83c1c", "#ee5a20", "#f87828", "#ff9a3a"],
    "flame": ["#ff9a30", "#ffb63e", "#ffcc54", "#ffe07c"],
    "heart": ["#ffe690", "#fff4bc", "#fffbe0", "#ffffff"],
    "front": ["#07040d", "#0b0815", "#140e22", "#38203a"],
}
COS = math.cos(math.radians(TURN))
TORCHES = (-284, -146, 146, 288)
BOWL = 50  # how high the coals lie
# The flagpoles: x, height of the tip, size of the flag
POLES = ((-232, 231, 1.0), (-162, 178, 0.78), (138, 196, 0.85), (286, 233, 0.9), (-306, 206, 0.7))


def at(x, y, z):
    """The point of the turned model that lies at `x` in the picture."""
    return x / COS - y * SKEW, y, z


class Heap:
    """Many small solids, joined to one mesh for each layer, material and group."""

    def __init__(self, c):
        self.c, self.bins = c, {}

    def add(self, bone, vertices, faces, material, group, weight=1.0):
        points, sides = self.bins.setdefault((bone, material, group, weight), ([], []))
        first = len(points)
        points += [tuple(v) for v in vertices]
        sides += [tuple(first + i for i in face) for face in faces]

    def build(self):
        for (bone, material, group, weight), (points, sides) in self.bins.items():
            self.c.mesh(points, sides, [{bone: 1.0}] * len(points), material, group, weight=weight)

    def box(self, bone, center, size, material, group, edge=1.0, turn=0.0, pitch=0.0, yaw=0.0, weight=1.0):
        """A cut stone or a beam; all its edges are bevelled by the same measure."""
        half = [s / 2 for s in size]
        edge = min(edge, 0.45 * min(size))
        vertices, number = [], {}
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    for axis in range(3):
                        number[sx, sy, sz, axis] = len(vertices)
                        vertices.append([s * (h - (0 if i == axis else edge)) for i, (s, h) in enumerate(zip((sx, sy, sz), half))])
        faces = [[number[(*s, a)] for a in range(3)] for s in {k[:3] for k in number}]
        for a in range(3):
            b, d = (a + 1) % 3, (a + 2) % 3

            def corner(sa, sb, sd, axis):
                s = [0, 0, 0]
                s[a], s[b], s[d] = sa, sb, sd
                return number[(*s, axis)]
            for sa in (-1, 1):
                faces.append([corner(sa, *s, a) for s in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
                for sb in (-1, 1):
                    faces.append([corner(sa, sb, -1, a), corner(sa, sb, 1, a), corner(sa, sb, 1, b), corner(sa, sb, -1, b)])
        m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Rotation(math.radians(-turn), 4, "Y") @ Matrix.Rotation(math.radians(pitch), 4, "X")
        self.add(bone, [m @ Vector(v) for v in vertices], faces, material, group, weight)

    def lathe(self, bone, center, profile, material, group, sides=16, tilt=0.0, weight=1.0, uneven=None):
        """`profile`: (radius, height) from top to bottom."""
        m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(-tilt), 4, "Y")
        points = []
        for i, (r, z) in enumerate(profile):
            for k in range(sides):
                a = 2 * math.pi * k / sides
                f = uneven(i, k) if uneven else 1.0
                points.append(m @ Vector((r * f * math.cos(a), r * f * math.sin(a), z)))
        faces = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(len(profile) - 1) for k in range(sides)]
        self.add(bone, points, faces, material, group, weight)

    def leaf(self, bone, a, b, wide, material, group, weight=1.0):
        """Two halves with a fold between them, wide at a third of its length."""
        a, b = Vector(a), Vector(b)
        side = (b - a).cross(Vector((0, 1, 0))).normalized() * wide
        thick = a + (b - a) * 0.35
        self.add(bone, [a, thick + side, b, thick - side, thick + Vector((0, -wide * 0.8, 0))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], material, group, weight)


def ramparts():
    c = Creature("ramparts", (640, 270), RAMPS, ground=31, center_x=0)
    c.glowing = ("far_light", "window", "flame_edge", "flame", "heart")
    c.wear = 0.16
    c.textures = {"tile": ("scales", 4.2, 0.42), "city_roof": ("scales", 3.0, 0.25), "wood": ("grain", 1.8, 0.24), "wood_deep": ("grain", 1.8, 0.24), "paving": ("cracks", 16.0, 0.26), "stone": ("cracks", 19.0, 0.24),
                  "wall": ("cracks", 24.0, 0.18), "stone_fire": ("cracks", 19.0, 0.24), "iron": ("hammered", 2.2, 0.25), "ivy": ("hammered", 2.4, 0.3), "red": ("scratches", 1.4, 0.3), "blue": ("scratches", 1.4, 0.3)}
    flags, fires = tuple(f"flags_{i}" for i in range(8)), tuple(f"fire_{i}" for i in range(6))
    layers = ("far", "mid", "near", "front", *flags, *fires)
    bones = {"place": (None, (0, 0, 0), (0, 0, 10))}
    for layer in layers:
        bones[layer] = ("place", (0, 0, 0), (0, 0, 10))
    c.skeleton(bones)
    c.hidden = layers
    heap = Heap(c)
    luck = random.Random(4)

    def fire_lit(x, z):
        near = min(math.hypot(x - t, (z - BOWL) * 1.15) for t in TORCHES)
        return "stone_fire" if near < 37 * luck.uniform(0.92, 1.08) else "stone"

    def beam(bone, a, b, r, material="wood", group="beam", sides=4, weight=1.2):
        c.sweep(bone, [at(*a), at(*b)], [r, r], material, group, sides=sides, smooth=False, weight=weight)

    def rope(bone, a, b, sag, r, material="rope", group="rope", weight=1.6):
        points = [at(*(p + (q - p) * t for p, q in zip(a[:2], b[:2])), a[2] + (b[2] - a[2]) * t - sag * 4 * t * (1 - t)) for t in (i / 12 for i in range(13))]
        c.sweep(bone, points, [r] * 13, material, group, sides=4, weight=weight)

    def round_wall(bone, x, y, r, z0, z1, material, group, tall=9.0, wide=11.0, flare=0.0, shaded=0):
        """Courses of stones around a tower; only the half that can be seen. The sun colours its left side, a roof or a crown shades the
        upper courses."""
        c.sweep(bone, [at(x, y, z0), at(x, y, z1)], [(r - 2.2) * (1 + flare), r - 2.2], material, f"{group}_core", sides=20)
        count, courses = max(8, round(2 * math.pi * r / wide)), max(1, round((z1 - z0) / tall))
        cx, cy, _ = at(x, y, 0)
        for row in range(courses):
            z = z0 + (z1 - z0) * (row + 0.5) / courses
            rr = r * (1 + flare * (1 - (row + 0.5) / courses) ** 2)
            for k in range(count):
                a = 360 * (k + 0.5 * (row % 2)) / count
                if math.sin(math.radians(a + TURN)) > 0.25:
                    continue
                left = -math.cos(math.radians(a + TURN)) + luck.uniform(-0.05, 0.05)
                tone = material if material != "wall" else "wall_shade" if row >= courses - shaded else "wall_warm" if left > 0.88 else "wall_dusk" if left > 0.62 else "wall"
                off = rr - 1.6 + luck.uniform(-0.35, 0.35)
                px, py = cx + off * math.cos(math.radians(a)), cy + off * math.sin(math.radians(a))
                heap.box(bone, (px, py, z), (3.4, 2 * math.pi * rr / count - 0.5, (z1 - z0) / courses - 0.5), tone, f"{group}{(k + row * 2) % 4}", edge=0.7, yaw=a)

    def crown(bone, x, y, r, z, material, group, teeth=12, high=9.0):
        """What carries the walkway of a tower, and the merlons on it."""
        cx, cy, _ = at(x, y, 0)
        heap.lathe(bone, (cx, cy, z), [(r + 5, 5), (r + 5.4, 4), (r + 5.4, 0), (r + 3.5, -1.2), (r - 1, -2)], material, f"{group}_ledge", sides=24)
        for k in range(teeth * 2):
            a = 180 * k / teeth
            if math.sin(math.radians(a + TURN)) > 0.3:
                continue
            u = (math.cos(math.radians(a)), math.sin(math.radians(a)))
            heap.box(bone, (cx + (r + 1.6) * u[0], cy + (r + 1.6) * u[1], z - 5), (5.5, 3.0, 8.5), material, f"{group}_corbel{k % 2}", edge=1.0, yaw=a)
            if k % 2:
                heap.box(bone, (cx + (r + 3.2) * u[0], cy + (r + 3.2) * u[1], z + 4 + high / 2), (3.6, 2 * math.pi * r / teeth * 0.62, high), material, f"{group}_tooth{k // 2 % 2}", edge=0.9, yaw=a)

    def roof(bone, x, y, r, z, high, group, material="tile", rows=None):
        """A cone of overlapping rows of slates, a little hollow, with a ball at its point."""
        rows = rows or max(4, round(high / 6))
        curve = lambda t: r * (1 - t) ** 1.25 + 0.7
        profile = []
        for k in range(rows, 0, -1):
            profile += [(curve(k / rows), high * k / rows), (curve((k - 1) / rows) + 1.0, high * (k - 1) / rows + 0.2)]
        profile.append((r * 0.8, -1.5))
        heap.lathe(bone, at(x, y, z), profile, material, group, sides=22, weight=1.1)
        c.ball(bone, at(x, y, z + high + 1), (1.5, 1.5, 1.8), "iron" if material == "tile" else material, f"{group}_ball", weight=1.6)

    def window(bone, x, y, z, wide, high, material, group, light="window", bars=True):
        """An arched window in its frame, facing the camera."""
        line = [(-wide / 2, 0), (wide / 2, 0)] + [(wide / 2 * math.cos(math.radians(a)), high - wide / 2 + wide / 2 * math.sin(math.radians(a))) for a in range(0, 181, 30)]
        put = lambda grow, deep, what, name, weight: c.plate(bone, [(at(x, y, 0)[0] + px * grow, z + (pz - high / 2) * (1 + (grow - 1) * wide / high) + high / 2) for px, pz in line], y - deep, what, name, thick=0.4, weight=weight)
        put(1.0 + 2.6 / wide, 0.0, material, f"{group}_frame", 1.5)
        put(1.0, 1.4, light, f"{group}_light", 2.0)
        if bars:
            for a, b in (((0, 0), (0, high)), ((-wide / 2, high * 0.5), (wide / 2, high * 0.5))):
                c.sweep(bone, [at(x + a[0], y - 2.6, z + a[1]), at(x + b[0], y - 2.6, z + b[1])], [0.42, 0.42], "void", f"{group}_bars", sides=4, weight=2.2)
        heap.box(bone, at(x, y - 1, z - 1.4), (wide + 5, 4, 2.4), material, f"{group}_sill", edge=0.6, weight=1.5)

    def masonry(bone, x0, x1, y, z0, z1, material, group, wide=15.0, tall=9.0, deep=5.0, gone=0.0, edge=0.9):
        """A straight wall of stones, no two joints over each other."""
        rows = max(1, round((z1 - z0) / tall))
        heap.box(bone, at((x0 + x1) / 2, y + deep / 2 + 2.4, (z0 + z1) / 2), ((x1 - x0) / COS - 1, 2.0, z1 - z0 - 1), material, f"{group}_back", edge=0.1)
        for row in range(rows):
            x, z = x0, z0 + (z1 - z0) * (row + 0.5) / rows
            first = True
            while x < x1 - 0.5:
                w = wide * luck.uniform(0.75, 1.3) * (0.55 if first and row % 2 else 1.0)
                w = x1 - x if x1 - x - w < wide * 0.45 else w
                if luck.random() >= gone:
                    heap.box(bone, at(x + w / 2, y + luck.uniform(-0.5, 0.5), z), (w / COS - 0.6, deep, (z1 - z0) / rows - 0.6), fire_lit(x + w / 2, z) if bone == "near" else material, f"{group}{luck.randrange(5)}", edge=edge)
                x, first = x + w, False

    def ivy(bone, x, y, z, long, wide, group, count):
        for k in range(count):
            t = luck.random() ** 0.8
            px, pz = x + wide * (1 - 0.6 * t) * luck.uniform(-1, 1), z - long * t
            heap.leaf(bone, at(px, y - luck.uniform(0, 1.5), pz), at(px + luck.uniform(-2.4, 2.4), y - 2.4, pz - luck.uniform(2.6, 4.6)), 1.6, "ivy", f"{group}{k % 4}", weight=1.15)

    # ---- far: mountains, and the city under its castle ----
    def mountain(x, y, high, wide, material, group, seed, snowy=False):
        """Ridges run down from its peak and part on the way; snow lies on what is high."""
        def uneven(i, k):
            return 1 + 0.75 * noise.noise((k * 0.62, i * 0.16, seed)) + 0.40 * noise.noise((k * 1.7, i * 0.55, seed + 9)) + 0.09 * (1 if k % 2 else -1)
        px, _, _ = at(x, y, 0)
        sides, steps = 24, (0, 0.05, 0.11, 0.18, 0.26, 0.36, 0.48, 0.63, 0.82, 1.08, 1.4)
        points = []
        for i, t in enumerate(steps):
            for k in range(sides):
                r = wide * 1.05 * t ** 1.2 * uneven(i, k)
                points.append((px + r * math.cos(2 * math.pi * k / sides), y + r * math.sin(2 * math.pi * k / sides), high * (1 - 0.98 * t + (0.16 * noise.noise((k * 0.9, i * 0.7, seed + 4)) if i else 0))))
        for i in range(len(steps) - 1):
            for k in range(sides):
                white = snowy and i < 3.2 + 5.0 * noise.noise((k * 0.8, seed, 2)) + (k % 2)
                heap.add("far", [points[i * sides + k], points[i * sides + (k + 1) % sides], points[(i + 1) * sides + (k + 1) % sides], points[(i + 1) * sides + k]], [(0, 1, 2, 3)], "snow" if white else material, f"{group}_snow" if white else group)

    for k, (x, high, wide) in enumerate(((-318, 150, 74), (-262, 118, 60), (-206, 104, 58), (-150, 92, 60), (-92, 88, 62), (-30, 96, 64), (34, 122, 70), (96, 158, 82), (158, 138, 72), (226, 164, 84), (296, 146, 78), (350, 120, 70), (-356, 120, 60))):
        mountain(x, 84 + 3 * (k % 3), high, wide, "peak_haze", f"haze{k % 4}", k, high > 120)
    for k, (x, high, wide) in enumerate(((-346, 92, 70), (-280, 74, 62), (-222, 66, 58), (-40, 54, 62), (20, 68, 62), (82, 86, 66), (146, 80, 64), (204, 98, 70), (270, 88, 70), (336, 96, 70))):
        mountain(x, 52 + 3 * (k % 3), high, wide, "peak", f"peak{k % 4}", 20 + k)
    mountain(-112, 40, 100, 60, "city", "crag", 41)
    mountain(-78, 38, 74, 54, "city", "crag_b", 43)

    def spire(x, y, z, r, high, top, group, lights=1):
        c.sweep("far", [at(x, y, z - 30), at(x, y, z + high)], [r, r], "city", f"{group}{int(x) % 3}", sides=10, smooth=False)
        heap.lathe("far", at(x, y, z + high), [(r + 1.4, 1.6), (r + 1.4, -0.6), (r, -2.2)], "city", f"{group}_rim", sides=10)
        heap.lathe("far", at(x, y, z + high + 1), [(0.3, top), (r * 0.55, top * 0.42), (r + 1.8, 0)], "city_roof", f"{group}_roof{int(x) % 2}", sides=10)
        for k in range(lights):
            heap.box("far", at(x + (-0.3 if k % 2 else 0.25) * r, y - r - 1, z + high - 7 - 9 * k), (1.7, 1, 3.0), "far_light", "far_light", edge=0.1, weight=1.9)

    heap.box("far", at(-108, 24, 64), (112, 12, 56), "city", "keep_low", edge=1.0)
    heap.box("far", at(-112, 20, 96), (62, 16, 26), "city", "keep", edge=1.0)
    heap.box("far", at(-102, 16, 116), (34, 14, 26), "city", "keep_high", edge=1.0)
    for k in range(9):
        heap.box("far", at(-139 + 6.8 * k, 14, 110.5), (3.6, 4, 4), "city", "keep", edge=0.3)
    for x, z, r, high, top, lights in ((-143, 84, 7, 40, 24, 2), (-126, 100, 5, 34, 21, 1), (-108, 110, 8, 44, 34, 3), (-92, 110, 5.5, 30, 24, 1), (-79, 84, 7, 32, 22, 2), (-160, 66, 5, 26, 18, 1), (-62, 60, 5.5, 30, 20, 1), (-118, 84, 4, 16, 14, 0)):
        spire(x, 10, z, r, high, top, "spire", lights)
    for k in range(9):  # the aqueduct that comes from the mountains
        x = -44 + 24 * k
        z = 62 + 1.6 * k
        heap.box("far", at(x, 26, z - 22), (6, 7, 52), "city", f"pier{k % 2}", edge=0.6)
        heap.box("far", at(x + 12, 26, z + 6), (27, 7, 5.5), "city", f"channel{k % 2}", edge=0.5, turn=3.6)
        for side in (-1, 1):
            heap.box("far", at(x + 12 + side * 6.6, 26, z - 0.5), (8, 6.5, 6), "city", f"pier{k % 2}", edge=0.4, turn=side * -34)
    for k in range(74):  # the town
        x = -338 + 9.3 * k + luck.uniform(-3, 3)
        z = 50 + 10 * noise.noise((k * 0.17, 0, 6)) + 12 * (abs(x) / 330) ** 2 - (k % 2) * 6
        w, y = luck.uniform(8, 13), -4 - 10 * (k % 2)
        heap.box("far", at(x, y, z - 38), (w, 8, 80), "city", f"house{k % 4}", edge=0.5)
        if k % 5 == 2:
            spire(x, y - 6, z - 4, luck.uniform(3.2, 4.6), luck.uniform(14, 24), luck.uniform(12, 18), "town", 1)
        else:
            px, _, _ = at(x, y, 0)
            top, h = z + 2, luck.uniform(5, 9)
            heap.add("far", [(px - w / 2 - 1, y - 5, top), (px + w / 2 + 1, y - 5, top), (px + w / 2 + 1, y + 5, top), (px - w / 2 - 1, y + 5, top), (px - w / 2 + 1, y, top + h), (px + w / 2 - 1, y, top + h)],
                     [(0, 1, 5, 4), (2, 3, 4, 5), (1, 2, 5), (3, 0, 4)], "city_roof", f"town_roof{k % 3}")
        if luck.random() < 0.55:
            heap.box("far", at(x + luck.uniform(-2, 2), y - 5, z - 4 - luck.uniform(0, 5)), (1.6, 1, 2.2), "far_light", "far_light", edge=0.1, weight=1.9)

    # ---- mid: the towers ----
    masonry("mid", -350, 350, 60, -36, 46, "wall_deep", "curtain", wide=21, tall=10, gone=0.02)
    for k in range(27):
        heap.box("mid", at(-344 + 26.5 * k, 60, 52), (15, 6, 12), "wall_deep", f"curtain_tooth{k % 2}", edge=1.0)

    round_wall("mid", -232, 10, 33, -10, 146, "wall", "big", flare=0.10, shaded=2)
    crown("mid", -232, 10, 33, 148, "wall", "big", teeth=13)
    round_wall("mid", -232, 10, 26, 150, 172, "wall", "drum", tall=8, shaded=1)
    roof("mid", -232, 10, 34, 171, 48, "roof_big")
    for dx, z, w, h in ((1, 116, 7, 14), (13, 80, 6.5, 13), (-12, 58, 6.5, 13), (6, 156, 6, 10)):
        window("mid", -232 + dx, 10 - math.sqrt(max(33 ** 2 - (dx + 9) ** 2, 1)) * (1 if z < 150 else 0.78) - 1.5, z, w, h, "wall", "tower_window")

    round_wall("mid", -162, 26, 18, -10, 108, "wall", "slim", wide=9, shaded=2)
    crown("mid", -162, 26, 18, 108, "wall", "slim", teeth=9, high=0.1)
    roof("mid", -162, 26, 26, 113, 53, "roof_slim")
    window("mid", -164, 6, 84, 6, 12, "wall", "slim_window")
    window("mid", -156, 6.5, 56, 5, 10, "wall", "slim_window")

    def bridge(x0, x1, y, z, high, material, group, spans):
        """A passage between two towers on pointed arches."""
        masonry("mid", x0, x1, y, z, z + high, material, group, wide=10, tall=7)
        step = (x1 - x0) / spans
        for k in range(spans):
            for i in range(9):
                a = 180 * (i + 0.5) / 9
                heap.box("mid", at(x0 + step * (k + 0.5) + step * 0.46 * math.cos(math.radians(a)), y, z - step * 0.42 + step * 0.42 * math.sin(math.radians(a)) + 1), (4.8, 6, 5.2), material, f"{group}{i % 4}", edge=0.7, turn=a - 90)
        for k in range(int((x1 - x0) / 9)):
            heap.box("mid", at(x0 + 4.5 + 9 * k, y - 1, z + high + 3.5), (5.4, 6, 7), material, f"{group}_tooth{k % 2}", edge=0.7)

    bridge(-203, -176, 24, 72, 16, "wall", "bridge_left", 1)
    round_wall("mid", -306, 40, 20, -10, 142, "wall_deep", "back_tower", wide=10)
    roof("mid", -306, 40, 27, 142, 50, "roof_back")
    window("mid", -303, 18, 104, 6, 12, "wall_deep", "back_window")

    # On the right: a slim tower, a passage, and the tower they never finished mending
    round_wall("mid", 138, 24, 19, -10, 122, "wall", "slim_right", wide=9, shaded=2)
    crown("mid", 138, 24, 19, 122, "wall", "slim_right", teeth=9, high=0.1)
    roof("mid", 138, 24, 27, 127, 57, "roof_right")
    window("mid", 134, 3, 96, 6, 13, "wall", "right_window")
    window("mid", 143, 3.5, 62, 5.5, 11, "wall", "right_window")
    bridge(155, 190, 22, 80, 16, "wall", "bridge_right", 1)
    window("mid", 173, 18, 84, 5, 9, "wall", "bridge_window")

    tx = 222
    round_wall("mid", tx, 14, 34, -10, 128, "wall", "torn", flare=0.08)
    for k in range(17):  # its upper edge, broken
        a = 180 + 180 * k / 16 - TURN
        up = 6 + 13 * abs(math.sin(k * 1.3 + 0.4)) * (1.0 if k > 6 else 0.5)
        px, py, _ = at(tx, 14, 0)
        for row in range(int(up // 7) + 1):
            heap.box("mid", (px + 32 * math.cos(math.radians(a)), py + 32 * math.sin(math.radians(a)), 131 + 7.6 * row), (4, 7.4, 7.2), "wall", f"torn{(k + row) % 4}", edge=0.8, yaw=a, turn=luck.uniform(-4, 4))
    for k in range(9):  # bare rafters
        a = math.radians(200 + 20 * k)
        foot = (tx + 34 * math.cos(a), 14 + 26 * math.sin(a), 136)
        end = 1.0 if k not in (2, 5) else 0.55
        tip = (tx + 2, 14, 196)
        beam("mid", foot, tuple(f + (t - f) * end for f, t in zip(foot, tip)), 1.4, "wood_deep", f"rafter{k % 3}", weight=1.3)
    for z, r in ((150, 26), (166, 17)):
        c.ring("mid", at(tx, 14, z), r, 1.1, "wood_deep", "hoop", squash=0.75, sides=18, weight=1.3)
    for dx, z, w, h in ((-14, 98, 7, 14), (8, 62, 7, 14)):
        window("mid", tx + dx, 14 - math.sqrt(33 ** 2 - (dx + 9) ** 2) - 2, z, w, h, "wall", "torn_window")
    front = -34  # the scaffold
    for k, x in enumerate((tx - 42, tx - 14, tx + 14, tx + 44)):
        beam("mid", (x, front, -10), (x + luck.uniform(-1, 1), front, 156 - 9 * (k % 2)), 1.35, "wood_deep", f"pole{k % 2}")
    for level, z in enumerate((44, 82, 120)):
        beam("mid", (tx - 48, front - 2, z - 3), (tx + 50, front - 2, z - 3), 1.1, "wood_deep", "rail")
        for k in range(8):
            if (level, k) in ((1, 5), (2, 1)):
                continue
            heap.box("mid", at(tx - 41 + 12 * k, front - 1, z), (12.6, 9, 1.8), "wood_deep", f"plank{k % 3}", edge=0.4, turn=luck.uniform(-2.5, 2.5), weight=1.2)
        side = 1 if level % 2 else -1
        beam("mid", (tx - 14 * side, front + 1.5, z - 36), (tx - 42 * side, front + 1.5, z - 3), 0.9, "wood_deep", "brace")
        beam("mid", (tx + 14 * side, front + 1.5, z - 36), (tx + 43 * side, front + 1.5, z - 3), 0.9, "wood_deep", "brace")
    for x, z0, z1 in ((tx + 22, 45, 84), (tx - 26, 83, 122)):  # ladders
        for dx in (0, 6):
            beam("mid", (x + dx, front - 5, z0), (x + dx + 5, front - 5, z1), 0.7, "wood_deep", "ladder", weight=1.5)
        for k in range(7):
            t = (k + 0.6) / 7
            beam("mid", (x + 5 * t, front - 5.4, z0 + (z1 - z0) * t), (x + 6 + 5 * t, front - 5.4, z0 + (z1 - z0) * t), 0.5, "wood_deep", "rung", weight=1.5)
    beam("mid", (tx + 40, front, 146), (tx - 4, front - 3, 170), 1.6, "wood_deep", "jib")  # a hoist with a stone in its rope
    beam("mid", (tx + 44, front, 122), (tx + 18, front - 1, 158), 1.1, "wood_deep", "brace")
    rope("mid", (tx - 3, front - 3, 169), (tx - 3, front - 3, 134), 0, 0.5)
    heap.box("mid", at(tx - 3, front - 3, 129), (12, 8, 9), "wall", "load", edge=1.0, turn=5, weight=1.2)

    masonry("mid", 268, 350, 34, -31, 170, "wall_deep", "keep", wide=16, tall=10)
    for k in range(6):
        heap.box("mid", at(272 + 14 * k, 31, 178), (9, 8, 13), "wall_deep", f"keep_tooth{k % 2}", edge=1.0)
    heap.box("mid", at(309, 30, 169), (92, 11, 4), "wall_deep", "keep_ledge", edge=1.0)
    round_wall("mid", 286, 22, 14, 140, 190, "wall", "turret", wide=8, tall=8, shaded=1)
    heap.lathe("mid", at(286, 22, 140), [(14, 1), (12, -6), (7, -14), (1, -22)], "wall", "turret_foot", sides=14)
    roof("mid", 286, 22, 20, 190, 34, "roof_turret")
    window("mid", 287, 5, 166, 5, 11, "wall", "turret_window")
    for x, z in ((300, 120), (312, 84), (296, 76)):
        window("mid", x, 28, z, 6.5, 13, "wall_deep", "keep_window")

    for x, tip, size in POLES:
        y = -2 if x != -306 else 30
        c.sweep("mid", [at(x, y, tip - 24 * size), at(x, y, tip + 2)], [0.9, 0.6], "wood", "flagpole", sides=5, weight=1.7)
        c.ball("mid", at(x, y, tip + 3), (1.3, 1.3, 1.5), "cloth", "flagpole_tip", weight=1.8)
    for x, y, z, long in ((-252, -28, 138, 46), (-212, -24, 138, 36)):  # banners on the great tower, with a burning sun
        px, _, _ = at(x, y, 0)
        fold = lambda u, v: y - 1.5 * math.sin(u * 0.55 + v * 0.10)
        for row in range(long):
            for k in range(24):
                aside = 0.75 * (k - 11.5)
                z1 = z - row
                z0 = z1 - 1 - (0 if row < long - 1 else 0.8 * abs(aside))
                x0, x1 = px + aside - 0.38, px + aside + 0.38
                far, turned = math.hypot(aside, z1 - z + 14), math.degrees(math.atan2(z1 - z + 14, aside)) % 45
                sun = far < 3.6 or (4.8 < far < 7.4 and abs(turned - 22.5) < 11) or abs(aside) > 7.8 or row in (long - 4, long - 5)
                heap.add("mid", [(x0, fold(k / 2, z1), z1), (x1, fold(k / 2 + 0.5, z1), z1), (x1, fold(k / 2 + 0.5, z0), z0), (x0, fold(k / 2, z0), z0)], [(0, 1, 2, 3)], "emblem" if sun else "red", "banner", 1.2)
        beam("mid", (x - 9, y - 1, z + 1), (x + 9, y - 1, z + 1), 0.9, group="banner_rod", weight=1.6)
    for x, y, z, long, wide, count in ((-262, -14, 100, 100, 13, 90), (-150, 6, 60, 46, 9, 44), (196, -10, 58, 50, 12, 50), (322, 24, 150, 70, 15, 60)):
        ivy("mid", x, y, z, long, wide, "ivy", count)

    # ---- flags: a wave that runs through the cloth ----
    for i, bone in enumerate(flags):
        for f, (x, tip, size) in enumerate(POLES):
            long, half, columns = 38 * size, 7.5 * size, 14
            points = []
            px, _, _ = at(x, 0, 0)
            for k in range(columns + 1):
                u = k / columns
                a = 2 * math.pi * (1.25 * u - i / 8 + f * 0.23)
                for v in range(5):
                    w = v / 4 * 2 - 1
                    reach = u * (1 - (0.20 * (1 - abs(w)) + 0.05 * (v % 2)) * u)
                    points.append((px + 1 + long * reach * 0.96 + 1.2 * u * math.sin(a), 4.6 * size * u ** 0.6 * math.sin(a + 0.5 * w), tip - 1.5 - half - w * half * (1 - 0.25 * u) - 5.0 * size * u * u + 3.0 * size * u * math.sin(a - 0.8)))
            for k in range(columns):
                for v in range(4):
                    n = k * 5 + v
                    heap.add(bone, [points[n], points[n + 5], points[n + 6], points[n + 1]], [(0, 1, 2, 3)], "sigil" if v in (1, 2) else "cloth", f"flag{f % 2}", 1.2)

    # ---- near: the walkway ----
    masonry("near", -352, 352, 26, 0, 20, "stone", "parapet", wide=17, tall=10, deep=8, edge=1.1)
    for k in range(17):
        x = -344 + 43 * k
        broken = k in (9, 13)
        if not broken:
            masonry("near", x - 13.5, x + 13.5, 26, 20, 37, "stone", f"merlon{k % 2}", wide=14, tall=8.5, deep=8, edge=1.1)
            heap.box("near", at(x, 26, 38.6), (32, 13, 4.2), "paving", f"cap{k % 2}", edge=1.2)
        else:
            heap.box("near", at(x - 7, 26, 25), (13, 8, 9), "stone", "merlon0", edge=1.2, turn=3)
            heap.box("near", at(x + 6, 26, 23), (11, 8, 6), "stone", "merlon1", edge=1.4, turn=-8)
        heap.box("near", at(x + 21.5, 26, 20.6), (18.5, 12, 3.0), "paving", f"sill{k % 2}", edge=0.9)
    for row in range(3):  # paving that falls towards the camera
        x = -372 + 11 * row
        while x < 372:
            w = luck.uniform(20, 32)
            y = 1 - 9.6 * row
            heap.box("near", at(x + w / 2, y - 4.8, -0.31 * (4.8 + 9.6 * row) - 1.6 + luck.uniform(-0.25, 0.05)), (w / COS - 0.9, 9.6, 3), "paving", f"slab{luck.randrange(5)}", edge=0.55, pitch=17.2, turn=luck.uniform(-0.4, 0.4))
            x += w
    heap.box("near", at(0, 8, -10), (780, 24, 19), "stone", "bed", edge=0.2)
    heap.box("near", at(0, 32, -4), (780, 2, 14), "stone", "bed", edge=0.2)
    x = -365
    while x < 365:  # the outer edge: a cornice on corbels
        w = luck.uniform(30, 44)
        heap.box("near", at(x + w / 2, -31, -13.6), (w / COS - 0.7, 8, 9.4), "paving", f"cornice{luck.randrange(4)}", edge=1.5)
        x += w
    masonry("near", -365, 365, -24, -40, -18, "stone", "outer", wide=22, tall=11, edge=1.0)
    for k in range(31):
        x = -360 + 24 * k
        heap.box("near", at(x, -31, -22), (9, 8, 8.5), "stone", f"corbel{k % 2}", edge=1.3, weight=1.1)
        heap.box("near", at(x, -28, -28.5), (7, 6, 6), "stone", f"corbel_low{k % 2}", edge=1.6, weight=1.1)
    for x, long, wide, count in ((-196, 13, 17, 46), (62, 11, 13, 32), (232, 14, 19, 50), (-40, 8, 8, 18)):
        ivy("near", x, -36, -11, long, wide, "ivy_low", count)
    for x, long, wide, count in ((-250, 30, 12, 50), (252, 28, 12, 44)):
        ivy("near", x, 18, 38, long, wide, "ivy_wall", count)
    for k in range(46):  # rubble; most of it below the broken merlons
        x = luck.choice((44, 214, luck.uniform(-330, 330))) + luck.uniform(-22, 22)
        r = luck.uniform(1.0, 2.8)
        y = luck.uniform(-20, 12)
        heap.box("near", at(x, y, max(0.0, r * 0.5) + min(0, 0.31 * y)), (r * 2.3, r * 2, r * 1.5), "stone", f"rubble{k % 3}", edge=0.5, turn=luck.uniform(-25, 25), weight=1.2)
    for x, y, w, turn in ((50, 12, 15, 24), (64, 8, 9, -12), (30, 14, 8, 6)):
        heap.box("near", at(x, y, w * 0.36), (w, 9, w * 0.62), "stone", "fallen", edge=1.3, turn=turn)

    def torch(x):
        for side in (-1, 0, 1):
            c.sweep("near", [at(x + side * 7.5, -4 + 5 * abs(side), -0.5), at(x + side * 2.2, -2, 9), at(x, -2, 20)], [1.0, 0.85, 0.9], "iron", "torch_leg", sides=5, weight=1.4)
        c.sweep("near", [at(x, -2, 12), at(x, -2, 42)], [1.25, 1.0], "iron", "torch_pole", sides=6, weight=1.3)
        for z in (20, 32):
            c.ring("near", at(x, -2, z), 1.7, 0.7, "iron", "torch_knot", sides=8, weight=1.6)
        heap.lathe("near", at(x, -2, 42), [(6.6, 8), (7.0, 6.6), (5.6, 3), (2.4, 0), (0.6, -1.4)], "iron", "torch_bowl", sides=12, weight=1.3)
        for k in range(6):
            a = math.radians(180 + 36 * k)
            c.spike("near", at(x + 6.4 * math.cos(a), -2 + 6 * math.sin(a), 48), at(x + 8.6 * math.cos(a), -2 + 8 * math.sin(a), 55), 0.8, "iron", "torch_tine", sides=4, weight=1.5)
        for k in range(5):
            c.ball("near", at(x - 4.4 + 2.2 * k, -3, 49.6 + (k % 2)), (1.9, 1.9, 1.5), "flame_edge", "coals", weight=1.5)

    for x in TORCHES:
        torch(x)

    def barrel(x, y, z, r, high, lying=False, open_=False):
        tilt = 90 if lying else 0
        base = at(x, y, z + (r if lying else 0))
        shape = [(r * 0.80, high / 2), (r * 0.95, high * 0.3), (r, 0), (r * 0.95, -high * 0.3), (r * 0.80, -high / 2)]
        center = (base[0], base[1], base[2] + (0 if lying else high / 2))
        heap.lathe("near", center, shape, "wood", f"barrel{int(x) % 3}", sides=14, tilt=tilt, weight=1.1)
        heap.lathe("near", center, [(0.1, high / 2 - 0.6), (r * 0.76, high / 2 - 0.6)], "wood", f"barrel_lid{int(x) % 3}", sides=14, tilt=tilt)
        for t in (-0.34, 0.34, -0.08, 0.10):
            rr = r * (1.03 - 0.45 * t * t)
            heap.lathe("near", center, [(rr, high * t + 0.75), (rr + 0.35, high * t + 0.4), (rr + 0.35, high * t - 0.4), (rr, high * t - 0.75)], "iron", "hoop", sides=14, tilt=tilt, weight=1.6)

    barrel(-216, 12, 0, 9.5, 24)
    barrel(-196, 8, 0, 9, 22)
    barrel(-237, 10, 0, 8.5, 21)
    barrel(-206, 13, 23, 8, 19)
    barrel(-174, 3, 0, 7.5, 18, lying=True)
    for x, y, z, s in ((-258, 6, 8, 16), (-262, 8, 22, 12)):  # crates
        heap.box("near", at(x, y, z), (s, s, s), "wood", "crate", edge=0.4)
        for dx, dz, w, h in ((-s * 0.44, 0, 2, s + 0.6), (s * 0.44, 0, 2, s + 0.6), (0, s * 0.44, s, 2), (0, -s * 0.44, s, 2)):
            heap.box("near", at(x + dx * COS, y - s / 2 - 0.6, z + dz), (w, 1.4, h), "wood", "crate_frame", edge=0.3, weight=1.4)

    def shield(x, y, z, r, material, tilt):
        px, _, _ = at(x, y, 0)
        c.ring("near", (px, y - 1, z), r, 1.0, "iron", "shield_rim", axis=(0, 1, 0.25), sides=20, weight=1.5)
        for k in range(16):
            a, b = math.radians(22.5 * k + tilt), math.radians(22.5 * (k + 1) + tilt)
            edge = [(px + r * math.cos(q), y - 1 + 0.25 * r * math.sin(q), z + r * math.sin(q)) for q in (a, b)]
            heap.add("near", [(px, y - 3.4, z), *edge], [(0, 1, 2)], material if k // 4 % 2 else "wood", "shield_face", 1.1)
        c.ball("near", (px, y - 3.4, z), (r * 0.24, r * 0.2, r * 0.24), "iron", "shield_boss", weight=1.8)

    shield(-120, 14, 9.5, 9.5, "red", 12)
    shield(-102, 12, 8, 8, "blue", 40)
    shield(118, 14, 9.5, 9.5, "blue", 0)
    shield(176, 13, 9, 9, "red", 25)
    for x, top, lean in ((-132, 62, 6), (-126, 58, 9), (104, 60, -7)):  # spears against the wall
        c.sweep("near", [at(x, 8, 0), at(x + lean, 18, top)], [0.8, 0.8], "wood", "spear", sides=5, weight=1.4)
        heap.leaf("near", at(x + lean * 0.98, 17, top - 1), at(x + lean * 1.16, 18.4, top + 9), 2.0, "iron", "spear_head", weight=1.7)
    for x, y, lean in ((-70, -10, 9), (-58, -16, 6), (92, -14, -9), (6, -20, 5), (128, -18, 8)):  # arrows in the joints
        z = 0.31 * y
        c.sweep("near", [at(x, y, z), at(x - lean, y, z + 15)], [0.42, 0.42], "wood", "arrow", sides=4, weight=1.9)
        for side in (-1, 1):
            heap.leaf("near", at(x - lean * 0.72, y - 1, z + 11), at(x - lean * 1.05 + side * 1.6, y - 1, z + 16.5), 0.8, "cloth", "feather", weight=1.8)

    # The ballista: thrown off one of its wheels, an arm broken
    bx, tilt = 226, -9
    turned = lambda dx, y, dz: at(bx + dx * math.cos(math.radians(tilt)) - dz * math.sin(math.radians(tilt)), y, 13 + dx * math.sin(math.radians(tilt)) + dz * math.cos(math.radians(tilt)))

    def timber(a, b, r, group, material="wood", weight=1.2):
        c.sweep("near", [turned(*a), turned(*b)], [r, r], material, group, sides=4, smooth=False, weight=weight)

    for y in (-7, 5):
        timber((-32, y, 2), (28, y, 2), 2.4, f"frame{y > 0}")
        timber((16, y, 4), (-14, y, 26), 1.7, f"frame{y > 0}")
        timber((-18, y, 3), (-14, y, 30), 2.0, f"post{y > 0}")
    timber((-34, -1, 17), (32, -1, 34), 2.6, "stock")
    timber((-30, -3, 20.4), (30, -3, 35.4), 0.8, "groove", "iron", 1.5)
    timber((-16, -9, 30), (-16, 8, 30), 2.4, "head")
    for dz in (18, 34):
        timber((-19, -8, dz), (-11, -8, dz + 1), 1.8, "head_plate", "iron", 1.5)
    c.sweep("near", [turned(-15, -10, 17), turned(-15, -10, 36)], [2.8, 2.8], "rope", "spring", sides=7, weight=1.4)
    c.sweep("near", [turned(-15, -10, 28), turned(-24, -14, 42), turned(-27, -16, 56), turned(-23, -17, 68)], [1.9, 1.7, 1.3, 0.7], "wood", "arm", sides=5, weight=1.4)
    c.sweep("near", [turned(-15, -11, 24), turned(-24, -14, 13), turned(-29, -15, 6)], [1.9, 1.7, 1.3], "wood", "arm_broken", sides=5, weight=1.4)
    for k in range(4):
        c.spike("near", turned(-28 - k * 0.6, -15, 7 + k * 0.5), turned(-33 + 2.6 * k, -15, 0.5 - k % 2), 0.7, "wood", "splinter", sides=4, weight=1.6)
    rope("near", (bx - 13, -17, 82), (bx + 10, -12, 38), 9, 0.5)
    rope("near", (bx + 10, -12, 38), (bx + 16, -14, 16), 1, 0.5)

    def wheel(x, y, z, r, lean, group):
        turn = lambda a, rr: at(x + rr * math.cos(a), y, z + rr * math.sin(a) * lean)
        c.sweep("near", [turn(2 * math.pi * k / 20, r) for k in range(20)], [1.7] * 20, "wood", f"{group}_rim", sides=5, weight=1.3, closed=True)
        for k in range(8):
            a = 2 * math.pi * k / 8 + 0.3
            c.sweep("near", [turn(a, 1.5), turn(a, r)], [0.9, 0.9], "wood", f"{group}_spoke", sides=4, weight=1.4)
        c.ball("near", at(x, y - 1.6, z), (2.8, 2.2, 2.8), "iron", f"{group}_hub", weight=1.6)

    wheel(bx - 22, -13, 12.5, 12.5, 1.0, "wheel_a")
    wheel(bx + 46, 6, 13, 13, 0.97, "wheel_b")
    for k in range(5):  # its bolts
        beam("near", (bx + 12 + 3 * k, -16 + 2 * k, 0.6 + (k % 2)), (bx + 44 + 2 * k, -13 + k, 2.4 + 1.5 * k), 0.8, group=f"bolt{k % 2}")
        c.spike("near", at(bx + 11 + 3 * k, -16 + 2 * k, 0.6 + (k % 2)), at(bx + 4 + 3 * k, -16 + 2 * k, 0.2 + (k % 2)), 1.6, "iron", "bolt_head", sides=4, weight=1.6)

    # ---- fire: only the flames, over the bowls of `near` ----
    def flame(bone, i, x, z, size, phase):
        turn = 2 * math.pi * (i / 6 + phase)
        sway = lambda t: 3.2 * size * t ** 1.4 * math.sin(2 * math.pi * 0.9 * t - turn)
        beat = 1 + 0.10 * math.sin(turn) + 0.05 * math.sin(2 * turn + 1)
        for grow, high, material, y in ((1.0, 25, "flame_edge", -9), (0.70, 17.5, "flame", -11), (0.40, 9.5, "heart", -13)):
            left, right = [], []
            for k in range(15):
                t = k / 14
                wide = 6.6 * size * grow * (1 - t) ** 0.85 * (0.62 + 0.75 * math.sin(math.pi * min(1, t * 1.5 + 0.12)))
                lick = 1.0 * size * t * math.sin(9 * t - turn + 1)
                zz = z + high * size * t * beat
                left.append((at(x + sway(t) - wide - lick * grow, y, 0)[0], zz))
                right.append((at(x + sway(t) + wide - lick * grow, y, 0)[0], zz))
            c.plate(bone, left + right[::-1][1:], y, material, material, thick=0.4, weight=1.2)
        for k, side in enumerate((-1, 1)):  # tongues beside it
            up = (i / 6 + 0.5 * k + phase) % 1
            foot = (x + side * 4.6 * size, -8, z)
            long = (7 + 9 * math.sin(math.pi * up)) * size
            c.tuft(bone, at(*foot), at(foot[0] + side * (1 + 2 * up), -8, z + long), 1.9 * size, "flame_edge", "tongue", curve=0.2 * side, weight=1.2)
        up = (i / 6 + phase * 2) % 1  # what tears off its point
        s = 1.7 * size * (1 - up)
        c.ball(bone, at(x + sway(1.0) + 2 * math.sin(6 * up), -9, z + (25 + 11 * up) * size), (s * 0.8, s, s * 1.5), "flame_edge", "torn_flame", weight=1.5)
        for k in range(4):  # sparks
            up = (i / 6 + k * 0.27 + phase) % 1
            s = 0.75 - 0.35 * up
            c.ball(bone, at(x + (7 * math.sin(k * 2.2) + 5 * up) * size + 1.5 * math.sin(7 * up + k), -12, z + (12 + 34 * up) * size), (s, s, s), "flame", "spark", weight=2.2)

    for i, bone in enumerate(fires):
        for k, x in enumerate(TORCHES):
            flame(bone, i, x, BOWL, 1.0 + 0.08 * (k % 2), k * 0.31)

    # ---- front: what stands before the camera ----
    for side in (-1, 1):
        for j, high in enumerate((8, 4, 2)):
            for k in range(high):
                heap.box("front", at(side * (330 - 23 * j), -20, -30 + 14 * k), (22, 10, 13.4), "front", f"dark{(k + j) % 3}", edge=1.6)
        heap.box("front", at(side * 330, -20, 82), (32, 14, 6), "front", "dark_cap", edge=1.5)
    c.sweep("front", [at(-311, -26, -31), at(-307, -26, 240)], [3.0, 2.5], "front", "mast", sides=7)
    c.ring("front", at(-308, -26, 196), 4.2, 1.2, "front", "mast_ring", sides=10, weight=1.3)
    rope("front", (-308, -26, 196), (-340, -26, 120), 10, 1.1, "front", "dark_rope")
    rope("front", (-308, -26, 196), (-196, -26, 244), 16, 1.1, "front", "dark_rope")
    rope("front", (-308, -26, 214), (-242, -26, 246), 9, 0.9, "front", "dark_rope")
    rope("front", (-306, -28, 92), (-304, -28, 34), 0, 1.1, "front", "dark_rope")
    for k in range(4):
        c.ring("front", at(-305 + k, -28, 34 - 1.5 * k), 6.5 + k, 0.9, "front", f"coil{k % 2}", axis=(0.2, 1, 0), squash=1.25, sides=14, weight=1.3)
    c.sweep("front", [at(-334, -27, 184), at(-256, -27, 190)], [1.6, 1.2], "front", "yard_left", sides=6)
    torn = (62, 70, 52, 58, 74, 66, 44, 50, 36, 41)
    for k, long in enumerate(torn):  # what is left of a banner
        x0, x1 = (at(-303 + 4.4 * q, 0, 0)[0] for q in (k, k + 1))
        for row in range(6):
            z1, z0 = (187 + 0.3 * k - long * q / 6 for q in (row, row + 1))
            deep = lambda q, z: -27 - 1.8 * math.sin(q * 1.15 + z * 0.05)
            heap.add("front", [(x0, deep(k, z1), z1), (x1, deep(k + 1, z1), z1), (x1 - (x1 - x0) * 0.35 * (row == 5), deep(k + 1, z0), z0), (x0 + (x1 - x0) * 0.35 * (row == 5), deep(k, z0), z0)], [(0, 1, 2, 3)], "front", "rag")
    c.sweep("front", [at(318, -26, -31), at(314, -26, 240)], [3.4, 2.8], "front", "mast", sides=7)
    c.sweep("front", [at(330, -28, 206), at(206, -28, 226)], [2.8, 2.0], "front", "yard", sides=6)
    c.sweep("front", [at(316, -27, 172), at(268, -27, 215)], [1.8, 1.6], "front", "strut", sides=5)
    for k in range(17):  # a chain with a hook
        c.ring("front", at(214, -28, 220 - 4.4 * k), 2.1, 0.75, "front", f"link{k % 2}", axis=(0, 1, 0) if k % 2 else (1, 0.4, 0), squash=1.5, sides=8, weight=1.4)
    c.sweep("front", [at(214 + 6 * math.cos(math.radians(a)), -28, 138 + 7 * math.sin(math.radians(a))) for a in range(110, 391, 28)], [1.5, 1.7, 1.8, 1.8, 1.7, 1.6, 1.4, 1.2, 0.9, 0.5, 0.1], "front", "hook", sides=6, weight=1.4)
    rope("front", (252, -28, 218), (330, -28, 150), 22, 1.0, "front", "dark_rope")
    heap.build()

    still = lambda *visible: {"root": (0, 0), "visible": visible}
    for layer in ("far", "mid", "near", "front"):
        c.animate(layer, [still(layer)], [1])
    c.animate("flags", [still(bone) for bone in flags], [7] * 8, loop=True)
    c.animate("fire", [still(bone) for bone in fires], [5] * 6, loop=True)
    return c


if __name__ == "__main__":
    run(ramparts)
