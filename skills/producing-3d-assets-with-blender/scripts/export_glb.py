"""Export a .blend to GLB for the browser.

Run:  bash blender_run.sh export_glb.py --blend asset.blend --out asset.glb
Exports every visible mesh/empty/armature object except names starting with "_" (helpers, studio rigs).
Lights and cameras are never exported: the browser supplies its own.
Custom properties on objects are written to glTF `extras` (read them in Three.js from `object.userData`).
"""
import argparse
import sys

import bpy


def parse():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--blend", required=True)
    p.add_argument("--out", required=True)
    return p.parse_args(argv)


def main():
    a = parse()
    bpy.ops.wm.open_mainfile(filepath=a.blend)
    bpy.ops.object.select_all(action="DESELECT")
    exported = []
    for o in bpy.context.scene.objects:
        if o.type in {"MESH", "EMPTY", "ARMATURE"} and not o.name.startswith("_") and not o.hide_viewport:
            o.select_set(True)
            exported.append(o.name)
    if not exported:
        raise RuntimeError("Nothing to export: no visible MESH/EMPTY/ARMATURE objects without a '_' prefix.")
    has_actions = len(bpy.data.actions) > 0
    bpy.ops.export_scene.gltf(
        filepath=a.out,
        export_format="GLB",
        use_selection=True,
        export_yup=True,          # Blender Z-up -> glTF Y-up
        export_apply=True,        # bake modifiers
        export_extras=True,       # custom properties -> extras
        export_cameras=False,
        export_lights=False,
        export_animations=has_actions,
    )
    print(f"EXPORTED {a.out} objects={exported}")


main()
