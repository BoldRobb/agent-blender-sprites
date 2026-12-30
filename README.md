<h1 align="center">scripted-sprites</h1>
<p align="center">Creatures written as code. Blender renders them, and animated pixel art comes out.</p>
<p align="center"><a href="README.es.md">Español</a> · <a href="#try-it">Try it</a> · <a href="#how-it-works">How it works</a> · <a href="#what-came-out">What came out</a> · <a href="#what-went-wrong">What went wrong</a> · <a href="skills/scripted-sprites/SKILL.md">For your agent</a></p>

https://github.com/user-attachments/assets/742b9de8-fa2e-4a1c-accb-6f843d3f1148

![Thirteen creatures of our game in a row, all of them breathing or walking](media/cast.webp)

This is how we make the creatures of our action game: two playable beasts with ten forms and three megas each, enemies and bosses. **6,462 drawings in 102 sets, and nobody
painted any of them.** A coding agent writes a Python script for each creature, Blender renders it without a window, and a second script turns the renders into pixels.

Change a colour, a claw or the angle of a knee, run it again, and ten seconds later every drawing of the creature has it.

## How it works

![A fox runs four times: as coloured pieces, in flat tones, as pixels, and with darker edges between its parts](media/stages.webp)

1. **Pieces on bones.** A body is some 50 to 150 simple solids: balls, limbs, tufts, plates, cloth. Each hangs on a bone and belongs to a group.
2. **Flat tones.** There is no lamp. The angle between a face and the light picks one colour out of a ramp of four to six, so nothing outside the palette can appear.
3. **One tone a pixel.** The render is six times too large. A pixel goes to the piece that covers most of it and takes that piece's most frequent tone. Colours are never mixed.
4. **Edges instead of an outline.** Where one group lies in front of another, the one behind gets a tone darker along the border. The far arm and leg are a tone darker as a whole.

**Poses say where things are, not how joints turn.** "Both feet here, the hand there, the spear pointing up": the elbows and knees follow. Cloaks, scarves and tails are not posed at
all. They are chains that fall and come along late, tick by tick, so they fit every move.

![Six drawings of a wolf that strikes with the door of its cell](media/drawings-wolf.webp)
![Nine drawings of a fish man who thrusts a trident](media/drawings-lancer.webp)

<sub>Two blows, drawing by drawing. The wind-up is slow, the hit takes one or two ticks, and there is hardly anything between them: speed is a gap.</sub>

## What came out

**From concept to sprite.** On the left is what an image model painted from our words, on the right what the script makes of it, in motion.

![A wolf with a trap for a jaw, and one with two spirit wolves on its back](media/concept-1.webp)
![A wolf that carries its cell door, and one with eight legs](media/concept-2.webp)
![A wolf with the arm of its predecessor, and one that opens from neck to belly](media/concept-3.webp)

**In the game**, with its lights and effects:

| | |
|---|---|
| ![A fight against a walking boiler](media/game-boiler.webp) | ![A fight in front of a huge moon](media/game-moon.webp) |

| Counted | |
|---|---|
| Creatures, objects and effects with drawings of their own | 102 sets |
| Drawings | 6,462: 1,987 of the wolf, 2,848 of the fish, 1,627 of everybody else |
| A full playable form | 24 animations, about 140 drawings |
| An enemy with 8 animations, 42 drawings | about 10 s from script to sprites (Ryzen 7 9700X) |
| Painted or retouched by hand | none |

## Try it

You need [Blender](https://www.blender.org) 5.2, Python 3.10 or later with `numpy` and `pillow`, and nothing else: no graphics card, no key, no service.

```bash
git clone https://github.com/BoldRobb/scripted-sprites && cd scripted-sprites
pip install numpy pillow
./build.sh            # or: ./build.sh fox
```

`BLENDER=/path/to/blender` if it is not in your PATH. On Windows run it in Git Bash. The sprites land in `examples/sprites`, a moving preview in `media`.

| [`lamplighter.py`](examples/lamplighter.py) | [`fox.py`](examples/fox.py) | [`bellfish.py`](examples/bellfish.py) |
|---|---|---|
| two legs, a cloak, a lamp on a hook, a flame only one blow shows | four legs, hair that follows the body, a gallop | no legs: tentacles placed by their tips |

![The lamplighter stands, walks and strikes](media/lamplighter.webp)
![The fox stands, runs and pounces](media/fox.webp)
![The bellfish drifts and lashes out](media/bellfish.webp)

You get a sheet for each animation, a `.json` with regions, offsets and times for any engine, and a `SpriteFrames` for Godot, which we loaded in 4.7.2.

## With an agent

The scripts were written by a coding agent, and so can yours be. [`skills/scripted-sprites`](skills/scripted-sprites) is a skill with the tools inside: copy the folder to where your
agent keeps its skills (`~/.claude/skills` for Claude Code) and ask for a creature.

```text
Use scripted-sprites. A stout badger blacksmith with a hammer as long as he is tall, for a side-view action game: standing, walking,
and one heavy blow. Show me the standing drawing enlarged before you animate anything.
```

| The guides | |
|---|---|
| [Modelling](skills/scripted-sprites/references/modelling.md) | which piece for what, groups, weights, ramps |
| [Posing](skills/scripted-sprites/references/posing.md) | stances, walks, blows, chains, tentacles |
| [Scenery](skills/scripted-sprites/references/scenery.md) | the places, which we do paint |

**Scenery is another matter.** Things that never move are painted by an image model on one sheet with a transparent ground. A script cuts them out, brings them to size and packs them.

![A sheet of 24 painted things with their numbers, and the same as small sprites](media/scenery.webp)

## What went wrong

- **Everything looked like balloons** until the tones got noise that follows the hair, and metal got few flat faces. Round and smooth is the enemy at this size.
- **Without an outline the parts melt together.** Give what must be told apart a group of its own; the darker edge does the rest.
- **Small things vanish.** An eye covers less of a pixel than the head around it, and loses. It needs a weight, so that it wins.
- **Fur and hands stay the weak spot.** Beside its concept a sprite still shows that it is made of lumps. That is the price of having 24 moves that all fit together.
- **A stretched bone stretches its children too**, and theirs again. Tentacles became threads. Bones here do not hand on their size.
- **An image model cannot animate this.** Asked for the next drawing, it changes the buckle, the claws, the number on the tag. We only ask it for concepts and for things that stand still.

**When painting is better:** for one hero with a handful of moves, painted frames look richer, and [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge) shows how
far that goes. Scripts win when there are many moves, many variants, or a design that keeps changing.

## Limits

- Side view only. The creature looks to the right; the game mirrors it.
- Tried from 14 to 170 pixels of height, with Blender 5.2 on Windows. The three examples were built with the tools as they are here; the game's creatures were made with the version they
  come from, which is in Spanish. One of its enemies, built with both, comes out the same in at least 98.5 % of its pixels.
- Nobody but us has used it yet. [Tell us](https://github.com/BoldRobb/scripted-sprites/issues) what breaks.

## Licence

The tools, the guides and the three examples with their sprites are free under the [MIT licence](LICENSE).

**The art of our game is not.** `cast`, `concept-*`, `drawings-*`, `game-*` and `scenery` in `media/`, and the film above, are shown here as results. All rights reserved; please do
not use them in your work, and not to train models. The concepts and the scenery were painted with OpenAI's image model and chosen, cut and reworked by us.
