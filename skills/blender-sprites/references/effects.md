# Effects

Sparks, smoke, lightning and trails are pieces like any other, so they share the palette and the pixels of the creature and are always where its hand is. The tools are in `scripts/effects.py`.

```python
from effects import bolt, puffs, show, stages, star, streaks, wave

charge = stages(bones, "charge", "hand_near", (40, -9, 60), 3)    # before c.skeleton: three bones, one for each drawing of the effect
c.skeleton(bones)
c.hidden = charge
for i, bone in enumerate(charge):
    streaks(c, bone, (40, -9, 60), 30 - 8 * i, 16 - 6 * i, "fire", bone, 14, seed=i)
show(poses, {1: charge[:1], 2: charge[1:2], 3: charge[2:]})        # before c.animate: drawing -> what it shows
```

| | |
|---|---|
| `star` | the flash of a hit |
| `streaks` | sparks; with `near` larger than `far` they fly inwards, for something that gathers |
| `wave` | a crescent: the ground wave, the trail of a blade, a gust |
| `bolt` | lightning with a branch |
| `puffs` | smoke, dust |

- Hang it on the bone it comes from. What stays behind when the body moves on hangs on `hips`.
- **Announce, hit, echo.** Two or three drawings that gather, one flash that is the largest of all, three or four that die away and get smaller, not paler: there is no transparency.
- The brightest tone belongs to one drawing. If every drawing has a white star, none is a hit.
- No two stages alike. Change the seed and turn the star.
- The body is turned a little to the camera, so an effect with a smaller `y` than the hand appears beside it. Move its x by `(y of the hand - y of the effect) * SKEW` (from `creature`).
- Name their materials in `glowing`. A blade's trail is three `wave`s or plates over each other: wide and dark, narrower, a white edge.
- Ambience needs little: a flame at the eye, motes over a crystal, breath in the cold. Cycle four stages through a loop.
