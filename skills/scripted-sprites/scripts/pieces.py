"""From a painted sheet to scenery: cuts out the single things, brings them to their size in dots and packs them. Needs Pillow, numpy.

python pieces.py look <sheet.webp> <numbered.png>     what there is on the sheet, each thing with its number
python pieces.py pack <recipe.json> <out folder>      the atlas and where everything is in it
python pieces.py backdrop <picture> <out.png> [width height colours]

The sheet has to have a transparent ground. A recipe: {"density": 2, "colours": 72, "pieces": {"barrel": {"sheet": "pieces_1.webp",
"number": 3, "height": 24, "light": 0.9, "crop": [0, 0, 1, 1]}}}. `height` is in units of the game, `crop` in parts of the piece.
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter


def solid(picture):
    return picture.getchannel("A").point(lambda v: 255 if v > 110 else 0)


def things(picture, least=900, join=5):
    """Everything that stands alone on the sheet, from above to below and from left to right."""
    small = solid(picture).resize((picture.width // 4, picture.height // 4), Image.BOX).point(lambda v: 255 if v > 40 else 0)
    small = np.asarray(small.filter(ImageFilter.MaxFilter(join))) > 0
    labels, boxes = np.zeros(small.shape, int), []
    for y0, x0 in zip(*np.nonzero(small)):
        if labels[y0, x0]:
            continue
        n, todo, box, area = len(boxes) + 1, [(y0, x0)], [x0, y0, x0, y0], 0
        labels[y0, x0] = n
        while todo:
            y, x = todo.pop()
            area += 1
            box = [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < small.shape[0] and 0 <= nx < small.shape[1] and small[ny, nx] and not labels[ny, nx]:
                    labels[ny, nx] = n
                    todo.append((ny, nx))
        boxes.append((area * 16, [int(v) * 4 for v in (box[0], box[1], box[2] + 1, box[3] + 1)], n))
    out = []
    for area, box, n in boxes:
        if area >= least:
            mask = Image.fromarray(((labels == n) * 255).astype(np.uint8)).resize(picture.size, Image.NEAREST)
            alone = picture.copy()
            alone.putalpha(ImageChops.darker(picture.getchannel("A"), mask))
            alone = alone.crop(box)
            out.append((box, alone.crop(solid(alone).getbbox())))
    out.sort(key=lambda p: (round((p[0][1] + p[0][3]) / 2 / (picture.height / 4.2)), p[0][0]))
    return out


def to_dots(piece, height, light=1.0, colours=72):
    """Average, sharpen, few colours, hard edge. Averaging colour times alpha keeps the ground out of the rim."""
    width = max(1, round(piece.width * height / piece.height))
    data = np.asarray(piece).astype(float)
    data[..., :3] *= data[..., 3:] / 255
    planes = [np.asarray(Image.fromarray(data[..., i].astype(np.float32)).resize((width, height), Image.BOX)) for i in range(4)]
    alpha = np.maximum(planes[3], 1)
    colour = np.stack([np.clip(planes[i] * 255 / alpha * light, 0, 255) for i in range(3)], -1).astype(np.uint8)
    out = Image.fromarray(colour).filter(ImageFilter.UnsharpMask(0.8, 70, 2)).quantize(colours, Image.MEDIANCUT, dither=Image.NONE).convert("RGBA")
    out.putalpha(Image.fromarray(((planes[3] > 128) * 255).astype(np.uint8)))
    return out


def look(sheet, out):
    picture = Image.open(sheet).convert("RGBA")
    shown = Image.new("RGB", picture.size, "#1e2030")
    shown.paste(picture, (0, 0), picture)
    d = ImageDraw.Draw(shown)
    for n, (box, _) in enumerate(things(picture)):
        d.rectangle(box, outline="#ffb43d", width=3)
        d.text((box[0] + 8, box[1] + 4), str(n), fill="#ffffff", font_size=36, stroke_width=3, stroke_fill="#000000")
    shown.save(out)


def pack(recipe, out):
    recipe, out = Path(recipe), Path(out)
    r = json.loads(recipe.read_text(encoding="utf-8"))
    sheets = {s: [p for _, p in things(Image.open(recipe.parent / s).convert("RGBA"))] for s in {p["sheet"] for p in r["pieces"].values()}}
    made = []
    for name, p in r["pieces"].items():
        piece = sheets[p["sheet"]][p["number"]]
        if "crop" in p:
            x0, y0, x1, y1 = p["crop"]
            piece = piece.crop((int(x0 * piece.width), int(y0 * piece.height), int(x1 * piece.width), int(y1 * piece.height)))
            piece = piece.crop(solid(piece).getbbox())
        made.append((name, to_dots(piece, round(p["height"] * r.get("density", 2)), p.get("light", 1.0), r.get("colours", 72))))
    made.sort(key=lambda m: -m[1].height)
    wide = max(512, max(m[1].width for m in made) + 2)
    places, x, y, row = {}, 1, 1, 0
    for name, piece in made:
        if x + piece.width > wide - 1:
            x, y, row = 1, y + row + 2, 0
        places[name] = [x, y, piece.width, piece.height]
        x, row = x + piece.width + 2, max(row, piece.height)
    atlas = Image.new("RGBA", (wide, y + row + 1))
    for name, piece in made:
        atlas.paste(piece, tuple(places[name][:2]))
    out.mkdir(parents=True, exist_ok=True)
    atlas.save(out / f"{recipe.stem}.png")
    (out / f"{recipe.stem}.json").write_text(json.dumps(places, indent=1), encoding="utf-8")
    print(out / f"{recipe.stem}.png", atlas.size, len(made), "pieces")


def backdrop(picture, out, width=960, height=640, colours=96):
    """Beside it lies its mirror image, so that it can go on for ever without a seam."""
    image = Image.open(picture).convert("RGB").resize((int(width), int(height)), Image.LANCZOS)
    image = image.point(lambda v: int(v * 0.88)).quantize(int(colours), Image.FASTOCTREE, kmeans=3, dither=Image.NONE).convert("RGB")
    both = Image.new("RGB", (image.width * 2, image.height))
    both.paste(image, (0, 0))
    both.paste(image.transpose(Image.FLIP_LEFT_RIGHT), (image.width, 0))
    both.save(out)


if __name__ == "__main__":
    todo = {"look": look, "pack": pack, "backdrop": backdrop}
    if len(sys.argv) < 4 or sys.argv[1] not in todo:
        sys.exit(__doc__)
    todo[sys.argv[1]](*sys.argv[2:])
