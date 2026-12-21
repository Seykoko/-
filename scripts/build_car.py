import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("output")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def mat(name, color, metallic=0.0, rough=0.38):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    return m

blue = mat("CAR-001 Technic Blue", (0.012, 0.10, 0.78), 0.25)
blue2 = mat("Blue Body Panels", (0.025, 0.26, 0.98), 0.18)
black = mat("Technic Black", (0.012, 0.016, 0.023))
rubber = mat("Tire Rubber", (0.008, 0.01, 0.014))
dark = mat("Wheel Graphite", (0.07, 0.085, 0.10), 0.5)
silver = mat("Metal Pins", (0.52, 0.58, 0.65), 0.7)
glass = mat("Smoked Glass", (0.018, 0.055, 0.085), 0.4, 0.16)
white = mat("Headlights", (0.8, 0.92, 1.0), 0.1, 0.2)
red = mat("Tail Lights", (0.8, 0.012, 0.018))

def cube(name, loc, dims, material, bevel=0.04):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        b = o.modifiers.new("Rounded LEGO edges", "BEVEL")
        b.width, b.segments = bevel, 3
        o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

def cyl(name, loc, radius, depth, material, rot=(0,0,0), vertices=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                       location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(material)
    b = o.modifiers.new("Edge bevel", "BEVEL")
    b.width, b.segments = 0.018, 2
    o.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    return o

# Main chassis and Technic-style structural beams
cube("Chassis center", (0,0,0.78), (3.8,1.35,0.25), black, 0.06)
for y in (-0.66,0.66):
    cube("Long Technic beam", (0,y,0.91), (3.75,0.16,0.18), black, 0.025)
    for i in range(9):
        x = -1.65 + i*0.41
        cyl("Beam pin detail", (x,y-0.085,0.91), 0.055, 0.025, silver,
            (math.pi/2,0,0), 16)
for x in (-1.30,1.30):
    cube("Axle cross beam", (x,0,0.82), (0.20,1.50,0.18), dark, 0.02)

# Four tires, rims and hubs
for x in (-1.30,1.30):
    for y in (-0.91,0.91):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.38, minor_radius=0.145,
            major_segments=40, minor_segments=16, location=(x,y,0.47),
            rotation=(math.pi/2,0,0))
        tire = bpy.context.object
        tire.name = "CAR-001 rubber tire"
        tire.data.materials.append(rubber)
        cyl("Wheel rim", (x,y*1.035,0.47), 0.275, 0.13, dark, (math.pi/2,0,0))
        cyl("Blue wheel hub", (x,y*1.11,0.47), 0.105, 0.15, blue2, (math.pi/2,0,0))
        for k in range(8):
            a = 2*math.pi*k/8
            cyl("Rim bolt", (x+0.20*math.cos(a),y*1.11,0.47+0.20*math.sin(a)),
                0.021, 0.16, silver, (math.pi/2,0,0), 12)

# Body shell, cockpit and exterior details
cube("Main blue body shell", (0,0,1.03), (4.05,1.68,0.40), blue, 0.15)
cube("Front hood", (1.30,0,1.29), (1.25,1.50,0.20), blue2, 0.11)
cube("Rear deck", (-1.47,0,1.28), (0.92,1.50,0.18), blue, 0.09)
cube("Cockpit roof", (-0.12,0,1.78), (1.42,1.30,0.15), blue2, 0.09)
cube("Front windshield", (0.62,0,1.60), (0.68,1.25,0.11), glass, 0.05)
cube("Rear window", (-0.83,0,1.59), (0.52,1.23,0.10), glass, 0.04)
for y in (-0.70,0.70):
    cube("Side door panel", (-0.05,y,1.23), (1.42,0.10,0.38), blue2, 0.05)
    cube("Side mirror", (0.66,y*1.22,1.52), (0.20,0.16,0.11), black, 0.03)
    cube("Front headlight", (1.97,y*0.69,1.24), (0.07,0.30,0.11), white, 0.02)
    cube("Rear tail light", (-2.02,y*0.69,1.23), (0.07,0.28,0.11), red, 0.02)
cube("Front bumper", (2.08,0,0.91), (0.25,1.75,0.13), black, 0.025)
cube("Rear bumper", (-2.06,0,0.91), (0.22,1.55,0.13), black, 0.025)
for y in (-0.62,0.62):
    cube("Rear wing support", (-1.78,y,1.55), (0.11,0.11,0.48), black, 0.02)
cube("Rear wing", (-1.78,0,1.80), (0.58,1.80,0.11), black, 0.035)

# Temporary studio camera and lights are used only to make the preview image.
scene = bpy.context.scene
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.20,0.23,0.29,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
bpy.ops.object.light_add(type="AREA", location=(1,-4,6))
key = bpy.context.object
key.name = "Preview light key"
key.data.energy, key.data.shape, key.data.size = 1500, "DISK", 6
key.rotation_euler = (math.radians(25),0,math.radians(10))
bpy.ops.object.light_add(type="AREA", location=(-4,3,4))
fill = bpy.context.object
fill.name = "Preview light fill"
fill.data.energy, fill.data.size = 850, 5
bpy.ops.object.camera_add(location=(6,-9,4.0))
cam = bpy.context.object
cam.name = "Temporary preview camera"
cam.data.lens = 55
cam.rotation_euler = (Vector((0,0,1.0)) - cam.location).to_track_quat("-Z","Y").to_euler()
scene.camera = cam

# Cycles CPU avoids EEVEE's OpenGL/EGL dependency on headless GitHub runners.
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1000, 700
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT, "CAR-001-preview.png")
scene.frame_set(1)
bpy.ops.render.render(write_still=True)

# Remove preview-only objects so the saved .blend contains the car model only.
bpy.data.objects.remove(cam, do_unlink=True)
bpy.data.objects.remove(key, do_unlink=True)
bpy.data.objects.remove(fill, do_unlink=True)
scene.camera = None
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "CAR-001.blend"))
print("PASS: CAR-001 vehicle model and preview image created.")
