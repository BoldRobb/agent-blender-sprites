"""The dragon as Blender has it: put together piece by piece, then turned around once, ending where the camera of the sprites stands.
blender -b build/dragon/dragon.blend -P tools/promo/turntable.py -- <folder> [frame…]      360 pictures, for seconds 24 to 30"""
import json
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

folder, *only = sys.argv[sys.argv.index("--") + 1:]
folder = os.path.abspath(folder)
os.makedirs(folder, exist_ok=True)
scene, camera = bpy.context.scene, bpy.context.scene.camera
rig = next(o for o in scene.objects if o.type == "ARMATURE")
pieces = sorted((o for o in scene.objects if o.type == "MESH"), key=lambda o: int(o.name.rsplit("_", 1)[1]))
EFFECTS = ("fire_", "charge_", "blaze_", "smoke_", "nose_", "gust_", "glow_")
skip = lambda o: any(g.name.startswith(EFFECTS) for g in o.vertex_groups)
body = [o for o in pieces if not skip(o)]
for o in pieces:
    o.hide_render = skip(o)
    o.color = (0.50, 0.46, 0.62, 1) if "web" not in o.name else (0.42, 0.34, 0.55, 1)
scene.render.engine = "BLENDER_WORKBENCH"
scene.display.render_aa = "8"
look = scene.display.shading
look.light, look.color_type, look.show_cavity, look.cavity_type = "STUDIO", "OBJECT", True, "BOTH"
look.show_shadows, look.show_object_outline = False, False
scene.render.film_transparent = True
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 1360, 800
scene.render.image_settings.file_format, scene.render.image_settings.color_mode = "PNG", "RGBA"
home = camera.matrix_world.copy()
camera.data.clip_end = 2000
FLY = 1 + (8 + 4) + (13 + 4)  # where its third animation begins
ease = lambda t: (lambda t: t * t * (3 - 2 * t))(min(max(t, 0.0), 1.0))
bones = {}
for n in ([int(i) for i in only] or range(360)):
    t = n / 60
    scene.frame_set(1 if t < 2 else FLY + int((n - 120) / 5) % 10)
    grown = len(body) * min(1.0, t / 1.8)
    for i, o in enumerate(body):
        o.hide_render = i >= grown
    turn = 60 - 25 * t if t < 2 else 10 - 370 * ease((t - 2) / 1.9)
    turn = turn if t < 3.9 else -360
    middle = Matrix.Translation((4, 0, 0))
    camera.matrix_world = middle @ Matrix.Rotation(math.radians(turn), 4, "Z") @ middle.inverted() @ Matrix.Translation((0, -260, 0)) @ home if abs(turn % 360) > 0.01 else home
    bpy.context.view_layer.update()
    lines = []
    for b in rig.pose.bones:
        if not b.name.startswith(EFFECTS):
            lines.append([[c for c in world_to_camera_view(scene, camera, rig.matrix_world @ p)][:2] for p in (b.head, b.tail)])
    bones[n] = lines
    scene.render.filepath = os.path.join(folder, f"{n:03}.png")
    bpy.ops.render.render(write_still=True)
if not only:
    json.dump(bones, open(os.path.join(folder, "bones.json"), "w"))
