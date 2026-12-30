# Modelling

## Ramps

`{"coat": ["#10202c", …, "#b0d9ac"]}`, from shadow to light.

- Six tones for what covers much of the body, five for the rest, four for small things and for what glows. The last tone is the rim light, which comes from behind and above.
- Let the hue wander: shadows towards blue or violet, light towards yellow. A ramp that only gets lighter looks like plastic.
- Neighbouring materials need different values, not only different hues. Without an outline the value is all that separates them.
- The creature is lighter and stronger in colour than the place it stands in.

## Pieces

| For | Take |
|---|---|
| masses, joints | `ball` |
| arms, legs, necks, snouts | `limb`, thick where it leaves the body |
| hair, claws, feathers | `tuft`, with `curve` |
| ears, thorns, spikes | `spike` |
| tubes, horns, hooks | `sweep` with a radius at each point, `tube` for bent wires |
| belts, cuffs, windows | `ring` |
| armour, helmets | `plated`: few flat faces read as metal, a smooth ball reads as skin |
| blades, fins, badges | `plate`, with a `ridge` so that both halves take light differently |
| cloaks, skirts, banners | `cloth` on a `chain` |
| anything else | `mesh` |

- **Large, middle, small.** Three to five large masses, then ten or so middle ones, then details. When it does not read, the large ones are wrong; more details do not help.
- **Overlap.** A shoulder plate that covers the arm, a boot that covers the shin. Depth is what you see of it, since every edge gets its line.
- **Tufts break the silhouette.** Three of different length look like fur, five of the same like a comb.
- `fur = {"coat": 0.3}` lays noise along each piece, `wear` lays spots on metal and cloth.

## Weight

A pixel goes to the group that covers most of it, times its weight. 1 is a mass, 1.2 to 1.6 what lies on top, 1.8 to 2.4 straps, handles and buckles, 3 and more an eye.
Above 1.5 single pixels are kept; below, a lonely one takes the tone around it.

An eye wants at least two pixels, and an eyebrow or a socket in a dark tone above it. It is the first thing anybody looks at.

## Hidden pieces

Sparks, a flame, a flash: a bone in `hidden`, seen only in poses with `visible=("burst",)`. Hang it on what it comes from.

## Order of work

1. `hips`, `torso`, `chest`, `head` and the legs as bare limbs. Render. Are the proportions right?
2. What makes the silhouette: hood, mane, tail, weapon.
3. Armour, cloth, straps.
4. Face, then small lights.

Render after each. A mistake in 1 costs a minute there and an hour after 4.

## Textures

`c.textures = {"scale": ("scales", 3.4, 0.5)}` marks a material: the kind, the size of one mark in units, how strong it is. It only moves the border between two tones, so the palette stays.

| Kind | For | Try |
|---|---|---|
| `scales` | reptiles, roofs, mail | 2.8 to 3.6, 0.4 to 0.5 |
| `hammered` | moss, beaten metal, bark with lumps | 2 to 5, 0.3 |
| `cracks` | stone, old bone, dry earth | 5 to 9, 0.35 to 0.55 |
| `scratches` | worn steel, along the piece | 1, 0.45 |
| `grain` | horn, wood, cloth, along the piece | 1.6, 0.2 |

A mark smaller than two pixels turns into noise. Skin, faces and everything that glows look better without.
