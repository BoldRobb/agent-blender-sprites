"""Light, sparks, smoke and lightning, made of the same pieces as the creature, so they come out in the same pixels.

An effect is a row of bones, one for each stage. All are hidden, and a drawing names the one it shows:

    charge = stages(bones, "charge", "head", (40, -6, 90), 3)        before c.skeleton(bones)
    c.hidden = (*charge, …)
    for i, bone in enumerate(charge):
        streaks(c, bone, (40, -6, 90), 26 - 7 * i, 12 - 4 * i, "fire", bone, 14, seed=i)
    show(frames, {1: charge[:1], 2: charge[1:2], 3: charge[2:]})     before c.animate(…)

Give its materials a ramp and name them in `glowing`. Points are (x, y, z); a smaller y is nearer to the camera.
"""
import math
import random


def stages(bones, name, parent, at, count):
    """`count` bones at one place. Returns their names."""
    names = tuple(f"{name}_{i}" for i in range(count))
    for n in names:
        bones[n] = (parent, tuple(at), (at[0], at[1], at[2] + 10))
    return names


def show(poses, table):
    """`table`: number of the drawing -> bones it shows, beside those it already did."""
    for i, names in table.items():
        poses[i] = {**poses[i], "visible": (*poses[i].get("visible", ()), *names)}


def _around(at, r, degrees, squash=1.0):
    a = math.radians(degrees)
    return at[0] + r * math.cos(a), at[1], at[2] + r * math.sin(a) * squash


def star(c, bone, at, r, material, group, points=8, inner=0.32, turn=0.0, seed=0, weight=1.6):
    """A flash. No two of its rays are equally long."""
    luck, line = random.Random(seed), []
    for i in range(points * 2):
        far = r * (luck.uniform(0.6, 1.0) if i % 2 == 0 else inner)
        x, _, z = _around(at, far, turn + 180 * i / points)
        line.append((x, z))
    c.plate(bone, line, at[1], material, group, thick=0.4, weight=weight)


def streaks(c, bone, at, near, far, material, group, count, arc=(0, 360), r=1.0, squash=1.0, seed=0, weight=1.6):
    """Sparks on their way out of a point. With `near` larger than `far` they are on their way into it."""
    luck = random.Random(seed)
    for i in range(count):
        a = arc[0] + (arc[1] - arc[0]) * (i + luck.uniform(0.1, 0.9)) / count
        k = luck.uniform(0.55, 1.15)
        c.spike(bone, _around(at, near * k, a, squash), _around(at, far * k, a, squash), r * luck.uniform(0.7, 1.2), material, f"{group}_{i % 4}", sides=4, weight=weight)


def wave(c, bone, at, r, wide, material, group, arc=(0, 180), squash=1.0, weight=1.2):
    """A crescent that runs away from a point, thin at both ends."""
    outer, inner = [], []
    for i in range(25):
        t = i / 24
        a = arc[0] + (arc[1] - arc[0]) * t
        for line, far in ((outer, r), (inner, r - wide * math.sin(math.pi * t) ** 0.8)):
            x, _, z = _around(at, far, a, squash)
            line.append((x, z))
    c.plate(bone, outer + inner[::-1][1:-1], at[1], material, group, thick=0.4, weight=weight)


def bolt(c, bone, a, b, material, group, r=0.8, jag=0.18, bends=7, seed=0, weight=1.8):
    """Lightning from `a` to `b`, with a branch."""
    luck, long = random.Random(seed), math.dist(a, b)
    dx, dz = (b[0] - a[0]) / long, (b[2] - a[2]) / long
    points = []
    for i in range(bends + 1):
        t = i / bends
        off = 0 if i in (0, bends) else luck.uniform(-jag, jag) * long
        points.append((a[0] + (b[0] - a[0]) * t - dz * off, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t + dx * off))
    c.sweep(bone, points, [r * (1 - 0.7 * i / bends) for i in range(bends + 1)], material, group, sides=4, smooth=False, weight=weight)
    fork = points[bends // 2]
    end = (fork[0] + (dx * 0.6 - dz * 0.7) * long * 0.35, fork[1], fork[2] + (dz * 0.6 + dx * 0.7) * long * 0.35)
    c.spike(bone, fork, end, r * 0.6, material, group, sides=4, weight=weight)


def puffs(c, bone, at, near, far, r, material, group, count, arc=(0, 180), squash=1.0, seed=0, weight=1.0):
    """Smoke or dust: balls between two distances from a point."""
    luck = random.Random(seed)
    for i in range(count):
        a = arc[0] + (arc[1] - arc[0]) * (i + luck.uniform(0.2, 0.8)) / count
        s = r * luck.uniform(0.55, 1.1)
        x, y, z = _around(at, luck.uniform(near, far), a, squash)
        c.ball(bone, (x, y + luck.uniform(-1, 1), z), (s * 1.15, s, s * 0.9), material, f"{group}_{i % 3}", weight=weight)
