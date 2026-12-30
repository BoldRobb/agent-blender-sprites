"""A creature as a script: pieces, bones, poses and the two renders that `pixels.py` turns into pixel art. Runs inside Blender.

One unit of Blender is one unit of the game. The creature looks towards +X, Z is up, the camera stands at -Y. Names that end in
`_near` belong to the side next to the camera, `_far` to the other one.
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

OVERSAMPLE = 6
# The body is turned a little towards the camera, so that both arms and both legs can be seen.
TURN = -22
LIGHT = Vector((0.35, -0.55, 0.85)).normalized()
RIM = Vector((-0.75, 0.25, 0.75)).normalized()
MAY_SINK = 0.5
# How much a point moves sideways in the picture for each unit away from the camera.
SKEW = math.tan(math.radians(-TURN))
# How much light each tone needs, by the number of tones. The last tone is not here: it belongs to the rim light.
CUTS = {4: (0.12, 0.62), 5: (0.04, 0.36, 0.74), 6: (-0.08, 0.18, 0.46, 0.78)}
FUR_CUTS = {4: (0.12, 0.62), 5: (0.10, 0.42, 0.78), 6: (0.10, 0.34, 0.60, 0.86)}
GRAVITY = (0.0, -0.10)
CHANGE = 4  # ticks in which a body gets from one drawing to the next


def linear(hexa):
    def channel(c):
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(channel(int(hexa[i:i + 2], 16)) for i in (1, 3, 5)) + (1.0,)


def rotate(x, z, degrees):
    a = math.radians(degrees)
    return x * math.cos(a) - z * math.sin(a), x * math.sin(a) + z * math.cos(a)


def heading(a, b):
    return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))


def shortest(degrees):
    return (degrees + 180) % 360 - 180


class Creature:
    def __init__(self, name, canvas, ramps, ground=6, center_x=0.0, density=2):
        """`canvas`: width and height in units of the game. `ramps`: material -> four to six colours from shadow to light.
        `density`: pixels for each unit; the measures of the model stay the same."""
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.name, self.canvas, self.ramps = name, canvas, ramps
        self.ground, self.center_x, self.density = ground, center_x, density
        # How deep the room is in which it stands. A long body, turned to the camera, comes near it with one end.
        self.room = max(80.0, canvas[0] * 0.9)
        self.pieces, self.groups, self.weights = [], [], {}
        self.materials, self.animations = {}, {}
        self.plane, self.depths, self.chains = {}, {}, {}
        # Bones whose pieces do not carry the body, such as a tail or a weapon. They turn as far as they must to stay above the ground.
        self.loose = ()
        # Bones that are only seen in the poses that name them in 'visible': sparks, smoke, a flash.
        self.hidden = ()
        # Materials that glow: no noise breaks their tones.
        self.glowing = ()
        # Material -> how much its hair breaks the border between two tones. The strands follow the axis of each piece.
        self.fur = {}
        self.wear = 0.22
        # Material -> (kind, size of one mark in units, strength 0 to 1). Kinds: 'scales', 'hammered', 'cracks', 'scratches', 'grain'.
        self.textures = {}
        self.ankle, self.sole = 2.2, (-1.6, 3.8)
        self.compact = True

    # ---- bones ----

    def skeleton(self, bones):
        """{bone: (parent, head, tail)}, each point as (x, y, z)."""
        self.plane = {b: (parent, (a[0], a[2]), (z[0], z[2])) for b, (parent, a, z) in bones.items()}
        self.depths = {b: (a[1], z[1]) for b, (_, a, z) in bones.items()}
        data = bpy.data.armatures.new(self.name)
        self.rig = bpy.data.objects.new(self.name, data)
        bpy.context.scene.collection.objects.link(self.rig)
        bpy.context.view_layer.objects.active = self.rig
        bpy.ops.object.mode_set(mode="EDIT")
        for name, (parent, head, tail) in bones.items():
            bone = data.edit_bones.new(name)
            bone.head, bone.tail = head, tail
            # A bone is stretched for itself: its children go along, but keep their size.
            bone.inherit_scale = "NONE"
            if parent:
                bone.parent = data.edit_bones[parent]
        bpy.ops.object.mode_set(mode="OBJECT")
        self.rig.rotation_euler.z = math.radians(TURN)

    def chain(self, bones, name, parent, points, stiffness=0.02, gravity=GRAVITY, drag=0.90, limits=None, floor=0.5):
        """Add a strip to `bones` that hangs and moves by itself: a cloak, a tail, a lamp on a hook. `limits`: how many degrees it may
        open against its parent."""
        names = []
        for i, (a, b) in enumerate(zip(points, points[1:])):
            names.append(f"{name}_{i}")
            bones[names[-1]] = (names[-2] if i else parent, a, b)
        self.chains[name] = dict(bones=names, stiffness=stiffness, gravity=gravity, drag=drag, limits=limits, floor=floor)

    # ---- poses: {bone: degrees}, counter-clockwise as the camera sees it ----

    def angles(self, pose):
        total = {}
        for bone, (parent, _, _) in self.plane.items():
            total[bone] = total.get(parent, 0.0) + pose.get(bone, 0.0)
        return total

    def points(self, pose):
        """{bone: (head, tail)} in the plane of the camera, with the first bone at pose['root']."""
        total, heads, out = self.angles(pose), {}, {}
        for bone, (parent, a, b) in self.plane.items():
            if parent is None:
                heads[bone] = pose.get("root", a)
            else:
                origin = self.plane[parent][1]
                dx, dz = rotate(a[0] - origin[0], a[1] - origin[1], total[parent])
                heads[bone] = (heads[parent][0] + dx, heads[parent][1] + dz)
            dx, dz = rotate(b[0] - a[0], b[1] - a[1], total[bone])
            out[bone] = (heads[bone], (heads[bone][0] + dx, heads[bone][1] + dz))
        return out

    def own_heading(self, bone):
        return heading(*self.plane[bone][1:])

    def aim(self, pose, bone, degrees):
        """Point the bone somewhere, whatever its parents do: 0 is ahead, 90 up."""
        pose[bone] = 0.0
        pose[bone] = shortest(degrees - self.own_heading(bone) - self.angles(pose)[bone])

    def reach(self, pose, upper, lower, target, bend):
        """Bend two bones until the tip of the second is at `target`. `bend`: 1 or -1, the side of the elbow or knee."""
        origin = self.points(pose)[upper][0]
        long = [math.dist(a, b) for _, a, b in (self.plane[upper], self.plane[lower])]
        far = min(max(math.dist(origin, target), abs(long[0] - long[1]) + 0.1), sum(long) - 0.02)
        cosine = (long[0] ** 2 + far ** 2 - long[1] ** 2) / (2 * long[0] * far)
        self.aim(pose, upper, heading(origin, target) + bend * math.degrees(math.acos(max(-1.0, min(1.0, cosine)))))
        self.aim(pose, lower, heading(self.points(pose)[upper][1], target))

    # ---- animations ----

    def animate(self, name, poses, ticks, loop=False, wind=(0.0, 0.0), start=None):
        """`ticks`: how long each drawing stays, 60 a second. In a pose, beside the angles:
        'root'     where the first bone begins; without it the lowest point of the body stands on the ground
        'x', 'air' how far it has gone and how high it hangs, when it stands by itself
        'pin'      (bone, x, z): the tip of this bone is there
        'scale'    {bone: (wide, long)}
        'visible'  the hidden bones that are seen
        `loop`: chains arrive at the last drawing the way they leave the first. `start`: the pose before the first one."""
        poses = [dict(p) for p in poses]
        for pose in poses:
            if "root" not in pose and "pin" not in pose:
                pose["root"], pose["stands"] = self._resting(pose), True
        self._swing(poses, ticks, loop, wind, start)
        root = next(b for b, (parent, _, _) in self.plane.items() if parent is None)
        first = 1 + sum(len(a["poses"]) + 4 for a in self.animations.values())
        hanging = {b for c in self.chains.values() for b in c["bones"]}
        for i, pose in enumerate(poses):
            hide = {b: (0.001, 0.001) for b in self.hidden if b not in pose.get("visible", ())}
            pose["scale"] = {**hide, **pose.get("scale", {})}
            if not pose.pop("stands", False) and "root" in pose:
                pose["pin"] = (root, *self.points(pose)[root][1])
            self._take(pose, first + i, root)
            for bone in self.loose:
                if bone not in hanging:
                    self._lift(self.rig.pose.bones[bone], pose.get(bone, 0.0), f"{name} {i}", min(pose.get("air", 0.0), 0.0))
            for bone in self.rig.pose.bones:
                bone.keyframe_insert("rotation_quaternion", frame=first + i)
        self.animations[name] = dict(poses=poses, ticks=list(ticks), loop=loop, first=first)

    def _take(self, pose, frame, root):
        for bone in self.rig.pose.bones:
            self._turn(bone, pose.get(bone.name, 0.0))
            wide, long = pose["scale"].get(bone.name, (1.0, 1.0))
            bone.scale = (wide, long, wide)
            bone.keyframe_insert("scale", frame=frame)
        first = self.rig.pose.bones[root]
        first.location = (0.0, 0.0, 0.0)
        if "pin" in pose:
            bone, x, z = pose["pin"]
            bpy.context.view_layer.update()
            tip = self.rig.pose.bones[bone].tail
            x, z = x - tip.x, z - tip.z
        else:
            x, z = pose.get("x", 0.0), pose.get("air", 0.0) - self._lowest()
        first.location = first.bone.matrix_local.to_3x3().inverted() @ Vector((x, 0.0, z))
        first.keyframe_insert("location", frame=frame)

    @staticmethod
    def _turn(bone, degrees):
        base = bone.bone.matrix_local.to_3x3()
        bone.rotation_mode = "QUATERNION"
        bone.rotation_quaternion = (base.inverted() @ Matrix.Rotation(math.radians(-degrees), 3, "Y") @ base).to_quaternion()

    def _lift(self, bone, degrees, where, floor):
        """Find the turn nearest to the wanted one with which this branch stays above the ground."""
        branch = self._pieces_of({bone.name, *(b.name for b in bone.children_recursive)} - self._unseen())
        for off in range(0, 181, 2):
            for sign in (1, -1):
                self._turn(bone, degrees + sign * off)
                if self._lowest(branch) >= floor - MAY_SINK:
                    return
        raise ValueError(f"{self.name}, {where}: {bone.name} is below the ground whichever way it turns")

    def _unseen(self):
        return {b.name for n in self.hidden for b in (self.rig.pose.bones[n], *self.rig.pose.bones[n].children_recursive)}

    def _pieces_of(self, bones):
        return [p for p in self.pieces if p.vertex_groups[0].name in bones]

    def _lowest(self, pieces=None):
        if pieces is None:
            bones = self.rig.pose.bones
            free = {b.name for n in self.loose for b in (bones[n], *bones[n].children_recursive)}
            free |= {b for c in self.chains.values() for b in c["bones"]} | self._unseen()
            pieces = self._pieces_of({b.name for b in bones} - free)
        graph = bpy.context.evaluated_depsgraph_get()
        graph.update()
        shown = [p.evaluated_get(graph) for p in pieces]
        return min((p.matrix_world @ v.co).z for p in shown for v in p.data.vertices)

    def _resting(self, pose):
        """About where the first bone is when the body stands on its lowest point: where the chains hang from."""
        free = {b for c in self.chains.values() for b in c["bones"]} | set(self.loose)
        rest = next(a for parent, a, _ in self.plane.values() if parent is None)
        lowest = min(p[1] for b, ends in self.points({**pose, "root": rest}).items() if b not in free for p in ends)
        return rest[0] + pose.get("x", 0.0), rest[1] - lowest + 1.2 + pose.get("air", 0.0)

    def _hook(self, chain, pose):
        first = chain["bones"][0]
        if "pin" in pose:
            bone, x, z = pose["pin"]
            tip = self.points({**pose, "root": (0.0, 0.0)})[bone][1]
            pose = {**pose, "root": (x - tip[0], z - tip[1])}
        return self.points(pose)[first][0], self.angles(pose).get(self.plane[first][0], 0.0)

    def _swing(self, poses, ticks, loop, wind, start):
        """Let every chain fall and follow, tick by tick, and write down where it is in each drawing."""
        for chain in self.chains.values():
            bones = chain["bones"]
            long = [math.dist(*self.plane[b][1:]) for b in bones]
            rest = [self.own_heading(b) for b in bones]
            hooks = [self._hook(chain, p) for p in poses]
            before = self._hook(chain, start) if start else hooks[-1 if loop else 0]
            points = [before[0]]
            for l, r in zip(long, rest):
                dx, dz = rotate(l, 0.0, r + before[1])
                points.append((points[-1][0] + dx, points[-1][1] + dz))
            state = [points, list(points)]
            for _ in range(90):
                self._tick(state, chain, long, rest, before, wind)
            rounds = 4 if loop else 1
            for n in range(rounds):
                for i, (pose, goal) in enumerate(zip(poses, hooks)):
                    lasts = ticks[i - 1] if i or loop else CHANGE
                    change = lasts if loop else min(lasts, CHANGE)
                    for _ in range(lasts - change):
                        self._tick(state, chain, long, rest, before, wind)
                    for t in range(change):
                        f = (t + 1) / change
                        at = tuple(a + (b - a) * f for a, b in zip(before[0], goal[0]))
                        self._tick(state, chain, long, rest, (at, before[1] + shortest(goal[1] - before[1]) * f), wind)
                    before = goal
                    if n < rounds - 1:
                        continue
                    last = goal[1]
                    for bone, r, a, b in zip(bones, rest, state[0], state[0][1:]):
                        total = heading(a, b) - r
                        pose[bone] = pose.get(bone, 0.0) + shortest(total - last)
                        last = total

    @staticmethod
    def _tick(state, chain, long, rest, hook, wind):
        at, turn = hook
        now, before = state
        new = [at]
        for (x, z), (bx, bz) in zip(now[1:], before[1:]):
            new.append((x + (x - bx) * chain["drag"] + chain["gravity"][0] + wind[0], z + (z - bz) * chain["drag"] + chain["gravity"][1] + wind[1]))
        for j, (l, r) in enumerate(zip(long, rest)):
            own, a = r + turn, new[j]
            angle = heading(a, new[j + 1])
            angle += shortest(own - angle) * chain["stiffness"]
            if chain["limits"]:
                angle = own + max(chain["limits"][0], min(chain["limits"][1], shortest(angle - own)))
            dx, dz = rotate(l, 0.0, angle)
            z = a[1] + dz
            if z < chain["floor"]:
                z = chain["floor"]
                high = max(-l, min(l, z - a[1]))
                dx = math.copysign(math.sqrt(max(l ** 2 - high ** 2, 0.01)), dx)
            new[j + 1] = (a[0] + dx, z)
        state[0], state[1] = new, now

    # ---- pieces: each belongs to a bone, a material and a group ----
    # Where two groups meet, `pixels.py` darkens the one behind. That line replaces the outline.
    # `weight`: how hard a group fights for a pixel. Small things that must be seen, such as an eye, take 2 or more.

    def _add(self, bm, bone, material, group, smooth, weight, axis=None):
        if group not in self.groups:
            self.groups.append(group)
        self.weights[group] = max(self.weights.get(group, 1.0), weight)
        mesh = bpy.data.meshes.new(f"{bone}_{len(self.pieces)}")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
        for face in mesh.polygons:
            face.use_smooth = smooth
        mesh.materials.append(self._material(material))
        number = self.groups.index(group) + 1
        for attribute, value in (("group", number % 256), ("group_high", number // 256)):
            mesh.attributes.new(attribute, "FLOAT", "FACE").data.foreach_set("value", [value / 255] * len(mesh.polygons))
        start, along = axis or ((0, 0, 0), (1, 0, 0))
        comb = Vector(along).to_track_quat("X", "Z").inverted()
        strand = mesh.attributes.new("strand", "FLOAT_VECTOR", "POINT")
        rest = mesh.attributes.new("rest", "FLOAT_VECTOR", "POINT")
        for vertex, s, r in zip(mesh.vertices, strand.data, rest.data):
            s.vector, r.vector = comb @ (vertex.co - Vector(start)) + Vector(start), vertex.co
        piece = bpy.data.objects.new(mesh.name, mesh)
        bpy.context.scene.collection.objects.link(piece)
        piece.vertex_groups.new(name=bone).add(range(len(mesh.vertices)), 1.0, "REPLACE")
        piece.parent = self.rig
        piece.modifiers.new("Bones", "ARMATURE").object = self.rig
        self.pieces.append(piece)

    def ball(self, bone, center, radii, material, group, tilt=0.0, smooth=True, weight=1.0):
        bm = bmesh.new()
        m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(-tilt), 4, "Y") @ Matrix.Diagonal((*radii, 1.0))
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=m)
        self._add(bm, bone, material, group, smooth, weight, (center, m.to_3x3() @ Vector((1.0, 0.0, 0.0))))

    def limb(self, bone, a, b, ra, rb, material, group, smooth=True, weight=1.0, flat=1.0):
        """The hull of two balls: arms, legs, necks, snouts."""
        bm = bmesh.new()
        for center, r in ((a, ra), (b, rb)):
            bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0, matrix=Matrix.Translation(center) @ Matrix.Diagonal((r, r * flat, r, 1.0)))
        hull = bmesh.ops.convex_hull(bm, input=bm.verts)
        inside = {g for key in ("geom_interior", "geom_unused") for g in hull[key] if isinstance(g, bmesh.types.BMVert)}
        bmesh.ops.delete(bm, geom=list(inside), context="VERTS")
        self._add(bm, bone, material, group, smooth, weight, (a, Vector(b) - Vector(a)))

    def spike(self, bone, base, tip, r, material, group, sides=5, flat=1.0, weight=1.0):
        """A cone with flat faces: ears, claws, thorns."""
        axis = Vector(tip) - Vector(base)
        bm = bmesh.new()
        m = Matrix.Translation(Vector(base) + axis / 2) @ axis.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((1.0, flat, 1.0, 1.0))
        bmesh.ops.create_cone(bm, cap_ends=True, segments=sides, radius1=r, radius2=0.0, depth=axis.length, matrix=m)
        self._add(bm, bone, material, group, False, weight)

    def sweep(self, bone, points, radii, material, group, sides=6, flat=1.0, smooth=True, weight=1.0, closed=False):
        """A tube along a line of points, with a radius at each of them."""
        points, n = [Vector(p) for p in points], len(points)
        bm, rings = bmesh.new(), []
        for i, (point, r) in enumerate(zip(points, radii)):
            before = points[i - 1] if i or closed else point
            after = points[(i + 1) % n] if i < n - 1 or closed else point
            along = (after - before).normalized()
            guide = Vector((0, 1, 0)) if abs(along.y) < 0.9 else Vector((1, 0, 0))
            wide = along.cross(guide).normalized()
            deep = wide.cross(along)
            rings.append([bm.verts.new(point + max(r, 0.02) * (math.cos(a) * wide + flat * math.sin(a) * deep)) for a in (2 * math.pi * k / sides for k in range(sides))])
        for i in range(n if closed else n - 1):
            one, two = rings[i], rings[(i + 1) % n]
            for k in range(sides):
                bm.faces.new((one[k], one[(k + 1) % sides], two[(k + 1) % sides], two[k]))
        if not closed:
            bm.faces.new(rings[0])
            bm.faces.new(rings[-1])
        self._add(bm, bone, material, group, smooth, weight, (points[0], points[n // 2] - points[0]))

    def tuft(self, bone, base, tip, r, material, group, curve=0.15, flat=0.6, weight=1.0, smooth=True, sides=6):
        """A curved blade that ends in a point: hair, claws, feathers."""
        base, tip = Vector(base), Vector(tip)
        control = base + (tip - base) * 0.5 + (tip - base).cross(Vector((0, 1, 0))) * curve
        points = [(1 - t) ** 2 * base + 2 * t * (1 - t) * control + t * t * tip for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
        self.sweep(bone, points, [r * f for f in (0.75, 1.0, 0.8, 0.45, 0.0)], material, group, sides, flat, smooth, weight)

    def ring(self, bone, center, r, thick, material, group, axis=(0, 0, 1), squash=1.0, sides=14, weight=1.0):
        turn = Vector(axis).to_track_quat("Z", "Y").to_matrix()
        angles = [2 * math.pi * i / sides for i in range(sides)]
        self.sweep(bone, [Vector(center) + turn @ Vector((r * math.cos(a), r * squash * math.sin(a), 0.0)) for a in angles], [thick] * sides, material, group, weight=weight, closed=True)

    def plated(self, bone, center, radii, material, group, tilt=0.0, sides=8, rows=5, weight=1.0, yaw=0.0):
        """A ball with few flat faces: beaten metal."""
        bm = bmesh.new()
        m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(-tilt), 4, "Y") @ Matrix.Rotation(math.radians(yaw), 4, "Z") \
            @ Matrix.Diagonal((*radii, 1.0)) @ Matrix.Rotation(math.pi / sides, 4, "Z")
        bmesh.ops.create_uvsphere(bm, u_segments=sides, v_segments=rows, radius=1.0, matrix=m)
        self._add(bm, bone, material, group, False, weight)

    def block(self, bone, center, size, material, group, tilt=0.0, top=1.0, weight=1.0):
        """`top`: how wide the upper face is against the lower one."""
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            if v.co.z > 0:
                v.co.x, v.co.y = v.co.x * top, v.co.y * top
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.12, segments=1, affect="EDGES")
        bm.transform(Matrix.Translation(center) @ Matrix.Rotation(math.radians(-tilt), 4, "Y") @ Matrix.Diagonal((*size, 1.0)))
        self._add(bm, bone, material, group, False, weight)

    def tube(self, bone, points, r, material, group, weight=1.0, end=None):
        end = r if end is None else end
        for i, (a, b) in enumerate(zip(points, points[1:])):
            r1, r2 = (r + (end - r) * j / (len(points) - 1) for j in (i, i + 1))
            self.limb(bone, a, b, r1, r2, material, group, weight=weight)

    def plate(self, bone, outline, y, material, group, thick=0.5, weight=1.0, ridge=None):
        """A sheet cut in profile, facing the camera. `outline`: points (x, z). `ridge`: points of an edge that raises it."""
        bm = bmesh.new()
        if ridge:
            top = [bm.verts.new((x, y - thick, z)) for x, z in ridge]
            edge = [bm.verts.new((x, y, z)) for x, z in outline]
            for a, b in zip(edge, edge[1:] + edge[:1]):
                near = [min(top, key=lambda c: (c.co.xz - v.co.xz).length) for v in (a, b)]
                bm.faces.new((a, b, near[0]))
                if near[0] != near[1]:
                    bm.faces.new((b, near[1], near[0]))
        else:
            face = bm.faces.new([bm.verts.new((x, y, z)) for x, z in outline])
            more = bmesh.ops.extrude_face_region(bm, geom=[face])
            bmesh.ops.translate(bm, vec=(0, thick, 0), verts=[g for g in more["geom"] if isinstance(g, bmesh.types.BMVert)])
        self._add(bm, bone, material, group, False, weight)

    def mesh(self, vertices, faces, shares, material, group, smooth=False, weight=1.0):
        """Any mesh. `shares`: {bone: part} for each vertex."""
        bm = bmesh.new()
        points = [bm.verts.new(v) for v in vertices]
        for face in faces:
            bm.faces.new([points[i] for i in face])
        self._add(bm, next(iter(shares[0])), material, group, smooth, weight)
        piece = self.pieces[-1]
        piece.vertex_groups[0].remove(range(len(vertices)))
        for i, share in enumerate(shares):
            for bone, part in share.items():
                (piece.vertex_groups.get(bone) or piece.vertex_groups.new(name=bone)).add([i], part, "REPLACE")

    def cloth(self, chain, top, bottom, material, group, torn=(0.0,), fold=0.4, rows=3, weight=1.0, smooth=False, start=0.0):
        """Cloth along a `chain`. `top` and `bottom`: (aside, dy) of each column, `aside` across the chain as the camera sees it.
        `torn`: how much each column is too short. `start`: how much of the chain it leaves free."""
        bones = self.chains[chain]["bones"]
        n = len(bones)
        axis = [self.plane[bones[0]][1]] + [self.plane[b][2] for b in bones]
        deep = [self.depths[bones[0]][0]] + [self.depths[b][1] for b in bones]
        across = [self.own_heading(b) + 90 for b in bones]
        total, m = n * rows, len(top)
        vertices, shares, faces = [], [], []
        for f in range(total + 1):
            for c in range(m):
                v = (start + (1 - start) * f / total) * n * (1 - torn[c % len(torn)])
                j = min(int(v), n - 1)
                r, u = v - j, v / n
                x, z = (axis[j][k] + (axis[j + 1][k] - axis[j][k]) * r for k in (0, 1))
                y = deep[j] + (deep[j + 1] - deep[j]) * r
                dx, dy = (a + (b - a) * u for a, b in zip(top[c], bottom[c]))
                left, right = top[max(c - 1, 0)], top[min(c + 1, m - 1)]
                side = (right[0] - left[0], right[1] - left[1])
                size = math.hypot(*side) or 1.0
                wave = fold * (1 if c % 2 else -1) * (0.35 + u)
                place = max(0.0, min(n - 1.0, v - 0.5))
                k = min(int(place), max(n - 2, 0))
                w = place - k
                angle = across[k] + (shortest(across[k + 1] - across[k]) * w if n > 1 else 0.0)
                aside, up = rotate(dx + side[1] / size * wave, 0.0, angle)
                vertices.append((x + aside, y + dy - side[0] / size * wave, z + up))
                shares.append({bones[k]: 1 - w, bones[k + 1]: w} if n > 1 else {bones[0]: 1.0})
        for f in range(total):
            for c in range(m - 1):
                a = f * m + c
                faces.append((a, a + 1, a + m + 1, a + m))
        # The first vertex tells which branch the piece belongs to.
        shares[0] = {bones[0]: 1.0}
        self.mesh(vertices, faces, shares, material, group, smooth, weight)

    # ---- flat tones ----

    def _material(self, name):
        """No light of Blender: the angle between face and light chooses one colour of the ramp, so every pixel is in the palette."""
        if name in self.materials:
            return self.materials[name]
        tones = self.ramps[name]
        material = bpy.data.materials.new(name)
        material.use_nodes = True
        nodes, links = material.node_tree.nodes, material.node_tree.links
        nodes.clear()
        normal = nodes.new("ShaderNodeNewGeometry").outputs["Normal"]

        def math_node(operation, a, b):
            node = nodes.new("ShaderNodeMath")
            node.operation = operation
            for socket, value in zip(node.inputs, (a, b)):
                if isinstance(value, (int, float)):
                    socket.default_value = value
                else:
                    links.new(value, socket)
            return node.outputs[0]

        def facing(direction):
            node = nodes.new("ShaderNodeVectorMath")
            node.operation = "DOT_PRODUCT"
            node.inputs[1].default_value = direction
            links.new(normal, node.inputs[0])
            return node.outputs["Value"]

        def noise(attribute, stretch, scale, detail):
            source = nodes.new("ShaderNodeAttribute")
            source.attribute_name = attribute
            stretched = nodes.new("ShaderNodeVectorMath")
            stretched.operation = "MULTIPLY"
            stretched.inputs[1].default_value = stretch
            links.new(source.outputs["Vector"], stretched.inputs[0])
            texture = nodes.new("ShaderNodeTexNoise")
            texture.inputs["Scale"].default_value, texture.inputs["Detail"].default_value = scale, detail
            links.new(stretched.outputs[0], texture.inputs["Vector"])
            return math_node("SUBTRACT", texture.outputs[0], 0.5)

        light, cuts = facing(LIGHT), CUTS[len(tones)]
        if name in self.fur:
            # Noise that is long in the direction of the hair.
            light, cuts = math_node("ADD", light, math_node("MULTIPLY", noise("strand", (0.22, 0.85, 0.85), 1.0, 0.0), 2 * self.fur[name])), FUR_CUTS[len(tones)]
        elif self.wear and len(tones) > 4 and name not in self.glowing:
            light = math_node("ADD", light, math_node("MULTIPLY", noise("rest", (1, 1, 1), 0.42, 1.5), 2 * self.wear))
        if name in self.textures:
            kind, size, strength = self.textures[name]

            def cells(feature, uneven):
                source = nodes.new("ShaderNodeAttribute")
                source.attribute_name = "rest"
                texture = nodes.new("ShaderNodeTexVoronoi")
                texture.feature = feature
                texture.inputs["Scale"].default_value, texture.inputs["Randomness"].default_value = 1 / size, uneven
                links.new(source.outputs["Vector"], texture.inputs["Vector"])
                return source.outputs["Vector"], texture

            if kind in ("scales", "hammered"):
                # Each cell is a small bump: light on its upper side, dark where the next one lies over it.
                place, texture = cells("F1", 0.55 if kind == "scales" else 1.0)
                off = nodes.new("ShaderNodeVectorMath")
                off.operation = "SUBTRACT"
                links.new(place, off.inputs[0])
                links.new(texture.outputs["Position"], off.inputs[1])
                up = nodes.new("ShaderNodeVectorMath")
                up.operation = "DOT_PRODUCT"
                up.inputs[1].default_value = (0.45 / size, 0.0, 1.5 / size)
                links.new(off.outputs[0], up.inputs[0])
                mark = up.outputs["Value"]
            elif kind == "cracks":
                _, texture = cells("DISTANCE_TO_EDGE", 1.0)
                mark = math_node("MULTIPLY", math_node("LESS_THAN", texture.outputs["Distance"], 0.045), -1.6)
            elif kind == "scratches":
                mark = math_node("MULTIPLY", math_node("GREATER_THAN", noise("strand", (0.10, 1.6, 1.6), 1.6 / size, 1.0), 0.17), 1.4)
            else:
                mark = math_node("MULTIPLY", noise("strand", (0.12, 1.0, 1.0), 1.4 / size, 1.0), 3.0)
            light = math_node("ADD", light, math_node("MULTIPLY", mark, strength))
        ramp_node = nodes.new("ShaderNodeValToRGB")
        ramp = ramp_node.color_ramp
        ramp.interpolation = "CONSTANT"
        ramp.elements[0].position, ramp.elements[0].color = 0.0, linear(tones[0])
        for i, cut in enumerate(cuts):
            step = ramp.elements[1] if i == 0 else ramp.elements.new((cut + 1) / 2)
            step.position, step.color = (cut + 1) / 2, linear(tones[i + 1])
        links.new(math_node("MULTIPLY", math_node("ADD", light, 1.0), 0.5), ramp_node.inputs[0])
        rim = nodes.new("ShaderNodeMixRGB")
        rim.inputs[2].default_value = linear(tones[-1])
        links.new(math_node("GREATER_THAN", facing(RIM), 0.82 if len(tones) > 4 else 0.80), rim.inputs[0])
        links.new(ramp_node.outputs[0], rim.inputs[1])
        self._emit(nodes, links, rim.outputs[0])
        self.materials[name] = material
        return material

    def _data_material(self):
        """Red and blue: the group of the piece. Green: how far away it is."""
        material = bpy.data.materials.new("data")
        material.use_nodes = True
        nodes, links = material.node_tree.nodes, material.node_tree.links
        nodes.clear()
        group = nodes.new("ShaderNodeAttribute")
        group.attribute_name = "group"
        far = nodes.new("ShaderNodeMath")
        far.operation = "DIVIDE"
        far.inputs[1].default_value = self.room
        links.new(nodes.new("ShaderNodeCameraData").outputs["View Z Depth"], far.inputs[0])
        both = nodes.new("ShaderNodeCombineXYZ")
        links.new(group.outputs["Fac"], both.inputs[0])
        links.new(far.outputs[0], both.inputs[1])
        high = nodes.new("ShaderNodeAttribute")
        high.attribute_name = "group_high"
        links.new(high.outputs["Fac"], both.inputs[2])
        self._emit(nodes, links, both.outputs[0])
        return material

    def _normal_material(self):
        """Where each face looks, as games want it: red to the right, green up, blue to the camera."""
        material = bpy.data.materials.new("normal")
        material.use_nodes = True
        nodes, links = material.node_tree.nodes, material.node_tree.links
        nodes.clear()
        apart, together = nodes.new("ShaderNodeSeparateXYZ"), nodes.new("ShaderNodeCombineXYZ")
        links.new(nodes.new("ShaderNodeNewGeometry").outputs["Normal"], apart.inputs[0])
        for i, (axis, sign) in enumerate(((0, 0.5), (2, 0.5), (1, -0.5))):
            node = nodes.new("ShaderNodeMath")
            node.operation = "MULTIPLY_ADD"
            node.inputs[1].default_value, node.inputs[2].default_value = sign, 0.5
            links.new(apart.outputs[axis], node.inputs[0])
            links.new(node.outputs[0], together.inputs[i])
        self._emit(nodes, links, together.outputs[0])
        return material

    @staticmethod
    def _emit(nodes, links, colour):
        emission = nodes.new("ShaderNodeEmission")
        links.new(colour, emission.inputs[0])
        links.new(emission.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0])

    # ---- render ----

    def render(self, folder, only=()):
        """Three pictures of each drawing, six times too large: the colours, which piece is where, and where its faces look."""
        folder, scene, (wide, high) = os.path.abspath(folder), bpy.context.scene, self.canvas
        lens = bpy.data.cameras.new("Camera")
        lens.type, lens.ortho_scale = "ORTHO", max(wide, high)
        camera = bpy.data.objects.new("Camera", lens)
        camera.location = (self.center_x, -self.room / 2, high / 2 - self.ground)
        camera.rotation_euler = (math.pi / 2, 0, 0)
        scene.collection.objects.link(camera)
        scene.camera = camera
        # One ray for each pixel and no filter: no two colours are ever mixed.
        scene.render.engine = "CYCLES"
        scene.cycles.device, scene.cycles.samples = "CPU", 1
        scene.cycles.use_denoising = scene.cycles.use_adaptive_sampling = False
        scene.cycles.pixel_filter_type, scene.cycles.filter_width = "BLACKMAN_HARRIS", 0.01
        scene.render.film_transparent, scene.render.dither_intensity = True, 0.0
        scene.render.use_persistent_data = True
        # Pictures above 2048 pixels would go through a file in the temporary folder, which fails when several Blenders share it.
        scene.cycles.use_auto_tile = False
        scene.render.resolution_x, scene.render.resolution_y = (side * self.density * OVERSAMPLE for side in self.canvas)
        scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"

        os.makedirs(folder, exist_ok=True)
        chosen = {n: a for n, a in self.animations.items() if not only or n in only}
        layer = scene.view_layers[0]
        for kind, view, material in (("colour", "Standard", None), ("data", "Raw", self._data_material()), ("normal", "Raw", self._normal_material())):
            scene.view_settings.view_transform, layer.material_override = view, material
            for name, a in chosen.items():
                for i in range(len(a["poses"])):
                    scene.frame_set(a["first"] + i)
                    scene.render.filepath = os.path.join(folder, f"{name}_{i}_{kind}.png")
                    bpy.ops.render.render(write_still=True)
        layer.material_override, scene.view_settings.view_transform = None, "Standard"
        with open(os.path.join(folder, "card.json"), "w", encoding="utf-8") as f:
            json.dump(dict(
                name=self.name, canvas=[side * self.density for side in self.canvas], density=self.density,
                # From the feet to the upper left corner of a drawing, in units of the game.
                foot=[self.center_x - wide / 2, self.ground - high],
                oversample=OVERSAMPLE, depth=self.room, compact=self.compact, ramps=self.ramps, groups=self.groups, weights=self.weights,
                glowing=sorted({tone for name in self.glowing for tone in self.ramps[name]}),
                animations={n: dict(frames=len(a["poses"]), ticks=a["ticks"], loop=a["loop"]) for n, a in chosen.items()},
            ), f, indent=1)

    def save(self, path):
        """The .blend, to look around in it."""
        bpy.context.scene.frame_set(1)
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path))


def run(make):
    """The end of a creature's script: blender -b -P it.py -- <folder> [animation…]"""
    folder, *only = sys.argv[sys.argv.index("--") + 1:]
    creature = make()
    creature.render(folder, only)
    creature.save(os.path.join(folder, f"{creature.name}.blend"))
