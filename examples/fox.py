"""A fox: four legs, a coat whose hair follows the body, and a brush that comes along behind.

blender -b -P examples/fox.py -- build/fox
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/scripted-sprites/scripts"))

from creature import Creature, run  # noqa: E402
from poses import SIDES, blow  # noqa: E402

RAMPS = {
    "coat": ["#4b1d22", "#81302a", "#b84d2c", "#e07a35", "#f6a955", "#ffd994"],
    "mane": ["#3a1520", "#652327", "#983a2a", "#c96030", "#ec9145", "#ffc878"],
    "cream": ["#7c5f63", "#b3938a", "#dcc2ab", "#f3e2c8", "#fff6e2", "#fffdf6"],
    "sock": ["#2a2036", "#40304c", "#5d4764", "#83677f", "#b094a3"],
    "nose": ["#14101a", "#14101a", "#33293c", "#6d6076"],
    "eye": ["#7fd6c2", "#c9fff0", "#ffffff", "#ffffff"],
    "mouth": ["#5a1a2a", "#8f2f3e", "#c9565a", "#e98a80"],
}


def fox():
    c = Creature("fox", (120, 64), RAMPS, ground=6, center_x=-2)
    c.fur = {"coat": 0.30, "mane": 0.34, "cream": 0.22}
    c.sole, c.ankle = (-0.6, 1.8), 1.2
    bones = {
        "hips": (None, (-9, 0, 13.6), (-3, 0, 14.0)),
        "chest": ("hips", (-3, 0, 14.0), (6, 0, 14.4)),
        "neck": ("chest", (5.4, 0, 16), (9.6, 0, 20)),
        "head": ("neck", (9.6, 0, 20), (16, 0, 19.4)),
        "jaw": ("head", (11.4, 0, 18.6), (16, 0, 17.8)),
    }
    for l, s in SIDES:
        y = s * 2.4
        bones[f"ear_{l}"] = ("head", (9.4, y * 0.8, 22), (8.6, y, 26.6))
        bones[f"upper_{l}"] = ("chest", (5.0, y, 13.6), (4.0, y, 7.6))
        bones[f"lower_{l}"] = (f"upper_{l}", (4.0, y, 7.6), (5.2, y, 1.6))
        bones[f"paw_{l}"] = (f"lower_{l}", (5.2, y, 1.6), (7.4, y, 0.8))
        bones[f"thigh_{l}"] = ("hips", (-7.6, y, 13.2), (-5.6, y, 7.6))
        bones[f"shin_{l}"] = (f"thigh_{l}", (-5.6, y, 7.6), (-8.8, y, 1.6))
        bones[f"hind_{l}"] = (f"shin_{l}", (-8.8, y, 1.6), (-6.4, y, 0.8))
    c.chain(bones, "tail", "hips", [(-9.4, 0, 14.4), (-13.4, 0, 13.4), (-17.6, 0, 12.4), (-22, 0, 12.2), (-26, 0, 13.4)], stiffness=0.22, drag=0.80, gravity=(0, -0.03), limits=(-70, 70))
    c.skeleton(bones)

    # Body
    c.ball("hips", (-7.0, 0, 13.4), (4.6, 3.5, 4.2), "coat", "body", tilt=-6)
    c.limb("hips", (-7, 0, 14), (0, 0, 13.8), 3.5, 3.3, "coat", "body")
    c.limb("chest", (-1, 0, 13.6), (5.0, 0, 14.4), 3.3, 4.1, "coat", "body")
    c.ball("chest", (6.4, -0.4, 13.0), (3.0, 3.2, 4.0), "cream", "bib", tilt=20, weight=1.2)
    for i, (x, z, dx, dz) in enumerate(((8.4, 15.4, 0.6, -5.4), (7.6, 12.6, -0.6, -4.8), (6.0, 11.2, -1.8, -3.6))):
        c.tuft("chest", (x, -1.4, z), (x + dx, -1.8, z + dz), 1.5, "cream", "bib", curve=0.12, weight=1.2)
    # Neck and mane
    c.limb("neck", (5.4, 0, 15.4), (9.6, 0, 19.6), 4.0, 3.2, "coat", "neck")
    for i, (x, z, dx, dz, r) in enumerate(((8.4, 21.8, -5.0, 0.8, 1.5), (6.4, 20.0, -5.4, 0.2, 1.7), (4.6, 18.2, -5.4, -0.4, 1.6), (7.0, 18.4, -4.6, -1.6, 1.4))):
        c.tuft("neck", (x, -1.0 + 0.5 * i, z), (x + dx, -1.2 + 0.5 * i, z + dz), r, "mane", f"mane_{i}", curve=0.22, weight=1.1)
    # Head
    c.ball("head", (11.0, 0, 20.4), (3.7, 3.4, 3.3), "coat", "head", tilt=-4, weight=1.1)
    c.limb("head", (12.4, 0, 19.8), (17.2, 0, 18.8), 2.3, 0.9, "coat", "snout", weight=1.2)
    c.limb("head", (10.8, -1.6, 18.9), (15.6, -0.7, 18.4), 1.9, 0.8, "cream", "cheek", weight=1.3)
    c.tuft("head", (10.4, -2.4, 19.2), (6.4, -3.2, 17.0), 1.5, "cream", "cheek", curve=-0.12, weight=1.3)
    c.limb("jaw", (11.4, 0, 18.0), (15.6, 0, 17.6), 1.2, 0.6, "cream", "jaw")
    c.limb("jaw", (12.2, -0.4, 18.4), (15.2, -0.3, 18.1), 0.7, 0.4, "mouth", "tongue", weight=0.6)
    c.ball("head", (17.6, -0.2, 19.1), (0.9, 0.9, 0.8), "nose", "nose", weight=2.6)
    c.ball("head", (13.0, -2.5, 21.0), (0.85, 0.5, 0.75), "eye", "eye", weight=4.0)
    c.limb("head", (11.8, -2.6, 21.9), (14.0, -2.2, 21.7), 0.35, 0.3, "sock", "brow", weight=2.6)
    for l, s in SIDES:
        y = s * 2.0
        c.spike(f"ear_{l}", (9.8, y, 21.4), (8.0, y * 1.2, 29.4), 2.7, "coat", f"ear_{l}", sides=6, flat=0.55, weight=1.3)
        c.spike(f"ear_{l}", (10.2, y - 1.0, 22.4), (8.9, y * 1.2 - 0.8, 27.0), 1.3, "mouth", f"ear_in_{l}", sides=6, flat=0.4, weight=1.5)
        c.spike(f"ear_{l}", (8.4, y * 1.15, 27.2), (7.9, y * 1.2, 29.8), 0.95, "sock", f"ear_tip_{l}", sides=6, flat=0.6, weight=1.6)
        # Legs: thick where they leave the body, dark below
        y = s * 2.4
        c.limb(f"upper_{l}", (4.8, y, 13.8), (4.0, y, 7.8), 2.3, 1.35, "coat", f"front_{l}")
        c.limb(f"lower_{l}", (4.0, y, 7.8), (5.1, y, 1.8), 1.3, 0.95, "sock", f"front_low_{l}", weight=1.1)
        c.ball(f"paw_{l}", (6.0, y, 1.0), (1.7, 1.3, 1.0), "sock", f"front_low_{l}")
        c.limb(f"thigh_{l}", (-7.4, y, 12.8), (-5.8, y, 7.8), 3.2, 1.7, "coat", f"back_{l}")
        c.limb(f"shin_{l}", (-6.5, y, 6.0), (-8.6, y, 2.4), 1.25, 0.95, "sock", f"back_low_{l}", weight=1.1)
        c.limb(f"shin_{l}", (-5.6, y, 7.8), (-6.8, y, 5.4), 1.6, 1.3, "coat", f"back_{l}")
        c.ball(f"hind_{l}", (-7.8, y, 1.0), (1.8, 1.3, 1.0), "sock", f"back_low_{l}")
    # Brush
    for i, (r, e, stuff) in enumerate(((1.4, 2.6, "coat"), (2.8, 3.7, "coat"), (3.7, 3.1, "coat"), (2.9, 0.6, "cream"))):
        a, b = c.plane[f"tail_{i}"][1:]
        c.limb(f"tail_{i}", (a[0], 0, a[1]), (b[0], 0, b[1]), r, e, stuff, "brush" if i < 3 else "brush_tip", weight=1.1)
    for i, (n, x, z, dx, dz, stuff) in enumerate(((1, -15, 13.6, -4.6, 1.6, "mane"), (2, -18.6, 14.4, -4.6, 1.8, "mane"), (2, -18, 10.6, -4.8, -1.4, "mane"), (3, -21.4, 14.2, -4.4, 1.2, "cream"), (3, -21.2, 10.4, -4.4, 0.8, "cream"))):
        c.tuft(f"tail_{n}", (x, -1.0, z), (x + dx, -1.4, z + dz), 1.4, stuff, f"brush_{stuff}", curve=0.2, weight=1.2)

    # ---- how it moves: a pose says where the four paws are ----
    def pose(front=((5.2, 0, 0), (7.6, 0, 0)), back=((-9.6, 0, 0), (-6.0, 0, 0)), at=(0.0, 0.0), hips=0.0, chest=0.0, neck=0.0, head=0.0, jaw=0.0, ears=0.0):
        """`front`, `back`: (x, height, turn) of the near and the far paw. `at`: the body from its place. `hips`, `head`: absolute."""
        p = {"root": (-9 + at[0], 13.6 + at[1]), "hips": hips, "chest": chest, "neck": neck, "jaw": jaw}
        p["head"] = head - hips - chest - neck
        for (l, _), f, b in zip(SIDES, front, back):
            p[f"ear_{l}"] = ears
            for (x, z, turn), upper, lower, paw, bend in ((f, "upper", "lower", "paw", -1), (b, "thigh", "shin", "hind", 1)):
                c.reach(p, f"{upper}_{l}", f"{lower}_{l}", (x, z + 1.6), bend)
                p[f"{paw}_{l}"] = 0.0
                p[f"{paw}_{l}"] = turn - c.angles(p)[f"{paw}_{l}"]
        return p

    def breath(s, **more):
        return pose(at=(0, -0.5 * s), chest=1.2 * s, neck=-2.5 * s, head=2.0 * s, **more)

    c.animate("idle", [breath(0), breath(0.4), breath(0.9), breath(1.0, ears=8), breath(0.6), breath(0.2)], [10, 9, 10, 14, 9, 9], loop=True, wind=(0.01, 0.012))

    def gallop(t):
        """All four feet leave the ground twice: stretched, and gathered under the body."""
        def paw(phase, reach, back, lift):
            p = (t + phase) % 1.0
            if p < 0.32:
                a = p / 0.32
                return reach - (reach + back) * a, 0.0, 10 - 45 * a
            a = (p - 0.32) / 0.68
            return -back + (reach + back) * (0.5 - 0.5 * math.cos(math.pi * a)), lift * math.sin(math.pi * a) ** 0.9, -70 * (1 - a) + 14 * a
        bow = math.sin(2 * math.pi * (t + 0.02))
        front = [tuple(q + d for q, d in zip(paw(ph, 8.0, 6.4, 5.2), (4.6, 0, 0))) for ph in (0.0, 0.88)]
        back = [tuple(q + d for q, d in zip(paw(ph, 8.6, 6.6, 4.8), (-7.4, 0, 0))) for ph in (0.48, 0.36)]
        return pose(front, back, at=(0, 0.2 + 1.2 * math.sin(4 * math.pi * (t + 0.10))), hips=9 * bow, chest=-13 * bow, neck=-6 + 5 * bow, head=-4 + 4 * bow, ears=22)

    c.animate("run", [gallop(i / 8) for i in range(8)], [4] * 8, loop=True, wind=(-0.05, 0.02))
    rest = breath(0)
    keys = [
        pose(((6.4, 0, 0), (8.6, 0, 0)), ((-9.0, 0, 0), (-5.8, 0, 0)), at=(-1.6, -2.6), hips=-8, chest=-4, neck=-14, head=-6, ears=26),
        pose(((7.0, 0, 0), (9.0, 0, 0)), ((-8.4, 0, 0), (-5.4, 0, 0)), at=(-3.0, -5.0), hips=-14, chest=-2, neck=-16, head=-2, ears=34),
        pose(((21, 9.4, 30), (23, 8.0, 24)), ((-6.6, 0.4, -50), (-4.4, 0, -46)), at=(5.0, 2.2), hips=24, chest=2, neck=-2, head=14, jaw=-34, ears=30),
        pose(((29, 4.6, -10), (31, 3.0, -20)), ((3.0, 7.0, -70), (5.0, 6.0, -64)), at=(14, 4.0), hips=2, chest=-6, neck=-8, head=-6, jaw=-38, ears=34),
        pose(((26, 0, 0), (28, 0, 0)), ((11, 3.6, -30), (13, 2.4, -24)), at=(16, -1.6), hips=-14, chest=-4, neck=-6, head=-14, jaw=-4, ears=20),
        pose(((23.6, 0, 0), (25.6, 0, 0)), ((8.6, 0, 0), (12, 0, 0)), at=(17, -2.6), hips=-4, chest=0, neck=-4, head=-4, ears=6),
    ]
    c.animate("pounce", blow(rest, keys), [4, 5, 4, 9, 2, 3, 3, 4, 4, 5, 5, 6], start=rest)
    return c


if __name__ == "__main__":
    run(fox)
