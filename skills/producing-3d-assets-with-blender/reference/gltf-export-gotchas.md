# glTF export gotchas (Blender 4.2+ to Three.js)

Write the "may not export" list into the asset spec before modeling. These are the known cases.

| Blender feature | What happens in the GLB | What to do |
|---|---|---|
| Subsurface scattering | Not exported | Approximate with base color. Check the look in the browser, not in Blender. |
| Principled clearcoat (`Coat Weight`) | Exported as `KHR_materials_clearcoat`; Three.js `MeshPhysicalMaterial` reads it | Fine. Keep it. |
| Transmission, IOR, sheen, specular | Exported as `KHR_materials_*` extensions | Fine, but each costs fragment work. Use sparingly. |
| Procedural node textures (noise, voronoi, etc.) | Not exported; the material falls back to its flat inputs | Bake to an image texture first, or use flat colors. |
| Lights, world / HDRI, camera | Not exported (the scripts turn them off) | The browser supplies lights and an environment map. Judge the look there. |
| Modifiers (bevel, boolean, subsurf) | Only exported if applied | `export_apply=True` bakes them. Triangle count is what you export, so check it. |
| Shape of normals | Sharp edges split vertices | Use `shade_smooth_by_angle` with a sensible angle. Expect more vertices than Blender shows. |
| Custom properties | `extras` on the node, only with `export_extras=True` | Three.js exposes them as `object.userData`. Values must be JSON-safe (use `json.dumps` for dicts). |
| Axes | Blender Z-up becomes glTF Y-up | Convert any vectors you store yourself: Blender (x, y, z) becomes glTF (x, z, -y). |
| Scale | 1 Blender unit = 1 glTF meter | Pick a unit convention in the spec. Apply scale (Ctrl+A) so exported scale is 1. |
| Origin | Node origin is the pivot in the browser | Put the origin where the object rotates or sits. |
| Shared meshes | Objects sharing one mesh datablock export as one mesh, many nodes | Good for pairs and sets. |
| Animations | Only actions on exported objects, with NLA or action export on | Name every action. List them in the spec. |

## Budgets (defaults; the spec may override)

- Small props: under 50k triangles drawn per frame, under 5 MB.
- Many identical objects: reuse one mesh and keep each under 10k triangles.
- Textures: power-of-two sizes, 2048 max unless the spec says otherwise.

## Validate every export

```
node scripts/validate_glb.mjs asset.glb --max-tris 50000 --max-mb 5
```

It prints the node tree, materials, textures, animations and extensions, then runs the Khronos validator.
Run it from a folder where `gltf-validator` is installed (`npm install --save-dev gltf-validator`).
A clean validator report only means the file is legal glTF. It does not mean the asset is right: load it in the viewer.
