import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("output")
FRAMES = os.path.join(OUT, "frames")
os.makedirs(FRAMES, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(name, color, metallic=0.0, rough=0.4):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    return m

blue = material("Technic Blue", (0.015, 0.12, 0.8), 0.25)
blue2 = material("Blue Panels", (0.025, 0.27, 1.0), 0.18)
black = material("Rubber and Technic Black", (0.012, 0.016, 0.023))
dark = material("Graphite", (0.07, 0.085, 0.10), 0.5)
silver = material("Metal Pins", (0.52, 0.58, 0.65), 0.7)
glass = material("Smoked Glass", (0.018, 0.055, 0.085), 0.4, 0.16)
white = material("Headlights", (0.8, 0.92, 1.0), 0.1, 0.2)
red = material("Tail Lights", (0.8, 0.012, 0.018))
roadmat = material("Asphalt", (0.055, 0.065, 0.078), 0, 0.9)
line_mat = material("Road Markings", (0.9, 0.9, 0.82))
green = material("Grass", (0.045, 0.24, 0.055))

def cube(name, loc, dims, mat, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new("Rounded edges", "BEVEL")
        b.width, b.segments = bevel, 2
        o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

def cylinder(name, loc, radius, depth, mat, rot=(0,0,0), vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                       location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    b = o.modifiers.new("Edge bevel", "BEVEL")
    b.width, b.segments = 0.018, 2
    o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

# Road
cube("Road", (0,0,-0.18), (42,8,0.3), roadmat, 0.02)
cube("Grass left", (0,5,-0.25), (42,2,0.25), green, 0.02)
cube("Grass right", (0,-5,-0.25), (42,2,0.25), green, 0.02)
for x in range(-19,21,4):
    cube("Dashed lane marking", (x,0,-0.015), (2,0.12,0.025), line_mat, 0.005)
for y in (-3.75,3.75):
    cube("Road edge line", (0,y,-0.01), (42,0.10,0.025), line_mat, 0.005)

# Chassis and Technic-style side beams
cube("Main chassis", (0,0,0.78), (3.9,1.45,0.28), black, 0.08)
for y in (-0.68,0.68):
    cube("Technic side beam", (0,y,0.88), (3.75,0.18,0.18), black, 0.025)
    for i in range(9):
        x = -1.68 + i*0.42
        cylinder("Beam pin ring", (x,y-0.096,0.88), 0.064, 0.025, silver,
                 (math.pi/2,0,0), 16)
for x in (-1.35,1.35):
    cube("Axle cross member", (x,0,0.82), (0.22,1.55,0.22), dark, 0.025)

# Wheels, tires, hubs
for x in (-1.35,1.35):
    for y in (-0.96,0.96):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.39, minor_radius=0.15,
            major_segments=32, minor_segments=12, location=(x,y,0.48),
            rotation=(math.pi/2,0,0))
        tire = bpy.context.object
        tire.name = "Rubber tire"
        tire.data.materials.append(black)
        cylinder("Wheel rim", (x,y*1.035,0.48), 0.285, 0.13, dark, (math.pi/2,0,0))
        cylinder("Blue wheel hub", (x,y*1.11,0.48), 0.105, 0.15, blue2, (math.pi/2,0,0))
        for k in range(8):
            a = 2*math.pi*k/8
            cylinder("Rim bolt", (x+0.205*math.cos(a),y*1.11,0.48+0.205*math.sin(a)),
                     0.022, 0.16, silver, (math.pi/2,0,0), 12)

# Bodywork and cockpit
cube("Lower blue body", (0,0,1.03), (4.15,1.72,0.42), blue, 0.16)
cube("Front hood", (1.32,0,1.30), (1.28,1.55,0.22), blue2, 0.12)
cube("Rear deck", (-1.48,0,1.31), (0.95,1.55,0.22), blue, 0.10)
cube("Cockpit roof", (-0.10,0,1.83), (1.48,1.35,0.16), blue2, 0.10)
cube("Windshield", (0.66,0,1.64), (0.72,1.30,0.12), glass, 0.06)
cube("Rear window", (-0.86,0,1.63), (0.55,1.28,0.10), glass, 0.05)
for y in (-0.72,0.72):
    cube("Door panel", (-0.05,y,1.25), (1.45,0.10,0.42), blue2, 0.06)
    cube("Side mirror", (0.68,y*1.22,1.56), (0.22,0.18,0.12), black, 0.04)
    cube("Headlight", (1.99,y*0.70,1.27), (0.08,0.34,0.12), white, 0.02)
    cube("Tail light", (-2.06,y*0.70,1.25), (0.08,0.30,0.13), red, 0.02)
cube("Front splitter", (2.12,0,0.92), (0.28,1.82,0.10), black, 0.025)
cube("Rear diffuser", (-2.08,0,0.91), (0.25,1.55,0.12), black, 0.025)
for y in (-0.66,0.66):
    cube("Wing support", (-1.82,y,1.62), (0.12,0.12,0.52), black, 0.025)
cube("Rear wing", (-1.82,0,1.91), (0.62,1.85,0.12), black, 0.04)

# Parent all car parts to one animated root
root = bpy.data.objects.new("CAR-001_motion_root", None)
bpy.context.collection.objects.link(root)
for obj in list(bpy.context.scene.objects):
    if obj != root and obj.type == "MESH" and obj.name not in (
        "Road","Grass left","Grass right","Dashed lane marking","Road edge line"):
        obj.parent = root
for frame, x in ((1,-5.0),(60,5.0)):
    root.location.x = x
    root.keyframe_insert(data_path="location", frame=frame, group="Car travel")

# Lighting and world
scene = bpy.context.scene
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.28,0.34,0.44,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.65
bpy.ops.object.light_add(type="AREA", location=(0,-4,8))
key = bpy.context.object
key.data.energy, key.data.shape, key.data.size = 1800, "DISK", 8
key.rotation_euler = (math.radians(25),0,math.radians(-12))
bpy.ops.object.light_add(type="AREA", location=(-3,4,5))
bpy.context.object.data.energy = 900
bpy.context.object.data.size = 7

# Camera tracks parallel beside the car, slightly elevated, left-to-right
bpy.ops.object.empty_add(location=(-5,0,1.18))
target = bpy.context.object
target.name = "Camera_Target"
bpy.ops.object.camera_add(location=(-5,-9,3.05))
cam = bpy.context.object
cam.name = "CAM_SIDE_TRACK_LEFT_TO_RIGHT"
cam.data.lens = 52
track = cam.constraints.new(type="TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"
for frame, x in ((1,-5.0),(60,5.0)):
    target.location = (x,0,1.18)
    target.keyframe_insert(data_path="location", frame=frame)
    cam.location = (x,-9,3.05)
    cam.keyframe_insert(data_path="location", frame=frame)

scene.camera = cam
scene.render.engine = "BLENDER_EEVEE"
scene.eevee.taa_render_samples = 16
scene.render.resolution_x, scene.render.resolution_y = 960, 540
scene.render.resolution_percentage = 100
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, 60
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT, "preview.png")
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "CAR-001.blend"))
bpy.ops.render.render(write_still=True)
scene.render.filepath = os.path.join(FRAMES, "frame_")
bpy.ops.render.render(animation=True)
print("CAR-001_BUILD_COMPLETE")
