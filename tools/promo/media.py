"""The pictures of the README that `preview.py` cannot make: the four places, the lamp around the dragon, the model that turns into pixels, and the cover.
py tools/promo/media.py <the same folder and ffmpeg as for promo.py> media"""
import pathlib
import runpy
import sys

import numpy as np
from PIL import Image

out = pathlib.Path(sys.argv.pop())
g = runpy.run_path(str(pathlib.Path(__file__).parent / "promo.py"), run_name="pictures")
stage, picture = g["stage"], lambda f: Image.fromarray(np.clip(f, 0, 255).astype(np.uint8))


def film(name, shots, quality=84):
    shots[0].save(out / name, save_all=True, append_images=shots[1:], duration=100, loop=0, quality=quality, method=6)
    print(name, (out / name).stat().st_size // 1024, "KB", len(shots))


LIVES = {"cathedral": ("bone_king", 520), "grotto": ("colossus", 500), "ramparts": ("dragon", 440), "foundry": ("broodmother", 440)}
for place, (who, x) in LIVES.items():
    shots = []
    for n in range(24):
        t = n / 10
        g["room"](stage, place, t)
        g["actor"](stage, who, t, x, [])
        g["before"](stage, place, t)
        shots.append(picture(stage.finish((0.64, 0.62, 0.76))))
    film(f"{place}.webp", shots)
shots = [picture(g["making"](24 + 5.95 + n / 10)[:, 240:1680]).resize((720, 540), Image.BOX) for n in range(20)]
film("lit.webp", shots, 88)
fly, shots = g["sprite"]("dragon"), []
for n in range(0, 420, 4):
    shot = Image.new("RGB", (680, 400), "#1e2030")
    if n < 270:
        p = Image.open(g["folder"] / f"tt/{n:03}.png").convert("RGBA").resize((680, 400), Image.LANCZOS)
        shot.paste(p, (0, 0), p)
    else:
        d = fly.at("fly", (n - 120) // 5 * 5 / 60 + 0.001)
        x, y = (int(a - round(b * 2)) for a, b in zip(d.at, fly.info["foot"]))
        shot.paste(Image.fromarray(d.colour), (x, y), Image.fromarray((d.on * 255).astype(np.uint8)))
    shots.append(shot.crop((0, 0, 560, 400)))
shots[0].save(out / "turn.webp", save_all=True, append_images=shots[1:], duration=66, loop=0, quality=84, method=6)
f = g["world"](41.8)
Image.fromarray(np.clip(f, 0, 255).astype(np.uint8)).resize((960, 540), Image.NEAREST).save(out / "cover.png", optimize=True)
