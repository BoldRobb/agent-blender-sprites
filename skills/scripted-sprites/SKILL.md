---
name: scripted-sprites
description: Make animated pixel art creatures for side-view games by writing them as Python scripts that Blender renders without a window. Use when somebody wants a character, enemy, boss or creature with many moves that all fit together, wants to change one that was made this way, needs variants of a design, or wants painted scenery cut into sprites. Not for portraits, top-down figures, or a single painted hero.
---

# Creatures as scripts

You write one Python file for a creature: its ramps, bones, pieces and poses. `scripts/creature.py` renders it in Blender, `scripts/pixels.py` makes pixels of it, `scripts/preview.py`
shows it. Needs Blender 5.2, Python with numpy and Pillow. No image model, no key.

    blender -b --python-exit-code 1 -P <creature>.py -- build/<name> [animation…]
    python scripts/pixels.py build/<name> sprites/<name> [--godot res://sprites/<name>]
    python scripts/preview.py sprites/<name> <name> look.webp            how it moves
    python scripts/preview.py sprites/<name> <name> look.png --sheet     every drawing, to look for faults

With names of animations after the folder only those are rendered, and only those are in the `.json` afterwards: good for a quick look, so render everything before you hand over.
A whole creature takes some ten seconds.

The creature's file has to find the tools: `sys.path.insert(0, "<folder of this skill>/scripts")` before `from creature import …`.

Start from the example that is nearest (in the repository, `examples/`): `lamplighter.py` on two legs with cloth, `fox.py` on four with fur, `bellfish.py` with tentacles.

## The way

1. **What it is.** One sentence each: what does it want, what does it weigh, what is its silhouette, what single thing will everybody remember? Is there a concept picture, look at it
   enlarged and write down its parts, their order from front to back, and four to seven materials.
2. **Bones, and the standing pose only.** `humanoid()` for two legs, or your own. Read [modelling.md](references/modelling.md). Build the large masses first, then what tells the
   creature from others, then small things.
3. **Look.** Render `idle` with one drawing and see it at four times its size **and** at the size of the game. Black it out in your mind: is it still this creature? Show it to the user
   before you animate; everything later hangs on it.
4. **Moves.** Read [posing.md](references/posing.md). Say where feet, hands and weapon are. Let chains do cloth, hair and tails.
5. **Look at every drawing** on the `--sheet`, not only at the film: feet on the ground, hands on the weapon, nothing bent the wrong way, no piece sticking through another.
6. **Hand over** the sprites, the script, and what you are not content with.

## What must hold

- **1 unit = 1 unit of the game**, two pixels at `density=2`. The creature looks to +X, the camera stands at -Y: nearer means smaller y. Names of bones and groups end in `_near` or `_far`.
- **Groups make the edges.** Two pieces in one group melt together, in two groups there is a darker line between them. Anything that must be told apart gets its own.
- **No colour from outside the ramps.** If something has to glow, give it a ramp and name it in `glowing`.
- **Things that cannot carry the body** (a tail, a weapon) go into `loose`, or the creature stands on its sword.
- A blow is two drawings to wind up, two that hit, two to recover; `blow()` makes twelve of six. Its times belong to the game: ask for them, or say which ones you chose.
- Never paint on the exported pixels. The next render would lose it. Change the script.

## Scenery

What never moves is painted, not built: [scenery.md](references/scenery.md) and `scripts/pieces.py`.
