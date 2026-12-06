# vibe-studio
Vibe Studio helps developers use code gen tools to generate visual assets and animations

## Skills

- `skills/designing-visuals-with-agents`: SVG designs made through several agents and a human who judges the images.
- `skills/designing-web-animations`: animations for websites, built from an inventory of every visible element.
- `skills/producing-3d-assets-with-blender`: 3D assets built with Blender and delivered as a GLB for Three.js.
- `skills/producing-web-fonts`: fonts and symbol fonts for websites and print, delivered as TTF and WOFF2 with a record of the checks that passed. Its design is in `docs/producing-web-fonts-skill-spec.md`, and the evidence behind it is in `workflow-lab/fonts/`.

- `skills/producing-flat-graphics`: a specific existing image (logo, lettering, card, table layout) redrawn as SVG and PNG from a generator, checked against the reference by measurement. Baseline and with-skill runs are in `workflow-lab/graphics/`.

## Testing the font skill

Run the two test folders separately. They each have a `conftest.py`, and the two collide when run in one command.

```bash
uv run --no-project --isolated --with fonttools==4.69.1 --with brotli==1.2.1 --with opentype-sanitizer==9.2.0 --with pillow==13.0.0 --with numpy==2.5.5 --with pytest python -I -m pytest skills/producing-web-fonts/tests -q
uv run --no-project --isolated --with fonttools==4.69.1 --with brotli==1.2.1 --with opentype-sanitizer==9.2.0 --with pillow==13.0.0 --with numpy==2.5.5 --with pytest python -I -m pytest workflow-lab/fonts/planted -q
```

The browser tests need Google Chrome. Run `bash skills/producing-web-fonts/scripts/preflight.sh` first to check the tools.

## Testing the flat graphics skill

```bash
uv run --no-project --isolated --with fonttools==4.69.1 --with pillow==13.0.0 --with numpy==2.5.5 --with pytest python -I -m pytest skills/producing-flat-graphics/tests -q
```

The render test needs Google Chrome. Run `bash skills/producing-flat-graphics/scripts/preflight.sh` first.
