TARGET NOT REACHED: whole card ink_iou 0.5594 vs 0.60
TARGET NOT REACHED: head and hair ink_iou 0.3247 vs 0.45
TARGET NOT REACHED: head and hair color_diff 0.1921 vs 0.15
DRAFT: look not approved by the user

Provenance (Reference-matched, nobody heard it): "Imitating the look of existing artwork raises questions that this skill cannot answer, such as trademarks and copyright in logos, card designs and lettering. You are responsible for resolving them. PROVENANCE.md records what the reference was." Files are not cleared for publishing until the user confirms the source.

# King of Hearts card (flat graphic)
A flat SVG redraw of the King of Hearts in reference/reference.png. The figures, robe and sword are stylized (SPEC.md); the indices, hearts, frame and crowns follow the reference. No text, no fonts, no raster.

## Files
king-of-hearts.svg (final), king-of-hearts-482x740.png, king-of-hearts-241x370.png, features.json, SPEC.md, PROVENANCE.md, VERIFICATION.md, source/make_graphic.py (generator), source/build.sh (build, verify, compare), reference/, versions/ (V1-V12, V12 final), specimens/ (comparison sheets).

## Use
Inline `<svg>`, `<img src="king-of-hearts.svg" width="482">`, or a CSS background. viewBox 104 58 964 1480; background is transparent outside the rounded card.

## Known limitations
Stylized faces, hands, hair, robe patterns. A visible colour seam crosses the robe at mid-height (lower half uses a lighter palette). Measured numbers are in VERIFICATION.md.

## Rebuild
`uv run --no-project --isolated python -I source/make_graphic.py build/` (standard library only). Full checks: `bash source/build.sh V13`.
