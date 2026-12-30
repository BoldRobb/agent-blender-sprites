# Places

A place is written like a creature. Each of its layers hangs on a bone of its own, and each layer is an "animation": one drawing if it stands still, several if water falls or flames burn. So a place has
the ramps, textures, edges and normal maps of everything else.

```python
c = Creature("cathedral", (640, 270), RAMPS, ground=31, center_x=0)      # 1280 x 540 pixels, the floor 62 pixels above the lower edge
bones = {"place": (None, (0, 0, -300), (0, 0, -290))}
for layer in ("far", "mid", "near", "front"):
    bones[layer] = ("place", (0, 0, -300), (0, 0, -290))     # hidden layers shrink to a dot at the head of their bone: below the picture nobody sees it
c.skeleton(bones)
c.rig.rotation_euler.z = 0                                               # seen straight on; only creatures are turned a little
c.hidden = ("far", "mid", "near", "front")
…pieces with bone "far", "mid", …
still = lambda *visible: {"root": (0, 0), "visible": visible}
c.animate("far", [still("far")], [1])
```

- **Far to near:** `far` is a silhouette with few tones and little contrast, `mid` has the architecture that makes the place, `near` is what creatures stand on and between, `front` is a few dark shapes that pass before the camera.
- Give each layer its own ramps: the farther, the closer to the colour of the air. The sky is not a layer, `scene.py` paints it.
- Layers move at different speeds, so each one covers the whole width and none has a hard end inside it.
- **Leave the middle free.** Large shapes at the sides, a quiet band where creatures stand out. Their lightest tones must stay the lightest in the picture; the place is darker than who lives in it.
- Give the same group name to things that never touch: hundreds of groups on a picture this large take memory and time.
- One idea for each place, repeated: arches, chains, roots. Then break it once: a fallen pillar, one lit window.
- Things that burn or shine have a material in `glowing`; say in a comment at the top where lights should stand, in pixels from the upper left corner.
