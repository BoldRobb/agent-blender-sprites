"""A cave full of violet crystals: a gate in the shape of a face, mushrooms that shine, water that falls through it all.

blender -b -P examples/places/grotto.py -- build/grotto

Layers from far to near: far, mid, fall (6 drawings), near, creatures, front.

Lights, in pixels from the upper left corner (x, y, radius):
  violet  #b45cf0  (118, 390, 190)  (84, 232, 90)  (1216, 430, 160)  (896, 40, 90)  (483, 420, 60)  (788, 432, 60)
  green   #4fe0b0  (890, 336, 150)  (964, 404, 80)  (856, 416, 60)  (218, 388, 110)  (276, 428, 60)
  water   #8cd8e0  (360, 268, 90)  (360, 452, 150)
  amber   #ffb044  (1055, 259, 60)  (1129, 259, 60)  (1092, 184, 36), slowly breathing
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "skills/blender-sprites/scripts"))

import bmesh  # noqa: E402
from mathutils import Matrix, Vector, noise  # noqa: E402

from creature import SKEW, TURN, Creature, run  # noqa: E402

RAMPS = {
    "rock_haze": ["#16304c", "#1a3954", "#1f435d", "#264f67"],
    "rock_far": ["#11253f", "#152d48", "#1a3751", "#21455d", "#2c5a6c"],
    "crystal_far": ["#2b3868", "#38457c", "#4a5592", "#6470ac"],
    "rock_deep": ["#0d1a32", "#11213b", "#172b46", "#1f3852", "#2c5063"],
    "rock_mid": ["#0a0e22", "#101830", "#192540", "#263652", "#384e68", "#5c8a92"],
    "mid_violet": ["#0b0c23", "#141333", "#231f4c", "#352c62", "#4e3d7a", "#8a68ac"],
    "ruin": ["#0e1026", "#1a1e3a", "#2b3252", "#414b6a", "#5f6b84", "#8fb0ae"],
    "void": ["#080a1a", "#080a1a", "#0c1024", "#0c1024"],
    "crystal": ["#24124c", "#43207c", "#6c31ac", "#9c4bd2", "#d07eee", "#f6c4ff"],
    "core": ["#c868f0", "#eca4fa", "#ffdcff", "#ffffff"],
    "cap": ["#0d2236", "#123c4a", "#1a5a5c", "#2f826e", "#66b684", "#b6eca4"],
    "gill": ["#1f9a88", "#4fd8ac", "#a4f8cc", "#eafff0"],
    "stem": ["#131a36", "#223254", "#385270", "#5a7f8c", "#94bdb2"],
    "root": ["#0b0a18", "#18162a", "#2a263a", "#423c4c", "#625a62"],
    "amber": ["#d8762a", "#ffb044", "#ffe08a", "#fffbe0"],
    "moss": ["#0b2029", "#103434", "#1a5040", "#317448", "#68a254", "#b4d67c"],
    "rock": ["#0b0a1a", "#16172c", "#262a42", "#3a4058", "#555e72", "#84a09e"],
    "rock_violet": ["#0c0a1c", "#191630", "#2d2549", "#473765", "#684f82", "#a884c4"],
    "rock_green": ["#0a0f1e", "#131f2f", "#203845", "#315455", "#4b766b", "#8fc6a2"],
    "pool": ["#0f3350", "#1b5872", "#328a9c", "#7accc8", "#dafff4"],
    "deep_water": ["#1c5474", "#1c5474", "#246886", "#246886"],
    "water": ["#2f7e9c", "#54a8ba", "#92d8d8", "#dcfff6"],
    "foam": ["#4a9cb0", "#8cd0d4", "#d0f8f0", "#ffffff"],
    "spore": ["#3cc49c", "#96f4c8", "#e4ffee", "#ffffff"],
    "front": ["#04050d", "#080a17", "#0e1324", "#1b2a3e"],
}
STAGES = 6
# Where crystals and mushrooms colour the rock around them: x, z, how far, which light.
GLOW = ((-272, 30, 62, "violet"), (-300, 128, 44, "violet"), (312, 34, 62, "violet"), (132, 236, 40, "violet"), (-196, 4, 24, "violet"), (206, 4, 22, "violet"), (-78, 22, 34, "violet"), (74, 20, 30, "violet"),
        (152, -4, 16, "violet"), (-138, -5, 14, "violet"), (142, 8, 40, "green"), (-206, 6, 26, "green"), (222, 0, 24, "green"), (-296, 180, 26, "green"), (-36, 16, 22, "green"), (24, 18, 22, "green"))
COS = math.cos(math.radians(TURN))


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

    def rock(self, bone, center, radii, material, group, luck, cuts=15, turn=0.0, weight=1.0):
        """A block with its corners struck off: large flat planes."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=2.0)
        for _ in range(cuts):
            d = Vector((luck.gauss(0, 1), luck.gauss(0, 1), luck.gauss(0, 1))).normalized()
            cut = bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=d * luck.uniform(0.74, 1.0), plane_no=d, clear_outer=True)
            edges = [g for g in cut["geom_cut"] if isinstance(g, bmesh.types.BMEdge)]
            if len(edges) > 2:
                bmesh.ops.edgeloop_fill(bm, edges=edges)
        m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(-turn), 4, "Y") @ Matrix.Diagonal((*radii, 1.0))
        bm.verts.index_update()
        self.add(bone, [m @ v.co for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], material, group, weight)
        bm.free()

    def box(self, bone, center, size, material, group, edge=1.0, turn=0.0, pitch=0.0, weight=1.0):
        """A cut stone; all its edges are bevelled by the same measure."""
        half = [s / 2 for s in size]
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
        m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(-turn), 4, "Y") @ Matrix.Rotation(math.radians(pitch), 4, "X")
        self.add(bone, [m @ Vector(v) for v in vertices], faces, material, group, weight)

    def leaf(self, bone, a, b, wide, material, group, weight=1.0):
        """Two halves with a fold between them, wide at a third of its length."""
        a, b = Vector(a), Vector(b)
        side = (b - a).cross(Vector((0, 1, 0))).normalized() * wide
        thick = a + (b - a) * 0.35
        self.add(bone, [a, thick + side, b, thick - side, thick + Vector((0, -wide * 0.8, 0))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], material, group, weight)

    def lathe(self, bone, center, profile, material, group, sides=16, tilt=0.0, weight=1.0):
        """`profile`: (radius, height) from top to bottom."""
        m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(-tilt), 4, "Y")
        points = [m @ Vector((r * math.cos(2 * math.pi * k / sides), r * math.sin(2 * math.pi * k / sides), z)) for r, z in profile for k in range(sides)]
        faces = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(len(profile) - 1) for k in range(sides)]
        self.add(bone, points, faces, material, group, weight)


def grotto():
    c = Creature("grotto", (640, 270), RAMPS, ground=31, center_x=0)
    c.glowing = ("core", "gill", "amber", "spore", "crystal")
    c.wear = 0.16
    c.textures = {"rock_mid": ("cracks", 30.0, 0.16), "mid_violet": ("cracks", 30.0, 0.16), "rock": ("cracks", 17.0, 0.24), "ruin": ("cracks", 19.0, 0.26), "moss": ("hammered", 2.6, 0.35),
                  "root": ("grain", 2.4, 0.22), "stem": ("grain", 2.4, 0.18)}
    falls = tuple(f"fall_{i}" for i in range(STAGES))
    layers = ("far", "mid", "near", "front", *falls)
    bones = {"place": (None, (0, 0, 0), (0, 0, 10))}
    for layer in layers:
        bones[layer] = ("place", (0, 0, 0), (0, 0, 10))
    c.skeleton(bones)
    c.hidden = layers
    heap = Heap(c)
    luck = random.Random(11)

    def lit(x, z, material):
        """The rock as it looks next to a light."""
        for gx, gz, far, colour in GLOW:
            if math.hypot(x - gx, z - gz) < far * luck.uniform(0.75, 1.1):
                return {"rock_mid": "mid_violet"}.get(material, "rock_violet") if colour == "violet" else "rock_green"
        return material

    def drip(bone, x, y, top, long, r, material, group, lean=0.0, sides=7):
        """A stalactite; with a negative length it grows out of the ground."""
        points, radii = [], []
        for i in range(8):
            t = i / 7
            points.append(at(x + lean * t + luck.uniform(-0.06, 0.06) * r, y, top - long * t))
            radii.append(r * ((1 - t) ** 0.8 * luck.uniform(0.86, 1.12) + 0.02))
        c.sweep(bone, points, radii, material, group, sides=sides, smooth=False)

    def crystal(bone, foot, angle, long, r, group, material="crystal", core=True):
        """A prism with a slanting point, and the light in it that shines through its front."""
        dx, dz = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        x, y, z = foot
        point = lambda t, aside=0.0, near=0.0: at(x + dx * long * t - dz * aside, y - near, z + dz * long * t + dx * aside)
        c.sweep(bone, [point(0), point(0.70), point(0.84), point(1, r * 0.25)], [r * 0.78, r, r * 0.80, 0.1], material, group, sides=6, smooth=False, weight=1.2)
        if core:
            c.sweep(bone, [point(0.10, -r * 0.1, r * 0.8), point(0.42, -r * 0.1, r * 0.92), point(0.72, -r * 0.1, r * 0.95)], [0.1, r * 0.26, 0.1], "core", f"{group}_core", sides=5, weight=1.7)

    def cluster(bone, x, y, z, size, count, group, spread=62, toward=90, core=True, material="crystal"):
        """Prisms out of one place, the longest in the middle."""
        for k in range(count):
            u = (k + 0.5) / count * 2 - 1
            long = size * (1 - 0.62 * abs(u) ** 0.8) * luck.uniform(0.78, 1.08)
            crystal(bone, (x + u * size * 0.20, y + luck.uniform(-6, 6) + 5 * (k % 2), z), toward - u * spread + luck.uniform(-6, 6), long, max(1.6, long * luck.uniform(0.085, 0.115)), f"{group}{k % 5}", material, core and long > 12)

    def mushroom(bone, x, y, z, high, wide, lean, group, luminous=True):
        """A stem, a cap, and under it the gills that hang down as a funnel."""
        top = (x + lean, y, z + high)
        c.sweep(bone, [at(x, y, z), at(x - lean * 0.35, y, z + high * 0.35), at(x + lean * 0.4, y, z + high * 0.7), at(*top)], [wide * 0.22, wide * 0.13, wide * 0.11, wide * 0.17], "stem", f"{group}_stem", sides=9)
        heap.lathe(bone, at(*top), [(wide * r, wide * h) for r, h in ((0.92, 0.02), (0.72, -0.07), (0.46, -0.17), (0.15, -0.30))], "gill" if luminous else "stem", f"{group}_gill", sides=22, tilt=-lean * 0.5, weight=1.1)
        heap.lathe(bone, at(*top), [(wide * r, wide * h) for r, h in ((0.02, 0.62), (0.30, 0.58), (0.60, 0.44), (0.85, 0.24), (1.0, 0.03), (0.97, -0.05), (0.88, 0.0))], "cap", f"{group}_cap", sides=14, tilt=-lean * 0.5, weight=1.15)
        for k in range(5):
            u = -0.72 + 0.36 * k
            c.ball(bone, at(top[0] + u * wide * 0.9, y - wide * 0.55 * (1 - u * u) - 1, top[2] + wide * (0.44 - 0.42 * u * u) - (k % 2) * wide * 0.12), (wide * 0.085, wide * 0.06, wide * 0.065), "gill" if luminous else "stem", f"{group}_spot", weight=1.7)
        for k in range(9):
            u = k / 8 * 2 - 1
            c.spike(bone, at(top[0] + u * wide * 0.80, y - wide * 0.4 * (1 - u * u), top[2] - wide * 0.03), at(top[0] + u * wide * 0.80, y - wide * 0.4 * (1 - u * u), top[2] - wide * (0.18 + 0.2 * luck.random())), wide * 0.022, "gill" if luminous else "stem", f"{group}_thread", sides=4, weight=1.2)

    def root(bone, points, r, material, group, hairs=4):
        line = [at(*p) for p in points]
        n = len(line)
        c.sweep(bone, line, [r * (1 - 0.82 * i / (n - 1)) * luck.uniform(0.85, 1.15) for i in range(n)], material, group, sides=7, weight=1.2)
        for k in range(hairs):
            i = 1 + k % (n - 2)
            x, y, z = points[i]
            side = luck.choice((-1, 1))
            c.tuft(bone, at(x, y, z), at(x + side * r * luck.uniform(2, 5), y - 1, z - r * luck.uniform(4, 9)), r * 0.34, material, group, curve=0.2 * side, flat=1.0, weight=1.3)

    def hanging(bone, x, y, top, long, r, material, group, sway=7.0, hairs=4):
        shift = luck.uniform(0, 6)
        root(bone, [(x + sway * math.sin(shift + 3.6 * t) * t, y + 2 * math.cos(shift + 5 * t), top - long * t) for t in (i / 7 for i in range(8))], r, material, group, hairs)

    def moss(bone, x, y, z, wide, group, drops=6, long=8.0):
        for k in range(max(3, int(wide / 3))):
            u = (k + 0.5) / max(3, int(wide / 3)) * 2 - 1
            c.ball(bone, at(x + u * wide, y - 2 * (1 - u * u), z - 1.6 * u * u + luck.uniform(-0.4, 0.4)), (luck.uniform(3.0, 4.6), 3.4, luck.uniform(1.5, 2.3)), "moss", f"{group}{k % 3}")
        for k in range(drops):
            px = x + wide * (2 * (k + luck.uniform(0.2, 0.8)) / drops - 1)
            heap.leaf(bone, at(px, y - 4.4, z + 0.6), at(px + luck.uniform(-1, 1), y - 5, z - luck.uniform(0.35, 1.0) * long), 1.25, "moss", f"{group}_drop{k % 2}", weight=1.25)

    def fern(bone, x, y, z, size, group, fronds=7, material="moss"):
        for f in range(fronds):
            a = math.radians(24 + 132 * (f + 0.5) / fronds)
            long = size * luck.uniform(0.8, 1.1)
            line = []
            for i in range(11):
                t = i / 10
                line.append((x + math.cos(a) * long * t, y - 3 - (f % 3) * 2, z + math.sin(a) * long * t - 0.55 * long * t * t * (0.4 + abs(math.cos(a)))))
            for i, (p, q) in enumerate(zip(line, line[1:])):
                dx, dz = q[0] - p[0], q[2] - p[2]
                step = math.hypot(dx, dz)
                w = long * 0.24 * math.sin(math.pi * min(1, (i + 1.6) / 11.5)) ** 0.8
                for side in (-1, 1):
                    heap.leaf(bone, at(*p), at(p[0] + dx / step * w * 0.6 - side * dz / step * w, p[1] - 0.4, p[2] + dz / step * w * 0.6 + side * dx / step * w), max(0.7, w * 0.17), material, f"{group}{f % 3}", weight=1.2)

    # ---- far: what the haze leaves of the cave ----
    for k in range(27):  # the ground of the second hall
        x = -350 + 27 * k
        heap.rock("far", at(x, 60, -8 + 9 * noise.noise((k * 0.6, 0, 0))), (28, 16, 46 + 22 * noise.noise((k * 0.35, 4, 0))), "rock_haze", f"haze{k % 3}", luck)
        heap.rock("far", at(x + 9, 40, -20), (24, 14, 38 + 20 * noise.noise((k * 0.5, 9, 0)) + 14 * (abs(x) / 340) ** 2), "rock_far", f"low{k % 3}", luck)
        heap.rock("far", at(x, 60, 250), (26, 14, 24 + 18 * noise.noise((k * 0.45, 2, 0)) + 16 * (abs(x) / 340) ** 2), "rock_haze", f"haze{k % 3}", luck)
        heap.rock("far", at(x + 13, 42, 262), (24, 14, 24 + 20 * noise.noise((k * 0.5, 7, 0)) + 26 * (abs(x) / 340) ** 2), "rock_far", f"low{k % 3}", luck)
    for k in range(34):
        x = -335 + 20 * k + luck.uniform(-7, 7)
        side = abs(x) / 340
        drip("far", x, 52, 246, luck.uniform(26, 70) * (0.75 + 0.8 * side), luck.uniform(5, 9), "rock_haze", f"spike{k % 3}", lean=luck.uniform(-3, 3))
        if k % 2:
            drip("far", x + 8, 34, 246, luck.uniform(22, 58) * (0.6 + 1.0 * side), luck.uniform(5, 10), "rock_far", f"near_spike{k % 3}", lean=luck.uniform(-3, 3))
        if k % 3 == 0:
            drip("far", x, 50, 16, -luck.uniform(28, 62) * (0.6 + 0.6 * side), luck.uniform(8, 13), "rock_haze", f"spike{k % 3}")
    for x, y, r, material in ((-118, 48, 13, "rock_haze"), (-226, 44, 17, "rock_far"), (152, 46, 15, "rock_haze"), (252, 40, 18, "rock_far")):  # where both have met
        c.sweep("far", [at(x + 3 * math.sin(i * 1.9), y, -20 + 44 * i) for i in range(7)], [r * f * luck.uniform(0.94, 1.06) for f in (2.0, 1.35, 0.95, 0.8, 0.85, 1.1, 1.8)], material, f"column{int(x) % 4}", sides=9)
    for x, z, size, toward in ((66, 26, 128, 78), (-66, 16, 74, 104), (-300, 30, 120, 74), (212, 30, 96, 100)):
        cluster("far", x, 46, z, size, 6, f"giant{int(x) % 5}", spread=46, toward=toward, core=False, material="crystal_far")

    for k in range(13):  # a bridge of rock across the second hall
        t = k / 12
        heap.rock("far", at(-128 + 290 * t, 54, 150 + 30 * math.sin(math.pi * t) + 14 * t), (17, 10, 9 + 15 * abs(2 * t - 1) ** 2), "rock_haze", f"bridge{k % 3}", luck, turn=22 - 44 * t)
        if 1 < k < 11:
            drip("far", -128 + 290 * t, 54, 150 + 26 * math.sin(math.pi * t) + 14 * t, luck.uniform(8, 34), luck.uniform(3, 6), "rock_haze", f"spike{k % 3}")

    # ---- mid: walls, an arch, the gate ----
    def wall(x0, x1, z0, z1, y, material, group, size, count):
        for k in range(count):
            r = size * luck.uniform(0.7, 1.25)
            x, z = luck.uniform(x0, x1), z0 + (z1 - z0) * (k + luck.random()) / count
            heap.rock("mid", at(x, y + luck.uniform(-7, 7), z), (r * 1.1, r * 0.7, r * luck.uniform(0.75, 1.3)), lit(x, z, material) if material == "rock_mid" else material, f"{group}{k % 6}", luck, turn=luck.uniform(-20, 20))

    for k in range(30):  # the vault, and the ridge behind the floor
        x = -348 + 24 * k
        edge = (abs(x) / 330) ** 2.2
        heap.rock("mid", at(x, 44, 262 - 30 * edge), (22, 14, 26 + 9 * noise.noise((k * 0.7, 1, 3)) + 16 * edge), "rock_deep", f"vault{k % 3}", luck)
        heap.rock("mid", at(x + 6, 24, 268 - 38 * edge), (21, 14, 24 + 9 * noise.noise((k * 0.6, 5, 3)) + 18 * edge), lit(x + 6, 236, "rock_mid"), f"roof{k % 4}", luck, turn=luck.uniform(-24, 24))
        heap.rock("mid", at(x, 50, -6), (22, 14, 34 + 14 * noise.noise((k * 0.5, 8, 3)) + 16 * edge), "rock_deep", f"ridge{k % 3}", luck, turn=luck.uniform(-20, 20))
        heap.rock("mid", at(x + 9, 26, -18), (20, 12, 28 + 12 * noise.noise((k * 0.6, 3, 9)) + 14 * edge), lit(x + 9, 12, "rock_mid"), f"foot{k % 4}", luck, turn=luck.uniform(-24, 24))
        if k % 2 and abs(x) > 60:
            drip("mid", x, 20, 246 - 26 * edge, luck.uniform(24, 58) * (0.5 + edge), luck.uniform(4, 8), "rock_mid", f"drip{k % 3}", lean=luck.uniform(-3, 3))
    wall(-345, -278, -10, 240, 36, "rock_deep", "back_left", 34, 16)
    wall(-340, -288, -10, 240, 14, "rock_mid", "left", 27, 20)
    wall(-196, -180, -10, 180, 26, "rock_mid", "pillar", 16, 15)
    for k in range(9):  # the arch between them
        t = k / 8
        heap.rock("mid", at(-290 + 106 * t, 24 + luck.uniform(-4, 4), 146 + 32 * math.sin(math.pi * t)), (15, 13, 13 + 4 * luck.random()), "rock_mid", f"arch{k % 5}", luck, turn=40 - 80 * t)
        heap.rock("mid", at(-290 + 106 * t, 34, 196 + 18 * math.sin(math.pi * t)), (22, 13, 28), "rock_mid", f"above{k % 4}", luck)
    for x, long, r in ((-262, 26, 4), (-244, 40, 5), (-226, 22, 3.6), (-212, 30, 4)):
        drip("mid", x, 20, 174, long, r, "rock_mid", f"drip{int(r) % 3}")
    wall(292, 345, -10, 240, 34, "rock_deep", "back_right", 34, 14)
    wall(300, 345, -10, 240, 12, "rock_mid", "right", 26, 18)
    wall(168, 300, 150, 225, 46, "rock_deep", "behind_gate", 26, 14)
    wall(182, 300, 168, 232, 34, "rock_mid", "over_gate", 21, 14)
    for x, z, wide in ((-262, 189, 16), (-218, 190, 13), (-188, 176, 10), (292, 132, 13)):
        moss("mid", x, 8, z, wide, "moss_mid", drops=7, long=14)
    cluster("mid", -276, 2, 4, 92, 9, "violet", spread=58, toward=74)
    cluster("mid", -300, -12, 114, 52, 6, "violet_b", spread=50, toward=32)
    cluster("mid", 304, -12, 4, 76, 7, "violet_c", spread=54, toward=112)
    cluster("mid", 128, 14, 238, 40, 5, "violet_d", spread=52, toward=-90)
    cluster("mid", -78, 18, 20, 25, 5, "violet_e", spread=60, toward=96)
    cluster("mid", 74, 20, 16, 20, 5, "violet_e", spread=60, toward=84)

    # The gate: an old face, and its mouth is the door.
    gx = 226
    stone = lambda x, y, z, w, d, h, group="ruin", **more: heap.box("mid", at(gx + x, y, z), (w / COS, d, h), "ruin", f"{group}{luck.randrange(5)}", **{"edge": 1.4, "turn": luck.uniform(-1.6, 1.6), **more})
    heap.box("mid", at(gx, 22, 36), (52, 4, 76), "void", "door")
    cluster("mid", gx + 3, 14, 6, 46, 6, "inside", spread=58, core=False, material="crystal_far")
    heap.box("mid", at(gx, 22, 108), (100, 6, 62), "ruin", "behind")
    for side in (-1, 1):
        for k in range(6):
            stone(side * (36 + 1.4 * math.sin(k * 2.2)), 6, 6 + 12.4 * k, 25 - 1.0 * (k % 2) * 2, 22, 11.8)
        stone(side * 36, 4, 78.6, 33, 27, 7, edge=1.8)
        for k in range(3):  # the cheeks
            stone(side * (41 - 2 * k), 4 + k, 88 + 13 * k, 25 - k, 22, 12.4)
        stone(side * 22, -4, 94, 15, 15, 9, turn=side * -20, edge=2.4)
        # Eyes in deep holes, a brow over each.
        heap.box("mid", at(gx + side * 19.5, 1, 110), (20, 8, 13), "void", "socket", weight=1.4)
        c.ball("mid", at(gx + side * 18.5, -6, 109.4), (5.4, 2.6, 2.3), "amber", "eye", tilt=side * 14, weight=3.0)
        stone(side * 21, -8, 121.6, 29, 18, 9.5, "brow", turn=side * 13, edge=2.4, weight=1.4)
        heap.rock("mid", at(gx + side * 53, 4, 104), (7.5, 9, 14), "ruin", f"ear{side}", luck, turn=side * -10)
        for k in range(3):  # a crown of slabs
            stone(side * (14 + 15.5 * k), 8, 137 - 3.4 * k, 14, 18, 21 - 4.5 * k, "crown", turn=side * -4 * (k + 1), edge=2.0)
    stone(0, -7, 106, 11, 17, 26, "nose", edge=2.6, turn=0, weight=1.3)
    stone(0, -11, 93, 18, 21, 9, "nose", edge=2.8, turn=0, weight=1.3)
    stone(0, 5, 128, 20, 18, 14)
    stone(0, 6, 143, 16, 18, 26, "crown", edge=2.2)
    c.ring("mid", at(gx, -5, 147), 5.6, 1.1, "ruin", "sign", axis=(0, 1, 0), sides=14, weight=1.6)
    c.ball("mid", at(gx, -6, 147), (2.0, 1.6, 2.0), "amber", "sign_light", weight=2.2)
    for k in range(5):  # teeth
        heap.box("mid", at(gx - 19 + 9.5 * k, -1, 78 - (3 if k in (0, 4) else 0)), (8.6, 14, 14 + (6 if k in (0, 4) else 0)), "ruin", f"tooth{k % 2}", edge=2.4, turn=0, weight=1.3)
    for k in range(4):
        stone(0, -4 - 7 * k, 12 - 4.4 * k, 66 + 12 * k, 12, 5, "step", turn=0, edge=1.0)
    for x, z, w, t in ((-66, 8, 14, 14), (60, 6, 12, -20), (-84, 4, 10, -8)):  # what has fallen off it
        stone(x, -14, z, w, 12, 10, "fallen", turn=t)
    moss("mid", gx - 34, -2, 152 - 12, 9, "moss_gate", drops=5, long=12)
    moss("mid", gx + 38, -4, 84, 14, "moss_gate", drops=6, long=16)
    moss("mid", gx + 4, -6, 158, 7, "moss_gate", drops=4, long=8)
    for k, line in enumerate(([(268, -8, 236), (262, -10, 196), (270, -12, 160), (276, -16, 128), (268, -18, 96), (274, -18, 58), (268, -16, 26), (258, -16, 0)],
                              [(196, -4, 238), (190, -6, 200), (196, -8, 168), (184, -14, 142), (174, -16, 116), (178, -18, 80), (170, -16, 40), (162, -16, 4)],
                              [(284, -6, 236), (292, -8, 190), (284, -10, 150), (290, -14, 104), (282, -16, 60), (290, -14, 10)],
                              [(238, -4, 236), (242, -8, 204), (234, -10, 176), (240, -14, 158), (252, -16, 140), (250, -18, 122), (258, -18, 104)])):
        root("mid", line, 4.4 - 0.5 * k, "root", f"root{k}", hairs=6)
    for k in range(13):
        x = luck.choice((-1, 1)) * luck.uniform(95, 320)
        hanging("mid", x, 4, 246, luck.uniform(30, 78), luck.uniform(1.2, 2.2), "root", f"thin{k % 3}", hairs=3)
    mushroom("mid", 134, -2, 4, 72, 31, -9, "giant_a")
    mushroom("mid", 156, -14, 2, 38, 19, 6, "giant_b")
    mushroom("mid", 113, -10, 4, 28, 14, -5, "giant_c")
    mushroom("mid", -204, -10, 2, 46, 21, -7, "giant_d")
    mushroom("mid", -186, -16, 2, 24, 12, 4, "giant_e")
    mushroom("mid", -296, -8, 176, 14, 12, 7, "giant_f")
    mushroom("mid", 24, 16, 14, 16, 8, 2, "small_a")
    mushroom("mid", -36, 16, 12, 13, 7, -2, "small_b")

    # ---- fall: water in two steps, foam, and spores in the air ----
    fx, ledge = -142, 104

    def stream(bone, i, x, wide, top, bottom, y, group, streaks_in, grow=1.0, rows=3):
        """A sheet of water. Its streaks fall by one place in the course of the loop."""
        tall, lines = top - bottom, []
        for side in (-1, 1):
            for j in range(13):
                t = (j if side < 0 else 12 - j) / 12
                ripple = 1.4 * math.sin(2 * math.pi * (rows * t - i / STAGES) + side) + 0.8 * math.sin(2 * math.pi * (2 * rows * t - i / STAGES) + 2 * side)
                half = wide / 2 * (1 + (grow - 1) * t)
                px, _, pz = at(x + side * half + ripple, y, top - tall * t)
                lines.append((px, pz))
        c.plate(bone, lines, y, "deep_water", group, thick=0.4, weight=0.9)
        fixed = random.Random(group)
        for k in range(streaks_in):
            u = (k + fixed.uniform(0.15, 0.85)) / streaks_in * 2 - 1
            shift, long, r = fixed.random(), tall / rows * fixed.uniform(0.45, 0.95), fixed.uniform(0.7, 1.7) * (1.15 - 0.5 * abs(u))
            for n in range(rows + 1):
                t0 = (n + shift + i / STAGES) / rows - 1 / rows
                z1, z0 = top - tall * t0, top - tall * t0 - long
                z1, z0 = min(z1, top), max(z0, bottom - 2)
                if z1 - z0 < 3:
                    continue
                spread = lambda z: x + u * wide * 0.46 * (1 + (grow - 1) * (top - z) / tall)
                c.tuft(bone, at(spread(z0), y - 2 - k % 2, z0), at(spread(z1), y - 2 - k % 2, z1), r, "water" if k % 3 else "foam", f"{group}_streak{k % 3}", curve=0.0, flat=0.5, weight=1.25)

    def foam(bone, i, x, z, wide, high, count, group):
        for k in range(count):
            t = (k * 0.382 + i / STAGES) % 1
            u = (k + 0.5) / count * 2 - 1
            r = (1.4 + 3.0 * math.sin(math.pi * min(1, t * 1.05)) ** 0.7) * (1.1 - 0.4 * abs(u)) * wide / 24
            c.ball(bone, at(x + u * wide * (0.62 + 0.45 * t), -10 - k % 3, z + high * t * (1 - 0.6 * abs(u)) * (0.5 + 0.5 * ((k * 0.61) % 1))), (r * 1.25, r, r * 0.95), "foam", f"{group}{k % 3}")
        for k in range(count):  # drops
            t = (k * 0.618 + i / STAGES) % 1
            u = math.sin(k * 2.4)
            s = 0.95 - 0.4 * t
            c.ball(bone, at(x + u * wide * (0.5 + 0.9 * t), -14, z + 4 + high * 2.6 * (t - t * t) * (0.5 + abs(math.cos(k * 1.7)))), (s, s, s * 1.3), "foam", f"{group}_drop", weight=1.9)

    for i, bone in enumerate(falls):
        stream(bone, i, fx, 25, 246, ledge, 0, "upper", 9, grow=1.25)
        stream(bone, i, fx - 15, 15, ledge + 2, -8, -2, "left", 6, grow=1.35, rows=2)
        stream(bone, i, fx + 14, 21, ledge + 2, -8, -4, "right", 8, grow=1.35, rows=2)
        stones = random.Random(5)
        for k, (dx, dz, r) in enumerate(((-22, -9, 10), (-2, -14, 11), (24, -10, 10), (-31, -15, 8), (33, -16, 7), (-3, -25, 7))):
            heap.rock(bone, at(fx + dx, 3 if k < 3 else 6, ledge + dz), (r * 1.15, 8, r * 0.8), "rock_mid", f"ledge{k % 3}", stones)
        for k in range(8):
            c.ball(bone, at(fx - 34 + 9.4 * k, -3.6, ledge - 5.4 + 1.2 * math.sin(k * 2)), (4.6, 2.6, 1.9), "moss", f"moss_ledge{k % 2}")
        foam(bone, i, fx, ledge - 3, 19, 11, 13, "splash")
        foam(bone, i, fx - 16, 6, 17, 16, 11, "splash_low")
        foam(bone, i, fx + 16, 6, 23, 18, 15, "splash_low")
        for k in range(64):  # spores: each on a small path of its own
            u, w = (k * 0.618 + 0.13) % 1, (k * 0.414 + 0.31) % 1
            a = 2 * math.pi * (i / STAGES + k * 0.27)
            x, z = -316 + 632 * u, 16 + 196 * w ** 1.25
            s = (0.75 + 0.75 * ((k * 0.77) % 1)) * (0.72 + 0.28 * math.sin(a * 1.0 + k))
            c.ball(bone, at(x + 3.2 * math.cos(a), -20, z + 2.4 * math.sin(a)), (s, s, s), "spore", f"spore{k % 2}", weight=2.2)

    # ---- near: the ground they fight on ----
    columns = 150
    profile = ((26, 0.0), (8, 0.0), (0, -0.4), (-8, -2.4), (-17, -5.2), (-25, -8.6), (-30, -13.5), (-31, -40.0))
    grid = []
    for y, z in profile:
        for k in range(columns):
            x = -390 + 780 * k / (columns - 1)
            n = noise.noise((x * 0.05, y * 0.09, 1.7)) + 0.6 * noise.noise((x * 0.16, y * 0.2, 5.1))
            grid.append((x + luck.uniform(-1.4, 1.4), y + (2.5 * n if z < 0 else 0), z + (min(0, 1.9 * n - 0.5) if z < -0.5 else 0)))
    for r in range(len(profile) - 1):
        for k in range(columns - 1):
            a = r * columns + k
            x, y, z = grid[a]
            green = noise.noise((x * 0.022, y * 0.05, 3.3)) + 0.35 * noise.noise((x * 0.09, y * 0.12, 8)) > (0.02 if r < 5 else 9)
            for face in ((a, a + 1, a + columns), (a + 1, a + columns + 1, a + columns)):
                heap.add("near", [grid[p] for p in face], [(0, 1, 2)], "moss" if green else lit((x + y * SKEW) * COS, z, "rock"), "ground_moss" if green else "ground")
    for k in range(40):  # the broken edge
        x = -352 + 18 * k + luck.uniform(-4, 4)
        heap.rock("near", at(x, -31 + luck.uniform(-3, 3), -21 + luck.uniform(-4, 3)), (luck.uniform(9, 14), 7, luck.uniform(7, 11)), lit(x, -8, "rock"), f"edge{k % 5}", luck, turn=luck.uniform(-12, 12))
        heap.rock("near", at(x + 8, -36, -32 + luck.uniform(-2, 2)), (luck.uniform(8, 13), 7, luck.uniform(5, 8)), "rock", f"base{k % 4}", luck)
    for k in range(52):  # flat stones and pebbles in it
        x = -345 + 13.6 * k + luck.uniform(-5, 5)
        y = luck.uniform(-22, -4)
        r = luck.uniform(1.4, 4.4)
        heap.rock("near", at(x, y, 0.32 * (y + 1.5)), (r * 1.7, r, r * 0.55), lit(x, 0, "rock"), f"pebble{k % 4}", luck, weight=1.2)
    for x, wide in ((-236, 25), (-136, 40), (38, 25), (118, 14), (262, 30)):  # puddles, with what they mirror
        y = -14.5
        z = lambda v: -5.0 + 2.5 * v
        for grow, material, lift in ((1.0, "deep_water", 0.0), (0.86, "pool", 0.7)):
            outline = [at(x + wide * grow * math.cos(2 * math.pi * k / 26) * (1 + 0.10 * math.sin(3 * 2 * math.pi * k / 26 + x)), y, z(grow * math.sin(2 * math.pi * k / 26))) for k in range(26)]
            c.plate("near", [(px, pz) for px, _, pz in outline], y - 12 - lift, material, f"puddle_{material}", thick=0.3, weight=1.3)
        for k in range(4):
            px = x + wide * (-0.5 + 0.3 * k)
            c.sweep("near", [at(px - wide * 0.17, y - 15, z(0.42 - 0.28 * k)), at(px, y - 15, z(0.42 - 0.28 * k)), at(px + wide * 0.17, y - 15, z(0.42 - 0.28 * k))], [0.1, 0.55, 0.1], "foam", "gleam", sides=4, weight=1.7)
    for k in range(120):  # grass at the back of the floor and over its edge
        x = -345 + 5.8 * k + luck.uniform(-2, 2)
        if noise.noise((x * 0.022, 0.2, 3.3)) < -0.05:
            continue
        side = min(1.0, max(0.0, (abs(x) - 120) / 160))
        heap.leaf("near", at(x, 9, -0.6), at(x + luck.uniform(-3, 3), 9, luck.uniform(2.0, 4.4) + 5 * side), 0.9, "moss", f"grass{k % 3}", weight=1.2)
        heap.leaf("near", at(x + 3, -33, -9), at(x + 3 + luck.uniform(-2, 2), -42, -9 - luck.uniform(5, 13)), 1.4, "moss", f"trail{k % 3}", weight=1.25)
        if k % 2:
            c.ball("near", at(x + 2, -33, -9.4), (4.4, 3, 1.7), "moss", f"cushion{k % 3}")
    for x, y, z, rx, rz in ((-300, 22, 8, 32, 28), (-258, 16, 2, 20, 15), (-330, 6, 6, 24, 30), (-222, 14, 0, 12, 8), (304, 20, 8, 30, 27), (270, 14, 1, 17, 13), (332, 6, 4, 22, 32), (238, 14, -1, 11, 8), (-172, 18, -2, 13, 8), (178, 18, -2, 14, 8)):
        heap.rock("near", at(x, y, z), (rx, 12, rz), "rock_violet" if abs(x) in (258, 270) else "rock", f"boulder{int(x) % 5}", luck, turn=luck.uniform(-10, 10))
    moss("near", -302, 8, 34, 17, "moss_rock", drops=9, long=12)
    moss("near", -258, 4, 16, 11, "moss_rock", drops=6, long=8)
    moss("near", 306, 6, 33, 16, "moss_rock", drops=9, long=12)
    moss("near", 269, 2, 13, 9, "moss_rock", drops=5, long=7)
    cluster("near", -276, -2, 2, 34, 7, "gem_a", spread=60, toward=70)
    cluster("near", 288, -2, 2, 38, 7, "gem_b", spread=60, toward=106)
    cluster("near", -196, 10, -1, 15, 5, "gem_c", spread=62)
    cluster("near", 206, 10, -1, 17, 5, "gem_d", spread=62)
    cluster("near", 152, -22, -6, 9, 5, "gem_e", spread=66)
    cluster("near", -138, -24, -7, 8, 4, "gem_f", spread=66)
    cluster("near", 0, -26, -8, 7, 4, "gem_f", spread=66)
    for k, (x, y, z, size) in enumerate(((-232, 2, 1, 25), (-318, -14, 10, 30), (244, 2, 1, 26), (320, -12, 12, 30), (-160, 6, 0, 14), (166, 6, 0, 15))):
        fern("near", x, y, z, size, f"fern{k % 3}")
    for k, (x, high, wide, lean) in enumerate(((-214, 15, 8, -3), (-206, 9, 5, 2), (222, 17, 8.5, 3), (214, 10, 5.5, -2), (231, 8, 4.5, 2))):
        mushroom("near", x, -4 - 2 * k, -1, high, wide, lean, f"little{k % 3}")

    # ---- front: dark things that pass before the camera ----
    for side in (-1, 1):
        for k in range(9):
            heap.rock("front", at(side * (340 - 9 * (k % 3) - (14, 8, 3, 0, 0, 0, 0, 6, 12)[k]), -10 - 4 * (k % 2), -30 + 27 * k), (19 + 6 * luck.random(), 12, 24), "front", f"dark{k % 4}", luck)
        for k in range(7):
            heap.rock("front", at(side * (330 - 19 * k), -14, 250 - 1.5 * k), (17, 10, 25 - 2.9 * k), "front", f"top{k % 3}", luck)
            heap.rock("front", at(side * (326 - 17 * k), -14, -34 + 0.4 * k), (17, 10, 22 - 3.0 * k), "front", f"low_dark{k % 3}", luck)
        for k in range(8):
            hanging("front", side * (312 - 15 * k + luck.uniform(-4, 4)), -20, 248, luck.uniform(0.75, 1.1) * (168 - 17 * k), 4.6 - 0.42 * k, "front", f"dark_root{k % 3}", sway=11, hairs=8)
        fern("front", side * 292, -22, -26, 46, "dark_fern", fronds=8, material="front")
    heap.build()

    still = lambda *visible: {"root": (0, 0), "visible": visible}
    for layer in ("far", "mid", "near", "front"):
        c.animate(layer, [still(layer)], [1])
    c.animate("fall", [still(bone) for bone in falls], [5] * STAGES, loop=True)
    return c


if __name__ == "__main__":
    run(grotto)
