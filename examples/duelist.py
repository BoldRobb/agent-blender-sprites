"""A duelist behind a porcelain fox mask with one ear broken off: a thin curved blade, a parrying dagger, and a scarf that is never still.

blender -b -P examples/duelist.py -- build/duelist
"""
import math
import pathlib
import random
import sys

import bpy

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/blender-sprites/scripts"))

from creature import SKEW, Creature, rotate, run  # noqa: E402
from effects import star, streaks, wave  # noqa: E402
from poses import SIDES, humanoid, mix, stance  # noqa: E402

RAMPS = {
    "porcelain": ["#77648a", "#b7a4b8", "#e2d5d2", "#f7eee2", "#fffaf0", "#ffffff"],
    "coat": ["#14243c", "#1f3f5a", "#2f6278", "#4a8c98", "#7dbcba", "#b4e4d6"],
    "hem": ["#14243c", "#1f3f5a", "#2f6278", "#4a8c98", "#5fa3a8", "#5fa3a8"],
    "cape": ["#1c1a3a", "#2d2f5c", "#45508a", "#6a7eb8", "#a3b9e2"],
    "trousers": ["#2a2338", "#483c55", "#6d5d74", "#9a8895", "#cfc0bf"],
    "leather": ["#2b1822", "#54302e", "#85503a", "#b97b4e", "#ecb981"],
    "steel": ["#2a3352", "#52638a", "#8ea2c4", "#cbd8ea", "#f8fcff"],
    "gold": ["#5a2f26", "#a8662c", "#e2a840", "#ffdf80", "#fffbdc"],
    "scarf": ["#4a0c28", "#861432", "#c4233a", "#ea4540", "#ff8060"],
    "ember": ["#7a1a2c", "#b83430", "#ea5a34", "#ff8a3c", "#ffc070"],
    "flare": ["#a83c28", "#e0682c", "#ff9a3a", "#ffc75a", "#fff0a8"],
    "dark": ["#100c1c", "#100c1c", "#1e1830", "#1e1830"],
    "light": ["#ffb340", "#ffe08a", "#fff6d0", "#ffffff"],
    "trail": ["#c2601e"] * 4, "glare": ["#ffc04a"] * 4, "flash": ["#fff8dc"] * 4,
    "ghost": ["#8e1c38"] * 4,
    "dust": ["#565070", "#837b94", "#b3aab4", "#ddd6d4"],
}
K = 1.7
DEEP = -4.4 * 1.02
TIP = 29.6  # how far the point of the blade is from the hand
DRAWINGS = dict(idle=8, run=8, jump=6, fall=4, roll=8, combo=18, plunge=8, parry=7, hurt=4)


class Dancer(Creature):
    """The game moves him, his drawings stay in place. 'travel' tells the cloth where he would be by then."""

    def _hook(self, chain, pose):
        (x, z), angle = super()._hook(chain, pose)
        dx, dz = pose.get("travel", (0.0, 0.0))
        return (x + dx, z + dz), angle


def duelist():
    c = Dancer("duelist", (250, 166), RAMPS, ground=20, center_x=16)
    c.room = 130.0
    # Pictures this large go through tiles on the disk, and those fail when several Blenders work at once.
    bpy.context.scene.cycles.use_auto_tile = False
    c.glowing = ("light", "trail", "glare", "flash", "ghost")
    c.wear = 0.12
    c.textures = {"leather": ("grain", 1.6, 0.18), "steel": ("scratches", 1.0, 0.3)}
    c.ankle, c.sole = 2.2 * K, (-1.4 * K, 4.4 * K)
    bones, v = humanoid(K, shoulder=4.4, hip=1.7)

    def trailing(start, turns, long):
        points, (x, y, z) = [start], start
        for i, a in enumerate(turns):
            dx, dz = rotate(long, 0, a)
            x, z = x + dx, z + dz
            points.append((x, y, z))
        return [v(*p) for p in points]

    c.chain(bones, "scarf", "chest", trailing((-1.4, -1.6, 27.0), (184, 190, 196, 200, 200, 196, 190, 186, 184), 3.2), stiffness=0.012, drag=0.86, gravity=(0, -0.10), limits=(-75, 74), floor=2.5)
    c.chain(bones, "tail", "chest", trailing((-1.2, 1.4, 26.6), (196, 206, 212, 214, 210, 204, 198), 3.0), stiffness=0.016, drag=0.85, gravity=(0, -0.11), limits=(-75, 74), floor=2.5)
    c.chain(bones, "cape", "chest", trailing((-1.8, 0.4, 26.0), (238, 250, 254, 256), 2.7), stiffness=0.09, drag=0.84, gravity=(0, -0.15), limits=(-62, 22), floor=4)
    c.chain(bones, "skirt", "hips", trailing((-1.3, 0, 17.0), (246, 254, 256, 252), 2.5), stiffness=0.09, drag=0.84, gravity=(0, -0.15), limits=(-62, 30), floor=2.5)
    for clip, many in DRAWINGS.items():
        for i in range(many):
            bones[f"fx_{clip}_{i}"] = ("hips", v(0, 0, 15.6), v(0, 0, 20))
    bones["gaze"] = ("head", v(3, -2, 30.4), v(6, -2, 30.4))
    for side in ("edge", "back"):
        bones[f"blade_{side}"] = ("hand_near", v(5, DEEP, 16), v(12, DEEP, 16))
    c.skeleton(bones)
    c.hidden = ("gaze", "blade_edge", "blade_back", *(b for b in bones if b.startswith("fx_")))

    # Everything below is measured as if he were 32 high
    def limb(bone, a, b, ra, rb, *rest, **more):
        c.limb(bone, v(*a), v(*b), ra * K, rb * K, *rest, **more)

    def ball(bone, at, radii, *rest, **more):
        c.ball(bone, v(*at), tuple(r * K for r in radii), *rest, **more)

    def plated(bone, at, radii, *rest, **more):
        c.plated(bone, v(*at), tuple(r * K for r in radii), *rest, **more)

    def spike(bone, a, b, r, *rest, **more):
        c.spike(bone, v(*a), v(*b), r * K, *rest, **more)

    def tuft(bone, a, b, r, *rest, **more):
        c.tuft(bone, v(*a), v(*b), r * K, *rest, **more)

    def ring(bone, at, r, thick, *rest, **more):
        c.ring(bone, v(*at), r * K, thick * K, *rest, **more)

    def sweep(bone, points, radii, *rest, **more):
        c.sweep(bone, [v(*p) for p in points], [r * K for r in radii], *rest, **more)

    def plate(bone, outline, y, *rest, ridge=None, thick=0.4, **more):
        c.plate(bone, [(px * K, pz * K) for px, pz in outline], y * K, *rest, thick=thick * K, ridge=ridge and [(px * K, pz * K) for px, pz in ridge], **more)

    def cloth(chain, top, bottom, *rest, **more):
        c.cloth(chain, [(a * K, b * K) for a, b in top], [(a * K, b * K) for a, b in bottom], *rest, **more)

    # ---- legs ----
    limb("hips", (-0.1, 0, 15.6), (0.1, 0, 17.6), 2.35, 2.1, "trousers", "hips")
    for l, s in SIDES:
        y = s * 1.7
        limb(f"thigh_{l}", (0, y, 15.2), (0.9, y, 9.2), 1.85, 1.2, "trousers", f"leg_{l}")
        limb(f"shin_{l}", (0.9, y, 9.4), (0.1, y, 6.0), 1.35, 1.3, "leather", f"boot_{l}", weight=1.1)
        limb(f"shin_{l}", (0.1, y, 6.0), (-0.2, y, 2.2), 1.3, 0.85, "leather", f"boot_{l}", weight=1.1)
        ring(f"shin_{l}", (0.85, y, 9.5), 1.55, 0.42, "leather", f"cuff_{l}", axis=(-0.15, 0, 1), weight=1.6)
        limb(f"foot_{l}", (-0.5, y, 1.2), (1.8, y, 0.85), 1.05, 0.85, "leather", f"boot_{l}", weight=1.1)
        tuft(f"foot_{l}", (1.2, y, 1.05), (4.7, y, 0.9), 0.95, "steel", f"toe_{l}", curve=0.03, weight=1.5)
        for k in range(2):
            ring(f"shin_{l}", (0.0, y, 5.4 - 2.0 * k), 1.32 - 0.2 * k, 0.2, "gold", f"strap_{l}", weight=1.7)
    for k in range(3):  # steel on the leg he puts forward
        plated("shin_far", (1.5 - 0.35 * k, 1.5, 9.2 - 2.0 * k), (1.1, 1.3, 1.35), "steel", f"greave_{k % 2}_far", sides=6, rows=4, weight=1.4)
    plated("shin_near", (1.9, -1.9, 9.6), (1.0, 1.1, 1.3), "steel", "knee_near", sides=6, rows=4, weight=1.5)
    # ---- a coat cut close, belts, a bandolier ----
    limb("torso", (0, 0, 18.0), (0.4, 0, 22.0), 1.7, 2.2, "coat", "coat")
    ball("chest", (0.5, 0, 24.0), (2.35, 3.1, 2.8), "coat", "coat")
    ball("hips", (0.1, 0, 16.9), (2.2, 2.2, 1.4), "coat", "coat")
    ring("torso", (0.0, 0, 18.3), 1.9, 0.5, "leather", "belt", weight=1.7)
    ring("hips", (0.1, 0, 17.0), 2.3, 0.34, "leather", "belt_low", axis=(0.35, 0, 1), weight=1.6)
    plated("torso", (1.8, -1.0, 18.3), (0.65, 0.7, 0.8), "gold", "buckle", weight=2.4)
    sweep("chest", [(-1.8, -2.6, 26.0), (0.6, -3.3, 24.2), (2.3, -2.0, 21.8)], [0.42, 0.42, 0.42], "leather", "strap", weight=1.8)
    for k in range(3):
        ball("chest", (2.5 - 0.10 * k, -1.2, 21.4 + 1.4 * k), (0.34, 0.34, 0.34), "gold", "buttons", weight=2.2)
    plated("hips", (0.4, -2.6, 15.9), (1.5, 0.7, 1.5), "leather", "pouch", sides=6, rows=4, weight=1.5)
    # ---- cloth ----
    cloth("skirt", [(-1.6, 2.2), (-1.0, 0.8), (-0.2, -0.6), (0.7, -2.0), (1.6, -2.8)], [(-2.6, 3.2), (-1.4, 1.2), (0.0, -0.6), (1.5, -2.4), (2.8, -3.6)], "hem", "skirt", torn=(0.0, 0.22, 0.42, 0.2, 0.02), fold=0.15, rows=3)
    cloth("skirt", [(-1.2, 2.4), (0.4, 0.6), (1.6, -1.6)], [(-2.2, 3.4), (0.4, 0.8), (2.4, -2.2)], "ember", "skirt_in", torn=(0.12, 0.46, 0.14), fold=0.3, weight=0.8)
    cloth("cape", [(-1.6, 3.4), (-1.0, 2.0), (-0.2, 0.4), (0.6, -1.2), (1.4, -2.6)], [(-3.0, 4.6), (-1.6, 2.6), (0.0, 0.4), (1.7, -1.8), (3.2, -3.6)], "cape", "cape", torn=(0.0, 0.10, 0.02, 0.14, 0.04), fold=0.5, rows=3)
    ring("chest", (0.4, 0, 26.0), 2.7, 0.55, "cape", "collar", axis=(-0.25, 0, 1), squash=1.2, weight=1.2)
    # The scarf: one colour burns into the next
    for chain, wide, dy, name in (("tail", 0.85, 0.0, "tail"), ("scarf", 1.0, 0.0, "scarf")):
        for n, (material, a, b) in enumerate((("scarf", 0.0, 0.52), ("ember", 0.38, 0.80), ("flare", 0.68, 1.0))):
            columns = ((-1.0, 0.5), (-0.35, -0.1), (0.35, 0.2), (1.0, -0.5))
            torn = [1 - b + (0.10, 0.0, 0.07, 0.02)[k] * (1.8 if n == 2 else 1) for k in range(4)]
            cloth(chain, [(p * 1.15 * wide, q * 0.6 - 0.10 * n) for p, q in columns], [(p * 1.9 * wide, q - 0.10 * n) for p, q in columns], material, name, torn=torn, start=a / b, fold=0.22, rows=3, weight=1.15)
            if a:  # `cloth` ties its first corner to the first bone, and this strip begins further down
                piece = c.pieces[-1]
                near = [(piece.vertex_groups[g.group], g.weight) for g in piece.data.vertices[1].groups]
                piece.vertex_groups[0].remove([0])
                for one, part in near:
                    one.add([0], part, "REPLACE")
    limb("chest", (-0.5, -0.4, 26.8), (1.8, -0.5, 26.5), 1.9, 1.7, "scarf", "wrap", flat=1.25, weight=1.25)
    ring("chest", (0.7, -0.1, 27.4), 2.05, 0.75, "scarf", "wrap_top", axis=(-0.12, 0, 1), weight=1.3)
    ball("chest", (-1.4, -1.5, 27.0), (1.0, 0.9, 1.0), "ember", "knot", weight=1.5)
    # ---- the mask ----
    ball("head", (0.3, 0, 30.2), (2.45, 2.3, 2.6), "coat", "hood", tilt=-8)
    tuft("head", (-0.8, 0, 31.4), (-4.2, 0, 30.6), 1.6, "coat", "hood", curve=0.25)
    ball("head", (1.6, -0.1, 30.5), (1.95, 2.15, 2.3), "porcelain", "mask", tilt=-10, weight=1.4)
    limb("head", (2.5, -0.2, 29.9), (5.5, -0.4, 28.5), 1.6, 0.42, "porcelain", "mask", weight=1.4)
    plate("head", [(2.0, 31.2), (-0.7, 32.2), (-4.0, 37.0), (-0.8, 35.6), (1.6, 33.2)], -1.7, "porcelain", "ear", ridge=[(0.6, 32.3), (-2.4, 35.4)], thick=0.7, weight=1.5)
    plate("head", [(0.8, 32.4), (-0.3, 32.9), (-2.6, 35.7), (-0.3, 34.3)], -2.45, "scarf", "ear_in", thick=0.2, weight=2.0)
    sweep("head", [(1.9, 1.1, 31.7), (1.5, 1.4, 33.2), (1.2, 1.5, 34.2)], [1.15, 0.95, 0.7], "porcelain", "ear_stump", sides=5, flat=0.6, smooth=False, weight=1.5)
    limb("head", (1.6, -2.1, 31.5), (4.0, -1.35, 30.0), 0.66, 0.44, "dark", "socket", weight=2.6)
    limb("head", (2.15, -2.85, 31.35), (3.95, -1.95, 30.2), 0.30, 0.24, "light", "eye", weight=5.0)
    limb("head", (1.5, -2.35, 29.9), (1.9, -2.0, 28.6), 0.32, 0.18, "scarf", "mark", weight=2.4)
    limb("head", (2.6, -0.9, 32.3), (4.0, -0.8, 30.9), 0.26, 0.20, "scarf", "mark", weight=2.2)
    tuft("gaze", (2.6, -2.6, 30.8), (-4.6, -2.8, 32.4), 0.5, "light", "gaze", curve=-0.12, flat=0.5, weight=2.6)
    # ---- arms: steel on one, cloth on the other ----
    for l, s in SIDES:
        y, deep = s * 4.4, DEEP if s < 0 else 4.4 * 0.45
        limb(f"arm_{l}", (0.4, y, 25.0), (-0.6, y * 1.06, 19.8), 1.45, 1.1, "coat", f"arm_{l}", weight=1.1)
        limb(f"forearm_{l}", (-0.5, y * 1.05, 19.5), (2.6, deep, 16.6), 1.1, 0.95, "leather", f"bracer_{l}", weight=1.2)
        ring(f"forearm_{l}", (0.1, y * 1.03, 18.9), 1.25, 0.3, "gold", f"bracer_rim_{l}", axis=(1, 0, -0.9), weight=1.7)
        ball(f"hand_{l}", (3.8, deep, 16), (0.95, 0.95, 0.95), "leather", f"glove_{l}", weight=1.7)
    for i in range(3):
        r = 2.05 - 0.28 * i
        plated("arm_near", (0.35 - 0.2 * i, -4.9, 25.6 - 1.35 * i), (r, r * 0.8, 1.15), "steel", f"pauldron_{i}", tilt=10, sides=8, rows=5, weight=1.4)
    ring("arm_near", (0.0, -5.0, 22.5), 1.45, 0.2, "gold", "pauldron_rim", axis=(-0.12, 0, 1), squash=0.85, weight=1.8)
    plated("forearm_near", (0.8, DEEP - 0.5, 18.5), (1.5, 0.8, 1.0), "steel", "vambrace", tilt=-40, sides=6, rows=4, weight=1.5)
    # ---- the blade, and the dagger ----
    y = DEEP
    limb("hand_near", (2.0, y, 16), (5.6, y, 16), 0.42, 0.42, "dark", "grip", weight=1.6)
    ball("hand_near", (1.6, y, 16), (0.6, 0.6, 0.6), "gold", "pommel", weight=2.0)
    ring("hand_near", (5.7, y, 16), 1.25, 0.3, "gold", "guard", axis=(1, 0, 0.1), sides=10, weight=2.0)
    sweep("hand_near", [(5.7, y - 0.4, 14.9), (4.0, y - 0.6, 14.0), (2.2, y - 0.4, 14.6), (1.6, y, 15.8)], [0.28] * 4, "gold", "bow", weight=1.9)
    for side, s in (("edge", 1), ("back", -1)):
        spine = lambda t: (6.0 + 27.0 * t, 16 + s * (3.4 * t ** 2.2 - 0.25 * math.sin(math.pi * t)))
        wide = lambda t: 0.6 * (1 - 0.25 * t) * min(1.0, (1 - t) / 0.16 + 0.02)
        steps = [k / 14 for k in range(15)]
        upper = [(spine(t)[0], spine(t)[1] + s * wide(t)) for t in steps]
        lower = [(spine(t)[0], spine(t)[1] - s * wide(t)) for t in steps]
        middle = [(spine(t)[0], spine(t)[1] + s * wide(t) * 0.05) for t in steps[:-1]]
        plate(f"blade_{side}", upper + lower[::-1], y - 0.05, "steel", "blade", ridge=middle, thick=0.3, weight=1.9)
        hot = [(spine(t)[0], spine(t)[1] - s * wide(t) * 0.25) for t in steps]
        lip = [(spine(t)[0] + 0.1 * t, spine(t)[1] - s * (wide(t) + 0.22 * (1 - t ** 6))) for t in steps]
        plate(f"blade_{side}", hot + lip[::-1], y - 0.5, "light", "blade_glow", weight=2.6)
    y = 4.4 * 0.45
    limb("hand_far", (2.6, y, 16), (5.2, y, 16), 0.4, 0.4, "dark", "dagger_grip", weight=1.6)
    limb("hand_far", (5.2, y, 14.3), (5.2, y, 17.7), 0.36, 0.36, "gold", "dagger_guard", weight=2.0)
    plate("hand_far", [(5.4, 15.2), (5.4, 16.8), (10.4, 16.6), (13.6, 16.0), (10.4, 15.4)], y - 0.1, "steel", "dagger", ridge=[(6, 16), (12, 16)], thick=0.3, weight=1.9)

    # ---- how he moves ----
    H = lambda px, pz: (px * K, pz * K)
    F = lambda px, pz=0.0, turn=0.0: (px * K, pz * K, turn)

    def between(a, b, t, holds):
        """Like `mix`, with the blade on the way it is told to take."""
        pose = mix(a, b, t)
        c.aim(pose, "hand_near", holds)
        return pose

    def flutter(poses, ticks, high=7.0, beat=36.0):
        """A wave that runs down the scarf, on top of how it hangs. `beat`: ticks of one wave."""
        now = 0
        for i, pose in enumerate(poses):
            for name, late in (("scarf", 0.0), ("tail", 1.9)):
                before = 0.0
                for j, bone in enumerate(c.chains[name]["bones"]):
                    turn = high * (0.4 + 0.22 * j) * math.sin(2 * math.pi * now / beat - 0.85 * j - late)
                    pose[bone] = pose.get(bone, 0.0) + turn - before
                    before = turn
            now += ticks[i]
        return poses

    def grip_of(pose):
        """Where the sword hand is, and where the blade points."""
        return (*c.points(pose)["hand_near"][0], c.angles(pose)["hand_near"])

    def point_of(pose, flipped=False):
        """The point of the blade, in the measure of the effects."""
        x, z, a = grip_of(pose)
        dx, dz = rotate(TIP, -3.2 if flipped else 3.2, a)
        return x / K + dx, z / K + dz

    def move(name, poses, ticks, fx=None, back=(), travel=None, gaze=(), high=7.0, beat=36.0, **more):
        """`fx`: drawing -> effects, each a function of the bone and of a function that places a point of the picture. `back`: the
        drawings in which the blade cuts with its other side. `travel`: how far the game has carried him by then."""
        for i, pose in enumerate(poses):
            pose = poses[i] = dict(pose)
            bone, side = f"fx_{name}_{i}", "blade_back" if i in back else "blade_edge"
            pose[bone] = -pose.get("hips", 0.0)
            pose["visible"] = (bone, side, *(("gaze",) if i in gaze else ()))
            pose["scale"] = {"head": (1.1, 1.1), side: (1.0, pose.pop("short", 1.0))}
            if travel:
                pose["travel"] = (travel[i][0] * K, travel[i][1] * K)
            rx, rz = pose["root"]
            for effect in (fx or {}).get(i, ()):
                # What is nearer than the blade is seen further back, so it has to be put ahead.
                effect(bone, lambda x, z, y=-14.0: (x - rx + (DEEP * K - y) * SKEW, y, z - rz + 15.6 * K))
            x, z, angle = grip_of(pose)
            tip = z + (TIP * math.sin(math.radians(angle)) + 3.4 * math.cos(math.radians(angle)) * (-1 if side == "blade_back" else 1)) * K * pose["scale"][side][1]
            if tip < -0.5:
                print(f"note: {name} {i}: the point of the blade is {tip:.1f} under the ground")
        c.animate(name, flutter(poses, ticks, high, beat), ticks, **more)

    # ---- the paths of the blade ----
    def path(states, n=48):
        """`states`: (pose or point of the hand, angle), in the order in which the blade goes through them."""
        knots = [((*grip_of(at)[:2], a) if isinstance(at, dict) else (*at, a)) for at, a in states]
        knots, out = [knots[0], *knots, knots[-1]], []
        for k in range(n + 1):
            u = k / n * (len(states) - 1)
            i = min(int(u), len(states) - 2)
            u -= i
            p0, p1, p2, p3 = knots[i:i + 4]
            out.append(tuple(0.5 * (2 * q + (r - p) * u + (2 * p - 5 * q + 4 * r - s) * u * u + (3 * q - p - 3 * r + s) * u ** 3) for p, q, r, s in zip(p0, p1, p2, p3)))
        return out

    def ribbon(bone, put, line, inner, outer, y, material, group, weight=0.9, low=True):
        """A band of light along a path, between two distances from the hand. Near the ground it bends and runs along it, or ends there if not `low`."""
        rows, clear = [], []
        for i, (x, z, a) in enumerate(line):
            t, dx, dz = i / (len(line) - 1), math.cos(math.radians(a)), math.sin(math.radians(a))
            most = (z - 1.0) / -dz if dz < -0.01 else 1e9
            far = (outer(t) ** -7 + max(most, 0.5) ** -7) ** (-1 / 7)
            clear.append(low or most > outer(t))
            near = max(min(far - (outer(t) - inner(t)), far - 0.02), 0.5)
            rows += [put(x + dx * far, z + dz * far, y), put(x + dx * near, z + dz * near, y)]
        faces = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(line) - 1) if clear[i] and clear[i + 1]]
        if not faces:
            return
        c.mesh(rows, faces, [{bone: 1.0}] * len(rows), material, group, weight=weight)

    def slash(states, wide=13.0, long=1.03, seed=0, teeth=5, layers=("ghost", "trail", "glare", "flash")):
        """The path as light: four bands over each other, their inner edge torn like the stroke of a dry brush."""
        def paint(bone, put):
            luck, line, far = random.Random(seed), path(states, 160), TIP * K * long
            for n, (material, share) in enumerate(zip(layers, (1.0, 0.76, 0.46, 0.17))):
                cut = [luck.uniform(0.0, 1.0) for _ in range(3)]
                hair = lambda f: f / 0.2 if f < 0.2 else (1 - f) / 0.8  # leans back to where the blade came from
                bristle = lambda t: 0.50 + 0.36 * hair((t * teeth + cut[0]) % 1.0) + 0.14 * hair((t * teeth * 2.3 + cut[1]) % 1.0)
                begin = 0.05 * n
                size = lambda t: wide * K * share * max(0.0, (t - begin) / (1 - begin)) ** 1.15 * bristle(t)
                ribbon(bone, put, line, lambda t: far - size(t), lambda t: far, -4.6 - 0.8 * n, material, f"slash_{n}")
            for k in range(4):
                r, a = far - wide * K * luck.uniform(0.85, 1.45), luck.uniform(0.2, 0.5)
                band = line[int(a * 160):int((a + luck.uniform(0.3, 0.45)) * 160) + 1]
                ribbon(bone, put, band, lambda t: r - 0.8 * math.sin(math.pi * t), lambda t: r, -7.6, layers[1 + k % 2], "slash_line", weight=1.7)
        return paint

    def wisps(states, count=6, wide=10.0, thick=1.6, long=1.03, seed=0, materials=("trail", "glare", "ghost")):
        """What is left of it a moment later: strands that come apart."""
        def paint(bone, put):
            luck, line = random.Random(seed), path(states)
            for k in range(count):
                r, a, more = TIP * K * long * (1 + 0.03 * k % 0.05) - wide * K * (k / count) ** 1.3, luck.uniform(0.05, 0.5), luck.uniform(0.28, 0.5)
                band = line[int(a * 48):int(min(1.0, a + more) * 48) + 1]
                fat = thick * K * luck.uniform(0.5, 1.0)
                ribbon(bone, put, band, lambda t: r - fat * math.sin(math.pi * t), lambda t: r, -5.0 - 0.4 * (k % 3), materials[k % len(materials)], f"wisp_{k % 3}", weight=1.6, low=False)
        return paint

    # Points and sizes of the effects are measured like the poses, from the middle of the ground
    def flash(x, z, r, material="flash", points=8, inner=0.26, turn=0.0, seed=0, y=-15.0):
        return lambda bone, put: star(c, bone, put(x * K, z * K, y), r * K, material, f"star_{material}", points=points, inner=inner, turn=turn, seed=seed, weight=2.0)

    def sparks(x, z, near, far, count, arc=(0, 360), material="light", r=0.55, squash=1.0, seed=0, y=-14.0):
        return lambda bone, put: streaks(c, bone, put(x * K, z * K, y), near * K, far * K, material, f"spark_{material}", count, arc=arc, r=r * K, squash=squash, seed=seed, weight=1.9)

    def dust(x, z, near, far, r, count, arc=(20, 160), squash=0.6, seed=0, y=-11.0):
        """Balls that melt together, large ones low in the middle, small ones where it comes apart."""
        def paint(bone, put):
            luck = random.Random(seed)
            for k in range(count * 2):
                a, off = math.radians(luck.uniform(*arc)), luck.random()
                d, size = near + (far - near) * off, r * (1.25 - 0.75 * off) * luck.uniform(0.75, 1.1)
                px, pz = x + d * math.cos(a), z + d * math.sin(a) * squash
                c.ball(bone, put(px * K, max(pz, size * 0.55) * K, y + luck.uniform(-2, 2)), (size * K * 1.25, size * K, size * K * 0.9), "dust", "dust", weight=1.2)
        return paint

    def hoop(x, z, r, wide, material="glare", arc=(0, 360), squash=1.0, y=-13.0):
        return lambda bone, put: wave(c, bone, put(x * K, z * K, y), r * K, wide * K, material, f"hoop_{material}", arc=arc, squash=squash, weight=1.6)

    def rushes(x, z, high, long, count, material, angle=180.0, r=0.6, seed=0, y=6.0):
        """Straight lines of speed, side by side, thick where he is."""
        def paint(bone, put):
            luck = random.Random(seed)
            for k in range(count):
                off, start = high * ((k + luck.uniform(0.2, 0.8)) / count - 0.5), luck.uniform(0.0, 0.35) * long
                (ax, az), (bx, bz) = (rotate(d, off, angle) for d in (start, start + long * luck.uniform(0.55, 1.0)))
                c.spike(bone, put((x + ax) * K, max(1.0, (z + az) * K), y), put((x + bx) * K, max(1.0, (z + bz) * K), y), r * K * luck.uniform(0.7, 1.2), material, f"rush_{material}_{k % 3}", sides=4, weight=1.4)
        return paint

    # ---- standing ----
    guard = dict(hips=H(-0.8, -3.2), torso=-13, chest=-4, head=-1, near=F(-7.4), far=F(6.2), hand_near=H(2.2, -7.2), holds=19, hand_far=H(5.4, -3.6), holds_far=72)

    def quiet(t):
        s, late = 0.5 - 0.5 * math.cos(2 * math.pi * t), 0.5 - 0.5 * math.cos(2 * math.pi * (t - 0.14))
        return stance(c, **{**guard, "hips": H(-0.8, -3.2 - 0.7 * s), "torso": -13 - 2.4 * s, "head": -1 + 2 * late, "hand_near": H(2.2, -7.2 - 0.5 * late), "holds": 19 + 4 * late, "hand_far": H(5.4, -3.6 - 0.4 * late), "holds_far": 72 + 4 * s})

    idle = [quiet(i / 8) for i in range(8)]
    move("idle", idle, [7] * 8, loop=True, wind=(-0.13, 0.02), high=10.0, beat=28.0)

    # ---- running ----
    air = ((-8.0, 0.0, -42), (-10.0, 5.0, -80), (-3.0, 7.6, -62), (6.4, 6.0, -14), (7.4, 0.6, 8))

    def foot(p):
        p %= 1.0
        if p < 0.36:
            a = p / 0.36
            return F(7.0 - 15.0 * a, 0.0, 6 * (1 - a) - 42 * max(0.0, (a - 0.55) / 0.45))
        u = (p - 0.36) / 0.64 * 4
        i = min(int(u), 3)
        a = (1 - math.cos(math.pi * (u - i))) / 2 * 0.5 + (u - i) * 0.5
        return F(*(q + (r - q) * a for q, r in zip(air[i], air[i + 1])))

    sprint = []
    for i in range(8):
        t = i / 8
        up, swing = math.cos(4 * math.pi * (t - 0.43)), math.cos(2 * math.pi * (t - 0.05))
        sprint.append(stance(c, hips=H(1.6, -1.6 + 1.0 * up), torso=-27 - 2 * up, chest=-7, head=-8, near=foot(t), far=foot(t + 0.5), hand_near=H(-6.4 - 1.6 * swing, -5.6 + 0.8 * abs(swing)), holds=197 - 5 * swing,
                             hand_far=H(5.0 + 3.0 * swing, -3.6 + 3.2 * swing), holds_far=60 + 30 * swing))
    steps = {}
    for first, seed in ((0, 1), (4, 5)):
        steps[first] = [dust(4.5, 0.6, 0.5, 3.0, 1.3, 5, seed=seed), sparks(5, 0.6, 2.0, 6.5, 4, arc=(110, 170), material="dust", r=0.4, seed=seed)]
        steps[first + 1] = [dust(-2.5, 1.0, 1.0, 5.5, 1.7, 6, arc=(60, 175), seed=seed + 1)]
        steps[first + 2] = [dust(-10, 1.6, 2.0, 7.0, 1.25, 6, arc=(60, 175), seed=seed + 2)]
        steps[first + 3] = [dust(-18, 2.4, 3.0, 7.5, 0.7, 5, arc=(60, 175), seed=seed + 3)]
    move("run", sprint, [4] * 8, fx=steps, loop=True, wind=(-0.55, 0.07), gaze=range(8), high=6.0, beat=16.0)

    # ---- in the air ----
    crouch = stance(c, hips=H(-0.4, -5.0), torso=-24, chest=-6, head=-2, near=F(-4.6), far=F(3.6), hand_near=H(-1.6, -8.0), holds=186, hand_far=H(3.4, -7.0), holds_far=20)
    deep = stance(c, hips=H(-0.8, -7.4), torso=-38, chest=-8, head=2, near=F(-4.6, 0, -14), far=F(3.6), hand_near=H(-5.6, -5.6), holds=176, hand_far=H(-0.6, -8.4), holds_far=-20)
    launch = stance(c, hips=H(1.6, 2.4), torso=-10, chest=2, head=14, near=F(-2.6, 0.6, -62), far=F(4.4, 8.0, -24), hand_near=H(-4.6, -8.0), holds=214, hand_far=H(4.6, 8.6), holds_far=80)
    rise = [stance(c, hips=H(0.6, 3.0), torso=-6 + 2 * i, chest=3, head=8 - 3 * i, near=F(-4.4 + 0.6 * i, 3.6 + 2.2 * i, -72 + 6 * i), far=F(4.0, 8.6 + 0.6 * i, -20), hand_near=H(-5.4 + 0.6 * i, -6.6 + 1.6 * i), holds=208 - 9 * i, hand_far=H(5.0 + 0.8 * i, 7.0 - 2.6 * i), holds_far=84) for i in range(2)]
    top = stance(c, hips=H(0, 3.0), torso=-10, chest=0, head=-2, near=F(-2.6, 8.0, -52), far=F(4.6, 9.6, -12), hand_near=H(-5.8, -1.8), holds=178, hand_far=H(6.6, 1.0), holds_far=88)
    move("jump", [crouch, deep, launch, *rise, top], [3, 6, 2, 4, 4, 6], travel=((0, 0), (0, 0), (1, 8), (3, 21), (5, 33), (7, 44)), start=idle[0], wind=(-0.16, 0.0), gaze=(2, 3), fx={
        2: [dust(-1, 0.8, 2.0, 9.0, 1.9, 9, arc=(0, 180), squash=0.35, seed=1), hoop(-1, 0.8, 9.0, 1.4, "dust", arc=(180, 360), squash=0.16)],
        3: [dust(-1, 0.4, 7.0, 13.0, 1.3, 8, arc=(0, 180), squash=0.22, seed=2)],
        4: [dust(-1, 0.2, 11.0, 16.0, 0.7, 7, arc=(0, 180), squash=0.2, seed=3)]})

    def falling(t):
        s, late = math.sin(2 * math.pi * t), math.sin(2 * math.pi * t - 1.2)
        return stance(c, hips=H(0, 2.4 + 0.25 * s), torso=-5 + 1.5 * s, chest=2, head=-14, near=F(-4.2, 4.6 + 0.5 * late, -58 + 4 * s), far=F(2.6, 1.8 + 0.4 * s, -34 + 4 * late), hand_near=H(-4.6, 5.0 + 0.6 * s), holds=152 + 3 * late, hand_far=H(6.0, 4.4 - 0.6 * s), holds_far=64 + 5 * late)

    move("fall", [falling(i / 4) for i in range(4)], [4] * 4, loop=True, wind=(-0.06, 0.34), high=13.0, beat=16.0, gaze=range(4))

    # ---- rolling ----
    def curled(x, z, turn, holds, tight=1.0, hand=(4.0, -4.6), bent=(-34, -24, -40), low=False):
        """Head over heels: everything turns with the hips, only the blade points where it is told to. (x, z) is the middle of the body."""
        dx, dz = rotate(2.4 * K if low else 1.4 * K, 3.4 * K if low else 4.4 * K, turn)
        pose = {"root": (x * K - dx, z * K - dz), "hips": turn, **{bone: a * tight for bone, a in zip(("torso", "chest", "head"), bent)}}
        for l, off in (("near", 0), ("far", 14)):
            pose[f"thigh_{l}"], pose[f"shin_{l}"], pose[f"foot_{l}"] = (104 + off) * tight, (-128 + off * 0.4) * tight, -20 * tight
        lean = turn + (bent[0] + bent[1]) * tight
        for l, (hx, hz) in (("near", hand), ("far", (4.6, -5.4))):
            sx, sz = c.points(pose)[f"arm_{l}"][0]
            ox, oz = rotate(hx * K, hz * K, lean)
            c.reach(pose, f"arm_{l}", f"forearm_{l}", (sx + ox, sz + oz), -1)
        c.aim(pose, "hand_near", holds)
        c.aim(pose, "hand_far", holds)
        if low:  # as near to the ground as head and heels allow
            at, angle = c.points(pose), c.angles(pose)["head"]
            ear = at["head"][0][1] + rotate(-4.6 * K, 10.6 * K, angle)[1]
            least = min(ear + 0.4 * K, *(end[1] - 1.7 * K for bone in ("hips", "torso", "head", *(f"{part}_{l}" for part in ("thigh", "shin", "foot") for l, _ in SIDES)) for end in at[bone]))
            pose["root"] = (pose["root"][0], pose["root"][1] - least)
        return pose

    dip = stance(c, hips=H(3.0, -6.4), torso=-48, chest=-12, head=-34, near=F(-6.6, 0, -34), far=F(5.4), hand_near=H(-4.6, -4.8), holds=184, hand_far=H(6.4, -5.4), holds_far=-10)
    ball = dict(bent=(-60, -42, -36), hand=(5.4, -3.0), low=True)
    over = [curled(3.4, 9, -34, 188, 0.62, **ball), curled(3.0, 8, -96, 186, **ball), curled(2.0, 8, -186, 180, **ball), curled(1.0, 8, -270, 174, **ball)]
    out = stance(c, hips=H(-1.0, -7.6), torso=-34, chest=-10, head=-6, near=F(-5.4, 0, -28), far=F(5.6), hand_near=H(-5.6, -3.2), holds=172, hand_far=H(4.4, -6.6), holds_far=10)
    skid = stance(c, hips=H(-1.6, -5.6), torso=-24, chest=-6, head=-4, near=F(-6.6), far=F(6.4, 0, 8), hand_near=H(-3.4, -4.6), holds=146, hand_far=H(5.4, -4.4), holds_far=50)

    def images(*places):
        """Himself, a moment ago: the back of the ball, each time thinner."""
        def paint(bone, put):
            for n, (x, size) in enumerate(places):
                for k, (r, w, material) in enumerate(((8.0, 0.9, "trail"), (7.0, 3.4, "ghost"))):
                    wave(c, bone, put(x * K, 8.0 * K, 9 + 2 * n), r * size * K, w * size * K, material, f"image_{n}_{k}", arc=(92 + 6 * k, 268 - 6 * k), weight=1.4)
        return paint

    def whirl(x, z, r, turn):
        """Two arcs around him that say which way he turns."""
        def paint(bone, put):
            for k in range(2):
                a = turn + 180 * k
                for n, (material, wide, less) in enumerate((("trail", 2.4, 0), ("glare", 1.1, 25))):
                    wave(c, bone, put(x * K, z * K, 8 - n), (r - 0.2 * n) * K, wide * K, material, f"whirl_{n}", arc=(a + less, a + 130), weight=1.5)
        return paint

    hang = {name: c.chains[name]["limits"] for name in ("scarf", "tail", "skirt")}
    for name in hang:  # upside down the cloth may go where it wants, only not the coat
        c.chains[name]["limits"] = (-25, 25) if name == "skirt" else None
    move("roll", [dip, *over, out, skid, between(skid, idle[0], 0.66, 40)], [3, 2, 3, 3, 3, 3, 4, 4], start=idle[0], wind=(-0.26, 0.03), gaze=(0, 5, 6),
         travel=((2, 0), (8, 0), (17, 0), (26, 0), (34, 0), (41, 0), (46, 0), (49, 0)), fx={
        1: [dust(-6, 0.8, 1.0, 6.0, 1.7, 6, arc=(60, 180), seed=1), rushes(-2, 10, 11, 20, 5, "ghost", seed=1), rushes(-2, 10, 8, 14, 2, "trail", r=0.45, seed=2, y=4)],
        2: [whirl(3, 8.4, 10.4, 40), images((-4, 0.95), (-11, 0.75)), rushes(-4, 8, 14, 32, 5, "ghost", r=0.55, seed=3), rushes(-6, 8, 9, 20, 2, "glare", r=0.4, seed=14, y=3), dust(-15, 0.8, 1.0, 5.0, 1.2, 5, arc=(60, 180), seed=2)],
        3: [whirl(2, 8.4, 10.6, -50), images((-5, 1.0), (-13, 0.85), (-20, 0.65)), rushes(-5, 8, 14, 38, 5, "ghost", r=0.55, seed=5), rushes(-8, 8, 9, 24, 2, "glare", r=0.4, seed=16, y=3)],
        4: [whirl(1, 8.4, 10.4, -140), images((-6, 0.85), (-13, 0.6)), rushes(-6, 8, 13, 32, 4, "ghost", r=0.5, seed=7)],
        5: [rushes(-10, 7.4, 11, 24, 5, "ghost", r=0.45, seed=9), dust(6, 0.6, 1.0, 4.0, 1.5, 6, arc=(10, 170), seed=3)],
        6: [dust(7, 0.8, 1.5, 6.5, 1.7, 7, arc=(20, 160), seed=4), rushes(-22, 7, 9, 13, 3, "ghost", r=0.35, seed=10)],
        7: [dust(8, 1.4, 3.0, 7.5, 0.9, 6, arc=(20, 160), seed=5)]})

    c.chains["skirt"]["limits"] = hang["skirt"]
    for name in ("scarf", "tail"):  # with this much ducking and turning it would stand up like a crest
        c.chains[name].update(limits=(-36, 74), gravity=(0, -0.13))

    # ---- three cuts ----
    w1 = stance(c, hips=H(-1.6, -3.6), torso=2, chest=4, head=-2, near=F(-6.6), far=F(4.4), hand_near=H(-1.0, 4.8), holds=122, hand_far=H(6.4, -1.6), holds_far=66)
    w2 = stance(c, hips=H(-3.2, -4.0), torso=15, chest=8, head=0, near=F(-6.8), far=F(3.2, 1.8, 16), hand_near=H(-4.6, 5.0), holds=166, hand_far=H(7.4, 0.2), holds_far=50)
    a1 = stance(c, hips=H(3.6, -3.8), torso=-19, chest=-8, head=-4, near=F(-7.8, 0, -26), far=F(10.6), hand_near=H(9.4, 0.6), holds=8, hand_far=H(-4.6, -3.4), holds_far=214)
    a2 = stance(c, hips=H(4.8, -5.0), torso=-29, chest=-10, head=-6, near=F(-8.2, 0, -32), far=F(11.2), hand_near=H(8.0, -4.4), holds=-17, hand_far=H(-6.4, -1.0), holds_far=196)
    a3 = stance(c, hips=H(4.4, -5.0), torso=-27, chest=-9, head=-6, near=F(-7.6, 0, -26), far=F(11.0), hand_near=H(6.4, -6.0), holds=-14, hand_far=H(-6.0, -2.0), holds_far=200)
    b1 = stance(c, hips=H(1.6, -5.6), torso=-30, chest=-14, head=-4, near=F(-4.4, 2.0, -34), far=F(9.4), hand_near=H(-6.0, -4.4), holds=191, hand_far=H(6.6, -3.4), holds_far=40)
    b2 = stance(c, hips=H(3.4, -3.2), torso=-6, chest=2, head=0, near=F(9.4), far=F(-5.4, 0, -24), hand_near=H(9.6, 1.6), holds=30, hand_far=H(-3.6, -6.0), holds_far=220)
    b3 = stance(c, hips=H(3.0, -0.4), torso=11, chest=8, head=8, near=F(8.0), far=F(-3.8, 0, -44), hand_near=H(2.6, 9.6), holds=112, hand_far=H(-5.6, -4.8), holds_far=226)
    b4 = stance(c, hips=H(2.0, -1.0), torso=12, chest=8, head=4, near=F(7.4), far=F(-4.4, 0, -24), hand_near=H(-1.4, 9.0), holds=140, hand_far=H(-4.0, -6.0), holds_far=230)
    c1 = stance(c, hips=H(1.0, -7.0), torso=-14, chest=-6, head=6, near=F(5.6), far=F(-5.0, 0, -14), hand_near=H(-5.6, 3.4), holds=168, hand_far=H(6.0, -2.0), holds_far=40)
    c2 = stance(c, hips=H(3.0, 4.6), turn=-16, torso=-22, chest=-4, head=-4, near=F(1.6, 9.6, -40), far=F(-3.6, 1.0, -70), hand_near=H(-3.0, 8.6), holds=138, hand_far=H(6.4, 3.0), holds_far=60)
    c3 = curled(4.0, 28.0, -128, 14, 0.72, hand=(7.0, 1.0))
    c4 = curled(5.0, 25.0, -246, -146, 0.72, hand=(7.0, 1.0))
    c5 = stance(c, hips=H(5.2, -6.6), torso=-32, chest=-12, head=-2, near=F(-8.4, 0, -36), far=F(12.0), hand_near=H(9.0, -2.4), holds=-15, hand_far=H(-6.6, 1.6), holds_far=170)
    c6 = stance(c, hips=H(5.6, -7.4), torso=-36, chest=-13, head=-2, near=F(-8.8, 0, -38), far=F(12.2), hand_near=H(8.8, -3.0), holds=-12, hand_far=H(-7.0, 2.6), holds_far=160)
    c7 = stance(c, hips=H(5.0, -7.0), torso=-34, chest=-12, head=-2, near=F(-8.4, 0, -34), far=F(12.0), hand_near=H(8.0, -3.8), holds=-11, hand_far=H(-6.8, 1.0), holds_far=170)
    c8 = stance(c, hips=H(1.6, -4.0), torso=-18, chest=-5, head=-4, near=F(-7.0, 0, -10), far=F(8.0, 1.2, 10), hand_near=H(4.2, -6.8), holds=2, hand_far=H(3.6, -5.6), holds_far=48)
    combo = [w1, w2, a1, a2, a3, b1, b2, b3, b4, c1, c2, c3, c4, c5, c6, c7, c8, mix(c8, idle[0], 0.6)]
    one = [(w2, 166), (w1, 100), (a1, 8)]
    two = [(b1, 191), ((4 * K, 14 * K), 275), (b2, 390)]
    wheel = [(c4, 20), (c3, -60), (c4, -146), (c4, -230), (c5, -375)]
    (ax, az), (bx, bz), (dx, dz), (ex, _) = point_of(a1), point_of(a2), point_of(b2, True), point_of(c5)
    gx, gz = point_of(w2)
    hx, hz = point_of(c1)
    move("combo", combo, [3, 7, 2, 3, 4, 3, 2, 3, 4, 6, 2, 2, 2, 3, 5, 5, 5, 5], start=idle[0], back=(6, 7, 8), gaze=(1, 2, 5, 6, 9, 10, 13, 14), wind=(-0.22, 0.0),
         travel=((-1, 0), (-2, 0), (4, 0), (6, 0), (7, 0), (9, 0), (14, 0), (17, 0), (18, 0), (19, 0), (23, 0), (28, 0), (33, 0), (39, 0), (45, 0), (51, 0), (56, 0), (60, 0)), fx={
        1: [flash(gx, gz, 3.6, "light", points=4, inner=0.16)],
        2: [slash(one, seed=1), flash(ax, az, 6.5, points=9, seed=1), sparks(ax, az, 5, 13, 10, arc=(-100, 80), seed=1)],
        3: [wisps([(w1, 110), (a1, 30), (a2, -17)], seed=2), sparks(bx, bz, 9, 18, 11, arc=(-24, 100), r=0.4, seed=2), flash(bx, bz, 4, "glare", points=6, seed=2)],
        4: [wisps([(w1, 80), (a1, 20), (a2, -17)], count=3, thick=0.8, seed=3), sparks(bx + 2, bz, 14, 21, 6, arc=(-20, 70), r=0.3, material="trail", seed=3)],
        6: [slash(two, wide=14, seed=4), sparks(8, 1, 5, 15, 9, arc=(8, 60), r=0.45, seed=4), flash(dx, dz, 6.5, points=9, turn=12, seed=4), sparks(dx, dz, 5, 13, 9, arc=(-20, 160), seed=5)],
        7: [slash([(b2, 380), (b2, 410), (b3, 472)], wide=9, seed=5, layers=("trail", "glare", "flash", "flash")), wisps([(b1, 230), ((4 * K, 14 * K), 290), (b2, 390)], count=5, seed=5), sparks(dx, dz + 2, 11, 19, 9, arc=(0, 130), r=0.4, seed=6)],
        8: [wisps([(b2, 330), (b2, 400), (b3, 472)], count=4, thick=0.9, seed=6), sparks(dx + 1, dz + 6, 15, 21, 5, arc=(20, 120), r=0.3, material="trail", seed=7)],
        9: [dust(1, 0.6, 3, 8, 1.2, 6, arc=(0, 180), squash=0.3, seed=1), flash(hx, hz, 3.6, "light", points=4, inner=0.16, turn=10)],
        10: [dust(-2, 0.8, 2, 9, 1.8, 8, arc=(0, 180), squash=0.35, seed=2)],
        11: [slash([(c2, 172), (c2, 90), (c3, 14)], wide=15, seed=8), dust(-2, 0.4, 8, 13, 1.1, 6, arc=(0, 180), squash=0.2, seed=3)],
        12: [slash([(c3, 100), (c3, 14), (c4, -60), (c4, -146)], wide=16, seed=9)],
        13: [slash(wheel, wide=19, long=1.12, seed=10, teeth=9), flash(ex, 6, 12, points=11, inner=0.22, seed=10), sparks(ex, 5, 9, 25, 16, arc=(-6, 176), r=0.7, seed=10), hoop(ex - 3, 0.8, 14, 2.0, "glare", arc=(180, 360), squash=0.14)],
        14: [wisps(wheel, count=11, wide=17, thick=2.4, long=1.12, seed=11), flash(ex, 4, 7, "light", points=7, turn=14, seed=11), sparks(ex, 4, 17, 31, 15, arc=(4, 172), r=0.5, seed=12), hoop(ex - 3, 0.8, 22, 1.5, "trail", arc=(180, 360), squash=0.12), dust(ex - 3, 0.8, 5, 14, 2.0, 9, arc=(0, 180), squash=0.35, seed=4)],
        15: [wisps(wheel, count=8, wide=15, thick=1.1, long=1.15, seed=12, materials=("ghost", "trail")), sparks(ex, 6, 24, 34, 8, arc=(12, 165), r=0.35, material="trail", seed=13), dust(ex - 3, 0.8, 10, 19, 1.5, 9, arc=(0, 180), squash=0.3, seed=5)],
        16: [dust(ex - 3, 1.4, 14, 22, 0.8, 7, arc=(5, 175), squash=0.3, seed=6)]})

    for name in ("scarf", "tail"):
        c.chains[name].update(limits=hang[name], gravity=(0, -0.10))

    # ---- out of the air, point first ----
    p0 = stance(c, hips=H(-0.6, 7.0), torso=8, chest=6, head=2, near=F(-4.4, 11.0, -50), far=F(3.6, 13.0, -20), hand_near=H(1.0, 8.6), holds=62, hand_far=H(3.6, 6.4), holds_far=100)
    p1 = stance(c, hips=H(-1.4, 9.6), torso=-4, chest=2, head=-20, near=F(-5.0, 15.0, -60), far=F(3.4, 16.6, -26), hand_near=H(5.4, 6.4), holds=-84, hand_far=H(3.4, 7.6), holds_far=-60, elbow_far=1)
    p2 = stance(c, hips=H(-3.2, 9.4), torso=-22, chest=-4, head=-34, near=F(-9.6, 15.4, -84), far=F(-3.4, 14.6, -62), hand_near=H(7.6, -0.6), holds=-86, hand_far=H(6.0, 1.6), holds_far=-60)
    p3 = stance(c, hips=H(-3.6, 8.6), torso=-26, chest=-4, head=-36, near=F(-10.8, 16.0, -88), far=F(-5.0, 15.6, -70), hand_near=H(7.8, -0.8), holds=-87, hand_far=H(6.2, 1.4), holds_far=-62)
    p4 = {**stance(c, hips=H(-2.4, -7.4), torso=-30, chest=-8, head=-20, near=F(-8.0, 0, -38), far=F(4.4), hand_near=H(8.0, 1.4), holds=-84, hand_far=H(-6.4, 3.4), holds_far=150), "short": 0.62}
    p5 = {**stance(c, hips=H(-2.8, -8.2), torso=-36, chest=-9, head=-18, near=F(-8.2, 0, -40), far=F(4.4), hand_near=H(8.4, 1.6), holds=-84, hand_far=H(-6.8, 2.0), holds_far=160), "short": 0.57}
    p6 = {**stance(c, hips=H(-2.4, -7.4), torso=-31, chest=-8, head=-10, near=F(-8.0, 0, -34), far=F(4.4), hand_near=H(8.0, 1.0), holds=-83, hand_far=H(-5.6, -1.0), holds_far=180), "short": 0.60}
    p7 = stance(c, hips=H(-1.2, -4.2), torso=-14, chest=-2, head=-4, near=F(-6.8), far=F(5.0), hand_near=H(5.0, -3.6), holds=-2, hand_far=H(1.0, -7.0), holds_far=130)
    def comet(x, high, wide, seed=0):
        """The air that he drags down with him, behind him, all of it out of the point of the blade."""
        def paint(bone, put):
            luck = random.Random(seed)
            for n, (material, share, count) in enumerate((("ghost", 1.0, 9), ("trail", 0.8, 8), ("glare", 0.54, 5))):
                for k in range(count):
                    off = 2 * (k + luck.uniform(0.3, 0.7)) / count - 1
                    top, y = high * share * (1.05 - 0.45 * abs(off)) * luck.uniform(0.8, 1.0), 16.0 - 2.0 * n
                    c.tuft(bone, put((x + off * wide * share * 0.25) * K, (2.4 + 3 * abs(off)) * K, y), put((x - 1.5 + off * wide * share) * K, top * K, y), (2.0 - 0.35 * n) * K, material, f"comet_{n}", curve=0.13 * off, weight=1.1)
            for side in (-1, 1):
                c.tuft(bone, put(x * K, 0.8 * K, -10), put((x + side * wide * 0.42 - 2) * K, high * 0.42 * K, -10), 0.7 * K, "flash", "comet_lip", curve=0.22 * side, weight=1.8)
        return paint

    (x1, z1), (x, _) = point_of(p1), point_of(p3)
    move("plunge", [p0, p1, p2, p3, p4, p5, p6, p7], [4, 7, 3, 2, 3, 5, 6, 6], start=top, gaze=(1, 2, 3, 4), wind=(-0.10, 0.0), high=5.0,
         travel=((0, 56), (0, 60), (0, 42), (0, 20), (0, 0), (0, 0), (0, 0), (0, 0)), fx={
        0: [slash([(p0, 130), (p0, 62)], wide=5, seed=1, layers=("trail", "glare", "flash", "flash"))],
        1: [slash([(p0, 62), (p1, -10), (p1, -84)], wide=8, seed=2, layers=("trail", "glare", "flash", "flash")), flash(x1, z1, 4.5, "light", points=4, inner=0.16)],
        2: [comet(x, 48, 11, seed=1)],
        3: [comet(x, 62, 14, seed=2), hoop(x, 4.0, 8, 2.4, "flash", arc=(205, 335), squash=0.7)],
        4: [flash(x, 2, 14, points=12, inner=0.24, seed=3, y=-17), sparks(x, 2, 10, 25, 17, arc=(4, 176), r=0.7, seed=3), rushes(x, 0, 9, 48, 6, "glare", angle=90, r=1.1, seed=7, y=5), hoop(x, 0.8, 15, 2.4, "flash", arc=(180, 360), squash=0.16, y=-16)],
        5: [flash(x, 1.6, 8, "light", points=8, inner=0.3, turn=12, seed=4), sparks(x, 2, 18, 32, 16, arc=(6, 174), r=0.5, seed=4), hoop(x, 0.8, 26, 2.4, "glare", arc=(180, 360), squash=0.13, y=-16), dust(x, 0.8, 6, 18, 2.1, 12, arc=(0, 180), squash=0.34, seed=2)],
        6: [sparks(x, 4, 25, 34, 9, arc=(12, 168), r=0.35, material="trail", seed=5), hoop(x, 0.8, 34, 1.8, "trail", arc=(180, 360), squash=0.10, y=-16), dust(x, 0.8, 14, 26, 1.5, 12, arc=(0, 180), squash=0.26, seed=3)],
        7: [dust(x, 1.2, 20, 30, 0.8, 10, arc=(3, 177), squash=0.24, seed=4)]})

    # ---- the dagger stops it ----
    q0 = stance(c, hips=H(-0.8, -3.4), torso=-12, chest=-4, head=-4, near=F(-6.4), far=F(5.0), hand_near=H(0.4, -7.6), holds=10, hand_far=H(3.4, -5.6), holds_far=36)
    q1 = stance(c, hips=H(-1.0, -2.6), torso=4, chest=4, head=-2, near=F(-7.2), far=F(5.6), hand_near=H(-5.4, -4.6), holds=196, hand_far=H(9.2, 3.8), holds_far=98)
    q2 = stance(c, hips=H(-2.4, -3.2), torso=9, chest=5, head=-2, near=F(-7.8), far=F(4.6), hand_near=H(-6.6, -2.2), holds=184, hand_far=H(8.0, 5.4), holds_far=112)
    q3 = stance(c, hips=H(-2.8, -3.6), torso=8, chest=5, head=-2, near=F(-7.8), far=F(4.4), hand_near=H(-6.4, 1.0), holds=172, hand_far=H(7.2, 5.0), holds_far=108)
    q4 = stance(c, hips=H(-2.4, -3.8), torso=4, chest=3, head=-2, near=F(-7.6), far=F(4.6), hand_near=H(-6.0, 1.6), holds=168, hand_far=H(6.8, 3.0), holds_far=96)
    (hx, hz), angle = c.points(q1)["hand_far"][0], c.angles(q1)["hand_far"]
    dx, dz = rotate(9.5, -1.5, angle)
    x, z = hx / K + dx + (4.4 * 0.45 - DEEP) * SKEW, hz / K + dz  # half way up the dagger, which is on the far side
    move("parry", [q0, q1, q2, q3, q4, between(q4, idle[0], 0.55, 92), between(q4, idle[0], 0.85, 30)], [4, 4, 4, 5, 6, 4, 4], start=idle[0], gaze=(1, 2, 3, 4), wind=(-0.12, 0.015), fx={
        0: [flash(12, 23, 3.0, "light", points=4, inner=0.16)],
        1: [flash(x, z, 19, "glare", points=8, inner=0.16, turn=22, seed=1, y=-16), flash(x, z, 15, points=8, inner=0.24, seed=2, y=-18), sparks(x, z, 13, 27, 14, r=0.6, seed=1)],
        2: [flash(x, z, 9, points=6, inner=0.26, turn=15, seed=3, y=-18), hoop(x, z, 17, 2.6, "glare", arc=(-80, 100)), hoop(x, z, 17, 1.4, "trail", arc=(110, 270)), sparks(x, z, 19, 31, 13, r=0.45, seed=2)],
        3: [flash(x, z, 4.5, "light", points=4, inner=0.2, turn=45, seed=4), hoop(x, z, 24, 1.3, "trail", arc=(-70, 85)), sparks(x, z - 3, 23, 32, 9, arc=(-120, 120), r=0.35, material="trail", seed=3)],
        4: [sparks(x, z - 7, 24, 30, 5, arc=(-100, 60), r=0.3, material="trail", seed=4)]})

    # ---- hit ----
    h0 = stance(c, hips=H(-2.6, -2.2), torso=24, chest=12, head=34, near=F(-7.4), far=F(4.0, 1.2, 20), hand_near=H(7.4, 1.0), holds=52, hand_far=H(8.0, 3.0), holds_far=-10)
    h1 = stance(c, hips=H(-4.4, -3.4), torso=28, chest=14, head=26, near=F(-8.6, 0, -8), far=F(2.6, 2.4, 26), hand_near=H(6.4, -2.6), holds=34, hand_far=H(7.4, -1.0), holds_far=-30)
    h2 = stance(c, hips=H(-3.6, -5.4), torso=-10, chest=-6, head=-14, near=F(-8.4), far=F(3.6), hand_near=H(3.6, -7.2), holds=6, hand_far=H(4.4, -6.2), holds_far=20)
    move("hurt", [h0, h1, h2, mix(h2, idle[0], 0.6)], [4, 6, 6, 5], start=idle[0], travel=((-2, 0), (-5, 0), (-6, 0), (-6, 0)), wind=(-0.12, 0.01), fx={
        0: [flash(5, 23, 9.5, points=9, inner=0.24, seed=1), sparks(5, 23, 8, 20, 11, arc=(50, 235), material="scarf", r=0.7, seed=1)],
        1: [sparks(3, 23, 16, 25, 9, arc=(65, 225), material="scarf", r=0.5, seed=2), flash(5, 23, 4, "light", points=5, turn=20, seed=2)],
        2: [dust(-8, 0.6, 1, 6, 1.3, 6, arc=(20, 180), squash=0.4, seed=1)]})
    return c


if __name__ == "__main__":
    run(duelist)
