"""From the renders of `creature.py` to pixel art. Needs Pillow and numpy.

python pixels.py <folder of the render> <folder for the sprites> [--godot res://art]

Each pixel belongs to the piece that covers most of it and takes that piece's most frequent tone. Colours are never mixed, so none is
outside the palette. Writes for each animation a sheet and its normal map (`_n.png`, same places, for the lights of the game), `<name>.json`
for any engine, and with --godot a SpriteFrames resource.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from PIL import Image

COVERED = 0.45
STEP_BACK = 1.2
AROUND = ((0, 1), (0, -1), (1, 0), (-1, 0))


def moved(a, dy, dx, fill):
    out = np.full_like(a, fill)
    h, w = a.shape
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = a[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def palette(ramps):
    """All colours, and for each of them the number of the next darker one in its ramp."""
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
    colours = list(dict.fromkeys(rgb(c) for ramp in ramps.values() for c in ramp))
    darker = {}
    for ramp in ramps.values():
        for a, b in zip(ramp, ramp[1:]):
            darker.setdefault(rgb(b), rgb(a))
    number = {c: i for i, c in enumerate(colours)}
    return np.array(colours), np.array([number[darker.get(c, c)] for c in colours])


def tones_of(colour, colours):
    packed = (colour[..., 0] << 16) | (colour[..., 1] << 8) | colour[..., 2]
    seen, back = np.unique(packed, return_inverse=True)
    rgb = np.stack([seen >> 16, (seen >> 8) & 255, seen & 255], -1)
    return np.abs(rgb[:, None] - colours[None]).sum(-1).argmin(-1)[back].reshape(packed.shape)


def reduce(colour_file, data_file, normal_file, card, colours):
    """For each pixel: the piece that won it, its tone, how far away it is, and where it looks."""
    n, (w, h) = card["oversample"], card["canvas"]
    colour = np.asarray(Image.open(colour_file).convert("RGBA"))
    row, column = np.nonzero(colour[..., 3] > 127)
    tone = tones_of(colour[row, column, :3].astype(np.int32), colours)
    data = np.asarray(Image.open(data_file).convert("RGBA"))[row, column]
    group, deep = data[:, 0].astype(np.int32) + 256 * data[:, 2].astype(np.int32) - 1, data[:, 1]
    looks = np.asarray(Image.open(normal_file).convert("RGB"))[row, column].astype(np.float32) / 127.5 - 1
    used, cell = np.unique((row // n) * w + column // n, return_inverse=True)
    cells = len(used)

    def most(index, weight):
        """The value that is most often in each cell. Only the pairs that exist are counted: a table of all would take gigabytes."""
        many = len(weight)
        pairs, times = np.unique(cell.astype(np.int64) * many + index, return_counts=True)
        where, value = np.divmod(pairs, many)
        order = np.lexsort((-value, times * weight[value], where))
        where, value = where[order], value[order]
        last = np.append(where[1:] != where[:-1], True)
        out = np.zeros(cells, np.int64)
        out[where[last]] = value[last]
        return out

    weight = np.array([card["weights"][g] for g in card["groups"]])
    full = np.bincount(cell, minlength=cells) >= COVERED * n * n
    winner = np.where(full, most(group, weight), -1)
    own = group == winner[cell]
    cell, tone, deep, looks = cell[own], tone[own], deep[own], looks[own]
    tones = most(tone, np.ones(len(colours)))
    far = np.bincount(cell, deep, cells) / np.maximum(np.bincount(cell, minlength=cells), 1) / 255 * card["depth"]

    normal = np.stack([np.bincount(cell, looks[:, i], cells) for i in range(3)], -1)
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-6)

    def picture(values, empty):
        flat = np.full((w * h, *values.shape[1:]), empty, values.dtype)
        flat[used] = values
        return flat.reshape(h, w, *values.shape[1:])

    return picture(winner, -1), picture(np.where(full, tones, -1), -1), picture(far, 0.0), picture(normal, 0.0)


def separate(winner, tones, far, card, darker):
    """The far side of the body and the edge of whatever lies behind another piece get one tone darker. This replaces the outline."""
    far_side = np.isin(winner, [i for i, g in enumerate(card["groups"]) if g.endswith("_far")])
    behind = np.zeros_like(far_side)
    for dy, dx in AROUND:
        other = moved(winner, dy, dx, -1)
        behind |= (other >= 0) & (other != winner) & (moved(far, dy, dx, 1e9) < far - STEP_BACK)
    for mask in (far_side, behind & ~far_side):
        tones = np.where(mask & (tones >= 0), darker[tones], tones)
    return tones


def clean(winner, tones, card):
    """A lonely pixel takes the tone around it, unless it belongs to something small that matters."""
    kept = np.isin(winner, [i for i, g in enumerate(card["groups"]) if card["weights"][g] > 1.5])
    around = np.stack([moved(tones, dy, dx, -1) for dy, dx in AROUND], -1)
    out = tones.copy()
    for y, x in zip(*np.nonzero((tones >= 0) & ~kept & (around != tones[..., None]).all(-1))):
        near = around[y, x][around[y, x] >= 0]
        out[y, x] = np.bincount(near).argmax() if len(near) else -1
    return out


def strip(frames, normals, compact):
    """One sheet, its normal map, and for each drawing its region there and the place of that region in the whole canvas."""
    h, w = frames[0].shape[:2]
    boxes = [(Image.fromarray(f).getbbox() or (0, 0, 1, 1)) if compact else (0, 0, w, h) for f in frames]
    sheet = np.zeros((max(b[3] - b[1] for b in boxes), sum(b[2] - b[0] + 1 for b in boxes), 4), np.uint8)
    looks = np.zeros_like(sheet)
    places, x = [], 0
    for frame, normal, (x0, y0, x1, y1) in zip(frames, normals, boxes):
        sheet[:y1 - y0, x:x + x1 - x0] = frame[y0:y1, x0:x1]
        looks[:y1 - y0, x:x + x1 - x0] = normal[y0:y1, x0:x1]
        places.append(dict(region=[x, 0, x1 - x0, y1 - y0], offset=[x0, y0]))
        x += x1 - x0 + 1
    return sheet, looks, places


def godot(info, out, where):
    """SpriteFrames at 60 a second: how long a drawing stays is its number of ticks."""
    (w, h), name = info["canvas"], info["name"]
    textures, regions, clips = [], [], []
    for clip, a in info["animations"].items():
        textures.append(f'[ext_resource type="Texture2D" path="{where}/{name}_{clip}.png" id="{clip}"]')
        frames = []
        for i, f in enumerate(a["frames"]):
            (x, y, fw, fh), (ox, oy) = f["region"], f["offset"]
            regions.append(f'[sub_resource type="AtlasTexture" id="{clip}_{i}"]\natlas = ExtResource("{clip}")\nregion = Rect2({x}, {y}, {fw}, {fh})\nmargin = Rect2({ox}, {oy}, {w - fw}, {h - fh})\n')
            frames.append(f'{{"duration": {float(f["ticks"])}, "texture": SubResource("{clip}_{i}")}}')
        clips.append(f'{{"frames": [{", ".join(frames)}], "loop": {str(a["loop"]).lower()}, "name": &"{clip}", "speed": 60.0}}')
    text = ['[gd_resource type="SpriteFrames" format=3]\n', *textures, "", *regions, "[resource]", f"animations = [{', '.join(clips)}]",
            f"metadata/density = {info['density']}", f"metadata/foot = Vector2({info['foot'][0]:g}, {info['foot'][1]:g})", ""]
    (out / f"{name}.tres").write_text("\n".join(text), encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("render", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--godot", metavar="res://…", help="also write a SpriteFrames whose sheets lie in this folder of the project")
    a = p.parse_args()
    card = json.loads((a.render / "card.json").read_text(encoding="utf-8"))
    colours, darker = palette(card["ramps"])
    w, h = card["canvas"]
    a.out.mkdir(parents=True, exist_ok=True)
    info = dict(name=card["name"], canvas=card["canvas"], density=card["density"], foot=card["foot"], ticksPerSecond=60, glowing=card["glowing"], animations={})
    for name, clip in card["animations"].items():
        frames = np.zeros((clip["frames"], h, w, 4), np.uint8)
        normals = np.zeros_like(frames)
        for i, frame in enumerate(frames):
            winner, tones, far, normal = reduce(*(a.render / f"{name}_{i}_{kind}.png" for kind in ("colour", "data", "normal")), card, colours)
            tones = clean(winner, separate(winner, tones, far, card, darker), card)
            frame[tones >= 0, :3] = colours[tones[tones >= 0]]
            frame[tones >= 0, 3] = 255
            normals[i, ..., :3] = np.round(normal * 127.5 + 127.5)
            normals[i][tones < 0] = 0
            normals[i, ..., 3] = frame[..., 3]
        sheet, looks, places = strip(frames, normals, card["compact"])
        Image.fromarray(sheet).save(a.out / f"{card['name']}_{name}.png")
        Image.fromarray(looks).save(a.out / f"{card['name']}_{name}_n.png")
        info["animations"][name] = dict(sheet=f"{card['name']}_{name}.png", normals=f"{card['name']}_{name}_n.png", loop=clip["loop"], frames=[dict(ticks=t, **f) for t, f in zip(clip["ticks"], places)])
        print(card["name"], name, clip["frames"], "drawings")
    (a.out / f"{card['name']}.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    if a.godot:
        godot(info, a.out, a.godot.rstrip("/"))


if __name__ == "__main__":
    main()
