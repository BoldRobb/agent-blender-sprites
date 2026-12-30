"""The film of the README: the creatures of `examples/` fight in its places, lit by `scene.py`; then the model of `turntable.py`, words, and the music of `song.py`.
py tools/promo/promo.py <folder with song.wav and tt/> <ffmpeg.exe> [second…]
Without seconds it makes the film in English and Spanish, with them it only saves those pictures. Needs Pillow and numpy."""
import functools
import json
import math
import multiprocessing
import pathlib
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).parents[2]
sys.path.insert(0, str(ROOT / "skills/blender-sprites/scripts"))
from scene import Sprite, Stage, bayer, rgb  # noqa: E402

folder, FF = pathlib.Path(sys.argv[1]), sys.argv[2]
W, H, FPS, LONG = 1920, 1080, 60, 48
PX, VW, VH, GROUND = 2, 960, 540, 478
smooth = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0.0), 1.0))
seen = lambda t, a, b, soft=0.18: smooth((t - a) / soft) * smooth((b - t) / soft)
big = lambda a, n: a.repeat(n, 0).repeat(n, 1)
RAMP = np.tile(bayer(3), (H // 32 + 1, W // 32 + 1))[: H // 4, : W // 4]
SPRITES = ROOT / "examples/sprites"
sprite = functools.cache(lambda name: Sprite(SPRITES / name))


def glide(t, *keys):
    """A value that goes from key to key: (second, value), or (second, value, 'cut' | 'hold' | 'line')."""
    a = keys[0]
    for b in keys[1:]:
        if t < b[0]:
            how = b[2] if len(b) > 2 else "soft"
            if how == "cut" or t < a[0]:
                return a[1]
            k = (t - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * (k if how == "line" else smooth(k))
        a = b
    return a[1]


def leap(t, start, end, high):
    """How high somebody is who leaves the ground at `start` and is back at `end`."""
    k = (t - start) / (end - start)
    return 4 * high * k * (1 - k) if 0 < k < 1 else 0.0


# ---- words ----


def font(size, weight, mono=False):
    f = ImageFont.truetype("C:/Windows/Fonts/" + ("CascadiaMono.ttf" if mono else "SegUIVar.ttf"), size)
    f.set_variation_by_axes([weight] if mono else [weight, 36])
    return f


@functools.cache
def words(text, size, weight, mono=False):
    f = font(size, weight, mono)
    x0, _, x1, _ = f.getbbox(text)
    im = Image.new("L", (x1 - x0 + 8, int(size * 1.45)))
    ImageDraw.Draw(im).text((4 - x0, size * 0.1), text, 255, f)
    return np.asarray(im, np.float32) / 255


def write(frame, text, x, y, size, weight=600, a=1.0, colour=(255, 255, 255), centre=False, mono=False):
    if a <= 0 or not text.strip():
        return
    m = words(text, size, weight, mono)
    x, y = int(x - (m.shape[1] / 2 if centre else 0)), int(y)
    h, w = min(m.shape[0], H - y), min(m.shape[1], W - x)
    if h > 0 and w > 0:
        part, k = frame[y : y + h, x : x + w], (m[:h, :w] * a)[..., None]
        part[:] = part * (1 - k) + np.array(colour, np.float32) * k


@functools.cache
def dotted(text, size, y):
    im = Image.new("L", (W, H))
    ImageDraw.Draw(im).multiline_text((W / 2, y), text, 255, font(size, 750), anchor="mm", align="center", spacing=size * 0.02)
    return np.asarray(im.resize((W // 4, H // 4), Image.BOX), np.float32) / 255


def title(frame, text, size, y, k):
    frame[big((dotted(text, size, y) > 0.42) & (RAMP < k), 4)] = 255


def shade(frame, how, k=1.0):
    y, x = np.mgrid[0 : H // 4, 0 : W // 4]
    y, x = y / (H // 4), x / (W // 4)
    if how == "corner":
        g = np.clip(1.0 - np.hypot(x / 0.55, y / 0.42), 0, 1) * 0.9
    elif how == "below":
        g = np.clip((y - 0.62) / 0.25, 0, 0.9) * np.clip(1.15 - x * 1.3, 0, 1)
    elif how == "top":
        g = np.clip((0.50 - y) / 0.30, 0, 0.95)
    elif how == "above":
        g = np.clip((0.30 - y) / 0.26, 0, 0.94)
    else:
        g = np.clip(1.25 - np.hypot((x - 0.5) * 1.15, (y - 0.5) * 1.9) * 1.25, 0, 0.92)
    frame[big(RAMP < g * k, 4)] *= 0.14


# ---- places ----

PLACES = json.loads((pathlib.Path(__file__).parent / "places.json").read_text(encoding="utf-8"))
LAYERS = {"far": (0.25, 0.30), "gears": (0.45, 0.55), "mid": (0.6, 0.62), "flags": (0.6, 0.62), "fall": (0.6, 0.62), "near": (1.0, 0.95), "fire": (1.0, 1.0), "front": (1.35, 0.35)}


def room(stage, name, t, cam=0.0, dim=1.0):
    """The place as far as creatures stand before it. `cam`: how many pixels it has gone to the right."""
    p, art = PLACES[name], sprite(name)
    stage.sky(p["sky"], 420, tuple(p["sun"]) if p.get("sun") else None)
    if dim < 1:
        stage.colour *= dim
    for layer in p["order"]:
        speed, take = LAYERS[layer]
        stage.put(art.at(layer, t), VW / 2 - cam * speed, GROUND, take)
    for x, y, colour, reach, strength, flicker in p["lights"]:
        k = 1 + (0.13 * math.sin(t * 11 + x) + 0.08 * math.sin(t * 23 + y)) * flicker
        stage.light(x - 160 - cam, y, colour, reach, strength * k * dim, 80)


def before(stage, name, t, cam=0.0):
    stage.put(sprite(name).at("front", t), VW / 2 - cam * LAYERS["front"][0], GROUND, LAYERS["front"][1])


LUCK = np.random.default_rng(3).random((400, 5))


def sparks(stage, u, x, y, colours, count=46, force=330.0, seed=0, up=0.6):
    """What flies off a hit: `u` seconds after it."""
    if not 0 <= u < 0.95:
        return
    for a, b, c, d, e in LUCK[seed * 37 % 300 : seed * 37 % 300 + count]:
        if u > 0.3 + 0.65 * b:
            continue
        angle, speed = math.pi * 2 * a, force * (0.25 + c)
        vx, vy = math.cos(angle) * speed, math.sin(angle) * speed - force * up
        for tail in (0.0, 0.018):
            v = max(u - tail, 0)
            drag = (1 - math.exp(-3 * v)) / 3
            stage.dot(x + vx * drag, min(y + vy * drag + 420 * v * v, GROUND - 1), rgb(colours[int(d * len(colours))]), 2 if e > 0.45 and not tail else 1)


def air(stage, t, kind):
    """Embers, motes or snow."""
    colours = {"ember": ("#ff8c2b", "#ffd070", "#c5301f"), "mote": ("#7fe6ff", "#d6fbff", "#35a4f2"), "dust": ("#c8c0e0", "#8a86b0", "#f0e8ff")}[kind]
    for a, b, c, d, e in LUCK[:70]:
        x = (a * VW + 18 * math.sin(t * (0.6 + c) + 9 * e)) % VW
        y = (b - t * (0.05 + 0.16 * c)) % 1 * GROUND if kind == "ember" else (b + (t * 0.03 * (1 + c) if kind == "dust" else -t * 0.03 * c)) % 1 * GROUND
        if math.sin(t * (2 + 3 * e) + 20 * a) > -0.2:
            stage.dot(x, y, rgb(colours[int(d * 3)]), 2 if c > 0.8 else 1)


def lens(view, zoom=1.0, cx=VW / 2, cy=VH / 2, shake=0.0, t=0.0):
    cx, cy = cx + shake * math.sin(t * 97), cy + shake * math.cos(t * 113)
    cx, cy = (min(max(v, m / 2 / zoom), m - m / 2 / zoom) for v, m in ((cx, VW), (cy, VH)))
    ys = np.clip(((np.arange(H) + 0.5) / PX - VH / 2) / zoom + cy, 0, VH - 1).astype(int)
    xs = np.clip(((np.arange(W) + 0.5) / PX - VW / 2) / zoom + cx, 0, VW - 1).astype(int)
    return view[ys][:, xs].astype(np.float32)


def flash(frame, u, colour, long=0.14, k=0.38):
    if 0 <= u < long:
        k *= 1 - u / long  # it lights what is there instead of laying fog over it
        frame[:] = frame * (1 + 1.1 * k) + np.array(rgb(colour), np.float32) * k * 0.30


hit = lambda u, size=7.0, long=0.45: size * (1 - u / long) ** 2 if 0 <= u < long else 0.0
burn = lambda t, a, b: seen(t, a, b, 0.07) * (0.88 + 0.12 * math.sin(t * 53))


def actor(stage, name, t, x, plan, flip=False, up=0.0, **more):
    """Somebody with a shadow, at `x`. Returns nothing; `plan` as in `Sprite.play`."""
    d = sprite(name).play(t, *plan)
    if not more.get("dark"):
        wide = {"duelist": 34, "bone_king": 60, "colossus": 95, "dragon": 120, "broodmother": 170, "horseman": 120}.get(name, 60)
        stage.shade(x, GROUND + 1, wide * (1 - min(up, 200) / 330), 7, 0.75)
    stage.put(d.flipped() if flip else d, x, GROUND - up, **more)


stage = Stage(VW, VH)
exec(compile((pathlib.Path(__file__).parent / "fights.py").read_text(encoding="utf-8"), "fights.py", "exec"))

# ---- how it is made ----

SOURCE = (ROOT / "examples/dragon.py").read_text(encoding="utf-8")
RAMPS = {n: re.findall(r"#[0-9a-f]{6}", c) for n, c in re.findall(r'^    "(\w+)": \[(.*)\],$', SOURCE, re.M)}
SKINS = [
    dict(scale=["#0c1633", "#16305e", "#22568f", "#3a8cc4", "#74c8e6", "#d4f6fa"], back=["#0a1028", "#12234a", "#1b3f70", "#2a669c", "#4a9cc8", "#a0dcec"],
         skin=["#1c1446", "#33246e", "#54409c", "#8068c8", "#b49cec", "#e8dcff"], belly=["#34466a", "#5a769a", "#8cacc4", "#bcd8e0", "#e2f4f2", "#ffffff"]),
    dict(scale=["#2a1410", "#5a2f14", "#96591a", "#d08f28", "#f6c84c", "#fff2a8"], back=["#1e0e0e", "#402012", "#704016", "#a06a1e", "#d29c36", "#f8dc80"],
         skin=["#2a0f2a", "#561c40", "#8c304a", "#c4544a", "#ee8c58", "#ffcc88"], belly=["#5a4a3a", "#8c7858", "#bca880", "#e2d4a8", "#f8f0d0", "#ffffff"]),
    dict(scale=["#0c1c1c", "#123a30", "#1c6440", "#3a9848", "#80cc4c", "#dcf684"], back=["#08141a", "#0e2a2a", "#164a36", "#2a7240", "#58a048", "#acd868"],
         skin=["#241038", "#46185c", "#742a80", "#a8489c", "#d87cb8", "#f8bcd4"], belly=["#3a3a30", "#666044", "#9a925c", "#ccc480", "#eeeaac", "#fdfde0"]),
    dict(scale=["#08070f", "#15132a", "#272346", "#403868", "#655a94", "#a698cc"], back=["#050409", "#0e0c1c", "#1b1832", "#2e284e", "#4a4172", "#7c70a4"],
         skin=["#2a0820", "#5a0f34", "#981a48", "#d8345c", "#ff6c78", "#ffb8a8"], belly=["#2a2234", "#4a3c54", "#725e78", "#a08a9c", "#ccb8c0", "#f0e4e4"]),
]
skin = lambda i: {rgb(a): rgb(b) for part, ramp in SKINS[i].items() for a, b in zip(RAMPS[part], ramp)}
LINES = [l for l in SOURCE.split("\n") if l.strip()]
BODY = LINES[LINES.index("    # ---- body ----") :]
KEY, TEXT, NUMBER, NOTE = (199, 146, 234), (166, 226, 140), (247, 170, 108), (120, 120, 150)
VOID = ["#08060f", "#0d0a1a", "#150f29", "#1f173d", "#2c2154"]


@functools.lru_cache(400)
def coloured(line):
    im = Image.new("RGB", (1150, 34), (0, 0, 0))
    d, x, f = ImageDraw.Draw(im), 0, font(24, 450, True)
    for part in re.findall(r"#.*$|\"[^\"]*\"|\b[\d.]+\b|\w+|\s+|.", line):
        c = NOTE if part.startswith("#") else TEXT if part.startswith('"') else NUMBER if part[0].isdigit() else KEY if part in ("for", "in", "def", "if", "else", "return") else (222, 220, 235)
        d.text((x, 2), part, c, f)
        x += d.textlength(part, f)
    return np.asarray(im, np.float32)


def code(frame, first_line, x, y, rows, a):
    whole, rest = int(first_line), first_line % 1
    for i in range(rows):
        if 0 <= whole + i < len(BODY) and a > 0:
            m, py = coloured(BODY[whole + i][:62]), int(y + (i - rest) * 36)
            edge = min(1.0, i / 3 + (1 - rest) / 3, (rows - i) / 4)
            x0 = max(x, 0)
            if 0 <= py < H - 34 and x + m.shape[1] > 0:
                part = frame[py : py + 34, x0 : x + m.shape[1]]
                part[:] = np.maximum(part, m[:, x0 - x : x0 - x + part.shape[1]] * a * max(edge, 0))


@functools.cache
def bones():
    return json.loads((folder / "tt/bones.json").read_text())


def making(t):
    """Code, model, pixels, then a lamp that goes around it."""
    u = t - 24
    stage.sky(VOID, 540)
    air(stage, t, "dust")
    lamp = smooth((u - 5.9) / 0.3)
    if u >= 4.6:
        d = sprite("dragon").at("fly", (int(u * 60) - 120) // 5 * 5 / 60 + 0.001)
        stage.put(d, 480 - 10 + 0, GROUND + 6)
        turn = (u - 5.9) / 2.1 * 2 * math.pi - 0.6
        lx, ly = 480 + 330 * math.cos(turn), 250 + 170 * math.sin(turn)
        if lamp > 0:
            stage.light(lx, ly, "#ffc27a", 560, 1.7 * lamp, 85)
        k = 1 - 0.68 * lamp
        out = stage.finish((k, k, min(1, k + 0.10 * lamp)), bloom=0.5)
        f = lens(out)
        if lamp > 0:
            x, y = lx * 2, ly * 2
            r = 15 + 2 * math.sin(t * 20)
            gy, gx = np.mgrid[max(0, int(y - 90)) : min(H, int(y + 90)), max(0, int(x - 90)) : min(W, int(x + 90))]
            if gx.size:
                d2 = np.hypot(gx // 4 * 4 - x, gy // 4 * 4 - y)
                part = f[gy[0, 0] : gy[-1, 0] + 1, gx[0, 0] : gx[0, -1] + 1]
                part += (np.exp(-d2 / 26) * 190 * lamp)[..., None] * np.array((1, 0.78, 0.5))
                part[d2 < r * lamp] = (255, 246, 214)
        shade(f, "above")
        return f
    f = lens(stage.finish())
    shade(f, "above")
    n, slide = min(int(u * 60), 359), smooth((u - 1.7) / 0.6)
    code(f, len(BODY) * 0.42 * min(u, 1.9) / 1.9, int(70 - 1250 * slide), 200, 24, 0.95 * (1 - slide))
    m = np.asarray(Image.open(folder / f"tt/{n:03}.png").convert("RGBA"))
    fx, fy = (round(v * 2) for v in sprite("dragon").info["foot"])
    left, top = int(940 + 2 * fx + (580 - 160) * (1 - slide) * 0 + 420 * (1 - slide)), 2 * (GROUND + 6 + fy)
    y0, x0 = max(0, -top), max(0, -left)
    m = m[y0 : H - top, x0 : W - left]
    part = f[top + y0 : top + y0 + m.shape[0], left + x0 : left + x0 + m.shape[1]]
    a = m[..., 3:].astype(np.float32) / 255
    clay = part * (1 - a) + m[..., :3] * a
    wipe = smooth((u - 4.0) / 0.55)
    if wipe > 0:
        d = sprite("dragon").at("fly", (n - 120) // 5 * 5 / 60 + 0.001)
        stage.put(d, 470, GROUND + 6)
        pixels = lens(stage.finish((1, 1, 1), bloom=0))[top + y0 : top + y0 + m.shape[0], left + x0 : left + x0 + m.shape[1]]
        dots = big(np.tile(bayer(3), (40, 60)), 4)[: m.shape[0], : m.shape[1]]
        new = np.arange(m.shape[1])[None] + (dots - 0.5) * 160 < wipe * (m.shape[1] + 200) - 100
        clay = np.where(new[..., None], pixels, clay)
    part[:] = clay
    k = seen(u, 2.1, 3.7, 0.25)
    if k > 0:
        im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))
        d = ImageDraw.Draw(im, "RGBA")
        for ends in bones()[str(n)]:
            (ax, ay), (bx, by) = [(left + px * 1360, top + (1 - py) * 800) for px, py in ends]
            d.line((ax, ay, bx, by), (255, 200, 90, int(230 * k)), 4)
            for px, py in ((ax, ay), (bx, by)):
                d.ellipse((px - 5, py - 5, px + 5, py + 5), (255, 240, 190, int(255 * k)))
        f = np.asarray(im, np.float32).copy()
    return f


def skins(t):
    u = t - 32
    i = min(int(u / 0.75) - 1, 3)
    since = u - (i + 1) * 0.75
    stage.sky(VOID, 540, (480, 260, 0, "#ffffff", 150 + 60 * math.exp(-since * 5)))
    d = sprite("dragon").at("fly", t)
    stage.put(d if i < 0 else d.in_colours(skin(i)), 470, GROUND - 40)
    stage.light(760, 130, ("#ffd0a0", "#c0e8ff", "#ffe0a0", "#e0ffb0", "#ff90a0")[i + 1], 720, 1.0, 120)
    f = lens(stage.finish((0.82, 0.82, 0.9), bloom=0.5), 1.10 + 0.03 * math.exp(-since * 8), VW / 2, 262)
    shade(f, "above")
    ramp = RAMPS["scale"] if i < 0 else SKINS[i]["scale"]
    f[960:1044, 200:1720] *= 0.12
    write(f, '"scale": [', 250, 978, 36, 500, mono=True)
    for k, c in enumerate(ramp):
        px = 500 + k * 190
        f[984:1020, px : px + 30] = rgb(c)
        write(f, c, px + 40, 979, 34, 500, colour=tuple(min(255, v + 60) for v in rgb(c)), mono=True)
    return f


# ---- film ----


def world(t):
    if 24 <= t < 32:
        return making(t)
    if 32 <= t < 36:
        return skins(t)
    return next(draw for a, b, draw in SHOTS if a <= t < b)(t)


def count(name):
    return sum(len(f) for f, _ in sprite(name).clips.values())


def speak(f, t, say):
    """What is written on the picture, in one language."""
    for a, b, en, sp in ((0.25, 1.85, "Nobody drew this dragon.", "Nadie dibujó este dragón."), (2.0, 3.75, "A script did.", "Lo hizo un script.")):
        k = seen(t, a, b, 0.25)
        if k:
            shade(f, "below", k)
            write(f, say(en, sp), 90, 900, 92, 650, k)
    k = seen(t, 5.2, 7.95, 0.25)
    if k:
        shade(f, "top", k)
        title(f, "Agent Blender Sprites", 168, 170, k)
        write(f, say("Animated pixel art, written as code", "Pixel art animado, escrito como código"), W / 2, 285, 60, 550, smooth((t - 5.6) / 0.3) * k, centre=True)
    for a, name, en, sp in CARDS:
        k = seen(t, a + 0.15, a + 3.95, 0.2)
        if k:
            shade(f, "corner", k)
            lines = (ROOT / f"examples/{name}.py").read_text(encoding="utf-8").count("\n")
            write(f, say(en, sp), 90, 62, 100, 750, k)
            write(f, say(f"{count(name)} drawings · {lines} lines of Python", f"{count(name)} dibujos · {lines} líneas de Python"), 96, 184, 44, 600, 0.92 * k)
    for a, b, en, sp in ((24, 26, "Written as code", "Escrito como código"), (26.05, 28, "Built in Blender", "Armado en Blender"), (28.05, 29.9, "Rendered as pixels", "Convertido en píxeles"),
                         (29.95, 32, "Lit by your game", "Iluminado por tu juego"), (32, 36, "New colours, and every drawing follows", "Otros colores, y cambian todos los dibujos"),
                         (36.15, 37.8, "Your agent writes the next one.", "Tu agente escribe el siguiente.")):
        k = seen(t, a, b, 0.12)
        if k:
            write(f, say(en, sp), W / 2, 50, 92 if len(en) < 32 else 78, 700, k, centre=True)
    if t >= 42:
        u = t - 42
        k = smooth(u / 0.35)
        shade(f, "top", k)
        title(f, "Agent Blender Sprites", 168, 160, k)
        write(f, say("Free and open source", "Gratis y de código abierto"), W / 2, 270, 56, 550, smooth((u - 0.5) / 0.3), centre=True)
        write(f, "github.com/BoldRobb/agent-blender-sprites", W / 2, 350, 56, 700, smooth((u - 1.0) / 0.3), centre=True)
        f *= smooth((LONG - t) / 0.5)
    return f


SAY = {"en": lambda en, sp: en, "es": lambda en, sp: sp}
picture = lambda f: np.clip(f, 0, 255).astype(np.uint8)


def part(job):
    """Some seconds of the film, in both languages: the world is only painted once."""
    i, a, b = job
    pipes = {l: subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-threads", "2",
                                  "-crf", "10", "-pix_fmt", "yuv444p", folder / f"part-{l}-{i:02}.mkv"], stdin=subprocess.PIPE) for l in SAY}
    for n in range(a, b):
        f = world(n / FPS)
        for l, say in SAY.items():
            pipes[l].stdin.write(picture(speak(f.copy(), n / FPS, say)).tobytes())
    for p in pipes.values():
        p.stdin.close()
        p.wait()


def main():
    if sys.argv[3:]:
        for s in map(float, sys.argv[3:]):
            Image.fromarray(picture(speak(world(s), s, SAY["en"]))).save(folder / f"still-en-{s:05.2f}.png")
        return
    jobs = [(i, i * 60, (i + 1) * 60) for i in range(LONG * FPS // 60)]
    with multiprocessing.Pool(5) as pool:
        pool.map(part, jobs, 1)
    for l in SAY:
        (folder / f"list-{l}.txt").write_text("".join(f"file 'part-{l}-{i:02}.mkv'\n" for i, _, _ in jobs))
        out = folder / f"agent-blender-sprites-{l}.mp4"
        subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-i", folder / f"list-{l}.txt", "-i", folder / "song.wav", "-shortest", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
                        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], check=True)
        print(out, out.stat().st_size // 1024, "KB")
    for f in folder.glob("part-*.mkv"):
        f.unlink()


if __name__ == "__main__":
    main()
