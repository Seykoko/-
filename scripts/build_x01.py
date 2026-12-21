#!/usr/bin/env python3
"""Build an original six-wheel LEGO-Technic-inspired X-01 concept as a GLB.
Pure Python + trimesh; no Blender required.
"""
from pathlib import Path
import math
import numpy as np
import trimesh

OUT = Path("output")
OUT.mkdir(exist_ok=True)
scene = trimesh.Scene()

MAT = {
    "blue": [16, 92, 224, 255],
    "blue_light": [42, 150, 255, 255],
    "black": [24, 29, 37, 255],
    "rubber": [12, 14, 18, 255],
    "metal": [170, 184, 198, 255],
    "steel": [95, 111, 128, 255],
    "orange": [255, 105, 20, 255],
    "glass": [24, 52, 70, 255],
    "red": [230, 25, 38, 255],
    "white": [220, 242, 255, 255],
    "gold": [222, 166, 42, 255],
}

_part_counter = 0

def add(mesh, name, color):
    global _part_counter
    _part_counter += 1
    mesh.visual.face_colors = np.tile(np.array(MAT[color], dtype=np.uint8), (len(mesh.faces), 1))
    mesh.metadata["part_type"] = name
    # Every physical piece must have its own unique scene-graph node.
    # Reusing node names causes repeated LEGO parts to overwrite/collide.
    unique_name = f"{name}__{_part_counter:04d}"
    scene.add_geometry(mesh, node_name=unique_name, geom_name=unique_name)

def box(name, center, size, color, bevel=0):
    m = trimesh.creation.box(extents=size)
    m.apply_translation(center)
    add(m, name, color)

def cylinder(name, center, radius, length, axis, color, sections=24):
    m = trimesh.creation.cylinder(radius=radius, height=length, sections=sections)
    if axis == "x":
        m.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], [1, 0, 0]))
    elif axis == "y":
        m.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], [0, 1, 0]))
    m.apply_translation(center)
    add(m, name, color)

def sphere(name, center, radius, color):
    m = trimesh.creation.icosphere(subdivisions=2, radius=radius)
    m.apply_translation(center)
    add(m, name, color)

def beam_x(name, x0, x1, y, z, color="blue"):
    box(name, ((x0+x1)/2, y, z), (x1-x0, .16, .16), color)
    count = max(2, int((x1-x0)/.32)+1)
    for i in range(count):
        x = x0 + (x1-x0)*i/(count-1)
        cylinder(name+"_hole_rim", (x, y-.086, z), .071, .018, "y", "black", 16)
        cylinder(name+"_pin", (x, y-.101, z), .034, .025, "y", "metal", 12)

def beam_y(name, x, y0, y1, z, color="blue"):
    box(name, (x, (y0+y1)/2, z), (.16, y1-y0, .16), color)
    count = max(2, int((y1-y0)/.32)+1)
    for i in range(count):
        y = y0 + (y1-y0)*i/(count-1)
        cylinder(name+"_hole_rim", (x+.086, y, z), .071, .018, "x", "black", 16)
        cylinder(name+"_pin", (x+.101, y, z), .034, .025, "x", "metal", 12)

# X-01 open Technic ladder chassis: three axles, six wheels.
for y in (-.62, .62):
    beam_x("Main perforated chassis rail", -2.05, 2.05, y, .88, "black")
    beam_x("Upper blue chassis rail", -1.72, 1.72, y, 1.08, "blue")
for x in (-1.55, 0, 1.55):
    beam_y("Cross member", x, -.78, .78, .88, "blue_light")
    beam_y("Lower cross member", x, -.72, .72, .66, "black")

# Reinforced bulkheads and visible pin connectors.
for x in (-1.62, 0, 1.62):
    for y in (-.62, .62):
        box("Bulkhead connector", (x, y, 1.19), (.24, .22, .30), "orange")
        cylinder("Connector pin", (x, y-.13, 1.19), .07, .08, "y", "metal")

# Six chunky wheels, rims, hubs, tread blocks and axles.
wheel_x = (-1.55, 0, 1.55)
for axle_i, x in enumerate(wheel_x):
    cylinder("Full width axle", (x, 0, .55), .075, 2.15, "y", "steel")
    for side, y in enumerate((-1.02, 1.02)):
        cylinder("Wide rubber tyre", (x, y, .55), .48, .34, "y", "rubber", 40)
        cylinder("Alloy rim", (x, y + (-.18 if y < 0 else .18), .55), .31, .08, "y", "metal", 32)
        cylinder("Blue hub cap", (x, y + (-.23 if y < 0 else .23), .55), .14, .10, "y", "blue_light")
        for k in range(10):
            a = 2*math.pi*k/10
            tx, tz = x + .455*math.cos(a), .55 + .455*math.sin(a)
            box("Individual tyre tread lug", (tx, y, tz), (.14, .36, .075), "rubber")
        for k in range(8):
            a = 2*math.pi*k/8
            cylinder("Wheel bolt", (x+.235*math.cos(a), y+(-.24 if y<0 else .24), .55+.235*math.sin(a)),
                     .026, .035, "y", "gold", 10)

# Functional-looking independent suspension: arms, dampers and coil rings.
for x in wheel_x:
    for y in (-.62, .62):
        box("Suspension lower wishbone", (x, y*1.22, .72), (.62, .12, .10), "black")
        box("Suspension upper wishbone", (x, y*1.22, .99), (.52, .10, .09), "blue")
        cylinder("Damper body", (x, y*1.18, .94), .075, .42, "z", "orange")
        cylinder("Damper piston", (x, y*1.18, 1.18), .027, .30, "z", "metal")
        for j in range(6):
            cylinder("Visible coil spring", (x, y*1.18, .79+j*.045), .105, .025, "z", "gold", 20)

# Steering rack, tie rods and steering column.
box("Steering rack", (1.55, 0, 1.12), (.16, 1.25, .10), "metal")
for y in (-.60, .60):
    box("Steering tie rod", (1.55, y, .92), (.48, .055, .055), "orange")
cylinder("Steering column", (1.05, 0, 1.30), .045, .72, "x", "metal")
cylinder("Steering wheel", (1.05, 0, 1.72), .19, .055, "y", "black")

# Mid-mounted V6 engine: block, six cylinders, pistons and crankshaft.
box("V6 engine block", (-.05, 0, 1.40), (.92, .76, .52), "steel")
cylinder("Crankshaft", (-.05, 0, 1.39), .075, 1.05, "y", "metal")
for side in (-1, 1):
    for i in range(3):
        x = -.36 + i*.30
        y = side*.34
        cylinder("Engine cylinder sleeve", (x, y, 1.60), .12, .28, "z", "black")
        cylinder("Visible piston crown", (x, y, 1.73), .082, .07, "z", "metal")
        box("Piston connecting rod", (x, y*.55, 1.48), (.07, .07, .28), "orange")
        cylinder("Intake trumpet", (x, y*1.35, 1.83), .07, .18, "z", "gold")
# Gearbox and exposed gear cluster.
box("Sequential gearbox", (-.82, 0, 1.22), (.56, .62, .40), "black")
for i, r in enumerate((.22, .16, .12, .19)):
    cylinder("Gear axle", (-.82+i*.16, 0, 1.23), .035, .78, "y", "metal")
    cylinder("Visible transmission gear", (-.82+i*.16, -.42, 1.23), r, .10, "y", "gold", 32)
    cylinder("Gear center", (-.82+i*.16, -.49, 1.23), .055, .08, "y", "steel")

# Bodywork is skeletal and deliberately leaves the engineering exposed.
for y in (-.56, .56):
    box("Front fender blade", (1.72, y, 1.30), (.82, .22, .16), "blue")
    box("Rear fender blade", (-1.72, y, 1.30), (.82, .22, .16), "blue")
    box("Side sill armor", (0, y, 1.14), (1.35, .12, .12), "blue_light")
box("Nose splitter", (2.13, 0, 1.02), (.34, 1.42, .09), "black")
box("Rear diffuser", (-2.08, 0, .99), (.30, 1.38, .12), "black")
box("Floating cockpit canopy", (.42, 0, 1.84), (.88, .78, .12), "glass")
box("Canopy frame", (.42, 0, 1.92), (.98, .88, .055), "blue_light")
for y in (-.34, .34):
    box("LED headlamp", (2.12, y, 1.24), (.07, .22, .09), "white")
    box("Rear red light", (-2.10, y, 1.27), (.07, .20, .09), "red")
# Distinctive dorsal spine and rear aero bridge.
box("Central orange spine", (-.15, 0, 1.76), (1.65, .13, .12), "orange")
for y in (-.62, .62):
    box("Aero wing pylon", (-1.88, y, 1.53), (.10, .10, .42), "black")
box("High rear aero wing", (-1.88, 0, 1.76), (.62, 1.82, .10), "blue_light")

# Technical display plinth is omitted: model only, no road or scene props.
scene.metadata["title"] = "X-01 Six-Wheel Technic Hypercar"
scene.metadata["description"] = "Original Python-generated LEGO-Technic-inspired mechanical concept."
glb = OUT / "X01-LEGO-Technic.glb"
scene.export(glb)
(OUT / "BUILD-REPORT.txt").write_text(
    "X-01 LEGO TECHNIC CONCEPT\n"
    "PASS: GLB scene exported by Python + trimesh.\n"
    "Six wheels | perforated beam details | independent dampers | steering links | "
    "V6 engine | exposed sequential gearbox | blue/orange bodywork.\n"
    "No Blender used.\n", encoding="utf-8")
print(f"PASS: {glb} ({glb.stat().st_size} bytes)")
