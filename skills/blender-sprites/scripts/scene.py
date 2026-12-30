"""Sprites in a place, lit through their normal maps, as a game would show them. Needs Pillow and numpy.

python scene.py <folder of the sprites> [out.webp] [--clip idle] [--place <folder>] [--flip] [--seconds 4]

A light goes around the creature, so faults in the normal maps show. For more than one creature use it as a module: `Sprite`, `Stage`.
"""
import argparse
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def rgb(h):
    return tuple(int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))


def bayer(n):
    m = np.zeros((1, 1), np.float32)
    for _ in range(n):
        m = np.block([[4 * m, 4 * m + 2], [4 * m + 3, 4 * m + 1]])
    return ((m + 0.5) / m.size).astype(np.float32)


class Drawing:
    """Colours, where each pixel looks, which ones exist and which ones shine; `at`: its corner, from the feet."""

    def __init__(self, colour, normal, on, glow, at):
        self.colour, self.normal, self.on, self.glow, self.at = colour, normal, on, glow, at

    def flipped(self):
        normal = self.normal[:, ::-1].copy()
        normal[..., 0] = 255 - normal[..., 0]
        return Drawing(self.colour[:, ::-1], normal, self.on[:, ::-1], self.glow[:, ::-1], (-self.at[0] - self.on.shape[1], self.at[1]))

    def in_colours(self, table):
        """`table`: {(r, g, b): (r, g, b)}, for other skins of the same creature."""
        out = self.colour.copy()
        for a, b in table.items():
            out[(self.colour == a).all(-1)] = b
        return Drawing(out, self.normal, self.on, self.glow, self.at)


class Sprite:
    def __init__(self, folder, name=None):
        folder = Path(folder)
        self.info = info = json.loads((folder / f"{name or folder.name}.json").read_text(encoding="utf-8"))
        shine = np.array([c[0] << 16 | c[1] << 8 | c[2] for c in map(rgb, info["glowing"])])
        fx, fy = (round(v * info["density"]) for v in info["foot"])
        self.clips = {}
        for clip, a in info["animations"].items():
            sheet, looks = (np.asarray(Image.open(folder / a[k])) for k in ("sheet", "normals"))
            out = []
            for f in a["frames"]:
                (x, y, w, h), (ox, oy) = f["region"], f["offset"]
                part, look = sheet[y:y + h, x:x + w], looks[y:y + h, x:x + w, :3]
                packed = part[..., 0].astype(np.int32) << 16 | part[..., 1].astype(np.int32) << 8 | part[..., 2]
                out.append((Drawing(part[..., :3], look, part[..., 3] > 0, np.isin(packed, shine), (fx + ox, fy + oy)), f["ticks"]))
            self.clips[clip] = out, a["loop"]

    def seconds(self, clip, before=None):
        """How long a clip is, or how long until its drawing `before`."""
        return sum(t for _, t in self.clips[clip][0][:before]) / 60

    def at(self, clip, t):
        """The drawing at a moment, None when a clip that does not loop is over. A single drawing stays."""
        frames, loop = self.clips[clip]
        if len(frames) == 1:
            return frames[0][0]
        tick = max(t, 0.0) * 60 + 1e-6
        if loop:
            tick %= sum(n for _, n in frames)
        for drawing, n in frames:
            if tick < n:
                return drawing
            tick -= n
        return None

    def play(self, t, *plan, rest="idle"):
        """`plan`: (second, clip). A clip that loops goes on until the next one; any other gives way to `rest` when it is over."""
        clip, start = rest, 0.0
        for a, name in plan:
            if t >= a:
                clip, start = name, a
        drawing = self.at(clip, t - start)
        return drawing or self.at(rest, t - start - self.seconds(clip))


class Stage:
    """A picture that is painted from back to front and lit at the end."""

    def __init__(self, w=960, h=540):
        self.w, self.h = w, h
        self.colour = np.zeros((h, w, 3), np.float32)
        self.normal = np.zeros((h, w, 3), np.float32)
        self.take = np.zeros((h, w), np.float32)
        self.glow = np.zeros((h, w), bool)
        self.y, self.x = np.mgrid[0:h, 0:w].astype(np.float32)
        self.dots = np.tile(bayer(3), (h // 8 + 1, w // 8 + 1))[:h, :w]
        self.lights = []

    def sky(self, colours, height=None, sun=None):
        """`colours` from the upper edge down, with dots between them. `sun`: (x, y, radius, colour, reach of its haze)."""
        ramp = np.array([rgb(c) if isinstance(c, str) else c for c in colours], np.float32)
        v = np.clip(self.y / (height or self.h), 0, 1) * (len(ramp) - 1)
        if sun:
            x, y, r, colour, reach = sun
            d = np.hypot(self.x - x, self.y - y)
            v = v + 2.2 * np.exp(-np.maximum(d - r, 0) / reach)
        # Dots of two pixels: calmer than what stands before it.
        dots = self.dots[: self.h // 2 + 1, : self.w // 2 + 1].repeat(2, 0).repeat(2, 1)[: self.h, : self.w]
        self.colour[:] = ramp[np.clip(np.floor(v + dots), 0, len(ramp) - 1).astype(int)]
        if sun:
            self.colour[d < r] = colour if not isinstance(colour, str) else rgb(colour)
        self.normal[:], self.take[:], self.glow[:] = (0, 0, 1), 0.0, False
        self.lights = []

    def put(self, drawing, x, y, take=1.0, dark=0.0, shadow=(6, 5, 14), white=0.0):
        """`take`: how much light it takes, less for what is far. `dark`: 1 leaves an outline and what shines. `white`: the flash of a hit."""
        if drawing is None:
            return
        x, y = int(round(x)) + drawing.at[0], int(round(y)) + drawing.at[1]
        h, w = drawing.on.shape
        x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, self.w), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        here, there = (slice(y0, y1), slice(x0, x1)), (slice(y0 - y, y1 - y), slice(x0 - x, x1 - x))
        on, glow = drawing.on[there], drawing.glow[there]
        colour = drawing.colour[there].astype(np.float32)
        if dark:
            colour = np.where(glow[..., None], colour, colour * (1 - dark) + np.array(shadow, np.float32) * dark)
        if white:
            colour = colour * (1 - white) + 255 * white
        self.colour[here][on] = colour[on]
        self.normal[here][on] = drawing.normal[there][on].astype(np.float32) / 127.5 - 1
        self.take[here][on] = take
        self.glow[here][on] = glow[on]

    def dot(self, x, y, colour, size=1, glow=True):
        x, y = int(x), int(y)
        if 0 <= x < self.w - size and 0 <= y < self.h - size:
            here = slice(y, y + size), slice(x, x + size)
            self.colour[here], self.glow[here], self.take[here] = colour, glow, 1.0

    def shade(self, x, y, wide, high=9, k=0.6):
        """The shadow under somebody, in dots."""
        d = ((self.x - x) / wide) ** 2 + ((self.y - y) / high) ** 2
        self.colour[(1 - d) * k > self.dots] *= 0.45

    def light(self, x, y, colour, reach, strength=1.0, height=70.0):
        """`height`: how far before the wall it burns. A low one grazes and shows every edge."""
        self.lights.append((x, y, np.array(rgb(colour) if isinstance(colour, str) else colour, np.float32) / 255, reach, strength, height))

    def finish(self, ambient=(0.62, 0.62, 0.74), steps=5, haze=0.55, bloom=0.55):
        """Light falls in steps, not smoothly, so it belongs to the same picture as the tones. What shines keeps its colour and lights the air."""
        fall = np.zeros_like(self.colour)
        air = np.zeros_like(self.colour)
        for x, y, colour, reach, strength, height in self.lights:
            x0, x1, y0, y1 = (int(np.clip(v, 0, m)) for v, m in ((x - reach, self.w), (x + reach + 1, self.w), (y - reach, self.h), (y + reach + 1, self.h)))
            if x1 <= x0 or y1 <= y0:
                continue
            here = slice(y0, y1), slice(x0, x1)
            dx, up = x - self.x[here], self.y[here] - y
            far = np.hypot(dx, up)
            fade = np.clip(1 - far / reach, 0, 1) ** 1.6
            n = self.normal[here]
            facing = np.clip((n[..., 0] * dx + n[..., 1] * up + n[..., 2] * height) / np.sqrt(far * far + height * height), 0, 1)
            amount = strength * fade * (0.18 + 1.25 * facing)
            amount = np.floor(amount * steps + self.dots[here] * 0.7) / steps
            fall[here] += amount[..., None] * colour
            air[here] += (np.floor(strength * haze * 0.42 * fade**1.5 * 9 + self.dots[here]) / 9)[..., None] * colour
        lit = self.colour * (np.array(ambient, np.float32) + fall * 1.25)
        take = np.where(self.glow, 0.0, self.take)[..., None]
        out = self.colour * (1 - take) + lit * take + air * 70 * (1 - 0.65 * take)
        if bloom and self.glow.any():
            small = (self.colour * self.glow[..., None]).reshape(self.h // 4, 4, self.w // 4, 4, 3).mean((1, 3))
            soft = [np.asarray(Image.fromarray(np.clip(small * k, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) for k, r in ((1.6, 3), (2.4, 12))]
            glow = sum(soft).repeat(4, 0).repeat(4, 1) * bloom
            out += np.floor(glow / 20 + self.dots[..., None]) * 20 * (1 - 0.55 * self.glow[..., None])
        return np.clip(out, 0, 255)

    def mirror(self, picture, ground, deep=62, k=0.34, t=0.0):
        """Wet stone: what stands above the ground, upside down in dots, and moving a little."""
        rows = np.arange(ground, min(self.h, ground + deep))
        for r in rows:
            d = r - ground
            line = np.roll(picture[max(0, ground - 3 - int(d * 1.6))], int(round(1.6 * math.sin(t * 2.2 + d * 0.55))), 0)
            on = self.dots[r] < k * (1 - d / deep) + 0.12
            picture[r][on] = picture[r][on] * 0.45 + line[on] * 0.55
        return picture


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", type=Path)
    p.add_argument("out", type=Path, nargs="?")
    p.add_argument("--clip", default="idle")
    p.add_argument("--place", type=Path, help="folder of a place: its layers are painted behind and before the creature")
    p.add_argument("--light", default="#ffc27a")
    p.add_argument("--seconds", type=float, default=4)
    p.add_argument("--flip", action="store_true")
    a = p.parse_args()
    creature, film = Sprite(a.folder), []
    layers = Sprite(a.place) if a.place else None
    w, h = (960, 540) if a.place else [(v + 7) // 8 * 8 for v in creature.info["canvas"]]
    ground = 478 if a.place else round(-creature.info["foot"][1] * creature.info["density"])
    middle = w / 2 if a.place else round(-creature.info["foot"][0] * creature.info["density"])
    stage = Stage(w, h)
    for n in range(int(a.seconds * 20)):
        t = n / 20
        stage.sky(["#0a0a18", "#12122a", "#1b1b3c", "#26264e"])
        if layers:
            for name, take in (("far", 0.25), ("gears", 0.5), ("flags", 0.6), ("mid", 0.6), ("fall", 0.6), ("near", 0.9), ("fire", 1.0)):
                if name in layers.clips:
                    stage.put(layers.at(name, t), w / 2, ground, take)
        drawing = creature.at(a.clip, t % (creature.seconds(a.clip) + 0.4)) if not creature.clips[a.clip][1] else creature.at(a.clip, t)
        drawing = drawing or creature.clips[a.clip][0][-1][0]
        stage.put(drawing.flipped() if a.flip else drawing, middle, ground)
        turn = 2 * math.pi * t / a.seconds
        stage.light(middle + 0.34 * w * math.cos(turn), ground - 0.42 * h - 0.30 * h * math.sin(turn), a.light, 0.62 * w, 1.25)
        film.append(Image.fromarray(stage.finish((0.40, 0.42, 0.60)).astype(np.uint8)))
    out = a.out or a.folder / "scene.webp"
    film[0].save(out, save_all=True, append_images=film[1:], duration=50, loop=0, quality=88, method=4)
    print(out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
