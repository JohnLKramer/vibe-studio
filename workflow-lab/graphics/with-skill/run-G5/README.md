DRAFT: look not approved by the user

# King of Hearts card (flat graphic)
A flat SVG redraw of the King of Hearts in reference/reference.png. The court figure (face, hands, robe) is stylized, not faithful.

Files: king-of-hearts.svg, king-of-hearts.png (954x1473), king-of-hearts-477.png (477x737), source/make_graphic.py, SPEC.md, PROVENANCE.md, VERIFICATION.md, versions/ (V1 to V5; V1 to V4 kept), specimens/ (sheets).

Use: inline the SVG, or `<img src="king-of-hearts.svg" width="477">`, or as a CSS background. Corners outside the rounded card are transparent.

Known limitations (stylized region, Default decision): the robe pattern, face, hair and hand detail are simplified. The whole-card checks for ink_iou and color_diff FAIL against the spec thresholds (see VERIFICATION.md). The seam across the middle of the robe and the thin sword are visible defects that remain unfixed in V5.

Rebuild: `uv run --no-project --isolated python -I source/make_graphic.py versions/KingOfHearts_V6` (standard library only), then `bash <skill>/scripts/render.sh <svg> <png> 954 1473 transparent`.

Provenance: Reference-matched; not cleared for publishing until the user confirms the source.
