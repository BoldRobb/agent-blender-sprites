"""A dead king with a sword as long as himself: bare bones, plate, a torn cloak, and green fire that only some moves show.

blender -b -P examples/bone_king.py -- build/bone_king
"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / "skills/blender-sprites/scripts"))

from creature import Creature, rotate, run  # noqa: E402
from effects import bolt, puffs, show, stages, star, streaks, wave  # noqa: E402
from poses import SIDES, blow, humanoid, mix, stance, walk  # noqa: E402

RAMPS = {
    "bone": ["#33273a", "#66525a", "#9c8576", "#cdb794", "#eee0bc", "#fffbea"],
    "steel": ["#10101e", "#23243a", "#3d4160", "#626a8e", "#99a5c2", "#e2edf8"],
    "gold": ["#33191f", "#6b3a26", "#ab6c2e", "#dfa744", "#ffdf85", "#fffbd8"],
    "cloak": ["#130a1f", "#291236", "#481c4f", "#702a63", "#a14474", "#dd7c8f"],
    "lining": ["#0c0914", "#171022", "#261935", "#38244b", "#523466"],
    "leather": ["#1a1019", "#33202a", "#573838", "#86574a", "#ba8767"],
    "dark": ["#07060d", "#07060d", "#131020", "#131020"],
    "soul": ["#0f8a6a", "#24c98a", "#6cf5a8", "#c8ffd2", "#ffffff"],
    "trail": ["#12775f"] * 4, "glare": ["#35d995"] * 4, "flash": ["#dcffe0"] * 4,
    "gem": ["#7d0f35", "#d42a52", "#ff7d86", "#ffffff"],
}
K = 3.0


def bone_king():
    c = Creature("bone_king", (300, 240), RAMPS, ground=8, center_x=22)
    c.glowing = ("soul", "gem", "trail", "glare", "flash")
    c.wear = 0.17
    c.textures = {"steel": ("scratches", 1.0, 0.45), "bone": ("cracks", 5.0, 0.35), "cloak": ("grain", 1.6, 0.16)}
    c.ankle, c.sole = 2.2 * K, (-1.6 * K, 3.8 * K)
    bones, v = humanoid(K, shoulder=5.4, hip=2.5)
    c.chain(bones, "cloak", "chest", [v(*p) for p in ((-2.2, 0, 26.6), (-4.6, 0, 22), (-6.4, 0, 17), (-8.0, 0, 12), (-9.8, 0, 7), (-12.4, 0, 3), (-16, 0, 1.4))], stiffness=0.035, gravity=(0, -0.16), limits=(-85, 30), floor=13)
    c.chain(bones, "tabard", "hips", [v(*p) for p in ((3.0, -1.2, 16.4), (3.8, -1.4, 12), (3.9, -1.4, 7.6), (3.4, -1.4, 4))], stiffness=0.04, gravity=(0, -0.16), limits=(-45, 80), floor=2)
    for n in ("a", "b", "c"):
        bones[f"soul_{n}"] = ("hand_near", v(8, -5.5, 16), v(20, -5.5, 16))
        bones[f"fire_{n}"] = ("hips", v(0, -5, 8), v(0, -5, 16))
    for n in ("arc", "arc_late"):
        bones[n] = ("hips", v(0, -6.5, 20), v(8, -6.5, 20))
    eyes = stages(bones, "eyes", "head", v(3.2, -2.6, 30.7), 4)
    charge = stages(bones, "charge", "hand_near", v(22, -7, 16), 3)
    spray = stages(bones, "spray", "hand_near", v(38, -7, 16), 3)
    ghosts, rise = stages(bones, "ghosts", "hips", v(0, -4, 0), 8), stages(bones, "rise", "hips", v(0, -4, 0), 4)
    crackle = stages(bones, "crackle", "hand_near", v(38, -7, 16), 3)
    c.skeleton(bones)
    c.loose = ("hand_near",)
    c.hidden = ("arc", "arc_late", *(f"{w}_{n}" for w in ("soul", "fire") for n in "abc"), *eyes, *charge, *spray, *ghosts, *rise, *crackle)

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

    def plate(bone, outline, y, *rest, ridge=None, thick=0.5, **more):
        c.plate(bone, [(px * K, pz * K) for px, pz in outline], y * K, *rest, thick=thick * K, ridge=ridge and [(px * K, pz * K) for px, pz in ridge], **more)

    # ---- hips and legs ----
    ball("hips", (0, 0, 16.4), (2.6, 2.6, 1.7), "bone", "pelvis")
    ring("hips", (0.1, 0, 17.4), 3.3, 0.55, "leather", "belt", weight=1.6)
    plated("hips", (3.2, -1.6, 17.3), (1.2, 1.5, 1.5), "gold", "buckle", weight=2.0)
    ball("hips", (4.0, -2.2, 17.3), (0.55, 0.5, 0.7), "gem", "buckle_gem", weight=3.0)
    for l, s in SIDES:
        y = s * 2.5
        limb(f"thigh_{l}", (0.1, y, 15.2), (0.9, y, 9.2), 1.05, 0.8, "bone", f"femur_{l}")
        ball(f"thigh_{l}", (0.9, y, 9.0), (1.25, 1.1, 1.0), "bone", f"knee_{l}", weight=1.1)
        for i in range(3):  # tassets
            plated("hips", (0.5 + 0.35 * i, s * (3.3 + 0.12 * i), 15.6 - 1.7 * i), (2.5 - 0.2 * i, 1.0, 1.35), "steel", f"tasset_{i}_{l}", tilt=6, weight=1.25)
            ring("hips", (0.5 + 0.35 * i, s * (3.4 + 0.12 * i), 14.7 - 1.7 * i), 2.1 - 0.2 * i, 0.16, "gold", f"tasset_rim_{i}_{l}", squash=0.42, weight=1.7)
        limb(f"shin_{l}", (0.8, y, 8.4), (-0.1, y, 2.6), 1.55, 1.2, "steel", f"greave_{l}", smooth=False, weight=1.15)
        plated(f"shin_{l}", (1.8, y + s * 0.2, 9.0), (1.55, 1.6, 1.8), "steel", f"poleyn_{l}", weight=1.4)
        spike(f"shin_{l}", (2.8, y, 9.4), (5.0, y, 11.6), 0.8, "gold", f"poleyn_spike_{l}", sides=5, weight=1.7)
        ring(f"shin_{l}", (0.0, y, 3.4), 1.5, 0.28, "gold", f"greave_rim_{l}", weight=1.7)
        for dz in (0, 1.8, 3.6):
            limb(f"shin_{l}", (1.7 - dz * 0.12, y - 0.9, 7.4 - dz), (2.0 - dz * 0.12, y + 0.9, 7.4 - dz), 0.32, 0.32, "steel", f"greave_band_{l}", weight=1.5)
        limb(f"foot_{l}", (-0.9, y, 1.5), (2.0, y, 1.3), 1.5, 1.25, "steel", f"boot_{l}", smooth=False, flat=1.1)
        for k in range(3):
            plated(f"foot_{l}", (1.0 + 1.1 * k, y, 1.35 - 0.12 * k), (1.0, 1.45 - 0.15 * k, 1.1 - 0.15 * k), "steel", f"boot_{k % 2}_{l}", sides=6, rows=4, weight=1.3)
        spike(f"foot_{l}", (3.4, y, 0.9), (6.0, y, 1.5), 0.75, "steel", f"boot_tip_{l}", weight=1.4)
    # ---- spine and ribs, with a fire inside ----
    for i in range(6):
        t = i / 5
        ball("torso" if i < 4 else "chest", (0.1 - 0.7 * math.sin(math.pi * t), 0, 17.8 + 5.4 * t), (1.0, 0.95, 0.52), "bone", f"vertebra_{i % 2}", weight=1.2)
    ball("chest", (0.9, 0.4, 23.6), (2.5, 2.4, 2.9), "dark", "hollow", weight=0.8)
    ball("chest", (1.2, -1.3, 23.4), (1.15, 0.9, 1.4), "soul", "ember", weight=1.5)
    for i in range(5):
        z, r = 21.2 + 1.18 * i, 2.85 + 0.75 * math.sin(math.pi * (0.25 + 0.16 * i))
        ring("chest", (0.8, 0, z), r, 0.36, "bone", f"rib_{i}", axis=(0.30, 0, 1), squash=0.92, weight=1.5)
    limb("chest", (3.9, -0.5, 21.6), (4.2, -0.4, 25.8), 0.55, 0.7, "bone", "sternum", weight=1.5)
    # Collar and mantle
    ring("chest", (0.7, 0, 27.0), 3.0, 0.9, "steel", "gorget", axis=(0.12, 0, 1), weight=1.4)
    ring("chest", (0.7, 0, 27.7), 2.7, 0.3, "gold", "gorget_rim", axis=(0.12, 0, 1), weight=1.8)
    limb("chest", (-0.8, -5.0, 26.6), (3.6, -1.8, 25.0), 0.34, 0.34, "gold", "chain", weight=1.9)
    ball("chest", (4.0, -1.6, 24.8), (1.0, 0.8, 1.0), "gold", "clasp", weight=2.1)
    ball("chest", (4.6, -2.2, 24.8), (0.5, 0.5, 0.55), "gem", "clasp_gem", weight=3.0)
    # ---- skull and crown ----
    limb("head", (0.4, 0, 27.4), (0.6, 0, 29), 0.75, 0.75, "bone", "neck")
    ball("head", (0.9, 0, 31.2), (2.9, 2.45, 2.6), "bone", "skull", tilt=-6, weight=1.1)
    limb("head", (2.0, 0, 29.9), (3.3, 0, 29.3), 1.6, 1.15, "bone", "face", weight=1.15)
    limb("head", (1.5, -2.0, 29.9), (3.6, -1.2, 29.5), 0.62, 0.45, "bone", "cheek", weight=1.6)
    limb("head", (2.0, -2.1, 32.0), (4.0, -1.2, 31.4), 0.55, 0.45, "bone", "brow", weight=1.7)
    ball("head", (2.9, -1.9, 30.7), (0.95, 0.7, 0.85), "dark", "socket", weight=2.2)
    ball("head", (3.75, 0.5, 30.7), (0.6, 0.7, 0.8), "dark", "socket", weight=2.2)
    ball("head", (3.1, -2.5, 30.7), (0.5, 0.4, 0.42), "soul", "eye", weight=4.5)
    ball("head", (4.0, 0.0, 30.7), (0.34, 0.4, 0.4), "soul", "eye_far", weight=4.0)
    ball("head", (4.1, -0.7, 29.9), (0.4, 0.45, 0.5), "dark", "nose", weight=2.2)
    limb("head", (0.4, -1.0, 28.6), (3.5, -0.5, 27.6), 0.85, 0.85, "bone", "mandible", weight=1.2)
    limb("head", (1.8, -1.6, 28.7), (4.3, -0.9, 28.4), 0.36, 0.34, "dark", "bite", weight=1.8)
    for k in range(5):
        limb("head", (2.2 + 0.5 * k, -1.75 + 0.12 * k, 29.05 - 0.05 * k), (2.2 + 0.5 * k, -1.75 + 0.12 * k, 28.3 - 0.05 * k), 0.17, 0.17, "bone", "teeth", weight=2.6)
    ring("head", (0.8, 0, 32.7), 2.75, 0.5, "gold", "crown", axis=(-0.10, 0, 1), sides=18, weight=1.8)
    for k in range(9):
        a = 2 * math.pi * k / 9 + 0.35
        px, py = 0.7 + 2.7 * math.cos(a), 2.7 * math.sin(a)
        high = 3.7 if k % 3 == 0 else 2.6
        spike("head", (px, py, 32.8), (px * 1.12 - 0.2, py * 1.18, 32.8 + high), 0.62, "gold", f"crown_{k % 2}", sides=4, weight=1.8)
        if py < 0:
            ball("head", (px + 0.12 * math.cos(a), py * 1.14, 32.75), (0.34, 0.34, 0.38), "gem", "crown_gem", weight=3.2)
    # ---- arms ----
    for l, s in SIDES:
        y, deep = s * 5.4, -5.5 if s < 0 else 2.4
        limb(f"arm_{l}", (0.4, y, 25.0), (-0.6, y * 1.06, 19.8), 0.95, 0.75, "bone", f"humerus_{l}")
        ball(f"forearm_{l}", (-0.6, y * 1.06, 19.6), (1.0, 1.0, 1.0), "bone", f"elbow_{l}", weight=1.2)
        for d in (-0.45, 0.45):
            limb(f"forearm_{l}", (-0.5, y * 1.05 + d * 0.6, 19.4 + d), (1.6, deep * 1.02 + d * 0.6, 17.3 + d), 0.48, 0.42, "bone", f"radius_{l}{d}")
        limb(f"forearm_{l}", (1.0, deep * 1.02, 18.0), (3.0, deep, 16.4), 1.75, 1.2, "steel", f"gauntlet_{l}", smooth=False, weight=1.25)
        ring(f"forearm_{l}", (0.9, deep * 1.02, 18.1), 1.75, 0.3, "gold", f"gauntlet_rim_{l}", axis=(1, 0, -0.8), weight=1.8)
        spike(f"forearm_{l}", (1.0, deep, 18.8), (-1.4, deep, 21.4), 0.75, "steel", f"gauntlet_spike_{l}", weight=1.5)
        ball(f"hand_{l}", (3.6, deep, 16), (1.35, 1.35, 1.35), "steel", f"fist_{l}", weight=1.6)
        for k in range(4):
            limb(f"hand_{l}", (2.8 + 0.55 * k, deep - 1.2, 16.8), (2.8 + 0.55 * k, deep - 1.2, 15.2), 0.33, 0.33, "steel", f"finger_{k % 2}_{l}", weight=2.1)
        # Pauldron: four plates like the tail of a crab, and a crown of spikes
        for i in range(4):
            r = 3.5 - 0.42 * i
            plated(f"arm_{l}", (0.3 - 0.15 * i, y + s * (0.9 - 0.12 * i), 26.0 - 1.45 * i), (r, r * 0.86, 1.65), "steel", f"pauldron_{i}_{l}", tilt=8, sides=10, rows=6, weight=1.3)
            ring(f"arm_{l}", (0.3 - 0.15 * i, y + s * (0.95 - 0.12 * i), 25.1 - 1.45 * i), r * 0.94, 0.2, "gold", f"pauldron_rim_{i}_{l}", axis=(-0.14, 0, 1), squash=0.86, weight=1.8)
        for dx, dz, long in ((-2.0, 1.0, 3.8), (0.1, 1.5, 4.6), (2.2, 1.0, 3.6)):
            tuft(f"arm_{l}", (0.3 + dx, y + s * 0.8, 26.4 + dz * 0.4), (0.3 + dx * 1.7, y + s * 1.8, 26.4 + dz + long), 0.8, "bone", f"pauldron_spike{dx}_{l}", curve=-0.1 * dx, weight=1.6)
        ball(f"arm_{l}", (0.6, y + s * 3.4, 25.4), (1.15, 0.7, 1.3), "bone", f"badge_{l}", weight=1.9)
        for dx in (-0.45, 0.5):
            ball(f"arm_{l}", (0.6 + dx, y + s * 3.95, 25.6), (0.36, 0.3, 0.42), "dark", f"badge_eye_{l}", weight=3.0)
    # ---- cloth ----
    c.cloth("cloak", [(a * K, b * K) for a, b in ((-1.6, 5.4), (-1.4, 3.0), (-0.6, 0.6), (0.4, -2.0), (1.4, -4.2), (2.4, -6.0))],
            [(a * K, b * K) for a, b in ((-5.0, 7.0), (-3.0, 4.2), (-0.8, 1.0), (1.4, -2.4), (3.6, -5.4), (6.0, -8.0))], "cloak", "cloak", torn=(0.02, 0.15, 0.0, 0.20, 0.05, 0.13), fold=1.7, rows=3)
    c.cloth("cloak", [(a * K, b * K) for a, b in ((-1.0, 5.6), (0.2, 1.4), (1.2, -2.6))], [(a * K, b * K) for a, b in ((-3.0, 7.0), (0.4, 1.8), (3.8, -4.6))], "lining", "lining", torn=(0.10, 0.02, 0.14), fold=1.2, weight=0.7)
    ring("chest", (-1.4, 0, 26.4), 4.7, 0.9, "cloak", "mantle", axis=(-0.35, 0, 1), squash=1.25, weight=1.2)
    c.cloth("tabard", [(a * K, b * K) for a, b in ((-0.6, -1.5), (0.0, -0.4), (0.2, 1.0), (-0.2, 2.6))], [(a * K, b * K) for a, b in ((-1.4, -2.0), (0.0, -0.8), (0.5, 1.2), (0.0, 3.2))], "cloak", "tabard", torn=(0.12, 0.0, 0.2, 0.08), fold=0.8, weight=1.3)
    # ---- the sword, along the hand ----
    y = -5.5
    limb("hand_near", (-5.0, y, 16), (5.0, y, 16), 0.55, 0.55, "leather", "grip", weight=1.5)
    for k in range(5):
        ring("hand_near", (-4.4 + 1.5 * k, y, 16), 0.6, 0.18, "gold", "grip_wire", axis=(1, 0, 0.3), sides=8, weight=1.8)
    ball("hand_near", (-5.8, y, 16), (1.1, 1.0, 1.1), "gold", "pommel", weight=1.9)
    ball("hand_near", (-5.9, y - 0.9, 16), (0.55, 0.4, 0.55), "gem", "pommel_gem", weight=3.0)
    plate("hand_near", [(5.0, 14.4), (5.0, 17.6), (6.0, 21.6), (7.0, 18.6), (8.2, 17.4), (8.2, 14.6), (7.0, 13.4), (6.0, 10.4)], y - 0.6, "gold", "guard", ridge=[(6.0, 11.6), (6.6, 16), (6.0, 20.4)], thick=0.9, weight=1.9)
    ball("hand_near", (6.6, y - 1.5, 16), (0.95, 0.6, 1.05), "bone", "guard_skull", weight=2.4)
    for dx in (-0.35, 0.4):
        ball("hand_near", (6.6 + dx, y - 2.0, 16.2), (0.28, 0.3, 0.34), "soul", "guard_eyes", weight=4.0)
    edge = [(7.6, 13.4), (7.6, 18.6), (13, 18.3), (14.4, 19.8), (16.6, 18.2), (24, 18.0), (25.6, 19.4), (27.6, 17.9), (35, 17.4), (40.5, 15.2), (34, 14.0), (26, 14.0), (24.4, 12.7), (22.4, 13.9), (15.4, 13.8), (13.4, 12.3), (12, 13.6)]
    plate("hand_near", edge, y - 0.1, "steel", "blade", ridge=[(8.4, 16), (20, 16), (32, 15.8), (38.4, 15.4)], thick=0.75, weight=1.7)
    limb("hand_near", (9.6, y - 1.0, 16), (33, y - 0.95, 15.8), 0.46, 0.34, "dark", "fuller", weight=1.9)
    for k in range(8):
        px = 11 + 2.7 * k
        limb("hand_near", (px, y - 1.35, 15.3), (px + (0.9 if k % 2 else -0.3), y - 1.35, 16.7), 0.24, 0.24, "soul", "runes", weight=3.0)
        limb("hand_near", (px - 0.1, y - 1.35, 16.0), (px + 1.0, y - 1.35, 16.0 + (0.6 if k % 3 else -0.6)), 0.22, 0.22, "soul", "runes", weight=3.0)
    # ---- green fire on the blade, and out of the ground ----
    for n, seed in (("a", 0.0), ("b", 1.3), ("c", 2.6)):
        for k in range(15):
            px = 8 + 2.2 * k
            long = 3.0 + 2.4 * math.sin(seed * 2 + k * 1.7)
            side = 1 if k % 3 else -1
            tuft(f"soul_{n}", (px, y + 0.6, 16 + side * 1.2), (px - 3.2 - long * 0.5, y + 0.8, 16 + side * (3.0 + long)), 1.0, "soul", f"wisp_{n}{k % 3}", curve=0.25 * side, flat=0.5, weight=1.4)
        for k in range(13):
            px = -21 + 3.5 * k + 0.8 * math.sin(seed + k)
            high = (6 + 5 * abs(math.sin(seed * 1.9 + k * 1.3))) * (1.0 - 0.5 * abs(k - 6) / 6 + 0.35 * (k in (1, 11)))
            depth = -8.0 if k % 2 else 5.0
            tuft(f"fire_{n}", (px, depth, 0.0), (px + 1.6 * math.sin(seed + k * 2), depth, high * 1.3), 1.9, "soul", f"flame_{n}{k % 3}" + ("" if k % 2 else "_far"), curve=0.2 * math.sin(seed * 3 + k), flat=0.5, weight=1.3)
            ball(f"fire_{n}", (px + 2.0 * math.sin(k * 2.2 + seed), depth, high * 1.5 + 3 + 2 * math.sin(k + seed)), (0.4, 0.3, 0.5), "soul", f"mote_{n}{k % 2}", weight=2.0)
    # The path of the sword: three crescents of light, the hottest one outside and in front
    for bone, start, end, reach in (("arc", 150, 22, 10), ("arc_late", 66, -16, 6)):
        for n, (part, material) in enumerate(((1.0, "trail"), (0.62, "glare"), (0.24, "flash"))):
            outer, inner = [], []
            for k in range(25):
                t = k / 24
                a, wide = start + (end - start) * t, part * reach * K * 0.5 * t ** 1.3 * (1 - max(0, t - 0.93) / 0.07 * 0.8)
                for line, far in ((outer, 37 * K / 3 * 3.02), (inner, 37 * K / 3 * 3.02 - wide)):
                    dx, dz = rotate(far, 0, a)
                    line.append((7 * K / 3 + dx, 21 * K + dz))
            plate_at = [(px, pz) for px, pz in outer + inner[::-1][1:-1]]
            c.plate(bone, plate_at, y * K + 6 - 1.5 * n, material, f"{bone}_{n}", thick=0.4, weight=0.9)

    # ---- eyes that burn, and what the sword calls ----
    for i, bone in enumerate(eyes):
        for px, py, pz, long in ((3.0, -2.9, 30.8, 1.0), (3.9, -0.8, 30.8, 0.7)):
            up = 0.9 * math.sin(i * 1.7)
            c.tuft(bone, v(px, py, pz), v(px - (2.6 + 0.6 * math.cos(i * 2.1)) * long, py - 0.4, pz + (2.1 + up) * long), 0.40 * K, "soul", f"{bone}_{px}", curve=0.25 - 0.12 * (i % 3), flat=0.6, weight=2.2)
    for i, bone in enumerate(charge):  # souls go into the blade
        for k in range(6):
            at = v(11 + 5 * k, -7.5, 16)
            streaks(c, bone, at, (34 - 9 * i) * 0.8, (20 - 7 * i) * 0.8, "soul", f"{bone}{k % 2}", 3, arc=(35, 145) if (k + i) % 2 else (215, 325), r=0.9 + 0.15 * i, seed=k + 10 * i)
        star(c, bone, v(40, -8, 15.4), 7 + 5 * i, "soul", f"{bone}_tip", points=4, inner=0.18, turn=45 * (i % 2), seed=i, weight=2.0)
    for i, bone in enumerate(spray):
        star(c, bone, v(37, -9, 15.4), 21 - 6 * i, "flash" if i == 0 else "soul", f"{bone}_star", points=9, inner=0.24, seed=3 + i, weight=2.0)
        streaks(c, bone, v(36, -8, 15.4), 14 + 11 * i, 27 + 15 * i, "soul", bone, 15, arc=(-105, 105), r=1.1 - 0.15 * i, seed=5 + i)
    for i, bone in enumerate(ghosts):  # skulls with a tail of fire, each on its own way up
        for k, (px, first, side) in enumerate(((-20, 0, 1), (-11, 3, -1), (13, 1, 1), (22, 4, -1), (28, 2, 1))):
            t = i - first
            if not 0 <= t < 5:
                continue
            x0, z0 = px + side * 1.7 * math.sin(t * 1.1), 6 + 7.2 * t
            size = (0.75, 1.0, 1.0, 0.85, 0.55)[t]
            ball(bone, (x0, -8, z0), (2.3 * size, 1.4, 2.2 * size), "soul", f"{bone}_{k}", weight=1.6)
            ball(bone, (x0 + 0.5 * size, -8, z0 - 1.7 * size), (1.4 * size, 1.2, 1.1 * size), "soul", f"{bone}_{k}", weight=1.6)
            for dx in (-0.35, 1.15):
                ball(bone, (x0 + dx * size, -9.4, z0 + 0.1), (0.52 * size, 0.4, 0.68 * size), "dark", f"{bone}_{k}_eyes", weight=3.0)
            for d in (-0.9, 0.3, 1.2):
                tuft(bone, (x0 + d * size, -7.8, z0 - 1.6 * size), (x0 + d * size - side * 1.6 * math.sin(t + d), -7.8, z0 - (6.5 - abs(d)) * size), 0.8 * size, "soul", f"{bone}_{k}_tail", curve=0.3 * side, weight=1.3)
    for i, bone in enumerate(rise):  # the ring on the ground, and light that shoots up along it
        far = (9 + 7 * i) * K
        wave(c, bone, (0, -34, 3), far, 5.5 - i, "glare", f"{bone}_front", arc=(182, 358), squash=0.16, weight=1.2)
        for k in range(9):
            a = math.radians(188 + 21 * k)
            px = far * math.cos(a)
            c.spike(bone, (px, -33, 1 + far * math.sin(a) * 0.10), (px, -33, (12 + 9 * abs(math.sin(k * 2.2 + i))) * (1.5 - 0.25 * i)), 1.0, "soul", f"{bone}_{k % 2}", sides=4, weight=1.4)
    for i, bone in enumerate(crackle):
        for k in range(3):
            bolt(c, bone, v(39 - 4 * k, -8.5, 15.6), v(24 - 9 * k + 2 * i, -8.5, 16 + (7 + 2 * k) * (1 if (k + i) % 2 else -1)), "soul", f"{bone}{k}", r=0.9, seed=i * 7 + k)
        star(c, bone, v(40.5, -9, 15.3), 14 + 3 * (i % 2), "flash", f"{bone}_star", points=8, inner=0.2, turn=20 * i, seed=40 + i, weight=2.0)

    # ---- how he moves ----
    H = lambda px, pz: (px * K, pz * K)
    F = lambda px, pz=0.0, turn=0.0: (px * K, pz * K, turn)
    guard = dict(near=F(-5.2), far=F(5.0), torso=-6, head=-2, hand_near=H(1.2, -8.6), holds=-24, grip=-3.6 * K)

    def quiet(s):
        return stance(c, **{**guard, "hips": H(0, -1.0 - 0.45 * s), "torso": -6 - 2.0 * s, "chest": 1.0 * s, "head": -2 + 2.0 * s, "hand_near": H(1.2 - 0.1 * s, -8.6 - 0.35 * s), "holds": -24 + 1.2 * s})

    idle = [quiet(0.5 - 0.5 * math.cos(2 * math.pi * i / 8)) for i in range(8)]
    burning = lambda poses: show(poses, {i: eyes[i % 4 : i % 4 + 1] for i in range(len(poses))}) or poses
    c.animate("idle", burning(list(idle)), [9] * 8, loop=True, wind=(-0.035, 0))
    c.animate("walk", burning(walk(c, {"head": -2, "grip": -3.6 * K}, stride=6.6 * K, lift=2.4 * K, bounce=0.8 * K, hips=H(0, -1.0), torso=-9, sway=2.4,
                           hand_near=lambda t, s: H(1.0 + 0.8 * s, -8.5), holds=lambda t, s: -22 + 3 * s)), [8] * 8, loop=True, wind=(-0.13, 0))
    keys = [
        stance(c, hips=H(-1.6, -0.6), torso=8, chest=4, head=2, near=F(-6.4), far=F(4.4), hand_near=H(0.8, 3.4), holds=118, grip=-3.6 * K),
        stance(c, hips=H(-3.4, -1.4), torso=17, chest=8, head=2, near=F(-7.4), far=F(3.2, 2.0, 16), hand_near=H(-2.0, 6.2), holds=158, grip=-3.4 * K),
        stance(c, hips=H(3.4, -2.6), torso=-16, chest=-6, head=-4, near=F(-7.2, 0, -20), far=F(10.6), hand_near=H(7.0, 1.8), holds=26, grip=-3.6 * K, visible=("arc", "soul_a")),
        stance(c, hips=H(5.2, -4.6), torso=-32, chest=-9, head=-14, near=F(-7.6, 0, -34), far=F(12), hand_near=H(7.2, -4.6), holds=-9, grip=-3.6 * K, visible=("arc_late", "soul_b")),
        stance(c, hips=H(4.8, -4.6), torso=-31, chest=-9, head=-12, near=F(-7.4, 0, -30), far=F(12), hand_near=H(6.0, -5.6), holds=-10, grip=-3.6 * K, visible=("soul_c",)),
        stance(c, hips=H(1.8, -2.4), torso=-15, chest=-3, head=-5, near=F(-6.0), far=F(7.4), hand_near=H(2.6, -7.6), holds=-20, grip=-3.6 * K),
    ]
    strike = blow(idle[0], keys)
    strike[6] = {**strike[6], "visible": ("soul_b",)}
    show(strike, {1: charge[:1], 2: charge[1:2], 3: charge[2:], 6: spray[:1], 7: spray[1:2], 8: spray[2:]})
    c.animate("cleave", burning(strike), [5, 6, 5, 12, 2, 3, 3, 4, 8, 8, 6, 6], start=idle[0])
    lift = stance(c, hips=H(-0.6, -0.2), torso=3, chest=3, head=14, near=F(-5.4), far=F(4.6), hand_near=H(4.6, 1.2), holds=88, hand_far=H(-3.0, -3.0), holds_far=40)
    top = [stance(c, hips=H(-1.0, 0.3), torso=7, chest=5, head=20, near=F(-5.6), far=F(4.6), hand_near=H(3.8, 7.2 + 0.2 * (i % 2)), holds=91 + (i % 2), hand_far=H(-5.6, 2.8), holds_far=70, visible=(f"soul_{'abc'[i % 3]}", f"fire_{'abc'[i % 3]}")) for i in range(7)]
    for pose, size in zip(top, (0.35, 0.8, 1.1, 1.0, 1.08, 0.85, 0.45)):
        pose["scale"] = {f"fire_{n}": (1.0, size) for n in "abc"}
    call = [mix(idle[0], lift, 0.5), lift, mix(lift, top[0], 0.6), *top, mix(top[-1], idle[0], 0.45), mix(top[-1], idle[0], 0.8)]
    show(call, {1: charge[:1], 2: charge[2:], **{i + 3: (ghosts[i], crackle[i % 3], *rise[i : i + 1]) for i in range(7)}, 10: ghosts[7:]})
    c.animate("raise", burning(call), [6, 7, 5, 5, 5, 5, 5, 5, 5, 5, 7, 7], start=idle[0])
    return c


if __name__ == "__main__":
    run(bone_king)
