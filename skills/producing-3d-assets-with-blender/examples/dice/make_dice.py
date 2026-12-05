"""Build a matched pair of casino-style dice and save the editable .blend.

Run:  bash scripts/blender_run.sh examples/dice/make_dice.py --out assets/dice/source/dice.blend
Options: --body R,G,B   --pip R,G,B   --bevel 0.085   --pip-radius 0.088   (linear RGB, 0-1)

Face convention (Blender Z-up, right-handed): 1=+X 2=+Y 3=+Z 4=-Z 5=-Y 6=-X.
Opposite faces sum to 7 and n1 . (n2 x n3) = +1, which is the standard (Western) right-handed die.
The exported node `extras.faceNormals` holds these normals in glTF's Y-up frame so the browser never hardcodes them.

How pips are made: spherical dimples are boolean-cut out of a bevelled cube, then each dimple is filled with a
sphere cap clipped to the die volume. The cap carries the dark material, so the pips are real recessed-looking
geometry with a separate material slot and need no textures.
"""
import argparse
import json
import math
import sys

import bpy
from mathutils import Vector

FACES = {1: (1, 0, 0), 2: (0, 1, 0), 3: (0, 0, 1), 4: (0, 0, -1), 5: (0, -1, 0), 6: (-1, 0, 0)}
G = 0.25  # pip grid spacing on a unit die
PATTERN = {
    1: [(0, 0)],
    2: [(-G, -G), (G, G)],
    3: [(-G, -G), (0, 0), (G, G)],
    4: [(-G, -G), (-G, G), (G, -G), (G, G)],
    5: [(-G, -G), (-G, G), (G, -G), (G, G), (0, 0)],
    6: [(-G, -G), (-G, 0), (-G, G), (G, -G), (G, 0), (G, G)],
}
LIFT = 0.03  # dimple sphere centre height above the face: sets pip depth


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--body", default="0.93,0.89,0.78")
    p.add_argument("--pip", default="0.02,0.02,0.025")
    p.add_argument("--bevel", type=float, default=0.085)
    p.add_argument("--pip-radius", type=float, default=0.088)
    return p.parse_args(argv)


def rgb(s):
    r, g, b = (float(v) for v in s.split(","))
    return (r, g, b, 1.0)


def face_basis(n):
    n = Vector(n)
    up = Vector((0, 0, 1)) if abs(n.z) < 0.9 else Vector((1, 0, 0))
    u = n.cross(up).normalized()
    v = n.cross(u).normalized()
    return u, v


def pip_spheres(radius, name):
    objs = []
    for value, n in FACES.items():
        u, v = face_basis(n)
        for a, b in PATTERN[value]:
            centre = Vector(n) * (0.5 + LIFT) + u * a + v * b
            bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=radius, location=centre)
            o = bpy.context.object
            o.name = f"{name}_{value}"
            objs.append(o)
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    return bpy.context.object


def apply_modifier(obj, mod):
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)


def material(name, colour, roughness, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = colour
    b.inputs["Roughness"].default_value = roughness
    b.inputs["Coat Weight"].default_value = coat      # exports as KHR_materials_clearcoat
    b.inputs["Coat Roughness"].default_value = 0.05
    return m


def build(a):
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    body = bpy.context.object
    bevel = body.modifiers.new("bevel", "BEVEL")
    bevel.width, bevel.segments, bevel.limit_method = a.bevel, 6, "NONE"
    apply_modifier(body, bevel)

    # Clip volume for the pip caps: the bevelled body, a hair smaller so caps sit just under the face.
    clip = body.copy()
    clip.data = body.data.copy()
    bpy.context.collection.objects.link(clip)
    clip.scale = (0.9995,) * 3

    cutters = pip_spheres(a.pip_radius, "cut")
    diff = body.modifiers.new("dimples", "BOOLEAN")
    diff.operation, diff.object, diff.solver = "DIFFERENCE", cutters, "EXACT"
    apply_modifier(body, diff)
    bpy.data.objects.remove(cutters, do_unlink=True)

    inlay = pip_spheres(a.pip_radius * 0.975, "inlay")
    cap = inlay.modifiers.new("clip", "BOOLEAN")
    cap.operation, cap.object, cap.solver = "INTERSECT", clip, "EXACT"
    apply_modifier(inlay, cap)
    bpy.data.objects.remove(clip, do_unlink=True)

    # Materials: set each object's single slot BEFORE joining so the two slots survive the join.
    body.data.materials.clear()
    inlay.data.materials.clear()
    body.data.materials.append(material("DieBody", rgb(a.body), 0.22, coat=0.6))
    inlay.data.materials.append(material("PipInlay", rgb(a.pip), 0.35))
    for obj in (body, inlay):
        for poly in obj.data.polygons:
            poly.material_index = 0
    bpy.ops.object.select_all(action="DESELECT")
    body.select_set(True)
    inlay.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    die = bpy.context.object
    die.data.name = "DieMesh"
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))

    # glTF frame is Y-up: Blender (x, y, z) -> glTF (x, z, -y).
    die["faceNormals"] = json.dumps({str(k): [n[0], n[2], -n[1]] for k, n in FACES.items()})
    die["edgeLength"] = 1.0
    return die


def main():
    a = parse()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    d1 = build(a)
    d1.name = "Die_1"
    d1.location = (-0.8, 0, 0.5)
    d2 = d1.copy()
    d2.data = d1.data  # shared mesh: both dice reuse one set of vertices in the GLB
    d2.name = "Die_2"
    d2.location = (0.8, 0, 0.5)
    d2.rotation_euler = (0.3, 0.5, 0.9)
    bpy.context.collection.objects.link(d2)
    bpy.ops.wm.save_as_mainfile(filepath=a.out)
    print(f"SAVED {a.out} tris={sum(len(p.vertices) - 2 for p in d1.data.polygons)} per die")


main()
