"""See the animations of `pixels.py` move. Needs Pillow.

python preview.py <folder of the sprites> <name> [out.webp] [--scale 4] [--ground 1e2030] [--sheet]

A WebP with all animations side by side at the speed of the game, standing on one ground line; with --sheet every drawing beside the
other as one PNG, to look for faults.
"""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw


def drawings(folder, name):
    """{animation: ([(picture on the whole canvas, ticks)], loop)}"""
    info = json.loads((Path(folder) / f"{name}.json").read_text(encoding="utf-8"))
    out = {}
    for clip, a in info["animations"].items():
        sheet = Image.open(Path(folder) / a["sheet"]).convert("RGBA")
        frames = []
        for f in a["frames"]:
            x, y, w, h = f["region"]
            canvas = Image.new("RGBA", tuple(info["canvas"]))
            canvas.paste(sheet.crop((x, y, x + w, y + h)), tuple(f["offset"]))
            frames.append((canvas, f["ticks"]))
        out[clip] = frames, a["loop"]
    return info, out


def at(frames, loop, tick, rest=24):
    """The drawing at a moment. What does not loop waits a little on its last one and begins again."""
    total = sum(t for _, t in frames)
    tick %= total if loop else total + rest
    for picture, t in frames:
        if tick < t:
            return picture
        tick -= t
    return frames[-1][0]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", type=Path)
    p.add_argument("name")
    p.add_argument("out", type=Path, nargs="?")
    p.add_argument("--scale", type=int, default=4)
    p.add_argument("--ground", default="1e2030")
    p.add_argument("--seconds", type=float, default=4)
    p.add_argument("--only", nargs="*")
    p.add_argument("--sheet", action="store_true")
    a = p.parse_args()
    info, clips = drawings(a.folder, a.name)
    clips = {k: v for k, v in clips.items() if not a.only or k in a.only}
    # Only as much of the canvas as is ever used.
    boxes = [f.getbbox() for frames, _ in clips.values() for f, _ in frames]
    box = (min(b[0] for b in boxes) - 2, min(b[1] for b in boxes) - 2, max(b[2] for b in boxes) + 2, max(b[3] for b in boxes) + 3)
    w, h = box[2] - box[0], box[3] - box[1]
    back = "#" + a.ground
    if a.sheet:
        most = max(len(f) for f, _ in clips.values())
        sheet = Image.new("RGB", (w * most, h * len(clips)), back)
        for y, (frames, _) in enumerate(clips.values()):
            for x, (f, _) in enumerate(frames):
                part = f.crop(box)
                sheet.paste(part, (x * w, y * h), part)
        out = a.out or a.folder / f"{a.name}-sheet.png"
        sheet.resize((sheet.width * a.scale, sheet.height * a.scale), Image.NEAREST).save(out)
    else:
        film = []
        for tick in range(0, int(a.seconds * 60), 3):
            shot = Image.new("RGB", (w * len(clips), h), back)
            floor = round(-info["foot"][1] * info["density"]) - box[1]
            ImageDraw.Draw(shot).line((0, floor, shot.width, floor), "#3a3f58")
            for x, (frames, loop) in enumerate(clips.values()):
                part = at(frames, loop, tick).crop(box)
                shot.paste(part, (x * w, 0), part)
            film.append(shot.resize((shot.width * a.scale, shot.height * a.scale), Image.NEAREST))
        out = a.out or a.folder / f"{a.name}.webp"
        film[0].save(out, save_all=True, append_images=film[1:], duration=50, loop=0, lossless=True, method=6)
    print(out, out.stat().st_size // 1024, "KB")


if __name__ == "__main__":
    main()
