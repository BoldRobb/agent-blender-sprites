# Scenery

What never moves is quicker and richer when an image model paints it: barrels, gears, windows, the far view. Any model that can leave the ground transparent will do.

## The sheet

Ask for **one sheet with single things**, "seen straight from the front, well apart, nothing touching, transparent ground, one light from above", and lay a picture of the place beside it, so
that all of it belongs together. 20 to 25 things a sheet. For the far view ask for a picture without foreground and with little contrast.

    python scripts/pieces.py look sheet.webp numbered.png       which number is what
    python scripts/pieces.py pack boiler.json out               atlas and regions
    python scripts/pieces.py backdrop far.webp back.png         mirrored, so that it goes on without a seam

```json
{"density": 2, "colours": 72, "pieces": {"furnace": {"sheet": "sheet.webp", "number": 0, "height": 44}, "barrel": {"sheet": "sheet.webp", "number": 13, "height": 26, "light": 0.9}}}
```

`height` is in units of the game, so a barrel is as large as it should be beside the hero, whatever the painter thought.

## So that the creatures stay in front

- Ground to walk on has a light edge, everywhere the same.
- The wall behind is darker and greyer than any creature, the far view more so.
- Turn down whole pieces with `light`, not the picture in the end.
- Keep one or two colours out of all scenery, for warnings and hits.
