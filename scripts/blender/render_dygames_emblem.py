import bpy
import sys
import os

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for block in list(bpy.data.meshes): bpy.data.meshes.remove(block)
for block in list(bpy.data.materials): bpy.data.materials.remove(block)
for block in list(bpy.data.cameras): bpy.data.cameras.remove(block)
for block in list(bpy.data.lights): bpy.data.lights.remove(block)

# Import the GLB
glb_path = "/home/z/my-project/leverage/assets/models/dygames_emblem.glb"
bpy.ops.import_scene.gltf(filepath=glb_path)

print("Imported objects:", [o.name for o in bpy.data.objects])
print("Meshes:", [m.name for m in bpy.data.meshes])
print("Materials:", [m.name for m in bpy.data.materials])
print("Animations:", [a.name for a in bpy.data.actions])

# Set up camera
cam_data = bpy.data.cameras.new("RenderCam")
cam_data.lens = 50
cam = bpy.data.objects.new("RenderCam", cam_data)
bpy.context.scene.collection.objects.link(cam)
cam.location = (0, -4, 1.5)
cam.rotation_euler = (1.2, 0, 0)
bpy.context.scene.camera = cam

# Lighting - 3-point
key = bpy.data.lights.new("Key", 'AREA')
key.energy = 800
key.size = 3
key_obj = bpy.data.objects.new("Key", key)
key_obj.location = (3, -3, 4)
key_obj.rotation_euler = (0.8, 0.3, 0)
bpy.context.scene.collection.objects.link(key_obj)

fill = bpy.data.lights.new("Fill", 'AREA')
fill.energy = 300
fill.size = 4
fill.color = (0.6, 0.7, 1.0)
fill_obj = bpy.data.objects.new("Fill", fill)
fill_obj.location = (-3, -2, 2)
bpy.context.scene.collection.objects.link(fill_obj)

rim = bpy.data.lights.new("Rim", 'AREA')
rim.energy = 500
rim.size = 2
rim.color = (1.0, 0.85, 0.6)
rim_obj = bpy.data.objects.new("Rim", rim)
rim_obj.location = (0, 3, 3)
rim_obj.rotation_euler = (-0.5, 0, 0)
bpy.context.scene.collection.objects.link(rim_obj)

# World background
world = bpy.context.scene.world
if world is None:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.02, 0.03, 0.05, 1.0)
    bg.inputs[1].default_value = 0.3

# Render settings
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.film_transparent = False
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = "/home/z/my-project/download/dygames_emblem_render.png"

# Save the blend file
bpy.ops.wm.save_as_mainfile(filepath="/home/z/my-project/scripts/blender/dygames_emblem.blend")

# Render
bpy.ops.render.render(write_still=True)
print(f"Rendered to {scene.render.filepath}")
print(f"File exists: {os.path.exists(scene.render.filepath)}")
