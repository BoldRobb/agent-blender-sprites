"""Poses from where hands and feet are, and drawings between poses. Works on the bones of a `Creature`."""
import cmath
import math

from creature import SKEW, rotate, shortest

SIDES = (("near", -1), ("far", 1))


# ---- a body on two legs ----

def humanoid(scale=1.0, shoulder=4.6, hip=2.2):
    """Bones of somebody about 32 units tall, and the function that scales a point. `hand_*` lies along what the hand holds."""
    def v(x, y, z):
        return (x * scale, y * scale, z * scale)

    bones = {
        "hips": (None, v(0, 0, 15.6), v(0, 0, 18)),
        "torso": ("hips", v(0, 0, 18), v(0.4, 0, 22)),
        "chest": ("torso", v(0.4, 0, 22), v(0.8, 0, 26.6)),
        "head": ("chest", v(0.8, 0, 26.8), v(1.2, 0, 31.5)),
    }
    for l, s in SIDES:
        # Both hands come together in front of the body, or the far one would never get to the weapon.
        deep = -shoulder * 1.02 if s < 0 else shoulder * 0.45
        bones[f"thigh_{l}"] = ("hips", v(0, s * hip, 15.4), v(0.9, s * hip, 8.8))
        bones[f"shin_{l}"] = (f"thigh_{l}", v(0.9, s * hip, 8.8), v(-0.2, s * hip, 2.2))
        bones[f"foot_{l}"] = (f"shin_{l}", v(-0.2, s * hip, 2.2), v(3.4, s * hip, 0.8))
        bones[f"arm_{l}"] = ("chest", v(0.4, s * shoulder, 25.2), v(-0.6, s * shoulder * 1.06, 19.6))
        bones[f"forearm_{l}"] = (f"arm_{l}", v(-0.6, s * shoulder * 1.06, 19.6), v(3.4, deep, 16))
        bones[f"hand_{l}"] = (f"forearm_{l}", v(3.4, deep, 16), v(8.4, deep, 16))
    return bones, v


def stance(c, hips=(0.0, 0.0), turn=0.0, torso=0.0, chest=0.0, head=0.0, near=(3.0, 0.0, 0.0), far=(-3.0, 0.0, 0.0), hand_near=None, hand_far=None,
           holds=None, holds_far=None, grip=None, elbow_near=-1, elbow_far=-1, **more):
    """A pose of a humanoid. `hips`: how far they are from their place. `torso` and `head`: how they lean, whatever is below them; more is
    backwards. `near`, `far`: (x, height, turn) of each foot. `hand_*`: where it is, from its shoulder. `holds`: where the weapon
    points. `grip`: how far from the near hand the far one takes it."""
    rest = c.plane["hips"][1]
    pose = {**more, "root": (hips[0], rest[1] + hips[1]), "hips": turn, "torso": torso - turn, "chest": chest, "head": head - torso - chest}
    for l, (x, z, angle) in (("near", near), ("far", far)):
        # A foot that turns stands on its toes or its heel, not in the ground.
        sunk = min(rotate(p, -c.ankle, angle)[1] for p in c.sole)
        c.reach(pose, f"thigh_{l}", f"shin_{l}", (x, z - sunk), 1)
        pose[f"foot_{l}"] = 0.0
        pose[f"foot_{l}"] = shortest(angle - c.angles(pose)[f"foot_{l}"])
    for l, hand, aim, elbow in (("near", hand_near, holds, elbow_near), ("far", hand_far, holds_far, elbow_far)):
        if l == "far" and grip is not None:
            held = c.points(pose)["hand_near"][0]
            dx, dz = rotate(grip, 0.0, holds)
            x = held[0] + dx - (c.depths["hand_far"][0] - c.depths["hand_near"][0]) * SKEW
            c.reach(pose, "arm_far", "forearm_far", (x, held[1] + dz), elbow)
            c.aim(pose, "hand_far", holds)
            continue
        if hand is not None:
            shoulder = c.points(pose)[f"arm_{l}"][0]
            c.reach(pose, f"arm_{l}", f"forearm_{l}", (shoulder[0] + hand[0], shoulder[1] + hand[1]), elbow)
        if aim is not None:
            c.aim(pose, f"hand_{l}", aim)
    return pose


def walk(c, base, stride=6.5, lift=3.0, bounce=0.9, frames=8, hips=(0.0, 0.0), torso=-6.0, sway=2.0, **more):
    """Steps with weight: a foot is set down, the body falls on it and comes up again. `base` and `more`: arguments of `stance`; those of
    `more` may be functions of (time 0 to 1, swing -1 to 1)."""
    poses = []
    for n in range(frames):
        t, feet = n / frames, {}
        for l, offset in (("near", 0.0), ("far", 0.5)):
            p = (t + offset) % 1.0
            if p < 0.5:  # it stands, and goes back as fast as the ground
                a = p / 0.5
                feet[l] = (stride * (1 - 2 * a), 0.0, 14 * max(0.0, 1 - a * 5) - 26 * max(0.0, (a - 0.72) / 0.28))
            else:
                a = (p - 0.5) / 0.5
                smooth = (1 - math.cos(math.pi * a)) / 2
                feet[l] = (stride * (2 * smooth - 1), lift * math.sin(math.pi * a) ** 0.8, -34 * (1 - a) ** 1.5 + 14 * a ** 3)
        fall = math.cos(2 * math.pi * ((t * 2) % 1.0 - 0.18))
        swing = math.sin(2 * math.pi * t)
        words = {k: x(t, swing) if callable(x) else x for k, x in more.items()}
        poses.append(stance(c, **{**base, "hips": (hips[0], hips[1] - bounce * fall), "torso": torso + sway * fall, **feet, **words}))
    return poses


# ---- a limb without joints ----

def tentacle(c, pose, bones, tip, side):
    """Bring the end of many `bones` to `tip`: what is too long bends to one `side` (1 or -1), what is too short stretches."""
    a, b = complex(*c.points(pose)[bones[0]][0]), complex(*tip)
    long = [math.dist(*c.plane[bone][1:]) for bone in bones]
    whole, straight = sum(long), max(abs(b - a), 0.01)

    def arc(bow):
        middle = (a + b) / 2 + 2 * bow * 1j * (b - a) / straight
        return [(1 - t) ** 2 * a + 2 * t * (1 - t) * middle + t * t * b for t in (k / 24 for k in range(25))]

    def length(line):
        return sum(abs(q - p) for p, q in zip(line, line[1:]))

    low, high = 0.0, whole
    for _ in range(18 if straight < whole else 0):
        bow = (low + high) / 2
        low, high = (bow, high) if length(arc(side * bow)) < whole else (low, bow)
    line = arc(side * high if straight < whole else 0.0)
    total, knots, gone, j = length(line), [a], 0.0, 0
    for k in range(1, len(bones) + 1):
        want = total * k / len(bones)
        while j < len(line) - 2 and gone + abs(line[j + 1] - line[j]) < want:
            gone += abs(line[j + 1] - line[j])
            j += 1
        step = abs(line[j + 1] - line[j])
        knots.append(line[j] + (line[j + 1] - line[j]) * ((want - gone) / step if step else 0.0))
    pose.setdefault("scale", {})
    for bone, l, p, q in zip(bones, long, knots, knots[1:]):
        c.aim(pose, bone, math.degrees(cmath.phase(q - p)))
        pose["scale"][bone] = (min(1.0, math.sqrt(whole / straight)), abs(q - p) / l)


# ---- drawings between poses ----

WHOLE = ("pin", "visible")


def mix(a, b, t):
    """The pose between `a` (0) and `b` (1)."""
    pose = {k: v for k, v in (a if t < 0.5 else b).items() if k in WHOLE}
    for key in {**a, **b}:
        if key in WHOLE:
            continue
        if key == "scale":
            one, two = a.get(key, {}), b.get(key, {})
            pose[key] = {n: tuple(x + (y - x) * t for x, y in zip(one.get(n, (1.0, 1.0)), two.get(n, (1.0, 1.0)))) for n in {**one, **two}}
        elif key == "root":
            pose[key] = tuple(x + (y - x) * t for x, y in zip(a.get(key, b[key]) if key in b else a[key], b.get(key, a.get(key))))
        else:
            pose[key] = a.get(key, 0.0) + shortest(b.get(key, 0.0) - a.get(key, 0.0)) * t
    return pose


def blow(start, keys):
    """Twelve drawings from six poses: two to wind up, two that hit, two to recover. There is little between wind-up and hit: speed is a gap."""
    p1, p2, a1, a2, r1, r2 = keys
    return [mix(start, p1, 0.55), p1, mix(p1, p2, 0.65), p2, mix(p2, a1, 0.7), a1, mix(a1, a2, 0.6), a2, mix(a2, r1, 0.5), r1, mix(r1, r2, 0.45), r2]
