"""Make the original Blender revision portable without rebuilding its meshes."""
from pathlib import Path

import bpy
from mathutils import Vector

root = Path(__file__).resolve().parent
for image in bpy.data.images:
    if image.source != 'FILE':
        continue
    filename = Path(bpy.path.abspath(image.filepath)).name
    texture = root / 'textures' / filename
    if not texture.is_file():
        raise FileNotFoundError(texture)
    image.filepath = str(texture)
    image.pack()
    image.filepath = f'//textures/{filename}'

scene = bpy.context.scene
camera = scene.camera
camera.location = (2.617, 1.43, 1.38)
camera.rotation_euler = (Vector((.36, 1.98, 1.03)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.angle = 1.884955592
scene.render.filepath = '//output/daylight.jpg'
bpy.ops.wm.save_as_mainfile(filepath=str(root / 'room.blend'))
