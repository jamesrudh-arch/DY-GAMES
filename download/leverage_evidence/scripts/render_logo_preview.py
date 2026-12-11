"""
render_logo_preview.py — Render the LEVERAGE logo in Blender to verify materials.
"""
import bpy
import os
import math

BLEND = "/home/z/my-project/leverage/assets/models/leverage_logo_v2.blend"
OUT = "/home/z/my-project/evidence/run-009/visual/09_leverage_logo_v2_preview.png"
os.makedirs(os.path.dirname(OUT), exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)

# Setup camera
bpy.ops.object.camera_add(location=(0, -8, 1.5), rotation=(math.radians(78), 0, 0))
cam = bpy.context.active_object
cam.name = "PreviewCam"
cam.data.lens = 50
bpy.context.scene.camera = cam

# Key light (warm)
bpy.ops.object.light_add(type='AREA', location=(3, -4, 4))
key = bpy.context.active_object
key.data.energy = 800
key.data.size = 3
key.data.color = (1.0, 0.85, 0.62)
key.rotation_euler = (math.radians(45), math.radians(20), math.radians(30))

# Fill (cool)
bpy.ops.object.light_add(type='AREA', location=(-4, -3, 3))
fill = bpy.context.active_object
fill.data.energy = 400
fill.data.size = 3
fill.data.color = (0.55, 0.75, 1.0)
fill.rotation_euler = (math.radians(45), math.radians(-20), math.radians(-30))

# Rim (cyan back-light)
bpy.ops.object.light_add(type='SPOT', location=(0, 3, 2))
rim = bpy.context.active_object
rim.data.energy = 2000
rim.data.spot_size = math.radians(90)
rim.data.color = (0.4, 0.85, 1.0)
rim.rotation_euler = (math.radians(160), 0, 0)

# World background — dark
world = bpy.context.scene.world
if world is None:
    world = bpy.data.worlds.new("World")
    bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.02, 0.03, 0.05, 1.0)
bg.inputs['Strength'].default_value = 0.5

# Render settings
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.filepath = OUT
scene.render.image_settings.file_format = 'PNG'
# EEVEE bloom/SSR not available in Cycles; rely on emissive shader + Filmic view transform
scene.view_settings.view_transform = 'Filmic'
scene.view_settings.look = 'Medium High Contrast'

# Enable compositing for bloom/glare on emissive cyan
scene.use_nodes = True
tree = scene.node_tree
nodes = tree.nodes
links = tree.links
nodes.clear()

render_layers = nodes.new("CompositorNodeRLayers")
render_layers.location = (0, 0)

glare = nodes.new("CompositorNodeGlare")
glare.location = (300, 0)
glare.glare_type = 'BLOOM'
glare.quality = 'HIGH'
glare.threshold = 6.0  # only strong emissive blooms
glare.size = 6
glare.mix = 0.8

composite = nodes.new("CompositorNodeComposite")
composite.location = (600, 0)

viewer = nodes.new("CompositorNodeViewer")
viewer.location = (600, -200)

links.new(render_layers.outputs['Image'], glare.inputs['Image'])
links.new(glare.outputs['Image'], composite.inputs['Image'])
links.new(glare.outputs['Image'], viewer.inputs['Image'])

bpy.ops.render.render(write_still=True)
print(f"=== PREVIEW RENDERED: {OUT} ({os.path.getsize(OUT)} bytes) ===")
