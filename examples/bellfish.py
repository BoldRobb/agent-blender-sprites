"""A jellyfish with a bell for a body: no legs, seven tentacles placed by their tips, and a light that beats.

blender -b -P examples/bellfish.py -- build/bellfish
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/scripted-sprites/scripts"))

from creature import Creature, run  # noqa: E402
from poses import blow, tentacle  # noqa: E402

RAMPS = {
    "bell": ["#2a1f52", "#443082", "#6b4bb8", "#9a78e4", "#c9b1fb", "#f1e8ff"],
    "band": ["#3b2420", "#73492d", "#b07a3c", "#e4b45e", "#ffeaae"],
    "skirt": ["#4a1f58", "#7c3482", "#b651a6", "#e783c0", "#ffc4dc"],
    "arm": ["#20356b", "#30599a", "#4a8fc8", "#7fc9ea", "#ccf4ff"],
    "light": ["#38c6cf", "#8ff2e4", "#e2fff2", "#ffffff"],
}
SEGMENTS = 5
# Where each tentacle begins, how deep it lies and how long it is.
ARMS = [("a", -7.4, -2.0, 21), ("b", -4.6, 2.4, 25), ("c", -1.6, -3.0, 28), ("d", 1.4, 2.6, 26), ("e", 4.2, -2.4, 24), ("f", 7.0, 1.6, 20)]


def bellfish():
    c = Creature("bellfish", (96, 96), RAMPS, ground=6)
    c.glowing = ("light",)
    bones = {"bell": (None, (0, 0, 40), (0, 0, 52)), "heart": ("bell", (0, 0, 42), (0, 0, 47))}
    for n, x, y, long in ARMS:
        for i in range(SEGMENTS):
            top = 40 - long * i / SEGMENTS
            bones[f"{n}_{i}"] = (f"{n}_{i - 1}" if i else "bell", (x, y, top), (x, y, top - long / SEGMENTS))
    c.skeleton(bones)

    c.sweep("bell", [(0, 0, z) for z in (39.6, 41, 44, 48, 51.6, 54, 55.2)], [11.4, 11.0, 10.4, 9.6, 7.6, 4.6, 1.0], "bell", "dome", sides=16)
    for z, r, stuff in ((40.4, 11.6, "band"), (49.6, 9.0, "band")):
        c.ring("bell", (0, 0, z), r, 0.8, stuff, f"band_{z}", sides=18, weight=1.6)
    for a in range(0, 360, 45):
        x, y = math.cos(math.radians(a + 20)), math.sin(math.radians(a + 20))
        c.ball("bell", (11.6 * x, 11.6 * y, 40.4), (1.0, 1.0, 1.0), "light", "rivets", weight=2.4)
        c.tuft("bell", (10.4 * x, 10.4 * y, 40.0), (11.8 * x, 11.8 * y, 34.6), 2.6, "skirt", f"skirt_{a % 90}", curve=0.1, flat=0.5, weight=1.2)
    c.ring("bell", (0, 0, 56.4), 1.7, 0.6, "band", "handle", axis=(0, 1, 0), weight=2.0)
    # A window, and the light behind it
    c.ring("bell", (1.2, -9.6, 45.2), 3.3, 0.75, "band", "window", axis=(0.12, -1, 0.12), weight=2.2)
    c.ball("heart", (1.2, -11.4, 45.2), (2.7, 1.0, 2.7), "light", "heart", weight=2.6)
    for n, x, y, long in ARMS:
        near = y < 0
        for i in range(SEGMENTS):
            r, e = (1.7 * (1 - j / (SEGMENTS + 0.6)) for j in (i, i + 1))
            a, b = c.plane[f"{n}_{i}"][1:]
            c.limb(f"{n}_{i}", (a[0], y, a[1]), (b[0], y, b[1]), r, e, "arm" if near else "skirt", f"arm_{n}" if near else f"arm_{n}_far")
        c.ball(f"{n}_{SEGMENTS - 1}", (x, y, 40 - long), (1.0, 1.0, 1.0), "light", f"tip_{n}", weight=2.0)

    def pose(at=(0.0, 0.0), lean=0.0, wide=1.0, tall=1.0, glow=1.0, tips=None, late=0.0, spread=1.0, lift=0.0):
        """`tips`: where the ends are, else they hang; `late`: how far they stay behind."""
        p = {"root": (at[0], 40 + at[1]), "bell": lean, "scale": {"bell": (wide, tall), "heart": (glow, glow)}}
        for i, (n, x, _, long) in enumerate(ARMS):
            tip = (tips or {}).get(n) or (at[0] + x * spread * 1.15 - late * (0.6 + 0.12 * i), 40 + at[1] - long * 0.90 + lift + 1.6 * math.sin(late + i * 1.1))
            tentacle(c, p, [f"{n}_{k}" for k in range(SEGMENTS)], tip, 1 if x < 0 else -1)
        return p

    def drift(t):
        """The bell closes quickly and opens slowly; the arms follow a quarter of a beat later."""
        squeeze = max(0.0, math.sin(2 * math.pi * t)) ** 1.5
        after = max(0.0, math.sin(2 * math.pi * (t - 0.22))) ** 1.5
        return pose(at=(0, 3.2 * math.sin(2 * math.pi * (t - 0.12))), wide=1.05 - 0.17 * squeeze, tall=0.97 + 0.12 * squeeze, glow=0.9 + 0.35 * squeeze,
                    late=1.6 * math.sin(2 * math.pi * (t - 0.3)), spread=1.25 - 0.55 * after, lift=2.6 - 5.2 * after)

    c.animate("drift", [drift(i / 10) for i in range(10)], [7] * 10, loop=True)

    def lash(x, z, step=2.2):
        """All tips at one place, side by side."""
        return {n: (x - abs(i - 2.5) * 1.2, z + (i - 2.5) * step) for i, (n, *_) in enumerate(ARMS)}

    rest = drift(0)
    keys = [
        pose(at=(-2, 1), lean=10, wide=0.96, tall=1.04, tips=lash(-14, 24, 1.6), glow=0.9),
        pose(at=(-5, 2), lean=18, wide=0.86, tall=1.12, tips=lash(-22, 30, 1.8), glow=0.85),
        pose(at=(4, 1), lean=-20, wide=1.08, tall=0.94, tips=lash(23, 28, 2.4), glow=1.5),
        pose(at=(7, 0), lean=-26, wide=1.12, tall=0.90, tips=lash(31, 25, 2.0), glow=1.6),
        pose(at=(5, -1), lean=-16, wide=1.06, tall=0.95, tips=lash(22, 16, 2.4), glow=1.1),
        pose(at=(2, 0), lean=-6, tips=lash(8, 14, 0.8), glow=0.9),
    ]
    c.animate("lash", blow(rest, keys), [5, 6, 5, 9, 2, 3, 3, 5, 5, 6, 6, 6], start=rest)
    return c


if __name__ == "__main__":
    run(bellfish)
