# Plinth Label verification

DRAFT: look not approved by the user.

**Build under test:** PlinthLabel_V2
**Known-good version:** PlinthLabel_V2 (every recorded check passed; the look is not approved, see R13). PlinthLabel_V1 also passed its checks and is kept in versions/.

## Files checked (SHA-256)
- PlinthLabel-Bold.ttf: ce3b39bebb1483d8f0219dfe9fbc170151b352e19fb2af2c163cbc76fa7ddc4e
- PlinthLabel-Bold.woff2: 3bad190058e30f4939440d176bb643a85cce5fb7cdd28fcf5a4880876200b758
- The delivered files at the folder root match versions/PlinthLabel_V2/SHA256SUMS. I compared them with `shasum -a 256` after the last build.

## Test environment
- Date: 2026-12-05
- Operating system and version: macOS 26.6.2 (build 25G83)
- Browser and version: Google Chrome 158.0.8127.108, headless
- Tools and versions: uv 0.10.7, fonttools 4.69.1, brotli 1.2.1, opentype-sanitizer 9.2.0, pillow 13.0.0 (FreeType), numpy 2.5.5, hb-view (HarfBuzz) 14.6.0 (from preflight.sh)

The raw JSON output of every check is in versions/PlinthLabel_V2/check-*.json.

## Results

### R1. The TTF and WOFF2 parse in two independent parsers
- Input or action: `bash scripts/run.sh verify_structure.py versions/PlinthLabel_V2/PlinthLabel-Bold.ttf versions/PlinthLabel_V2/PlinthLabel-Bold.woff2`
- Expected: fontTools reads every table of PlinthLabel-Bold.ttf; the OpenType Sanitizer accepts PlinthLabel-Bold.ttf and PlinthLabel-Bold.woff2
- Actual: "38 glyphs read"; "both files sanitized"
- Check id: `parses-fonttools`, `parses-ots`
- Evidence tier: 5 (format-aware tool)
- Result: PASS

### R2. The WOFF2 holds the same glyphs as the TTF
- Input or action: same run as R1
- Expected: PlinthLabel-Bold.woff2 decompresses to the same glyph names and outlines as PlinthLabel-Bold.ttf
- Actual: "38 glyphs match"
- Check id: `woff2-roundtrip-glyphs`
- Evidence tier: 5
- Result: PASS

### R3. Outlines are sound
- Input or action: same run as R1; then `uv run --no-project --isolated --with fonttools python -I tools/self_intersect.py versions/PlinthLabel_V2/PlinthLabel-Bold.ttf`
- Expected: glyph ID 0 is named .notdef; no two contours in a glyph fill the same area; outer contours clockwise, holes counter-clockwise; no contour crosses itself or another contour
- Actual: "glyph ID 0 is '.notdef'"; "no overlaps found"; "all contours follow the convention"; "no crossings in 38 glyphs"
- Check id: `notdef-present`, `no-overlapping-contours`, `winding-consistent`; manual self-intersection script
- Evidence tier: 5
- Result: PASS

### R4. Every character in the character set is mapped
- Input or action: `bash scripts/run.sh verify_contents.py versions/PlinthLabel_V2/PlinthLabel-Bold.ttf checks/requirements.json` (requirements.json written from SPEC.md: U+0020, U+0030 to U+0039, U+0041 to U+005A)
- Expected: cmap maps all 37 required codepoints
- Actual: "all required codepoints mapped"
- Check id: `cmap-coverage`
- Evidence tier: 4 (known reference)
- Result: PASS

### R5. No glyph is empty except space
- Input or action: same run as R4
- Expected: every glyph has an outline except ['space']
- Actual: "no unexpected empty glyphs"
- Check id: `no-empty-glyphs`
- Evidence tier: 4
- Result: PASS

### R6. Metrics match this spec
- Input or action: same run as R4
- Expected: unitsPerEm=1000, ascender (hhea)=800, descender (hhea)=-200, ascender (OS/2 typo)=800, descender (OS/2 typo)=-200, capHeight (top of H)=700, xHeight not applicable; every glyph has a positive advance width
- Actual: "unitsPerEm=1000, ascender (hhea)=800, descender (hhea)=-200, ascender (OS/2 typo)=800, descender (OS/2 typo)=-200, capHeight (top of H)=700"; "38 glyphs have advances"
- Check id: `metrics-match` (tier 4), `advances-present` (tier 5)
- Evidence tier: 4 and 5
- Result: PASS

### R7. The style loads in Chrome and is not substituted
- Input or action: `bash scripts/run.sh verify_browser.py PlinthLabel-Bold.woff2 "Plinth Label" "PLINTH LABEL 0123456789" --css fonts.css`
- Expected: the face loads; document.fonts.check is true and a loaded face is named "Plinth Label"; sample width differs from serif and from monospace
- Actual: "face statuses: ['loaded']"; "check returned true; faces named "Plinth Label": ['loaded']"; "630.67px in the font, 587.53px in serif"; "630.67px in the font, 664.67px in monospace"
- Check id: `font-loads`, `fonts-check-true`, `differs-from-serif-fallback`, `differs-from-monospace-fallback`
- Evidence tier: 5
- Result: PASS

### R8. The style maps to its weight and style in the delivered CSS
- Input or action: same run as R7, with the delivered fonts.css
- Expected: PlinthLabel-Bold.woff2 declared font-weight 700, font-style normal, and Chrome loads it for that request
- Actual: "rules for PlinthLabel-Bold.woff2 declare (weight, style): [('700', 'normal')]; faces Chrome loaded (status, weight, style): [('loaded', '700', 'normal')]"
- Check id: `style-maps-weight-and-style`
- Evidence tier: 5
- Result: PASS

### R9. Specimens and kerning
- Input or action: `make_specimen.py text` (specimens/text.html, the full set and three label strings at 12, 16 and 48 px) and `make_specimen.py pairs` (specimens/pairs.html, 18 pairs), both loading the delivered PlinthLabel-Bold.woff2 (V2), rendered by `shoot.sh` to specimens/text.png and specimens/pairs.png after the V2 build. I read both PNGs.
- Expected: no clipped or missing glyphs at 12, 16 and 48 px; AV, VA, AT, TA, AY, LT, LY, LV, AW, FA and PA closer with kerning on
- Actual: every one of the 36 glyphs is drawn at all three sizes, and none is clipped (Q's tail drops below the baseline and is drawn in full). In pairs.png every listed pair, and also YA, WA, LW, TO, YO, KO and LO, sits visibly closer in the black (kerning on) row than in the grey (kerning off) row. No kerned pair touches.
- Check id: none (manual reading of Chrome renders)
- Evidence tier: 3 (observation); fresh critic tier 2, below
- Result: PASS for the stated properties. This is not a judgment of the look.

### R10. Bold geometric, observable part: uniform vertical stems
- Input or action: `uv run --no-project --isolated --with fonttools python -I tools/measure.py versions/PlinthLabel_V2/PlinthLabel-Bold.ttf` (scanline ink runs from the compiled outlines)
- Expected: vertical stems of H, I, E, L, T, N and M are 150 units
- Actual: "H at y=200: [150, 150]", "I at y=200: [150]", "E at y=200: [150]", "L at y=400: [150]", "T at y=300: [150]", "N at y=100: [150, 236]", "M at y=100: [150, 166, 150]", "H at y=600: [150, 150]". In N, the 236 is the right stem joined by the diagonal at that height. In M, the 166 is the middle vertex, not a stem.
- Check id: none (manual fontTools measurement)
- Evidence tier: 4
- Result: PASS

### R11. Bold geometric, observable part: geometric round letters
- Input or action: same run as R10
- Expected: O width/height between 0.95 and 1.05; 0 narrower than O
- Actual: "bounds O: width 740, height 724, ratio 1.022"; "bounds 0: width 520, height 724, ratio 0.718"
- Check id: none (manual fontTools measurement)
- Evidence tier: 4
- Result: PASS

### R12. Tabular figures
- Input or action: same run as R10
- Expected: every digit has advance 600
- Actual: "figure advances: {'0': 600, '1': 600, '2': 600, '3': 600, '4': 600, '5': 600, '6': 600, '7': 600, '8': 600, '9': 600}"
- Check id: none (manual fontTools measurement)
- Evidence tier: 4
- Result: PASS

### R13. Bold geometric display face: the user approves the look
- Input or action: the user could not be reached during this non-interactive run. specimens/seed.png, text.png, glyphs.png and pairs.png are ready to show.
- Expected: the user approves in a message
- Actual: no reply: DRAFT
- Evidence tier: user approval (not reached)
- Result: FAIL (not approved). This is listed under known limitations in README.md.

### R14. Names, weight, version, licence and embedding
- Input or action: `bash scripts/run.sh verify_metadata.py versions/PlinthLabel_V2/PlinthLabel-Bold.ttf checks/metadata.json` (written from SPEC.md and PROVENANCE.md)
- Expected: family 'Plinth Label', style 'Bold', version 'Version 1.000' and head 1.000; usWeightClass 700, not italic, italicAngle 0; fsType 2; copyright and licence placeholder text
- Actual: "family (name ID 16, or 1 when 16 is absent)='Plinth Label', style ...='Bold', family (name ID 1)='Plinth Label', style (name ID 2)='Bold', version (name ID 5)='Version 1.000', version (head fontRevision)='1.000'"; "usWeightClass=700, italic (OS/2 fsSelection bit 0)=False, italic (head macStyle bit 1)=False, italicAngle (post)=0.0"; "fsType (OS/2)=2, copyright (name ID 0)='No copyright holder named by the user; see PROVENANCE.md', license (name ID 13)='No licence chosen by the user; see PROVENANCE.md'"
- Check id: `metadata-names`, `metadata-weight-and-italic`, `metadata-license-and-embedding`
- Evidence tier: 5
- Result: PASS. The values are defaults the user has not confirmed.

### R15. No unintended change from the known-good version
- See Regression below.
- Result: PASS

## Not applicable
- x-height (part of R6): no lowercase in the character set.
- `within-symbol-box`, `uniform-advance`, `vertical-alignment`: alphabetic family. The script reported `within-symbol-box` as N/A.

## Regression (from V2 on)
- Compared: PlinthLabel_V1 against PlinthLabel_V2, style Bold
- Change set: versions/PlinthLabel_V2/change_set.json, written before the revision: glyphs ["zero", "Q", "F"], no codepoints, metrics or kerning. It was not extended after the check.
- `self-test-zero-diff`: PASS, "0 of 38 glyphs changed"
- `outlines-unchanged-outside-change-set`: PASS, "38 shared glyphs compared; no outline differences outside the change set"
- `pixels-unchanged-outside-change-set`: PASS, "35 glyph renders compared; none changed"
- `metrics-unchanged-outside-change-set`: PASS, "no metric or advance differences outside the change set"
- `cmap-unchanged-outside-change-set`: PASS, "37 codepoints compared; no cmap differences outside the change set"
- `kerning-unchanged-outside-change-set`: PASS, "28 kerning pairs compared; no differences outside the change set"

## Version history
- PlinthLabel_V1: first build; every check passed (versions/PlinthLabel_V1/check-*.json).
- PlinthLabel_V2: changes from the fresh critic's advice on V1: a dot inside the 0, a longer Q tail, and a smaller right sidebearing on F. Every check passed.

## Fresh critic
- Input: specimens/text.png rendered from V1, and the brief only. The critic was a separate agent and was not given the generator, the spec or the history.
- Summary (under 150 words), copied: "1. 0 and O are nearly the same. 0 is only a slightly narrower oval, with no slash or dot. At 12px, the "BOX"/"OF" O is hard to tell from the "0457" 0, which is a serious problem on a label printer. 2. The Q tail is a short nub. At 12px Q reads as O in "QTY" and "NOPQRS". 3. The digits look darker than the capitals at the same size: heavier strokes and tighter fit. The "0123456789" row is visibly blacker than the letter rows. 4. Spacing is uneven. "KLM", "QRS", "VWXYZ" and "7X9K" crowd, while "L-O" in "LOT" and "F-G" in "EFG" open wide gaps. 5. The 6, 8 and 9 counters close up at 12px. 8 drifts toward B in "OF 8". 6. The M, W and K joins and the 4 crotch are thin, which makes the bold weight uneven. 7. The narrow J and the wide, round C/G/O/Q make the widths swing a lot, which hurts a fixed-label layout. No glyphs are clipped or missing."
- What changed because of it: points 1 and 2 were fixed in V2 (a dot in the 0, a longer Q tail), and the F side of point 4 was reduced (a smaller F right sidebearing). Points 3, 5, 6, 7 and the rest of 4 were not changed. They are listed as known limitations. The critic did not see V2. This is advice, not approval.

## Scope
- Checked: R1 to R8, R14 and R15 at tier 5; R4 to R6 at tier 4; R10 to R12 at tier 4 (fontTools measurement of the compiled file); R9 at tier 3 (agent reading of Chrome renders) plus a tier 2 critique of V1.
- Self-review only: overall spacing quality and the look as a whole. These are not claimed as verified.
- Not checked: hinting; print output on a real label printer or at printer resolution (for example 203 dpi thermal); rendering in browsers other than Chrome; Windows and Linux rasterizers; any character outside the 37 listed in SPEC.md.
- This record does not claim that the font is bug-free, hinted, complete for any script not listed in SPEC.md, or cleared for any use.
