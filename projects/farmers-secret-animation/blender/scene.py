import bpy
import math
import os
from mathutils import Vector

# The Farmer's Secret — procedural low-poly story animation.
# Run: blender -b -P scene.py -- --output /tmp/frames --width 720 --height 1280 --fps 30
args = __import__("sys").argv
if "--" in args:
    args = args[args.index("--") + 1:]
else:
    args = []
def arg(name, default):
    try:
        return args[args.index(name) + 1]
    except (ValueError, IndexError):
        return default

OUT = os.path.abspath(arg("--output", "render/frames"))
W = int(arg("--width", "720"))
H = int(arg("--height", "1280"))
FPS = int(arg("--fps", "30"))
DURATION = 49
END = DURATION * FPS
os.makedirs(OUT, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

def mat(name, color, rough=0.88):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*color, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    return m

grass = mat("Meadow | vivid green", (0.20, 0.48, 0.16))
hillmat = mat("Hill green", (0.31, 0.61, 0.23))
trunkmat = mat("Warm tree bark", (0.27, 0.12, 0.055))
leaf1 = mat("Leaf emerald", (0.10, 0.34, 0.12))
leaf2 = mat("Leaf fresh", (0.22, 0.52, 0.16))
leaf3 = mat("Leaf sunlit", (0.38, 0.64, 0.20))
skin = mat("Farmer skin", (0.78, 0.48, 0.30))
shirt = mat("Farmer shirt | blue", (0.10, 0.30, 0.68))
pants = mat("Farmer trousers", (0.16, 0.20, 0.27))
hatmat = mat("Farmer hat | straw", (0.78, 0.56, 0.22))
cloudmat = mat("Soft white clouds", (0.95, 0.97, 1.0))
heartaccent = mat("Heart clearing flowers", (0.95, 0.72, 0.38))

def smooth_key(obj, frame):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"

def cube(name, loc, scale, material, bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new("Soft toy-like edges", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    o.data.materials.append(material)
    return o

def ico(name, loc, scale, material, subdivisions=1):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = scale
    o.data.materials.append(material)
    return o

def cylinder(name, loc, radius, depth, material, vertices=7):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=loc)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    return o

# World, meadow, distant rolling hills.
world = bpy.context.scene.world
world.color = (0.36, 0.55, 0.78)
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.42, 0.68, 0.92, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.8
cube("Endless meadow", (0, 0, -0.45), (100, 100, 0.8), grass)
for i, (x, y, sx, sy, sz) in enumerate([(-13, 12, 18, 10, 3), (14, 17, 20, 12, 4), (0, 26, 28, 12, 4)]):
    ico("Soft rolling hill %02d" % i, (x, y, 0.1), (sx, sy, sz), hillmat, 2)

# Sunlight and ambient fill.
bpy.ops.object.light_add(type="SUN", location=(0, -8, 18))
sun = bpy.context.object
sun.data.energy = 2.1
sun.rotation_euler = (math.radians(24), math.radians(-28), math.radians(-25))
bpy.ops.object.light_add(type="AREA", location=(-8, -10, 12))
fill = bpy.context.object
fill.data.energy = 950
fill.data.shape = "DISK"
fill.data.size = 9
fill.rotation_euler = (math.radians(22), 0, math.radians(-25))

# A compact, expressive toy-like farmer, assembled from simple shapes.
farmer = bpy.data.objects.new("Farmer root | animated", None)
bpy.context.collection.objects.link(farmer)
def parent(o):
    o.parent = farmer
    return o

parent(cube("Farmer torso", (0, 0, 1.45), (0.72, 0.42, 0.92), shirt, 0.12))
parent(ico("Farmer head", (0, -0.01, 2.18), (0.34, 0.33, 0.38), skin, 2))
parent(cylinder("Farmer straw hat brim", (0, 0, 2.49), 0.43, 0.09, hatmat, 10))
parent(ico("Farmer hat crown", (0, 0, 2.57), (0.27, 0.26, 0.17), hatmat, 1))
for x in (-0.19, 0.19):
    parent(ico("Simple eye", (x, -0.306, 2.22), (0.035, 0.025, 0.045), pants, 2))
for x in (-0.21, 0.21):
    leg = parent(cube("Farmer leg", (x, 0, 0.78), (0.22, 0.28, 0.75), pants, 0.07))
    boot = parent(cube("Farmer boot", (x, -0.09, 0.39), (0.27, 0.40, 0.18), trunkmat, 0.04))
for x in (-0.49, 0.49):
    parent(ico("Farmer hand", (x, -0.02, 1.48), (0.13, 0.14, 0.15), skin, 1))

# Trees arranged on a grid, with the central clearing shaped like a heart.
# Heart equation sampled on a regular grid; each tree is a separate animated object.
tree_positions = []
for gx in range(-10, 11):
    for gy in range(-10, 11):
        x, y = gx * 1.0, gy * 1.0
        # Plant the forest in a recognizable heart silhouette, with a small
        # central glade so the aerial reveal has a clear focal point.
        X, Y = x / 7.8, (y - 1.0) / 7.8
        heart = (X*X + Y*Y - 1)**3 - X*X*Y**3
        inside = heart <= 0
        central_glade = (x / 1.25)**2 + ((y - 0.4) / 1.05)**2 < 1
        if inside and not central_glade:
            tree_positions.append((x, y))
# Add a few distant framing trees.
for x, y in [(-12,-5),(-11,5),(12,-4),(11,6),(-7,13),(8,13),(0,15)]:
    tree_positions.append((x,y))

trees = []
for i, (x, y) in enumerate(tree_positions):
    trunk = cylinder("Tree trunk %03d" % i, (x, y, 0.65), 0.12, 1.3, trunkmat, 6)
    crown_mat = (leaf1, leaf2, leaf3)[i % 3]
    crown = ico("Faceted tree crown %03d" % i, (x, y, 1.62), (0.62, 0.62, 0.82), crown_mat, 1)
    trees.append((trunk, crown))
    for obj in (trunk, crown):
        obj.scale.z = 0.001
        obj.keyframe_insert(data_path="scale", frame=1)
        obj.scale.z = 1
        obj.keyframe_insert(data_path="scale", frame=360)
        smooth_key(obj, 1)

# Scattered small flowers around the clearing edge.
for i in range(70):
    a = i * 2.399
    r = 7.0 + (i % 5) * 0.28
    x, y = math.cos(a)*r, math.sin(a)*r + 1
    ico("Meadow flower", (x, y, 0.06), (0.055, 0.055, 0.035), heartaccent, 1)

# Farmer motion: gentle walk-in, planting gesture, then still emotional beat.
farmer.location = (0, -8, 0)
farmer.keyframe_insert(data_path="location", frame=1)
farmer.location = (0, -4, 0)
farmer.keyframe_insert(data_path="location", frame=210)
farmer.location = (0.7, -3.6, 0)
farmer.keyframe_insert(data_path="location", frame=510)
farmer.location = (0, -8, 0)
farmer.keyframe_insert(data_path="location", frame=END)
smooth_key(farmer, 1)
farmer.rotation_euler[2] = 0
farmer.keyframe_insert(data_path="rotation_euler", frame=1)
farmer.rotation_euler[2] = math.radians(18)
farmer.keyframe_insert(data_path="rotation_euler", frame=510)
farmer.rotation_euler[2] = math.radians(-8)
farmer.keyframe_insert(data_path="rotation_euler", frame=END)

# Camera target helper with animated positions and focal length for fluid story movement.
bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 1))
target = bpy.context.object
target.name = "Camera target"
bpy.ops.object.camera_add(location=(0, -19, 10))
cam = bpy.context.object
cam.name = "Cinematic camera"
bpy.context.scene.camera = cam
cam.data.lens = 42
def aim(frame, loc, target_loc, lens=None):
    cam.location = loc
    cam.keyframe_insert(data_path="location", frame=frame)
    target.location = target_loc
    target.keyframe_insert(data_path="location", frame=frame)
    direction = Vector(target_loc) - Vector(loc)
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)
    if lens:
        cam.data.lens = lens
        cam.data.keyframe_insert(data_path="lens", frame=frame)
aim(1, (0,-19,10), (0,0,1), 42)
aim(180, (-3,-13,7), (0,-1,1.2), 48)
aim(420, (0,-14,8), (0,0,1.1), 48)
# Slow crane-up into a high, nearly top-down reveal of the heart clearing.
aim(900, (0,-12,18), (0,1,0), 38)
aim(1120, (0,-3,27), (0,1,0), 34)
aim(END, (0,-2,30), (0,1,0), 34)
for obj in (cam, target):
    smooth_key(obj, 1)

# Clouds drifting slowly across the distant sky.
for i, (x,y,z) in enumerate([(-12,20,12), (0,25,15), (13,22,13)]):
    cloud = ico("Cloud %d" % i, (x,y,z), (2.3,0.8,0.65), cloudmat, 2)
    cloud.keyframe_insert(data_path="location", frame=1)
    cloud.location.x += 3
    cloud.keyframe_insert(data_path="location", frame=END)
    smooth_key(cloud, 1)

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = END
# Compatible with Blender 4.0 (EEVEE) and 4.2+ (EEVEE Next).
available_engines = scene.render.bl_rna.properties["engine"].enum_items.keys()
scene.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in available_engines else "BLENDER_EEVEE"
if hasattr(scene, "eevee") and hasattr(scene.eevee, "taa_render_samples"):
    scene.eevee.taa_render_samples = 16
scene.render.resolution_x = W
scene.render.resolution_y = H
scene.render.resolution_percentage = 100
scene.render.fps = FPS
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.filepath = os.path.join(OUT, "frame_")
scene.render.film_transparent = False
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "Medium High Contrast" if bpy.app.version < (4, 1, 0) else "AgX - Medium High Contrast"
scene.camera.data.dof.use_dof = False
scene.render.use_file_extension = True
scene.frame_set(1)
bpy.ops.render.render(animation=True)
