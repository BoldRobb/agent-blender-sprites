<h1 align="center">agent-blender-sprites</h1>
<p align="center">Your coding agent writes a creature as a Python script. Blender renders it. Animated pixel art comes out, with normal maps for your lights.</p>
<p align="center"><a href="README.es.md">Español</a> · <a href="#creatures">Creatures</a> · <a href="#places">Places</a> · <a href="#how-it-works">How it works</a> · <a href="#try-it">Try it</a> · <a href="#with-an-agent">With an agent</a> · <a href="skills/blender-sprites/SKILL.md">The skill</a></p>

https://github.com/user-attachments/assets/2a162759-9067-4cec-b293-6870b352133c

**Nobody painted a pixel of this.** Every creature and every place here is a text file of 90 to 740 lines. No image model, no key, no asset pack: Blender, Python, and an agent that can write code.

## Creatures

Six large ones, up to 680 pixels wide with their effects, and three small ones to learn from. All of them are in the repository and free to use.

| | |
|---|---|
| ![The dragon breathes, spits fire and flies](media/dragon.webp) | ![The horseman gallops, rears and sweeps his halberd](media/horseman.webp) |
| **[The dragon](examples/dragon.py)** · fire climbs its neck before it comes out | **[The hollow rider](examples/horseman.py)** · horse and rider are one skeleton |
| ![The broodmother walks, strikes, spits and screams](media/broodmother.webp) | ![The bone king stands, walks, strikes and calls the dead](media/bone_king.webp) |
| **[The broodmother](examples/broodmother.py)** · eight legs that find the ground themselves | **[The bone king](examples/bone_king.py)** · a torn cloak, a trail of light, ghosts |
| ![The colossus stands, walks and breaks the ground](media/colossus.webp) | ![The duelist runs, rolls, parries and cuts three times](media/duelist.webp) |
| **[The colossus](examples/colossus.py)** · cracked stone, moss, crystals out of the ground | **[The duelist](examples/duelist.py)** · nine moves, each led by the scarf |

## Places

A place is written like a creature: each layer hangs on a bone, so water falls, flags wave and gears turn with the same few lines.

| | |
|---|---|
| ![A ruined cathedral with a rose window](media/cathedral.webp) | ![A crystal cave with a waterfall and a stone face](media/grotto.webp) |
| [`cathedral.py`](examples/places/cathedral.py) | [`grotto.py`](examples/places/grotto.py) |
| ![Battlements at sunset](media/ramparts.webp) | ![A foundry inside a volcano](media/foundry.webp) |
| [`ramparts.py`](examples/places/ramparts.py) | [`foundry.py`](examples/places/foundry.py) |

## Lit by your game

![A lamp goes around the dragon and every scale answers](media/lit.webp)

Each sheet comes with a normal map in the same places, so torches, spells and lightning fall on the sprite from where they burn. [`scene.py`](skills/blender-sprites/scripts/scene.py) shows it before
you have a game: it puts creatures in a place and lights them. The film above was made with it.

## How it works

![The dragon is put together piece by piece in Blender, turns around once, and becomes pixel art](media/turn.webp)

1. **Pieces on bones.** A body is some 50 to 2,000 simple solids: balls, limbs, tufts, plates, cloth. Each hangs on a bone and belongs to a group.
2. **Flat tones.** There is no lamp. The angle between a face and the light picks one colour out of a ramp of four to six, so nothing outside the palette can appear.
3. **Textures move the border between two tones**: scales, cracks, scratches, grain, dents. They add detail without adding a colour.
4. **One tone a pixel.** The render is six times too large. A pixel goes to the piece that covers most of it and takes that piece's most frequent tone. Colours are never mixed.
5. **Edges instead of an outline.** Where one group lies in front of another, the one behind gets a tone darker along the border.

![A fox runs four times: as coloured pieces, in flat tones, as pixels, and with darker edges between its parts](media/stages.webp)

**Poses say where things are, not how joints turn.** "Both feet here, the hand there, the spear pointing up": the elbows and knees follow. Cloaks, scarves and tails are not posed at all.
They are chains that fall and come along late, tick by tick, so they fit every move. **Effects are pieces too**, so fire, sparks and lightning share the palette and never leave the hand they come from.

### The idea is not new

*Dead Cells* made its characters this way: simple 3D models, rendered tiny and without antialiasing, animated from pose to pose, and exported with a normal map for a toon shader. Its artist
Thomas Vasseur [wrote down how](https://www.gamedeveloper.com/production/art-design-deep-dive-using-a-3d-pipeline-for-2d-animation-in-i-dead-cells-i-), and it is well worth reading. What is
different here: the model is not made by hand in a 3D program but written as text, so an agent can make it, change it, and read what changed. We have nothing to do with the game or its makers.

## Try it

You need [Blender](https://www.blender.org) 5.2, Python 3.10 or later with `numpy` and `pillow`, and nothing else: no graphics card, no key, no service.

```bash
git clone https://github.com/BoldRobb/agent-blender-sprites && cd agent-blender-sprites
pip install numpy pillow
./build.sh fox        # some 10 s; ./build.sh alone makes everything, some 20 minutes
python skills/blender-sprites/scripts/scene.py examples/sprites/dragon lit.webp --clip fire --place examples/sprites/cathedral
```

`BLENDER=/path/to/blender` if it is not in your PATH. On Windows run it in Git Bash. The sprites land in `examples/sprites`, a moving preview in `media`.

Small ones to begin with: [`lamplighter.py`](examples/lamplighter.py) (two legs, a cloak, a lamp on a hook), [`fox.py`](examples/fox.py) (four legs, fur, a gallop), [`bellfish.py`](examples/bellfish.py)
(tentacles placed by their tips).

![The lamplighter stands, walks and strikes](media/lamplighter.webp)
![The fox stands, runs and pounces](media/fox.webp)
![The bellfish drifts and lashes out](media/bellfish.webp)

You get a sheet and a normal map for each animation, a `.json` with regions, offsets and times for any engine, and a `SpriteFrames` for Godot, which we loaded in 4.7.2.

## With an agent

[`skills/blender-sprites`](skills/blender-sprites) is a skill with the tools inside: copy the folder to where your agent keeps its skills (`~/.claude/skills` for Claude Code) and ask for a creature.
The rider, the broodmother, the duelist and the places were made exactly so: a paragraph of idea, the skill, and an agent that looks at its own pictures.

```text
Use blender-sprites. A stout badger blacksmith with a hammer as long as he is tall, for a side-view action game: standing, walking,
and one heavy blow. Show me the standing drawing enlarged before you animate anything.
```

| The guides | |
|---|---|
| [Modelling](skills/blender-sprites/references/modelling.md) | which piece for what, groups, weights, ramps, textures |
| [Posing](skills/blender-sprites/references/posing.md) | stances, walks, blows, chains, tentacles |
| [Effects](skills/blender-sprites/references/effects.md) | flashes, sparks, lightning, smoke, trails |
| [Places](skills/blender-sprites/references/places.md) | layers, light, leaving room for who lives there |
| [Painted things](skills/blender-sprites/references/scenery.md) | for many small props: paint a sheet, cut it out |

## Where it comes from

We built it for our own action game: two playable beasts with ten forms each, enemies and bosses. **6,462 drawings in 102 sets**, and nobody painted any of them. A full playable form has 24
animations; change a claw, run it again, and all of them have it.

![Thirteen creatures of our game in a row, all of them breathing or walking](media/cast.webp)

On the left what an image model painted from our words, on the right what the script makes of it, in motion:

![A wolf with a trap for a jaw, and one with two spirit wolves on its back](media/concept-1.webp)
![A wolf that carries its cell door, and one with eight legs](media/concept-2.webp)

| | |
|---|---|
| ![A fight against a walking boiler](media/game-boiler.webp) | ![A fight in front of a huge moon](media/game-moon.webp) |

## What went wrong

- **Everything looked like balloons** until the tones got texture, and metal got few flat faces. Round and smooth is the enemy at this size.
- **Without an outline the parts melt together.** Give what must be told apart a group of its own; the darker edge does the rest.
- **Small things vanish.** An eye covers less of a pixel than the head around it, and loses. It needs a weight, so that it wins.
- **Effects took the place of poses.** If a blow does not read without its trail, the trail does not save it.
- **A stretched bone stretches its children too**, and theirs again. Tentacles became threads. Bones here do not hand on their size.
- **An image model cannot animate this.** Asked for the next drawing, it changes the buckle, the claws, the number on the tag.

**When painting is better:** for one hero with a handful of moves, painted frames look richer, and [Agent Sprite Forge](https://github.com/0x0funky/agent-sprite-forge) shows how
far that goes. Scripts win when there are many moves, many variants, or a design that keeps changing.

## Limits

- Side view only. The creature looks to the right; the game mirrors it (and turns the red channel of the normal map around).
- Tried with Blender 5.2 on Windows. The normal maps were tried in `scene.py`, not yet in an engine.
- Our game's creatures were made with the version these tools come from, which is in Spanish.
- Nobody but us has used it yet. [Tell us](https://github.com/BoldRobb/agent-blender-sprites/issues) what breaks.

## Licence

The tools, the guides and everything in `examples/` with its sprites are free under the [MIT licence](LICENSE).

**The art of our game is not.** `cast`, `concept-*` and `game-*` in `media/` are shown here as results. All rights reserved; please do
not use them in your work, and not to train models. The concepts were painted with OpenAI's image model and chosen, cut and reworked by us.
