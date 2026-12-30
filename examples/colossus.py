"""A mountain that got up: boulders held together by light, moss on its shoulders, crystals on its back, and a blow that breaks the ground.

blender -b -P examples/colossus.py -- build/colossus
"""
import math
import pathlib
import random
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/blender-sprites/scripts"))

from creature import Creature, rotate, run  # noqa: E402
from effects import bolt, puffs, show, stages, star, streaks, wave  # noqa: E402
from poses import SIDES, blow, humanoid, mix, stance, walk  # noqa: E402

RAMPS = {
    "stone": ["#17162a", "#2c2d47", "#4a4e6b", "#72788f", "#a3a8b3", "#dcdcd3"],
    "slab": ["#100f20", "#1f1f36", "#353752", "#535873", "#7d8397", "#b0b5bd"],
    "moss": ["#0f2430", "#1b4038", "#2f6a3d", "#5c9a40", "#a0c94c", "#e4ef86"],
    "crystal": ["#1c3a8c", "#2467cf", "#35a4f2", "#74dcff", "#c8f8ff", "#ffffff"],
    "core": ["#2fa8ff", "#7fe6ff", "#d6fbff", "#ffffff"],
    "light": ["#2467cf", "#58c4ff", "#c8f8ff", "#ffffff"],
    "gold": ["#33191f", "#6b3a26", "#ab6c2e", "#dfa744", "#ffdf85", "#fffbd8"],
    "dust": ["#3a3c58", "#5d617c", "#8b90a3", "#c3c6c9"],
}
K = 3.7


def colossus():
    c = Creature("colossus", (300, 210), RAMPS, ground=8, center_x=22)
    c.glowing = ("core", "light")
    c.wear = 0.24
    c.textures = {"stone": ("cracks", 9.0, 0.55), "slab": ("cracks", 7.0, 0.45), "moss": ("hammered", 2.2, 0.35)}
    c.ankle, c.sole = 2.6 * K, (-2.6 * K, 4.4 * K)
    bones, v = humanoid(K, shoulder=8.0, hip=3.6)
    for l, s in SIDES:  # arms that reach the ground
        y = s * 8.0
        bones[f"arm_{l}"] = ("chest", v(1.6, y, 25.5), v(-0.6, y * 1.05, 17.0))
        bones[f"forearm_{l}"] = (f"arm_{l}", v(-0.6, y * 1.05, 17.0), v(2.2, y, 8.0))
        bones[f"hand_{l}"] = (f"forearm_{l}", v(2.2, y, 8.0), v(3.0, y, 3.5))
    for n in ("a", "b", "c"):
        bones[f"burst_{n}"] = ("hips", v(17, 0, 0), v(17, 0, 8))
    bones["ring"] = ("hips", v(17, 0, 0), v(17, 0, 4))
    motes, gather = stages(bones, "motes", "chest", v(-3, -4, 30), 4), stages(bones, "gather", "hand_near", v(3, -8, 4), 3)
    shock, march, haze = stages(bones, "shock", "hips", v(17, 0, 0), 4), stages(bones, "march", "hips", v(17, 0, 0), 4), stages(bones, "haze", "hips", v(17, 0, 0), 3)
    sparks = stages(bones, "sparks", "chest", v(-3, -4, 30), 3)
    c.skeleton(bones)
    c.hidden = ("ring", "burst_a", "burst_b", "burst_c", *motes, *gather, *shock, *march, *haze, *sparks)
    luck = random.Random(7)

    def rock(bone, at, radii, material="stone", group=None, tilt=0.0, sides=7, rows=5, **more):
        c.plated(bone, v(*at), tuple(r * K for r in radii), material, group or f"rock_{len(c.pieces)}", tilt=tilt + luck.uniform(-6, 6), sides=sides, rows=rows, yaw=luck.uniform(0, 50), **more)

    def ball(bone, at, radii, *rest, **more):
        c.ball(bone, v(*at), tuple(r * K for r in radii), *rest, **more)

    def crystal(bone, a, b, r, group):
        """A prism with a point: narrow at the foot, widest near its end."""
        base, tip = v(*a), v(*b)
        at = lambda t: tuple(p + (q - p) * t for p, q in zip(base, tip))
        c.sweep(bone, [base, at(0.62), at(0.78), tip], [r * K * 0.72, r * K, r * K * 0.86, 0.1], "crystal", group, sides=6, smooth=False, weight=1.5)

    def moss(bone, at, wide, group, drops=5):
        x, y, z = at
        for k in range(7):
            a = 2 * math.pi * k / 7
            ball(bone, (x + wide * 0.62 * math.cos(a), y + wide * 0.55 * math.sin(a), z - 0.22 * abs(math.cos(a)) * wide * 0.4), (wide * 0.46, wide * 0.44, 0.75), "moss", f"{group}{k % 2}", weight=1.2)
        ball(bone, (x, y, z + 0.25), (wide * 0.75, wide * 0.7, 0.8), "moss", f"{group}0", weight=1.2)
        for k in range(drops):  # what hangs over the edge
            px = x - wide * 0.85 + 1.7 * wide * k / max(drops - 1, 1)
            py = y - wide * 0.85 * math.sqrt(max(0.1, 1 - ((px - x) / wide) ** 2))
            c.tuft(bone, v(px, py, z + 0.1), v(px + luck.uniform(-0.3, 0.3), py - 0.3, z - luck.uniform(1.6, 3.8)), 0.62 * K, "moss", f"{group}_drop{k % 2}", curve=0.1, weight=1.35)

    # ---- hips and legs ----
    rock("hips", (0, 0, 15.6), (4.2, 5.0, 2.9), "slab", "pelvis", weight=1.1)
    rock("hips", (2.6, -2.2, 14.6), (2.2, 2.0, 2.4), "stone", "apron", tilt=10, weight=1.3)
    for l, s in SIDES:
        y = s * 3.8
        rock(f"thigh_{l}", (0.5, y, 12.4), (2.9, 2.7, 3.7), "stone", f"thigh_{l}", tilt=-8, weight=1.15)
        ball(f"shin_{l}", (0.9, y, 8.8), (1.5, 1.5, 1.3), "core", f"knee_{l}", weight=1.1)
        rock(f"shin_{l}", (1.7, y - 0.4, 9.0), (1.8, 2.2, 1.9), "slab", f"kneecap_{l}", weight=1.35)
        rock(f"shin_{l}", (0.2, y, 5.6), (3.2, 3.2, 3.3), "stone", f"shin_{l}", sides=8, weight=1.15)
        c.ring(f"shin_{l}", v(0.2, y, 4.0), 3.25 * K, 0.42 * K, "gold", f"anklet_{l}", sides=16, weight=1.8)
        rock(f"foot_{l}", (0.6, y, 1.7), (3.7, 3.5, 1.9), "slab", f"foot_{l}", tilt=0, weight=1.15)
        for k in range(3):
            rock(f"foot_{l}", (3.7, y - 2.1 + 2.1 * k, 1.1), (1.4, 1.2, 1.25), "stone", f"toe_{k}_{l}", weight=1.3)
    # ---- trunk: slabs around a light ----
    ball("torso", (0.4, 0, 19.0), (2.5, 2.6, 2.6), "core", "heart_low", weight=0.9)
    for dx, dy, dz, r in ((-2.4, -2.2, 19.4, 2.4), (1.4, -3.3, 18.2, 1.9), (3.2, -0.4, 19.0, 2.1), (-1.0, 3.0, 19.0, 2.6)):
        rock("torso", (dx, dy, dz), (r, r * 0.9, r * 0.85), "slab", weight=1.2)
    ball("chest", (3.6, -2.6, 24.0), (2.6, 2.6, 2.6), "core", "heart", weight=1.3)
    rock("chest", (-1.2, 0, 25.4), (6.8, 6.6, 5.2), "stone", "trunk", tilt=14, sides=9, rows=6)
    rock("chest", (3.4, -3.6, 27.2), (3.2, 2.8, 2.0), "stone", "breast_up", tilt=-18, weight=1.35)
    rock("chest", (1.0, -5.2, 23.4), (2.4, 2.0, 2.8), "slab", "breast_side", tilt=10, weight=1.35)
    rock("chest", (4.2, -2.4, 21.0), (2.6, 2.6, 1.4), "stone", "breast_low", tilt=18, weight=1.35)
    c.ring("chest", v(4.4, -3.8, 24.1), 2.3 * K, 0.40 * K, "gold", "seal", axis=(0.55, -1, 0.05), sides=16, weight=2.2)
    ball("chest", (5.3, -5.0, 24.1), (1.25, 1.1, 1.3), "core", "heart_eye", weight=2.6)
    moss("chest", (-2.6, -1.2, 30.4), 4.6, "moss_back", drops=6)
    # Crystals out of its back
    for k, (px, py, pz, dx, dz, r) in enumerate(((-4.6, -1.8, 28.8, -5.4, 10.6, 1.45), (-6.4, 1.0, 26.6, -8.2, 7.0, 1.30), (-1.8, 2.2, 30.2, -1.6, 11.6, 1.35), (-7.0, -2.2, 24.4, -6.8, 2.8, 1.05),
                                                 (-3.0, -3.2, 29.8, -2.0, 6.4, 0.95), (-5.6, -3.0, 27.4, -5.8, 5.2, 0.85), (0.4, 2.8, 30.0, 1.6, 7.4, 0.95))):
        crystal("chest", (px, py, pz), (px + dx, py - 0.6, pz + dz), r, f"crystal_{k}")
    # ---- head, low between the shoulders ----
    rock("head", (4.4, 0, 29.4), (3.1, 2.9, 2.7), "stone", "skull", tilt=-10, sides=8, weight=1.25)
    rock("head", (6.0, -0.4, 30.8), (2.6, 2.7, 1.1), "slab", "brow", tilt=-20, weight=1.7)
    rock("head", (5.6, 0, 27.4), (2.6, 2.5, 1.5), "slab", "jaw", tilt=-6, weight=1.5)
    ball("head", (6.6, -1.9, 29.1), (1.15, 0.8, 0.50), "core", "eye", tilt=-20, weight=4.0)
    ball("head", (7.4, 0.6, 29.0), (0.6, 0.7, 0.45), "core", "eye_far", weight=3.6)
    for k, y in enumerate((-1.6, 1.2)):
        c.sweep("head", [v(3.4, y, 31.2), v(2.2, y * 1.7, 34.0), v(3.6, y * 2.1, 36.8), v(6.0, y * 2.2, 38.0)], [1.0 * K, 0.85 * K, 0.6 * K, 0.1], "slab", f"horn_{k}", sides=6, smooth=False, weight=1.6)
    moss("head", (3.6, -0.4, 31.8), 1.9, "moss_head", drops=3)
    # ---- arms ----
    for l, s in SIDES:
        y = s * 8.0
        rock(f"arm_{l}", (1.2, y + s * 0.6, 25.8), (4.9, 4.2, 4.3), "stone", f"shoulder_{l}", tilt=8, sides=9, rows=6, weight=1.2)
        rock(f"arm_{l}", (0.4, y + s * 0.8, 21.4), (2.9, 2.7, 2.5), "slab", f"upper_{l}", weight=1.15)
        moss(f"arm_{l}", (1.0, y + s * 0.6, 29.4), 3.6, f"moss_{l}", drops=6)
        for k, (dx, dz, r) in enumerate(((-3.6, 5.6, 0.95), (-1.0, 7.0, 1.1), (-5.0, 2.6, 0.75))):
            crystal(f"arm_{l}", (0.4 + dx * 0.4, y + s * 1.0, 28.2), (0.4 + dx, y + s * 1.6, 28.4 + dz), r, f"spike_{k}_{l}")
        ball(f"forearm_{l}", (-0.5, y * 1.04, 17.3), (1.9, 1.9, 1.8), "core", f"elbow_{l}", weight=1.1)
        rock(f"forearm_{l}", (0.3, y * 1.02, 14.4), (3.4, 3.2, 3.2), "stone", f"forearm_{l}", tilt=12, sides=8, weight=1.2)
        rock(f"forearm_{l}", (1.5, y, 10.8), (4.2, 3.9, 3.5), "stone", f"cuff_{l}", tilt=12, sides=8, weight=1.25)
        c.ring(f"forearm_{l}", v(0.9, y, 12.9), 3.9 * K, 0.46 * K, "gold", f"bracer_{l}", axis=(-0.3, 0, 1), sides=18, weight=1.9)
        for k in range(3):
            ball(f"forearm_{l}", (0.4 + 1.1 * k, y - 3.7 if s < 0 else y + 3.7, 10.6 + 0.3 * k), (0.42, 0.4, 1.15 - 0.2 * k), "core", f"rune_{l}", weight=2.6)
        rock(f"hand_{l}", (2.6, y, 6.0), (4.0, 3.9, 3.2), "slab", f"fist_{l}", weight=1.3)
        for k in range(4):
            rock(f"hand_{l}", (0.6 + 1.7 * k, y - 2.7, 4.3), (1.15, 1.7, 1.9), "stone", f"knuckle_{k}_{l}", sides=6, weight=1.6)
        rock(f"hand_{l}", (5.8, y - 1.2, 6.6), (1.4, 1.5, 1.8), "stone", f"thumb_{l}", tilt=14, weight=1.6)
    # ---- what the blow breaks: crystals out of the ground, stones in the air, dust ----
    for n, grown, spread in (("a", 0.55, 0.7), ("b", 1.0, 1.0), ("c", 0.86, 1.15)):
        for k in range(11):
            a = -75 + 15 * k
            long = (10.5 + 9.5 * abs(math.sin(k * 2.3 + 0.6))) * grown * (1 - 0.28 * abs(k - 5) / 5)
            dx, dz = rotate(0, long, -a * 0.72)
            px = 17 + 1.55 * (k - 5)
            crystal(f"burst_{n}", (px, -9.6 + (k % 3) * 1.6, -0.6), (px + dx, -9.6 + (k % 3) * 1.6, dz), 0.75 + 0.5 * (k % 2), f"shard_{n}{k}")
        for k in range(12):
            a = math.radians(14 + 13.8 * k)
            far = (9 + 7 * abs(math.sin(k * 1.9))) * spread
            ball_at = (17 + far * math.cos(a) * 1.1, -9.0, 1 + far * math.sin(a) * (1.0 if n != "c" else 0.8))
            size = 0.45 + 0.55 * abs(math.sin(k * 3.1))
            rock(f"burst_{n}", ball_at, (size, size, size * 0.85), "slab" if k % 3 else "crystal", f"debris_{n}{k}", sides=5, rows=4, weight=1.2)
        for k in range(12):
            px = 17 + (k - 5.5) * 2.5 * spread
            r = (1.6 + 1.0 * abs(math.sin(k * 1.7 + grown * 5))) * (1.15 if n == "c" else 1.0)
            ball(f"burst_{n}", (px, -8.4 - (k % 2), r * 0.45), (r * 1.25, r, r * 0.8), "dust", f"dust_{n}{k % 3}", weight=0.9)
    c.ring("ring", v(17, -9, 0.8), 13 * K, 0.35 * K, "core", "wave", squash=0.25, sides=40, weight=1.0)

    # ---- light: motes over the crystals, lightning, the wave that runs over the ground ----
    for i, bone in enumerate(motes):
        for k in range(8):
            px, height = -10.5 + 2.1 * k, ((k * 0.37 + i / 4) % 1)
            s = 0.55 * math.sin(math.pi * height) + 0.12
            ball(bone, (px - 0.6 * math.sin(height * 6 + k), -5, 33 + 11 * height), (s, s, s * 1.2), "light", f"{bone}_{k % 2}", weight=2.4)
    for i, bone in enumerate(gather):
        at = v(3.0, -13.5, 4.6)
        streaks(c, bone, at, (17 - 4 * i) * K, (9.5 - 3 * i) * K, "light", bone, 13 + 2 * i, r=1.2 + 0.2 * i, seed=i)
        star(c, bone, at, (4 + 3.0 * i) * K, "light", f"{bone}_star", points=8, inner=0.35, turn=15 * i, seed=i, weight=1.8)
        for k in range(i + 1):
            bolt(c, bone, at, (at[0] + 34 * math.cos(2.1 * k + i), at[1], at[2] + 34 * math.sin(2.1 * k + i)), "light", f"{bone}_bolt{k}", r=1.1, seed=k + 5 * i)
    for i, bone in enumerate(sparks):
        for k in range(3):
            a, b = v(-9 + 5 * k, -6, 38 - 2 * abs(k - 1)), v(-4 + 5 * k + (i - 1) * 2, -6, 31 + 9 * ((k + i) % 2))
            bolt(c, bone, a, b, "light", f"{bone}{k}", r=1.0, jag=0.24, seed=3 * i + k)
    for i, bone in enumerate(shock):
        far = (8 + 7.5 * i) * K
        wave(c, bone, v(17, -11, 0.2), far, (3.0 - 0.6 * i) * K, "light", f"{bone}_dome", arc=(4, 176), squash=0.62 - 0.05 * i, weight=0.8)
        if i < 2:
            star(c, bone, v(17, -12.5, 2.5), (13 - 4 * i) * K, "light", f"{bone}_star", points=13, inner=0.36, seed=i, weight=1.4)
            streaks(c, bone, v(17, -12, 1.5), (9 + 5 * i) * K, (16 + 7 * i) * K, "light", bone, 15, arc=(8, 172), r=1.3, seed=9 + i)
    for i, bone in enumerate(march):  # crystals that come up one after the other, away from it
        for k in range(6):
            age = i - k * 0.45
            if age < 0:
                continue
            grown = (0.55, 1.0, 0.9, 0.7)[min(int(age + 0.5), 3)]
            px = 27.5 + 2.9 * k
            crystal(bone, (px, -10.5, -0.6), (px + 1.4 + 0.4 * k, -10.5, (11.5 - 1.1 * k + 2.5 * (k % 2)) * grown), 1.15 - 0.07 * k, f"{bone}{k}")
            crystal(bone, (px + 1.3, -11.5, -0.6), (px + 3.6, -11.5, (5.6 - 0.5 * k) * grown), 0.75, f"{bone}{k}_low")
    for i, bone in enumerate(haze):
        puffs(c, bone, v(17, -12, 0.5), (8 + 4 * i) * K, (15 + 5 * i) * K, (2.4 - 0.5 * i) * K, "dust", bone, 13 - 2 * i, arc=(4, 176), squash=0.28 + 0.1 * i, seed=i, weight=0.9)

    # ---- how it moves ----
    H = lambda px, pz: (px * K, pz * K)
    F = lambda px, pz=0.0, turn=0.0: (px * K, pz * K, turn)
    rest = dict(near=F(-4.6), far=F(4.2), torso=-8, head=6)

    def quiet(s, t):
        return stance(c, **{**rest, "hips": H(0, -1.2 - 0.45 * s), "torso": -8 - 1.6 * s, "chest": 1.6 * s, "head": 6 + 2.0 * s,
                            "hand_near": H(1.0, -16.0 - 0.4 * s), "holds": -78 + 3 * s, "hand_far": H(3.4, -15.4 - 0.4 * s), "holds_far": -70 + 3 * s})

    idle = [quiet(0.5 - 0.5 * math.cos(2 * math.pi * i / 8), i / 8) for i in range(8)]
    alive = lambda poses: show(poses, {i: motes[i // 2 % 4 : i // 2 % 4 + 1] for i in range(len(poses))}) or poses
    c.animate("idle", alive(list(idle)), [10] * 8, loop=True)
    c.animate("walk", alive(walk(c, {"head": 6}, stride=6.4 * K, lift=2.8 * K, bounce=1.0 * K, hips=H(0, -1.4), torso=-11, sway=3.4,
                           hand_near=lambda t, s: H(1.6 + 4.6 * s, -15.4), holds=lambda t, s: -74 + 14 * s,
                           hand_far=lambda t, s: H(2.4 - 4.6 * s, -15.2), holds_far=lambda t, s: -70 - 14 * s)), [9] * 8, loop=True)
    up = dict(near=F(-5.4), far=F(4.6))
    down = dict(near=F(-7.2, 0, -14), far=F(7.4))
    keys = [
        stance(c, hips=H(-1.0, -0.6), torso=6, chest=4, head=14, hand_near=H(6.4, 6.0), holds=62, hand_far=H(7.2, 6.4), holds_far=66, **up),
        stance(c, hips=H(-2.0, 0.2), torso=16, chest=8, head=20, hand_near=H(-1.0, 13.6), holds=104, hand_far=H(0.4, 13.8), holds_far=106, **up),
        stance(c, hips=H(2.6, -2.8), torso=-22, chest=-8, head=-2, hand_near=H(12.4, -4.0), holds=-42, hand_far=H(13.0, -3.4), holds_far=-40, **down),
        stance(c, hips=H(3.0, -4.4), torso=-34, chest=-10, head=-2, hand_near=H(8.2, -12.2), holds=-84, hand_far=H(9.4, -11.6), holds_far=-82, visible=("burst_b", "ring"), scale={"ring": (0.75, 1.0)}, **down),
        stance(c, hips=H(2.8, -4.2), torso=-32, chest=-9, head=0, hand_near=H(7.8, -12.0), holds=-84, hand_far=H(9.0, -11.5), holds_far=-82, visible=("burst_c",), **down),
        stance(c, hips=H(1.0, -2.2), torso=-16, chest=-3, head=6, hand_near=H(3.0, -14.6), holds=-78, hand_far=H(4.6, -14.2), holds_far=-74, **rest_feet(F)),
    ]
    frames = blow(idle[0], keys)
    frames[6] = {**frames[6], "visible": ("burst_a",)}
    frames[8] = {**frames[8], "visible": ("burst_c",)}
    frames[9] = {**frames[9], "visible": ()}
    show(frames, {1: gather[:1], 2: gather[1:2], 3: (*gather[2:], *sparks[:1]), 4: sparks[1:2], 6: shock[:1], 7: (*shock[1:2], *march[:1], *sparks[2:]), 8: (*shock[2:3], *march[1:2], *sparks[:1], *haze[:1]),
                  9: (*shock[3:], *march[2:3], *haze[1:2], "burst_c"), 10: (*march[3:], *haze[2:])})
    c.animate("slam", frames, [6, 7, 6, 14, 2, 3, 3, 6, 9, 8, 8, 8], start=idle[0])
    return c


def rest_feet(at):
    return dict(near=at(-5.6), far=at(5.4))


if __name__ == "__main__":
    run(colossus)
