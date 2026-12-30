"""A foundry in the throat of a volcano: boilers on one side, on the other a crucible that pours, and a train of gears that never stops.

blender -b -P examples/places/foundry.py -- build/foundry

Layers from back to front: far, gears (eight drawings), mid, near, fire (six drawings, belongs to mid and near), then the creatures, then front.
Lights, in pixels from the upper left corner of 1280 x 540:
    crucible        (962, 150)    yellow, 150, flicker weakly
    falling metal   (916, 330)    orange, 170, flicker
    basin           (910, 448)    yellow orange, 200, flicker
    forge           (232, 410)    orange, 170, flicker
    boiler door     (160, 394)    red orange, 110, flicker weakly
    furnace arch    (1204, 426)   orange, 190, flicker
    channel         (640, 528)    red orange, a flat ellipse 640 x 60, steady
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "skills/blender-sprites/scripts"))

from creature import Creature, run  # noqa: E402

RAMPS = {
    "haze": ["#46202e", "#552834", "#65323a", "#7a4040"],
    "lava_far": ["#7c2c26", "#a84028", "#d0622a", "#f09c48"],
    "smoke": ["#3a1a2a", "#482232", "#582c3a", "#6c3a42"],
    "works_far": ["#28122a", "#331930", "#402138", "#542e40"],
    "window_far": ["#a8482a", "#d87030", "#f4a448", "#ffd080"],
    "bridge_far": ["#1c0d20", "#251228", "#301a30", "#40243a"],
    "gear": ["#120a18", "#1e1222", "#2f1e2e", "#4a3040"],
    "gear_rim": ["#160c1a", "#291826", "#422a34", "#684444"],
    "steel": ["#0c0a16", "#181424", "#272136", "#3b3349", "#574c60", "#7d7082"],
    "steel_dusk": ["#130b16", "#241624", "#3b2532", "#573a40", "#7c5750", "#a68066"],
    "steel_hot": ["#1e0c14", "#40181c", "#702c22", "#a84e2a", "#dc8438", "#ffc468"],
    "copper": ["#150b14", "#2b151c", "#4a2424", "#703c2a", "#9a5c38", "#c88c54"],
    "brick": ["#100912", "#1d111a", "#2e1a22", "#43272c", "#5c3a38", "#7c5448"],
    "brick_dusk": ["#180b12", "#30141a", "#4e2222", "#70352a", "#985338", "#c07c50"],
    "brick_hot": ["#260e14", "#4e1a1a", "#822f1e", "#b85228", "#e4883c", "#ffc06c"],
    "floor": ["#0c0914", "#191322", "#2a2233", "#413648", "#5e5160", "#867680"],
    "floor_dusk": ["#140b14", "#271722", "#40272e", "#5e3d3c", "#83594a", "#ac7f60"],
    "floor_hot": ["#200c12", "#47191a", "#7a3020", "#ac5428", "#dc8a40", "#ffc474"],
    "dark": ["#07050c", "#0c0812", "#130d1a", "#1c1424", "#292032"],
    "iron": ["#0a0812", "#15111e", "#241e2e", "#3b3444", "#665c6a"],
    "blade": ["#1a1826", "#2f2f42", "#4c4f64", "#727889", "#a3a9b0"],
    "gold": ["#23131a", "#54301f", "#8c5a28", "#c48e3c", "#efc868"],
    "dial": ["#5c4a44", "#94806a", "#c8b490", "#e8d8b4"],
    "crust": ["#2c0f14", "#4c1a18", "#7a2a1c", "#a8401e"],
    "lava": ["#a82a16", "#dc5418", "#f68a26", "#ffc654"],
    "molten": ["#f07a1e", "#ffb03a", "#ffd878", "#fff4c8"],
    "flame": ["#a02c18", "#e8641e", "#ffa234", "#ffd866"],
    "front": ["#050308", "#0a060e", "#120b16", "#1e131f", "#33202a"],
}
LAYERS = ("far", "mid", "near", "front")
FIRE = tuple(f"fire_{i}" for i in range(6))
BOILER, TOWER, CRUCIBLE = -240, 282, (186, 150)
LIP, BASIN = (140.5, 131.0), (135, 14)
FORGE = -204
# (x, z, reach): what glows, for the stones and plates around it.
HEAT = ((BOILER - 5, 40, 62), (FORGE, 34, 62), (TOWER - 4, 26, 84), (BASIN[0], 22, 84), (LIP[0], 122, 66))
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


# The gears: teeth, where they turn, how they stand. All pass two teeth in one loop, so each needs a spoke for every two teeth to look the same again.
PITCH = 3.0


def train():
    out = {"gear_a": (20, (-112.0, 150.0), 0.0, 1)}
    for name, before, teeth, towards in (("gear_b", "gear_a", 12, 36), ("gear_c", "gear_b", 16, -13), ("gear_d", "gear_c", 18, -3), ("gear_f", "gear_a", 14, 158)):
        n, (x, z), turn, way = out[before]
        far = PITCH * (n + teeth)
        # A tooth of one stands in a gap of the other.
        phase = (towards - turn) * n / 360
        out[name] = (teeth, (x + far * math.cos(math.radians(towards)), z + far * math.sin(math.radians(towards))), towards + 180 - (0.5 - phase) * 360 / teeth, -way)
    return out


GEARS = train()


def foundry():
    c = Creature("foundry", (640, 270), RAMPS, ground=31, center_x=0)
    c.glowing = ("lava_far", "window_far", "lava", "molten", "flame")
    c.wear = 0.15
    c.textures = {"steel": ("hammered", 5.0, 0.10), "steel_dusk": ("hammered", 5.0, 0.10), "copper": ("hammered", 4.0, 0.12), "iron": ("scratches", 1.0, 0.35), "blade": ("scratches", 1.0, 0.3),
                  "floor": ("scratches", 1.4, 0.18), "floor_dusk": ("scratches", 1.4, 0.18), "front": ("hammered", 5.0, 0.2)}
    # What is hidden shrinks to a point at the head of its bone: that point lies below the picture.
    bones = {"place": (None, (0, 0, 0), (0, 0, 10))}
    for layer in (*LAYERS, *FIRE):
        bones[layer] = ("place", (0, 0, -300), (0, 0, -290))
    for name, (_, (x, z), _, _) in GEARS.items():
        bones[name] = ("place", (x, 60, z), (x, 60, z + 10))
    c.skeleton(bones)
    c.rig.rotation_euler.z = 0      # a place is seen straight from the front
    c.hidden = (*LAYERS, *FIRE, *GEARS)
    luck = random.Random(21)

    # ---- tools ----
    def facets(bone, shapes, material, group, bevel=0.55, weight=1.0):
        """Many flat pieces as one. `shapes`: (outline of (x, z), y, light) of each; its face leans until it gets that light."""
        vertices, faces = [], []
        for line, y, light in shapes:
            zs, xs = [p[1] for p in line], [p[0] for p in line]
            middle, slope = (min(zs) + max(zs)) / 2, 0.0 if light is None else math.tan(lean(light))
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

    def knob(bone, x, y0, y1, z, r, material, group, sides=12, weight=1.2):
        """Something round that points at the camera: a hub, a dial."""
        c.sweep(bone, [(x, y0, z), (x, y1 + r * 0.12, z), (x, y1, z)], [r, r, r * 0.86], material, group, sides=sides, smooth=False, weight=weight)

    def warmth(x, z):
        return max(0.0, max(1 - math.hypot(x - hx, z - hz) / reach for hx, hz, reach in HEAT))

    def near_fire(w):
        w += luck.uniform(-0.09, 0.09)
        return 2 if w > 0.56 else 1 if w > 0.22 else 0

    def masonry(bone, stones, y, light, materials, group, rough=0.09, bevel=0.5):
        """Stones and plates that take the light of the place where they lie. `materials`: far from the heat, half way, next to it."""
        kinds = [[] for _ in materials]
        for line in stones:
            x, z = sum(p[0] for p in line) / len(line), sum(p[1] for p in line) / len(line)
            w = warmth(x, z)
            kinds[near_fire(w)].append((line, y + luck.uniform(-0.5, 0.5), light(x, z) + 0.16 * w + luck.gauss(0, rough)))
        for material, shapes in zip(materials, kinds):
            facets(bone, shapes, material, group, bevel)

    def courses(x0, x1, z0, z1, high, long, holes=()):
        """Rows of bricks. `holes`: functions from a height to (left, right) or None."""
        out, z = [], z0
        while z < z1 - 0.5:
            up = min(z1, z + high * luck.uniform(0.9, 1.1))
            up = z1 if z1 - up < high * 0.4 else up
            free, start = [], (x0, x0)
            for low, above in sorted(((a, b) for a, b in ((h(z), h(up)) for h in holes) if a or b), key=lambda pair: pair[0] or pair[1]):
                low = low or (sum(above) / 2,) * 2
                above = above or (sum(low) / 2,) * 2
                free.append((start, (low[0], above[0])))
                start = (low[1], above[1])
            for (l0, l1), (r0, r1) in (*free, (start, (x1, x1))):
                joints, x = [], max(l0, l1) + long * luck.uniform(0.3, 1.0)
                while x < min(r0, r1) - long * 0.35:
                    joints.append(x)
                    x += long * luck.uniform(0.8, 1.25)
                ends = [(l0, l1), *((j, j) for j in joints), (r0, r1)]
                out += [[(a, z), (d, z), (e, up), (b, up)] for (a, b), (d, e) in zip(ends, ends[1:]) if d - a > 0.4 and e - b > 0.4]
            z = up
        return out

    def vault(cx, half, z0, low=-99, off=0.0):
        """The opening under a round arch."""
        def at(z):
            if not low <= z < z0 + half + off:
                return None
            wide = math.sqrt((half + off) ** 2 - max(0.0, z - z0) ** 2)
            return (cx - wide, cx + wide) if wide > 0.5 else None
        return at

    def arch(cx, z0, r, wide, count):
        at = lambda k, far: (cx + far * math.cos(math.pi * k / count), z0 + far * math.sin(math.pi * k / count))
        return [[at(k, r), at(k, r + wide), at(k + 1, r + wide), at(k + 1, r)] for k in range(count)]

    def rivets(bone, points, y, material, group, r=0.95):
        for x, z in points:
            c.ball(bone, (x, y, z), (r, r, r), material, group, weight=1.7)

    def pipe(bone, points, r, group, material="steel", joints=True, warm=True):
        """A pipe with a collar at each end of its straight parts."""
        for a, b in zip(points, points[1:]):
            n = max(1, round(math.dist(a, b) / 26))
            for k in range(n):
                p, q = (tuple(u + (v - u) * f / n for u, v in zip(a, b)) for f in (k, k + 1))
                kind = (material, "steel_dusk", "steel_hot")[near_fire(warmth((p[0] + q[0]) / 2, (p[2] + q[2]) / 2))] if warm else material
                c.limb(bone, p, q, r, r, kind, group, weight=1.05)
            if joints:
                long = math.dist(a, b)
                for f in (min(0.3, 2.0 * r / long), 1 - min(0.3, 2.0 * r / long), *([0.5] if long > 90 else [])):
                    p, q = (tuple(u + (v - u) * (f + g / long) for u, v in zip(a, b)) for g in (-1.3, 1.3))
                    c.sweep(bone, [p, q], [r * 1.42] * 2, "copper", f"{group}_collar", sides=12, weight=1.25)

    def valve(bone, x, y, z, r, group):
        c.ring(bone, (x, y, z), r, r * 0.17, "copper", group, axis=(0, 1, 0), sides=18, weight=1.6)
        for k in range(5):
            a = math.radians(72 * k + 18)
            c.limb(bone, (x, y, z), (x + r * math.cos(a), y, z + r * math.sin(a)), r * 0.12, r * 0.12, "copper", group, weight=1.6)
        knob(bone, x, y + 6, y - 1, z, r * 0.24, "gold", f"{group}_hub", weight=1.7)

    def chain(bone, x, y, z0, z1, material, group, link=6.0, r=0.8):
        n = max(1, round((z1 - z0) / link))
        for k in range(n):
            z = z0 + (k + 0.5) * (z1 - z0) / n
            if k % 2:
                c.ring(bone, (x, y, z), link * 0.34, r, material, group, axis=(0, 1, 0), squash=1.75, sides=10, weight=2.0)
            else:
                c.limb(bone, (x, y, z - link * 0.5), (x, y, z + link * 0.5), r * 1.15, r * 1.15, material, group, weight=2.0)

    def hook(bone, x, y, z, s, material, group):
        c.block(bone, (x, y, z), (5 * s, 4 * s, 6 * s), material, f"{group}_block", weight=1.5)
        c.sweep(bone, [(x + s * dx, y, z + s * dz) for dx, dz in ((0, -2), (0, -6), (3.4, -9), (3.6, -13), (0, -15.6), (-3.8, -13.6), (-4.4, -10))], [s * r for r in (1.0, 1.0, 1.2, 1.4, 1.4, 1.1, 0.2)], material, group, weight=1.6)

    def wheel(bone, x, y, z, teeth, turn, dull, bright, group, holes=True):
        """A gear of flat plates. Everything on it comes back after two teeth."""
        r, spokes = PITCH * teeth, teeth // 2
        at = lambda far, a: (x + far * math.cos(math.radians(a)), z + far * math.sin(math.radians(a)))
        step = 360 / teeth
        cogs, rim, edge, arms = [], [], [], []
        for k in range(teeth):
            a = turn + k * step
            cogs.append(([at(r - 6, a - step * 0.30), at(r - 3, a - step * 0.29), at(r + 3.6, a - step * 0.17), at(r + 3.6, a + step * 0.17), at(r - 3, a + step * 0.29), at(r - 6, a + step * 0.30)], y, None))
            rim.append(([at(r * 0.76, a - step / 2), at(r - 3.4, a - step / 2), at(r - 3.0, a), at(r - 3.4, a + step / 2), at(r * 0.76, a + step / 2)], y, None))
            edge.append(([at(r * 0.76 - 1, a - step / 2), at(r * 0.76 + 2, a - step / 2), at(r * 0.76 + 2, a + step / 2), at(r * 0.76 - 1, a + step / 2)], y - 3, None))
        for k in range(spokes):
            a = turn + 2 * k * step
            u, v = 90 / spokes * 0.50, 90 / spokes * 0.24
            arms.append(([at(r * 0.22, a - u * 2.4), at(r * 0.78, a - v * 1.6), at(r * 0.78, a + v * 1.6), at(r * 0.22, a + u * 2.4)], y + 2, None))
        facets(bone, cogs, dull, f"{group}_rim", bevel=1.0)
        facets(bone, rim, dull, f"{group}_rim", bevel=0.3)
        facets(bone, edge, bright, f"{group}_edge", bevel=0.9)
        facets(bone, arms, dull, f"{group}_arms", bevel=0.9)
        knob(bone, x, y + 6, y - 3, z, r * 0.27, bright, f"{group}_hub", sides=2 * spokes)
        knob(bone, x, y + 6, y - 6, z, r * 0.15, dull, f"{group}_axle", sides=2 * spokes)
        for k in range(spokes):
            px, pz = at(r * 0.86, turn + (2 * k + 1) * step)
            c.ball(bone, (px, y - 1, pz), (1.8, 1.4, 1.8), bright, f"{group}_bolt", weight=1.6)

    # ---- far: the mountain that feeds the fires, works and chimneys before it, a bridge ----
    peak = (-22, 148)
    slope = [(-330, -14), (330, -14), (330, 40), (230, 46), (150, 58), (92, 76), (46, 100), (12, 126), (-6, 145), (-13, 149), (-22, 144), (-31, 148), (-40, 140), (-62, 116), (-96, 90), (-150, 66), (-230, 50), (-330, 44)]
    own = random.Random(4)
    inner = [(p[0] + (peak[0] - p[0]) * 0.16, p[1] - 12 - own.uniform(0, 14)) for p in slope[2:]]
    c.mesh([(x, 250, z) for x, z in slope] + [(x, 238, z) for x, z in inner] + [(330, 238, -14), (-330, 238, -14)],
           [*[[2 + k, 3 + k, 19 + k, 18 + k] for k in range(15)], [*range(18, 34), 35, 34]], [{"far": 1.0}] * 36, "haze", "mountain")

    def stream(x, z, long, way, r, seed, group="stream_0"):
        own = random.Random(seed)
        line = [(x, 232, z)]
        for _ in range(int(long / 5)):
            line.append((line[-1][0] + way * own.uniform(0.2, 5.4), 232, line[-1][2] - 5))
        n = len(line)
        c.sweep("far", line, [r * (1 - 0.8 * j / n) for j in range(n)], "lava_far", group, sides=4, weight=1.4)
        if long > 40:
            stream(*line[n // 3][::2], long * 0.5, way * 1.5, r * 0.6, seed + 1, "stream_1")
            stream(*line[n // 2][::2], long * 0.34, -way * 0.5, r * 0.5, seed + 2, "stream_1")

    for k, (x, long, way) in enumerate(((-29, 58, -1.0), (-23, 84, -0.35), (-17, 76, 0.75))):
        stream(x, 142 - 3 * (k % 2), long, way, 1.25, 10 * k)
    c.sweep("far", [(-31, 234, 146.5), (-22, 231, 143.5), (-13, 234, 146.5)], [0.4, 1.9, 0.4], "lava_far", "crater", sides=5, weight=1.3)

    def plume(x, z, r, long, way, material, group, seed):
        own = random.Random(seed)
        for k in range(int(long / (r * 0.7))):
            f = k * r * 0.7 / long
            s = r * (1 + 1.9 * f) * own.uniform(0.8, 1.15)
            c.ball("far", (x + way * long * 0.75 * f ** 1.4 + own.uniform(-1, 1) * s * 0.4, 214 + (k % 3) * 2, z + r + long * f * (1 - 0.25 * f)), (s * 1.15, 5, s), material, f"{group}_{k % 3}")

    plume(-22, 146, 9, 110, 0.7, "smoke", "ash", 1)
    for k, (x, wide, high) in enumerate(((-304, 12, 150), (-262, 9, 118), (-178, 13, 176), (-140, 9, 132), (-68, 10, 112), (124, 9, 126), (176, 13, 170), (214, 9, 128), (300, 13, 158))):
        lathe("far", x, 190, [(-14, wide * 1.25), (high * 0.5, wide * 0.92), (high - 5, wide * 0.72), (high - 5, wide * 0.95), (high, wide * 0.95), (high, wide * 0.6)], "works_far", f"chimney_{k % 2}", sides=12)
        for f in (0.35, 0.62, 0.8):
            lathe("far", x, 189, [(high * f - 1, wide * 1.10), (high * f + 1, wide * 1.08)], "works_far", f"chimney_band", sides=12)
        if k not in (4, 6):
            plume(x, high, wide * 0.6, 60 + 12 * (k % 3), 1, "smoke", f"plume_{k % 2}", 20 + k)
    roofs, x = [], -336
    while x < 330:
        wide, high = own.uniform(30, 52), own.uniform(46, 78)
        n = 3
        roofs.append((box(x, -14, x + wide, high), 172, 0.40))
        for k in range(n):
            a = x + wide * k / n
            roofs.append(([(a, high), (a + wide / n, high), (a + wide / n * 0.94, high + 9)], 171, 0.62))
        for px in range(int(x + 6), int(x + wide - 5), 8):
            for pz in range(57, int(high - 6), 11):
                if own.random() < 0.32:
                    facets("far", [(box(px, pz, px + 3.6, pz + 6), 168, own.choice((0.0, 0.3, 0.7)))], "window_far", "light", bevel=0.2)
        x += wide - 1
    facets("far", roofs, "works_far", "works")
    wheel("far", -88, 160, 92, 16, 6, "works_far", "works_far", "far_a")
    wheel("far", 238, 160, 104, 18, 3, "works_far", "works_far", "far_b")
    # The bridge: slender arches, a parapet, a few lamps
    spans = [-300 + 60 * k for k in range(11)]
    masonry_far = courses(-326, 326, -14, 52, 8, 20, [vault(x, 21, 20) for x in spans])
    facets("far", [(line, 140, 0.36 + 0.05 * math.sin(line[0][0] + line[0][1])) for line in masonry_far], "bridge_far", "bridge", bevel=0.4)
    for x in spans:
        facets("far", [(line, 137, None) for line in arch(x, 20, 20.5, 4, 9)], "bridge_far", "bridge_arch", bevel=0.5)
        facets("far", [(box(x + 27, -14, x + 33, 56), 136, 0.66)], "bridge_far", "bridge_pier")
        c.limb("far", (x + 30, 136, 56), (x + 30, 136, 68), 0.7, 0.6, "bridge_far", "lamp", weight=1.4)
        c.ball("far", (x + 30, 135, 69.5), (1.7, 1.5, 2.0), "window_far", "lamp_light", weight=1.8)
    facets("far", [(box(-326, 52, 326, 55.5), 135, 0.72)], "bridge_far", "parapet")

    # ---- gears ----
    for name, (teeth, (x, z), turn, _) in GEARS.items():
        wheel(name, x, 60, z, teeth, turn, "gear", "gear_rim", name)

    # ---- mid ----
    steels, bricks = ("steel", "steel_dusk", "steel_hot"), ("brick", "brick_dusk", "brick_hot")
    # A low wall with blind arches, pipes above it: the quiet band behind the creatures
    vents = [-112 + 32 * k for k in range(7)]
    masonry("mid", courses(-322, 322, -14, 33, 5.6, 13, [vault(x, 9, 12, low=0) for x in vents]), 40, lambda x, z: 0.26, bricks, "low_wall")
    facets("mid", [(box(x - 10, -2, x + 10, 22), 46, 0.1) for x in vents], "dark", "vent_dark")
    for x in vents:
        masonry("mid", arch(x, 12, 8.6, 4, 7), 36, lambda x, z: 0.40, bricks, "vent_arch")
        for k in (-1, 0, 1):
            c.sweep("mid", [(x + 4.4 * k, 38, -4), (x + 4.4 * k, 38, 20)], [0.7, 0.7], "iron", "vent_bars", sides=5, weight=1.5)
    masonry("mid", [box(x, 32, x + 18, 36.5) for x in range(-322, 322, 18)], 34, lambda x, z: 0.52, bricks, "coping")
    pipe("mid", [(-196, 30, 45), (238, 30, 45)], 4.0, "pipe_a")
    pipe("mid", [(-196, 32, 56), (60, 32, 56), (60, 32, 78), (238, 32, 78)], 2.8, "pipe_b")
    valve("mid", 24, 22, 45, 7.0, "valve")
    valve("mid", -76, 24, 56, 5.0, "valve")

    # Pillars of lattice, the gantry on top of them, the crane that holds the crucible
    for x in (-100, 100):
        for s in (-1, 1):
            masonry("mid", [box(x + 8 * s - 2.4, z, x + 8 * s + 2.4, min(z + 24, 206)) for z in range(-14, 206, 24)], 14, lambda x, z: 0.44, steels, "pillar", bevel=0.8)
        for k in range(11):
            z = -8 + 19.4 * k
            for a, b, y in (((x - 7, z), (x + 7, z + 19.4), 17), ((x + 7, z), (x - 7, z + 19.4), 19)):
                c.sweep("mid", [(a[0], y, a[1]), (b[0], y, b[1])], [1.1, 1.1], steels[near_fire(warmth(x, z + 10))], f"lattice_{y}", sides=4, weight=1.1)
        rivets("mid", [(x + 8 * s, z) for s in (-1, 1) for z in range(0, 206, 12)], 11.6, "copper", "pillar_rivets")
        facets("mid", [(box(x - 15, -14, x + 15, 5), 8, 0.46), (box(x - 12.5, 5, x + 12.5, 9), 9, 0.7), ([(x - 11, 194), (x + 11, 194), (x + 18, 206), (x - 18, 206)], 10, 0.4)], "steel", "pillar_ends", bevel=1.2)
    masonry("mid", [box(x, 206, x + 32, 211) for x in range(-322, 322, 32)], 6, lambda x, z: 0.68, steels, "gantry_a", rough=0.03)
    masonry("mid", [box(x, 211, x + 32, 219) for x in range(-322, 322, 32)], 12, lambda x, z: 0.34, steels, "gantry_b", rough=0.03)
    masonry("mid", [box(x, 219, x + 32, 223) for x in range(-322, 322, 32)], 6, lambda x, z: 0.68, steels, "gantry_a", rough=0.03)
    rivets("mid", [(x, 215) for x in range(-314, 320, 8)], 10.6, "copper", "gantry_rivets")
    for k in range(27):     # the rail above
        x = -322 + 25 * k
        c.sweep("mid", [(x, 14, 223), (x + 12.5, 14, 240), (x + 25, 14, 223)], [1.2, 1.2, 1.2], "steel", "truss", sides=4, weight=1.2)
    # Left: the boiler with its door, a smaller one beside it
    def boiler(x, y, r, low, high, group, bands):
        dome = [(high + r * 0.62 * math.sin(a), r * math.cos(a)) for a in (math.radians(9 * k) for k in range(1, 10))]
        steps = [low + (high - low) * k / 9 for k in range(10)]
        for k, (a, b) in enumerate(zip(steps, steps[1:])):
            kind = steels[min(1, near_fire(warmth(x, (a + b) / 2) * 0.8))]
            lathe("mid", x, y, [(a, r), (b, r)], kind, f"{group}_body", sides=40, smooth=False)
        lathe("mid", x, y, [(high, r), *dome], "steel", f"{group}_dome", sides=36)
        for z in (*bands, high):
            lathe("mid", x, y, [(z - 2.6, r + 0.4), (z - 2.2, r + 1.6), (z + 2.2, r + 1.6), (z + 2.6, r + 0.4)], "copper", f"{group}_band", sides=36, weight=1.15)
            for k in range(int(r / 2.6)):
                a = math.radians(188 + 164 * k / (int(r / 2.6) - 1))
                c.ball("mid", (x + (r + 1.7) * math.cos(a), y + (r + 1.7) * math.sin(a), z), (0.95, 0.95, 0.95), "gold", f"{group}_rivets", weight=1.7)
        seams = [low + 6, *bands, high]
        for k, (a, b) in enumerate(zip(seams, seams[1:])):      # upright seams, one beside the other from band to band
            for turn in (-128 + 34 * (k % 2), -52 + 24 * (k % 2)):
                dx, dy = math.cos(math.radians(turn)), math.sin(math.radians(turn))
                for z in range(int(a + 6), int(b - 3), 6):
                    c.ball("mid", (x + (r + 0.4) * dx, y + (r + 0.4) * dy, z), (0.85, 0.85, 0.85), "steel_dusk", f"{group}_seam", weight=1.6)

    boiler(BOILER, 6, 48, 4, 142, "tank", (12, 72, 112))
    lathe("mid", BOILER, 6, [(170, 11), (180, 9), (240, 9)], "copper", "flue", sides=16)
    lathe("mid", BOILER, 6, [(186, 11.5), (190, 11.5)], "copper", "flue_ring", sides=16, weight=1.2)
    facets("mid", [([(BOILER + 27 * math.cos(math.radians(22.5 + 45 * k)), 42 + 27 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], -47, 0.52)], "steel_dusk", "door_frame", bevel=2.6, weight=1.1)
    facets("mid", [([(BOILER + 19 * math.cos(math.radians(22.5 + 45 * k)), 42 + 19 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)], -50, 0.3)], "lava", "door_fire", bevel=1.5, weight=1.1)
    for k in range(5):
        px = BOILER - 13 + 6.5 * k
        tall = 17 - 2.6 * abs(k - 2)
        c.sweep("mid", [(px, -53, 42 - tall), (px, -53, 42 + tall)], [1.7, 1.7], "iron", "door_bars", sides=6, weight=1.5)
    c.sweep("mid", [(BOILER - 18, -54, 42), (BOILER + 18, -54, 42)], [1.9, 1.9], "iron", "door_cross", sides=6, weight=1.5)
    rivets("mid", [(BOILER + 23.4 * math.cos(math.radians(22.5 * k)), 42 + 23.4 * math.sin(math.radians(22.5 * k))) for k in range(16)], -48.6, "gold", "door_rivets", 1.05)
    for x, z, r, turn in ((BOILER - 14, 92, 9.5, 40), (BOILER + 18, 96, 6.5, 140)):
        c.ring("mid", (x, -46, z), r, 1.7, "gold", "gauge_ring", axis=(0, 1, 0), sides=22, weight=1.7)
        knob("mid", x, -40, -45, z, r, "dial", "gauge", sides=20, weight=1.3)
        c.limb("mid", (x, -48, z), (x + r * 0.7 * math.cos(math.radians(turn)), -48, z + r * 0.7 * math.sin(math.radians(turn))), 0.9, 0.4, "lava", "needle", weight=2.6)
        for k in range(7):
            a = math.radians(-30 + 40 * k)
            c.ball("mid", (x + r * 0.76 * math.cos(a), -46.6, z + r * 0.76 * math.sin(a)), (0.6, 0.5, 0.6), "dark", "marks", weight=2.6)
    boiler(-158, 14, 25, 4, 92, "flask", (12, 52))
    pipe("mid", [(-158, 14, 106), (-158, 14, 124), (-198, 0, 124)], 5.0, "pipe_c", "copper")
    pipe("mid", [(-292, -20, 210), (-292, -20, 70), (-306, -20, 56), (-330, -20, 56)], 6.0, "pipe_d", "copper")
    pipe("mid", [(-304, -34, 240), (-304, -34, 128), (-280, -34, 128)], 4.0, "pipe_e")
    valve("mid", -304, -42, 158, 8, "valve")

    # Right: the tower of the furnace
    half = lambda z: 40 - 7 * max(0.0, z - 40) / 160
    mouth = vault(TOWER, 17, 22, off=2)
    bricksof = []
    for line in courses(TOWER - 41, TOWER + 41, -14, 190, 6.4, 14, [mouth]):
        side = lambda x, z: TOWER + (x - TOWER) * half(z) / 41
        bricksof.append([(side(x, z), z) for x, z in line])
    masonry("mid", bricksof, 0, lambda x, z: 0.36 + 0.20 * (x > TOWER + 14) - 0.12 * (x < TOWER - 18), bricks, "tower", rough=0.10)
    masonry("mid", arch(TOWER, 22, 17.5, 8, 11), -6, lambda x, z: 0.50, bricks, "tower_arch", bevel=0.8)
    masonry("mid", [box(TOWER + s * 21.5 - 4, z, TOWER + s * 21.5 + 4, z + 9) for s in (-1, 1) for z in (-14, -5, 4, 13)], -6, lambda x, z: 0.50, bricks, "tower_arch", bevel=0.8)
    facets("mid", [([(TOWER - 18, -14), (TOWER + 18, -14), (TOWER + 18, 22), (TOWER + 13, 34), (TOWER, 40), (TOWER - 13, 34), (TOWER - 18, 22)], 14, 0.0)], "lava", "tower_fire")
    facets("mid", [([(TOWER - 12, -14), (TOWER + 12, -14), (TOWER + 11, 16), (TOWER, 27), (TOWER - 11, 16)], 12, 0.3)], "lava", "tower_fire_in")
    for k in range(9):
        c.plated("mid", (TOWER - 15 + 3.8 * k, 6, 1.5 + 3 * math.sin(1.9 * k)), (4, 3, 3.4), "crust", f"clinker_{k % 3}", tilt=30 * k, sides=6, rows=4)
    for z in (62, 104, 146, 186):
        w = half(z) + 1.6
        masonry("mid", [box(TOWER - w + 2 * w * k / 4, z - 3, TOWER - w + 2 * w * (k + 1) / 4, z + 3) for k in range(4)], -4, lambda x, z: 0.46, steels, "tower_band", bevel=0.8)
        rivets("mid", [(TOWER - w + 5 + (2 * w - 10) * k / 6, z) for k in range(7)], -5.4, "gold", "tower_rivets")
    lathe("mid", TOWER, 6, [(188, 36), (192, 38), (198, 38), (206, 26), (240, 20)], "steel", "tower_top", sides=20)
    for x in (TOWER - 14, TOWER + 14):       # peepholes
        facets("mid", [(line, -3, 0.44) for line in arch(x, 124, 3.2, 3, 6)] + [(box(x - 6.2, 115, x - 3.2, 124), -3, 0.44), (box(x + 3.2, 115, x + 6.2, 124), -3, 0.44)], "brick_dusk", "peep_frame")
        facets("mid", [([(x - 3.4, 115), (x + 3.4, 115), (x + 3.4, 125), (x, 128), (x - 3.4, 125)], -1, 0.3)], "lava", "peep", weight=1.3)

    # The crucible, tipped over
    cx, cz = CRUCIBLE
    way = (-0.729, -0.38, 0.569)
    along = lambda d: (cx + way[0] * d, -14 + way[1] * d, cz + way[2] * d)
    body = [(-40, 5), (-38, 16), (-32, 25), (-22, 31), (-8, 35), (8, 37), (22, 38.5)]
    for k, (a, b) in enumerate(zip(body, body[1:])):
        c.sweep("mid", [along(a[0]), along(b[0])], [a[1], b[1]], ("steel", "steel", "steel_dusk", "steel_dusk", "steel_dusk", "steel_hot")[k], "pot", sides=36, smooth=False, weight=1.05)
    for d, r in ((-20, 32.6), (6, 37.8)):
        c.sweep("mid", [along(d - 2.4), along(d - 2), along(d + 2), along(d + 2.4)], [r, r + 1.6, r + 1.6, r], "copper", "pot_band", sides=30, weight=1.2)
        e1, e2, p = (0.615, 0.0, 0.788), (-0.300, 0.925, 0.234), along(d)      # two directions across the axis
        for k in range(26):
            side = math.cos(2 * math.pi * k / 26), math.sin(2 * math.pi * k / 26)
            if side[1] < 0.35:      # not on the far side
                c.ball("mid", tuple(p[i] + (r + 1.8) * (side[0] * e1[i] + side[1] * e2[i]) for i in range(3)), (1.05, 1.05, 1.05), "gold", "pot_rivets", weight=1.7)
    c.sweep("mid", [along(20), along(22), along(27), along(28)], [39, 41.5, 41.5, 39.5], "steel_hot", "pot_lip", sides=30, weight=1.2)
    c.sweep("mid", [along(26), along(28.4)], [36.5, 36.5], "lava", "pot_glow", sides=30, weight=1.2)
    c.sweep("mid", [along(27), along(29.4)], [31, 31], "molten", "pot_metal", sides=30, weight=1.2)
    m = along(26)
    c.sweep("mid", [(m[0] - 13, m[1] - 8, m[2] - 24), (m[0] - 19, m[1] - 10, m[2] - 32), (LIP[0] + 0.5, m[1] - 11, LIP[1] + 0.5)], [8.5, 7.0, 4.6], "steel_hot", "spout", sides=10, weight=1.3)
    c.sweep("mid", [(m[0] - 12, m[1] - 14, m[2] - 22), (m[0] - 18, m[1] - 16, m[2] - 29.5), (LIP[0], m[1] - 16, LIP[1] + 1.5)], [5.0, 4.4, 3.2], "molten", "spout_metal", sides=8, weight=1.5)
    # What holds it: a yoke with a pin through each side, two blocks, chains up to the crab on the gantry
    c.sweep("mid", [(cx, -74, cz), (cx + 1, -74, cz + 30), (cx + 1, -70, 194)], [5.4, 4.4, 4.4], "steel_dusk", "yoke", sides=4, smooth=False, weight=1.3)
    knob("mid", cx, -40, -82, cz, 9.5, "copper", "pin", sides=16, weight=1.4)
    knob("mid", cx, -40, -85, cz, 4.6, "steel_dusk", "pin_in", sides=6, weight=1.5)
    c.block("mid", (cx + 1, -70, 198), (44, 12, 11), "steel_dusk", "crab", weight=1.4)
    rivets("mid", [(cx + 1 + 8 * k, 198) for k in (-2, -1, 0, 1, 2)], -77, "gold", "crab_rivets", 1.2)
    for s in (-1, 1):
        chain("mid", cx + 1 + 15 * s, -72, 203, 242, "iron", "crab_chain")
        knob("mid", cx + 1 + 15 * s, -60, -78, 206, 4.4, "copper", "crab_wheel", weight=1.5)
    # Chains that wait
    for x, z, s in ((-58, 150, 1.1), (40, 168, 0.9)):
        chain("mid", x, -30, z + 3, 242, "iron", "loose_chain")
        hook("mid", x, -30, z, s, "iron", "loose_hook")
    chain("mid", 74, -30, 128, 242, "iron", "loose_chain")
    for s in (-1, 1):
        c.sweep("mid", [(74, -30, 130), (74 + 3 * s, -30, 124), (74 + 9 * s, -30, 114), (74 + 6 * s, -30, 106), (74 + 1.5 * s, -30, 103)], [1.1, 1.3, 1.5, 1.3, 0.8], "iron", "tongs", weight=1.6)

    # ---- near: plates and gratings, under them the channel ----
    rows = ((3.4, 0.2), (0.2, -4.0), (-4.0, -9.4))
    grates = [(-330 + 11, -286), (-62, 62), (170, 226)]
    wide_at = lambda z: 1 + (3.4 - z) * 0.012
    for k, (back, front) in enumerate(rows):
        x, plates = -330 + 17 * k, []
        while x < 330:
            wide = luck.uniform(30, 46)
            plates.append([(x * wide_at(front), front), ((x + wide) * wide_at(front), front), ((x + wide) * wide_at(back), back), (x * wide_at(back), back)])
            x += wide
        masonry("near", plates, 6 - 5 * k, lambda x, z: 0.50 - 0.10 * max(0.0, 1 - abs(x) / 150) + 0.05 * k, ("floor", "floor_dusk", "floor_hot"), f"plates_{k}", rough=0.06)
        rivets("near", [(line[j][0] + (2.6 if j in (0, 3) else -2.6), (back + front) / 2) for line in plates for j in (0, 1)], 3.6 - 5 * k, "iron", "plate_rivets", 0.85)
    for a, b in grates:     # gratings: the glow of the channel between bars
        facets("near", [([(a * wide_at(-3.6), -3.6), (b * wide_at(-3.6), -3.6), (b, 1.0), (a, 1.0)], -6, 0.0)], "crust", "grate_glow", bevel=0.3)
        n = int((b - a) / 5)
        for k in range(n + 1):
            x = a + (b - a) * k / n
            c.sweep("near", [(x * wide_at(-4.0), -9, -4.0), (x, -8, 1.4)], [0.95, 0.85], "iron", "grate_bars", sides=4, weight=1.5)
        for z in (-4.0, 1.4):
            c.sweep("near", [(a * wide_at(z) - 1, -10, z), (b * wide_at(z) + 1, -10, z)], [1.2, 1.2], "iron", "grate_frame", sides=5, weight=1.5)
    masonry("near", [box(x, -14, x + 40, -9.2) for x in range(-340, 330, 40)], -14, lambda x, z: 0.64, ("floor", "floor_dusk", "floor_hot"), "girder", rough=0.03, bevel=0.9)
    rivets("near", [(x, -11.6) for x in range(-318, 322, 8)], -15.4, "iron", "girder_rivets")
    cells = [-300 + 60 * k for k in range(11)]
    hole = lambda x: vault(x, 23, -30, off=1)
    lit_bricks = [(line, -8, 0.30 + luck.gauss(0, 0.10)) for line in courses(-322, 322, -33, -13.6, 5.0, 12, [lambda z, x=x: (x - 24 * math.sqrt(max(0.0, 1 - ((z + 33) / 17) ** 2)), x + 24 * math.sqrt(max(0.0, 1 - ((z + 33) / 17) ** 2))) if z < -16.5 else None for x in cells])]
    facets("near", lit_bricks, "brick_dusk", "channel_wall", bevel=0.5)
    for x in cells:
        at = lambda a, f: (x + 24 * f * math.cos(a), -33 + 17 * f * math.sin(a))
        facets("near", [([at(math.pi * k / 9, 1.0), at(math.pi * k / 9, 1.16), at(math.pi * (k + 1) / 9, 1.16), at(math.pi * (k + 1) / 9, 1.0)], -11, 0.34 + 0.25 * (k in (0, 8))) for k in range(9)], "brick_hot", "channel_arch", bevel=0.6)
        facets("near", [(box(x - 26, -24, x + 26, -14), 6, 0.0)], "brick_dusk", "channel_back", bevel=0.2)
    facets("near", [(box(-324 + 27 * k, -34, -297 + 27 * k, -23.4), 0, 0.0) for k in range(24)], "lava", "channel", bevel=0.1)
    own = random.Random(8)
    for k in range(60):     # where it is hotter
        c.ball("near", (-324 + 11 * k + own.uniform(-5, 5), -2, -28 - own.uniform(0, 4)), (own.uniform(5, 13), 1.5, own.uniform(0.8, 1.8)), "lava", f"hotter_{k % 2}")
    for k in range(66):     # crust that swims on it
        x, r = -324 + 10 * k + own.uniform(-5, 5), own.uniform(2.5, 7)
        c.ball("near", (x, -4, -26.5 - own.uniform(0, 5)), (r, 2, 1.2), "crust", f"crust_{k % 2}", weight=1.1)

    # The basin into which it falls
    bx, bz = BASIN
    lathe("near", bx, 10, [(-1, 24), (2, 25.5), (5, 24), (10, 26.5), (bz, 28)], "floor_dusk", "basin", sides=18, smooth=False, weight=1.1)
    c.ring("near", (bx, 10, bz), 27.4, 1.9, "floor_hot", "basin_rim", axis=(0, -0.16, 1), sides=30, weight=1.4)
    c.ball("near", (bx, -4, bz + 0.6), (25, 6, 3.0), "molten", "basin_metal", weight=1.3)
    rivets("near", [(bx + 24.5 * math.cos(math.radians(a)), 7.0) for a in range(20, 170, 18)], -16, "gold", "basin_rivets", 1.1)

    # The forge
    masonry("near", courses(FORGE - 27, FORGE + 27, -1, 22, 5.8, 13, [vault(FORGE, 9, 5, low=-2)]), 8, lambda x, z: 0.40, bricks, "forge")
    facets("near", [(box(FORGE - 10, -1, FORGE + 10, 15), 14, 0.0)], "dark", "forge_dark")
    masonry("near", arch(FORGE, 5, 9, 4, 7), 4, lambda x, z: 0.42, bricks, "forge_arch")
    masonry("near", [box(FORGE - 31 + 15.5 * k, 21, FORGE - 15.5 + 15.5 * k, 26) for k in range(4)], 3, lambda x, z: 0.60, bricks, "forge_top")
    c.ball("near", (FORGE, 8, 27), (24, 8, 4.0), "lava", "forge_bed")
    for k in range(17):
        u = -1 + 2 * k / 16
        c.plated("near", (FORGE + 22 * u, 3 + (k % 3) * 4, 27 + 3.6 * (1 - u * u) + (k % 2)), (3.0, 2.8, 2.5), "crust" if k % 3 == 1 else "dark" if k % 3 else "lava", f"forge_coal_{k % 3}", tilt=25 * k, sides=6, rows=4, weight=1.1)
    # A sword that heats in it
    c.plate("near", [(FORGE + 6, 31), (FORGE + 9, 29.5), (FORGE + 32, 40), (FORGE + 31, 43)], -4, "molten", "hot_blade", thick=0.8, weight=1.6)
    c.sweep("near", [(FORGE + 28, -5, 45.6), (FORGE + 34.5, -5, 36.6)], [1.3, 1.3], "iron", "hot_guard", sides=5, weight=1.7)
    c.sweep("near", [(FORGE + 31, -5, 41), (FORGE + 40, -5, 45.4)], [1.1, 1.2], "copper", "hot_grip", sides=5, weight=1.7)

    def sword(x, y, z, degrees, long, material, group, broad=2.6):
        """A blade that stands with its tip in something. `degrees`: where the grip points."""
        a = math.radians(degrees)
        at = lambda d, off: (x + d * math.cos(a) - off * math.sin(a), z + d * math.sin(a) + off * math.cos(a))
        c.plate("near", [at(0, 0), at(5, -broad), at(long, -broad * 1.15), at(long, broad * 1.15), at(5, broad)], y, material, group, ridge=[at(4, 0), at(long - 1, 0)], thick=0.9, weight=1.5)
        (gx, gz), (hx, hz) = at(long, -broad * 3), at(long, broad * 3)
        c.sweep("near", [(gx, y - 1, gz), (hx, y - 1, hz)], [1.15, 1.15], "gold" if int(long) % 2 else "iron", f"{group}_guard", sides=5, weight=1.6)
        (gx, gz), (hx, hz) = at(long, 0), at(long + 8, 0)
        c.sweep("near", [(gx, y - 1, gz), (hx, y - 1, hz)], [0.95, 0.95], "copper", f"{group}_grip", sides=5, weight=1.6)
        c.ball("near", (*at(long + 9, 0)[:1], y - 1, at(long + 9, 0)[1]), (1.7, 1.5, 1.7), "gold" if int(long) % 2 else "iron", f"{group}_guard", weight=1.6)

    # Heaps of swords
    for cx0, wide, high, count, seed in ((-290, 34, 22, 24, 2), (232, 30, 15, 17, 6)):
        own = random.Random(seed)
        for k in range(26):
            u = own.uniform(-1, 1)
            c.plated("near", (cx0 + u * wide, 12, own.uniform(0, 1) * high * (1 - abs(u) ** 1.5) * 0.8), (6, 4, 3), "floor", f"scrap_{k % 3}", tilt=own.uniform(-50, 50), sides=6, rows=4)
        for k in range(count):
            u = own.uniform(-1, 1)
            lying = own.random() < 0.45
            turn = own.choice((own.uniform(-22, 28), own.uniform(152, 200))) if lying else 90 - 40 * u + own.uniform(-20, 20)
            z = high * (1 - abs(u) ** 1.5) * own.uniform(0.2, 0.95)
            sword(cx0 + u * wide * (0.6 if lying else 0.9), 6 - 0.9 * (k % 8), max(z, 2.5 if lying else 0), turn, own.uniform(19, 34), "blade", f"sword_{k % 6}", own.uniform(1.8, 2.8))
    for x, turn, long in ((-128, 97, 33), (-112, 82, 27), (86, 104, 30)):       # some stand alone
        sword(x, 8, 0, turn, long, "blade", "sword_0" if x < 0 else "sword_1", 2.6)

    # Anvils
    def anvil(x, y, k, f):
        lathe("near", x, y, [(-1, 12 * k), (1, 12.5 * k), (13 * k, 10.5 * k)], "copper", "stump", sides=14)
        c.ring("near", (x, y, 9 * k), 11.6 * k, 1.1 * k, "iron", "stump_band", sides=18, weight=1.6)
        c.block("near", (x, y - 2, 15 * k), (20 * k, 13, 4 * k), "steel", "anvil", top=0.8, weight=1.3)
        c.block("near", (x, y - 2, 20 * k), (10 * k, 9, 8 * k), "steel", "anvil", weight=1.3)
        c.block("near", (x + f * 1.5 * k, y - 2, 26.4 * k), (28 * k, 13, 7 * k), "steel", "anvil_top", weight=1.35)
        c.spike("near", (x - f * 12 * k, y - 2, 26.8 * k), (x - f * 26 * k, y - 2, 28.8 * k), 3.5 * k, "steel", "anvil_top", sides=8, weight=1.35)
        c.limb("near", (x + f * 9 * k, y - 8, 30.5 * k), (x - f * 9 * k, y - 8, 34 * k), 0.9, 0.8, "copper", "hammer_grip", weight=1.7)
        c.block("near", (x - f * 9 * k, y - 8, 33.4 * k), (5 * k, 5, 9 * k), "iron", "hammer", tilt=-f * 12, weight=1.6)

    anvil(-158, -6, 1.0, 1)
    anvil(196, -6, 0.9, -1)
    # Ingots, some still red
    for x0, seed, wide in ((236, 1, 3), (-246, 5, 4)):
        for row in range(3):
            for k in range(wide - row):
                x = x0 + 13 * k + 6.5 * row
                c.block("near", (x, -10 + row, 2.6 + 5 * row), (12.4, 9, 5.2), "lava" if (k + row * 2 + seed) % 5 == 0 else "copper" if (k + row) % 2 else "steel_dusk", f"ingot_{(k + row) % 3}", top=0.76, weight=1.25)

    # ---- fire ----
    def blaze(bone, x, y, z, high, wide, t, seed, inner="molten"):
        own = random.Random(seed)
        for part, (material, tall, size, count, r) in enumerate((("flame", 1.0, 1.0, 9, 3.6), (inner, 0.58, 0.62, 5, 2.7))):
            for k in range(count):
                u = -1 + 2 * k / (count - 1)
                phase, beat = own.random(), own.choice((1, 2))
                tongue = high * tall * (1 - 0.62 * abs(u) ** 1.5) * (0.78 + 0.26 * math.sin(2 * math.pi * (beat * t + phase)))
                bend = wide * (0.08 + 0.16 * math.sin(2 * math.pi * (t + 0.6 * phase))) - u * wide * 0.42 * size
                foot = x + u * wide * size * 0.78
                c.tuft(bone, (foot, y - 3 * part, z - 1.5), (foot + bend, y - 3 * part, z + tongue), r * wide / 16 * (1.1 - 0.35 * abs(u)), material, f"{bone}_{part}", curve=0.18 * math.sin(2 * math.pi * (t + phase)) - 0.30 * u, weight=1.2 + 0.2 * part)
        for k in range(3):      # tongues that tear off
            age = (t + k / 3 + own.uniform(0, 0.08)) % 1
            s = wide * 0.15 * (1 - age) ** 0.7
            px, pz = x + wide * 0.5 * math.sin(k * 2.4 + 3 * age), z + high * (0.78 + 0.62 * age)
            c.tuft(bone, (px, y - 1, pz), (px + s * 0.8, y - 1, pz + s * 3.6), s, "flame", f"{bone}_lick", curve=0.3 * (-1) ** k, weight=1.4)

    def embers(bone, x, z, wide, high, count, t, seed, y=-20):
        own = random.Random(seed)
        for k in range(count):
            age, px = (t + own.random()) % 1, x + own.uniform(-1, 1) * wide
            s = own.uniform(0.6, 1.1) * (1 - age) ** 0.6
            c.ball(bone, (px + 7 * math.sin(4 * age + k), y, z + own.uniform(0, 0.3) * high + high * 0.75 * age), (s, s, s), "flame" if k % 3 else "molten", f"{bone}_ember", weight=2.0)

    for i, bone in enumerate(FIRE):
        t = i / len(FIRE)
        # The metal: thick and thin parts run down the stream
        tall = LIP[1] + 1 - bz
        for part, (material, r0) in enumerate((("lava", 4.3), ("molten", 2.6))):
            line, radii = [], []
            for k in range(45):
                f = k / 44
                beat = math.sin(2 * math.pi * (f * 4 - t)) + 0.5 * math.sin(2 * math.pi * (f * 7 - 2 * t) + 1)
                line.append((LIP[0] - 5.5 * f ** 0.5 + 0.35 * math.sin(2 * math.pi * (f * 3 - t)) * f, -70 - 3 * part, LIP[1] + 1 - tall * f))
                radii.append(r0 * (1 - 0.30 * f) + 0.62 * beat * (0.35 + f))
            c.sweep(bone, line, radii, material, f"{bone}_stream_{part}", sides=8, weight=1.2 + 0.2 * part)
        for k in range(3):      # drops that come off it
            f = (t + k / 3) % 1
            c.ball(bone, (LIP[0] - 5.5 * f ** 0.5 + (6.5, -6.5, 8)[k] * (0.7 + 0.3 * f), -72, LIP[1] - tall * f ** 1.6), (1.1, 1, 1.9), "lava", f"{bone}_drop", weight=2.0)
        # Where it lands
        for k, (wide, high) in enumerate(((13, 4.4), (7.5, 6.4))):
            pulse = 1 + 0.16 * math.sin(2 * math.pi * (t + 0.3 * k))
            c.ball(bone, (LIP[0] - 5.5, -72 - k, bz + 2 + k), (wide * pulse, 3, high / pulse * 0.8), ("lava", "molten")[k], f"{bone}_crown_{k}", weight=1.2 + 0.2 * k)
        for k in range(3):
            f = (t + k / 3) % 1
            c.ring(bone, (LIP[0] - 5.5, -20, bz + 0.6), 6 + 17 * f, 0.9 * (1 - f) + 0.25, "lava", f"{bone}_ripple", axis=(0, -0.10, 1), sides=26, weight=1.5)
        own = random.Random(33)
        for k in range(34):     # sparks in arcs
            age = (t + own.random()) % 1
            side, up = own.uniform(-1, 1), own.uniform(0.45, 1.0)
            path = lambda a: (LIP[0] - 5.5 + 58 * side * a, bz + 5 + 118 * up * a - 128 * a * a)
            (x, z), (x2, z2) = path(age), path(max(0.0, age - 0.055))
            if z > (1 if abs(x - bx) > 28 else bz):
                c.sweep(bone, [(x, -76, z), (x2, -76, z2)], [0.95 * (1 - 0.6 * age), 0.2], "flame" if age > 0.42 or k % 3 == 0 else "molten", f"{bone}_spark_{k % 3}", sides=4, weight=2.0)
        blaze(bone, FORGE, -6, 29, 30, 18, t, 51)
        embers(bone, FORGE, 48, 16, 84, 10, t, 61)
        blaze(bone, TOWER, 9, -1, 29, 13, (t + 0.3) % 1, 52)
        embers(bone, TOWER - 6, 14, 26, 90, 9, t, 62)
        embers(bone, BOILER, 40, 18, 60, 5, t, 63, y=-60)
        embers(bone, 0, 2, 150, 92, 9, t, 64)
        # Light that runs through the channel
        own = random.Random(9)
        for k in range(34):
            x = -330 + 20 * ((k + t + own.uniform(-0.2, 0.2)) % 34)
            cell = (x + 330) % 60 - 30
            if abs(cell) < 19:
                r = own.uniform(3.0, 7.0)
                c.ball(bone, (x, -12, -28 + own.uniform(-3, 2.2)), (r, 1.4, 0.75), "molten" if k % 3 else "lava", f"{bone}_run", weight=1.5)

    # ---- front ----
    def girder(x, wide, seed):
        own = random.Random(seed)
        for s in (-1, 1):
            facets("front", [(box(x + s * wide - 3.4, z, x + s * wide + 3.4, z + 46), -130, 0.42 + own.uniform(-0.06, 0.06)) for z in range(-36, 240, 46)], "front", "girder", bevel=1.1)
            rivets("front", [(x + s * wide, z) for z in range(-28, 240, 11)], -132, "front", "girder_rivets", 1.3)
        for k in range(7):
            z = -30 + 42 * k
            for a, b, y in ((-1, 1, -124), (1, -1, -120)):
                c.sweep("front", [(x + a * wide, y, z), (x + b * wide, y, z + 42)], [2.3, 2.3], "front", f"brace_{b}", sides=4, weight=1.1)
        for z in (40, 134):
            facets("front", [([(x - wide - 6, z), (x + wide + 6, z), (x + wide + 6, z + 15), (x - wide - 6, z + 15)], -134, 0.36)], "front", "gusset", bevel=1.4, weight=1.1)
            rivets("front", [(x + u * wide, z + h) for u in (-1, -0.33, 0.33, 1) for h in (4, 11)], -136, "front", "gusset_rivets", 1.4)

    girder(-304, 13, 1)
    girder(312, 14, 2)
    c.sweep("front", [(-300, -118, 178), (-262, -118, 214), (-236, -118, 246)], [4.2, 4.2, 4.2], "front", "strut", sides=4)
    c.sweep("front", [(306, -118, 186), (272, -118, 216), (250, -118, 246)], [4.2, 4.2, 4.2], "front", "strut", sides=4)
    for x, z, link in ((-264, 118, 12), (-250, 168, 9), (270, 96, 12)):
        chain("front", x, -140, z + 3, 250, "front", "front_chain", link=link, r=link * 0.14)
    hook("front", -264, -140, 116, 2.0, "front", "front_hook")
    hook("front", 270, -140, 94, 2.2, "front", "front_hook")
    for x0, x1 in ((-326, -258), (262, 326)):       # pipes along the lower edge
        c.sweep("front", [(x0, -146, -20), (x1 - 8 * (x0 < 0) + 0, -146, -20)] if x0 < 0 else [(x0 + 8, -146, -20), (x1, -146, -20)], [6.5, 6.5], "front", "front_pipe", sides=12)
        end = x1 - 8 if x0 < 0 else x0 + 8
        c.sweep("front", [(end, -146, -20), (end + (4 if x0 < 0 else -4), -146, -22), (end + (6 if x0 < 0 else -6), -146, -38)], [6.5, 6.6, 6.5], "front", "front_pipe", sides=12)
        for f in (0.35, 0.8):
            px = x0 + (x1 - x0) * f
            c.sweep("front", [(px - 1.8, -146, -20), (px + 1.8, -146, -20)], [8.6, 8.6], "front", "front_collar", sides=12, weight=1.2)

    still = lambda *visible: {"root": (0, 0), "visible": visible}
    for layer in LAYERS:
        c.animate(layer, [still(layer)], [1])
    turned = lambda i: {name: way * 720 / teeth * i / 8 for name, (teeth, _, _, way) in GEARS.items()}
    c.animate("gears", [{**still(*GEARS), **turned(i)} for i in range(8)], [7] * 8, loop=True)
    c.animate("fire", [still(bone) for bone in FIRE], [6] * 6, loop=True)
    return c


if __name__ == "__main__":
    run(foundry)
