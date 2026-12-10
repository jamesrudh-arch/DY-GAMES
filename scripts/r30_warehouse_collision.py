"""
r30_warehouse_collision.py — Add collision shapes to the M01 warehouse GLB
LEVERAGE: CINDER CITY · §9.1 core playable architecture + §5.6 functional interiors

The warehouse_home_m01.glb has visual meshes but no collision. For the player
controller to walk inside with collision, we need:
  - Static body collision for walls, floor, roof (player can't walk through)
  - Static body collision for interior props (drawers, bed, table — player collides)
  - The warehouse is re-authored with collision meshes as a separate GLB

This produces warehouse_playable.glb with collision child nodes that Godot
imports as -colonly trimesh collisions.

Run: blender --background --python r30_warehouse_collision.py
"""
import bpy, bmesh, math, os, sys

SRC_GLB = "/home/z/my-project/leverage/assets/models/warehouse_home_m01.glb"
OUT_GLB = "/home/z/my-project/leverage/assets/models/warehouse_playable.glb"

# ---------- clean scene ----------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.length_unit = 'METERS'

# ---------- import the existing warehouse ----------
bpy.ops.import_scene.gltf(filepath=SRC_GLB)
print("Imported warehouse objects:", len(bpy.context.scene.objects))

# ---------- warehouse dimensions (must match r25_building_pilot.py) ----------
W = 10.0; D = 8.0; H = 4.0
WALL_T = 0.25

def add_box(name, loc, size, collection=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    return o

def add_cyl(name, loc, radius, depth):
    bpy.ops.mesh.primitive_cylinder_add(radius=radius, depth=depth, location=loc)
    o = bpy.context.object; o.name = name
    return o

# ---------- build collision geometry (simplified convex shapes) ----------
# Godot imports meshes named with -col suffix as collision shapes.
# We use -colonly for pure collision (no visual).

# Floor collision (the whole interior floor — player walks on this)
floor = add_box("Floor_colonly", (0, 0, 0.0), (W - 2*WALL_T, D - 2*WALL_T, 0.1))

# Ceiling collision
ceiling = add_box("Ceiling_colonly", (0, 0, H - 0.1), (W - 2*WALL_T, D - 2*WALL_T, 0.1))

# Exterior walls (4) — player blocked from leaving
add_box("WallBack_colonly", (0, -D/2, H/2), (W, WALL_T, H))
add_box("WallFrontL_colonly", (-(1.0 + 0.6 + 0.5), D/2, H/2), (1.0, WALL_T, H))  # left of door
add_box("WallFrontR_colonly", ((1.0 + 0.6 + 0.5), D/2, H/2), (1.0, WALL_T, H))   # right of door
add_box("WallFrontDoorTop_colonly", (0, D/2, H - 0.5), (1.2, WALL_T, 1.0))       # lintel above door
add_box("WallFrontWindow_colonly", (1.6, D/2, 1.0), (0.5, WALL_T, 1.5))          # window segment lower
add_box("WallFrontWindowTop_colonly", (1.6, D/2, H - 0.3), (0.5, WALL_T, 0.6))   # window segment upper
add_box("WallLeft_colonly", (-W/2, 0, H/2), (WALL_T, D, H))
add_box("WallRight_colonly", (W/2, 0, H/2), (WALL_T, D, H))

# Interior prop collisions (player bumps into these)
# Drawer unit (at -3.5, -2.5)
add_box("DrawerUnit_colonly", (-3.5, -2.5, 0.6), (1.2, 0.5, 1.2))
# Phone table (at -0.5, -2.8)
add_box("PhoneTable_colonly", (-0.5, -2.8, 0.5), (0.5, 0.4, 1.0))
# Bed (at 3.0, -2.5)
add_box("Bed_colonly", (3.0, -2.5, 0.4), (2.0, 1.5, 0.5))
# Side table (at 3.5, 2.0)
add_box("SideTable_colonly", (3.5, 2.0, 0.4), (0.6, 0.6, 0.8))

# Yard ground collision (outside the front door)
yard = add_box("YardFloor_colonly", (0, D/2 + 4, 0.0), (20, 12, 0.1))

# ---------- also add a door trigger area (named for Godot Area3D) ----------
# The door threshold — player crosses this to "enter" (obj_enter_warehouse)
door_trigger = add_box("DoorTrigger_area", (0, D/2, 1.0), (1.4, 0.3, 2.2))

# ---------- interaction trigger markers (named for Godot Area3D detection) ----------
# These are small invisible boxes at prop locations the player interacts with
add_box("Trigger_Drawers_area", (-3.5, -2.2, 0.8), (1.3, 0.4, 1.0))
add_box("Trigger_Clothing_area", (-1.5, -2.6, 0.3), (0.9, 0.9, 0.5))
add_box("Trigger_Phone_area", (-0.5, -2.6, 1.1), (0.6, 0.5, 0.3))
add_box("Trigger_Window_area", (1.6, D/2 - 0.3, 1.6), (0.8, 0.5, 1.0))
add_box("Trigger_Footprints_area", (0.5, D/2 + 2.5, 0.1), (1.5, 1.5, 0.1))

# ---------- lighting (dusk + interior lamp) ----------
bpy.ops.object.light_add(type='SUN', location=(10, -10, 20))
sun = bpy.context.object; sun.name = "sun_dusk"
sun.data.energy = 1.2; sun.data.color = (0.85, 0.78, 0.70)
sun.rotation_euler = (math.radians(55), math.radians(10), math.radians(35))

bpy.ops.object.light_add(type='POINT', location=(3.5, 2.0, 1.3))
lamp = bpy.context.object; lamp.name = "interior_lamp"
lamp.data.energy = 40; lamp.data.color = (1.0, 0.82, 0.55); lamp.data.shadow_soft_size = 0.4

world = bpy.data.worlds.new("world")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.04, 0.05, 0.07, 1.0)
bg.inputs["Strength"].default_value = 0.6

# ---------- export ----------
bpy.ops.object.select_all(action='SELECT')
# exclude lights from export — scene provides its own lighting
for o in list(bpy.context.scene.objects):
	if o.type == 'LIGHT':
		o.select_set(False)
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True,
                          export_apply=True, export_yup=True, export_lights=False,
                          export_materials='EXPORT')
print("EXPORT_OK", OUT_GLB)
print("Total objects:", len(scene.objects))
