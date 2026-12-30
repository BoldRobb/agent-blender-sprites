# Run inside promo.py: who does what, when and where. Every hit falls on a beat; there are two a second.

CARDS = [(8, "bone_king", "The Bone King", "El rey de huesos"), (12, "colossus", "The Colossus", "El coloso"), (16, "broodmother", "The Broodmother", "La madre de la nidada"),
         (20, "horseman", "The Hollow Rider", "El jinete hueco")]
FIRE, SOUL, ICE, AMBER, BLADE = ("#ff5a1f", "#ffc043", "#fffce0"), ("#24c98a", "#6cf5a8", "#ffffff"), ("#35a4f2", "#74dcff", "#ffffff"), ("#ff9a2a", "#ffd45e", "#fff4c8"), ("#ffc043", "#ffe98a", "#ffffff")
to = lambda name, clip, i: sprite(name).seconds(clip, i)  # from the start of a clip to its drawing `i`
HIT = json.loads((pathlib.Path(__file__).parent / "hits.json").read_text())  # creature -> clip -> drawings that land
land = lambda name, clip, second, i=0: (second - to(name, clip, HIT[name][clip][i]), clip)  # a clip that hits at that second

three = lambda second: [second - to("duelist", "combo", 13) + to("duelist", "combo", i) for i in HIT["duelist"]["combo"]]  # his cuts, the last one at that second


def dawn(t):
    """An eye, an outline, a breath; at the first beat it lights the whole wall."""
    x = 430
    room(stage, "ramparts", t, 0, 0.30 + 0.12 * smooth(t / 3) if t < 4 else 1.0)
    air(stage, t, "ember")
    fire = burn(t, 4.0, 4.0 + 0.42) + burn(t, 6.0, 6.42)
    actor(stage, "dragon", t, x, [land("dragon", "fire", 4.0), land("dragon", "fire", 6.0)] if t > 5 else [land("dragon", "fire", 4.0)], dark=1.0 if t < 4 else 0.0)
    if fire:
        stage.light(x + 300, 300, "#ff9a3c", 620, 1.9 * fire, 90)
        stage.light(x + 200, 300, "#ff5a1f", 420, 1.1 * fire, 60)
    for at in (4.0, 6.0):
        sparks(stage, t - at, x + 210, 265, FIRE, 60, 420, int(at), 0.25)
    before(stage, "ramparts", t)
    k = smooth((t - 1.75) / 1.7)
    if t < 4:
        f = lens(stage.finish((0.34, 0.30, 0.44), bloom=0.6), 2.6 - 1.6 * k, (x + 130) * (1 - k) + VW / 2 * k, 262 * (1 - k) + VH / 2 * k)
        return f * smooth(t / 0.5)
    f = lens(stage.finish((0.66, 0.60, 0.74)), 1 + 0.14 * (1 - smooth((t - 4) / 0.9)), 520, 300, hit(t - 4, 9, 0.6) + hit(t - 6, 7, 0.6), t)
    flash(f, t - 4, "#ffecbe")
    return f


def cathedral(t):
    """He walks up to the king, who swings; the dagger stops the sword on the beat, and the answer has three cuts."""
    cam = glide(t, (8, -70), (12, 40))
    king = glide(t, (8, 690), (9.0, 640), (10.55, 640), (10.75, 668), (11.2, 676), (11.5, 706))
    hero = glide(t, (8, 40), (9.35, 372, "line"), (10.0, 372), (10.12, 340), (10.4, 350), (10.62, 520), (12, 560))
    room(stage, "cathedral", t, cam)
    air(stage, t, "dust")
    cuts = three(11.5)
    white = max((burn(t, c, c + 0.09) for c in cuts), default=0) * 0.7
    actor(stage, "bone_king", t, king, [(8, "walk"), land("bone_king", "cleave", 10.0), (10.72, "idle"), land("bone_king", "raise", 11.75)], flip=True, white=white)
    actor(stage, "duelist", t, hero, [(8, "run"), (9.35, "idle"), land("duelist", "parry", 10.0), land("duelist", "combo", 11.5, 2)])
    stage.light(king - 60, 330, "#4dffb0", 300, 0.55 + 0.9 * burn(t, 9.4, 10.3) + 1.3 * burn(t, 11.4, 12.2), 70)
    stage.light(390, 330, "#fff0c0", 420, 2.2 * burn(t, 9.98, 10.14), 60)
    for i, c in enumerate(cuts):
        stage.light(king - 50, 340, "#ffc860", 330, 1.6 * burn(t, c, c + 0.12), 60)
        sparks(stage, t - c, king - 40, 330 - 30 * i, BLADE + SOUL, 40, 330, i)
    sparks(stage, t - 10.0, 392, 335, BLADE + SOUL, 70, 430, 5, 0.4)
    before(stage, "cathedral", t, cam)
    out = stage.finish((0.60, 0.60, 0.76))
    out = stage.mirror(out, GROUND + 2, t=t)
    near = 1 - smooth((t - 9.1) / 0.7)
    f = lens(out, 1.25 + 0.2 * near + 0.05 * hit(t - 10, 1, 0.3), glide(t, (8, 330), (9.5, 470), (12, 560)), 330, hit(t - 10, 10, 0.5) + sum(hit(t - c, 5, 0.25) for c in cuts), t)
    flash(f, t - 10, "#fff4d0")
    return f


def grotto(t):
    """The fists come down on the beat, he is already in the air, and comes down himself."""
    cam = glide(t, (12, 60), (16, -30))
    big_one = glide(t, (12, 740), (13.1, 640), (15.0, 640), (15.2, 664), (16, 668))
    hero = glide(t, (12, 180), (13.0, 330, "line"), (13.6, 400, "line"), (14.45, 505), (16, 480))
    up = leap(t, 13.55, 15.0, 215)
    room(stage, "grotto", t, cam)
    air(stage, t, "mote")
    actor(stage, "colossus", t, big_one, [(12, "walk"), land("colossus", "slam", 14.0), land("colossus", "slam", 16.1)], flip=True, white=0.7 * burn(t, 15.0, 15.1))
    plunge = land("duelist", "plunge", 15.0)
    actor(stage, "duelist", t, hero, [(12, "run"), (13.45, "jump"), (min(13.45 + sprite("duelist").seconds("jump"), plunge[0]), "fall"), plunge], up=up)
    ground = big_one - 126
    stage.light(ground, 430, "#58c4ff", 640, 2.0 * burn(t, 13.98, 14.35) + 0.7 * seen(t, 14.2, 14.9, 0.3), 80)
    stage.light(big_one, 160, "#58c4ff", 330, 0.8 + 1.0 * burn(t, 13.2, 13.9), 70)
    stage.light(hero, GROUND - 40, "#ffc860", 460, 1.9 * burn(t, 14.98, 15.2), 60)
    sparks(stage, t - 14.0, ground, 460, ICE, 80, 520, 1, 0.8)
    sparks(stage, t - 15.0, hero + 20, 455, BLADE, 60, 420, 4, 0.7)
    before(stage, "grotto", t, cam)
    out = stage.finish((0.60, 0.66, 0.78))
    f = lens(out, 1.22 - 0.12 * smooth((t - 13.4) / 0.4), glide(t, (12, 560), (13.4, 520), (16, 540)), 320, hit(t - 14, 16, 0.75) + hit(t - 15, 9, 0.5), t)
    flash(f, t - 14, "#c8f0ff")
    flash(f, t - 15, "#fff0c0")
    return f


def foundry(t):
    """She spits, he rolls under it, her blades miss, his do not."""
    cam = glide(t, (16, -80), (20, 50))
    she = glide(t, (16, 760), (16.7, 690), (18.5, 690), (18.8, 712), (20, 716))
    hero = glide(t, (16, 150), (16.9, 300, "line"), (17.0, 300), (17.45, 430), (17.78, 400), (18.15, 400), (18.5, 545), (20, 560))
    room(stage, "foundry", t, cam)
    air(stage, t, "ember")
    cuts = three(19.25)
    white = max(burn(t, c, c + 0.09) for c in cuts) * 0.7
    actor(stage, "broodmother", t, she, [(16, "walk"), land("broodmother", "spit", 17.0), land("broodmother", "strike", 18.0), (18.6, "idle"), land("broodmother", "scream", 19.5)], flip=True, white=white)
    actor(stage, "duelist", t, hero, [(16, "run"), (16.95, "roll"), (17.45, "idle"), land("duelist", "parry", 18.0), land("duelist", "combo", 19.25, 2)])
    stage.light(she + 70, 330, "#ffb03a", 420, 0.9 + 0.5 * burn(t, 16.6, 17.2) + 0.8 * burn(t, 19.4, 20.1), 80)
    stage.light(430, 380, "#fff0c0", 420, 2.0 * burn(t, 17.98, 18.14), 60)
    for i, c in enumerate(cuts):
        stage.light(she - 130, 350, "#ffc860", 330, 1.6 * burn(t, c, c + 0.12), 60)
        sparks(stage, t - c, she - 130, 380 - 20 * i, BLADE + AMBER, 40, 330, i + 3)
    sparks(stage, t - 18.0, 430, 380, BLADE, 70, 430, 7, 0.5)
    before(stage, "foundry", t, cam)
    f = lens(stage.finish((0.66, 0.60, 0.72)), 1.18 - 0.08 * smooth((t - 16.4) / 0.6), glide(t, (16, 480), (17.5, 500), (20, 560)), 320, hit(t - 17, 5) + hit(t - 18, 12, 0.6) + hit(t - 19.5, 6, 0.6), t)
    flash(f, t - 18, "#fff4d0")
    return f


def bridge(t):
    """He gallops through the whole picture, rears on the beat, and sweeps."""
    cam = glide(t, (20, 120), (21.4, -40), (24, -70))
    rider = glide(t, (20, 1290), (21.25, 660, "line"), (21.6, 618), (24, 600))
    hero = glide(t, (20, 260), (21.3, 240), (21.95, 240), (22.35, 170), (22.8, 200), (23.0, 262), (23.45, 400), (24, 380))
    up = leap(t, 21.75, 22.55, 120)
    room(stage, "ramparts", t, cam, 0.85)
    air(stage, t, "ember")
    actor(stage, "horseman", t, rider, [(20, "charge"), land("horseman", "rear", 22.0), land("horseman", "sweep", 23.0)], flip=True, white=0.6 * burn(t, 23.5, 23.6))
    actor(stage, "duelist", t, hero, [(20, "idle"), (21.7, "jump"), (22.15, "fall"), (22.55, "idle"), land("duelist", "parry", 23.0), land("duelist", "combo", 23.5, 0)], up=up)
    stage.light(rider + 190, 200, "#6fc8ff", 420, 0.7, 60)
    stage.light(rider - 150, 450, "#8fdcff", 600, 1.7 * burn(t, 21.98, 22.3), 45)
    stage.light(300, 340, "#e8f6ff", 420, 1.7 * burn(t, 22.98, 23.14), 60)
    stage.light(rider - 120, 330, "#ffc860", 330, 1.6 * burn(t, 23.5, 23.62), 60)
    sparks(stage, t - 22.0, rider - 130, 462, ICE, 80, 480, 2, 0.8)
    sparks(stage, t - 23.0, 310, 340, BLADE + ICE, 60, 430, 6, 0.4)
    sparks(stage, t - 23.5, rider - 110, 340, BLADE + ICE, 60, 400, 8, 0.4)
    before(stage, "ramparts", t, cam)
    f = lens(stage.finish((0.60, 0.56, 0.72), bloom=0.4), 1.10, glide(t, (20, 540), (22, 450), (24, 430)), 320, 2.5 * (t < 21.3) + hit(t - 22, 13, 0.6) + hit(t - 23, 9), t)
    flash(f, t - 22, "#d0f0ff")
    return f


# All around him, and the dragon above: name, x, turned around, blow
BAND = [("horseman", 95, False, "rear"), ("broodmother", 880, True, "scream"), ("bone_king", 268, False, "raise"), ("colossus", 706, True, "slam")]


def ring(t, plan, **more):
    dragon = sprite("dragon").at("fly", t)
    stage.put(dragon, 505, (305 if t < 42 else 305 + 45 * smooth((t - 42) / 0.8)) + 8 * math.sin(t * 2.5), **more)
    for name, x, flip, clip in BAND:
        actor(stage, name, t, x, plan(name, clip), flip=flip, **more)
    actor(stage, "duelist", t, 470, plan("duelist", "combo"), **more)


def quiet(t):
    """All of them as outlines; only what glows can be seen."""
    room(stage, "ramparts", t, 0, 0.42)
    air(stage, t, "ember")
    ring(t, lambda name, clip: [], dark=0.94)
    f = lens(stage.finish((0.46, 0.40, 0.58), bloom=0.6), 1.0 + 0.05 * (t - 36))
    shade(f, "above", smooth((t - 36) / 0.3))
    return f


CUTS = [(38.0, "dragon", "fire", "ramparts", False, "#ff9a3c", FIRE), (38.5, "colossus", "slam", "grotto", True, "#58c4ff", ICE), (39.0, "bone_king", "cleave", "cathedral", False, "#4dffb0", SOUL),
        (39.5, "broodmother", "strike", "foundry", True, "#ffb03a", AMBER), (40.0, "horseman", "sweep", "ramparts", False, "#8fdcff", ICE), (40.5, "duelist", "combo", "cathedral", False, "#ffc860", BLADE)]


def fast(t):
    """One blow a beat, then all of them at once."""
    if t < 41:
        at, name, clip, place, flip, colour, dots = next(c for c in reversed(CUTS) if t >= c[0])
        u, side = t - at, -1 if flip else 1
        x = VW / 2 - side * 90
        room(stage, place, t, 60 * side)
        i = 2 if name == "duelist" else 0
        actor(stage, name, t, x, [land(name, clip, at + 0.06, i)], flip=flip)
        stage.light(x + side * 170, 360, colour, 620, 2.0 * max(0.35, 1 - u * 2.2), 80)
        sparks(stage, u - 0.06, x + side * (110 if name == "duelist" else 210), 400, dots, 80, 480, int(at * 2) % 8, 0.5)
        f = lens(stage.finish((0.62, 0.60, 0.74)), (2.0 if name == "duelist" else 1.25) + 0.12 * (1 - smooth(u / 0.3)), VW / 2 + side * 20, 400 if name == "duelist" else 320, hit(u, 10, 0.4), t)
        flash(f, u, colour, 0.1)
        return f
    room(stage, "ramparts", t)
    air(stage, t, "ember")
    ring(t, lambda name, clip: [land(name, clip, 41.06, 2 if name == "duelist" else 0)])
    for x, y, c in ((600, 440, "#58c4ff"), (300, 330, "#4dffb0"), (560, 420, "#ffc860"), (800, 300, "#ffb03a")):
        stage.light(x, y, c, 420, 1.1 * max(0.3, 1.2 - (t - 41)), 70)
        sparks(stage, t - 41.06, x, y, BLADE + ICE, 50, 460, int(x) % 7, 0.6)
    before(stage, "ramparts", t)
    f = lens(stage.finish((0.62, 0.58, 0.72)), 1.0 + 0.08 * (1 - smooth((t - 41) / 0.4)), VW / 2, VH / 2, hit(t - 41, 14, 0.7), t)
    flash(f, t - 41, "#fff0d0")
    return f


def end(t):
    """They stay, and one after the other moves once more."""
    room(stage, "ramparts", t, 0, 0.9)
    air(stage, t, "ember")
    again = {"bone_king": 43.0, "colossus": 44.0, "duelist": 45.0, "horseman": 46.0}
    ring(t, lambda name, clip: [land(name, "cleave" if name == "bone_king" else clip, again[name], 2 if name == "duelist" else 0)] if name in again else [])
    for at, x, c in ((43, 420, "#4dffb0"), (44, 590, "#58c4ff"), (45, 560, "#ffc860"), (46, 230, "#8fdcff")):
        stage.light(x, 430, c, 420, 1.3 * burn(t, at, at + 0.3), 70)
        sparks(stage, t - at, x, 445, BLADE + ICE, 40, 380, at % 7, 0.7)
    before(stage, "ramparts", t)
    return lens(stage.finish((0.62, 0.58, 0.72)), shake=sum(hit(t - at, 4, 0.3) for at in again.values()), t=t)


SHOTS = [(0, 8, dawn), (8, 12, cathedral), (12, 16, grotto), (16, 20, foundry), (20, 24, bridge), (36, 38, quiet), (38, 42, fast), (42, 48, end)]
