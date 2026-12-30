# Posing

Angles are degrees, counter-clockwise as the camera sees it. So a positive `torso` leans **back**, a negative one forward. `aim` and `holds` are directions: 0 ahead, 90 up, -90 down.

## Two legs: `stance`

```python
stance(c, hips=(-1.8, -0.6), torso=8, head=2, near=(-6, 0, 0), far=(4.4, 0, 0), hand_near=(0.4, 3.0), holds=112, grip=-5)
```

- `hips`: how far they are from where they stand at rest. Weight is lowered hips.
- `near`, `far`: x, height and turn of each foot. They stay where you put them whatever the body does.
- `hand_near`: from its shoulder. `holds`: where the weapon points. `grip`: how far along it the other hand is; it finds its way.
- `torso` and `head` are absolute. A head that keeps looking ahead while the body turns makes the pose.

`walk` gives steps with weight. The foot on the ground goes back as fast as the ground does: for a stride of 6.5 and 8 drawings of 6 ticks the creature moves 26 units in 48 ticks, 32.5 a second. Other speeds slide.

## Other bodies

`c.reach(pose, upper, lower, target, bend)` brings the end of two bones to a point, `c.aim(pose, bone, degrees)` turns one to a direction. Write one function that takes what matters
(where the paws are, how the back bends) and returns a pose, as `fox.py` does; then a gallop is some lines of sine.

`tentacle(c, pose, bones, tip, side)` places many bones by their end. Too long bends, too short stretches. Stretch little: a tentacle twice its length looks like a thread.

## Blows

- **Six poses, then `blow(start, keys)`**: wind-up, its end, first hit, last hit, recovery, almost back.
- The wind-up goes away from the goal, and its end is held longest: 8 to 12 ticks. The player has to be able to read it.
- The hit is the longest line of the body, from the back foot to the tip of the weapon, for 1 to 4 ticks.
- Between wind-up and hit there is one drawing, not three.
- The hips go first, the weapon last. On the way back the weapon still falls when the body has already stopped.
- Hit from another stance than it came from, or it looks like a machine.

## Chains

```python
c.chain(bones, "cloak", "chest", [points…], stiffness=0.03, limits=(-80, 34))
```

Before `skeleton`. `stiffness`: how much it wants back to its shape; 0 is a rope, 0.2 a tail with a will. `drag`: near 1 it swings for long. `limits`: how far it may open, so that a cloak does not go
through the back. In `animate`, `wind=(-0.05, 0)` blows it backwards while running, `start=` is the pose before, `loop=True` makes last and first fit.

## Standing

Six drawings, 50 to 60 ticks. Hips a little down and up, the chest later, the head against it, the weapon last. If only the cloth moves, it is a scarecrow.

## In between

`mix(a, b, t)` blends angles, so planted feet drift when two poses are far apart. Then blend the numbers you give to `stance` or your own function and let the legs find the ground again.

## Look for

- a foot that sinks, floats or slides
- a hand beside the handle
- knees and elbows that flip from one drawing to the next: `bend` or the target is wrong
- the far arm lost behind the body in every drawing
- a move that needs its effect to be understood
