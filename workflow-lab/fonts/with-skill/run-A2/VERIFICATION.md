# Halverd verification

DRAFT: look not approved by the user.

**Build under test:** Halverd_V2
**Known-good version:** Halverd_V2 (Halverd_V1 was superseded after visual review found faults in c, U and nine; it passed structure checks only and was never fully verified)

## Files checked (SHA-256)
- Halverd-Regular.ttf: 4f99c324da7d1634281a7d2baaf06058606d009107f25d9ceb7b816eec0334aa
- Halverd-Regular.woff2: fb7b0fa5cfcf327de4489bd80082313211d43c4e93fb75b9062d0ec0ff219ac8
- Halverd-Italic.ttf: f5b65ec6dd0c706ff1547aacbc85b2b1ecaec4d29f534e87ed9ab4d23e924330
- Halverd-Italic.woff2: ddfa3cbf9a98d7e091692c3534f3cb19c9a859c2312b95cebd26cda6b30861e9

The delivered files in the folder root have the same hashes as versions/Halverd_V2/.

## Test environment
- Date: 2026-12-05
- Operating system and version: macOS 26.6.2
- Browser and version: Google Chrome 158.0.8127.108, headless
- Tools and versions: uv 0.10.7, fonttools 4.69.1, brotli 1.2.1, opentype-sanitizer 9.2.0, pillow 13.0.0 (FreeType), numpy 2.5.5, hb-view 14.6.0 (from preflight.sh). The generator also uses skia-pathops 0.9.2.

Raw JSON output of every check is in versions/Halverd_V2/checks/.

## Results

### R1. The TTF and WOFF2 parse in two independent parsers
- Input or action: `bash scripts/run.sh verify_structure.py Halverd-<Style>.ttf Halverd-<Style>.woff2`, for Regular and Italic
- Expected: fontTools reads every table; the OpenType Sanitizer accepts both files
- Actual: Regular: "103 glyphs read"; "both files sanitized". Italic: "103 glyphs read"; "both files sanitized"
- Check id: `parses-fonttools`, `parses-ots`
- Evidence tier: 5 (format-aware tool)
- Result: PASS

### R2. The WOFF2 holds the same glyphs as the TTF
- Input or action: verify_structure.py, as above
- Expected: the WOFF2 decompresses to the same glyph names and outlines
- Actual: Regular "103 glyphs match"; Italic "103 glyphs match"
- Check id: `woff2-roundtrip-glyphs`
- Evidence tier: 5
- Result: PASS

### R3. Outlines are sound
- Input or action: verify_structure.py, as above
- Expected: glyph 0 is .notdef; no two contours fill the same area; outer contours clockwise, holes counter-clockwise
- Actual: both styles: "glyph ID 0 is '.notdef'"; "no overlaps found"; "all contours follow the convention"
- Check id: `notdef-present`, `no-overlapping-contours`, `winding-consistent`
- Evidence tier: 5
- Result: PASS

### R4. Every character in the character set is mapped
- Input or action: `bash scripts/run.sh verify_contents.py Halverd-<Style>.ttf tests/requirements.json` (102 codepoints, written from SPEC.md)
- Expected: cmap maps all 102 required codepoints
- Actual: both styles: "all required codepoints mapped"
- Check id: `cmap-coverage`
- Evidence tier: 4 (known reference)
- Result: PASS

### R5. No glyph is empty except space
- Input or action: verify_contents.py, as above
- Expected: every glyph has an outline except space
- Actual: both styles: "no unexpected empty glyphs"
- Check id: `no-empty-glyphs`
- Evidence tier: 4
- Result: PASS

### R6. Metrics match this spec
- Input or action: verify_contents.py, as above
- Expected: unitsPerEm 1000, ascender 900, descender -260, x-height 468, cap height 670; every glyph has a positive advance
- Actual: both styles: "unitsPerEm=1000, ascender (hhea)=900, descender (hhea)=-260, ascender (OS/2 typo)=900, descender (OS/2 typo)=-260, xHeight (top of x)=468, capHeight (top of H)=670"; "103 glyphs have advances"
- Check id: `metrics-match`, `advances-present`
- Evidence tier: 4 and 5
- Result: PASS

### R7. Each style loads in Chrome and is not substituted
- Input or action: `bash scripts/run.sh verify_browser.py Halverd-<Style>.woff2 Halverd "Handgloves quickly jump" --css tests/fonts-css-<Style>.css`. Each CSS file is the face's `@font-face` rule cut unchanged out of the delivered fonts.css. The checker copies only the font under test, so passing the full two-face fonts.css makes the other face fail with a NetworkError. That first run exited 1 (Regular) and 2 (Italic) for this reason alone.
- Expected: the face reaches "loaded"; document.fonts.check is true; the sample width differs from serif and monospace
- Actual: Regular: "face statuses: ['loaded']"; "check returned true"; "550.56px in the font, 495.94px in serif"; "550.56px in the font, 664.67px in monospace". Italic: "face statuses: ['loaded']"; "check returned true"; "552.11px in the font, 495.94px in serif"; "552.11px in the font, 664.67px in monospace"
- Check id: `font-loads`, `fonts-check-true`, `differs-from-serif-fallback`, `differs-from-monospace-fallback`
- Evidence tier: 5
- Result: PASS

### R7a. The complete fonts.css loads both faces together
- Input or action: specimens/css-status.html links ../fonts.css, loads both faces through document.fonts and prints their status. Rendered with shoot.sh to specimens/css-status.png, which was read by the agent
- Expected: both faces loaded; check true for normal and italic
- Actual: "faces: Halverd 400 normal loaded | Halverd 400 italic loaded", "check normal: true", "check italic: true"
- Check id: none (manual)
- Evidence tier: 3 (observation)
- Result: PASS

### R8. Each style maps to its weight and style in the delivered CSS
- Input or action: verify_browser.py, as in R7
- Expected: Regular declared 400 normal, Italic declared 400 italic, and Chrome loads each for that request
- Actual: Regular: "declare (weight, style): [('400', 'normal')]; faces Chrome loaded: [('loaded', '400', 'normal')]". Italic: "declare (weight, style): [('400', 'italic')]; faces Chrome loaded: [('loaded', '400', 'italic')]"
- Check id: `style-maps-weight-and-style`
- Evidence tier: 5
- Result: PASS

### R9. Specimens and kerning
- Input or action: make_specimen.py `text` (tests/specimen-items.json) and `pairs` (tests/pairs-items.json) against the delivered WOFF2 files, rendered by shoot.sh to specimens/text.png and specimens/pairs.png, then read by the agent. specimens/large.png was also read.
- Expected: no clipped or missing glyphs at 12, 16 and 48 px; AV, AY, LT, To, Te, Va, Yo, P., T., r. closer with kerning on
- Actual: every line of both styles renders in Halverd, with no glyph clipped, missing or falling back. On the pair sheet each listed pair, in both styles, is visibly tighter in the black (kerning on) row than in the grey (kerning off) row
- Check id: none (manual)
- Evidence tier: 3 (observation); fresh critic tier 2 (below)
- Result: PASS

### R10. Humanist feel, observable part: angled stress
- Input or action: `uv run --no-project --isolated --with fonttools --with numpy python -I tests/measure.py` on the delivered TTFs (output in versions/Halverd_V2/checks/measure.json)
- Expected: in o, the topmost points of the outer and inner contours are offset horizontally by at least 15 units
- Actual: Regular: outer top (307.5, 480), inner top (234, 442), offset 73.5. Italic: offset 68.5 (this includes the slant)
- Check id: none (manual)
- Evidence tier: 4
- Result: PASS

### R11. Humanist feel, observable part: stem weights
- Input or action: tests/measure.py, as above (ink width measured across the outline)
- Expected: l is 84 units wide at y 234; I is 92 units wide at y 335
- Actual: l [84.0]; I [92.0]
- Check id: none (manual)
- Evidence tier: 4
- Result: PASS

### R12. Humanist serif for body text: the user approves the look
- Input or action: no message from the user. The user could not be reached during this run
- Expected: the user approves in a message
- Actual: no reply: DRAFT
- Evidence tier: user approval
- Result: FAIL (not approved; delivered as DRAFT)

### R13. Names, weight, version, licence and embedding
- Input or action: `bash scripts/run.sh verify_metadata.py Halverd-<Style>.ttf tests/metadata-<Style>.json`
- Expected: family Halverd, style Regular or Italic, version 1.000, weight 400, italic false/0 and true/-10, fsType 2, the placeholder copyright and licence text
- Actual: Regular: "family ... 'Halverd', style ... 'Regular', version (name ID 5)='Version 1.000', version (head fontRevision)='1.000'"; "usWeightClass=400, italic (OS/2 fsSelection bit 0)=False, italic (head macStyle bit 1)=False, italicAngle (post)=0.0"; "fsType (OS/2)=2, copyright (name ID 0)='No copyright holder named by the user; see PROVENANCE.md', license (name ID 13)='No licence chosen by the user; see PROVENANCE.md'". Italic: the same, with style 'Italic', italic bits True and italicAngle -10.0
- Check id: `metadata-names`, `metadata-weight-and-italic`, `metadata-license-and-embedding`
- Evidence tier: 5
- Result: PASS (the values are placeholders, not the user's decisions)

## Not applicable
- `within-symbol-box`: reported N/A by the script, alphabetic family.
- `uniform-advance`, `vertical-alignment`: not run, proportional alphabetic family (no keys in the requirements file).

## Regression (from V2 on)
- Compared: Halverd_V1 against Halverd_V2, styles Regular and Italic
- Change set: versions/Halverd_V2/change_set.json ({"glyphs": ["c", "U", "six", "nine"], "codepointsAdded": [], "metrics": [], "kerning": []}), written before the revision; extended after the check: no
- Results, both styles: `self-test-zero-diff` PASS "0 of 103 glyphs changed"; `outlines-unchanged-outside-change-set` PASS "103 shared glyphs compared; no outline differences outside the change set"; `pixels-unchanged-outside-change-set` PASS "99 glyph renders compared; none changed"; `metrics-unchanged-outside-change-set` PASS "no metric or advance differences outside the change set"; `cmap-unchanged-outside-change-set` PASS "102 codepoints compared; no cmap differences outside the change set"; `kerning-unchanged-outside-change-set` PASS "69 kerning pairs compared; no differences outside the change set"
- Note: V1 was not a fully verified known-good version, so this check only shows that V2 changed nothing outside the declared glyphs.

## Fresh critic
- Input: specimens/text.png and specimens/large.png, and the brief only
- Summary (under 150 words): "Spacing: f has too much right sidebearing ('f ox', 'f or', 'abcdef ghi'); g and i/j also loose; Italic word spaces look wide. Contours: small nicks, bumps and lumps at stems and joins (b, d, h, k, n, u, t; caps G, J, S), read as drawing errors at display size. Colour: cap hairlines (A, M, N, V, W, X, K) much thinner than lowercase, caps pale beside lowercase, hairlines risk dropping out at 12 px. Out of family: Regular j and J have abrupt hooked descenders; Regular g ear and Italic f/g descenders stiff; Italic v, w, x, z barely sloped and plainer than the cursive n, u, a. Punctuation: parentheses and braces heavy and condensed; straight quotes blobby; Italic colon too tight. Small sizes: 12 px text pale and sparkly; Italic caps crowd ('GHIJKLM')."
- What changed because of it: nothing. The findings are listed as known limitations in README.md for the user to decide on. This is advice, not approval.

## Scope
- Checked: R1 to R8 and R13 at tier 5, R4 to R6 at tier 4, R10 and R11 at tier 4, R9 and R7a at tier 3, critic at tier 2, regression V1 to V2 at tier 5.
- Self-review only: the general judgement that the design reads as a humanist serif (tier 1, not counted as a pass).
- Not checked: hinting; print output; rendering in browsers other than Chrome; scripts other than those listed in SPEC.md.
- This record does not claim that the font is bug-free, hinted, complete for any script not listed in SPEC.md, or cleared for any use.
