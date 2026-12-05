"""Render preview images of a .blend without modifying it.

Run:  bash blender_run.sh render_previews.py --blend asset.blend --out previews/
Options:
  --views three_quarter,front,top,back   named camera directions (see VIEWS)
  --engine cycles|eevee                  cycles (default) gives trustworthy glossy reflections
  --size 1000x700   --samples 48
  --no-studio                            keep the file's own lights/world instead of adding a studio rig
  --floor                                add a neutral floor under the asset (shows contact shadows)
Objects whose names start with "_" are ignored when framing and are hidden from the render.
"""
import argparse
import math
import sys

import bpy
from mathutils import Vector

# name -> (azimuth degrees from -Y axis, elevation degrees). Blender is Z-up; the camera looks at the asset centre.
VIEWS = {
    "three_quarter": (35, 28),
    "front": (0, 8),
    "back": (180, 20),
    "side": (90, 8),
    "top": (0, 88),
    "underside": (0, -60),
}


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--views", default="three_quarter,front,top,back")
    p.add_argument("--engine", default="cycles", choices=["cycles", "eevee"])
    p.add_argument("--size", default="1000x700")
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--no-studio", action="store_true")
    p.add_argument("--floor", action="store_true")
    return p.parse_args(argv)


def asset_objects():
    return [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.name.startswith("_") and not o.hide_render]


def bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi


def area_light(name, loc, target, energy, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy, data.size = energy, size
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return obj


def build_studio(center, radius):
    """Neutral three-light rig plus a soft grey world so glossy materials have something to reflect."""
    world = bpy.data.worlds.new("_studio_world")
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.55, 0.57, 0.6, 1)
    bg.inputs[1].default_value = 0.8
    bpy.context.scene.world = world
    k = radius * 4.0
    scale = radius * radius * 90  # area-light watts scale with distance squared
    area_light("_key", center + Vector((k * 0.7, -k * 0.8, k * 0.9)), center, scale * 6, radius * 3)
    area_light("_fill", center + Vector((-k, -k * 0.3, k * 0.4)), center, scale * 2.5, radius * 4)
    area_light("_rim", center + Vector((-k * 0.3, k, k * 0.7)), center, scale * 4, radius * 3)


def add_floor(lo, center, radius):
    bpy.ops.mesh.primitive_plane_add(size=radius * 40, location=(center.x, center.y, lo.z))
    floor = bpy.context.object
    floor.name = "_floor"
    mat = bpy.data.materials.new("_floor_mat")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.45, 0.46, 0.48, 1)
    bsdf.inputs["Roughness"].default_value = 0.8
    floor.data.materials.append(mat)


def main():
    a = parse()
    bpy.ops.wm.open_mainfile(filepath=a.blend)
    sc = bpy.context.scene
    objs = asset_objects()
    if not objs:
        raise RuntimeError("No renderable mesh objects found (objects named '_*' are ignored).")
    for o in sc.objects:
        if o.name.startswith("_") and o.type == "MESH":
            o.hide_render = True
    lo, hi = bounds(objs)
    center = (lo + hi) / 2
    radius = max((hi - lo).length / 2, 1e-3)

    if not a.no_studio:
        build_studio(center, radius)
    if a.floor:
        add_floor(lo, center, radius)

    w, h = (int(v) for v in a.size.split("x"))
    sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    if a.engine == "cycles":
        sc.render.engine = "CYCLES"
        sc.cycles.samples = a.samples
        sc.cycles.use_denoising = True
        sc.cycles.device = "CPU"
    else:
        sc.render.engine = "BLENDER_EEVEE"

    cam_data = bpy.data.cameras.new("_cam")
    cam_data.lens = 70
    cam = bpy.data.objects.new("_cam", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam
    fov = 2 * math.atan(cam_data.sensor_width / (2 * cam_data.lens))
    # Sensor fit is on the larger image side, so portrait renders need extra distance to keep the asset in frame.
    dist = radius / math.sin(fov / 2) * 1.25 * max(1.0, h / w)

    for name in a.views.split(","):
        if name not in VIEWS:
            raise RuntimeError(f"Unknown view '{name}'. Known: {', '.join(VIEWS)}")
        az, el = (math.radians(v) for v in VIEWS[name])
        direction = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
        cam.location = center + direction * dist
        cam.rotation_euler = (center - cam.location).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = f"{a.out.rstrip('/')}/{name}.png"
        bpy.ops.render.render(write_still=True)
        print(f"RENDERED {sc.render.filepath}")


main()
