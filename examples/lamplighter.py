"""A lamplighter with a long pole: two legs, cloth, a lamp that swings, and a flame that only one blow shows.

blender -b -P examples/lamplighter.py -- build/lamplighter
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/scripted-sprites/scripts"))

from creature import Creature, run  # noqa: E402
from poses import SIDES, blow, humanoid, stance, walk  # noqa: E402

RAMPS = {
    "coat": ["#10202c", "#19353f", "#255052", "#3a7568", "#66a487", "#b0d9ac"],
    "lining": ["#3a1626", "#66242f", "#9c3f38", "#cf6a47", "#f3a76b"],
    "leather": ["#23161c", "#42282a", "#6b4336", "#9a694a", "#cda072"],
    "trousers": ["#1b1a2b", "#2d2c45", "#454766", "#686d8f", "#9da3bf"],
    "brass": ["#38221f", "#6d432b", "#a96f37", "#dda855", "#ffe6a3"],
    "wood": ["#33232a", "#5c3f35", "#8d6547", "#c59a68"],
    "dark": ["#0c0e18", "#0c0e18", "#171b2c", "#171b2c"],
    "flame": ["#c8431d", "#f27a26", "#ffb43d", "#ffe07a", "#fffbd6"],
}


def lamplighter():
    c = Creature("lamplighter", (150, 92), RAMPS, ground=6, center_x=10)
    c.glowing = ("flame",)
    bones, v = humanoid()
    c.chain(bones, "cloak", "chest", [v(-2.4, 0, 25), v(-5.0, 0, 20), v(-6.8, 0, 14), v(-8.6, 0, 8.6), v(-10.6, 0, 5)], stiffness=0.03, limits=(-80, 34))
    c.chain(bones, "scarf", "chest", [v(-1.6, -2.4, 27), v(-5.4, -2.8, 26.4), v(-9.4, -2.8, 24.4), v(-13, -2.8, 21.6)], stiffness=0.06, limits=(-70, 60))
    c.chain(bones, "lamp", "hand_near", [v(22.4, -4.7, 19.2), v(22.4, -4.7, 12.4)], stiffness=0.0, limits=(-60, 100))
    bones["burst"] = ("lamp_0", v(22.4, -4.7, 14), v(28.4, -4.7, 14))
    c.skeleton(bones)
    c.loose, c.hidden = ("hand_near",), ("burst",)

    # Legs
    c.limb("hips", v(0, 0, 15.2), v(0, 0, 17.6), 3.2, 3.3, "trousers", "hips")
    for l, s in SIDES:
        y = s * 2.2
        c.limb(f"thigh_{l}", v(0, y, 15), v(0.9, y, 8.8), 2.5, 1.9, "trousers", f"leg_{l}")
        c.limb(f"shin_{l}", v(0.9, y, 8.8), v(-0.1, y, 3), 1.9, 1.6, "leather", f"boot_{l}", weight=1.1)
        c.ring(f"shin_{l}", v(0.8, y, 7.8), 1.9, 0.5, "brass", f"cuff_{l}", weight=1.7)
        c.limb(f"foot_{l}", v(-0.8, y, 1.6), v(2.9, y, 1.2), 1.6, 1.3, "leather", f"boot_{l}")
    # Coat
    c.limb("torso", v(0, 0, 17.6), v(0.4, 0, 22), 3.6, 3.7, "coat", "coat")
    c.ball("hips", v(0.2, 0, 15.8), (4.2, 4.0, 3.2), "coat", "skirt")
    c.ball("chest", v(0.5, 0, 24), (4.0, 4.3, 3.8), "coat", "coat")
    c.ring("torso", v(0.2, 0, 18.4), 3.9, 0.7, "leather", "belt", weight=1.7)
    c.block("torso", v(3.6, -2.2, 18.4), (1.5, 1.4, 1.9), "brass", "buckle", weight=2.4)
    c.tube("chest", [v(-2.4, -3.8, 26.2), v(0.8, -4.7, 23), v(3.2, -3.4, 19.8)], 0.55, "leather", "strap", weight=1.8)
    c.cloth("cloak", [(-3.2, 3.2), (-1.4, 0.4), (0.6, -2.0), (2.6, -4.2)], [(-5.0, 4.6), (-2.0, 0.6), (1.6, -3.0), (4.6, -5.6)], "coat", "cloak",
            torn=(0.10, 0.0, 0.16, 0.04), fold=0.7, weight=1.0)
    c.cloth("cloak", [(-2.6, 3.4), (0.0, 0.8), (2.6, -2.8)], [(-4.2, 4.8), (0.2, 1.0), (4.4, -3.8)], "lining", "lining", torn=(0.12, 0.05, 0.10), fold=0.5, weight=0.7)
    # Head: a hood with nothing in it but two lights
    c.ball("head", v(0.4, 0, 30.2), (4.1, 3.9, 4.3), "coat", "hood", tilt=-8)
    c.tuft("head", v(-1.6, 0, 32.6), v(-7.6, 0, 33.4), 2.6, "coat", "hood", curve=0.22)
    c.ball("head", v(3.0, -0.7, 29.6), (2.0, 2.8, 2.9), "dark", "face", tilt=-6, weight=1.5)
    c.ring("head", v(2.6, -0.4, 29.7), 3.1, 0.6, "lining", "brim", axis=(1, -0.25, 0.1), weight=1.6)
    c.ball("head", v(4.6, -2.2, 30.0), (0.75, 0.6, 0.75), "flame", "eye", weight=4.0)
    c.ball("head", v(5.2, 0.4, 30.0), (0.6, 0.6, 0.7), "flame", "eye", weight=4.0)
    # Scarf
    c.ball("chest", v(0.8, 0, 26.6), (3.7, 3.8, 1.6), "lining", "scarf", tilt=-6, weight=1.3)
    for i, (r, e) in enumerate(((1.3, 1.5), (1.5, 1.2), (1.2, 0.4))):
        a, b = c.plane[f"scarf_{i}"][1:]
        c.limb(f"scarf_{i}", (a[0], -2.8, a[1]), (b[0], -2.8, b[1]), r, e, "lining", "scarf_end", flat=0.6, weight=1.2)
    # Arms
    for l, s in SIDES:
        y, deep = s * 4.6, -4.7 if s < 0 else 2.1
        c.limb(f"arm_{l}", v(0.4, y, 25), v(-0.6, y * 1.06, 19.8), 2.2, 1.9, "coat", f"arm_{l}", weight=1.1)
        c.limb(f"forearm_{l}", v(-0.4, y * 1.05, 19.4), v(2.6, deep, 16.6), 1.9, 2.0, "coat", f"arm_{l}", weight=1.1)
        c.ring(f"forearm_{l}", v(2.4, deep, 16.7), 1.8, 0.5, "lining", f"sleeve_{l}", axis=(1, 0, -0.8), weight=1.7)
        c.ball(f"hand_{l}", v(3.6, deep, 16), (1.5, 1.5, 1.5), "leather", f"glove_{l}", weight=1.7)
    # Pole and lamp
    c.limb("hand_near", v(-9, -4.7, 16), v(19.4, -4.7, 16), 0.65, 0.6, "wood", "pole", weight=1.8)
    for x in (-8.8, 8.6, 18.8):
        c.limb("hand_near", v(x, -4.7, 16), v(x + 1.0, -4.7, 16), 0.95, 0.95, "brass", "bands", weight=2.0)
    c.sweep("hand_near", [v(19, -4.7, 16), v(21, -4.7, 17.4), v(22.4, -4.7, 19.4), v(24.2, -4.7, 19.0)], [0.6, 0.6, 0.55, 0.3], "brass", "hook", weight=2.0)
    c.limb("lamp_0", v(22.4, -4.7, 19), v(22.4, -4.7, 17.4), 0.35, 0.35, "brass", "lamp_ring", weight=2.0)
    c.spike("lamp_0", v(22.4, -4.7, 15.8), v(22.4, -4.7, 18.2), 2.3, "brass", "lamp_top", sides=6, weight=2.0)
    c.ball("lamp_0", v(22.4, -4.7, 13.8), (1.6, 1.6, 2.0), "flame", "light", weight=2.6)
    for dx, dy in ((-1.7, -0.6), (1.7, -0.6)):
        c.limb("lamp_0", v(22.4 + dx, -4.7 + dy, 15.8), v(22.4 + dx, -4.7 + dy, 11.8), 0.25, 0.25, "brass", "lamp_bars", weight=2.2)
    c.block("lamp_0", v(22.4, -4.7, 11.4), (4.2, 3.8, 1.0), "brass", "lamp_foot", weight=2.0)
    # The flame of the blow: tongues that leave the lamp
    for i, (x, z, r) in enumerate(((8, 0, 3.4), (6.4, 4.4, 2.6), (6.0, -4.0, 2.4), (2.4, 6.4, 1.8), (-1.6, 5.0, 1.4))):
        c.tuft("burst", v(22.4, -6.2, 14), v(22.4 + x, -6.2, 14 + z), r, "flame", f"tongue_{i}", curve=0.2, weight=2.4)
    c.ball("burst", v(22.4, -6.6, 14), (3.0, 1.6, 3.0), "flame", "core", weight=2.5)

    # ---- how it moves ----
    guard = dict(near=(-4.4, 0, 0), far=(4.8, 0, 0), torso=-5, head=-2, hand_near=(0.6, -7.8), holds=30, grip=-5.4)
    idle = [stance(c, **{**guard, "hips": (0, -0.8 - 0.7 * s), "torso": -5 - 1.6 * s, "head": -2 + 1.5 * s, "hand_near": (0.6, -7.8 - 0.5 * s), "holds": 30 + 1.5 * s})
            for s in (0.0, 0.35, 0.85, 1.0, 0.75, 0.25)]
    c.animate("idle", idle, [9, 8, 10, 12, 9, 9], loop=True, wind=(-0.012, 0))
    c.animate("walk", walk(c, {k: x for k, x in guard.items() if k not in ("near", "far", "torso")}, stride=6.4, lift=2.6, hips=(0, -0.6), torso=-9,
                           hand_near=lambda t, s: (0.8 + 0.8 * s, -7.8), holds=lambda t, s: 28 + 3 * s), [6] * 8, loop=True, wind=(-0.05, 0))
    keys = [
        stance(c, hips=(-1.8, -0.6), torso=8, chest=4, head=2, near=(-6, 0, 0), far=(4.4, 0, 0), hand_near=(0.4, 3.0), holds=112, grip=-5),
        stance(c, hips=(-3.6, -1.6), torso=16, chest=8, head=4, near=(-7, 0, 0), far=(3.2, 1.6, 14), hand_near=(-2.4, 5.4), holds=150, grip=-4.4),
        stance(c, hips=(3.6, -2.8), torso=-16, chest=-6, head=-6, near=(-7, 0, -20), far=(10.4, 0, 0), hand_near=(7.0, 1.4), holds=28, grip=-5, visible=("burst",)),
        stance(c, hips=(5.6, -4.8), torso=-32, chest=-8, head=-12, near=(-7.4, 0, -34), far=(12, 0, 0), hand_near=(7.6, -4.4), holds=-6, grip=-5.4, visible=("burst",)),
        stance(c, hips=(5.0, -4.6), torso=-30, chest=-8, head=-10, near=(-7, 0, -30), far=(12, 0, 0), hand_near=(6.0, -5.6), holds=-4, grip=-5.4),
        stance(c, hips=(1.6, -2.2), torso=-14, head=-4, near=(-5.6, 0, 0), far=(7.4, 0, 0), hand_near=(1.6, -7.4), holds=20, grip=-5.4),
    ]
    c.animate("blow", blow(idle[0], keys), [4, 5, 4, 8, 1, 2, 2, 4, 6, 6, 5, 5], start=idle[0])
    return c


if __name__ == "__main__":
    run(lamplighter)
